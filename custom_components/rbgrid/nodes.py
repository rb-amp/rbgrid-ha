"""ESP-NOW nodes of a hub: inventory, firmware versions and over-the-air updates.

The hub keeps the paired nodes (``get espnow`` → ``nodes[]`` with ``fw``, ``version``, ``chip``) and updates
one node at a time on request (``set espnow {"action":"ota","mac":…,"url":…,"sha256":…}``): it downloads the
image itself and sends it to the node over ESP-NOW, reporting progress in ``node_ota`` (downloading → offer →
sending → verifying → restarting → confirmed, or failed with a message). The "latest" version comes from a
small manifest published with each RBgrid release, one image per chip.
"""

from __future__ import annotations

import asyncio
from datetime import timedelta
import logging
import re
from typing import Any

import aiohttp

from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.dispatcher import async_dispatcher_connect
from homeassistant.helpers.event import async_call_later, async_track_time_interval
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .const import NODE_MANIFEST_INTERVAL, NODE_MANIFEST_RETRY, NODE_MANIFEST_URL, OPT_NODE_MANIFEST, SIGNAL_EVENT
from .hub import RbgridError, RbgridHub

_LOGGER = logging.getLogger(__name__)
SCAN_IDLE = timedelta(minutes=5)
SCAN_BUSY = timedelta(seconds=2)  # while a node update runs
OTA_TIMEOUT = 15 * 60  # s: download + transfer + the node's restart and confirmation
OTA_FINAL = frozenset({"confirmed", "failed"})
# One progress scale for the whole update: download, transfer, then the node's verification and restart
_PROGRESS_SPAN = {"downloading": (0.0, 10.0), "offer": (10.0, 10.0), "sending": (10.0, 95.0), "verifying": (96.0, 96.0), "restarting": (98.0, 98.0)}
_SHA256 = re.compile(r"^[0-9a-fA-F]{64}$")


def node_key(mac: str) -> str:
    """``AC:A7:04:ED:E9:64`` → ``aca704ede964`` (unique ids, device identifiers)."""
    return str(mac).lower().replace(":", "").replace("-", "")


def ota_progress(ota: dict[str, Any] | None) -> float | None:
    """0–100 for a running update, None when nothing is known."""
    if not isinstance(ota, dict):
        return None
    state = str(ota.get("state") or "")
    if state == "confirmed":
        return 100.0
    span = _PROGRESS_SPAN.get(state)
    if span is None:
        return None
    lo, hi = span
    size = ota.get("size")
    done = ota.get("received") if state == "downloading" else ota.get("sent")
    if hi > lo and isinstance(size, (int, float)) and size > 0 and isinstance(done, (int, float)):
        return lo + (hi - lo) * max(0.0, min(1.0, float(done) / float(size)))
    return lo


class RbgridNodesCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """``get espnow`` of one hub, every five minutes idle and every two seconds while a node update runs."""

    def __init__(self, hass: HomeAssistant, hub: RbgridHub) -> None:
        super().__init__(hass, _LOGGER, name=f"RBgrid nodes {hub.name}", update_interval=SCAN_IDLE, config_entry=hub.entry)
        self.hub = hub
        self.supported: bool | None = None  # None until the hub answered once
        self.manifest: dict[str, dict[str, Any]] = {}  # chip → {version, url, sha256, size, release_url, summary, notes}
        self.manifest_error: str | None = None
        self.manifest_url = str(hub.entry.options.get(OPT_NODE_MANIFEST) or "").strip() or NODE_MANIFEST_URL
        self.installing: str | None = None  # MAC of the node whose update this integration started and waits for
        self._retry: Any = None
        hub.entry.async_on_unload(async_dispatcher_connect(hass, SIGNAL_EVENT.format(hub.entry.entry_id), self._on_event))
        hub.entry.async_on_unload(self._cancel_retry)

    # ------------------------------------------------------------------ hub side
    @callback
    def _on_event(self, item: Any) -> None:
        # The hub logs "espnow ota <mac>: …" at each stage of a node update (kind node_ota when replayed, plain
        # event lines live), and node_online/offline when the node comes back with its new image
        kind = getattr(item, "kind", None)
        if kind in ("node_online", "node_offline", "node_disabled", "node_ota", "boot") or str(getattr(item, "message", "")).startswith("espnow ota"):
            self.hass.async_create_task(self.async_request_refresh())

    @staticmethod
    def _ota_running(data: Any) -> bool:
        ota = data.get("node_ota") if isinstance(data, dict) else None
        return isinstance(ota, dict) and bool(ota.get("state")) and ota.get("state") not in OTA_FINAL

    async def _async_update_data(self) -> dict[str, Any]:
        if not self.hub.action_registered or not self.hub.available:
            raise UpdateFailed("hub offline")
        busy = self.installing is not None or self._ota_running(self.data)
        try:
            data = await self.hub.async_get("espnow", fresh=busy)
        except RbgridError as err:
            text = str(err)
            if "unknown section" in text:
                # Firmware without ESP-NOW: nothing to show, and no point asking every five minutes
                self.supported = False
                self.update_interval = timedelta(minutes=30)
            raise UpdateFailed(text) from err
        while isinstance(data, dict) and isinstance(data.get("data"), dict) and "nodes" not in data:
            data = data["data"]
        if not isinstance(data, dict) or "nodes" not in data:
            raise UpdateFailed("espnow reply without nodes")
        self.supported = True
        self.update_interval = SCAN_BUSY if (self.installing or self._ota_running(data)) else SCAN_IDLE
        return data

    def nodes(self) -> list[dict[str, Any]]:
        return [n for n in (self.data or {}).get("nodes") or [] if isinstance(n, dict) and n.get("mac")]

    def node(self, mac: str) -> dict[str, Any] | None:
        key = node_key(mac)
        return next((n for n in self.nodes() if node_key(str(n["mac"])) == key), None)

    def node_ota(self, mac: str) -> dict[str, Any] | None:
        """The hub's update record when it is about this node (the hub keeps the last one)."""
        ota = (self.data or {}).get("node_ota")
        if isinstance(ota, dict) and ota.get("mac") and node_key(str(ota["mac"])) == node_key(mac):
            return ota
        return None

    def latest(self, chip: Any) -> dict[str, Any] | None:
        """The manifest entry for a chip (``esp32``, ``esp32s3``)."""
        return self.manifest.get(str(chip or "").lower()) if chip else None

    # ------------------------------------------------------------------ manifest
    async def async_start(self) -> None:
        """Read the manifest now, then every NODE_MANIFEST_INTERVAL (a failed read is retried sooner)."""
        self.hub.entry.async_on_unload(async_track_time_interval(self.hass, self._manifest_tick, NODE_MANIFEST_INTERVAL))
        await self._manifest_tick()

    @callback
    def _cancel_retry(self) -> None:
        if self._retry:
            self._retry()
            self._retry = None

    async def _manifest_tick(self, _now: Any = None) -> None:
        self._cancel_retry()
        ok, changed = await self.async_refresh_manifest()
        if changed:
            self.async_update_listeners()
        if not ok:
            self._retry = async_call_later(self.hass, NODE_MANIFEST_RETRY, self._manifest_tick)

    async def async_refresh_manifest(self) -> tuple[bool, bool]:
        """Fetch the manifest. Returns (read ok, known versions changed)."""
        session = async_get_clientsession(self.hass)
        try:
            async with asyncio.timeout(30):
                async with session.get(self.manifest_url, headers={"Accept": "application/json"}) as resp:
                    if resp.status != 200:
                        raise HomeAssistantError(f"HTTP {resp.status}")
                    raw = await resp.json(content_type=None)
        except (TimeoutError, aiohttp.ClientError, ValueError, HomeAssistantError) as err:
            msg = str(err) or type(err).__name__
            if msg != self.manifest_error:
                _LOGGER.info("RBgrid %s: node firmware manifest not read (%s): %s", self.hub.name, self.manifest_url, msg)
            self.manifest_error = msg
            return False, False
        parsed = self._parse_manifest(raw)
        if self.manifest_error is not None:
            _LOGGER.info("RBgrid %s: node firmware manifest read again: %s", self.hub.name, ", ".join(f"{c} {e['version']}" for c, e in parsed.items()) or "no images")
        self.manifest_error = None
        changed = parsed != self.manifest
        self.manifest = parsed
        return True, changed

    @staticmethod
    def _parse_manifest(raw: Any) -> dict[str, dict[str, Any]]:
        """``{"node_firmware":[{"chip","version","url","sha256","size",…}]}`` → chip → entry; bad entries are skipped."""
        out: dict[str, dict[str, Any]] = {}
        items = raw.get("node_firmware") if isinstance(raw, dict) else None
        for item in items if isinstance(items, list) else []:
            if not isinstance(item, dict):
                continue
            chip, version, url = item.get("chip"), item.get("version"), item.get("url")
            if not (isinstance(chip, str) and chip and isinstance(version, str) and version and isinstance(url, str)):
                continue
            if not url.startswith(("http://", "https://")) or len(url) > 255:  # the hub's limit
                continue
            sha = item.get("sha256")
            text = {k: item.get(k) for k in ("release_url", "summary", "notes") if isinstance(item.get(k), str) and item.get(k)}
            out[chip.lower()] = {
                "version": version,
                "url": url,
                "sha256": sha.lower() if isinstance(sha, str) and _SHA256.match(sha) else None,
                "size": item.get("size") if isinstance(item.get("size"), int) else None,
                **text,
            }
        return out

    # ------------------------------------------------------------------ update
    async def async_install(self, mac: str, image: dict[str, Any]) -> str:
        """Update one node from an image and wait for the hub's verdict. Returns the node's new version.

        Raises HomeAssistantError with the hub's reason when the hub refuses or the update fails.
        """
        if self.installing:
            raise HomeAssistantError(f"a node update is already running ({self.installing})")
        data: dict[str, Any] = {"action": "ota", "mac": mac, "url": image["url"]}
        if image.get("sha256"):
            data["sha256"] = image["sha256"]
        before = dict(self.node_ota(mac) or {})
        self.installing = mac
        try:
            try:
                await self.hub.async_call({"cmd": "set", "section": "espnow", "data": data})
            except RbgridError as err:
                raise HomeAssistantError(f"the hub refused the node update: {err}") from err
            _LOGGER.info("RBgrid %s: node %s update started from %s", self.hub.name, mac, image["url"])
            self.update_interval = SCAN_BUSY
            seen_running = False
            deadline = self.hass.loop.time() + OTA_TIMEOUT
            while True:
                await asyncio.sleep(SCAN_BUSY.total_seconds())
                await self.async_refresh()  # a direct refresh: request_refresh is debounced
                ota = self.node_ota(mac)
                state = str(ota.get("state") or "") if ota else ""
                if ota and state not in OTA_FINAL:
                    seen_running = True
                elif ota and (seen_running or ota != before):
                    if state == "confirmed":
                        version = str(ota.get("node_version") or "")
                        _LOGGER.info("RBgrid %s: node %s updated to %s in %s s", self.hub.name, mac, version, ota.get("elapsed_s"))
                        return version
                    raise HomeAssistantError(f"node update failed: {ota.get('message') or 'no reason given by the hub'}")
                if self.hass.loop.time() > deadline:
                    raise HomeAssistantError("node update timed out: the hub reported no result within 15 minutes")
        finally:
            self.installing = None
            self.update_interval = SCAN_IDLE
            self.async_update_listeners()

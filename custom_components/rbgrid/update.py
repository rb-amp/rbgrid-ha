"""Firmware of the hub's ESP-NOW nodes as update entities: one per node that reports its image version."""

from __future__ import annotations

from typing import Any

from homeassistant.components.update import UpdateDeviceClass, UpdateEntity, UpdateEntityFeature
from homeassistant.core import HomeAssistant, callback
from homeassistant.exceptions import HomeAssistantError
from homeassistant.helpers import device_registry as dr
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from . import RbgridConfigEntry
from .const import DOMAIN, NODE_RELEASES_URL
from .nodes import OTA_FINAL, RbgridNodesCoordinator, node_key, ota_progress


class RbgridNodeFirmware(CoordinatorEntity[RbgridNodesCoordinator], UpdateEntity):
    """Firmware of one ESP-NOW node, updated by the hub on *Install*."""

    _attr_has_entity_name = True
    _attr_name = "Firmware"
    _attr_device_class = UpdateDeviceClass.FIRMWARE
    _attr_title = "RBgrid node firmware"
    _attr_display_precision = 0

    def __init__(self, coordinator: RbgridNodesCoordinator, mac: str) -> None:
        super().__init__(coordinator)
        self.mac = mac
        key = node_key(mac)
        hub = coordinator.hub
        node = coordinator.node(mac) or {}
        self._attr_unique_id = f"{hub.mac}_node_{key}_firmware"
        # The node's own device, under the integration's hub device (the ESPHome hub device has no identifier to
        # hang it on, and a MAC connection would merge it into whatever ESPHome device carries that MAC).
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, f"{hub.mac}_node_{key}")},
            via_device_id=hub.service_device_id,
            manufacturer="rbgrid",
            model="RBgrid ESP-NOW node",
            name=f"{hub.name} Node {key[-4:].upper()}",
            hw_version=node.get("chip"),
            sw_version=node.get("version"),
            serial_number=mac,
        )

    # ------------------------------------------------------------------ data
    @property
    def _node(self) -> dict[str, Any] | None:
        return self.coordinator.node(self.mac)

    @property
    def _image(self) -> dict[str, Any] | None:
        node = self._node
        return self.coordinator.latest(node.get("chip")) if node else None

    @property
    def _ota(self) -> dict[str, Any] | None:
        return self.coordinator.node_ota(self.mac)

    @property
    def available(self) -> bool:
        return super().available and self._node is not None

    @property
    def supported_features(self) -> UpdateEntityFeature:
        features = UpdateEntityFeature.INSTALL | UpdateEntityFeature.PROGRESS
        if (image := self._image) and image.get("notes"):
            features |= UpdateEntityFeature.RELEASE_NOTES
        return features

    @property
    def installed_version(self) -> str | None:
        return (self._node or {}).get("version") or None

    @property
    def latest_version(self) -> str | None:
        return (self._image or {}).get("version") or None

    @property
    def release_url(self) -> str | None:
        return (self._image or {}).get("release_url") or NODE_RELEASES_URL

    @property
    def release_summary(self) -> str | None:
        return (self._image or {}).get("summary")

    async def async_release_notes(self) -> str | None:
        return (self._image or {}).get("notes")

    def version_is_newer(self, latest_version: str, installed_version: str) -> bool:
        """The released image is the target whatever runs now (a node on a development build gets the release offered)."""
        return latest_version != installed_version

    @property
    def in_progress(self) -> bool:
        if self.coordinator.installing and node_key(self.coordinator.installing) == node_key(self.mac):
            return True
        ota = self._ota
        return bool(ota and ota.get("state") and ota.get("state") not in OTA_FINAL)

    @property
    def update_percentage(self) -> float | None:
        if not self.in_progress:
            return None
        return ota_progress(self._ota)

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        node = self._node or {}
        ota = self._ota or {}
        return {
            "mac": self.mac,
            "chip": node.get("chip"),
            "node_firmware": node.get("fw"),
            "online": node.get("online"),
            "rssi_dbm": node.get("rssi_dbm"),
            "update_state": ota.get("state"),
            "update_message": ota.get("message"),
            "update_resends": ota.get("resends"),
            "update_elapsed_s": ota.get("elapsed_s"),
            "manifest_error": self.coordinator.manifest_error,
        }

    # ------------------------------------------------------------------ actions
    async def async_install(self, version: str | None, backup: bool, **kwargs: Any) -> None:
        image = self._image
        if image is None:
            chip = (self._node or {}).get("chip") or "unknown chip"
            raise HomeAssistantError(f"no firmware image is known for this node ({chip}): {self.coordinator.manifest_error or 'not in the manifest'}")
        await self.coordinator.async_install(self.mac, image)

    @callback
    def _handle_coordinator_update(self) -> None:
        # The node's device shows the version it runs
        node = self._node
        if node and (device := self.device_entry) and (node.get("version") or None) != device.sw_version:
            dr.async_get(self.hass).async_update_device(device.id, sw_version=node.get("version") or None, hw_version=node.get("chip") or None)
        super()._handle_coordinator_update()


async def async_setup_entry(hass: HomeAssistant, entry: RbgridConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    coordinator: RbgridNodesCoordinator = entry.runtime_data.nodes
    known: set[str] = set()

    @callback
    def _sync() -> None:
        """An entity per node that reports an image version (older nodes cannot be updated over the air)."""
        new = []
        for node in coordinator.nodes():
            key = node_key(str(node["mac"]))
            if key not in known and node.get("version"):
                known.add(key)
                new.append(RbgridNodeFirmware(coordinator, str(node["mac"])))
        if new:
            async_add_entities(new)

    entry.async_on_unload(coordinator.async_add_listener(_sync))
    _sync()

"""Energy dashboard setup for a hub.

Fills the Energy dashboard with the hub's lifetime counters and its own money
sensors (the device applies the tariff plan, so cost and compensation come from
the device, not from an HA price entity):

    grid  stat_energy_from  Energy in   + stat_cost          Cost
          stat_energy_to    Energy out  + stat_compensation  Export value
    solar  stat_energy_from  Energy out of every RENEWABLE_SOURCE point (production; the core flips the role)
    battery stat_energy_from Energy out (discharge) / stat_energy_to Energy in (charge) of every STORAGE_SYSTEM point
    device_consumption: every load point's Energy in (named after the point device)

Entities are looked up by unique_id (``<MAC>/<device_key>/sensor/<Name>``),
never by entity id.
"""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.core import HomeAssistant
from homeassistant.helpers import device_registry as dr, entity_registry as er

from .const import ESPHOME_DOMAIN
from .hub import RbgridHub, canon_key

_LOGGER = logging.getLogger(__name__)


def _hub_entity(hub: RbgridHub, name: str) -> str | None:
    """Entity id of a hub-level sensor by its 1.2.0 name (spelling-insensitive, see ``canon_key``)."""
    item = hub.entity_map()["hub"].get(canon_key(name))
    return item["entity_id"] if item and item["domain"] == "sensor" else None


def _tail_is(unique_id: str, domain: str, name: str) -> bool:
    parts = unique_id.rsplit("/", 2)
    return len(parts) == 3 and parts[1] == domain and canon_key(parts[2]) == canon_key(name)


async def async_setup_energy(hass: HomeAssistant, hub: RbgridHub) -> dict[str, Any]:
    """Write Energy dashboard preferences for the hub. Returns what was written."""
    from homeassistant.components.energy.data import async_get_manager  # noqa: PLC0415

    ent_reg = er.async_get(hass)
    dev_reg = dr.async_get(hass)
    energy_in = _hub_entity(hub, "Energy in")
    energy_out = _hub_entity(hub, "Energy out")
    cost = _hub_entity(hub, "Cost")
    export_value = _hub_entity(hub, "Export value")
    if not energy_in:
        raise ValueError("hub 'Energy in' sensor not found in the entity registry")

    # HA 2026.x unified grid connection: one import/export pair per source (legacy flow_from/flow_to
    # lists are migrated on load but the Energy settings UI renders only the unified shape)
    grid: dict[str, Any] = {
        "type": "grid",
        "stat_energy_from": energy_in,
        "stat_energy_to": energy_out,
        "stat_cost": cost,
        "entity_energy_price": None,
        "number_energy_price": None,
        "stat_compensation": export_value if energy_out else None,
        "entity_energy_price_export": None,
        "number_energy_price_export": None,
        "cost_adjustment_day": 0,
    }

    # Individual devices: one per point sub-device that has an Energy in sensor — loads only. Supply points (the grid
    # input, split per phase or not) are the grid source already; renewable and storage points are not consumption.
    not_devices = {"MAIN_SUPPLY", "ALTERNATIVE_SUPPLY", "RENEWABLE_SOURCE", "STORAGE_SYSTEM"}
    roles: dict[str, str] = {}
    try:
        roles = await hub.async_unit_roles()
    except Exception:  # noqa: BLE001 — hub offline: fall back to "every named point", as before
        _LOGGER.debug("RBgrid %s: unit roles unavailable for the Energy setup", hub.name, exc_info=True)
    devices: list[dict[str, Any]] = []
    extra_sources: list[dict[str, Any]] = []  # solar / battery sources of this hub's points
    slot_stats: set[str] = set()  # every slot's Energy in/out sensor, bound or not: stale entries from an earlier setup go
    for device in dr.async_entries_for_config_entry(dev_reg, hub.esphome_entry_id):
        if device.via_device_id != hub.device_id:
            continue
        ents = er.async_entries_for_device(ent_reg, device.id)
        e_in = next((e.entity_id for e in ents if e.domain == "sensor" and _tail_is(e.unique_id, "sensor", "Energy in")), None)
        e_out = next((e.entity_id for e in ents if e.domain == "sensor" and _tail_is(e.unique_id, "sensor", "Energy out")), None)
        slot_stats.update(x for x in (e_in, e_out) if x)
        # Only slots that hold a point: the slot's Name text sensor is non-empty
        name_ent = next((e for e in ents if _tail_is(e.unique_id, "text_sensor", "Name")), None)
        name_state = hass.states.get(name_ent.entity_id) if name_ent else None
        if not name_state or name_state.state in ("", "unknown", "unavailable"):
            continue
        role = roles.get(name_state.state)
        # Core convention (v1.2.2): Energy in = flow into the point, Energy out = out of it. A renewable point is
        # role-flipped in the core, so its production is "Energy out"; a battery charges on "in", discharges on "out".
        if role == "RENEWABLE_SOURCE" and e_out:
            extra_sources.append({"type": "solar", "stat_energy_from": e_out, "config_entry_solar_forecast": None})
            continue
        if role == "STORAGE_SYSTEM" and e_in and e_out:
            extra_sources.append({"type": "battery", "stat_energy_from": e_out, "stat_energy_to": e_in})
            continue
        if role in not_devices:
            continue
        if e_in:
            shown = device.name_by_user or device.name
            label = name_state.state if shown == name_state.state else f"{name_state.state} ({shown})"
            devices.append({"stat_consumption": e_in, "name": label})
    devices.sort(key=lambda d: d["name"] or "")

    manager = await async_get_manager(hass)
    current = dict(manager.data or {})
    # Replace only this hub's grid connection (matched by its import sensor); other grid sources (another hub, a
    # utility meter) and the user's order stay. HA allows several grid connections.
    sources = [
        s
        for s in current.get("energy_sources", [])
        if not (s.get("type") == "grid" and s.get("stat_energy_from") == grid["stat_energy_from"])
        and s.get("stat_energy_from") not in slot_stats
        and s.get("stat_energy_to") not in slot_stats
    ]
    sources.append(grid)
    sources.extend(extra_sources)
    # Drop every earlier entry of this hub's slots (a slot whose point was deleted or the hub was reset keeps its
    # old name in the dashboard otherwise); other devices stay in the user's order.
    known = {d["stat_consumption"] for d in devices} | slot_stats
    others = [d for d in current.get("device_consumption", []) if d.get("stat_consumption") not in known]
    update = {"energy_sources": sources, "device_consumption": others + devices}
    await manager.async_update(update)  # type: ignore[arg-type]
    _LOGGER.info("RBgrid %s: Energy dashboard configured (%d load points, %d solar/battery sources)", hub.name, len(devices), len(extra_sources))
    return update

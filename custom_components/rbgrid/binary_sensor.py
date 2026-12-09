"""Cheap windows and price flags of a hub as binary sensors."""

from __future__ import annotations

from datetime import UTC, datetime
import logging
from typing import Any

from homeassistant.components.binary_sensor import BinarySensorEntity
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from . import RbgridConfigEntry
from .entity import RbgridSignalEntity
from .hub import RbgridError
from .signal import RbgridSignalCoordinator

_LOGGER = logging.getLogger(__name__)

FLAGS = (("buy_cheap", "Price cheap", "mdi:cash-check"), ("sell_low", "Sell price low", "mdi:cash-minus"))


def _ts(value: Any) -> datetime | None:
    try:
        n = int(value or 0)
    except (TypeError, ValueError):
        return None
    return datetime.fromtimestamp(n, UTC) if n > 0 else None


class RbgridFlag(RbgridSignalEntity, BinarySensorEntity):
    def __init__(self, coordinator: RbgridSignalCoordinator, key: str, name: str, icon: str) -> None:
        super().__init__(coordinator, key)
        self._attr_name = name
        self._attr_icon = icon

    @property
    def is_on(self) -> bool | None:
        v = (self.coordinator.data or {}).get(self._key)
        return None if v is None else bool(v)


class RbgridWindow(RbgridSignalEntity, BinarySensorEntity):
    """One cheap-window rule of the hub: on while the window is active."""

    _attr_icon = "mdi:clock-check-outline"

    def __init__(self, coordinator: RbgridSignalCoordinator, rule_id: int) -> None:
        super().__init__(coordinator, f"window_{rule_id}")
        self.rule_id = rule_id
        self._attr_name = self._window_name()

    def _window_name(self) -> str:
        w = self.coordinator.window(self.rule_id) or {}
        return f"{w.get('name') or f'Rule {self.rule_id}'} window"

    @property
    def available(self) -> bool:
        return super().available and self.coordinator.window(self.rule_id) is not None

    @property
    def is_on(self) -> bool | None:
        w = self.coordinator.window(self.rule_id)
        return None if w is None else bool(w.get("active"))

    @property
    def extra_state_attributes(self) -> dict[str, Any]:
        w = self.coordinator.window(self.rule_id) or {}
        return {"rule_id": self.rule_id, "active_until": _ts(w.get("active_until")), "next_start": _ts(w.get("next_start"))}

    @callback
    def _handle_coordinator_update(self) -> None:
        self._attr_name = self._window_name()  # a renamed rule renames the entity
        super()._handle_coordinator_update()


async def async_setup_entry(hass: HomeAssistant, entry: RbgridConfigEntry, async_add_entities: AddEntitiesCallback) -> None:
    hub = entry.runtime_data
    coordinator: RbgridSignalCoordinator = hub.signal
    known: set[str] = set()

    ent_reg = er.async_get(hass)
    prefix = f"{hub.mac}_window_"
    pruning = False

    def _registered_rule_ids() -> dict[int, str]:
        """``{rule id: entity_id}`` of every window entity this entry has in the registry (also stale ones)."""
        out: dict[int, str] = {}
        for ent in er.async_entries_for_config_entry(ent_reg, entry.entry_id):
            if ent.domain == "binary_sensor" and ent.unique_id.startswith(prefix) and ent.unique_id[len(prefix) :].isdigit():
                out[int(ent.unique_id[len(prefix) :])] = ent.entity_id
        return out

    async def _async_prune(candidates: dict[int, str]) -> None:
        """Remove the window entities of rules the hub no longer has (rule ids are never reused on 1.3.2+).

        ``get signal`` lists enabled rules only, so a rule that is merely switched off is looked up in ``rules`` first
        and kept (its entity stays, unavailable, until the rule is enabled again)."""
        nonlocal pruning
        pruning = True
        try:
            rules = await hub.async_get("rules")
            while isinstance(rules, dict) and isinstance(rules.get("data"), dict) and "rules" not in rules:
                rules = rules["data"]
            existing = {r.get("id") for r in ((rules or {}).get("rules") or []) if isinstance(r, dict)}
        except RbgridError:
            return  # hub offline or no rules section: nothing is removed on a guess
        finally:
            pruning = False
        for rid, entity_id in candidates.items():
            if rid in existing:
                continue
            if ent_reg.async_get(entity_id) is not None:
                ent_reg.async_remove(entity_id)
                known.discard(f"window_{rid}")
                _LOGGER.info("RBgrid %s: removed window entity %s (rule %s no longer exists)", hub.name, entity_id, rid)

    @callback
    def _sync() -> None:
        """Create the flags on the first signal and a window entity per rule as rules appear; drop deleted rules."""
        if not coordinator.data:
            return
        new: list[BinarySensorEntity] = []
        if "flags" not in known:
            known.add("flags")
            new.extend(RbgridFlag(coordinator, key, name, icon) for key, name, icon in FLAGS)
        live: set[int] = set()
        for w in coordinator.windows():
            rid = w.get("rule_id")
            if isinstance(rid, int):
                live.add(rid)
                if f"window_{rid}" not in known:
                    known.add(f"window_{rid}")
                    new.append(RbgridWindow(coordinator, rid))
        if new:
            async_add_entities(new)
        stale = {rid: eid for rid, eid in _registered_rule_ids().items() if rid not in live}
        if stale and not pruning:
            entry.async_create_background_task(hass, _async_prune(stale), f"rbgrid window prune {hub.name}")

    entry.async_on_unload(coordinator.async_add_listener(_sync))
    _sync()

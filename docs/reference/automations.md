# Automations and the WebSocket API

Part of [RBgrid for Home Assistant](../../README.md); the user guide is in [docs/](../README.md).

## Automations

- **Events:** trigger `event`, type `esphome.rbgrid_event`, filter `event_data: {kind: reverse_flow}`.
  `device_id` in the event is the hub device. Blueprint: `blueprints/automation/rbgrid/event_notify.yaml`.
- **Tariff zone:** the `Tariff zone` text sensor carries NIGHT / MORNING_PEAK / DAY / EVENING_PEAK /
  LATE_EVENING / WEEKEND / HOLIDAY / CRITICAL_PEAK; `Buy price` is the all-in price (fees + VAT).
- **Commands from automations:** the action `esphome.<device>_rbgrid_cmd` with field `command`
  (a JSON string) works from scripts too — see `RBGRID_CMD.md` in `rbgrid-esphome` for the
  command set.

## WebSocket API (for your own cards)

```
rbgrid/hubs                               → [{entry_id, device_id, mac, name, available, …}]
rbgrid/entities {entry_id}                → {hub: {Name → entity}, slots: {"1": {Name → entity}}}
rbgrid/call {entry_id, command}           → {ok, type, config_version, parts, elapsed_ms, data}
rbgrid/events {entry_id}                  → [{t, kind, level, message, seq, replay}]
rbgrid/subscribe_events {entry_id}        → stream
rbgrid/import_statistics {entry_id}       → {units: {"0100": {energy_in: n, …}}, errors: []}
```

`rbgrid/call` reassembles replies the device sends in parts (ESPHome caps an action response
at 5 KB) and returns the bare device reply in `data`; device errors come back as
`device_error` with the device's message.

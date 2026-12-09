# What Home Assistant shows when things go wrong

Part of [RBgrid for Home Assistant](../../README.md); the user guide is in [docs/](../README.md).

Measured on a test hub during a fault-injection run: a hub reboot shorter than ~30 s appears as a
sub-second `unavailable` blip about 30 s later (Home Assistant's ESPHome keepalive), so automations on
`unavailable` should not read the blip time as the outage time. On every reconnect all entities are
republished within 0.2 s; `Config version` passes through `unknown` for a few seconds (reconnecting,
not a lost configuration). `Modules online`, `Nodes online` and each point's `Online` sensor follow the
device within a second and make good blueprint triggers; the event stream carries the reason text.
Statistics stayed consistent across disconnects, an OTA rollback and serial resets.

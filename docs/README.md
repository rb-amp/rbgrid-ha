# RBgrid for Home Assistant — documentation

Part of [RBgrid for Home Assistant](../README.md).

## The guide

The same text as the Home Assistant pages on rbgrid.io, in reading order:

1. [Set up RBgrid in Home Assistant with ESPHome](esphome-setup.md) — from the board on your desk to the cost of one circuit.
2. [Points and modules](points-and-modules.md) — module addresses, the fields of a point, which points stay live entities.
3. [The panel, tab by tab](panel-tabs.md) — the seven tabs of the RBgrid Hub panel.
4. [The Energy dashboard, field by field](energy-dashboard.md) — which entity goes where, and what each wrong answer looks like.
5. [Nodes](nodes.md) — pairing from the panel, where a node's inputs land, a quiet node vs a quiet module.
6. [Automations](automations.md) — cheap windows, events and thresholds.
7. [FAQ](faq.md) — entities and slots, prices, history, updates.
8. [Build RBgrid into your own ESPHome configuration](esphome-own-build.md) — the component in a YAML of your own.

## Reference

Shorter notes for those who write their own cards or automations, connect their own price sensor, or read the measurements:

- [External prices and cheap windows](reference/prices.md) — the price-entity shapes the integration reads, the hub's 192-entry list, `rbgrid.set_prices` / `rbgrid.clear_prices`.
- [What Home Assistant shows when things go wrong](reference/outages.md) — reboots, reconnects, `unavailable` blips, statistics across outages, measured on a test hub.
- [Automations and the WebSocket API](reference/automations.md) — events, the tariff zone, commands from scripts, the `rbgrid/*` WebSocket commands for your own cards.
- [Development](reference/development.md) — deploying to a local Home Assistant, the layout of the component.

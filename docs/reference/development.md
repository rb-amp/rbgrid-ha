# Development

Part of [RBgrid for Home Assistant](../../README.md); the user guide is in [docs/](../README.md).

`./deploy.sh` copies the component into a local Home Assistant `/config` (Docker bind mount) and
restarts the container; `--no-restart` for panel-only (JavaScript) changes, `--dry-run` to look.

## Layout

```
custom_components/rbgrid/
  __init__.py        setup: hub object, panel + static files, hourly statistics import, Energy setup
  config_flow.py     wizard: zeroconf discovery, manual pick, options flow (price entity)
  prices.py          external prices: HA price entity → hub (every 15 minutes, after reconnect; packed to the hub's capacity)
  services.py        rbgrid.set_prices / clear_prices / command / import_statistics
  hub.py             RbgridHub: action call, parts reassembly, read cache, event buffer, entity map
  websocket.py       rbgrid/* commands
  history_import.py  series → external long-term statistics
  energy.py          Energy dashboard preferences
  panel/rbgrid-panel.js   the sidebar panel (plain web component, no build step)
blueprints/automation/rbgrid/event_notify.yaml
```

# External prices and cheap windows

Part of [RBgrid for Home Assistant](../../README.md); the user guide is in [docs/](../README.md).

## External prices (Nord Pool, ENTSO-e, Tibber, …)

The hub prices energy with its tariff plan. If you have a dynamic price sensor in Home Assistant,
open *Settings → Devices & services → RBgrid*, the gear icon in the hub's row, and pick it: the integration pushes the
sensor's price list to the hub, re-sends it every 15 minutes and after the hub reconnects.
Recognised shapes: `raw_today`/`raw_tomorrow` (Nord Pool and compatible), `prices_today`/
`prices_tomorrow`/`prices` (ENTSO-e), `data` (EPEX Spot, Tibber Prices, the community Nord Pool
template), `outlook_quarters`, any other attribute holding a list of `{start, price}` dicts, or the
plain state (one price, re-sent on change). The unit option covers currency/kWh, cents/kWh and
currency/MWh.

Since October 2025 the day-ahead markets publish 15-minute prices (96 a day). Every published
ESPHome image (rbgrid-esphome v1.2.0 and later) keeps **192 entries**, enough for today + tomorrow at
15-minute resolution, so the hub prices every 15-minute period exactly even with Home Assistant off.
Builds from before November 2025 keep 48; the integration notices (it reads the stored list back once per connection) and then
packs the list: the next 15-minute periods stay exact and the rest goes as hourly means until it fits
(about 4 h exact + 30 h hourly at 13:00). In both cases the list is re-sent every 15 minutes while
Home Assistant runs, and the hub falls back to the tariff plan beyond the list. A state-only
sensor (core Nord Pool, EnergyZero) gives the hub about two hours on its own — pick a sensor that
carries the list when the hub must price alone.

On the device the external price replaces the zone's energy rate for its time range; the plan's
fees and VAT still apply, so the `Buy price` entity stays the all-in price. The *External price*
card on the panel's Tariff tab shows what the hub holds ("not active — the tariff plan applies"
when nothing was pushed) and lets you clear it.

Actions for automations: `rbgrid.set_prices` (a list of `{buy, sell?, from, until}` or one price),
`rbgrid.clear_prices`, `rbgrid.command` (any `rbgrid_cmd` command, reply returned),
`rbgrid.import_statistics`.

## Cheap windows as entities

With a hub on dynamic prices the integration adds its own entities to the hub's device, refreshed
every minute and right after every price event of the hub:

| entity | meaning |
|---|---|
| `binary_sensor.<hub>_<rule>_window` — one per rule | on while that cheap window is active; attributes `active_until`, `next_start`, `rule_id` |
| `binary_sensor.<hub>_price_cheap` | the hub's "cheap" flag (buy price below the threshold you set) |
| `binary_sensor.<hub>_sell_price_low` | the hub's "sell low" flag |
| `sensor.<hub>_price_rank_today` | rank of the current buy price among today's periods (1 = cheapest); attributes `periods_today`, `rank_sell` |

The hub computes the windows and switches nothing; an automation in Home Assistant does — one state
condition on the window sensor, no templates. A second blueprint, *RBgrid — cheap window turns a
switch on and off*, ships in `blueprints/` for exactly that.

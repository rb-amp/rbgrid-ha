# RBgrid for Home Assistant

Home Assistant side of the **RBgrid hub on ESPHome**: the hub (ESP32 + rbAmp current modules and
ESP-NOW nodes) counts energy and money on the device; Home Assistant shows, configures and automates
it. One install, one wizard, no YAML.

What you get:

| Piece | What it does |
|---|---|
| **Sidebar panel `RBgrid Hub`** | Everything the RBgrid web app does: live overview, points (create / edit / rebind / delete), tariff plan editor, I2C modules and ESP-NOW nodes, hourly history charts, the device event log. Talks to the hub through the device's `rbgrid_cmd` action over Home Assistant's own ESPHome connection — no second connection, no credentials. |
| **Long-term statistics** | The hub's stored hourly energy and money per point are imported as external statistics `rbgrid:<mac>_<point>_{energy_in,energy_out,cost,revenue}` every hour. They show up in Energy dashboard pickers and statistics cards. |
| **Energy dashboard** | The wizard can fill the Energy dashboard: grid import/export from the hub's lifetime counters, cost and export value from the hub's own money sensors, load points as individual devices. |
| **Events** | Device event-log lines (`esphome.rbgrid_event`: reverse flow, module absent/restored, node online/offline, bus stuck, boot, tariff, firmware) buffered for the panel and usable in automations; a notification blueprint ships in `blueprints/`. Lines the device logged while Home Assistant was disconnected (boot, rollback, diagnostics) are read back after every reconnect, so the Events tab is complete. |
| **Prices tab** | The hub's own price loop, configured and watched from Home Assistant: primary and backup provider from the hub's catalogue (Energy-Charts, Nord Pool, EnergyZero, Octopus Agile, … or Home Assistant as a local source), bidding zone, spot formula and floors, sell-price mode; the price per 15-minute period as the hub books it (chart + table with provenance), the current rank and signal flags; **cheap windows** (threshold / cheapest periods of the day / cheapest before a deadline) that the hub computes and reports — automations in Home Assistant do the switching. A **Hub time** card sets the hub's time zone (POSIX string, one click to take Home Assistant's zone): a fresh hub runs on UTC, so tariff zones and daily windows would otherwise switch at UTC midnight. |
| **Hub health** | Uptime, reset reason, Wi-Fi signal, free memory and the running firmware image/partition on the Overview; after an OTA that the bootloader rolled back the panel says so. |

This integration is the hub's user interface in Home Assistant, not an optional extra. The hub's
entities (grid power, energy in/out, cost, prices, tariff zone, per-point power / current / energy /
cost) arrive through the ESPHome integration, which only carries the connection — but a fresh hub has
no points, so those entities read nothing until points exist, and points, modules and the tariff are
set up here, in the panel. See [The first point](#the-first-point-where-the-numbers-come-from).

## Requirements

- Home Assistant **2026.1 or later** (ESPHome action responses).
- The hub running the ESPHome build of RBgrid from
  [rb-amp/rbgrid-esphome](https://github.com/rb-amp/rbgrid-esphome) (v1.2.0 or later). The usual
  way is the **ready-made image** flashed from the browser — no YAML, no compiler; the steps are in
  that repository's `esphome/README.md` → *Install*. The hub then joins Home Assistant through the
  **ESPHome integration** (it is discovered automatically; one click **Add** on its card — no ESPHome
  add-on and no adoption in its dashboard needed).

  Only if you build the hub into your own ESPHome YAML do you add the component yourself (the
  entities and the `rbgrid_cmd` reference are in `esphome/README.md` and `esphome/RBGRID_CMD.md`):

  ```yaml
  external_components:
    - source:
        type: git
        url: https://github.com/rb-amp/rbgrid-esphome
        ref: v1.3.1   # the release tag of the image on your hub
        path: esphome/components
      components: [rbgrid]
  ```

## Install

RBgrid is **not in the HACS default list**: searching HACS for it finds nothing until you add the
repository yourself.

**HACS:** HACS → *Integrations* → ⋮ → *Custom repositories* → add `https://github.com/rb-amp/rbgrid-ha`,
category *Integration* → install **RBgrid** → restart Home Assistant.

**Manual:** copy `custom_components/rbgrid` into `<config>/custom_components/`, restart.

Installing only puts the code in place. The hub is added in the next step, the wizard, on
*Settings → Devices & services*, where the integration appears as **RBgrid**. The sequence is one
and the same whichever guide you follow: add the hub through the ESPHome integration → install RBgrid → run its wizard.

Issues and questions: <https://github.com/rb-amp/rbgrid-ha/issues>.

## Set up (the wizard)

1. The hub advertises itself on the network (mDNS). On *Settings → Devices & services* two cards
   appear: **ESPHome** (the device) and **RBgrid** (this integration). Add the ESPHome one
   first if it is not in yet — the RBgrid card waits for it. No RBgrid card (mDNS does not reach
   Home Assistant on every network, e.g. Docker bridge networks)? Use *Add integration → RBgrid*:
   it lists the hubs the ESPHome integration already has. Removing a hub does not make Home
   Assistant discover it again by itself: restart Home Assistant (or use *Add integration*).
2. Click **Add** on the RBgrid card (or *Add integration → RBgrid*; with one hub there is
   nothing to choose).
   (ESPHome's own "Name and assign" dialog lists the hub and its point slots — press *Skip and finish*, the
   names come from the points.)
3. Last step: tick **Configure the Energy dashboard with this hub** if you want it filled in
   (default on when the Energy dashboard is empty), and leave **Set the hub's tariff plan to Home
   Assistant's currency** on: the hub and Home Assistant must count in one currency (there is no
   conversion — the Energy dashboard labels the hub's numbers with Home Assistant's currency). The
   Tariff tab warns and offers a one-click fix whenever the two differ. Submit.
   The Energy box is ticked by default only when the Energy dashboard is still empty. If your grid
   is already there (a P1 / DSMR reader, a utility meter), leave it off: the setup keeps every
   source you have and adds the hub as a second grid connection, which counts the grid twice. Add
   the hub's load points as individual devices by hand instead — the grid stays the meter's.

Done: the **RBgrid Hub** panel is in the sidebar (also at `/rbgrid`), statistics import starts
within a minute, and the Energy dashboard shows the hub after the next full hour (statistics are
imported at hh:02).

## The first point (where the numbers come from)

The wizard ends with the panel open and twelve empty point names. That is normal: a fresh hub knows
no modules and has no points, and until a point exists nothing is measured. Two steps, both in the
panel:

1. **Network tab → the module.** In the *I2C buses* table press **Scan** on bus 0. The addresses
   that answer appear with their model and an **Add** button; press it, and the module is listed in
   the modules table as *present*. "Nothing found" means the module is not seen on the bus: check the
   four wires and the bus pins (ESP32 SDA 25 / SCL 26, ESP32-S3 SDA 8 / SCL 9) and that the module
   is powered — *Troubleshooting* in the package README has the rest. ESP-NOW nodes are not added
   here by hand: **Pair** in the ESP-NOW card, and the node creates its own points when it pairs.
2. **Points tab → Add point.** The button is enabled as soon as a module channel has no point yet
   (disabled otherwise, with the reason in its tooltip). The dialog asks for three things: the
   **sensor channel** (module, address, channel, the clamp it carries), a **name**, and the **role** —
   *Main supply* for the grid input (its import and export become the hub's grid totals and cost),
   *Device load* for a circuit, *Renewable source* or *Storage system* for generation and batteries.
   *Reuse a retired point* appears only when the hub holds deleted points whose history you may want
   to continue. **Save.**

What happens next: the hub creates the point at once, no restart. Its row on *Points* and *Overview*
shows power and current within seconds (the hub publishes slot values every 3 s), the integration
enables the slot's entities and its *Point N* sub-device a few seconds later, and energy and cost
count from that moment. Hourly rows appear on the *History* tab after the next full hour and go into
long-term statistics at hh:02; the Energy dashboard shows the hub from then on. **Edit** on the row
sets the rest: phase, rated power and breaker rating (for the overload hint), *invert sign* when the
clamp sits the other way round, and the **CT clamp model** on modules that allow it. Enter your rates
on the *Tariff* tab — until then the hub prices with its demo plan and the Overview says so.

On the 1.2.0 image, restart the hub once after you have created your points (its ESPHome device page
→ *Restart*): a point created at runtime books the last 15 minutes of each hour into the next hour
until the next boot. Live values and the lifetime counters are not affected, only the hourly history
rows; package images 1.3.1 and later book it correctly from the start.

Where to find things afterwards:

- **Panel:** sidebar *RBgrid Hub*, or the **Visit** button on the integration's own device
  (*Settings → Devices & services → RBgrid → 1 device*). The hub's ESPHome device page stays the
  ESPHome one — a device has one owner in Home Assistant — so the panel is linked from the RBgrid
  device, not from there.
- **Options** (external price sensor, Energy re-setup): *Settings → Devices & services → RBgrid*, the gear icon in the hub's row.
- **Firmware updates** (package images 1.3.1 and later): the hub itself checks the package's release
  manifest every 6 hours. A newer image appears as **Firmware** on the hub's ESPHome device page and
  under *Settings → Updates*, with an **Install** button — no ESPHome add-on, no computer. The
  Overview says which image and partition the hub is running, and whether the bootloader rolled an
  update back.
- **Removing the integration** removes the panel (a bookmark to `/rbgrid` then shows Home
  Assistant's plain "404: Not Found") and its own small device. The hub, its entities and the
  ESPHome integration stay — Home Assistant's standard warning "its devices and entities will be
  permanently deleted" refers to the RBgrid device only. Imported long-term statistics stay too.

## Entity ids

Home Assistant builds entity ids once, when the hub is first added, and point sub-devices come out as
`sensor.point_1_power` on current Home Assistant versions (a second hub gets `_2`). The panel and
the integration therefore address entities by **unique id and device** (`<MAC>/<device_key>/sensor/<Name>`),
never by entity id. In your own automations prefer device triggers or the entity picker over
typing ids.

## More

- [External prices and cheap windows](https://github.com/rb-amp/rbgrid-ha/blob/main/docs/prices.md) — a Home Assistant price entity pushed to the hub (Nord Pool, ENTSO-e, Tibber, …), and the hub's cheap windows as binary sensors for automations.
- [What Home Assistant shows when things go wrong](https://github.com/rb-amp/rbgrid-ha/blob/main/docs/outages.md) — reboots, reconnects, `unavailable` blips, statistics across outages.
- [Automations and the WebSocket API](https://github.com/rb-amp/rbgrid-ha/blob/main/docs/automations.md) — events, the tariff zone, commands from scripts, `rbgrid/*` commands for your own cards.
- [Development](https://github.com/rb-amp/rbgrid-ha/blob/main/docs/development.md) — deploying to a local Home Assistant, the layout of the component.

## License

MIT — see `LICENSE`. This integration contains no metering core; it talks to the hub over the
ESPHome API. The ESPHome package it pairs with, [rb-amp/rbgrid-esphome](https://github.com/rb-amp/rbgrid-esphome)
(core + component), is MIT as well. The standalone hub firmware in `rb-amp/RBgrid` (web app, MQTT,
node) is a different package under PolyForm Noncommercial 1.0.0; its licence does not apply here.

# Changelog

All notable changes to the RBgrid Home Assistant integration. Dates are the day the change reached the test
installation; versions follow `custom_components/rbgrid/manifest.json`.

## Unreleased
- Integration: the version Home Assistant sees comes from `manifest.json` instead of a constant that had stayed at 0.2.8 since that release — so the "RBgrid panel" service device now shows the installed version, and the panel script's cache key (`rbgrid-panel.js?v=…`) changes with every release. Until now a browser could keep the previous release's panel script after an update, until its cache expired or the page was hard-reloaded; if a tab looks like the old panel after this update, reload it once.

- Docs: the eight Home Assistant guide pages (install, points and modules, panel tabs, Energy dashboard, nodes, automations, FAQ, own ESPHome build) live in `docs/` — the same text as the pages on rbgrid.io — with an index in `docs/README.md` and a *Documentation* list in the README; the four reference notes (external prices, outages, WebSocket API, development) moved to `docs/reference/`, names unchanged.
- Panel, *Slot* column (package image 1.3.2 and later): **Give a slot** on a point without one (a new slot or a waiting one — the dialog names the point it belonged to) and **Take the entity off** on a point that has one, through the hub's `ha_slots` / `ha_slot` commands; a point without a slot shows why (no free slot, switched off, entity taken off), a switched-off point its slot. The dialog says the one thing the hub cannot prevent: the "Point N …" entities belong to the slot, so a waiting slot given to another circuit continues the deleted point's long-term statistics with that circuit. A point the hub lists in neither array (the voltage bus, an inactive point) takes no slot and gets no button. On hubs without the commands (images up to 1.3.1) the column stays a number.
- Panel, cheap windows: a new rule goes to the hub without an id — the hub gives one and never reuses it (image 1.3.2) — and the list is re-read after every save, so an edit always carries the id the hub assigned. Until now the panel invented `max + 1`, which a 1.3.1 hub accepted: after a delete the next rule could get the deleted rule's number, and an automation on that window switched its load on a window nobody pointed it at (reported 08.12).
- Cheap windows: the window entity of a rule the hub no longer has is removed from the entity registry (checked against `rules`, so a rule that is only switched off keeps its entity). Until now it stayed as an unavailable orphan, and an automation triggered on it fell silent without a trace.
- Panel, Network tab: **Change address…** on a present module (new address 0x51–0x5F that neither a configured module nor anything answering the bus scan uses — the hub checks the bus itself and refuses an address something answers at; the hub's `i2c` op `address`, no restart, the module stores it itself and its points keep their names, history and settings). Until now the second module could not be connected from Home Assistant at all: every module arrives at 0x50, and the move away from 0x50 existed only in the hub's web app and the command line.
- README, *The first point*: the first module at 0x50 is Module 0 of the hub's default configuration and is polled without Scan → Add (Scan is the check; Add registers an address the hub does not know); a new paragraph on the second module (Change address first, then wire and Scan → Add, one at a time).
- Panel, Edit point: no **Invert sign** checkbox on a point whose source is a Basic-line module (`line: basic` in `sensors`) — such a module measures consumption only, without direction, and the tick only turned the point's consumption into export booked at the sell price (hub firmware's reading, 08.12). A note in its place says so and says what does matter on such a module: the clamp's arrow towards the load, because a reversed clamp reads zero there and its energy is not counted. Points on STD modules and nodes keep the checkbox (a node input is hidden too once the hub reports its module line; until then the hub refuses with `BASIC_NO_INVERT` from 1.3.2 and the panel shows that reason). The same point's Edit offers no *Renewable source* / *Storage system* role (the hub itself accepts any role on any channel; the web app refuses these two on Basic channels, and the panel now does too).
- Panel, Prices tab: the Cheap windows hint no longer names an "MQTT signal" — the panel runs on the ESPHome image, which has no MQTT; a window reaches Home Assistant as a sensor and an event (08.12).
- Events: the hub's periodic bookkeeping lines ("hour persist …", "HOUR 0x… ec=…", "wifi: up assoc … | heap …") count as diagnostics in the live feed as in the replay, so the Events tab with *show diagnostics* off shows news, not a wall of hourly detail (seen on a 1.3.2 test image, where the firmware sends them as plain events).
- Hub health: the "rolled back to the previous image" flag was inferred from the same image md5 appearing on the other partition than the previous boot's, and once set it was never cleared — so re-flashing the same build to the other slot (or an old transition in the replayed log) showed a rollback that never happened (seen on a test hub, 09.12). The flag now resets with every boot and is set only by an explicit rollback line from the firmware; image, md5, partition, reset reason and boot number stay as read from the boot lines.
- Events / Hub health after a Home Assistant restart: the first replay of the hub's event log started at its oldest line and gave up after twenty pages, so on a hub with a long log the Events tab and the firmware facts (image, reset reason, boot number) showed a boot from days ago until a live line arrived. The replay now probes the end of the log first (the device reports the first line of its current boot) and starts there.
- Event replay after a reconnect: a read that timed out (the hub still settling, poor Wi-Fi) ended the replay for good, and a live line arriving past the last known one left the hole unread — so after a hub reboot the Events tab and the boot facts could stay at the previous boot. A failed replay is retried (30/60/90 s), and a live line that skips ahead triggers a replay of the gap.
- Integration: a slot given or taken off in the panel re-syncs that slot's entities (enabled with a point, disabled without) like a point delete does.
- Panel: the Delete confirmation and the *Reuse a retired point* texts said the point's hourly history stays on the hub's flash. It does not: the hub erases that point's history when it deletes the point (measured on a 1.3.1 hub, 07.12). The texts now say so; what stays is the long-term statistics Home Assistant has already imported. *Reuse a retired point* brings back the point's slug only: the numeric id is the hub's next free one (module points from 0x0100 upwards), so the statistics kept under a deleted point's id continue with whichever point gets that id next.
- Brand icon: the integration ships its own icon (`custom_components/rbgrid/brand/`, the site's header mark in the light and dark colours, 256 and 512 px). Home Assistant 2026.3 and later shows it instead of the grey "icon not available" square on the integrations list, the integration page, the discovered card and the setup dialog; the Marketplace card before the install still comes from the brands CDN.
- README: the install section names the **Marketplace** of Home Assistant 2026.11 and later (built in; it replaces HACS and removes a `custom_components/hacs` left behind): Settings → Marketplace → ⋮ → Custom repositories → Add from link → the repository URL → Install, with the one-time GitHub connection that adding from a link needs. HACS stays as the path for older Home Assistant.
- README: questions go to the shared RBgrid Discussions, bugs to this repository's Issues.
- Panel Overview: money totals with two decimals (sub-euro sums showed four).

## 0.2.10 — 2026-12-01
- Statistics import reads the hub's hour records through `history` (paged by record offset, energy and money joined by time stamp) instead of `series`: the device's `series` only looks at its newest 720 records before applying the time window, so the 0.2.9 backward paging never reached older hours and an import or a catch-up after a long stop stopped at 30 days. Now the whole stored ring comes in (about 60 days of hours on current images). Hubs without `history` keep the series window.
- Panel and log wording: "15-minute period" instead of "quarter"; code comments name the package release instead of a development build.

## 0.2.9 — 2026-12-01
- Panel Overview: the four KPI cards share one height; the Points table moves up and **Hub health** becomes one wide card at the bottom (values no longer wrap mid-word). One voltage row per distinct phase/channel instead of three identical "Voltage 1" rows in a single-phase home. Watts without decimals, amps with two, kWh with two decimals (one above 100 kWh).
- Statistics import pages backwards through the device's hourly series: one reply holds at most 720 rows (newest first), so after Home Assistant was off for more than 30 days the oldest hours of the gap were never fetched and stayed a hole in the long-term statistics; now up to 4 pages (120 days) are read per run.
- Panel: the Hub time card (time zone, one click from Home Assistant's zone) is shown on the Prices tab also on a hub without dynamic prices; until now such a hub had no place in the panel to set its time zone.
- Wizard and README: the Energy checkbox says what the setup really does (load points as individual devices, renewable points as solar, storage points as a battery) instead of "every point as an individual device" (loads only since 0.2.8).
- Points: the disabled *Add point* button on a hub without any module or node now says so ("No sensor channels yet: add an rbAmp module on the Network tab") instead of "every channel already has a point".
- README: install sequence in one place (HACS custom repository — not in the default list — then the wizard), the ready-made image before the YAML snippet, and a new section *The first point*: Network tab Scan → Add, Points tab Add point (sensor channel, name, role), what appears when, and the one-time restart on the 1.2.0 image.
- ESP-NOW node firmware from Home Assistant: every paired node that reports its image version gets an **update** entity
  ("<hub> Node XXXX" device, under the hub's RBgrid device). The installed version comes from the hub, the latest one
  from the manifest published with each RBgrid release (one image per chip); *Install* makes the hub download the image
  and send it to the node, with progress, and the result — confirmed, or the hub's reason for a failure — comes back to
  the Install call. Nodes on older firmware without a version get no entity. Option: an own manifest URL for self-hosted
  images. The Network tab shows the node's version and chip and the running update.
- Command channel bound to the hub's own ESPHome entry: the integration now calls the device's `rbgrid_cmd` action through
  ESPHome's client for that entry instead of guessing the `esphome.<name>_rbgrid_cmd` action by device name. After a
  re-flash under a new name (factory image, `name_add_mac_suffix`) ESPHome keeps the action under the old name, and two
  renamed hubs could end up sharing one action; the registered action remains the fallback on older cores.
- A sub-device whose point vanished outside the integration (re-flash, another UI) gets its plain "Point N" name back.
- Network tab: a module can be moved to another running I²C bus (ESPHome package 1.3.0, two buses).
- Point sub-devices are named after the point: the slot's device gets the point's name as its user-set name as soon as the point is bound (entity ids and history untouched), and "Point N" comes back when the slot is freed. A name you typed yourself is never overwritten.
- Energy dashboard setup adds renewable points as solar production (their "Energy out") and storage points as a battery (charge = "Energy in", discharge = "Energy out"), following the hub's direction convention; load points stay individual devices.
- "Price rank today" records statistics (state class measurement).
- Energy counters get direction names: on the hub "Grid Import", "Grid Export", "Grid Import Today", "Grid Export Today", "Import Cost", "Import Cost Today"; on a point, by its role, "Import"/"Export" (grid input), "Production" (renewable; its small "Energy in" becomes "Standby Draw"), "Charge"/"Discharge" (storage), "Consumption"/"Backfeed" (loads). Entity ids and history are untouched; a name you set yourself is kept.
- Ready for the component's Title Case names and kWh units: the panel and the Energy setup find entities whatever the spelling, and energy is shown correctly in Wh or kWh.

## 0.2.8 — 2026-11-11
- Energy dashboard setup adds only load points as individual devices: supply points (the grid input, also when split per phase), renewable and storage points are left out — they are the grid source or not consumption.
- Cheap windows as entities: a binary sensor per rule ("<rule> window", on while active, with `active_until` / `next_start`), "Price cheap" and "Sell price low" flags and a "Price rank today" sensor, on the hub's device, refreshed every minute and on every price event. New blueprint *cheap window turns a switch on and off*. Hubs without dynamic prices get none of these.
- Points: the Edit dialog offers the **CT clamp model** of the point's channel (models from the hub's own list) when the module allows it; the hub applies it at once or refuses with its reason (uncalibrated module). Until now this was only reachable through the `rbgrid.command` action.
- History / statistics import: 0-second and physically impossible series rows are skipped (a fresh hub once served a 0 s row with −2^40 Wh); the import already ignored 0 s rows, the panel's History table now does too.

## 0.2.7 — 2026-11-10
- A hub that answers `[code=STARTING]` — firmware refusing commands while its core is still coming up, typically in the first seconds after an OTA — is retried a few times instead of surfacing an error; the panel's text for the rare leftover case says to try again.
- Panel: "Reuse a retired point" lets you pick which deleted point the new one continues, from the list the device keeps (`point_tombstones`); the device reclaims a retired point only when its id is named, so the earlier checkbox had no effect. The edit dialog no longer offers it: a rename never changes a point's id.
- Point slots: the ready-made ESPHome configs create the 12 slot entities disabled; the integration keeps each slot's Name sensor enabled as a probe, enables a slot's entities (and sub-device) when a point takes it, and disables them again when that point is deleted or its ESP-NOW node is removed. Entities you disabled by hand are left alone.
- Actions: the field descriptions of `rbgrid.set_prices` (prices) and `rbgrid.command` (command) showed a translation error in Developer tools (braces in the text).
- Wizard: the final "is set up" text showed a translation error instead of the hub's name (missing placeholder).
- Re-flash / factory image: the hub's action is found under whichever ESPHome device name has it registered (the name stored at adoption or the live one), so a hub flashed under a new name keeps working without a Home Assistant restart.
- Energy dashboard setup drops this hub's stale point entries (a slot whose point was deleted or a reset hub kept its old name in the dashboard).
- README: discovery after removing a hub.
- The hub's name in the panel is the integration entry's title, so renaming the entry in Home Assistant renames the hub in the panel.
- A hub renamed over OTA (its ESPHome action keeps the old name until Home Assistant restarts) keeps working: the resolver remembers the last working name and, as a last resort, takes an unclaimed `esphome.*_rbgrid_cmd` action.
- `LICENSE`: MIT (owner decision 2026-11-10). Public repository `github.com/rb-amp/rbgrid-ha` (documentation / issue tracker in the manifest, HACS custom repository URL in the README); `codeowners` is not listed yet; the ESPHome component is referenced at `rb-amp/rbgrid-esphome` (its own MIT repository, with the `external_components` snippet in the README).

## 0.2.6 — 2026-11-10
- Pre-release code review (23 findings): a crash in the external-price capacity probe that failed entry setup with 15-minute price entities; the first statistics import / Energy setup / currency sync now run 45 s after setup on a running Home Assistant (they waited for the next hour); clearing a one-shot wizard option no longer reloads the entry; the Energy dashboard setup replaces only this hub's grid connection; event replay no longer duplicates lines that already arrived live; the ESPHome device is re-resolved by MAC at every setup (re-adoption safe, `ConfigEntryNotReady` until adopted); shared registrations moved to `async_setup`; malformed multi-part replies become device errors; background tasks are entry-bound and guarded; `rbgrid.set_prices` takes up to 192 entries and checks `until > from`; quieter logs for an offline hub; statistics import never guesses a currency; the panel escapes every device-provided value and checks link schemes.
- Also from the review: device rejections returned as a body (`ok:false`, HTTP-style `code` ≥ 400, `status: error`) are raised like action errors, with the device's code prefixed (`[code=…]`); point re-creation and rename recognise a retired name and offer `reuse` with the device's text kept; helpers for free sensors and dialog hints; consistent `metering_points` column; Network cache refreshed after point changes.

## 0.2.5 — 2026-11-10
- One currency: the wizard and the options flow can write Home Assistant's currency into the hub's tariff plan;
  the Tariff form shows Home Assistant's currency and warns with a one-click fix when the plan differs; the Prices
  form warns when a bidding zone's currency differs.
- Panel design pass after an independent UI/UX review (30 findings) and a second persona test (24 findings):
  Home Assistant 2026 look (theme-relative header, pill buttons, tinted badges and alerts, primary tabs), stacked
  tables and 40 px targets on phones, real-width charts with 1-2-5 ticks, units, now-marker, cheap-window shading
  and tap captions, Overview rebalanced (eyebrows, kWh/currency formatting, Hub health card, demo-plan alert), one
  date formatter, events capped with day groups, empty and offline states, history day groups and totals, rule
  dialog in household terms, 24-hour zone selectors, dialog close buttons, field-aware device errors, hex module
  addresses, per-phase voltages on three-phase hubs, `metering_points`, point re-creation with `reuse`.
- The panel refresh morphs the DOM instead of rebuilding it (no more page jump every 10 s).

## 0.2.4 — 2026-11-09
- Prices tab for the hub-owned dynamic prices: provider / backup / zone / formula configuration from the hub's
  provider catalogue, status and attribution, 15-minute resolved prices chart and table with provenance,
  cheap-window rules editor, signal thresholds, import peaks, hub time zone (POSIX, one click from Home
  Assistant's zone), Home Assistant price push card.
- Second and third hubs (test bench) supported through the hub selector.

## 0.2.3 — 2026-11-09
- External prices: the pusher probes the hub's capacity (192 entries on firmware d00a3e7+, 48 on older builds),
  packs long lists into hourly means only when needed, sends newest-first, re-sends every quarter hour.

## 0.2.2 — 2026-11-09
- External prices for 15-minute markets: more price-entity shapes (`data`, `outlook_quarters`, nested lists),
  per-MWh unit, quarter-hour re-push.

## 0.2.1 — 2026-11-09
- Entry points into the panel: a service device with a **Visit** link, wizard success text; sidebar "RBgrid Hub"
  with its own icon; panel polish from the first UI test (field help, in-panel confirmations, pins editor with
  validation, zone hours, currency labels, chart grid, load-vs-input hint); README on where things are and on
  removal.

## 0.2.0 — 2026-11-08
- External prices from a Home Assistant price entity (options flow, `rbgrid.set_prices` / `clear_prices`),
  `rbgrid.command`, `rbgrid.import_statistics`; event replay after every reconnect (`get events`), firmware
  image / partition / rollback detection, Hub health card; UI test fixes.

## 0.1.0 — 2026-11-08
- First version: wizard (zeroconf + manual), sidebar panel, `rbgrid/*` WebSocket commands, hourly statistics import
  into long-term statistics, Energy dashboard setup, event blueprint.

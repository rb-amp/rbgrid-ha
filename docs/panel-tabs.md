# The RBgrid panel in Home Assistant, tab by tab

Once the integration is installed, there is a new panel in your Home Assistant sidebar called **RBgrid Hub** — seven tabs, and everything the hub can be told is in them. This is the half of the path that configures: the hub measures and keeps its history whatever Home Assistant is doing, and the panel is where you decide what it measures and what it costs.

← [Points and modules](points-and-modules.md) — module addresses, the fields of a point, and which points stay live.
→ [The Energy dashboard, field by field](energy-dashboard.md) — once your circuits are in.

Not through the installation yet? [The whole way, from the board on your desk to the cost of one circuit](esphome-setup.md). Wondering what this gives you at all? [What RBgrid is as a Home Assistant energy monitor](https://www.rbgrid.io/home-assistant).

▶ The seven tabs in order, on screen: [step 4, the RBgrid panel tab by tab](https://www.youtube.com/watch?v=-qQiZ4Wl3xg) — about three minutes.

## Seven tabs, and what you do on each

Points and Tariff are where you set things up; Overview is the one you come back to. The rest you visit once, or when something has changed.

**Overview — the tab you come back to.** Grid power now; energy in and out for today and for the hub's lifetime; what it cost and what your exports were worth; the buy and sell price in force, everything included, and which tariff zone you are in. Your points are a table, in the order the panel shows them: slot, name, role, voltage — that column appears when the hub measures more than one — power, current, energy in, energy out, **what the circuit has cost since it started counting**, and a state badge for whether the module answering for it is present. Phase voltages and frequency are live here too. Overview is the reading tab: a Refresh button, and links into the tabs that set things.

![The panel's **Overview** tab: grid power now, energy and cost for today, the tariff zone, the points of a household — Main supply, Heat pump, Water heater, Car charger, Kitchen — and the **Hub health** card with uptime, modules answering and the image the hub runs.](https://www.rbgrid.io/assets/img/docs/shot-ha-tabs-overview-light-740.webp)

*Example figures: a household set into the page for the screenshot, the Hub health card included. Integration 0.2.11.*

**Points — where circuits are made.** Add a point on a free sensor channel; edit its name, role, phase, rated power, breaker size, and the sign on an STD point; change the clamp model where the module allows it, and the hub writes that choice into the module itself; move a point to a different channel; delete it. The **Slot** column shows which points Home Assistant holds as live entities.

![The panel's **Points** tab with its Slot column on hub firmware 1.3.2: Main supply and Kitchen hold slots and show **Take the entity off**, Heat pump has its entity off, Garden shed is switched off, and both show **Give a slot**.](https://www.rbgrid.io/assets/img/docs/shot-ha-points-slot-light-740.webp)

*Hub firmware 1.3.2 with integration 0.2.11. On firmware up to 1.3.1 the Slot column shows a number or a dash, with no buttons.*

🔴 **Deleting a point erases its history on the hub** — those hours are gone, and no interface reaches them again. Home Assistant keeps only what it has already imported into its statistics. On hub firmware up to 1.3.1 two more things pass to whoever comes next: the point's **number**, under which Home Assistant files long-term statistics, so a new circuit can inherit the readings of the one you removed; and its **slot**, which carries the Home Assistant entity with it, so automations and dashboard cards built on that entity start following a different circuit. From 1.3.2 the number is retired and the slot waits until you give it to a point.

⇒ Before you delete anything, look at where that point's entity is used. → [Points and modules](points-and-modules.md) carries the rest: the order for addresses, what each field is for, and how slots behave on each firmware.

**Tariff — what your energy costs.** Your plan goes in here: the currency (it will take Home Assistant's in one click), the hours your zones cover, the price you buy and sell at, tax, grid fee, other charges and VAT. A price pushed in from Home Assistant is shown here too, and cleared here.

![The panel's **Tariff** tab: a plan named «Home» from «My supplier», with its zones, prices, VAT and fees.](https://www.rbgrid.io/assets/img/docs/shot-ha-tabs-tariff-light-740.webp)

*Example figures: a test plan, its names changed for the screenshot. Integration 0.2.11.*

**Prices — market prices, cheap windows and the hub's clock.** [Switch on day-ahead prices](https://www.rbgrid.io/dynamic-prices): your provider and a fallback, your bidding zone, the formula that turns the raw price into yours, and what counts as cheap. Rules for cheap windows live here as well — a price threshold, the cheapest hours of the day, or the cheapest window that still finishes by a deadline. You can read the next prices in 15-minute periods and see where each came from. On a hub with peak-power accounting the **Import peaks (capacity tariff)** card shows the cycle day, the highest 15-minute power of the cycle and when it happened. The **Hub time** card is on this tab, and it is worth a look on a new hub: it holds the time zone, a button that takes Home Assistant's own, the POSIX string behind it, and the hub's local time as it stands. The hub's day — and with it the day-and-night zones of your tariff — begins at midnight in that zone.

![The panel's **Prices** tab, the **Cheap windows** card with one active rule, «Dishwasher below 0.26», and the signal thresholds under it.](https://www.rbgrid.io/assets/img/docs/shot-ha-auto-prices-rule-light-740.webp)

*A real window, opened by a price sent to a test hub. Integration 0.2.10.*

**Network — modules and wireless nodes.** 🔸 A second module starts here, and its address comes before the wire → [A second module needs its address first](points-and-modules.md#a-second-module-needs-its-address-first). What a node brings once it is paired → [Nodes in Home Assistant](nodes.md). Scan a bus and add the modules that answer; change the bus pins or move a module to the other bus; pair a wireless node, switch its inputs on or off, remove it. This is the tab a new module goes through before it can carry a point.

![The panel's **Network** tab, the **I2C buses and rbAmp modules** card: bus 0 up, «Found on bus 0» with a single module tag, and the modules table with **Change address…**.](https://www.rbgrid.io/assets/img/docs/shot-ha-points-network-one-module-light-740.webp)

*Example figures: a single module set for the screenshot. Integration 0.2.11.*

**History — the hub's own records.** Pick a point the hub keeps history for, a resolution from an hour to a year, and a range, and read the energy and the money straight off the hub, one row per period with a total for the whole range at the bottom. This is where you see what a circuit cost over a day, a week or a month, read straight from the hub's own records rather than from anything Home Assistant keeps. There is also a button to import the hub's hourly book into Home Assistant's statistics at once — everything it still holds — instead of waiting for the hourly import.

![The panel's **History** tab for a node point shown as «Workshop»: an hourly chart over 24 hours and the table of hours under it, mostly fractions of a watt-hour with one hour of 3.5 Wh.](https://www.rbgrid.io/assets/img/docs/shot-ha-tabs-history-light-740.webp)

*Real hours from a test hub's node point with almost no load on it. Integration 0.2.11.*

**Events — what the hub has been doing.** The hub's log, filterable, including the lines a node delivered after it reconnected.

![The panel's **Events** tab: the hub's log with diagnostics hidden, a node's MAC address masked, and one red line reporting a slow poll.](https://www.rbgrid.io/assets/img/docs/shot-ha-tabs-events-light-740.webp)

*The log of a test hub. The red line is a real slow poll, shown as the panel shows any failure. Integration 0.2.11.*

Settings of the integration itself — as opposed to the hub's — are where Home Assistant keeps them: *Settings → Devices & services → Integrations → RBgrid*, then the gear in your hub's row.

## What you get as entities

**Twelve of your points become live entities** — power, current, energy in and out, cost since it started counting, and whether the point is online. The energy entities are the cumulative kind the Energy dashboard takes directly, so it reads them as they are.

Every other point keeps measuring on the hub and reaches Home Assistant as hourly statistics instead, within the hub's history capacity — 49 points on every hub we sell — so it is on the Energy dashboard, without a live card. Which twelve, and what to do when they are taken: → [Which points Home Assistant keeps live](points-and-modules.md#which-points-home-assistant-keeps-live)

Per hub: the live picture — power now, prices in force, the tariff zone, the clock's state, how many modules and nodes are answering.

And the hub's own hourly record, imported into Home Assistant's long-term statistics as a series of its own for every point the hub keeps history for. That series is what makes the history survive a Home Assistant that was switched off.

**Reactive power and power factor do not reach Home Assistant.** The hub measures and stores both and returns them to a hub command — the integration's `rbgrid.command` action is how you ask. Frequency and phase voltages are live in the panel; the hub keeps hourly averages and extremes of voltage in its own records, and the panel shows no history for either.

## While Home Assistant was off

The hub carries on by itself: it keeps measuring, closes every hour and prices it with the tariff you gave it, and keeps the result in its own flash. When Home Assistant comes back, the integration asks the hub for what it missed and loads those hours into statistics — each hour in its own place, with the money the hub worked out at the time — and a stop comes back whole for as long as the hub still holds the hours, which is 60 days.

![Diagram on one time axis. Home Assistant is on, then off, then back. Through the gap the hub keeps measuring, closes every hour, prices it with your tariff and keeps it in its flash for 60 days. When Home Assistant is back, the integration asks the hub for what it missed, and the statistics get each hour in its own place, with the money the hub worked out at the time, for every point the hub keeps history for. The Energy dashboard draws one tall catch-up hour, because it reads the live entities; the day's and the month's totals come out right.](https://www.rbgrid.io/assets/img/docs/diag-ha-tabs-ha-was-off-740.webp)

One detail people find for themselves: the Energy dashboard reads the live entities, so it draws the gap as a single catch-up hour. The day's and the month's totals come out right, and the hour-by-hour shape of that day is in the hub's own series in statistics.

A restart of the hub itself is shorter and takes care of itself: its entities go unavailable for a few seconds and come back, and the statistics close up behind them.

## When the hub is offline

The panel says so plainly: the chip at the top turns offline, the live values become dashes, each list waits with a line explaining why, and the buttons are disabled until the hub answers. Your points, your history and your settings stay where they are, and the panel picks the hub up again by itself when it comes back.

In Home Assistant, every entity of an offline hub goes unavailable; each point also has its own Online entity, so an automation can watch one circuit rather than the whole hub.

**Hub health** — the card on Overview that says why: uptime, the reason for the last restart, Wi-Fi signal, free memory, and which image the hub is running, including the line that tells you it rolled back to the previous one after a failed update.

## Automations

Four actions come with the integration: push prices to the hub, clear the pushed prices, run any hub command and get its answer back, and import statistics on demand. The hub's own ESPHome device adds a command action of its own, and the hub's events arrive in Home Assistant as events you can trigger on.

Two blueprints are yours to import: one notifies you of the hub's events, the other switches something on and off with a cheap window. [They live in the integration's repository](https://github.com/rb-amp/rbgrid-ha) — Settings → Automations → Blueprints → Import, with the link to the file.

The whole of it — the window as a sensor, every kind of event, a threshold on one circuit, and what to check when a window behaves oddly — has its own page. → [Automations](automations.md)

If the price already lives in Home Assistant — your own integration, your own template — you can push it to the hub instead of letting the hub fetch it, and the hub will price your energy with it.

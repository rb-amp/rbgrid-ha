# Automations: cheap windows, events and thresholds

The hub tells Home Assistant **when** electricity is cheap, and Home Assistant switches the load. You write the rule once on the hub; the hub applies it to the prices it has, and the answer arrives in Home Assistant as a sensor that turns on when the window opens and off when it closes. An automation built on that sensor runs your water heater, your charger or your dishwasher in the cheap hours, with no timer of yours.

The same works on anything else the hub reports: a circuit's power crossing a threshold, or one of the hub's events — a module gone quiet, a node off the air, flow running backwards.

← [The panel, tab by tab](panel-tabs.md) · [The Energy dashboard](energy-dashboard.md)

▶ The window, the switch and the load, on a real bench: [step 7, the hub says when, Home Assistant switches](https://www.youtube.com/watch?v=GwL9fl-r-5k) — about two minutes.

## A cheap window is your rule

Windows are rules you write on the panel's **Prices** tab: card **Cheap windows** → **Add rule** → a name and a **Rule type**, the fields for that type, **Enabled**, **Save**. The hub holds up to eight rules. Three kinds:

- **a price below a level** — *below a price* in the panel: the window opens at or below one price and closes at or above another, so a price hovering near one number does not flicker it on and off;
- **the cheapest periods in a span** — the cheapest few periods within a stretch of time you choose;
- **the cheapest periods before a time** — for a load that has to be done by a certain hour.

They work on an ordinary two-zone tariff as well as on market prices. On zones the window stands in the same place every day; on market prices it moves with tomorrow's prices.

![The panel's **Prices** tab, the **Cheap windows** card. One rule: Dishwasher below 0.26, rule type «below a price», conditions «≤ €0.2600 / ≥ €0.3000», state «active until 06:30», with Edit. Under it the signal thresholds «"Cheap" when buy below 0.26» and «"Sell low" when sell below», and Save.](https://www.rbgrid.io/assets/img/docs/shot-ha-auto-prices-rule-light-740.webp)

*A real window, opened by a price sent to a test hub. Integration 0.2.10; the tab is the same in 0.2.11.*

**Rename a rule or change its threshold freely — the automation keeps working. Delete a rule and create a new one, and pick the window again in your automation.** The window's sensor belongs to the rule's number, not its name: renaming changes the label you read, while the sensor's id keeps the name the rule had when it was first created. A recreated rule can take a different number — or, on firmware up to 1.3.1, the old one back, and then a sensor whose id still carries the old rule's name follows the new rule. [What each case looks like](#when-a-window-behaves-oddly).

The same tab holds the **Hub time** card. The hub's day — and with it a "cheapest hours of the day" window and the zones of your tariff — begins at midnight in the zone shown there. If no zone is set, the card says so in as many words.

![The **Hub time** card: the time zone set, the button «Use Home Assistant's zone», the POSIX string CET-1CEST,M3.5.0,M10.5.0/3, and the local time on the hub.](https://www.rbgrid.io/assets/img/docs/shot-ha-auto-hub-time-light-740.webp)

*Integration 0.2.10; the card is the same in 0.2.11.*

## The blueprint that does it

The integration brings a blueprint called **RBgrid — cheap window turns a switch on and off**. Installing the integration leaves the blueprints to you: import this one in one click — [import the blueprint](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2Frb-amp%2Frbgrid-ha%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Frbgrid%2Fwindow_switch.yaml) — or through *Settings → Automations → Blueprints → Import* with [its file](https://github.com/rb-amp/rbgrid-ha/blob/main/blueprints/automation/rbgrid/window_switch.yaml). Then give it two things: the window, and the thing to switch. A switch, a light, a fan or an input boolean. Save, and it is done; there is nothing to write.

When the window closes, it switches back.

**There is an option to invert it:** the target is then switched **off** while the window is active and back on when it ends — for a load that must make way during the cheap hours, say a pool pump that pauses while the car charger uses them. Without inversion, a *below a price* rule already keeps a load on in the cheap hours and off in the dear ones.

![The blueprint **RBgrid — cheap window turns a switch on and off**, opened after import. Its own description: «Turns a switch (or light, fan, input_boolean) on while a cheap window of the RBgrid hub is active and off when it ends. The hub computes the window from its prices and only reports it (binary sensor "<rule name> window"); the switching is done here, by this automation.» Two fields — Cheap window set to «Boiler window · RBgrid Hub», What to switch set to «Heater · Kitchen · Water heater» — and the Invert switch, off, with the line «Turn the target off while the window is active (and on when it ends)».](https://www.rbgrid.io/assets/img/docs/shot-ha-auto-blueprint-light-740.webp)

*Integration 0.2.11. Example figures: the names were set for the screenshot.*

### The second blueprint, and the one trap in it

**RBgrid — notify on hub events** does what its name says: it notifies. Its default list of event kinds covers hardware and connection — reverse flow, a module gone missing or back, a node offline or online, a stuck bus, firmware, failures.

Price events are not in that default list, and adding them yourself has a cost: the `price` kind carries every price event, each successful fetch included, so you will hear about all of them, not only the windows. To act on windows, use the window's sensor instead.

## What to listen to

Each rule becomes one sensor:

```
binary_sensor.<hub>_<rule>_window
```

In the picker it reads like *RBgrid Hub d020c0 Dishwasher below 0.26 window*. It carries `rule_id`, `active_until` and `next_start` as attributes. While a window is open, `active_until` says when it ends and `next_start` is empty; while it is shut, `next_start` says when the next one begins. Both are in UTC, so a window the panel shows as *active until 06:30* on a hub in Central Europe reads `05:30:00+00:00` here.

![Home Assistant's *Developer tools → States*, filtered to the window: `binary_sensor.rbgrid_hub_d020c0_dishwasher_below_0_26_window`, state **on**, attributes `rule_id: 1`, `active_until: 2026-12-08T05:30:00+00:00`, `next_start: null`, and the friendly name «RBgrid Hub d020c0 Dishwasher below 0.26 window».](https://www.rbgrid.io/assets/img/docs/shot-ha-auto-window-entity-light-740.webp)

*The same window as above, while it is open. Integration 0.2.10.*

**It reacts at once, and the window itself moves on the hub's time.** When a window opens or closes, the hub sends an event and the integration updates the sensor in the same moment — measured at 30 to 42 milliseconds. What decides the moment is the hub: it checks its rules on its own tick, so a window opens **within half a minute** of the period boundary. That half-minute belongs to the hub, not to Home Assistant, and for a water heater it makes no difference.

![Diagram of the delay chain. On the hub: a period boundary — a 15-minute price period starts — then the hub's rule tick sends the event esphome.rbgrid_event; this part takes within half a minute, measured from a price change at 5.5 s and 16 s, because the hub checks its rules on its own tick. In Home Assistant: 30–42 ms later the window sensor turns on or off, and in the same moment the automation's trigger fires — milliseconds, because Home Assistant reacts as soon as the event arrives.](https://www.rbgrid.io/assets/img/docs/diag-ha-delay-chain-740.webp)

**Writing your own trigger?** A state trigger on the window's sensor is the right one — the blueprint uses exactly that, and it is no slower than the event. Subscribing to the event instead gains nothing, and the event only reaches Home Assistant while the API connection is up.

The picker also offers two of the integration's flags, **Price cheap** and **Sell price low**, set by the levels on the Prices tab. You can put either in the blueprint's window field, but they are plain flags rather than windows: true while the price right now is at or under the level, with no gap between on and off and no planning ahead. A price hovering at the level switches the load back and forth; a window with its two prices does not.

## Three triggers the hub gives you

**1. A window's sensor** — on when the window opens, off when it closes. The cheap-electricity automation, as above.

**2. One of the hub's events.** They arrive as `esphome.rbgrid_event` the moment they happen, with one of these kinds:

`reverse_flow` · `module_absent` · `module_restored` · `module_poll_fail` · `bus_stuck` · `node_online` · `node_offline` · `node_disabled` · `boot` · `tariff` · `firmware` · `price` · `diag` · `fail` · `event`

The last two are general: `fail` for the hub's failures, `event` for the rest.

The kind is in the event's `kind` field, at the top level of its data, so a trigger filtered by it reacts to just the one you name:

```yaml
triggers:
  - trigger: event
    event_type: esphome.rbgrid_event
    event_data:
      kind: node_offline
```

Two variations are worth knowing. Filter on `level: fail` instead, and one trigger catches every failure the hub reports. With more than one hub, add the hub's `device_id` next to `kind`.

![Home Assistant's *Developer tools → Events*, listening to `esphome.rbgrid_event`. One event shown: under `data`, the fields `device_id`, `kind: price`, `level: event`, `message: 'price: window ''Dishwasher below 0.26'' on until …'` and `seq`, then `time_fired`.](https://www.rbgrid.io/assets/img/docs/shot-ha-auto-events-light-740.webp)

*A window opening, as it arrives in Home Assistant. Captured on a test hub.*

Peak power has no event: peaks are recorded on the hub, and they stay there.

**3. A circuit's power over a threshold** — a numeric-state trigger on that point's power. The hub refreshes it several times a second and reports it every few seconds, so the automation fires within a few seconds of the jump.

**This one needs a live entity**, and Home Assistant holds twelve: they go to the first twelve points you create. A circuit without one simply is not in the list when you build the trigger — only its hourly statistics are, and those do not move every few seconds. So decide which circuits you want to trigger on before you create the thirteenth. → [Which points Home Assistant keeps live](points-and-modules.md#which-points-home-assistant-keeps-live)

**And the entity belongs to a slot, not to a circuit.** On firmware up to 1.3.1, when a slot changes hands — after you delete a point, or switch a node's input off — the trigger on that entity starts firing on the circuit that gained the slot, and switches your load by its readings. Before you free a slot, look at which automations use its entity, and point them where you mean once it has changed hands. → [How slots behave on each firmware](points-and-modules.md#which-points-home-assistant-keeps-live)

## Actions the integration adds

| Action | What it does |
|---|---|
| `rbgrid.set_prices` | **Set external prices** — send prices to the hub; each entry replaces the zone's energy rate for its range, and the plan's fees and VAT still apply. For a price that already lives in Home Assistant. |
| `rbgrid.clear_prices` | **Clear external prices** — the tariff plan applies again. |
| `rbgrid.command` | **Send a command** — one command object to the hub, with the reply reassembled from its parts. |
| `rbgrid.import_statistics` | **Import history into statistics** — the hub's stored hourly history into long-term statistics, now. |

A command goes in the `command` field as an object, and its arguments sit inside a nested `data` — leave that wrapper out and the hub answers *missing 'data'*. Measured on a test hub, moving module 0 to address `0x51`:

```yaml
action: rbgrid.command
data:
  command:
    cmd: set
    section: i2c
    data:
      op: address
      module: 0
      addr: "0x51"
```

The ESPHome device has an action of its own besides these, `esphome.<hub>_rbgrid_cmd`, which takes the same command as a string. It belongs to the device, so look for it under the device, not in the integration's list.

**If you send rules with `rbgrid.command` yourself, give each one its number.** On firmware up to 1.3.1 the hub numbers rules without one by their position, so deleting a rule from the middle moves every rule after it — and their window sensors move with them. The panel numbers its rules, so this only concerns your own scripts.

## Two channels, and how fast each one is

Measured on image 1.3.1:

| Channel | Rate | What goes on it |
|---|---|---|
| Readings | measured in 200-millisecond windows, published to Home Assistant every 3 seconds | power, current, energy in and out |
| Events | at once, without waiting for the next publish | reverse flow, a module gone quiet or back, a node gone or back, a stuck bus, a window opening or closing |

The value in an entity is the latest 200-millisecond window, not an average of three seconds, and it arrives every three seconds even when nothing changed. A node's point can be a second older: a node sends once a second.

The hub measures more than it publishes. Reactive power and power factor stay on the hub, and it returns them to a command — `rbgrid.command` — rather than as entities, so an automation cannot trigger on them directly.

## When a window behaves oddly

### It did not open

1. **Did the prices for that stretch arrive?** This is the most common one, and the hub's log says so.
2. **On a price-below-a-level rule, are its two prices far enough apart?** The one that opens the window and the one that closes it need a gap; equal prices make the window flicker, and a gap too wide keeps it shut.
3. **Look at the Hub time card** on the Prices tab. A hub without a zone runs on UTC, and its day and its daily windows start at UTC midnight.
4. **Which price actually applied?** If the price source failed, the plan's rate stood in.
5. **Was the rule deleted and created again?** If the deleted rule was not the last one, the window's sensor went *unavailable*, and a trigger waiting for *on* never arrives.

There is also the night tomorrow's prices came late — a window that looks wrong and is right. → [When it didn't open and you expected it to](https://www.rbgrid.io/blog/cheap-windows-the-hub-tells#when-it-didnt-open-and-you-expected-it-to)

### It switched the load on when it should not have

The same cause with the other outcome. **On firmware up to 1.3.1**, if the rule you deleted held the highest number, the new rule takes that number back — and the automation you built earlier follows the new rule's window, switching your load by a window you never pointed it at.

**One action fixes both:** open the automation and pick the window again. From firmware 1.3.2 the hub hands out rule numbers itself and never gives a deleted rule's number to a new one.

## What the hub leaves to you

- **Home Assistant does the switching.** The hub reports, and the automation acts.
- **The rule is the plan.** It describes which periods qualify, and the hub applies it — the choice of what runs when is your automation's.
- **Windows follow the buy price.** For export the signal is **Sell price low**.
- **Windows need the hub's clock.** The hub places the hours once its time is synchronised.

## See also

- [Points and modules](points-and-modules.md) — which points stay live, and why that matters for triggers
- [Nodes in Home Assistant](nodes.md) — a node going offline is one of the events
- [The Energy dashboard, field by field](energy-dashboard.md)
- [Home Assistant FAQ](faq.md#automations)

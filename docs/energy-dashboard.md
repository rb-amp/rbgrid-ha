# The Energy dashboard, field by field

This is the map for **RBgrid for ESPHome**: which of the hub's entities goes in which field of Home Assistant's Energy dashboard, and what each wrong answer looks like on screen.

The wizard fills it for you when your dashboard is still empty — the tick appears on its own — with the hub and the points that exist at that moment. Points you create later join when you run the dashboard offer again (*Settings → Devices & services → RBgrid → ⚙ → Set up the Energy dashboard*; it replaces only this hub's connections) or when you add them by hand. With a dashboard that already has history, or one that already has a grid source, you fill the fields by hand. [Both routes are on the install page](esphome-setup.md).

**On the standalone firmware with MQTT the names are different** — *Energy In*, *Cost (Total)* and so on. → [MQTT broker → Home Assistant discovery](https://www.rbgrid.io/webapp/docs/mqtt#home-assistant-discovery) has the full list and which sensors the dashboard wants.

## Which entity goes in which field

▶ The whole thing done on screen, field by field: [step 5, the Energy dashboard filled with RBgrid](https://www.youtube.com/watch?v=r5m9lw4RaDM) — about five minutes.

| Field (Home Assistant 2026.11) | What to pick | Unit |
|---|---|---|
| **Energy imported from grid** | the hub's **Grid Import** | kWh\* |
| **Energy exported to grid** | the hub's **Grid Export** | kWh\* |
| Entity with the total costs | the hub's **Import Cost** | your currency |
| Entity with the total compensation | the hub's **Export value** — the one name the integration leaves as it was | your currency |
| Individual devices → **Device energy consumption** | a load point's **Consumption** — that one only | kWh\* |
| **Solar production energy** | a **Renewable source** point's **Production** | kWh\* |
| Energy charged into the battery | a **Storage system** point's **Charge** | kWh\* |
| Energy discharged from the battery | a **Storage system** point's **Discharge** | kWh\* |

**\* The unit comes in two kinds, and neither is a fault.** Package image 1.2.0 published **Wh**, 1.3.1 publishes **kWh**, and Home Assistant keeps the first unit it ever saw for an entity. Imported statistics are always Wh. The dashboard converts either way.

In older guides and articles these two fields are called *Grid consumption* and *Return to grid*. Same fields, earlier Home Assistant.

**Pick the lifetime entity, not the daily one.** *Energy in today* resets at midnight and does not belong in the dashboard.

## One circuit, two names

A point that has a Home Assistant slot appears in the picker **twice** — once as the image's own entity, once as the statistic the integration imported from the hub's hourly book. For a point named *Heat pump*:

```
Heat pump Consumption              the entity
RBgrid Hub Heat pump Energy in     the imported statistic
```

Without the integration installed, the same entity reads *Point 1 Energy in* instead — the integration is what renames it by what the circuit does.

**Add both and you count that circuit twice.** So when you see two rows for one circuit, take the one that reads **Consumption** — or **Grid Import** for the hub — and leave the one that reads *Energy in*.

**And the exception that matters:** a point **without** a slot has exactly one row in the picker, the imported statistic, and it is named *"… Energy in"*. For that circuit this row is the right one and the only one. The rule above is about the case where there are two.

Flat names — *Energy in*, *Energy out* — mean the integration is not installed. With it, every entity is named by what the circuit does.

![Diagram in three panels. One circuit, two names: a point with a Home Assistant slot shows up in the picker twice — Heat pump Consumption, the entity, take this one; RBgrid Hub Heat pump Energy in, the imported statistic, leave it, because adding both counts it twice. The hub's total is the sum of your supply points: a supply point feeds Grid Import, which goes in «Energy imported from grid»; load points go in «Individual devices», and the supply point never does, because it would count the whole house a second time. A point without a slot has one row in the picker, RBgrid Hub … Energy in — take it, it's the only one.](https://www.rbgrid.io/assets/img/docs/diag-ha-energy-two-names-740.webp)

A point without a slot reaches the dashboard only while the hub keeps history for it. → [Which points stay live, and what the thirteenth gets](points-and-modules.md#which-points-home-assistant-keeps-live)

## The hub's total is the sum of your supply points

**Grid Import** is not a separate measurement: the hub adds up the points whose role is *Main supply*. With one supply point, the hub's total and that point are the same numbers — so put **one** of them in the grid field, never both.

**Individual devices takes load points only.** Putting a supply point there counts your whole house a second time, next to the grid figure that already contains it.

With your own meter as the grid source — a P1 or DSMR reader — leave it as the grid, and add your RBgrid load points as individual devices. Your supply point then goes nowhere: the meter already carries it.

## What you see, and which field is wrong

The symptom is one line in the legend of **Individual devices detail** — *"Over-reported consumption −NN kWh"* — with grey negative bars under it. Three different mistakes produce it:

1. **A load point in the grid field.** The devices add up to more than the grid figure they are compared against.
2. **The grid reads zero.** No point has the *Main supply* role, so Grid Import — the sum of your supply points — stays at zero, and every device counts as over-reported.
3. **A supply point among the individual devices.** The grid is counted twice, once in its own field and once as a device.

![The Energy dashboard in a dark theme. **Totals**: RBgrid Hub d020c0 Grid Import 0 kWh, Grid Export −0 kWh, Grid total 0 kWh. **Individual devices detail**: coloured bars for Heat pump, Car charger, Kitchen and Water heater, with grey bars below zero, and in the legend «Untracked consumption 0 kWh» and «Over-reported consumption −38.47 kWh».](https://www.rbgrid.io/assets/img/docs/shot-ha-energy-grid-zero-dark-740.webp)

*The grid reads zero, so every device counts as over-reported. The line to look for is the last one in the legend. Example figures: a simulated household on a test hub.*

![The Energy dashboard with «Kitchen Consumption» — a load point — set as the grid source: the Electricity chart and the Totals card.](https://www.rbgrid.io/assets/img/docs/shot-ha-energy-wrong-entity-dark-740.webp)

*A load point in the grid field. Example figures.*

A healthy screen says *"Untracked consumption"* with a small positive figure instead:

![Individual devices detail on a healthy dashboard: the device bars with «Untracked consumption 3.93 kWh» in the legend, and no over-reported line.](https://www.rbgrid.io/assets/img/docs/shot-ha-energy-untracked-dark-740.webp)

*Example figures.*

In the video this line is called a banner. It is a line in the legend, under the chart.

**Check it yourself after you fill the fields:** that legend line is the signal. Home Assistant's validator checks the unit, the device class, the state class and that the entity is recorded; which counter goes in which field is your choice, and the arithmetic shows it.

### A device that counts a different circuit

The fourth symptom is the quiet one: a device in **Individual devices** keeps growing under its old name, while its figures start to look like a different circuit — because that is exactly what they are.

The cause is a slot that changed hands. The Home Assistant entity belongs to the **slot**, not to the circuit. On hub firmware up to 1.3.1 a freed slot passes to the next point without one — after you delete a point, or switch a node's input off — and the entity with that number starts reporting the new circuit. From firmware 1.3.2 a slot changes hands only when you give it.

Check the **Slot** column on the panel's Points tab to see who holds that number now, then decide which circuit you want on the dashboard:

- **The circuit that gained the slot.** The entity is already counting it; rename the entity so its name says so.
- **The circuit that lost it**, if it still exists — a node input you switched off, for instance. It now reaches Home Assistant as hourly statistics, so in **Individual devices** replace the old row with its statistic, *RBgrid Hub … Energy in*.

Either way, the entity's long-term series keeps both circuits: the hours before the change belong to the old one, the hours after to the new, and nothing splits them. Read that stretch knowing it.

## Before you fill anything in

- **Your points exist and your tariff is in.** The money fields fill from the tariff, so they wait for it.
- **Set Home Assistant's currency to your tariff's currency, and read past the EUR label on the entity.** Image 1.3.1 labels its money entities EUR whatever your plan is in, but the figures are your tariff's, never converted — so a home on another currency sees EUR on the entity and the right figures on the dashboard, signed with Home Assistant's currency. The field accepts an entity with any label, and Home Assistant does not compare them, so this one is on you: *Settings → System → General → Currency*.

![Home Assistant's Energy settings, the Electricity grid section, with the hub's cost entity in place and no warning anywhere on the page.](https://www.rbgrid.io/assets/img/docs/shot-ha-energy-currency-no-warning-dark-740.webp)

*Measured with Home Assistant's currency set to PLN and the hub's entity labelled EUR: the settings show no warning at all. The currency itself is a general setting and does not appear on this page.*
- **A currency changed later applies from that moment on.** The lifetime total goes on adding the new money to the old, in two currencies at once; the hub logs a note about the label and leaves the figures alone. Choose the currency before the money starts counting.
- **A field needs `device_class: energy` and `state_class: total` or `total_increasing`.** Every RBgrid energy entity has both.

## Why the first bars are late

The entities move on the boundaries of 15-minute periods, so a point created at :20 gets its first watt-hours at :30, and the bar for that hour appears when the hour closes. [The install page says the same where you first watch the numbers arrive](esphome-setup.md#10-watch-the-numbers-arrive).

## See also

← [The RBgrid panel in Home Assistant, tab by tab](panel-tabs.md)

The dashboard is the last step of the path. From here the reference pages stand on their own, in any order:

- [Nodes in Home Assistant](nodes.md) — circuits that are not on the hub's own wires
- [Automations](automations.md) — cheap windows, events, and a threshold on one circuit
- [Build your own ESPHome image](esphome-own-build.md)
- [Home Assistant FAQ](faq.md) — short answers, with the measurement behind each

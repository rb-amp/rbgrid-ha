# Points and modules in the RBgrid panel

Following the install guide you measured one circuit (step 8). The rest are the same move, repeated — and this page is what that move holds; then go back to the [install, steps 9–12](esphome-setup.md#9-put-the-clamps-on-the-circuits) for the clamps, your tariff and the first cost. The page covers where modules get their addresses, what the three fields of a point decide, and which of your points Home Assistant keeps as live entities.

← [Set up RBgrid in Home Assistant with ESPHome](esphome-setup.md) — the install guide, if you have not been through it yet.

Already have your circuits and want the tour of the panel instead? → [The panel, tab by tab](panel-tabs.md)

▶ On screen first: [step 3, points and modules in the panel](https://www.youtube.com/watch?v=qNUE6mSmzGw) — about two minutes.

## Your first module is already there

The hub ships configured for one module at address `0x50`, and that is the address every rbAmp module leaves the factory with. So the module you wired on the table is being read already, with no step of yours.

**Panel → Network tab → the I2C buses card → Scan** on bus 0 is how you confirm it. Everything answering on the bus is listed on one line after *Found on bus 0*, and your module shows there as a tag naming its module number. It is in the table below too — bus, address, model, firmware, point count, and the state *present*. Its inputs are the sensor channels you will build points from.

![The panel's **Network** tab, the **I2C buses and rbAmp modules** card. Bus 0, pins SDA 8 / SCL 9, state up; bus 1 not configured, down; each with Scan and Change pins. «Found on bus 0» shows a single green tag, «0x50 BASIC-UI1 · Module 0», and no Add button. Below, the modules table: module 0, bus 0, address 0x50, model BASIC-UI1, 1 point, present, and a **Change address…** button.](https://www.rbgrid.io/assets/img/docs/shot-ha-points-network-one-module-light-740.webp)

*Integration 0.2.11. Example figures: a single module was set for the screenshot.*

A **channel** is one physical input of a module. A **point** is one channel you decided to measure, with a name and a role of its own. → [Sensors, units and what happens near a channel's limit](https://www.rbgrid.io/docs/rbgrid-concepts-sensors-units)

## A second module needs its address first

Every rbAmp module arrives at `0x50`, and two modules cannot share an address. So the order has three steps, and the address comes before the wire:

1. **Move the module that is already there.** Network tab → the modules table → **Change address…** → pick a free address from the list → **Save**.

![The **Address of module 1** dialog: bus 0, current address 0x51 · BASIC-UI1, the New address list set to 0x55, and under it the line «Every new rbAmp module arrives at the factory address 0x50, and two modules cannot share an address. Move this module to a free one before you connect the next module to the same bus. The module stores the new address itself; its points keep their names, history and settings.» Buttons Cancel and Save.](https://www.rbgrid.io/assets/img/docs/shot-ha-points-change-address-light-740.webp)

![After Save: the line «Address saved — the module answers there now», and the modules table with module 1 at 0x55, present.](https://www.rbgrid.io/assets/img/docs/shot-ha-points-address-saved-light-740.webp)

*Integration 0.2.11. Both from a real address change on a test hub.* The module stores the new address itself, and its points keep their names, their settings and their history. Measured on firmware 1.3.1: a module moved from one address to another and back answered again twelve seconds later, with its point, its name, its role, its rating and its hourly history all as they were, and no restart needed.
2. **Wire the new module**, with the hub switched off while you work on the bus.
3. **Scan, then Add.** The new module answers at `0x50`, and an address the hub does not know yet is the one that gets a button, naming the module it found at `0x50`.

![Diagram: the address comes before the wire. Step 1, the module already on 0x50 moves to 0x51 with Change address…, and its points keep their names, settings and history. Step 2, the new module is wired with the hub switched off and answers at 0x50, now free. Step 3, Scan, then Add: the known module shows as a tag, the unknown address gets the button. Beside it, crossed out: both wired at once, two modules on 0x50, which cannot share an address.](https://www.rbgrid.io/assets/img/docs/diag-ha-points-address-first-740.webp)

One module at a time. The panel says the same thing in the dialog: *"Every new rbAmp module arrives at the factory address 0x50, and two modules cannot share an address. Move this module to a free one before you connect the next module to the same bus. The module stores the new address itself; its points keep their names, history and settings."*

**Change address…** is in the panel from integration version **0.2.11**. The hub has always taken the same instruction as a command, so on 0.2.10 you move a module with the integration's **Send a command** action. In *Developer tools → Actions*:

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

`module` is the one that is already there — `0` for the module the hub ships configured. The address takes a string like `"0x51"` or the number `81`; the string is what you will recognise in the table. The hub answers `status: ok` with the whole I2C state, so you see the new address in `modules[]` straight away, and no restart is needed. Two refusals are worth knowing: *"0x52 is already taken on bus 0"* means pick another, and *"module 0 is not present"* means the hub is not reading that module at all.

🔸 Without the integration there is a second route: the ESPHome device's own `esphome.<hub>_rbgrid_cmd` action, where `command` takes the same object **as a string**. → [The actions the integration adds](automations.md)

Once the addresses are apart, Basic and STD modules answer the same scan, each from its own. The clamps and the wiring stay exactly as they are when an address changes.

## A point: three fields, and the one that decides things

**Points tab → Add point.** The form asks three things and nothing else: the **sensor channel**, a **name** you will recognise, and a **role**.

**Add point** stays greyed while every channel already has a point — the panel says so above the list, and points to the Network tab to connect another module.

![The **Add point** form: Sensor channel, Name «Heat pump», Role, and the line «No retired points».](https://www.rbgrid.io/assets/img/docs/shot-ha-points-add-point-light-740.webp)

*Integration 0.2.11. Example figures: the channel was shown as free for the screenshot.*

The role is the one that changes what the hub does with the circuit. The list holds ten roles; these four decide the most:

- **Main supply** — where the house meets the grid. This is what gives the hub its whole-house totals.
- **Device load** — one appliance, or one circuit behind it.
- **Renewable source** — something that generates.
- **Storage system** — a battery, which charges and discharges.

Every point is priced on its own, whatever its role, so a single **Device load** is enough to see what that appliance costs you.

**Renewable source and Storage system need a module that measures direction.** From integration 0.2.11 the panel leaves those two out of the list for a point on a Basic module and says why: *"Renewable source and Storage system need a module that measures direction (STD line); this point's module measures consumption only."* Your current role stays selectable, so a point that already carries one keeps it — but a Basic module cannot measure what a source does, and generation on it is not counted. Move that circuit to an STD channel to measure it properly.

![The **Role** list open for a point on a Basic module: eight roles, without Renewable source and Storage system, and the line «Renewable source and Storage system need a module that measures direction (STD line); this point's module measures consumption only».](https://www.rbgrid.io/assets/img/docs/shot-ha-points-roles-basic-light-740.webp)

![The **Role** list open for a point on an STD module: all ten roles, Renewable source and Storage system among them, and no line under the list.](https://www.rbgrid.io/assets/img/docs/shot-ha-points-roles-std-light-740.webp)

*Integration 0.2.11. Above, a point on a Basic module; below, a point on an STD module behind a node.*

## The clamp model — worth a look before you save

The clamp model comes from the module itself and is printed beside each channel in the list. It is what scales the amps, so a point saved against the wrong model reads wrong from its first second — and on a Basic module the clamps are the ones you chose when you ordered. Where the module allows it, **Edit** changes the model later.

![The **Sensor channel** card cut to Source, Module and Channel, with the clamp model «SCT-013-030, 30 A» next to input I0.](https://www.rbgrid.io/assets/img/docs/shot-ha-points-ct-model-light-740.webp)

## What Edit holds

The form asks three things; the point holds more. Open a point and **Edit** carries the rest, each field with the panel's own line under it saying what it is for:

- **Phase** — which phase or phases the point measures.
- **Rated power, W** — the appliance's nameplate power. The panel says it plainly: *used for the overload hint, not for measuring*. Nothing you put here changes a reading.
- **Max current, A** — the rating of the breaker protecting the circuit, used for the same overload hint.
- **CT clamp model** — the clamp on this channel; the hub recalculates with the new model at once. It needs a calibrated module, and on any other the hub refuses and says so. A node's input has no such field: behind a node the panel has no clamp to show.
- **Short name** and **Group** sit in the form as well. The panel describes both in terms of the hub's own web app — tiles, and points summed together there.
- **The sign** — which way the flow is counted. This one behaves differently on the two module families, and the rest of this section is about it.

![The panel's **Edit** dialog for a point named «Heat pump» on a Basic module, ID 0101. Fields: Name, Short name, Role «Device load» with the line «Renewable source and Storage system need a module that measures direction (STD line); this point's module measures consumption only», Phase «L1», Rated power, W «6900» with «Nameplate power — used for the overload hint, not for measuring», Max current, A «30» with «Breaker rating — used for the overload hint», Group «0», CT clamp model «SCT-013-030, 30 A». In place of a sign checkbox, the line «This module measures consumption only, so there is no sign to invert. Mount the clamp with its arrow towards the load: on this module a reversed clamp reads zero and its energy is not counted.» Buttons: Delete, Cancel, Save.](https://www.rbgrid.io/assets/img/docs/shot-ha-points-edit-basic-light-740.webp)

![The panel's **Edit** dialog for a point on an STD module behind a node, named «Garage». Fields: Name, Short name, Role, Phase, Rated power, W, Max current, A, Group — and the **Invert sign** checkbox with the line «Tick when the clamp is mounted the other way round and the point shows negative power while consuming». There is no CT clamp model field: behind a node the panel has no clamp to show.](https://www.rbgrid.io/assets/img/docs/shot-ha-points-edit-std-light-740.webp)

*Integration 0.2.11. Above, a point on a Basic module; below, a point on an STD module behind a node. Example figures: the names were set for the screenshots.*

**On an STD module the sign is a setting.** A clamp mounted the other way round is fixed in the form with **Invert sign**, and from that moment direction, energy in and out, and the money all follow. What the hub has already booked stays as it was booked: a 15-minute period is filed by the state of the setting when that period closes.

A three-phase STD-U3I3 on the hub's own bus can be grouped into one point for all three phases, and then the box flips the whole point — every phase together. If only one of its clamps is on backwards, turn that clamp around rather than ticking the box.

**On a Basic module the direction is set at the wire:** mount the clamp with its arrow towards the load. A Basic module meters consumption, so a clamp mounted the other way round reads **zero** — the hub marks those hours `REVERSE_LOST` — and turning the clamp is the fix. From hub firmware 1.3.2 a Basic point has no sign setting, on the hub's own bus and behind a node alike: the hub turns the setting down, and the panel shows the arrow rule in place of the checkbox. → [A Basic module behind a node](nodes.md#a-basic-module-behind-a-node)

**Ticked Invert sign on a Basic point before 1.3.2?** From the update the hub stops applying it, so the point reads right from then on. Every period, hour, day and month that closed while the box was on keeps that consumption in Energy out, at your sell price, and the lifetime counters keep it too, because they only grow. **Home Assistant's own totals you can correct by hand:** *Developer tools → Statistics →* **Adjust sum** on each affected statistic — energy in, energy out, and the cost — at the hour the mistake began, by the amount it moved. The totals come right; the hourly graph for that stretch does not, because the whole correction lands in the one hour you pick.

## Which points Home Assistant keeps live

Home Assistant holds **twelve** of the hub's points as live entities. That number is the same on every hub — the statistics chip changes how many points keep **history**, which is a separate allocation, not how many reach Home Assistant alive.

The twelve go to the first twelve points you create, in the order you create them. So **make the circuits you want to automate or watch live first**: that advice costs nothing and saves a step on any version.

Every other point keeps measuring, and the RBgrid panel shows it live like any other, with its History. Triggers on its watts and a device page come with a live slot. It reaches the Energy dashboard through hourly statistics within the hub's history capacity: 49 points on a hub with the statistics chip — every hub we sell carries it — and 12 on a self-built board without it.

History and live entities are two separate allocations, so on a board without the chip a point can also be live in Home Assistant with **no history on the hub** — fine while it runs, but after an outage there is nothing for the hub to fill the gap from.

**The Slot column tells you who has one.** What it lets you do depends on your hub's firmware:

![The panel's **Points** tab on hub firmware 1.3.2: five points with their Slot column — Voltage «—», Main supply «1» with **Take the entity off**, Heat pump «— entity off» with **Give a slot**, Kitchen «3» with **Take the entity off**, Garden shed «— switched off» with **Give a slot**. Above the table: «Every sensor channel already has a point. Connect another rbAmp module (Network tab) to add one.»](https://www.rbgrid.io/assets/img/docs/shot-ha-points-slot-light-740.webp)

*Hub firmware 1.3.2 with integration 0.2.11 — the buttons in the Actions column come with this release. On firmware up to 1.3.1 the column shows a number or a dash and has no buttons.*

- **On hub firmware up to 1.3.1** the slot is the hub's choice. The column shows a number or a dash, and there is nothing to press.
- **From hub firmware 1.3.2, with integration 0.2.11,** the column gives and takes slots: **Take the entity off** for a point that has one, **Give a slot** for a point that can take one. The dialog lists free slots as `new`, and a slot freed by a deleted point as `waiting — was point 0100 …`, with the warning that a waiting slot carries the deleted point's statistics.

**Up to firmware 1.3.1, freeing a slot means deleting a point** — and deleting a point erases its history on the hub, irreversibly. If your twelve are already taken, "create them first" is no help: the choice is between a live entity for the new circuit and the record of an old one.

**And a slot takes its entity with it.** The Home Assistant entity belongs to the slot, not to the circuit. When a slot passes to another point, the entity with that number starts reporting the new circuit: automations fire on its readings, and the Energy dashboard keeps counting under the old name. So before you free a slot, look at where its entity is used — in your automations and on your dashboard. Once the slot has changed hands, the entity follows the circuit that gained it: rename it so its name says so, or, to keep the circuit that lost the slot, use that circuit's hourly statistic in its place. The entity's long-term series keeps both circuits either side of the change, and nothing splits them. → [A device that counts a different circuit](energy-dashboard.md#a-device-that-counts-a-different-circuit)

![Diagram, on hub firmware up to 1.3.1: before, Heat pump holds slot 3 and Garage has no slot. Heat pump is deleted and its history erased; slot 3 passes to Garage. In Home Assistant the entity of slot 3 now reports Garage — automations fire on its readings and the Energy dashboard keeps counting under the old name. Rename it: its name now has to say Garage. Heat pump's past hours stay in this entity's history, and nothing splits them. From firmware 1.3.2 a freed slot waits for you to give it.](https://www.rbgrid.io/assets/img/docs/diag-ha-points-slot-takes-entity-740.webp)

## Deleting a point

A live point never has its slot taken away, and nothing is pushed out to make room. Deleting is your decision, and the panel's own Points section spells out what it costs: the history goes, and on firmware 1.3.1 the point's number is reused and so is the slot. From 1.3.2 a freed slot waits for you to give it to someone, and a new point never takes a deleted point's number. → [Points, on the panel page](panel-tabs.md#seven-tabs-and-what-you-do-on-each)

## Next

With your circuits in, the panel is the place you come back to. → [The panel, tab by tab](panel-tabs.md)

And to see them on Home Assistant's own chart: → [The Energy dashboard, field by field](energy-dashboard.md)

Short answers to what comes up: → [Home Assistant FAQ](faq.md)

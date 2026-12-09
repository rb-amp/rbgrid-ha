# Nodes in Home Assistant

A node is a second board that measures beyond the reach of the hub's wires, and sends its readings over the air. On the Home Assistant route it works like the wired ones: its inputs arrive as points, in the same list as the wired ones, priced by the same tariff.

This page is what differs on that route — pairing from the panel, where a node's inputs land, the limits that bind first, and how to tell a quiet node from a quiet module.

**Which node to get.** A node is a board of its own with its own rbAmp module — one that measures voltage, so its circuits book energy. A **Node 2** on an ESP32-S3 carries up to eight modules and 16 inputs and takes its updates from the hub over the radio; a node on a classic ESP32 carries four inputs and is updated over USB.

Everything about the node itself is on its own page: → [Nodes: wiring, firmware, keys and moving to another hub](https://www.rbgrid.io/webapp/docs/nodes)

← [Points and modules](points-and-modules.md) · [The panel, tab by tab](panel-tabs.md)

▶ Pairing and the points arriving, on screen: [step 6, a node in Home Assistant](https://www.youtube.com/watch?v=B8FQ9_z-N_o) — about two minutes.

## Pairing, from the panel

**Network tab → Pair (3 min).** The button opens a window and counts it down; power the node on inside that window and it joins. **Cancel pairing** closes the window early.

![The panel's **Network** tab, the **ESP-NOW nodes** card during pairing: «Pairing open, 179 s left», the button **Cancel pairing**, and one node already paired, its MAC address masked.](https://www.rbgrid.io/assets/img/docs/shot-ha-nodes-pair-light-740.webp)

*Captured on a test hub inside a real pairing window; nothing joined. Integration 0.2.11.*

You pair once. After that the node reconnects to the hub by itself whenever it comes back.

![Diagram: Pair (3 min) opens a window that counts down for three minutes and closes on its own or with Cancel pairing. A node powered on inside the window joins; one powered on after it closes does not — press Pair again. The node that joined is listed under Network, and its inputs arrive as points, with no restart. You pair once; after that the node reconnects by itself.](https://www.rbgrid.io/assets/img/docs/diag-ha-nodes-pairing-740.webp)

The same thing is available as an action for automations, through the ESPHome device's own `esphome.<hub>_rbgrid_cmd`.

## Where a node's inputs land

Its inputs arrive as points the moment pairing finishes, with no restart. They take free live slots by themselves, in the same list as the wired ones, while any of the twelve is unused; from there a node's point is just a point: give it a name and a role, put it on the dashboard, and it is priced by the same tariff as the rest.

Add a module to that node later, and its inputs turn up on their own.

## The limits that bind first

Four different numbers apply, and a node is where you meet them:

| Limit | Number | What it counts |
|---|---|---|
| Nodes per hub | **6** | the hub's registry of nodes |
| Points per hub | **up to 64** | the hub's own points and every node's inputs together |
| Points with history | **49** with the statistics chip · **12** without | a separate allocation, handed out in the order of the point list |
| Points with a live Home Assistant entity | **12** | the same on every hub |

![Diagram: four limits on one scale. Points per hub, up to 64, the hub and every node together. With history, 49 with the statistics chip, 12 without it. Live entities in Home Assistant, 12, the same on every hub. One Node 2, up to sixteen inputs, can take all 12 live slots on its own. Nodes per hub, 6, the hub's registry of nodes. History and live entities are separate allocations.](https://www.rbgrid.io/assets/img/docs/diag-ha-nodes-four-limits-740.webp)

The last two are separate allocations, and on a board without the statistics chip that has a consequence: past twelve points, a point can be live in Home Assistant with **no history on the hub**. Its live values are fine, but after an outage there is nothing for the hub to fill the gap from.

**The twelve go first, and one node can take them.** A Node 2 carries up to sixteen inputs, so a single node can fill every live slot on its own.

**Before you buy a node for a hub that already measures twelve circuits,** know what its inputs will get:

- **On hub firmware up to 1.3.1** a node's input becomes a live entity only in place of a wired point — and freeing that slot means deleting the wired point, which erases its history on the hub. The choice is between a live entity for the new circuit and the record of an old one.
- **From firmware 1.3.2, with integration 0.2.11,** you take the entity off a wired point with a button and give its slot to the node's input, and both keep their history.

If your hub is new, the advice is simpler and holds on any firmware: create the circuits you want to automate or watch live first, on a node or on the wire.

**And the thirteenth?** It measures, shows live in the RBgrid panel and keeps its History. To trigger on its watts, give it one of the twelve live slots. Within the hub's history capacity — 49 points on every hub we sell — it reaches the Energy dashboard through hourly statistics; a self-built board without the statistics chip holds history for 12. → [Which points Home Assistant keeps live](points-and-modules.md#which-points-home-assistant-keeps-live)

**A node's input can be switched off; a point on the hub's own bus cannot.** On firmware up to 1.3.1 that makes a node input the one kind of point you can take out of Home Assistant without deleting it, so its history stays. You switch it off where you configure the node's inputs: the panel's **Network** tab. → [How slots behave on each firmware](points-and-modules.md#which-points-home-assistant-keeps-live)

## Switching a node off for maintenance

Switch a node off and back on, and its inputs return to the slots they had — so your automations and dashboard carry on. Measured on hub firmware 1.3.1: within seconds of the node going off its inputs were empty, and within seconds of it coming back every input was in its own slot again, and stayed there.

That holds as long as nothing took those slots while the node was away. **On firmware up to 1.3.1, on a hub with more points than slots,** a freed slot passes to a point that had none within seconds, and the node's inputs come back into whatever is free. There, check your automations and the dashboard after switching a node back on. From firmware 1.3.2 a switched-off point keeps its slot.

## A quiet node, or a quiet module?

A node can go quiet — out of range, out of power. Its points stop carrying live values, and their **Online** entity goes off.

A module that stops answering on the hub's own bus looks exactly the same on the point. (A module that goes quiet **behind** a node that still answers shows on its points alone: their Online goes off while Node Offline and Module Missing stay clear.) The difference lives on the hub, which carries two problem entities with names: **Module Missing** and **Node Offline**. So when a circuit goes blank, look at the hub — it has already named which of the two it is. **Hub health** on the Overview tab shows the same from the hub's side.

![The hub's device page in Home Assistant, rows of its Sensors card: Import Cost, Import Cost Today, **Module Missing — Problem**, **Node Offline — OK**, Provider price.](https://www.rbgrid.io/assets/img/docs/shot-ha-nodes-problems-rows-light-740.webp)

*Captured on a test hub where one module of the configuration is not answering, so Module Missing shows a problem while every node is online.*

**A point whose source went quiet keeps its slot.** Its live values go unknown, and the slot stays with it until you move it: from 1.3.2 with **Take the entity off** on the Points tab, up to 1.3.1 by deleting the point or switching a node's input off. A node input switched off on 1.3.2 keeps its slot too; one that was switched off before it ever had a slot can be given one on the Points tab.

## When the link is poor

Judge the link by behaviour, where the node stands: pair the node where it will live, with its load running, and watch for about ten minutes. In Home Assistant the signs of a marginal link are its points' **Online** entities flipping and **Node Offline** coming and going on the hub — the hub calls a node offline after a short silence. If that happens, move the node, or the hub, a little, and watch again.

A node out of range and a node without power look the same from the hub's side. → [Checking the link, with the counters behind it](https://www.rbgrid.io/webapp/docs/nodes#checking-the-link)

## A Basic module behind a node

A Basic module meters consumption only, wherever it sits: mount its clamp with the arrow towards the load. From hub firmware 1.3.2 a reversed clamp on a Basic behind a node reads 0 and is flagged reversed, exactly as on the hub's own bus; its energy is not counted while it lasts, and turning the clamp is the fix. (On 1.3.1 the live watts behind a node showed a figure, with the energy uncounted all the same.)

**On a Basic point the arrow is the whole setting, behind a node too.** From hub firmware 1.3.2 the hub takes no sign setting on a Basic point, wherever the module sits, and a box ticked before the update stops being applied: the point reads right from the update on. Periods booked before it stay as they were. → [What Edit holds](points-and-modules.md#what-edit-holds)

## Updating a node

A **Node 2** — the ESP32-S3 node that came with package 1.3.1 — gets an update entity of its own in Home Assistant, named `<hub> Node XXXX`. Press **Install** and the hub hands the new image to that node over the radio, with the progress shown as it goes; the panel's Network tab lists each node's version and chip.

An older node, on a classic ESP32, carries four inputs and takes its firmware over USB — worth knowing when you choose between the two. → [Updating the hub and its nodes](esphome-setup.md#keeping-the-hub-up-to-date)

## See also

- [Points and modules](points-and-modules.md) — addresses, the fields of a point, and which points stay live
- [The Energy dashboard, field by field](energy-dashboard.md)
- [Automations](automations.md) — a node going offline is one of the hub's events
- [Home Assistant FAQ](faq.md)

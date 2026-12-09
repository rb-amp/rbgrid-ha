# Home Assistant FAQ

## Entities and slots

**One of my circuits is missing in Home Assistant. Why?**
Home Assistant holds **twelve** of the hub's points as live entities, and they go to the first twelve
points you create. From hub firmware 1.3.2 with integration 0.2.11 you move them yourself, with the
Points tab's Slot column; up to 1.3.1 the hub hands them out and the panel shows who has one. Every
other point keeps measuring on the hub and reaches the **Energy dashboard** through its hourly
statistics, within the hub's history capacity.
→ [Which points Home Assistant keeps live](points-and-modules.md#which-points-home-assistant-keeps-live)

**A module dropped out. Does its point give up the slot?**
It keeps it. The point holds its slot while its live values go unknown, and the slot stays with it
until you move it: from 1.3.2 with **Take the entity off**; up to 1.3.1 by deleting the spare point or
switching off a node's input.

**How many points does the hub hold, and how many keep history?**
Up to **64** points in all, the hub's own and its nodes' together. History is a separate
allocation: **49** points on a hub with the statistics chip — every hub we sell carries it — and **12** on a
self-built board without it. The two allocations are independent, so on a chipless board a point can be live in
Home Assistant with no history at all.

**I deleted a point. Where is its history?**
Deleting erases the point's history on the hub for good. Home Assistant keeps the hours it had
already imported into its long-term statistics, and they stop growing there. To keep a point's
history, take its entity off instead (from 1.3.2; up to 1.3.1, switch off a node's input).

**A slot changed hands. Why does one Home Assistant entity now show a different circuit?**
The live entity belongs to the **slot**. When a slot passes to another point, the entity with that
number carries the new circuit from then on, and Home Assistant's long-term statistics hold both
circuits under one name. From 1.3.2 a slot passes only when you give it; up to 1.3.1 a freed slot
goes to the first point that has none. Rename the entity when a slot changes hands, so the history
you keep names its circuit.

**I deleted a point and made a new one. Why does it show someone else's energy?**
Home Assistant files a point's long-term statistics under its number. Up to firmware 1.3.1 a
deleted point's number goes to the next point you create, so the new point continues the old one's
series. From 1.3.2 every point gets a number of its own.

## The Energy dashboard

**Which entity goes in a field — the one saying "Energy in" or the one saying "Consumption"?**
→ [One circuit, two names](energy-dashboard.md#one-circuit-two-names)
With the RBgrid integration installed, the names tell you the role: the hub reads **Grid Import** and
**Grid Export**, a load point reads **Consumption**, the supply point (*Main supply*) reads **Import**. Flat
*Energy in* and *Energy out* mean the integration is not there. Where a circuit shows **two** rows,
take the one with the role name. Where it shows only one, that row is the imported statistic and it
is the right one.

**The dashboard says "Over-reported consumption". What do I check?**
→ [What you see, and which field is wrong](energy-dashboard.md#what-you-see-and-which-field-is-wrong)
Three things, in this order: a load point sitting in the grid field; a grid that reads zero because
no point holds the *Main supply* role; or the supply point added to *Individual devices* as well as
the grid, which counts the grid twice.

**Home Assistant did not warn me. Does it check at all?**
Its energy validator checks units, device class, state class and whether the entity is recorded; the
choice of counter is yours. The role name on each row tells you which one to take — **Grid Import**
for the grid, **Consumption** for a load — and the legend line *Over-reported consumption* is the
signal that a field holds the wrong one.

## Time and money

**My daily totals start at the wrong hour.**
Until the hub is given a time zone it runs on UTC, so its day — and the word *today* on every screen
— begins at the wrong hour. Set it on the **Hub time** card, which takes Home Assistant's zone in
one click. Already-closed days stay as they were filed, and zone prices for those hours are not
recalculated.

**The money entity says EUR and my tariff is in another currency.**
The label is fixed when the image is built; the figures come from your tariff plan and are never
converted. Home Assistant labels the dashboard's money with its own currency, so euro figures can
appear under another sign. Keep one currency in the hub's tariff and in Home Assistant — nothing
warns you if they differ.

## Nodes

The whole of it, on the Home Assistant route: → [Nodes in Home Assistant](nodes.md)

**My Basic point reads zero while that circuit is clearly running. What fixes it?**
Turn the clamp around on the wire, arrow towards the load. A Basic module meters consumption only:
the hub sets a negative reading to zero and marks those hours `REVERSE_LOST`. From 1.3.2 a Basic
point has no sign setting, so the arrow is the whole setting. On an STD module, which meters both
directions, **Invert sign** in the point's Edit is the remedy.

**I ticked Invert sign on a Basic point before 1.3.2. Does the update put my history right?**
From the update the hub stops applying the box, so the point reads right from then on. The periods,
hours, days and months that closed while it was on keep that consumption in **Energy out**, booked as
revenue at your sell price instead of cost at your buy price. The lifetime counters keep it too,
because they only grow, and nothing on the hub rebooks a closed period.

**Home Assistant's own totals you can correct by hand.** *Developer tools → Statistics →* **Adjust
sum** on each affected statistic — energy in, energy out, and the cost — at the hour the mistake
began, by the amount it moved. The totals come right; the hourly graph for that stretch does not,
because the whole correction lands in the one hour you pick. The hub's own book stays as it was.

**A circuit went blank. Is it the module or the node?**
The point looks the same either way — absent, values unknown. The answer is on the hub, which
carries two warnings with names: **Module Missing** and **Node Offline**.

**I switched a node off for maintenance. Will its circuits come back to the same entities?**
Yes. From hub firmware 1.3.2 a switched-off node keeps its slots, so every input returns to the slot
it had and your automations and dashboard carry on. Up to 1.3.1, on a hub with more points than
slots, a freed slot passed to a point that had none within seconds, and the node's inputs came back
into whatever was free — on such a hub, check your automations and the dashboard after switching a
node back on.

**Does a node need pairing from the command line?**
No. The panel's **Network** tab has a *Pair (3 min)* button with a countdown. The same thing is
available as an action for automations.

## Gaps, restarts and the hub offline

**Home Assistant was off for a day. Did I lose that day?**
No. The hub kept measuring, closed every hour and priced it with your tariff, and held the result in
its own flash. When Home Assistant comes back the integration asks the hub for what it missed and
loads those hours into statistics, each hour in its own place with the money the hub worked out at
the time. A stop comes back whole for as long as the hub still holds the hours, which is **60 days**.

**Then why does the Energy dashboard draw that day as one tall hour?**
Because the dashboard reads the **live entities**, and for them the gap closes in one catch-up step.
The day's and the month's totals come out right, and the hour-by-hour shape of that day is in the
hub's own series in statistics — look there for the detail, and at the totals for the amount.

**The hub went offline. What happens to my entities and my automations?**
Every entity of that hub goes **unavailable**, and the panel says so plainly: the chip at the top
turns offline, live values become dashes, and the buttons wait until the hub answers. Your points,
your history and your settings stay where they are, and the panel picks the hub up again by itself.
Each point also has its own **Online** entity, so an automation can watch one circuit instead of the
whole hub — which is the one to use if you want to be told.

**How do I update the hub now that it is in Home Assistant?**
From Home Assistant, on image 1.3.1 and later: the hub's device page carries a **Firmware** entity
with **Update**, and a new release also appears in *Settings → Updates*. The hub checks for itself
right after it starts and then every six hours, and installs the image itself — no add-on and no computer. A hub that was switched
off when a release came out finds it about a minute after it comes back; a hub
without internet access finds nothing, and the **Update** button shows while the hub is talking to
Home Assistant. On image 1.2.0, the package before 1.3.1, there is no such
entity: update once from the ESPHome add-on's *Install → Wirelessly*, or with one `esphome` command,
and the entity arrives with the new image.

**Home Assistant was off when a new firmware came out. Did I miss it?**
No — the checking is the hub's job, not Home Assistant's. The release is still there when Home
Assistant comes back, waiting on the **Firmware** entity.

**The hub restarted on its own. Is there a hole in my history?**
A restart is short and takes care of itself: entities go unavailable for a few seconds and come
back, and the statistics close up behind them. **Hub health** on Overview says why it happened —
uptime, the reason for the last restart, Wi-Fi signal, free memory, and which image is running,
including the line that tells you it rolled back to the previous one after a failed update.

## Automations

The whole of it — the window as a sensor, the blueprint, the events and a threshold on one circuit: → [Automations](automations.md)

**My cheap-window automation stopped firing, and nothing reports an error. What changed?**
Check whether the rule was deleted and made again. The window entity is tied to the rule's
**number**, not its name, and the panel gives a new rule the next free number. If the deleted rule
was not the last one, the automation now points at an entity whose rule is gone, so its trigger
never arrives. Open the automation and pick the window again.

**My load came on at a time I never asked for. How?**
The same cause, with the other outcome, on firmware up to 1.3.1: if the rule you deleted held the
highest number, the new rule takes that number back, and the automation you built earlier follows the
new rule's window. From 1.3.2 a deleted rule's number stays retired. Pick the window again in the automation after you delete and recreate a rule, and the load
follows the rule you meant.

**I renamed my rule. Do I have to rebuild the automation?**
No. Renaming changes the display name only; the entity keeps its id, and the automation goes on
working. Editing a rule's threshold or its periods is just as safe.

**When does a cheap window actually open?**
Within half a minute of the period boundary. The hub re-checks its rules on a tick of its own, and
that is where the delay sits — the link to Home Assistant is far faster: the hub announces the
change as an event, and the window entity follows it in tens of milliseconds.


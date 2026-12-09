# Set up RBgrid in Home Assistant with ESPHome

If Home Assistant is already the place you look, RBgrid can live there instead of beside it: the same metering core, running on your own ESP32 as an ESPHome device, with every circuit on your Energy dashboard and everything in Home Assistant. It comes in two halves — the hub's firmware and an integration inside Home Assistant — and this page walks the whole way from the board on your desk to the cost of one circuit.

## What you are installing

RBgrid in Home Assistant has two parts, and you install both, hub first.

**1. On the hub — RBgrid for ESPHome.** The firmware that measures every circuit, stores the history and prices it. It keeps doing all three while Home Assistant is restarting or switched off.

**2. In Home Assistant — the RBgrid integration, added from its repository.** The panel where you add modules, create points, set your tariff and see the hub's history.

The hub arrives through the ESPHome integration, which Home Assistant already ships with, so the RBgrid integration is the one thing you add.

**What the numbers mean.** The firmware number is the same in both builds: RBgrid 1.3.2 and RBgrid for ESPHome 1.3.2 run the same core, and "hub firmware" on these pages means that number, whichever build your hub runs. The web app, the Home Assistant integration and the node firmware are numbered on their own — with 1.3.2 they are web app 1.3.9, integration 0.2.11 and Node 2.0.

## What you need

The hub: an ESP32 with 16 MB of flash and PSRAM. Every RBgrid hub we sell is an S3 on the N16R8 module, so one file fits them all — the `esp32s3` one. The other image, for the ESP32-WROVER, belongs to a hub you built yourself.

Clamps plug into [rbAmp modules](https://www.rbgrid.io/hardware), and the modules connect to the hub. STD modules come with their sensors; Basic modules take SCT-013 clamps you choose yourself.

In Home Assistant: version 2026.1 or later. From **2026.11** the built-in **Marketplace** installs the integration; on anything older you need **HACS** installed.

A 5 V supply for the hub — 350 mA for the hub itself and 50 mA for each module. A hub we sell needs nothing else for this: it arrives already flashed and moves onto the ESPHome image over the air. Built the hub yourself? Then you also need a computer running Chrome or Edge and a cable to your board — USB, or a USB/UART adapter if its socket carries power only.

Building it into your own ESPHome configuration instead? [That path has its own page](esphome-own-build.md), with the YAML, the offsets and the pitfalls.

▶ The whole install on screen, step by step: [step 2, setting up RBgrid in Home Assistant](https://www.youtube.com/watch?v=2JEEBqw-0po) — about five minutes.

## From the board on your desk to the cost of one circuit

Twelve steps, and they split by day. Steps 1 to 8 and 11 you can do any evening before the electrician comes — the first at your table, the rest in a browser. Step 9 is the one inside the consumer unit, and it is theirs. Steps 10 and 12 are just looking.

![Diagram: the twelve steps of the installation in order, in two rows of six — connect a module to the hub, on the table; put the hub on the ESPHome image; let Home Assistant find the hub; install the RBgrid integration; walk through the wizard; give the hub your time zone; find your modules; create your first point; put the clamps on the circuits; watch the numbers arrive; put your own tariff in; and, at the end, see what the circuit cost.](https://www.rbgrid.io/assets/img/docs/diag-ha-setup-install-path-740.webp)

### 1. Connect a module to the hub, on the table

**On an STD module, set the interface switch to **I²C** before it gets power: it reads the switch as it powers up. A Basic module has no such switch — it speaks I²C and nothing else. Then join the module to the hub with the four-wire cable that comes with it: VIN to the board's 5 V, GND to GND, and the two bus wires to the hub's first bus. The 5 V comes from your own supply into the hub, and the hub passes it on to the modules — so size the supply, not the hub: 350 mA for the hub and 50 mA for each module.**

The hub stays in front of you until step 9 — that is the one step at the consumer unit.

More than one module? They all answer on the same bus, each at its own address, but they are not chained: every module takes its own cable to the hub, or to a splitter. How many a bus carries, and what a longer run needs, is [in the wiring guide](https://www.rbgrid.io/webapp/docs/quick-start#1-wire-the-meter).

The same guide has the pin numbers, the terminals, the voltage input and the three-phase case.

### 2. Put the hub on the ESPHome image

**A hub we sell arrives flashed — it runs the RBgrid firmware and answers on its own web app — and it moves onto the ESPHome image over the air, with no cable at all. Give it your Wi-Fi first if it is still in its box: power it, join the Wi-Fi it raises — `rbgrid-xxxx`, setup password `RBGRID123` — open `http://192.168.4.1` and enter your network. → [Quick start, step 3](https://www.rbgrid.io/webapp/docs/quick-start#3-put-the-hub-on-your-wi-fi) Then, in its web app, *Settings → Device → **Hub firmware*** → **Move this hub to ESPHome**, and give it the release's `.ota.bin` for your chip. Your points, your tariff and the hub's records come across with it.** → [the whole move, and what changes with it](#already-running-rbgrid-on-your-hub)

**Built the hub yourself?** Then this is the one step with a cable. Download the factory image for your board from the package's releases page on GitHub — `rb-amp/rbgrid-esphome` — the file whose name carries your chip and the word `factory`. Open `web.esphome.io` in Chrome or Edge, choose **Connect** and pick the port your board appears as; a board whose USB socket carries power only takes the image over its UART pins instead, through a USB/UART adapter. Choose **Install** and select the file, and when the installer offers to set Wi-Fi over the same cable, take the offer. Set it later instead and the board raises [a setup access point of its own](https://www.rbgrid.io/webapp/docs/quick-start#3-put-the-hub-on-your-wi-fi).

[Every release lists its images](https://github.com/rb-amp/rbgrid-esphome/releases): the `.ota.bin` is the file the web app takes, and the one for updating over the air later; the `factory` one is for a cable.

**The hubs we sell have no serial port.** Their USB socket carries 5 V and nothing else — there is no USB-UART bridge on the board — which is why their route onto this image is over the air, and why the browser installer above is for a board of your own. A custom firmware you have built yourself goes in over the board's UART pins instead, with a USB/UART adapter.

### 3. Let Home Assistant find the hub

Once the hub is on your network, Home Assistant finds it by itself and offers it as a new ESPHome device named `rbgrid-hub-` and six characters. Add it: one click, nothing to type — the ready-made image carries no API encryption key, which is why there is nothing to paste. A configuration of your own can add one.

![Home Assistant's Discovered list with one card: an ESPHome device called «RBgrid Hub d020c0 (rbgrid-hub-d020c0)», with Ignore and Add beneath it.](https://www.rbgrid.io/assets/img/docs/shot-ha-discovered-light-740.webp)

The *Name and assign* dialog that follows is optional — it files the device into an area, and **Skip and finish** moves you on.

![The «Name and assign» dialog, listing the hub and its point slots one under another: «RBgrid Hub d020c0», then «RBgrid Hub Point 1» and «RBgrid Hub Point 2», each with a Device name field and an empty Area box. «Skip and finish» is at the bottom.](https://www.rbgrid.io/assets/img/docs/shot-ha-name-assign-light-740.webp)

Those `Point N` names are the slots waiting for a point. Bind a point to one and the slot takes the point's own name — "Heat pump" rather than "Point 2".

### 4. Install the RBgrid integration

**The integration is added by its link, and which door you go through depends on your Home Assistant version.**

**On 2026.11 and later — the built-in Marketplace.** Open *Settings → Marketplace* and accept the notice it shows the first time. Then its three-dot menu → **Custom repositories** → **Add from link**, paste `https://github.com/rb-amp/rbgrid-ha`, press **Add**. RBgrid appears in the list; open its three-dot menu → **Install**, then restart Home Assistant. Adding by link asks you once to connect a GitHub account, with a device code on `github.com/login/device`; that is only for adding by link — the catalogue itself works without GitHub.

![Home Assistant's Marketplace, the «Add from a GitHub link» dialog with the RBgrid repository address https://github.com/rb-amp/rbgrid-ha typed into the link field and an Add button beneath it.](https://www.rbgrid.io/assets/img/docs/shot-ha-marketplace-add-light-740.webp)

![The Marketplace's Custom repositories page after adding, with one row: «RBgrid · rb-amp/rbgrid-ha · Integration», and a three-dot menu at its right.](https://www.rbgrid.io/assets/img/docs/shot-ha-marketplace-list-light-740.webp)

**On anything before 2026.11 — HACS**, by the path it always had: HACS → Integrations → three-dot menu → **Custom repositories** → the same address, category *Integration* → **Install** → restart Home Assistant.

🔸 **Searching finds nothing, in either place, and that is expected.** RBgrid is not in the Marketplace catalogue and never was in the HACS list: it is added by its link. If a search comes back empty, you have not done anything wrong.

> ⚠️ **On Home Assistant 2026.11 and later, use the Marketplace above.** HACS is built into Home Assistant as the Marketplace now, and Home Assistant removes `custom_components/hacs` at every start — a guide that tells you to install HACS first was written before 2026.11. 

Either way, finish by adding it in *Settings → Devices & services → Add integration → RBgrid*: it finds your hub on its own.

This is the half that configures: without the integration, adding a module, creating a point or entering a tariff would mean sending the hub raw commands by hand.

### 5. Walk through the wizard

The wizard is a single step. It offers to take Home Assistant's currency for your tariff and to fill in your Energy dashboard — with the hub's grid import and export, its cost and export value, and the points that exist at that moment. Points you create later (step 8) join the dashboard when you run the dashboard offer again — *Settings → Devices & services → RBgrid → ⚙ → Set up the Energy dashboard* — or when you add them by hand. Finish it and the panel appears in the Home Assistant sidebar as **RBgrid Hub**.

![The wizard's last step, «Set up RBgrid Hub d020c0». A line reads «hub_esp32s3 · 1.3.1 (ESPHome 2026.5.3)», and under it two ticked offers: one fills in the Energy dashboard — grid import and export, cost and export value from the hub, load points as individual devices, renewable points as solar and storage points as a battery — and one sets the hub's tariff plan to Home Assistant's currency, EUR. A Submit button sits below them.](https://www.rbgrid.io/assets/img/docs/shot-ha-wizard-last-light-740.webp)

Both offers are ticked here. The currency one matters more than it looks: **the hub and Home Assistant have to use the same currency**, because nothing converts between them.

About that Energy offer: it ticks itself when your Energy dashboard is still empty. If a P1 or DSMR reader is already your grid source, keep it as the grid and add your RBgrid points as individual devices — that way every kilowatt-hour is counted once.

The offer places each point by the role you gave it: ordinary points go on as individual devices, a point whose role is **Renewable source** goes on as solar generation, and one whose role is **Storage system** goes on as a battery, with charge as energy in and discharge as energy out.

### 6. Give the hub your time zone

**Set the hub's time zone: open the panel's **Prices** tab and press the button on the **Hub time** card. One press, and your day and night rates change at your local time.**

![The panel's **Prices** tab, the **Hub time** card. A yellow bar reads «not set — the hub runs on UTC, so daily windows and the tariff zones start at UTC midnight», with a **Use Home Assistant's zone** button beside it. Under it, «Local time on the hub 2026-12-04 15:32» and an empty «Time zone (POSIX format)» field whose placeholder shows CET-1CEST,M3.5.0,M10.5.0/3, with Save.](https://www.rbgrid.io/assets/img/docs/shot-ha-hub-time-light-740.webp)

Until you press it the card says so in plain words, and the hub's own clock is the one the zone hours follow.

### 7. Find your modules

**Your first module is already there.** The hub ships configured for one module at address `0x50`, which is the address every rbAmp module leaves the factory with — so the one you wired on the table is being read already. **Panel → **Network** tab → the **I2C buses** card → **Scan** on bus 0** is how you confirm it: everything answering on the bus is listed on one line after *Found on bus 0*, and your module shows as a tag naming its module number. It is in the table below too, with its firmware and its point count, in the state *present*, and its inputs are the sensor channels you will build points from.

**A second module needs its address first.** Every module arrives at `0x50` and two of them cannot share it, so the order is: move the one already there to a free address, then wire the new one, then **Scan** and **Add** — an address the hub does not know yet is the one that gets a button, like *Add 0x50 rbAmp Basic*. Connect one module at a time, with the hub switched off while you wire it. STD and Basic modules answer the same scan, each from its own address. → [Points and modules](points-and-modules.md)

![The panel's **Network** tab, the **I2C buses and rbAmp modules** card. Bus 0, pins SDA 8 / SCL 9, state up; bus 1 not configured, down; each with Scan and Change pins. Below: «Found on bus 0» with a single green tag, «0x50 rbAmp Basic · Module 0», and no Add button — there is nothing to add. Under that the modules table — module 0, bus 0, address 0x50, rbAmp Basic, firmware 1.4.19, 1 point, present — and an **ESP-NOW nodes** card reading «No nodes paired yet».](https://www.rbgrid.io/assets/img/docs/shot-ha-scan-one-module-light-740.webp)

*Example figures: the screen was taken on a hub with no module of its own connected.*

A wireless node joins differently: pair it, and it brings its own points with it.

A second I2C bus is optional and comes later: it takes one command with the pins and a restart.

### 8. Create your first point

**A point is one circuit you want to see. Panel → **Points** tab → **Add point** — the button is active as soon as a sensor channel has no point on it. Three fields: the **sensor channel** (module, address, channel and which clamp is on it), a **name** you will recognise, and a **role**. Save.**

The role tells the hub what this circuit is, and the rest follows from it: *Main supply* is where the house meets the grid, *Device load* is one appliance or one circuit behind it, *Renewable source* is something that generates — solar, usually — and *Storage system* is a battery, which charges and discharges.

[A three-phase supply on a U3I3 module](https://www.rbgrid.io/hardware) is one point, with a reading for each phase and one clamp per phase on that module — the hub nets the phases every fifteen minutes, the way a meter that sums them does. If your supply meter counts each phase separately, the hub can split them into three points instead. Split-phase supplies are not covered.

Those three fields are all this form asks for. Phase, rated power, breaker size and sign inversion wait in the point's **Edit** form. The clamp model comes from the module itself and is printed beside each channel in the list — worth a look before you save, because it is what scales the amps, and on a Basic module the clamps are the ones you chose. Where the module allows it, **Edit** can change it. Repeat the whole step for each circuit you want to see. Each point is priced on its own, whatever its role, so one **Device load** point is enough to see what that appliance costs; a **Main supply** point is what gives the hub its whole-house totals.

### 9. Put the clamps on the circuits

This is the trip to the consumer unit: clip each sensor onto the circuit it belongs to, with the arrow pointing the way the power comes in, and take the module's voltage input from a breaker.

⚠️ **Work inside a consumer unit is for a qualified electrician. Switch the installation off before it is opened. Each clamp goes around one conductor — the live of that circuit by itself, never a cable with live and neutral together — and the module's voltage input is a mains connection too, taken from a breaker.**

### 10. Watch the numbers arrive

The point's entities appear in Home Assistant a few seconds after you save it, in step 8. The readings themselves arrive once a clamp is closed on a live conductor and the module's voltage input is connected: power and current within seconds, with energy and cost counting from then.

The hourly history fills in after the next full hour, because that is when the hub closes an hour and writes it. The Energy dashboard starts from the same moment, so a point created at twenty past the hour shows its first bar when that hour ends.

### 11. Put your own tariff in

Until you do, the hub prices your energy with a demo plan and says so where the money is shown — the kilowatt-hours are real from the first second, and the costs are real once your tariff is in. The **Tariff** tab takes your plan from the top: its name, your currency — there is a button that takes Home Assistant's — then VAT and [the per-kilowatt-hour taxes and fees](https://www.rbgrid.io/dynamic-prices) that apply to everything.

**Below that is the zone table. For one price around the clock, fill in **DAY** and leave it at that — it covers the whole day on its own. For day and night, switch on **NIGHT** as well and give it its hours and its price. Enter the zone price **before** VAT and the fees — the hub adds the ones you entered above to every zone price.**

![The panel's **Tariff** tab. The **Plan: Home** card: Plan «Home», Provider empty, Type «two zones (day/night)», Currency EUR, VAT 21 %, Energy tax 0.03, Grid fee 0.015 and Renewable levy 0.005 EUR/kWh, with the line «Home Assistant's currency: EUR» beneath. Below it the **Zones** card: NIGHT «Night», buy 0.16, sell 0.08, from 23:00 to 07:00, enabled; DAY «Day», badged active now, buy 0.22, sell 0.08, from 07:00 to 23:00, enabled; and a checkbox, «Advanced: edit the plan as JSON».](https://www.rbgrid.io/assets/img/docs/shot-ha-tariff-zones-light-740.webp)

The plan above is a day-and-night one: 0.22 a kilowatt-hour by day, 0.16 at night, both before tax. The hub adds the three per-kilowatt-hour fees and then VAT, so the day price it works with is 0.27 plus 21 % — €0.3267, which is what the **Prices** tab shows for every quarter of an hour of that zone.

Prices go in per kilowatt-hour, in the main unit of your currency — 0.25, not 25. If the all-in price per kilowatt-hour is all you know, put that in as the zone price and leave VAT and the fees at zero: the cost is then that price times the kilowatt-hours.

Those zone hours follow the hub's own clock, which is what you set in step 6 — with your time zone in place, "23 to 07" is 23 to 07 where you live.

On an hourly or day-ahead contract your prices come from the **Prices** tab instead: your bidding zone, your provider, and [the formula that turns the raw price into yours](https://www.rbgrid.io/dynamic-prices). An all-in source such as EnergyZero or Octopus is taken as it comes; a spot source gets the same fees and VAT added as a zone price does.

A standing charge has its own fields — monthly, daily — and the hub keeps them, while the cost it shows counts energy: the per-kilowatt-hour price, the per-kilowatt-hour fees and VAT. So the figures here are what your kilowatt-hours cost, and the standing charge is what your bill adds on top.

Put your tariff in early: hours already recorded on the demo plan are not repriced, and everything after you save your tariff is priced with yours.

### 12. See what the circuit cost

The money is in the panel, beside the energy. The **Overview** tab's table of points carries a **Cost** column: what that circuit has cost since it started counting. For a day, a week or a month, open **History**, pick the point and the period, and read the row at the bottom — it totals the energy and the money over the range you chose.

![The panel's **History** tab: Point «Heat pump», Period «day», Range «7 days», and an **Import into HA statistics** button. Seven bars, 27 November to 3 December, all near 20 kWh. The table under them gives each day its Energy in, Energy out, Cost and Export value — 21.40 kWh and €5.31 on 3 December, down to 20.70 kWh and €5.13 on 27 November — and closes with a bold **Total** row: 153.8 kWh, 0.0 Wh out, €38.14. A line below says hourly energy and money are imported into Home Assistant's long-term statistics every hour.](https://www.rbgrid.io/assets/img/docs/shot-ha-history-total-light-740.webp)

*Example figures: the screen was taken on a hub with no module of its own connected.*

In Home Assistant itself, each point of a hub running the ready-made image has a **Cost** entity you can put on any dashboard card, and the hub's own hourly money arrives as a statistic of its own, which the statistics cards will draw.

The Energy dashboard is the other half of the picture and it works differently: add your points as **individual devices** and it shows how much each circuit *used*. Money on that dashboard is worked out for your grid connection as a whole, so "what did this circuit cost" is a question the panel answers, and "how much of the house went where" is the one the dashboard answers.

![Home Assistant's own **Energy** dashboard with RBgrid points on it. The Electricity card totals 46.82 kWh for 4 December, hour by hour, from the source «RBgrid Hub Main supply Energy in»; the Energy distribution card draws Grid 46.8 kWh → Home 46.8 kWh. **Totals** lists that source at 46.82 kWh and €10.59, and the grid total the same. **Individual devices detail** stacks the circuits across the day with a legend: Heat pump 20.16 kWh, Car charger 14.89, Kitchen 3.39, Water heater 3.37, and Untracked consumption 5.02 kWh. The sidebar carries Home Assistant's own entries and, under them, **RBgrid Hub**.](https://www.rbgrid.io/assets/img/docs/shot-ha-energy-light-740.webp)

*Example figures: the screen was taken on a hub with no module of its own connected.*

The fifth slice on that chart is the one worth reading: **Untracked consumption** is what the grid line carried and no metered circuit accounted for — the sockets and lights you have not put a clamp on yet.

## The move, in full: a hub that is already measuring

This is how every hub we sell arrives — flashed, on its own firmware, measuring — so this is step 2 for almost everyone, written out. From firmware 1.3.1 the hub moves itself into Home Assistant, over the air, and comes back the same way.

![Diagram: a hub on its own firmware and a hub on ESPHome, with the way there — Move this hub to ESPHome, the release's .ota.bin for your chip, and the hub restarts into ESPHome — and the way back from ESPHome with the hub firmware's own .bin. What comes with the hub both ways: points and their settings, the tariff plan and the peak-power settings, the time zone and the network, the recorded history, the MQTT settings kept for the day you come back, and the wiring untouched. What stops after the switch: the web app, MQTT, REST and WebSocket, CSV export and settings backup, and anything of yours that reads the hub's MQTT — so take the CSV and the settings backup before you switch.](https://www.rbgrid.io/assets/img/docs/diag-ha-setup-move-and-back-740.webp)

What you gain is the panel: modules, points, tariff and prices set from inside Home Assistant, every circuit on your Energy dashboard, export energy and what it was worth on Overview, and the hub's hourly history — it keeps 60 days of it — flowing into Home Assistant's own statistics — where your other sensors already live.

Your points keep their settings, your tariff plan and your peak-power settings come with them, the hub stays on the same network, and the history it has recorded is kept. The wiring in your consumer unit stays exactly as it is.

Your records stay on the hub. The ESPHome build runs the same metering core and reads them from the same place the standalone firmware wrote them, so what you measured before the switch is read in the panel's **History** tab — measured on the boards we sell, with the records identical on both sides of the switch, down to the same hour and the same watt-hours. Your MQTT settings are kept too, waiting for the day you come back. **Home Assistant's statistics take everything the hub still holds, in one pass — and the hub keeps hours for 60 days.**

**Before you switch, take the CSV and the settings backup from the web app** if you want a copy as files. From then on the RBgrid panel in Home Assistant is the hub's screen, and its interfaces are Home Assistant's: the web app, MQTT, REST and WebSocket stay on the standalone firmware, with their settings kept for a move back. [What Home Assistant shows](esphome-setup.md#what-home-assistant-shows-and-what-it-leaves-out). A Node-RED flow or a script that read the hub's MQTT reads the hub's Home Assistant entities instead; reactive power and power factor the hub returns on request, through `rbgrid.command`.

**Updates change hands with the rest, and from image 1.3.1 they are started from Home Assistant.** The hub's device page carries a **Firmware** entity with **Update**, and *Settings → Updates* lists a new release once the hub has seen one — the hub does the looking and the installing itself, with [no add-on and no computer](esphome-setup.md#keeping-the-hub-up-to-date). A hub still on image 1.2.0 — the one package released before this one — has no such entity: update it once from the ESPHome add-on's *Install → Wirelessly*, or with one `esphome` command, and the entity arrives with that image.

**Did your hub come with firmware 1.3.0 or older?** Then it takes that update first, and the order matters: web app 1.3.1 and earlier took every hub for an ESP32 and refused the S3 firmware file as "firmware for another chip", so the web app goes on before the firmware. [The 1.3.1 release notes give both routes](https://www.rbgrid.io/blog/rbgrid-v131) — web app 1.3.2 first and then *Hub firmware*, or the USB set that writes firmware and app in one go, **with Erase left unticked**, over the board's UART pins through a USB/UART adapter. Either way the hub comes back on the same network keeping your points, your tariff, your peak-power settings and its records. The move below lives in that new web app, which is why the update comes first.

Have the other half ready first: Home Assistant 2026.1 or later — the built-in Marketplace from 2026.11, HACS on anything older — so the second half is waiting for you when the hub comes back. The hub's own page shows which firmware it is running, if you want to check before you start.

**Then switch:** in the hub's web app open *Settings → Device → **Hub firmware***, where **Move this hub to ESPHome** sits on firmware 1.3.1 and later. Press **Choose the ESPHome file** and give it [the release's](https://github.com/rb-amp/rbgrid-esphome/releases) **`.ota.bin`** for your hub's chip — `rbgrid-esphome-esp32s3-….ota.bin` for every hub we sell, and not the `factory` file, which is the one for a cable. The file comes from the package's releases page on GitHub, `rb-amp/rbgrid-esphome`. When the file fits, **Move to ESPHome** appears: press it and confirm.

![The hub's own web app, *Settings → Device → Hub firmware*, in a dark theme: **Move this hub to ESPHome** with the button **Choose the ESPHome file**, and below it «Turn this hub into a node — Only an ESP32-S3 hub can become a node», greyed on this classic-ESP32 test hub; on an ESP32-S3 hub — every hub we sell — that line is available.](https://www.rbgrid.io/assets/img/docs/shot-webapp-move-to-esphome-dark-740.webp)

*A real hub on its own firmware 1.3.2. Nothing was pressed.*

The hub restarts into ESPHome, and Home Assistant finds it in the ESPHome integration as `rbgrid-hub-xxxxxx`. From there it is the Home Assistant half of the route — add the hub, install the RBgrid integration, run the wizard — and that is steps 3 to 5. Everything the hub keeps comes across with it: points, tariff, peak-power settings, time zone, cheap-window rules with their numbers, dynamic-price settings, and your nodes with their pairing — so the scanning and the point-making, steps 7 and 8, are already done for you. The twelve live entities go to the first twelve points in the hub's list; give the others a slot on the Points tab. The wizard offers to take Home Assistant's currency and to fill in your Energy dashboard: your tariff plan stays as it is either way. If your Energy dashboard already reads **another meter** for the grid — a P1 or smart meter, another hub — add this hub's points as individual devices and leave its Grid Import out. If the grid source is **this hub's old MQTT entity**, keep that connection for the history before the switch and add the hub's new **Grid Import** and **Grid Export** as a second grid connection — the wizard does exactly that; the two series meet on the day of the switch, each circuit counted once. The rows the integration imports from the hub's book (`RBgrid Hub …`) stay out of the dashboard here. → [Which entity goes in which field](energy-dashboard.md#which-entity-goes-in-which-field)

**Your MQTT entities in Home Assistant** turn *unavailable* after the switch. Remove them with the MQTT device — *Settings → Devices & services → MQTT → the hub's devices → ⋮ → Delete*; if they return after a restart, retained discovery messages are left on the broker, so clear them there. Their new names: a load's *Energy In* becomes **Consumption** (the main supply's **Import**), *Energy Out* becomes **Backfeed** (**Export**), *Cost (Total)* becomes **Cost**; the hub's own become **Grid Import**, **Grid Export** and **Import Cost**. The hub restarts once — it closes the open hour and saves its totals first, so nothing is lost mid-hour, and on the bench it was back on the network within ten seconds.

Your time zone comes across with the rest: both firmwares keep it in the same place. A hub that has never been given one runs on UTC — so look at the **Hub time** card on the panel's **Prices** tab, where one press sets it and your day and night rates start changing at your local hour.

**To see that it all arrived:** **Points** shows your circuits, **Tariff** shows your plan, and **History** shows the records the hub already had.

**If something goes wrong: the web app reads the file before it sends anything, so a file for another chip, a `factory` image or an older ESPHome version never reaches the hub — it tells you which of those it is, and the choosing button becomes **Another file** so you can swap it. And an image that fails to start brings the previous firmware back by itself, with the hub's own page answering again a few minutes later.**

The cable stays available — a USB/UART adapter on the board's UART pins, or USB on a board that wires a bridge to them — for a bare board's first install. Flashed that way with the erase option off, the hub keeps what it has measured.

### Changed your mind?

The way back is over the air too, but it starts from the other side: the hub has no web page after the switch, so you upload the hub firmware's own `.bin` to it from ESPHome. Your points, tariff, peak-power settings, time zone, MQTT settings and network come back with it, the hourly record comes back byte for byte with the open hour restored, and so does the web app.

From a computer on the same network with ESPHome on it: take the hub firmware's **`main_release_s3.bin`** from the RBgrid release page — `main_release.bin` for a self-built ESP32 hub — and the same `rbgrid-hub-esp32s3.yaml`, then run `esphome upload rbgrid-hub-esp32s3.yaml --device <hub IP> --file main_release_s3.bin`. About ten seconds after it reports success the web app answers at the hub's address again. Give the hub a minute as an ESPHome device first, so ESPHome has confirmed its image.

## Keeping the hub up to date

Updates come over the air, and your points, your tariff and the hub's records stay where they are. The hub's device page in Home Assistant always shows the version it is running.

**The button is in Home Assistant.** On a hub running 1.3.1 or later, its device page carries a **Firmware** entity: the version it is running, the version available, and **Update**. No add-on and no adopting — the hub looks for a new release right after it starts and then every six hours, and Home Assistant lists what it finds in *Settings → Updates*.

![The details of the hub's **Firmware** entity in Home Assistant: «RBgrid for ESPHome», «Up-to-date», installed version 1.3.1 and latest version 1.3.1, with the Update button greyed out because there is nothing newer.](https://www.rbgrid.io/assets/img/docs/shot-ha-setup-firmware-light-740.webp)

*When a newer release is found, the same dialog shows the new version and an active **Update**. Captured on a test hub on image 1.3.1.*

**Keeping your devices in the ESPHome add-on?** Adopt the hub there once, and from then on [each release](https://github.com/rb-amp/rbgrid-esphome/releases) is two moves: put its tag into the hub's configuration and press *Install → Wirelessly*.

**Rather do it by hand?** The same file goes over the air from any computer that has ESPHome on it: download the release's `.ota.bin` and the ready-made `rbgrid-hub-esp32s3.yaml`, then run `esphome upload rbgrid-hub-esp32s3.yaml --device <hub IP> --file <the .ota.bin you downloaded>`.

**Your newer ESP-NOW nodes update from here too.** A **Node 2** — the ESP32-S3 node that came with package 1.3.1 — gets an update entity of its own, named `<hub> Node XXXX`. Press **Update** and the hub hands the application image to that node over the radio, with the progress and the result shown as it goes; the panel's **Network** tab lists each node's version and chip, and the same progress while it runs. A node on the older firmware, on a classic ESP32, has no receiver for this and still takes its firmware over USB. → [What else came with that package](https://www.rbgrid.io/blog/rbgrid-v131)

The hub checks right after it starts and then every six hours, and an offer appears once a newer release than the one it runs has come out. [The package's releases page shows what has come out meanwhile](https://github.com/rb-amp/rbgrid-esphome/releases); the add-on's own update offer follows ESPHome's versions rather than RBgrid's.

**One update went by cable, and it was announced with the release.** 1.3.1 moved where things sit in flash, so a hub still running an RBgrid ESPHome image older than that takes the 1.3.1 factory image over USB/UART once — over the air it would come back on the image it has. The installer asks whether to erase the device first: leave that unticked, and your points and the hub's records are copied over on its first start, the records converted once to the current format. Wi-Fi is set again, over the cable or the hub's own access point. Everything after that update is over the air again.

## What Home Assistant shows, and what it leaves out

On this path Home Assistant is your only screen. Here is what it shows, what stays in the hub, and what this firmware leaves out.

**No web app, and no MQTT, REST or WebSocket.** The hub serves a web app at its own address on [the other way of running it](https://www.rbgrid.io/integrations), with those three interfaces and the file downloads — the CSV of its history and its settings backup — beside it. Here the panel in Home Assistant takes the place of the web app, and anything of yours that reads the hub's MQTT belongs to that other path.

**Reactive power and power factor do not reach Home Assistant.** The hub measures and stores both, and returns them to a hub command — the integration's `rbgrid.command` action is how you ask. Frequency and phase voltages are live in the panel. What the hub does send: per point — power, current, energy in and out, cost and online state; per hub — grid power now, the lifetime totals, the prices in force and the tariff zone.

**And the depth behind each hour.** Per point and per closed hour the hub holds import and export apart, lifetime totals, cost and the value of what you exported, averages and extremes of voltage, current and power, and a quality flag for the record. Home Assistant receives what it needs for its dashboards; the rest is on the hub, and you can ask it for them.

## Common snags, and what to do

**RBgrid isn't in the list.** Add the repository first, as in step 4 — in the Marketplace or in HACS, RBgrid appears in the list only once its link is there.

**The panel doesn't appear in the sidebar.** Check your Home Assistant version: the panel needs 2026.1 or later.

**Home Assistant doesn't find the hub.** It is almost always the network. A hub that moved over the air keeps the Wi-Fi it had, so check that it had one. A board flashed over a cable has the network only if you gave it one in the installer — otherwise it raises a setup access point of its own, and you [enter your Wi-Fi details there](https://www.rbgrid.io/webapp/docs/quick-start#3-put-the-hub-on-your-wi-fi).

**Twelve slots show no readings.** Bind a point to one of them — that is step 8. Once bound, the slot's device takes the point's own name, so it reads "Heat pump" rather than "Point 2"; free the slot and it goes back to "Point N". A name you typed in yourself stays as you typed it, and entity ids do not move either way. Those twelve are the slots that carry entities into Home Assistant, and a slot gets its entities when a point is assigned.

**Scan comes back with an empty list.** Two usual causes: [the cable and its connectors](https://www.rbgrid.io/webapp/docs/quick-start#1-wire-the-meter), or modules sitting on the second bus — scan bus 1 as well, once it has pins.

**Scan says a bus line is held low.** That answer points at one module rather than all of them, so check them one at a time: a module with no power, one wired wrong, or an STD module left in Modbus mode — in that mode it holds one of the bus lines high, so set its switch to I²C and power it again rather than leaving it on the bus.

**After an update from 1.2.0, your energy entities read kilowatt-hours.** This is expected: Home Assistant converts the statistics behind them and continues the same series, so your history stays one line. An entity whose displayed unit you set by hand keeps yours, in its own settings.

**Home Assistant was off for a day and the Energy dashboard shows it all in one hour.** The hub kept counting hour by hour on its own, and the integration loaded those hours into statistics when Home Assistant came back — a stop comes back whole for as long as the hub still holds the hours, which is 60 days, each hour with the money the hub worked out at the time. The day's and the month's totals come out right, and the hour-by-hour shape of that day is in [the hub's own per-point series](panel-tabs.md).

The hub's own access point is called `rbgrid-hub-` and the same six characters, and its password is the hub's setup password, which the package's README prints and which you can change.

**The money entities say EUR and your tariff is in something else.** The values are already in your tariff's currency — it is the label that comes from the ready-made build. Read past it, as the [Energy dashboard page](energy-dashboard.md#before-you-fill-anything-in) shows; a build of your own sets the label too ([own build](esphome-own-build.md)).

## Next

→ [**RBgrid as a Home Assistant energy monitor**](https://www.rbgrid.io/home-assistant)

→ [**The panel, tab by tab**](panel-tabs.md)

→ [**Build it into your own ESPHome configuration**](esphome-own-build.md)

→ [**What hardware do I need?**](https://www.rbgrid.io/hardware)

→ [**How the meter is wired**](https://www.rbgrid.io/webapp/docs/quick-start#1-wire-the-meter)

→ [**How the prices work**](https://www.rbgrid.io/dynamic-prices)

→ [**The ESPHome package on GitHub**](https://github.com/rb-amp/rbgrid-esphome)

→ [**The Home Assistant integration on GitHub**](https://github.com/rb-amp/rbgrid-ha)

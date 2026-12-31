# GEO PH

A geothermal power plant you can run in the browser. The site is laid out after the 32 MW Maibarara plant in Santo Tomas, Batangas, Philippines.

Open it: https://polyphase123.github.io/GEO_PH/

* 3D site: common well cellar, separators, steam lines, two turbine halls, cooling towers, 115 kV switchyard, real terrain, roads and houses.
* Below ground: production and reinjection wells, casing strings, rock layers, reservoir, temperature, faults and the 2026 to 2027 drilling campaign.
* Look inside: every building opens (control room, relays, switchgear, batteries, workshop, stores, chemical house, drilling camp) and every machine is cut open (turbines, generators, condensers, gas removal, cooling towers, transformers, separators, wells), with a card for each part.
* Control room up close: 14 desk screens, 16 alarm windows, six pointer instruments and an event list, all drawn live from the running plant.
* Live model: wells, flash steam, turbines, vacuum, cooling, reinjection, silica, 14 faults, protection, start and stop sequences.
* Repair crews: send the crew to a fault and a pickup drives out, the workers set cones and tools, and each of the 14 faults gets its own repair in steps.
* Who made it: the makers named in the filed papers, on the cards, on name plates and in the 3D labels.
* Worn machines: turbines, generators, valves, pumps, motors, transformers, separators, wellheads and the crew truck modelled in 3D Builds from Claude, with rust, oil, dust and chipped paint drawn by the shaders.
* Plant record: yearly and monthly energy, availability, stops, project cost in today's pesos, and a table of the machines of nine geothermal plants, from papers filed with the Energy Regulatory Commission (ERC).
* Pages from public records: geothermal plants of the Philippines, Republic Act No. 9513, the third green energy auction, drilling odds.
* Eight guided exercises.

## What is real and what is assumed

Seen on the map: buildings, ponds, pad, roads, pipe routes. Published: unit sizes, dates, yearly energy, well names and duties, cellar size, separator pressure, steam rate, rock layers, reservoir temperature. Filed with the ERC: maker and type of the machines, gross ratings, lowest load, ramp rates, own use, energy, availability, stops, project cost and the 115 kV line.

Assumed: the depth, direction and flow of each well, the order of wells in the cellar, rooms, furniture and machine insides, number of tower cells, protection limits, how the repairs go and how long they take, the wear on the machines, field decline and prices. The app marks this on every equipment card and in the Guide.

This is an independent teaching model. Maibarara Geothermal, PetroGreen, ACEN, PNOC and Fuji Electric did not make, check or approve it. Do not use it to run or design real equipment.

## Run it

It is a static site with no build step. Serve the folder, for example `python3 -m http.server`, and open `index.html`. Test the model with `node tests/physics.js`. `tests/ui.py` presses every button on every page (needs Python and Playwright). The machine models are made by the scripts in `tools/cad`, built with the 3D Builds tool, and packed into `js/cad.js`.

## Credits

Developed by Engr. Franz Xyrlo Tobias, PEE. Map data © OpenStreetMap contributors (ODbL), partly through Overture Maps. Ground heights: AWS Terrain Tiles. 3D engine: three.js (MIT). Typeface: IBM Plex (OFL). Sources for every figure are listed in the Guide page. No Google imagery is used.

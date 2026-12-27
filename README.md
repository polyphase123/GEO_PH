# GEO PH

A geothermal power plant you can run in the browser. The site is laid out after the 32 MW Maibarara plant in Santo Tomas, Batangas, Philippines.

Open it: https://polyphase123.github.io/GEO_PH/

* 3D site: common well cellar, separators, steam lines, two turbine halls, cooling towers, 115 kV switchyard, real terrain, roads and houses.
* Below ground: production and reinjection wells, casing strings, rock layers, reservoir, temperature, faults and the 2026 to 2027 drilling campaign.
* Live model: wells, flash steam, turbines, vacuum, cooling, reinjection, silica, 14 faults, protection, start and stop sequences.
* Pages from public records: geothermal plants of the Philippines, Republic Act No. 9513, the third green energy auction, drilling odds.
* Eight guided exercises.

## What is real and what is assumed

Seen on the map: buildings, ponds, pad, roads, pipe routes. Published: unit sizes, dates, yearly energy, well names and duties, cellar size, separator pressure, steam rate, rock layers, reservoir temperature.

Assumed: the depth, direction and flow of each well, the order of wells in the cellar, machine interiors, number of tower cells, protection limits, repair times, field decline and prices. The app marks this on every equipment card and in the Guide.

This is an independent teaching model. Maibarara Geothermal, PetroGreen, ACEN, PNOC and Fuji Electric did not make, check or approve it. Do not use it to run or design real equipment.

## Run it

It is a static site with no build step. Serve the folder, for example `python3 -m http.server`, and open `index.html`. Test the model with `node tests/physics.js`.

## Credits

Developed by Engr. Franz Xyrlo Tobias, PEE. Map data © OpenStreetMap contributors (ODbL), partly through Overture Maps. Ground heights: AWS Terrain Tiles. 3D engine: three.js (MIT). Typeface: IBM Plex (OFL). Sources for every figure are listed in the Guide page. No Google imagery is used.

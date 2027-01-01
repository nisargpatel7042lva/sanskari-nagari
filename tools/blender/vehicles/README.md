# Vehicles

These scripts turn the openly licensed models named in `CREDITS.md` into `public/models/vehicles.glb` (far and phone versions), `vehicles-near.glb` (the finest version, computers only) and `vehicles.webp` (one picture for all of them).

1. Copy the scripts to an empty folder. Download the models as .glb into `src/` there, named as in `src='…'` in the list `M` of `2-shapes.py`.
2. `python 1-pictures.py` takes the pictures out of the models (needs Pillow).
3. `blender -b -P 2-shapes.py -- sedan hatch …` turns each one to face forward, scales it to metres, takes the wheels off and makes three levels of detail. Results and problems are written to `out/`.
4. `python 3-pack.py done` paints, adds plates and lamps, and writes the three files to `done/` (needs numpy and Pillow).

To add a vehicle: add it to `M` in `2-shapes.py`, to the list of names and `SIGNS` in `3-pack.py`, and to `TYPES` (or `looks`) in `src/actors/models.js`. Only use models whose licence allows sharing and changing, take the badges off, and add them to `CREDITS.md` and `src/ui/models.json`.

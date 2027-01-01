# Join in

Kem chho! Thank you for wanting to make Vadodara better, at least the digital one.

## Help without writing code

- **A place is missing or wrong?** Open an issue with its name, its spot on a map, and a photo you took yourself if you have one.
- **Know a good Gujarati line?** Suggest what an aunty, an RTO officer or a rickshaw kaka should say.
- **Found a bug?** Open an issue. Say what you did, what happened, and which computer and browser you use.

## Change the code

1. Fork the repository and make a branch.
2. Run `npm install`, then `npm run dev`, and open http://localhost:5190.
3. Make one change per pull request. For anything big, open an issue first so that nobody works for nothing.
4. Run `npm run check` and `npm run build`.
5. Open the pull request and add a screenshot if the change can be seen.

## Good first changes

| You want to | Look at |
| --- | --- |
| Add a place people can travel to | `SPOTS` in `src/game/travel.js` |
| Add a challenge | `JOBS` in `src/game/jobs.js`, with the helpers in `src/game/kit.js` |
| Change a spoken line | `src/game/lines.js` (subtitles) and `tools/audio/voices.py` (voices). Both lists must match |
| Add or improve a landmark | `tools/landmarks` (small Python scripts, no Blender needed), then `src/world/places.js` |
| Fix a street or building | Fix it on [OpenStreetMap](https://www.openstreetmap.org) first, so that everyone gets it |

The Joy Train of Sayaji Baug (`loco` and `coach` in `public/models/places`) is built but not in the game yet.

More ideas, each with what to change and when it is done, are in the [open issues](https://github.com/nisargpatel7042lva/sanskari-nagari/issues). Start with the ones marked [good first issue](https://github.com/nisargpatel7042lva/sanskari-nagari/labels/good%20first%20issue).

## Useful to know

- The world is in metres. x points east, z points south, and (0, 0) is latitude 22.3055, longitude 73.1875.
- Game parts talk through `on` and `emit` in `src/core.js`.
- In development, `window.D` in the browser console holds the player, the camera, the map and more. `D.teleport(x, z)` moves you.
- The game must stay smooth on a laptop with built-in graphics. Use instancing for anything that appears many times.
- It must run on phones too. Add `?touch=1` to the address to get the touch buttons and the lighter city on a computer. `lite` in `src/device.js` switches heavy things off there, and `src/ui/touch.js` holds the buttons. A hint such as `[F]` becomes the name of the button by itself.
- The city is built around the player while they move (`stream` in `src/world/city.js`), and landmarks, people and animals arrive after the menu opens. Nothing may depend on all of it being there.
- Changing how things look? In the browser console, `S = await import('/tools/shots.js'); await S.take('before')` photographs and times eight fixed views. Do it again as `after` when you are done, then compare with `S.show('before', 'after')`.
- The garba steps are written down once, in `src/game/steps.js`: beats, claps, feet and hands. The music, the crowd, Jigo and the challenge all follow that list, so a new step is one more entry there.
- Landmarks are built from real shapes (`tools/landmarks/kit.py` has walls with openings, columns, domes, balconies, roofs) and share a few materials in `src/world/stone.js`. Never paste a photo on a building. How to build one is written at the top of `tools/landmarks/build.py`. Then raise `VERSION` in `src/world/places.js`, so that browsers fetch the new file.
- Haze, sunlight glow and street light come from `src/world/air.js`. A material with its own `onBeforeCompile` must call `breathe` from there.

- Vehicles: what each one can do, its size and its looks are in `TYPES` in `src/actors/models.js`. The ready-made bodies are prepared by the scripts in `tools/blender/vehicles` (its README says how to add one). Detail 0 is only loaded on computers.
- Street dogs, cows and people on the footpath live in `src/game/life.js`.

## Rules for content

- **Funny, never hurtful.** Joke about vehicles, traffic and luck. Never about anyone's religion, caste, body, gender, language or poverty.
- **No real people.** Do not use real names, voices or faces.
- **Only free material.** Every photo, sound and model needs a licence that allows sharing. Add it to `CREDITS.md`, and to `src/ui/refs.json` or `sounds.json`. Google Maps, Street View, film songs and files from other games are not free.
- **Nothing from GTA.** No names, logos, music or files.

By sending a change, you agree to share your code under the MIT licence and your models and textures under CC BY-SA 4.0.

Please also read the [code of conduct](CODE_OF_CONDUCT.md).

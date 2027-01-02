# Sanskari Nagari

**An open-world 3D game in the real streets of Vadodara, Gujarat. It runs in your browser.**

### [Play it now](https://sanskari-nagari.vercel.app)

Works on a laptop or desktop with a keyboard and mouse, and on phones and tablets held sideways. Nothing to install.

![The garba ground at night: hundreds of people dance in circles around the stage](docs/garba.jpg)

| | |
| --- | --- |
| ![Laxmi Vilas Palace](docs/palace.jpg) | ![The garba stage](docs/garba-stage.jpg) |
| ![Baroda Museum](docs/museum.jpg) | ![The Shiva statue in Sursagar lake](docs/sursagar.jpg) |
| ![Driving to Mandvi in the evening](docs/mandvi-evening.jpg) | ![Riding a rickshaw to Mandvi at night](docs/night-drive.jpg) |

## What you can do

- **Drive around the real city.** About 6 × 5.4 km from OpenStreetMap and Overture Maps: 33,800 buildings, the roads, the Vishwamitri and its bridges, the Atal Flyover and ten more, the solar roof of the Akota bridge, the railway underpasses and the bullet train viaduct.
- **Visit famous places.** Laxmi Vilas Palace, Mandvi, Nyay Mandir, Sursagar, Kirti Mandir, the Faculty of Arts, Khanderao Market, the railway station, Tambekar Wada, the Central Library and more: 26 in all.
- **Dance garba.** Press G anywhere and Jigo dances real steps: be taali, tran taali, hinch and a fourteen-count step. From 7 in the evening, 460 people circle the stage at the garba ground, and every round starts slow and ends fast.
- **Cause trouble.** Sixteen challenges ("kaand"), from a sev usal delivery to an Uttarayan kite fight, an RTO checkpoint you can bribe with chai, five-star police, cows, crocodiles and a very useful chappal.
- **Dare a friend.** Finish a challenge, copy the link, and your friend sees the score to beat.

## Run it on your computer

You need [Node.js](https://nodejs.org) 22 or newer.

    git clone https://github.com/nisargpatel7042lva/sanskari-nagari.git
    cd sanskari-nagari
    npm install
    npm run dev

Then open http://localhost:5190.

| Command | What it does |
| --- | --- |
| `npm run dev` | starts the game for development |
| `npm run check` | checks the code, the spoken lines and the credits |
| `npm run build` | makes `dist/`, a plain static site |
| `npm run preview` | shows the built game on http://localhost:5191 |
| `npm run map` | rebuilds `public/data` from `map-src` (needs [uv](https://docs.astral.sh/uv/)) |

## Join in

Everyone is welcome, whether you write code or not. If you know Vadodara, you can already help: tell us which place is missing, which joke is wrong, or which street looks odd. Start with [CONTRIBUTING.md](CONTRIBUTING.md).

## Where things are

| Folder | What |
| --- | --- |
| `src/world` | map, buildings, sky, landmarks, the garba ground |
| `src/actors` | people, vehicles and the garba crowd |
| `src/game` | player, traffic, police, RTO, challenges (`jobs.js`, `more.js`), travel, sound |
| `src/ui` | everything on the screen, menus, map |
| `src/bot.js` | a test driver, used in development only |
| `tools/build_map.py` | makes `public/data` from the raw map files |
| `tools/bridges.py`, `src/world/bridges.js` | flyovers, bridges and underpasses: where and how high they are, and how they look |
| `tools/landmarks` | the scripts that build the famous buildings and the Sursagar statue |
| `tools/blender` | the scripts that build cars, stalls, street things and the Joy Train |
| `tools/audio` | the script that makes the spoken lines |

## Visitor count

The live site counts visits with Vercel Web Analytics, which uses no cookies. The names in dare links are removed first. Copies you run yourself count nothing.

## Licences

The code is [MIT](LICENSE). The map is © OpenStreetMap contributors (ODbL). Models, photographs and recordings have their own licences, all listed in [CREDITS.md](CREDITS.md). Keep that file if you share the game.

This is a parody made by fans of the city. It has no connection with United Way of Baroda, the palace, the city, the police or any other game.

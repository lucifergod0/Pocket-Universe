# Pocket Universe

An interactive 3D atlas of the observable universe that runs in your
browser — every confirmed exoplanet, millions of real galaxies, and
the Solar System down to its asteroid belts. Built with Python and
Three.js; one command starts the viewer.

**What is inside**

- **6,473 exoplanets** from the NASA Exoplanet Archive, each with a
  rendered portrait and its full measured data — mass, radius, orbital
  period, semi-major axis, distance (parsec and light-years), discovery
  year and method, and the host star's mass, radius, luminosity,
  spectral type and temperature. Values the archive does not list are
  left blank, never invented.
- **Planet view** — a rotatable 4K globe for every planet, its host
  star simulated beside it (real radius, colour from temperature and
  spectral type), and Earth's Moon in real orbit.
- **Solar Systems** — all 4,865 exoplanet host systems plus our own
  Solar System: planets on their orbits, 430 moons, Saturn's rings,
  dwarf planets, and the asteroid and Kuiper belts with the full
  1.6-million-object asteroid catalogue. Click anything for details.
- **Galaxy Map** — 46 famous galaxies in 3D at their real positions,
  plus the GLADE+ catalogue: **22.4 million galaxies** with names,
  loaded in tiers, searchable, and clickable. Clicking a galaxy shows
  its real DSS2 sky-survey image.
- **Universe Map** — hierarchical zoom from superclusters down through
  clusters and groups to individual galaxies, with nebulae and a
  schematic cosmic web.
- **Free zoom everywhere** — zoom toward the cursor, at constant
  speed, straight through objects if you keep scrolling. Nothing
  stops the camera.

**Real vs. imagined — labelled honestly**

- Solar System planets, the Moon and the Sun use real NASA textures.
- Galaxy detail images are real DSS2 survey cutouts.
- Exoplanet portraits and the 3D galaxy disks are artist's
  impressions computed from each object's own data (temperature,
  radius, type) — no photograph of an exoplanet or of most galaxies
  exists, and the viewer says so.
- The cosmic web layer is schematic, derived from known cluster
  positions, and labelled as such.

## Run it

Requires Python 3.10+ and an internet connection for the first run
(the NASA archive download).

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS / Linux
pip install -r requirements.txt
python exoplanets.py         # downloads the archive, renders all portraits
python viewer_all.py         # then open http://127.0.0.1:8000
```

## Optional data layers

The big catalogues are not in this repository (they are gigabytes);
the fetch scripts rebuild them locally:

```bash
python fetch_galaxy_catalog.py   # GLADE v2.4 — 2.97M galaxies
python fetch_gladeplus.py        # GLADE+ — 22.4M galaxies (large download)
```

Restart `viewer_all.py` after fetching and the Galaxy Map picks the
data up automatically. `python upgrade.py` refreshes the planet
archive and re-renders only new or changed planets.

## Layout

| File | What it does |
| --- | --- |
| `viewer_all.py` | The whole viewer: HTTP server + Three.js app (planet, Solar Systems, Galaxy Map, Universe Map) |
| `exoplanets.py` | Downloads the NASA Exoplanet Archive, computes physics, renders portraits and plots |
| `render_planets.py` | Planet portrait renderer (per-planet look from its data) |
| `fetch_gladeplus.py` | Builds the GLADE+ 22.4M-galaxy viewer data |
| `fetch_galaxy_catalog.py` | Builds the GLADE v2.4 galaxy data |
| `upgrade.py` | Incremental archive refresh (`--dry-run` supported) |
| `report.py` | Generates the project report PDF |
| `plots_3d.py`, `make_interactive_viewer.py`, `rebuild_merged_viewer.py` | 3D plots and the standalone merged viewer |
| `interactive/vendor/` | Vendored Three.js (r147) and OrbitControls |

Generated data (`data/`, `output/`, texture caches) is git-ignored and
rebuilt by the scripts above.

## Data sources

NASA Exoplanet Archive (planets and host stars) · GLADE+ / GLADE
galaxy catalogues · Minor Planet Center (asteroids) · DSS2 via STScI
(real galaxy images) · NASA/USGS imagery for Solar System bodies.

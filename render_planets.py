#!/usr/bin/env python3
"""
render_planets.py — individual realistic 3D portraits of EVERY planet
======================================================================
One Earth-from-space style render per planet in the NASA Exoplanet
Archive (plus Earth itself as the reference), saved as
``output/planets/<planet-name>.jpg`` (1024x1024, JPEG quality 95), with a contact-sheet
gallery and an index CSV (``output/planets_index.csv``) that records
every assumption made for every planet.

How a planet is drawn (no photos exist — these are procedural
artist's impressions, built from data):
---------------------------------------------------------------
* The render is an orthographic projection of a sphere: a procedural
  texture is painted on a latitude/longitude grid (512x1024 in v2 —
  NumPy + SciPy Gaussian-smoothed noise fields, seeded by the planet's
  NAME so every planet gets a unique pattern), then sampled onto the
  visible disc and lit like a real space photo:
  - day-night terminator with a soft edge AND a warm twilight tint
    hugging the terminator;
  - the day side takes the STAR'S colour — warm orange under a red
    dwarf, near-white under a Sun-like star, cool blue under a hot star;
  - white clouds cast soft SHADOWS on the ground beneath them;
  - blue oceans carry a bright sun-GLINT spot near the sub-solar point;
  - a broad limb-scattering glow fades in from the edge of the disc,
    plus the thin atmosphere rim and halo;
  - a whisper of photographic grain so smooth gradients do not band.
  Pure NumPy + Pillow — with ``--workers 4`` the full 6,469-planet
  render takes ~20 minutes on a 4-core machine.
* Rocky temperate planets (and Earth): blue oceans, noise-based
  continents (green/brown by humidity and temperature), white polar
  ice caps, swirling white clouds — the NASA "Blue Marble" look.
  EXCEPTION: Proxima Cen b gets the PHL @ UPR Arecibo style instead —
  an orange-brown rocky desert surface with white cloud streaks and
  no blue oceans, because that is the look Lucifer asked for.
* Starlight matters (Nov 2026 rebuild): a temperate rocky world does
  NOT automatically get the Blue Marble look. Its star's light decides:
  around a Sun-like star it stays blue and Earth-like; around a dim red
  dwarf (low ``st_lum``) it dries out into the warm orange Proxima-like
  palette, blended smoothly by luminosity in between. The blend is done
  inside the Earth-like texture itself, so Sun-like worlds render
  bit-identically to before and the starfield stays put.
* Famous planets follow their published artist impressions (NASA /
  PHL @ UPR Arecibo / ESA / ESO) where one exists — the TRAPPIST-1
  system (NASA flyaround: 1b volcanic like Io, 1c warm rock with a
  night-side ice cap, 1d water only in a terminator band, 1e/1f water
  worlds with growing ice caps, 1g Neptune-like haze, 1h Europa-like
  ice), WASP-12b pitch black (albedo 0.064, ESA/Hubble), GJ 1214b a
  steamy waterworld (NASA/Hubble), HD 189733b deep blue (Hubble),
  Kepler-452b Earth-like but very cloudy (NASA/JPL), K2-18b a hazy
  ocean ("Hycean") world, 55 Cancri e a lava world. Each reference is
  recorded in that planet's assumptions. No real photos exist for ANY
  exoplanet — every one of these is an artist's impression built from
  measured data, and the project says so everywhere.
* Hot rocky planets: dry tan/brown rock, few clouds, no ice.
* Cold rocky planets: white-blue ice with grey-blue variation.
* Super-Earths: rocky, thicker haze.
* Mini-Neptunes / Neptunes: pale blue-grey haze with faint bands.
* Gas giants: Juno-style horizontal cloud bands with turbulence,
  redder and stormier the hotter (a Great-Red-Spot-like storm on
  hot Jupiters); cold giants get pale cream/blue bands.

Assumptions (documented per planet in planets_index.csv):
---------------------------------------------------------
* Radius missing (50 planets) -> estimated from mass with a rough
  mass-radius relation; if mass is missing too, R = 1.5 R_earth is
  assumed and the type is marked "unknown".
* Temperature missing -> the archive's own pl_eqt if present,
  otherwise 500 K is assumed and marked.
* The archive's composite table sometimes fills in a radius/mass
  that was never measured (e.g. Proxima Cen b R = 1.02 R_earth) —
  those values are USED for the render (they are the archive's best
  estimate) and the index notes they are estimates.

v3 — full planet information in the index: every row of
``planets_index.csv`` also carries the planet's measured mass,
radius, orbital period, semi-major axis, distance from Earth (parsec
AND light-years), discovery year and method, host-star name, and the
star's mass, radius, luminosity, spectral type and effective
temperature — straight from the NASA archive (``data/``
``nasa_exoplanets.csv``). A value the archive does not list is left
BLANK in the index, never invented. The star's spectral type is
missing for ~4,000 planets and its temperature for ~300 — the archive
itself does not publish them. Distance in light-years is just the
parsec distance x 3.26156.

Run:   python render_planets.py              (renders every planet)
       python render_planets.py --limit 20   (first 20 only, for testing)
       python render_planets.py --sheets-only
"""

import argparse
import math
import re
import time
import zlib
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates, zoom

BASE = Path(__file__).resolve().parent
CACHE_PATH = BASE / "data" / "nasa_exoplanets.csv"
PLANETS_DIR = BASE / "output" / "planets"
SHEETS_DIR = BASE / "output" / "contact_sheets"
INDEX_PATH = BASE / "output" / "planets_index.csv"

TEX_H, TEX_W = 512, 1024         # texture grid (lat x lon) — v2: 1.78x the
                                # pixels of the old 384x768, so portraits
                                # stay crisp at 1024 px even on close zoom
SIZE = 1024                      # output image size (px)
LIGHT = np.array([0.55, 0.35, 0.75])   # sun direction (x right, y up, z to viewer)
LIGHT = LIGHT / np.linalg.norm(LIGHT)

# Smoothing-scale factor for _smooth_field: the sigmas in the texture
# calls were tuned on the 384-row grid with a x2 multiplier, so the
# multiplier must grow with the grid to keep continents/bands the same
# angular size while the finer grid adds detail.
SIG_SCALE = 2.0 * TEX_H / 384.0


# --------------------------------------------------------------------------
# Procedural texture helpers
# --------------------------------------------------------------------------
def _smooth_field(rng, shape, sigmas):
    """Sum of Gaussian-smoothed white-noise fields, normalised to 0..1.

    ``sigmas`` is a list of (sigma_lat, sigma_lon, weight). Longitude
    wraps around (mode='wrap' on that axis) so the texture has no seam
    where the sphere closes."""
    out = np.zeros(shape)
    for sig_lat, sig_lon, weight in sigmas:
        # SIG_SCALE keeps feature sizes identical to the 384-row grid
        # while the finer grid adds detail (see SIG_SCALE above).
        s_lat, s_lon = sig_lat * SIG_SCALE, sig_lon * SIG_SCALE
        # v2 — wide blurs are generated on a coarser grid and
        # upsampled: a field smoothed with sigma S only carries detail
        # at scale ~S, so drawing it at ~S/3 pixels per blur radius and
        # stretching it back with bilinear interpolation looks the same
        # and is many times faster (the old code filtered the full
        # 512x1024 grid with kernel radii over 100 px). The field
        # stays seeded and deterministic.
        ds = 1
        while ds < 8 and min(s_lat, s_lon) / ds > 4.0:
            ds *= 2
        if ds > 1:
            small = rng.normal(size=(max(8, shape[0] // ds),
                                     max(8, shape[1] // ds)))
            sm = gaussian_filter(small, sigma=(s_lat / ds, s_lon / ds),
                                 mode=("nearest", "wrap"))
            field = zoom(sm, (shape[0] / sm.shape[0],
                              shape[1] / sm.shape[1]),
                         order=1, mode="nearest")
        else:
            raw = rng.normal(size=shape)
            field = gaussian_filter(raw, sigma=(s_lat, s_lon),
                                    mode=("nearest", "wrap"))
        out += weight * field
    out -= out.min()
    mx = out.max()
    return out / mx if mx > 0 else out


def _smoothstep(x, lo, hi):
    t = np.clip((x - lo) / (hi - lo), 0, 1)
    return t * t * (3 - 2 * t)


def _lat_grid():
    """Latitude in degrees for each texture row (90 at the top)."""
    return np.linspace(90, -90, TEX_H)[:, None] * np.ones((1, TEX_W))


def _earth_like_texture(rng, teq, warmth=0.0, cloud_boost=1.0,
                        land_thresh=None, ice_edge=None):
    """Blue Marble style: oceans, continents, ice caps, clouds.

    Returns (rgb, cloud_alpha): rgb in 0..1, cloud_alpha 0..1.
    Hotter planets get browner land and less ice; colder ones more ice.

    ``warmth`` (0..1) is the red-dwarf starlight factor: 0 = Sun-like
    star, full Blue Marble look; 1 = dim red dwarf, the dry orange
    Proxima-like palette — oceans shrink away, land turns ochre/rust,
    polar ice fades. The same noise fields are drawn in the same order
    whatever ``warmth`` is, so the starfield drawn afterwards from the
    same rng is untouched.
    ``cloud_boost`` multiplies cloud cover (Kepler-452b's thick cloudy
    skies). ``land_thresh`` / ``ice_edge`` override the ocean fraction
    and ice-cap size (TRAPPIST-1e/1f water worlds).

    Photoreal note (Nov 2026): the first version used hard land/ocean
    thresholds and flat land colours, so generic Earth-like worlds
    looked like a cartoon map — blocky continents, hard coastlines.
    The coast is now a soft blend over a wiggly shoreline and the land
    has medium-scale hue variation, so it reads like a real photo of a
    planet (the Earth Blue Marble benchmark). That intentionally
    changes every Earth-like portrait versus the earlier version."""
    lat = _lat_grid()
    land_field = _smooth_field(rng, (TEX_H, TEX_W),
                               [(6, 12, 1.0), (2.5, 5, 0.25), (1, 2, 0.10)])
    humid = _smooth_field(rng, (TEX_H, TEX_W), [(6, 12, 1.0)])
    detail = _smooth_field(rng, (TEX_H, TEX_W), [(1.5, 3, 1.0)])
    ice_noise = _smooth_field(rng, (TEX_H, TEX_W), [(3, 6, 1.0)])
    cloud_field = _smooth_field(rng, (TEX_H, TEX_W),
                                [(1.5, 6, 1.0), (0.8, 3, 0.5)])
    # Drawn last so the five fields above keep their original values:
    # fine coastline wiggle, medium-scale land hue variation, and fine
    # grain so continents are not one flat fill.
    coast = _smooth_field(rng, (TEX_H, TEX_W), [(1, 2, 1.0)])
    hue_var = _smooth_field(rng, (TEX_H, TEX_W), [(2.5, 5, 1.0)])
    grain = _smooth_field(rng, (TEX_H, TEX_W), [(0.7, 1.5, 1.0)])

    # Ocean: deep saturated blue, lighter turquoise in the shallows
    # near coasts. (Earlier version was washed out by too much cloud.)
    ocean = np.zeros((TEX_H, TEX_W, 3))
    ocean[..., 0] = 0.01 + 0.04 * detail
    ocean[..., 1] = 0.16 + 0.10 * detail
    ocean[..., 2] = 0.48 + 0.14 * detail
    if land_thresh is None:
        land_thresh = 0.58 * (1.0 - warmth)

    # Land: green where humid, brown where dry; hotter -> browner.
    # hue_var gives medium-scale green/brown patchiness so continents
    # are not one flat fill, and the detail modulation is stronger.
    aridity = float(np.clip((teq - 280) / 180, 0, 1))
    green = np.array([0.06 + 0.05 * aridity, 0.36 - 0.12 * aridity, 0.10])
    brown = np.array([0.55, 0.42, 0.22])
    humid_eff = np.clip(humid + 0.30 * (hue_var - 0.5), 0, 1)
    land_col = green[None, None, :] * humid_eff[..., None] \
        + brown[None, None, :] * (1 - humid_eff[..., None])
    land_col *= (0.8 + 0.4 * detail[..., None])
    land_col *= (0.85 + 0.3 * grain[..., None])
    if warmth > 0.0:
        # Warm dry land — the PHL Proxima palette, built from the same
        # fields: ochre plains, rust lowlands, tan highlands. The
        # highland/lowland transitions are soft blends, not hard cuts —
        # hard thresholds paint cartoon islands on the disc.
        ochre = np.array([0.72, 0.42, 0.16])
        rust = np.array([0.55, 0.28, 0.10])
        tan = np.array([0.84, 0.64, 0.40])
        warm_land = ochre[None, None, :] * (0.85 + 0.3 * detail[..., None])
        high_mix = _smoothstep(land_field, 0.58, 0.68)
        warm_land = warm_land * (1 - high_mix[..., None]) \
            + (tan * (0.9 + 0.2 * detail[..., None])) * high_mix[..., None]
        low_mix = 1.0 - _smoothstep(land_field, 0.30, 0.38)
        warm_land = warm_land * (1 - low_mix[..., None]) \
            + (rust * (0.9 + 0.2 * detail[..., None])) * low_mix[..., None]
        land_col = (1.0 - warmth) * land_col + warmth * warm_land
    # High, dry interiors read as desert/tan, not uniform green.
    desert_col = (1.0 - warmth) * np.array([0.58, 0.46, 0.26]) \
        + warmth * np.array([0.84, 0.64, 0.40])
    desert_col = desert_col * (0.9 + 0.2 * detail[..., None])
    desert_mix = _smoothstep(land_field, 0.72, 0.78)
    land_col = land_col * (1 - desert_mix[..., None]) \
        + desert_col * desert_mix[..., None]

    # Soft coast: blend ocean into land over a wiggly shoreline
    # (coast noise makes the coastline fractal instead of a smooth
    # threshold edge), instead of a hard land/ocean cut.
    land_field_eff = land_field + (coast - 0.5) * 0.10
    mix = _smoothstep(land_field_eff, land_thresh - 0.04,
                      land_thresh + 0.05)
    rgb = ocean * (1 - mix[..., None]) + land_col * mix[..., None]
    # Turquoise shallows just offshore.
    shallow = (land_field > land_thresh - 0.06) & (land_field <= land_thresh)
    rgb[shallow] = 0.5 * rgb[shallow] + 0.5 * np.array([0.03, 0.45, 0.55])

    # Ice caps: edge moves toward the poles as the planet gets hotter,
    # and fades out entirely under red-dwarf light (no polar caps in
    # the PHL Proxima look — a tidally locked world has no Earth-like
    # polar ice).
    if ice_edge is None:
        ice_edge = float(np.clip(68 - (teq - 255) / 6, 52, 80)) + warmth * 40.0
    ice = (np.abs(lat) > ice_edge - 6 + 10 * ice_noise)
    rgb[ice] = (0.92, 0.94, 0.97)

    # Clouds: PATCHY, not a blanket — about a third of the disc, in
    # streaks and swirls, so oceans and continents stay visible.
    cloud_alpha = _smoothstep(cloud_field, 0.62, 0.80) * 0.85
    if cloud_boost != 1.0:
        cloud_alpha = np.clip(cloud_alpha * cloud_boost, 0, 1)
    cloud_alpha[ice] *= 0.4   # fewer visible clouds over the ice caps
    return rgb, cloud_alpha


def _banded_texture(rng, teq, hot=True, palette=None, storm=True):
    """Juno-style gas giant: horizontal bands + turbulence + storm spot.

    ``palette`` overrides the temperature-based colours (HD 189733b's
    deep blue). ``storm`` toggles the Great-Red-Spot-like storm.
    Defaults reproduce the original exactly."""
    lat = _lat_grid()
    turb = _smooth_field(rng, (TEX_H, TEX_W), [(4, 8, 1.0), (1.5, 3, 0.4)])
    # v2: a slow swirl field shears the bands sideways, so the cloud
    # decks get the turbulent, wavy look of real Juno photos instead
    # of straight stripes.
    swirl = _smooth_field(rng, (TEX_H, TEX_W), [(3, 9, 1.0)])
    lat_eff = lat + (turb - 0.5) * 22.0 + (swirl - 0.5) * 14.0  # wavy band edges
    n_bands = 6 if hot else 5
    band = 0.5 + 0.5 * np.sin(np.deg2rad(lat_eff) * n_bands * 2
                              + 0.8 * np.sin(np.deg2rad(lat_eff) * 3))
    band = np.clip(band + (turb - 0.5) * 0.55, 0, 1)
    if palette is None:
        if teq >= 1500:
            palette = [(0.62, 0.22, 0.10), (0.88, 0.48, 0.22),
                       (0.95, 0.76, 0.52), (0.72, 0.38, 0.18)]
        elif teq >= 900:
            palette = [(0.78, 0.45, 0.22), (0.92, 0.68, 0.42),
                       (0.96, 0.86, 0.66), (0.60, 0.38, 0.22)]
        elif teq >= 400:
            palette = [(0.72, 0.55, 0.38), (0.88, 0.72, 0.52),
                       (0.82, 0.66, 0.48), (0.55, 0.42, 0.30)]
        else:  # cold giant: pale cream / blue-grey
            palette = [(0.78, 0.80, 0.84), (0.90, 0.86, 0.74),
                       (0.68, 0.76, 0.84), (0.86, 0.84, 0.78)]
    pal = np.array(palette)
    pos = band * (len(pal) - 1)
    i0 = np.clip(np.floor(pos).astype(int), 0, len(pal) - 2)
    frac = (pos - i0)[..., None]
    rgb = pal[i0] * (1 - frac) + pal[i0 + 1] * frac
    fine = _smooth_field(rng, (TEX_H, TEX_W), [(1, 2, 1.0)])
    rgb *= (0.93 + 0.10 * fine[..., None])
    # Great-Red-Spot-like storm (hot giants only), an elliptical rust patch.
    if storm and teq >= 900:
        lon = np.linspace(0, 360, TEX_W)[None, :] * np.ones((TEX_H, 1))
        lon0 = rng.uniform(60, 300)
        dlon = np.minimum(np.abs(lon - lon0), 360 - np.abs(lon - lon0))
        spot = np.exp(-((lat + 20) / 9.0) ** 2 - (dlon / 26.0) ** 2)
        spot_col = np.array([0.78, 0.32, 0.16])
        rgb = rgb * (1 - spot[..., None] * 0.85) + spot_col * spot[..., None] * 0.85
    return rgb, np.zeros((TEX_H, TEX_W))


def _hazy_texture(rng, teq):
    """Mini-Neptune / Neptune: pale blue-grey haze, faint bands."""
    lat = _lat_grid()
    base = np.zeros((TEX_H, TEX_W, 3))
    if teq >= 600:
        c_top, c_bot = (0.62, 0.70, 0.80), (0.45, 0.55, 0.68)
    else:
        # Cold hazy world: deeper blue so it reads differently from the
        # pale warm mini-Neptunes.
        c_top, c_bot = (0.42, 0.56, 0.78), (0.28, 0.42, 0.66)
    t = (lat + 90) / 180.0
    for ch in range(3):
        base[..., ch] = c_bot[ch] + (c_top[ch] - c_bot[ch]) * t
    faint = _smooth_field(rng, (TEX_H, TEX_W), [(5, 10, 1.0)])
    base *= (0.88 + 0.18 * faint[..., None])
    band = 0.5 + 0.5 * np.sin(np.deg2rad(lat) * 8)
    base *= (0.90 + 0.16 * band[..., None])
    swirl = _smooth_field(rng, (TEX_H, TEX_W), [(2, 5, 1.0)])
    base *= (0.94 + 0.10 * swirl[..., None])
    return base, np.zeros((TEX_H, TEX_W))


def _dry_rocky_texture(rng, teq):
    """Hot / dry rocky world: tan-brown rock, dark patches, few clouds.
    The colour drifts gently across the disc (rust flats, dark basalt,
    pale dust) with fine grain and small dark crater spots, so it reads
    as real terrain like Mars — not one flat tan fill, and not cartoon
    blobs either (hard-edged patches look painted on)."""
    land = _smooth_field(rng, (TEX_H, TEX_W),
                         [(6, 12, 1.0), (2, 4, 0.5)])
    dark = _smooth_field(rng, (TEX_H, TEX_W), [(4, 8, 1.0)])
    fine = _smooth_field(rng, (TEX_H, TEX_W), [(1, 2, 1.0)])
    hue = _smooth_field(rng, (TEX_H, TEX_W), [(2.5, 5, 1.0)])
    base_col = np.array([0.52, 0.38, 0.24]) if teq < 700 else \
        np.array([0.58, 0.34, 0.20])
    dark_col = np.array([0.30, 0.22, 0.15])
    rgb = base_col[None, None, :] * (0.7 + 0.6 * land[..., None])
    # Continuous hue drift (no hard patches): rust where hue is high,
    # dark basalt where it is low, blended gradually.
    tint = hue - 0.5
    rgb = rgb + np.clip(tint, 0, None)[..., None] * 0.35 \
        * (np.array([0.58, 0.33, 0.16]) - base_col)
    rgb = rgb + np.clip(-tint, 0, None)[..., None] * 0.35 \
        * (np.array([0.30, 0.22, 0.15]) - base_col)
    rgb = rgb * (1 - dark[..., None] * 0.45) + dark_col * dark[..., None] * 0.45
    rgb *= (0.9 + 0.2 * fine[..., None])
    rgb[fine > 0.88] *= 0.82  # small dark crater spots
    lat = _lat_grid()
    if teq < 250:  # cold enough for polar ice even on a dry world
        rgb[np.abs(lat) > 70] = (0.88, 0.90, 0.94)
    return rgb, np.zeros((TEX_H, TEX_W))


def _proxima_b_texture(rng, teq):
    """Proxima Cen b, PHL @ UPR Arecibo style: an orange-brown rocky
    desert world under a red dwarf — warm ochre terrain, darker rust
    lowlands, pale tan highlands, and patchy white cloud streaks.
    Deliberately NO blue oceans: the PHL artist impression shows a dry,
    rust-coloured surface, and Proxima b has no real photo — this is
    the look Lucifer asked for (27 Nov 2026), not the generic
    Earth-like blue that rocky-temperate planets get by default."""
    terrain = _smooth_field(rng, (TEX_H, TEX_W),
                            [(6, 12, 1.0), (2.5, 5, 0.4), (1, 2, 0.15)])
    detail = _smooth_field(rng, (TEX_H, TEX_W), [(1.5, 3, 1.0)])
    dark = _smooth_field(rng, (TEX_H, TEX_W), [(4, 8, 1.0)])
    ochre = np.array([0.72, 0.42, 0.16])
    rust = np.array([0.55, 0.28, 0.10])
    tan = np.array([0.84, 0.64, 0.40])
    dark_col = np.array([0.38, 0.20, 0.08])
    rgb = ochre[None, None, :] * (0.85 + 0.3 * terrain[..., None])
    high = terrain > 0.62
    rgb[high] = tan * (0.9 + 0.2 * detail[high][:, None])
    low = terrain < 0.35
    rgb[low] = rust * (0.9 + 0.2 * detail[low][:, None])
    rgb = rgb * (1 - dark[..., None] * 0.4) + dark_col * dark[..., None] * 0.4
    # Patchy white cloud streaks, like the PHL impression — about a
    # third of the disc, so the orange surface stays visible.
    cloud_field = _smooth_field(rng, (TEX_H, TEX_W),
                                [(1.5, 6, 1.0), (0.8, 3, 0.5)])
    cloud_alpha = _smoothstep(cloud_field, 0.60, 0.78) * 0.85
    return rgb, cloud_alpha


def _lon_grid():
    """Longitude in degrees for each texture column (0..360)."""
    return np.linspace(0, 360, TEX_W)[None, :] * np.ones((TEX_H, 1))


def _volcanic_texture(rng, teq):
    """Io-like volcanic world (TRAPPIST-1b, NASA flyaround): dark
    basalt plains, yellow sulphur deposits, glowing orange lava spots.
    No oceans, no clouds — volcanoes resurface the whole planet."""
    base = _smooth_field(rng, (TEX_H, TEX_W), [(6, 12, 1.0), (2, 4, 0.5)])
    sulphur = _smooth_field(rng, (TEX_H, TEX_W), [(3, 6, 1.0)])
    lava = _smooth_field(rng, (TEX_H, TEX_W), [(1, 2, 1.0)])
    rgb = np.zeros((TEX_H, TEX_W, 3))
    rgb[...] = np.array([0.13, 0.11, 0.09]) * (0.8 + 0.4 * base[..., None])
    s_mask = sulphur > 0.62
    rgb[s_mask] = np.array([0.82, 0.66, 0.20]) * (0.85 + 0.3 * base[s_mask][:, None])
    l_mask = lava > 0.86
    rgb[l_mask] = np.array([0.95, 0.42, 0.08])
    return rgb, np.zeros((TEX_H, TEX_W))


def _night_ice_texture(rng, teq):
    """Warm rocky world with a small ice cap on the side that never
    faces its star (TRAPPIST-1c, NASA flyaround). The cap sits around
    longitude 180 — the anti-stellar point."""
    rgb, _ = _dry_rocky_texture(rng, teq)
    lat = _lat_grid()
    lon = _lon_grid()
    dlon = np.minimum(np.abs(lon - 180.0), 360.0 - np.abs(lon - 180.0))
    edge = _smooth_field(rng, (TEX_H, TEX_W), [(3, 6, 1.0)])
    # Small patch only (radius ~14 deg, centred below the equator on
    # the night side): the first version covered a third of the disc.
    dist = np.sqrt(dlon ** 2 + (lat + 35.0) ** 2)
    ice = dist < 14 + 6 * edge
    rgb[ice] = (0.92, 0.94, 0.97)
    return rgb, np.zeros((TEX_H, TEX_W))


def _terminator_band_texture(rng, teq):
    """Dry rocky world with liquid water only in a thin band along the
    terminator — the day/night divide (TRAPPIST-1d, NASA flyaround).
    The band sits at longitudes 90 and 270 with a wavy shoreline."""
    rgb, _ = _dry_rocky_texture(rng, teq)
    lon = _lon_grid()
    waver = _smooth_field(rng, (TEX_H, TEX_W), [(3, 6, 1.0)])
    d = np.minimum(np.abs(lon - 90.0), np.abs(lon - 270.0))
    # Wide enough (~20 deg half-width) to read as a blue strip along
    # both limbs of the portrait; the first version (10 deg) was a
    # hairline sliver at the very edge.
    band = d < 20 + 8 * (waver - 0.5)
    rgb[band] = np.array([0.03, 0.30, 0.55])
    cloud_field = _smooth_field(rng, (TEX_H, TEX_W), [(1.5, 6, 1.0)])
    cloud_alpha = _smoothstep(cloud_field, 0.68, 0.85) * 0.6
    return rgb, cloud_alpha


def _steamy_waterworld_texture(rng, teq):
    """Steamy waterworld (GJ 1214b, NASA/Hubble): a deep blue ocean
    wrapped in a thick blanket of steam. Most of the disc is white-grey
    cloud; the blue shows through in patches."""
    var = _smooth_field(rng, (TEX_H, TEX_W), [(6, 12, 1.0), (2, 4, 0.5)])
    rgb = np.zeros((TEX_H, TEX_W, 3))
    rgb[..., 0] = 0.04 + 0.05 * var
    rgb[..., 1] = 0.22 + 0.10 * var
    rgb[..., 2] = 0.48 + 0.12 * var
    steam = _smooth_field(rng, (TEX_H, TEX_W),
                            [(1.5, 6, 1.0), (0.8, 3, 0.5)])
    # Streaky steam, stretched in longitude like Earth's cloud bands,
    # so it reads as weather rather than round spots.
    cloud_alpha = _smoothstep(steam, 0.42, 0.62) * 0.95
    return rgb, cloud_alpha


def _pitch_black_texture(rng, teq):
    """Pitch-black hot Jupiter (WASP-12b, ESA/Hubble 2017): albedo 0.064
    at most — black as fresh asphalt. It still glows faintly red from
    its own heat, like hot metal, so the disc is near-black with a dull
    dark-red sheen."""
    glow = _smooth_field(rng, (TEX_H, TEX_W), [(4, 8, 1.0), (1.5, 3, 0.5)])
    excess = np.clip(glow - 0.45, 0, None)
    rgb = np.zeros((TEX_H, TEX_W, 3))
    rgb[..., 0] = 0.02 + 0.20 * excess
    rgb[..., 1] = 0.015 + 0.05 * excess
    rgb[..., 2] = 0.015 + 0.03 * excess
    return rgb, np.zeros((TEX_H, TEX_W))


def _hycean_texture(rng, teq):
    """Hycean world (K2-18b): a temperate ocean under a thick hydrogen
    haze — blue-green water softened by haze, with broken white cloud.
    JWST found methane (and a possible hint of dimethyl sulphide) in its
    atmosphere; the surface itself is still an artist's guess."""
    var = _smooth_field(rng, (TEX_H, TEX_W), [(6, 12, 1.0)])
    detail = _smooth_field(rng, (TEX_H, TEX_W), [(1.5, 3, 1.0)])
    rgb = np.zeros((TEX_H, TEX_W, 3))
    rgb[..., 0] = 0.05 + 0.08 * var
    rgb[..., 1] = 0.32 + 0.12 * var
    rgb[..., 2] = 0.38 + 0.10 * var
    rgb *= (0.9 + 0.2 * detail[..., None])
    # hydrogen haze: pale wash, stronger toward the poles
    lat = _lat_grid()
    haze = 0.25 + 0.35 * (np.abs(lat) / 90.0)
    rgb = rgb * (1 - haze[..., None] * 0.5) \
        + np.array([0.62, 0.70, 0.72]) * (haze[..., None] * 0.5)
    cloud_field = _smooth_field(rng, (TEX_H, TEX_W), [(1.5, 6, 1.0)])
    cloud_alpha = _smoothstep(cloud_field, 0.60, 0.78) * 0.7
    return rgb, cloud_alpha


def _lava_world_texture(rng, teq):
    """Lava world (55 Cancri e): a dark basalt crust cracked by glowing
    orange lava flows. The dayside is hot enough to melt rock; the
    cracks are the only bright features."""
    base = _smooth_field(rng, (TEX_H, TEX_W), [(6, 12, 1.0), (2, 4, 0.5)])
    cracks = _smooth_field(rng, (TEX_H, TEX_W),
                           [(0.7, 1.5, 1.0), (0.35, 0.7, 0.5)])
    rgb = np.array([0.09, 0.07, 0.06])[None, None, :] * (0.8 + 0.4 * base[..., None])
    # Broad glowing veins with a warm halo: the first version only lit
    # the rare pixels above 0.90, so the disc showed a few tiny dots.
    hot = _smoothstep(cracks, 0.60, 0.75)
    warm = _smoothstep(cracks, 0.45, 0.65) * 0.5
    rgb[..., 0] = np.clip(rgb[..., 0] + hot * 0.90 + warm * 0.45, 0, 1)
    rgb[..., 1] = np.clip(rgb[..., 1] + hot * 0.38 + warm * 0.15, 0, 1)
    rgb[..., 2] = np.clip(rgb[..., 2] + hot * 0.05 + warm * 0.02, 0, 1)
    return rgb, np.zeros((TEX_H, TEX_W))


def _icy_texture(rng, teq):
    """Frozen world: white-blue ice with grey-blue variation. The
    contrast is kept strong enough to read at portrait scale — a
    near-flat white ball does not look like a real icy moon (Europa
    shows clear lineae and blue-grey marbling)."""
    var = _smooth_field(rng, (TEX_H, TEX_W), [(5, 10, 1.0), (2, 4, 0.5)])
    rgb = np.zeros((TEX_H, TEX_W, 3))
    rgb[..., 0] = 0.60 + 0.28 * var
    rgb[..., 1] = 0.68 + 0.22 * var
    rgb[..., 2] = 0.82 + 0.15 * var
    cracks = _smooth_field(rng, (TEX_H, TEX_W), [(1, 2, 1.0)])
    rgb[cracks > 0.78] *= 0.62
    patch = _smooth_field(rng, (TEX_H, TEX_W), [(2, 4, 1.0)])
    m = patch > 0.62
    rgb[m] *= np.array([0.75, 0.82, 0.92])
    return rgb, np.zeros((TEX_H, TEX_W))


# --------------------------------------------------------------------------
# Classification — radius + temperature -> render style
# --------------------------------------------------------------------------
def classify_planet(radius_re, teq_k, mass_me):
    """Decide how a planet should look, and what had to be assumed.

    Returns (type_key, type_label, radius_used, teq_used, assumptions).
    ``radius_re`` / ``teq_k`` / ``mass_me`` may be None / NaN.
    """
    import math
    assumptions = []
    r = None if radius_re is None or (isinstance(radius_re, float)
                                      and math.isnan(radius_re)) else float(radius_re)
    t = None if teq_k is None or (isinstance(teq_k, float)
                                  and math.isnan(teq_k)) else float(teq_k)
    m = None if mass_me is None or (isinstance(mass_me, float)
                                    and math.isnan(mass_me)) else float(mass_me)
    if r is None:
        if m is not None:
            # Rough mass-radius relation (rocky below ~10 M_earth,
            # puffier above). An estimate, documented as such.
            r = m ** 0.27 if m < 10 else min(11.0, 1.8 * m ** 0.12)
            assumptions.append(
                f"radius not measured; estimated R={r:.2f} R_earth from "
                f"mass {m:.2f} M_earth (rough mass-radius relation)")
        else:
            r = 1.5
            assumptions.append("radius and mass both unknown; assumed "
                               "R=1.5 R_earth (generic super-Earth size)")
    if t is None:
        t = 500.0
        assumptions.append("temperature unknown; assumed Teq=500 K "
                           "(mildly warm default) for the render")
    # Rocky worlds (R < 2 R_earth): temperature decides the look, not
    # just the size. Above ~1000 K the surface is MOLTEN — dark basalt
    # with glowing lava cracks, never oceans or clouds. (55 Cnc e was
    # rendered Earth-like by the old code because super-Earths skipped
    # the temperature check entirely; fixed 2026-11-27.)
    if r < 2.0:
        if t > 1000:
            kind = "rocky_lava"
        elif t < 200:
            kind = "rocky_cold"
        elif t > 380:
            kind = "rocky_hot"
        elif r < 1.6:
            kind = "rocky_temperate"
        else:
            kind = "super_earth"
    elif r < 4.0:
        kind = "mini_neptune"
    elif r < 8.0:
        kind = "neptune"
    else:
        kind = "gas_giant_hot" if t >= 900 else "gas_giant_cold"
    labels = {
        "rocky_temperate": "Rocky, temperate (Earth-like)",
        "rocky_hot": "Rocky, hot and dry",
        "rocky_cold": "Rocky, frozen",
        "rocky_lava": "Rocky, molten lava world",
        "super_earth": "Super-Earth",
        "mini_neptune": "Mini-Neptune (hazy)",
        "neptune": "Neptune-like",
        "gas_giant_hot": "Hot gas giant",
        "gas_giant_cold": "Cold gas giant",
    }
    return kind, labels[kind], r, t, assumptions


def _texture_for(kind, rng, teq):
    """(rgb, cloud_alpha) texture for a planet kind."""
    if kind in ("rocky_temperate", "super_earth"):
        return _earth_like_texture(rng, teq)
    if kind == "rocky_lava":
        return _lava_world_texture(rng, teq)
    if kind == "rocky_hot":
        return _dry_rocky_texture(rng, teq)
    if kind == "rocky_cold":
        return _icy_texture(rng, teq)
    if kind in ("mini_neptune", "neptune"):
        return _hazy_texture(rng, teq)
    return _banded_texture(rng, teq, hot=(kind == "gas_giant_hot"))


def _warmth_from_st_lum(st_lum):
    """Starlight warmth 0..1 from the star's luminosity.

    ``st_lum`` is log10(L/L_sun) from the NASA archive. 0 = Sun-like
    star or brighter (full Blue Marble look); 1 = dim red dwarf at
    log L <= -2.0 (full warm dry Proxima-like look); linear in
    between. Missing/unknown luminosity -> 0 (assume Sun-like light).
    Proxima Cen b (log L -2.82) and TRAPPIST-1 (-3.26) both score 1."""
    if st_lum is None:
        return 0.0
    try:
        log_l = float(st_lum)
    except (TypeError, ValueError):
        return 0.0
    if math.isnan(log_l):
        return 0.0
    return float(np.clip((-0.5 - log_l) / 1.5, 0.0, 1.0))


# --------------------------------------------------------------------------
# Reference looks for famous planets (published artist impressions)
# --------------------------------------------------------------------------
# key (planet name, non-letters stripped, lower-case) ->
# (texture_fn, assumption_note, atmo_rgb, rim_rgb).
# texture_fn takes (rng, teq) and returns (rgb, cloud_alpha).
# atmo/rim are 0..1 RGB triples for the viewer's atmosphere glow and
# the portrait's limb rim. Every note says the look is an artist's
# impression — no real photo exists for any exoplanet.
_SPECIALS = {
    "trappist1b": (
        _volcanic_texture,
        "NASA TRAPPIST-1 flyaround: volcanic world like Jupiter's moon Io; no real photo",
        (0.45, 0.25, 0.10), (0.55, 0.30, 0.10)),
    "trappist1c": (
        _night_ice_texture,
        "NASA TRAPPIST-1 flyaround: warm rocky world, small ice cap on the night side; no real photo",
        (0.60, 0.35, 0.15), (0.60, 0.35, 0.15)),
    "trappist1d": (
        _terminator_band_texture,
        "NASA TRAPPIST-1 flyaround: water only in a thin band along the terminator; no real photo",
        (0.60, 0.35, 0.15), (0.60, 0.35, 0.15)),
    "trappist1e": (
        lambda rng, teq: _earth_like_texture(rng, teq, land_thresh=0.88,
                                             ice_edge=58),
        "NASA TRAPPIST-1 flyaround + 2018 impression: ocean world with large ice caps; no real photo",
        (0.20, 0.53, 1.00), (0.10, 0.38, 0.90)),
    "trappist1f": (
        lambda rng, teq: _earth_like_texture(rng, teq, land_thresh=0.88,
                                             ice_edge=46),
        "NASA TRAPPIST-1 flyaround: ocean world with even larger ice caps than 1e; no real photo",
        (0.20, 0.53, 1.00), (0.10, 0.38, 0.90)),
    "trappist1g": (
        lambda rng, teq: _hazy_texture(rng, teq),
        "NASA TRAPPIST-1 flyaround: rocky world with a Neptune-like hazy atmosphere; no real photo",
        (0.35, 0.50, 0.75), (0.35, 0.50, 0.75)),
    "trappist1h": (
        lambda rng, teq: _icy_texture(rng, teq),
        "NASA TRAPPIST-1 flyaround: ice-covered world like Europa; no real photo",
        (0.65, 0.75, 0.90), (0.65, 0.75, 0.90)),
    "kepler452b": (
        lambda rng, teq: _earth_like_texture(rng, teq, cloud_boost=1.6),
        "NASA/JPL artist concept: Earth-like but very cloudy (runaway greenhouse beginning); no real photo",
        (0.20, 0.53, 1.00), (0.10, 0.38, 0.90)),
    "gj1214b": (
        _steamy_waterworld_texture,
        "NASA/Hubble: steamy waterworld, thick steam atmosphere; no real photo",
        (0.70, 0.75, 0.80), (0.70, 0.75, 0.80)),
    "wasp12b": (
        _pitch_black_texture,
        "ESA/Hubble 2017: pitch black, albedo 0.064 at most, faint red glow from its own heat; no real photo",
        (0.25, 0.05, 0.02), (0.30, 0.06, 0.02)),
    "hd189733b": (
        lambda rng, teq: _banded_texture(
            rng, teq, hot=True, storm=False,
            palette=[(0.04, 0.12, 0.38), (0.08, 0.26, 0.58),
                     (0.05, 0.18, 0.50), (0.12, 0.34, 0.68)]),
        "Hubble: deep blue hot Jupiter; no real photo",
        (0.10, 0.30, 0.80), (0.10, 0.30, 0.80)),
    "hd209458b": (
        lambda rng, teq: _banded_texture(rng, teq, hot=True),
        "ESA/Hubble: scorched hot Jupiter, hydrogen atmosphere evaporating (blue envelope); no real photo",
        (0.20, 0.53, 1.00), (0.10, 0.38, 0.90)),
    "51pegb": (
        lambda rng, teq: _banded_texture(rng, teq, hot=True),
        "ESO: first hot Jupiter, superheated gas giant, silicate clouds; no real photo",
        (0.55, 0.30, 0.12), (0.55, 0.30, 0.12)),
    "kepler16b": (
        lambda rng, teq: _banded_texture(rng, teq, hot=False),
        "NASA/JPL: cold Saturn-like gas giant orbiting two suns; no real photo",
        (0.55, 0.60, 0.70), (0.55, 0.60, 0.70)),
    "k218b": (
        _hycean_texture,
        "JWST-era 'Hycean' candidate: ocean under a thick hydrogen haze; no real photo",
        (0.20, 0.55, 0.60), (0.20, 0.55, 0.60)),
    "55cancrie": (
        _lava_world_texture,
        "Lava world: dark basalt crust, glowing orange lava cracks; no real photo",
        (0.50, 0.25, 0.08), (0.80, 0.35, 0.08)),
}

# The archive calls it "55 Cnc e", which normalises to "55cnce" — NOT
# "55cancrie" (the featured-catalogue spelling "55 Cancri e"). Without
# this alias the lava special never matched and 55 Cnc e fell through
# to the Earth-like texture. Fixed 2026-11-27.
_SPECIALS["55cnce"] = _SPECIALS["55cancrie"]


def _look_for(name, st_lum, kind=None):
    """Decide a planet's look without drawing anything.

    Returns (atmo_rgb, rim_rgb, special) — the viewer atmosphere-glow
    colour, the portrait limb-rim colour, and the _SPECIALS entry (or
    None). Proxima Cen b always gets its exact PHL warm colours.
    For non-special planets the glow/rim blend from blue (Sun-like
    starlight) to warm rust (dim red dwarf) by star luminosity —
    EXCEPT molten lava worlds (kind "rocky_lava"), whose glow and rim
    are always warm orange like 55 Cnc e's: a blue rim around a ball
    of lava would read as an ocean planet at a glance."""
    key = re.sub(r"[^a-z0-9]", "", name.lower())
    if key in ("proximacenb", "proximacentaurib"):
        return (0.52, 0.30, 0.12), (0.52, 0.30, 0.12), None
    special = _SPECIALS.get(key)
    if special is not None:
        return special[2], special[3], special
    if kind == "rocky_lava":
        return (0.55, 0.25, 0.08), (0.80, 0.35, 0.08), None
    w = _warmth_from_st_lum(st_lum)
    atmo = tuple((1.0 - w) * b + w * r
                 for b, r in zip((0.20, 0.53, 1.00), (0.52, 0.30, 0.12)))
    rim = tuple((1.0 - w) * b + w * r
                for b, r in zip((0.10, 0.38, 0.90), (0.52, 0.30, 0.12)))
    return atmo, rim, None


def planet_hint(name, st_lum, kind=None):
    """Cheap per-planet viewer hint (no texture generated): the
    atmosphere-glow colour the 3D viewer should use for this planet.
    Returns {"atmo": [r, g, b]} with 0..1 floats. Pass kind (from
    classify_planet) when known so lava worlds get a warm glow."""
    atmo, _rim, _special = _look_for(name, st_lum, kind)
    return {"atmo": [round(float(c), 3) for c in atmo]}


def texture_for_named_planet(name, radius_re, teq_k, mass_me=None, rng=None,
                             st_lum=None):
    """Texture for a planet BY NAME.

    Returns (kind, label, r_used, t_used, assumptions, rgb, cloud,
    atmo_rgb, rim_rgb). Proxima Cen b gets the PHL-style orange rocky
    look (``_proxima_b_texture``) — exactly as before, byte-identical.
    Famous planets with a published artist impression get their
    reference look from _SPECIALS. Other temperate rocky / super-Earth
    worlds get the starlight blend: warm and dry around dim red
    dwarfs, Blue Marble blue around Sun-like stars. Everything else
    uses its classified kind via ``_texture_for``. Pass the caller's
    ``rng`` when the same generator must go on to be used afterwards
    (render_planet_image draws its starfield from it); otherwise one
    is seeded from CRC32(name), so re-running reproduces the exact
    same picture."""
    kind, label, r_used, t_used, assumptions = classify_planet(
        radius_re, teq_k, mass_me)
    if rng is None:
        rng = np.random.default_rng(zlib.crc32(name.encode("utf-8")))
    atmo, rim, special = _look_for(name, st_lum, kind)
    key = re.sub(r"[^a-z0-9]", "", name.lower())
    if key in ("proximacenb", "proximacentaurib"):
        rgb, cloud = _proxima_b_texture(rng, t_used)
        assumptions = list(assumptions) + [
            "PHL-style artist impression: orange rocky surface + white "
            "clouds (red-dwarf light); no oceans assumed — Proxima b "
            "has no real photo"]
    elif special is not None:
        rgb, cloud = special[0](rng, t_used)
        assumptions = list(assumptions) + [special[1]]
    elif kind in ("rocky_temperate", "super_earth"):
        w = _warmth_from_st_lum(st_lum)
        rgb, cloud = _earth_like_texture(rng, t_used, warmth=w)
        if st_lum is None or (isinstance(st_lum, float)
                              and math.isnan(st_lum)):
            assumptions = list(assumptions) + [
                "star luminosity unknown; assumed Sun-like light "
                "(Earth-like look)"]
        elif w > 0:
            assumptions = list(assumptions) + [
                f"dim red-dwarf starlight (log L/Lsun={float(st_lum):.2f}): "
                "warm dry look, oceans faded — artist's impression, "
                "no real photo"]
    else:
        rgb, cloud = _texture_for(kind, rng, t_used)
    return kind, label, r_used, t_used, assumptions, rgb, cloud, atmo, rim


# --------------------------------------------------------------------------
# v2 photo-realism helpers (shared by the portraits and the viewers)
# --------------------------------------------------------------------------
def _starlight_rgb(st_lum):
    """Colour of the star's light (0..1 RGB) from log10(L/L_sun).

    Sun-like stars give near-white light; dim red dwarfs (Proxima,
    TRAPPIST-1) give warm orange light; hot blue stars give cool light.
    Real space photos show this tint on the day side — a red dwarf's
    world is lit orange, not white. Missing luminosity -> Sun-like."""
    if st_lum is None:
        return np.array([1.0, 0.98, 0.94])
    try:
        log_l = float(st_lum)
    except (TypeError, ValueError):
        return np.array([1.0, 0.98, 0.94])
    if math.isnan(log_l):
        return np.array([1.0, 0.98, 0.94])
    if log_l <= -2.0:
        return np.array([1.0, 0.72, 0.45])
    if log_l <= -0.5:
        w = (-0.5 - log_l) / 1.5
        return (1 - w) * np.array([1.0, 0.98, 0.94]) + w * np.array([1.0, 0.72, 0.45])
    if log_l >= 1.0:
        return np.array([0.82, 0.88, 1.0])
    w = log_l
    return (1 - w) * np.array([1.0, 0.98, 0.94]) + w * np.array([0.82, 0.88, 1.0])


def composite_clouds(rgb, cloud, shadow_shift=(4, 8)):
    """Blend white clouds over an equirectangular texture, with a soft
    cloud SHADOW on the surface beneath them (the cloud layer shifted
    a few pixels, darkening the ground) — the way real satellite photos
    of Earth look. Returns a new 0..1 RGB array. Used by the viewers so
    a globe texture matches its portrait."""
    img = np.array(rgb, dtype=np.float64)
    if cloud is None or not np.any(cloud):
        return np.clip(img, 0, 1)
    shift_r, shift_c = shadow_shift
    shadow = np.roll(np.roll(cloud, shift_r, axis=0), shift_c, axis=1)
    img *= (1 - 0.30 * shadow[..., None])
    white = np.array([0.96, 0.97, 0.99])
    img = img * (1 - cloud[..., None] * 0.9) + white * cloud[..., None] * 0.9
    return np.clip(img, 0, 1)


# --------------------------------------------------------------------------
# The renderer — orthographic projection of a textured sphere
# --------------------------------------------------------------------------
def render_planet_image(name, radius_re, teq_k, mass_me=None, size=SIZE,
                        seed=None, st_lum=None):
    """Render one planet as a PIL Image (RGB, ``size`` x ``size``).

    Returns (image, info) where info holds type, assumed values and
    assumptions. The seed comes from the planet's NAME (stable CRC32),
    so every planet gets its own unique continents/clouds/bands and
    re-running the script reproduces the exact same picture.
    ``st_lum`` is the star's log10(L/L_sun) — it decides how warm/dry
    a temperate rocky world looks (see ``_warmth_from_st_lum``)."""
    if seed is None:
        seed = zlib.crc32(name.encode("utf-8"))
    rng = np.random.default_rng(seed)
    kind, label, r_used, t_used, assumptions, rgb_tex, cloud_tex, _atmo, rim_col = \
        texture_for_named_planet(name, radius_re, teq_k, mass_me, rng=rng,
                                 st_lum=st_lum)
    rim_col = np.array(rim_col)

    # Pixel grid of the disc: x right, y up, both in [-1, 1].
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float64)
    x = (xx - (size - 1) / 2) / (size / 2)
    y = ((size - 1) / 2 - yy) / (size / 2)
    r2 = x ** 2 + y ** 2
    disc = r2 <= 1.0
    z = np.sqrt(np.clip(1.0 - r2, 0, None))

    # Latitude / longitude of each visible surface point.
    lat = np.degrees(np.arcsin(np.clip(y, -1, 1)))
    lon = np.degrees(np.arctan2(x, z))
    row = (90.0 - lat) / 180.0 * (TEX_H - 1)
    col = (lon + 180.0) / 360.0 * (TEX_W - 1) % TEX_W

    img = np.zeros((size, size, 3))
    for ch in range(3):
        sampled = map_coordinates(rgb_tex[..., ch], [row, col],
                                  order=1, mode="nearest")
        img[..., ch][disc] = sampled[disc]
    clouds = None
    if np.any(cloud_tex):
        clouds = map_coordinates(cloud_tex, [row, col],
                                 order=1, mode="nearest")
        # v2 — cloud SHADOWS: the cloud deck, shifted a few pixels away
        # from the sun, darkens the ground beneath it, like real
        # satellite photos of Earth. The shadow is cast before the
        # clouds themselves are painted on top.
        sh_r = int(round(-LIGHT[1] * 7))
        sh_c = int(round(-LIGHT[0] * 10))
        shadow = np.roll(np.roll(clouds, sh_r, axis=0), sh_c, axis=1)
        shadow = np.clip(shadow, 0, 1)
        img *= (1 - 0.32 * shadow[..., None] * disc[..., None])
        white = np.array([0.96, 0.97, 0.99])
        for ch in range(3):
            img[..., ch][disc] = (
                img[..., ch][disc] * (1 - clouds[disc] * 0.9)
                + white[ch] * clouds[disc] * 0.9)

    # Lighting: soft day-night terminator, faintly visible night side.
    # v2 — the day side takes the STAR'S colour (warm orange under a
    # red dwarf, cool white-blue under a hot star), the night side stays
    # neutral dark, and a warm twilight tint hugs the terminator.
    dot = x * LIGHT[0] + y * LIGHT[1] + z * LIGHT[2]
    soft = np.clip((dot + 0.18) / 0.35, 0, 1)
    shading = 0.05 + 0.95 * soft ** 1.1
    light_col = _starlight_rgb(st_lum)
    tint = 0.55 + 0.45 * light_col[None, None, :]
    img *= (shading[..., None] * tint)
    twilight = np.exp(-((dot) / 0.10) ** 2) * disc
    img += twilight[..., None] * np.array([0.30, 0.12, 0.04]) * 0.35

    # v2 — ocean SUN GLINT: where the surface is blue ocean, the sun's
    # reflection adds a bright specular spot, like the glint real
    # satellite photos show on Earth's seas. Ocean is detected by a
    # blue-dominant surface colour; the half-vector gives a tight,
    # bright highlight near the sub-solar point.
    ocean_mask = (img[..., 2] > img[..., 0] * 1.6) & (img[..., 2] > img[..., 1] * 1.25) & disc
    if np.any(ocean_mask):
        hx = LIGHT[0] / 2.0
        hy = LIGHT[1] / 2.0
        hz = (LIGHT[2] + 1.0) / 2.0
        hn = math.sqrt(hx * hx + hy * hy + hz * hz)
        hx, hy, hz = hx / hn, hy / hn, hz / hn
        spec = np.clip(x * hx + y * hy + z * hz, 0, None) ** 250
        glint = spec * ocean_mask * soft
        img += glint[..., None] * np.array([0.55, 0.62, 0.70]) * 0.45

    # Thin atmosphere rim on the limb + a faint halo just outside.
    # The rim colour comes from the planet's look: blue for Sun-like
    # starlight, warm rust for red-dwarf worlds and Proxima b, dark red
    # for WASP-12b, and so on (see ``_look_for``).
    # v2 — limb SCATTERING: a broader blue (or warm) glow fading in
    # from the limb on the day side, as in real photos of Earth.
    rim = np.clip((r2 - 0.72) / 0.28, 0, 1) * disc
    day = 0.35 + 0.65 * soft
    img += rim[..., None] * rim_col[None, None, :] * 0.5 * day[..., None]
    scatter = np.clip((r2 - 0.80) / 0.20, 0, 1) * disc * day
    img += scatter[..., None] * rim_col[None, None, :] * 0.28
    halo = ((r2 > 1.0) & (r2 <= 1.07))
    halo_a = ((1.07 - r2) / 0.07 * 0.30 * day)
    img[halo] += rim_col * halo_a[halo][:, None]

    # v2 — fine photographic grain: a whisper of per-pixel noise so
    # smooth gradients (oceans, haze) do not band on zoom.
    img += rng.normal(0, 0.008, img.shape) * disc[..., None]

    # Sparse background starfield (seeded, so it is stable per planet).
    n_stars = int(rng.integers(35, 70))
    sx = rng.integers(0, size, n_stars)
    sy = rng.integers(0, size, n_stars)
    outside = (sx.astype(float) - size / 2) ** 2 \
        + (sy.astype(float) - size / 2) ** 2 > (size * 0.56) ** 2
    bright = rng.uniform(0.25, 0.95, n_stars)
    for xi, yi, b, ok in zip(sx, sy, bright, outside):
        if ok:
            img[yi, xi] = np.maximum(img[yi, xi], b)

    img = np.clip(img, 0, 1)
    pil = Image.fromarray((img * 255).astype(np.uint8), mode="RGB")
    info = {"name": name, "type": kind, "type_label": label,
            "radius_used": round(r_used, 2), "teq_used": round(t_used, 1),
            "assumptions": "; ".join(assumptions) if assumptions else ""}
    return pil, info


def sanitize_filename(pl_name):
    """'TRAPPIST-1 e' -> 'trappist-1_e'; 'Teegarden's Star b' -> ..."""
    s = pl_name.strip().lower().replace("'", "")
    s = re.sub(r"[^a-z0-9]+", "_", s).strip("_")
    return s or "planet"


# --------------------------------------------------------------------------
# Batch: render every planet, write the index CSV + contact sheets
# --------------------------------------------------------------------------
# Full-information columns added to the index in v3 (all straight from
# the NASA archive; blank where the archive has no value).
# v3.7: star age / metallicity / spin / rotation / density / magnitudes.
INDEX_INFO_FIELDS = ["mass", "radius", "orbper", "orbsmax", "dist_pc",
                     "dist_ly", "disc_year", "method", "hostname",
                     "st_mass", "st_rad", "st_spectype", "st_teff",
                     "st_age", "st_met", "st_vsin", "st_rotp", "st_dens",
                     "st_vmag", "st_kmag"]
INDEX_FIELDS = ["pl_name", "file", "type", "radius_used", "teq_used",
                "st_lum"] + INDEX_INFO_FIELDS + ["assumptions"]

PC_TO_LY = 3.26156  # 1 parsec = 3.26156 light-years


def _fmt_num(v, nd=2):
    """Format an archive number for the index, or '' if missing."""
    try:
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return ""
        return f"{float(v):.{nd}f}"
    except (TypeError, ValueError):
        return ""


def _fmt_int(v):
    try:
        if v is None or (isinstance(v, float) and math.isnan(v)):
            return ""
        return str(int(float(v)))
    except (TypeError, ValueError):
        return ""


def _info_fields(row):
    """Full planet + host-star information from one archive row.

    Keys are the INDEX_INFO_FIELDS; values are strings, '' where the
    archive lists nothing. Nothing is invented here."""
    def _get(col):
        try:
            v = row[col]
        except (KeyError, IndexError):
            return ""
        if isinstance(v, str):
            return v.strip()
        return v

    dist_pc = _get("sy_dist")
    dist_ly = ""
    try:
        if dist_pc not in ("", None) and not (
                isinstance(dist_pc, float) and math.isnan(dist_pc)):
            dist_ly = f"{float(dist_pc) * PC_TO_LY:.2f}"
    except (TypeError, ValueError):
        dist_ly = ""
    return {
        "mass": _fmt_num(_get("pl_bmasse")),
        "radius": _fmt_num(_get("pl_rade")),
        "orbper": _fmt_num(_get("pl_orbper")),
        "orbsmax": _fmt_num(_get("pl_orbsmax"), 4),
        "dist_pc": _fmt_num(dist_pc),
        "dist_ly": dist_ly,
        "disc_year": _fmt_int(_get("disc_year")),
        "method": _get("discoverymethod") if isinstance(
            _get("discoverymethod"), str) else "",
        "hostname": _get("hostname") if isinstance(
            _get("hostname"), str) else "",
        "st_mass": _fmt_num(_get("st_mass")),
        "st_rad": _fmt_num(_get("st_rad")),
        "st_spectype": _get("st_spectype") if isinstance(
            _get("st_spectype"), str) else "",
        "st_teff": _fmt_int(_get("st_teff")),
        # v3.7: star age (Gyr), metallicity [Fe/H], spin v sin i (km/s),
        # rotation period (days), density (g/cm3), V/K magnitudes.
        "st_age": _fmt_num(_get("st_age")),
        "st_met": _fmt_num(_get("st_met")),
        "st_vsin": _fmt_num(_get("st_vsin")),
        "st_rotp": _fmt_num(_get("st_rotp")),
        "st_dens": _fmt_num(_get("st_dens")),
        "st_vmag": _fmt_num(_get("st_vmag")),
        "st_kmag": _fmt_num(_get("st_kmag")),
    }


def _index_row_for_existing(name, r, t, m, st_lum, fpath, info=None):
    """Index row for a portrait file that already exists, WITHOUT
    regenerating its texture: classify_planet + _look_for give the
    same kind/label/assumptions ``texture_for_named_planet`` would
    (the assumption notes are replicated verbatim below), and the
    texture itself is not needed for the CSV. This keeps a resume
    run fast: re-rendering 6,000 textures just to list them would
    take another hour."""
    kind, label, r_used, t_used, assumptions = classify_planet(
        r, t, m)
    _atmo, _rim, special = _look_for(name, st_lum, kind)
    key = re.sub(r"[^a-z0-9]", "", name.lower())
    if key in ("proximacenb", "proximacentaurib"):
        assumptions = list(assumptions) + [
            "PHL-style artist impression: orange rocky surface + white "
            "clouds (red-dwarf light); no oceans assumed — Proxima b "
            "has no real photo"]
    elif special is not None:
        assumptions = list(assumptions) + [special[1]]
    elif kind in ("rocky_temperate", "super_earth"):
        w = _warmth_from_st_lum(st_lum)
        if st_lum is None or (isinstance(st_lum, float)
                              and math.isnan(st_lum)):
            assumptions = list(assumptions) + [
                "star luminosity unknown; assumed Sun-like light "
                "(Earth-like look)"]
        elif w > 0:
            assumptions = list(assumptions) + [
                f"dim red-dwarf starlight (log L/Lsun={float(st_lum):.2f}): "
                "warm dry look, oceans faded — artist's impression, "
                "no real photo"]
    return {"pl_name": name, "file": fpath.name,
            "type": label, "radius_used": round(r_used, 2),
            "teq_used": round(t_used, 1),
            "st_lum": "" if st_lum is None else round(float(st_lum), 3),
            **(info or {k: "" for k in INDEX_INFO_FIELDS}),
            "assumptions": "; ".join(assumptions)}


def _render_one_job(job):
    """Worker for the parallel batch render: render ONE planet and save
    its portrait. Returns the index row dict. Top-level so it can be
    pickled to worker processes."""
    name, r, t, m, st_lum, out_dir, size, overwrite, fname, info = job
    fpath = Path(out_dir) / f"{fname}.jpg"
    if fpath.exists() and not overwrite:
        return _index_row_for_existing(name, r, t, m, st_lum, fpath,
                                       info), False
    img, info_img = render_planet_image(name, r, t, m, size=size,
                                        st_lum=st_lum)
    img.save(fpath, format="JPEG", quality=95, optimize=True)
    return {"pl_name": name, "file": fpath.name,
            "type": info_img["type_label"],
            "radius_used": info_img["radius_used"],
            "teq_used": info_img["teq_used"],
            "st_lum": "" if st_lum is None else round(float(st_lum), 3),
            **(info or {k: "" for k in INDEX_INFO_FIELDS}),
            "assumptions": info_img["assumptions"]}, True


def render_all(arch, out_dir=PLANETS_DIR, size=SIZE, limit=None,
               overwrite=False, workers=1):
    """Render every planet in ``arch`` (the analysed archive DataFrame).

    Returns (index_rows, n_rendered, n_skipped, seconds). A planet is
    only 'skipped' if it has no usable data at all (no radius, no mass
    AND no temperature of any kind) — with the documented assumptions
    above that should be almost nobody."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    rows = []
    t0 = time.time()
    n_skip = 0
    names = list(arch["pl_name"])
    if limit:
        names = names[:limit]
    # Pre-read every planet's inputs once (cheap), and sanitise
    # filenames up-front so two names that sanitise identically get
    # distinct files even across worker processes.
    jobs = []
    used_names = {}
    for name in names:
        row = arch[arch["pl_name"] == name].iloc[0]
        r = row["pl_rade"] if not pd_isna(row["pl_rade"]) else None
        t = row["Teq_K"] if not pd_isna(row["Teq_K"]) else (
            row["pl_eqt"] if not pd_isna(row["pl_eqt"]) else None)
        m = row["pl_bmasse"] if not pd_isna(row["pl_bmasse"]) else None
        st_lum = row["st_lum"] if "st_lum" in row and not pd_isna(
            row["st_lum"]) else None
        if r is None and m is None and t is None:
            n_skip += 1
            rows.append({"pl_name": name, "file": "",
                         "type": "skipped", "radius_used": "",
                         "teq_used": "", "st_lum": "",
                         **_info_fields(row),
                         "assumptions":
                         "no radius, no mass, no temperature at all — "
                         "nothing to render from"})
            continue
        fname = sanitize_filename(name)
        if fname in used_names:  # two names sanitising identically
            used_names[fname] += 1
            fname = f"{fname}_{used_names[fname]}"
        else:
            used_names[fname] = 1
        jobs.append((name, r, t, m, st_lum, str(out_dir), size, overwrite,
                     fname, _info_fields(row)))
    # The worker takes the pre-sanitised filename as the last element.
    if workers and workers > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(_render_one_job, jobs))
    else:
        results = [_render_one_job(j) for j in jobs]
    n_rendered = 0
    for i, (row_dict, rendered) in enumerate(results):
        rows.append(row_dict)
        if rendered:
            n_rendered += 1
        if (i + 1) % 500 == 0:
            print(f"  ... {i + 1}/{len(results)} rendered "
                  f"({time.time() - t0:.0f}s elapsed)")
    dt = time.time() - t0
    print(f"Rendered {len(results)} planets in {dt:.0f}s "
          f"({dt / max(len(results), 1) * 1000:.0f} ms each), "
          f"skipped {n_skip}.")
    return rows, len(results), n_skip, dt


def pd_isna(v):
    try:
        return bool(np.isnan(v))
    except TypeError:
        return v is None


def make_contact_sheets(index_rows, planets_dir=PLANETS_DIR,
                        sheets_dir=SHEETS_DIR, per_sheet=100, thumb=128):
    """Contact sheets, 10x10 planets each, with names under the images."""
    sheets_dir = Path(sheets_dir)
    sheets_dir.mkdir(parents=True, exist_ok=True)
    done = [r for r in index_rows if r["file"]]
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
        font_small = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 9)
    except OSError:
        font = ImageFont.load_default()
        font_small = font
    cell = thumb + 16
    cols = rows_n = 10
    sheet_paths = []
    for s0 in range(0, len(done), per_sheet):
        batch = done[s0:s0 + per_sheet]
        sheet = Image.new("RGB", (cols * cell, rows_n * cell), (8, 8, 16))
        draw = ImageDraw.Draw(sheet)
        for j, r in enumerate(batch):
            cx, cy = (j % cols) * cell, (j // cols) * cell
            try:
                im = Image.open(Path(planets_dir) / r["file"]).resize(
                    (thumb, thumb))
                sheet.paste(im, (cx + 8, cy + 2))
            except OSError:
                pass
            name = r["pl_name"]
            if len(name) > 18:
                name = name[:17] + "…"
            draw.text((cx + 8, cy + thumb + 3), name, fill=(220, 220, 220),
                      font=font_small)
        num = s0 // per_sheet + 1
        p = sheets_dir / f"sheet_{num:03d}.jpg"
        sheet.save(p, format="JPEG", quality=82, optimize=True)
        sheet_paths.append(p)
    print(f"Wrote {len(sheet_paths)} contact sheets to {sheets_dir} "
          f"({per_sheet} planets each).")
    return sheet_paths


def write_index(rows, path=INDEX_PATH):
    """Write the planets index CSV (one row per archive planet)."""
    import csv
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=INDEX_FIELDS)
        w.writeheader()
        w.writerows(rows)
    print(f"Index written: {path} ({len(rows)} rows)")


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--limit", type=int, default=None,
                    help="render only the first N planets (testing)")
    ap.add_argument("--overwrite", action="store_true",
                    help="re-render even if the file already exists")
    ap.add_argument("--sheets-only", action="store_true",
                    help="only rebuild contact sheets from existing renders")
    ap.add_argument("--size", type=int, default=SIZE)
    ap.add_argument("--workers", type=int, default=1,
                    help="parallel render workers (default 1 = sequential; "
                         "use 4 on a 4-core machine to cut the ~1 hour "
                         "full render to ~20 minutes)")
    args = ap.parse_args()

    import pandas as pd
    from exoplanets import analyse_archive, download_archive

    if args.sheets_only:
        import csv
        with open(INDEX_PATH, newline="") as f:
            rows = list(csv.DictReader(f))
        make_contact_sheets(rows)
        return

    raw, source = download_archive()
    arch = analyse_archive(raw)
    print(f"Archive source: {source} — {len(arch)} planets")
    rows, n_ok, n_skip, dt = render_all(
        arch, size=args.size, limit=args.limit, overwrite=args.overwrite,
        workers=args.workers)
    write_index(rows)
    make_contact_sheets(rows)
    print(f"Total time: {dt:.0f}s for {n_ok} renders, {n_skip} skipped.")


if __name__ == "__main__":
    main()

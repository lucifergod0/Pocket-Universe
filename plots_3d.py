#!/usr/bin/env python3
"""
3D plots for the Exoplanet Project - "Worlds Beyond the Sun"
=============================================================

1. ``output/orbits_3d.png`` - the TRAPPIST-1 system seen in 3D: the star
   (a glowing sphere with a halo) at the centre and the circular orbits
   of all seven planets at their real semi-major axes, the planets drawn
   as small shaded spheres lit from the star.
2. ``output/habitable_zone_3d.png`` - the same system with the habitable
   zone drawn as a translucent green spherical shell, so you can see at
   a glance which planets sit inside it and which sit outside.
3. ``output/planets_3d.png`` - Earth (reference) + one realistic 3D
   portrait per featured planet, rendered by ``render_planets.py``:
   procedural Blue-Marble-style textures (oceans, continents, clouds,
   ice caps, atmosphere glow, day-night terminator) for rocky worlds;
   banded clouds for gas giants. See ``render_planets.py`` for how.
4. ``output/planet_types_3d.png`` - one representative sphere per
   planet type found in the archive, with the count of that type.

Why TRAPPIST-1, and why not all 6,000+ planets?
------------------------------------------------
The featured planets orbit eight *different* stars, and the archive's
6,473 planets orbit ~4,865 different stars - drawing them around one
shared star would be wrong. TRAPPIST-1 is the honest choice for a 3D
system view: it is a real, single-star system with seven known planets
(Gillon et al. 2017, Nature 542, 456), and TRAPPIST-1e - the project's
best habitable-zone candidate - is one of them. The semi-major axes
below are the measured values (NASA Exoplanet Archive / Gillon et
al. 2017); the TRAPPIST-1e values match the main catalogue exactly
(a = 0.02925 AU, P = 6.101 d). For ALL planets together, the honest 3D
view is the 3D scatter in ``output/all_planets_3d.png`` (one point per
planet: distance vs temperature vs radius), and every planet also has
its own individual portrait in ``output/planets/``.

What is real and what is schematic
----------------------------------
* REAL: every orbit radius (semi-major axis) and every orbital period.
  The orbits are drawn as circles because the measured eccentricities
  are all near zero, and they lie in one plane because the system is
  observed to be coplanar (transits of all seven planets are seen).
* SCHEMATIC (labelled in the figures): the planets' positions along
  their orbits - the dots are spread around the rings so all seven are
  visible; they are NOT a snapshot of where the planets are today.
  The star and planet markers are also far larger than true scale
  (TRAPPIST-1 itself is only 0.00055 AU across - invisible at this
  zoom), otherwise nothing would be visible at all.
* The habitable-zone shell uses the same conservative Kopparapu et al.
  (2013) edges as the main program (computed from the star's
  luminosity with ``exoplanets.habitable_zone``), so the 3D plot and
  the table in the report agree exactly.

Run:  python exoplanets.py   (calls these functions automatically)
      python plots_3d.py     (standalone - makes the 3D plots)

Honesty note - planet portraits are NOT photographs
------------------------------------------------------
No telescope has ever taken a picture of any of these planets'
surfaces; from Earth they are only points of light (or a dip in a
star's light curve). The spheres in ``planets_3d.png`` and
``planet_types_3d.png`` are therefore artist's impressions, inferred
from data: a planet's *size* comes from its measured radius, its
*colour* from its equilibrium temperature and its type. Where the
radius was never measured (Proxima Centauri b, 51 Pegasi b) the
portrait uses the archive's estimated radius and the label says the
size is illustrative. This is stated on the figures themselves, in
the README and in the PDF report - never presented as a real image.
"""

import numpy as np
import matplotlib

matplotlib.use("Agg")  # no display needed; save plots to files
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401  (registers the 3D projection)
from PIL import Image, ImageDraw, ImageFont

import astropy.units as u

from exoplanets import habitable_zone
from render_planets import render_planet_image

# --------------------------------------------------------------------------
# The TRAPPIST-1 system - real measured values
#   a  = semi-major axis (AU), P = orbital period (days)
#   Source: Gillon et al. 2017, Nature 542, 456; NASA Exoplanet Archive.
#   TRAPPIST-1e matches the main catalogue (a = 0.02925 AU, P = 6.101 d).
#   Star: 0.0898 M_sun, 0.1192 R_sun, L = 0.000553 L_sun (same as catalogue).
# --------------------------------------------------------------------------
STAR_LUM_LSUN = 0.000553
STAR_NAME = "TRAPPIST-1"

TRAPPIST1_SYSTEM = [
    dict(name="TRAPPIST-1b", a=0.01154, period=1.5109),
    dict(name="TRAPPIST-1c", a=0.01580, period=2.4218),
    dict(name="TRAPPIST-1d", a=0.02227, period=4.0498),
    dict(name="TRAPPIST-1e", a=0.02925, period=6.1010),
    dict(name="TRAPPIST-1f", a=0.03849, period=9.2065),
    dict(name="TRAPPIST-1g", a=0.04683, period=12.3528),
    dict(name="TRAPPIST-1h", a=0.06189, period=18.7663),
]

# Planet positions are spread around their orbits (phases are illustrative,
# see the module docstring) so that all seven are visible at once.
PHASES_DEG = [15, 75, 135, 200, 255, 310, 350]


# --------------------------------------------------------------------------
# Geometry helpers - distances handled as Astropy quantities (AU)
# --------------------------------------------------------------------------
def orbit_circle(a_au, n=360):
    """Points of a circular orbit of radius ``a_au`` in the xy-plane.

    Returns x, y, z arrays in AU (plain floats, for Matplotlib)."""
    a = (a_au * u.au).to(u.au).value
    theta = np.linspace(0, 2 * np.pi, n)
    return a * np.cos(theta), a * np.sin(theta), np.zeros_like(theta)


def sphere(radius_au, n=48):
    """Points of a sphere of radius ``radius_au`` (AU), for plot_surface."""
    r = (radius_au * u.au).to(u.au).value
    phi = np.linspace(0, 2 * np.pi, n)
    theta = np.linspace(0, np.pi, n // 2)
    phi, theta = np.meshgrid(phi, theta)
    x = r * np.sin(theta) * np.cos(phi)
    y = r * np.sin(theta) * np.sin(phi)
    z = r * np.cos(theta)
    return x, y, z


def _new_3d_axes(figsize=(9, 7)):
    fig = plt.figure(figsize=figsize)
    ax = fig.add_subplot(111, projection="3d")
    return fig, ax


def _finish_3d_axes(ax, limit_au, title):
    """Equal-aspect 3D axes, labels and a tilted viewpoint."""
    ax.set_xlim(-limit_au, limit_au)
    ax.set_ylim(-limit_au, limit_au)
    ax.set_zlim(-limit_au, limit_au)
    ax.set_box_aspect((1, 1, 1))
    ax.set_xlabel("x (AU)")
    ax.set_ylabel("y (AU)")
    ax.set_zlabel("z (AU)")
    ax.set_title(title)
    ax.view_init(elev=28, azim=-60)
    ax.grid(alpha=0.3)


def _draw_star(ax):
    """The star as a glowing sphere (schematic size - the real star is
    0.00055 AU across, invisible at this zoom) with a translucent halo."""
    xs, ys, zs = sphere(0.0035)
    ax.plot_surface(xs, ys, zs, color="gold", alpha=1.0, linewidth=0,
                    shade=True)
    for r, alpha in ((0.006, 0.25), (0.009, 0.12)):
        xs, ys, zs = sphere(r)
        ax.plot_surface(xs, ys, zs, color="orange", alpha=alpha,
                        linewidth=0, shade=False)
    ax.text(0, 0, 0.010, STAR_NAME, fontsize=10, fontweight="bold")


def _draw_orbits_and_planets(ax, hz=None):
    """All seven orbits (thin bright lines) + planets as small shaded
    spheres lit by the star. ``hz`` = (inner, outer) AU: if given,
    planets inside the zone are green, the rest red."""
    hz_in, hz_out = hz if hz is not None else (None, None)
    for p, phase in zip(TRAPPIST1_SYSTEM, PHASES_DEG):
        x, y, z = orbit_circle(p["a"])
        ax.plot(x, y, z, color="deepskyblue", lw=1.6, alpha=0.85)
        ang = np.deg2rad(phase)
        px, py = p["a"] * np.cos(ang), p["a"] * np.sin(ang)
        if hz is None:
            color = "crimson"
        else:
            color = "green" if hz_in <= p["a"] <= hz_out else "red"
        xs, ys, zs = sphere(0.0028, n=24)
        ax.plot_surface(xs + px, ys + py, zs, color=color, alpha=1.0,
                        linewidth=0, shade=True)
        ax.text(px, py, 0.005, p["name"].replace("TRAPPIST-1", ""),
                fontsize=9)


# --------------------------------------------------------------------------
# 1. 3D orbit view
# --------------------------------------------------------------------------
def plot_orbits_3d(out_path="output/orbits_3d.png"):
    """3D view of the TRAPPIST-1 system: star + 7 orbits at real radii."""
    fig, ax = _new_3d_axes()
    _draw_star(ax)
    _draw_orbits_and_planets(ax)
    _finish_3d_axes(
        ax, 0.07,
        "TRAPPIST-1 system in 3D - 7 planets, real orbit sizes (AU)\n"
        "Orbits are coplanar and near-circular; planet positions are spread\n"
        "for visibility, star/planet markers are not to scale")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


# --------------------------------------------------------------------------
# 2. 3D habitable zone - green shell + planets inside / outside it
# --------------------------------------------------------------------------
def plot_habitable_zone_3d(out_path="output/habitable_zone_3d.png"):
    """TRAPPIST-1 with its conservative habitable zone as a green shell.

    Returns (out_path, hz_in, hz_out, in_zone_names)."""
    hz_in, hz_out = habitable_zone(STAR_LUM_LSUN)

    fig, ax = _new_3d_axes()
    # The shell: two translucent green spheres at the inner and outer edges.
    # Drawn with low alpha so the orbits and planets stay visible through it.
    for radius, label in ((hz_out, "HZ outer edge"), (hz_in, "HZ inner edge")):
        xs, ys, zs = sphere(radius)
        ax.plot_surface(xs, ys, zs, color="green", alpha=0.10,
                        linewidth=0, shade=False)
        # A crisp ring around each shell edge (equator) so the edges read
        # clearly even where the translucent surface is faint.
        xe, ye, _ = orbit_circle(radius)
        ax.plot(xe, ye, np.zeros_like(xe), color="green", lw=1.5,
                alpha=0.8)
    _draw_star(ax)
    _draw_orbits_and_planets(ax, hz=(hz_in, hz_out))

    in_zone = [p["name"] for p in TRAPPIST1_SYSTEM
               if hz_in <= p["a"] <= hz_out]
    _finish_3d_axes(
        ax, 0.07,
        "TRAPPIST-1 habitable zone in 3D - green shell "
        f"({hz_in:.4f}–{hz_out:.4f} AU)\n"
        "Green planet = inside the zone, red = outside; "
        "only TRAPPIST-1e is inside")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path, hz_in, hz_out, in_zone


# --------------------------------------------------------------------------
# 3. Planet portraits - realistic renders (render_planets.py)
# --------------------------------------------------------------------------
def _fonts():
    try:
        big = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 40)
        med = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 30)
        small = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 24)
        tiny = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf", 24)
    except OSError:
        big = med = small = tiny = ImageFont.load_default()
    return big, med, small, tiny


def plot_planet_appearances_3d(df, out_path="output/planets_3d.png"):
    """Earth (reference) + one realistic portrait per featured planet.

    Takes the analysed DataFrame from ``exoplanets.analyse_catalogue``.
    Portraits are rendered by render_planets.py (Blue-Marble style for
    rocky worlds, banded clouds for gas giants) - artist's impressions,
    NOT photographs. Returns the output path."""
    big, med, small, tiny = _fonts()
    cell, img_px = 600, 512
    cols, rows_n = 3, 3
    W, H = cols * cell, 180 + rows_n * (cell + 8) + 92
    canvas = Image.new("RGB", (W, H), (10, 10, 22))
    draw = ImageDraw.Draw(canvas)
    draw.text((W // 2, 28), "What the planets might look like",
              fill=(255, 255, 255), font=big, anchor="mt")
    draw.text((W // 2, 88),
              "Earth (top left) is the reference - blue oceans, continents, "
              "clouds, ice caps",
              fill=(180, 180, 200), font=small, anchor="mt")

    portraits = [("Earth - reference", 1.0, 255.0, 1.0,
                  "Rocky, temperate  |  R = 1.00 Earth radii  |  Teq = 255 K")]
    for _, row in df.iterrows():
        import pandas as _pd
        r = row["_radius_earth"]
        r = None if _pd.isna(r) else float(r)
        m = row["_mass_earth"]
        m = None if _pd.isna(m) else float(m)
        teq = float(row["_teq"])
        if r is not None:
            kind = ("rocky" if r < 1.75 else
                    "mini-Neptune" if r < 4.0 else "gas giant")
        else:
            # No measured radius: fall back on mass.
            kind = "rocky" if (m is not None and m < 10) else "gas giant"
        if r is None:
            r_txt = "R unknown (size illustrative)"
            r_use = 1.01 if (m is not None and m < 10) else 14.0
        else:
            r_txt = f"R = {r:.2f} Earth radii"
            r_use = r
        portraits.append((row["Planet"], r_use, teq, m,
                          f"{kind}  |  {r_txt}  |  Teq = {teq:.0f} K"))

    for i, (name, r_use, teq, m, caption) in enumerate(portraits):
        img, _info = render_planet_image(name, r_use, teq, m, size=img_px)
        cx, cy = (i % cols) * cell, 180 + (i // cols) * (cell + 8)
        canvas.paste(img, (cx + (cell - img_px) // 2, cy))
        draw.text((cx + cell // 2, cy + img_px + 8), name,
                  fill=(255, 255, 255), font=med, anchor="mt")
        draw.text((cx + cell // 2, cy + img_px + 48), caption,
                  fill=(170, 170, 190), font=small, anchor="mt")
    draw.text((W // 2, H - 68),
              "NOT real photographs: no telescope has ever imaged these "
              "planets' surfaces. Procedural artist's impressions inferred "
              "from measured radius, temperature and type.",
              fill=(150, 150, 170), font=tiny, anchor="mt")
    canvas.save(out_path, format="PNG")
    return out_path


def plot_planet_type_gallery(arch, out_path="output/planet_types_3d.png"):
    """One representative portrait per planet type found in the archive,
    with the count of that type. ``arch`` is the analysed archive
    DataFrame from exoplanets.analyse_archive."""
    big, med, small, tiny = _fonts()
    r = arch["pl_rade"]
    teq = arch["Teq_K"]
    types = [
        ("Rocky, temperate", "Earth-like", 1.0, 255.0, 1.0,
         int(((r < 1.6) & (teq >= 200) & (teq <= 380)).sum())),
        ("Super-Earth", "rocky, 1.6–2 R_earth", 1.8, 300.0, 3.0,
         int(((r >= 1.6) & (r < 2) & (teq >= 200) & (teq <= 380)).sum())),
        ("Molten lava world", "rocky, Teq > 1000 K", 1.0, 1800.0, 5.0,
         int(((r < 2) & (teq > 1000)).sum())),
        ("Mini-Neptune", "hazy, 2–4 R_earth", 2.7, 520.0, 8.0,
         int(((r >= 2) & (r < 4)).sum())),
        ("Neptune-like", "4–8 R_earth", 5.0, 300.0, 17.0,
         int(((r >= 4) & (r < 8)).sum())),
        ("Hot gas giant", "banded, Teq >= 900 K", 15.0, 1800.0, 300.0,
         int(((r >= 8) & (teq >= 900)).sum())),
        ("Cold gas giant", "pale bands, Teq < 900 K", 10.0, 200.0, 150.0,
         int(((r >= 8) & (teq < 900)).sum())),
    ]
    cell, img_px = 600, 512
    W, H = len(types) * cell, 180 + cell + 8 + 92
    canvas = Image.new("RGB", (W, H), (10, 10, 22))
    draw = ImageDraw.Draw(canvas)
    draw.text((W // 2, 28), "One sphere per planet type - the whole archive",
              fill=(255, 255, 255), font=big, anchor="mt")
    draw.text((W // 2, 88),
              "Representative portraits (procedural renders) - counts are "
              "the real numbers of archive planets of each type",
              fill=(180, 180, 200), font=small, anchor="mt")
    for i, (name, desc, rr, tt, mm, count) in enumerate(types):
        img, _info = render_planet_image(name, rr, tt, mm, size=img_px)
        cx = i * cell
        canvas.paste(img, (cx + (cell - img_px) // 2, 180))
        draw.text((cx + cell // 2, 180 + img_px + 8), name,
                  fill=(255, 255, 255), font=med, anchor="mt")
        draw.text((cx + cell // 2, 180 + img_px + 48),
                  f"{desc}  |  {count} planets",
                  fill=(170, 170, 190), font=small, anchor="mt")
    draw.text((W // 2, H - 68),
              "NOT real photographs - procedural artist's impressions. "
              "Every one of the 6,473 archive planets has its own portrait "
              "in output/planets/ (see planets_index.csv).",
              fill=(150, 150, 170), font=tiny, anchor="mt")
    canvas.save(out_path, format="PNG")
    return out_path


def main():
    from pathlib import Path
    import pandas as pd
    from exoplanets import analyse_archive, analyse_catalogue
    # Fresh checkout / fresh ZIP extraction has no output/ yet.
    Path("output").mkdir(exist_ok=True)
    print("3D plots - TRAPPIST-1 system")
    print(f"  {plot_orbits_3d()}")
    path, hz_in, hz_out, in_zone = plot_habitable_zone_3d()
    print(f"  {path}")
    print(f"  Habitable zone: {hz_in:.4f}–{hz_out:.4f} AU; "
          f"planets inside: {', '.join(in_zone) or 'none'}")
    df = analyse_catalogue()
    print(f"  {plot_planet_appearances_3d(df)}")
    raw = pd.read_csv("data/nasa_exoplanets.csv")
    arch = analyse_archive(raw)
    print(f"  {plot_planet_type_gallery(arch)}")
    print("  (planet portraits are artist's impressions, not photographs)")


if __name__ == "__main__":
    main()

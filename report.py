#!/usr/bin/env python3
"""Build the project report PDF: Exoplanet_Project_Report.pdf

Reads the plots and results produced by exoplanets.py and
render_planets.py, plus the full source code, and assembles them into
one printable report (ReportLab).

Run:  python exoplanets.py        (first — it creates output/)
      python render_planets.py    (renders every planet's portrait)
      python report.py
"""

import csv
from pathlib import Path

import pandas as pd
from PIL import Image as PILImage, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                Table, TableStyle, Image, PageBreak,
                                Preformatted, KeepTogether)

BASE = Path(__file__).resolve().parent
OUT = BASE / "output"

TITLE = "Exoplanet Project — Worlds Beyond the Sun"
SUBTITLE = ("A Python Astronomy Project: the Full NASA Exoplanet Archive, "
            "Habitable Zones, Transit Light Curves — and a Realistic "
            "3D Portrait of Every Planet (v3: full planet information "
            "for every world + host-star simulation in the viewer)")

styles = {
    "title": ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=22,
                            leading=27, spaceAfter=6),
    "subtitle": ParagraphStyle("subtitle", fontName="Helvetica", fontSize=13,
                               leading=17, textColor=colors.HexColor("#444444"),
                               spaceAfter=18),
    "h1": ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=15,
                         leading=19, spaceBefore=16, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=12,
                         leading=15, spaceBefore=10, spaceAfter=6),
    "body": ParagraphStyle("body", fontName="Helvetica", fontSize=10.5,
                           leading=15, spaceAfter=7),
    "bullet": ParagraphStyle("bullet", parent=ParagraphStyle(
        "b", fontName="Helvetica", fontSize=10.5, leading=15, spaceAfter=4),
        leftIndent=14, bulletIndent=4),
    "code": ParagraphStyle("code", fontName="Courier", fontSize=7,
                           leading=8.5, textColor=colors.HexColor("#111111")),
    "caption": ParagraphStyle("caption", fontName="Helvetica-Oblique",
                              fontSize=9, leading=12, textColor=colors.HexColor("#555555"),
                              spaceBefore=3, spaceAfter=10, alignment=1),
    "cell": ParagraphStyle("cell", fontName="Helvetica", fontSize=8.5, leading=11),
    "cell_b": ParagraphStyle("cell_b", fontName="Helvetica-Bold", fontSize=8.5,
                             leading=11),
}


def P(text, style="body"):
    return Paragraph(text, styles[style])


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.HexColor("#888888"))
    canvas.drawString(2 * cm, 1.2 * cm, "Exoplanet Project — Worlds Beyond the Sun")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"Page {doc.page}")
    canvas.restoreState()


def _table(data, col_widths=None):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f3864")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#bbbbbb")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
         [colors.white, colors.HexColor("#eef2f8")]),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def results_table():
    with open(OUT / "results.csv", newline="") as f:
        rows = list(csv.reader(f))
    header, data = rows[0], rows[1:]
    keep = ["Planet", "Period_d", "a_AU", "Flux_Earth", "Teq_K",
            "HZ_inner_AU", "HZ_outer_AU", "In_HZ", "Transit_depth_pct"]
    idx = [header.index(c) for c in keep]
    pretty = {"Planet": "Planet", "Period_d": "Period (d)",
              "a_AU": "a (AU)", "Flux_Earth": "Flux (x Earth)",
              "Teq_K": "Teq (K)", "HZ_inner_AU": "HZ inner (AU)",
              "HZ_outer_AU": "HZ outer (AU)", "In_HZ": "In HZ?",
              "Transit_depth_pct": "Transit depth (%)"}
    table_data = [[Paragraph(pretty[c], styles["cell_b"]) for c in keep]]
    for r in data:
        table_data.append([Paragraph(r[i], styles["cell"]) for i in idx])
    return _table(table_data)


def archive_summary_table(arch):
    complete = arch.dropna(subset=["pl_orbsmax", "L_lsun"])
    hz = complete[complete["In_HZ"]]
    rocky_hz = hz[hz["pl_rade"] < 2]
    rows = [
        ("Confirmed planets in the archive", f"{len(arch)}"),
        ("With distance + luminosity (Teq / HZ computable)",
         f"{len(complete)}"),
        ("In the conservative habitable zone", f"{len(hz)}"),
        ("Rocky habitable-zone planets (R &lt; 2 R_earth)",
         f"{len(rocky_hz)}"),
        ("Transit depth measurable (radius + star radius)",
         f"{int(arch.dropna(subset=['pl_rade', 'st_rad']).shape[0])}"),
        ("Mass and radius both known",
         f"{int(arch.dropna(subset=['pl_bmasse', 'pl_rade']).shape[0])}"),
        ("Discovery years",
         f"{int(arch['disc_year'].min())}–{int(arch['disc_year'].max())}"),
        ("Discovery methods",
         "Transit 4,800 · Radial velocity 1,204 · Microlensing 296 · "
         "Imaging 99 · others 74"),
    ]
    data = [[Paragraph("<b>Measure</b>", styles["cell_b"]),
             Paragraph("<b>Value</b>", styles["cell_b"])]]
    for k, v in rows:
        data.append([Paragraph(k, styles["cell"]),
                     Paragraph(v, styles["cell"])])
    return _table(data, col_widths=[9.5 * cm, 7.0 * cm])


def rocky_hz_table(arch):
    hz = arch[arch["In_HZ"] & (arch["pl_rade"] < 2)].sort_values("Teq_K")
    data = [[Paragraph(c, styles["cell_b"]) for c in
             ["Planet", "Period (d)", "a (AU)", "R (R_earth)",
              "Teq (K)", "Method"]]]
    for _, r in hz.iterrows():
        data.append([Paragraph(str(v), styles["cell"]) for v in
                     [r["pl_name"], f"{r['pl_orbper']:.2f}",
                      f"{r['pl_orbsmax']:.4f}", f"{r['pl_rade']:.2f}",
                      f"{r['Teq_K']:.0f}", r["discoverymethod"]]])
    return _table(data)


def libs_table():
    rows = [
        ("Library", "Used for", "Why it is needed"),
        ("astroquery", "Downloading the full NASA Exoplanet Archive "
         "(NasaExoplanetArchive.query_criteria, pscomppars table)",
         "The official way to query the archive from Python — one call "
         "returns all 6,473 confirmed planets"),
        ("AstroPy", "Every calculation: G, M_sun, R_sun, L_sun, sigma_sb; unit-safe quantities",
         "Physical constants are CODATA values, not hand-typed numbers; units make a metres/kilometres mix-up impossible"),
        ("NumPy", "Arrays, time grid, random noise, all archive arithmetic (vectorised over 6,473 rows); procedural planet textures",
         "Fast vectorised maths — the 400-point light curve is one expression, and a whole planet texture is a few array operations"),
        ("Matplotlib", "The plots in output/, including the 3D figures via mpl_toolkits.mplot3d",
         "Publication-quality figures, including log scales — and 3D axes for the orbit view, habitable-zone shell and all-planets scatter, with no extra library"),
        ("Pandas", "Results tables, printed and saved as results.csv and archive_results.csv",
         "Clean tabular data with named columns, easy to read and export"),
        ("SciPy", "curve_fit on the simulated transit light curve; gaussian_filter for the procedural textures",
         "Least-squares fitting recovers transit depth and Rp/Rs from noisy data, as with real Kepler/TESS data; smoothed noise fields make continents and cloud bands"),
        ("Pillow", "Saving the 6,473 planet portraits and contact sheets",
         "Fast image writing (JPEG) for thousands of individual renders"),
        ("ReportLab", "This PDF (report.py only)",
         "Assembles the report, tables, plots and code listing into one printable document"),
    ]
    data = [[Paragraph(f"<b>{c}</b>" if i == 0 else c, styles["cell"])
             for c in row] for i, row in enumerate(rows)]
    return _table(data, col_widths=[2.2 * cm, 6.2 * cm, 8.1 * cm])


def build_render_gallery(arch):
    """Representative gallery (4x2) of individual planet portraits for
    the PDF — Earth as reference plus seven archive planets. The full
    gallery of all 6,473 portraits lives in output/planets/."""
    from render_planets import render_planet_image
    picks = [("Earth — reference", 1.0, 255.0, 1.0, None)]
    for name in ["Proxima Cen b", "TRAPPIST-1 e", "TOI-700 d",
                 "Kepler-452 b", "GJ 1214 b", "HD 209458 b", "WASP-12 b"]:
        row = arch[arch["pl_name"] == name]
        if len(row) == 0:
            continue
        row = row.iloc[0]
        st = (row["st_lum"] if "st_lum" in row and not pd.isna(row["st_lum"])
              else None)
        picks.append((name, row["pl_rade"], row["Teq_K"], row["pl_bmasse"],
                      st))
    try:
        f_big = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 28)
        f_small = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 22)
    except OSError:
        f_big = f_small = ImageFont.load_default()
    cell, img_px = 520, 440
    cols, rows_n = 4, 2
    W, H = cols * cell, rows_n * (cell + 6)
    canvas = PILImage.new("RGB", (W, H), (10, 10, 22))
    draw = ImageDraw.Draw(canvas)
    for i, (name, r, t, m, st) in enumerate(picks):
        img, info = render_planet_image(name, r, t, m, size=img_px,
                                        st_lum=st)
        cx, cy = (i % cols) * cell, (i // cols) * (cell + 12)
        canvas.paste(img, (cx + (cell - img_px) // 2, cy))
        draw.text((cx + cell // 2, cy + img_px + 4), name,
                  fill=(255, 255, 255), font=f_big, anchor="mt")
        draw.text((cx + cell // 2, cy + img_px + 40),
                  f"{info['type_label']} | Teq {info['teq_used']:.0f} K",
                  fill=(170, 170, 190), font=f_small, anchor="mt")
    out = OUT / "render_gallery.png"
    canvas.save(out, format="PNG")
    return out


def full_info_field_table():
    """Every field in the v3 index / viewer info panel, and what it means."""
    rows = [
        ("Field", "Unit", "What it is (source: NASA Exoplanet Archive)"),
        ("Planet mass", "Earth masses (M_earth)",
         "How heavy the planet is. For radial-velocity planets this is "
         "often a MINIMUM mass (m sin i) — the true mass can be larger."),
        ("Planet radius", "Earth radii (R_earth)",
         "How big the planet is. Only measured when the planet transits; "
         "otherwise the archive fills in an estimate."),
        ("Equilibrium temperature (Teq)", "Kelvin (K)",
         "The planet's temperature if it had no atmosphere, from the "
         "star's light and the planet's distance (albedo 0.3, like Earth)."),
        ("Orbital period", "days",
         "One full year of the planet — how long it takes to orbit its star."),
        ("Semi-major axis", "AU",
         "The planet's average distance from its star (1 AU = Earth-Sun "
         "distance)."),
        ("Distance from Earth", "parsec (pc) and light-years (ly)",
         "How far away the system is: 1 pc = 3.26156 light-years. "
         "Proxima b is the closest, at 1.30 pc (4.24 ly)."),
        ("Discovery year / method", "year / name",
         "When and how the planet was found (Transit, Radial velocity, "
         "Microlensing, Imaging, ...)."),
        ("Host star name", "name",
         "The star the planet orbits (e.g. Proxima Cen, TRAPPIST-1)."),
        ("Star mass / radius", "Sun masses / Sun radii",
         "How heavy and how big the host star is, compared with the Sun."),
        ("Star luminosity", "L_sun (log10)",
         "How bright the star is: the archive stores log10(L/L_sun), so "
         "the Sun is 0, Proxima Centauri is −2.82 (about 1/660 as bright)."),
        ("Star spectral type", "letter + number (e.g. M5.5 V, G2 V)",
         "The star's classification: O B A F G K M, hot to cold. The Sun "
         "is G2 V; Proxima Centauri is M5.5 V (a red dwarf)."),
        ("Star effective temperature", "Kelvin (K)",
         "The star's surface temperature: ~2,900 K for Proxima Centauri, "
         "5,778 K for the Sun, over 10,000 K for hot blue stars."),
    ]
    data = [[Paragraph(f"<b>{c}</b>" if i == 0 else c, styles["cell"])
             for c in row] for i, row in enumerate(rows)]
    return _table(data, col_widths=[3.6 * cm, 3.3 * cm, 9.6 * cm])


def proxima_example_table():
    """Worked example: Proxima Centauri b, every field, read live from
    the v3 index so the numbers can never drift from the data."""
    row = None
    try:
        with open(OUT / "planets_index.csv", newline="") as f:
            for r in csv.DictReader(f):
                if r.get("pl_name") == "Proxima Cen b":
                    row = r
                    break
    except OSError:
        row = None
    if row is None:
        return P("Proxima Centauri b example unavailable — "
                 "planets_index.csv not found.", "body")
    def _v(k, suffix=""):
        v = (row.get(k) or "").strip()
        return (v + suffix) if v else "— (not in archive)"
    rows = [
        ("Planet", "Proxima Centauri b (archive name: Proxima Cen b)"),
        ("Type", _v("type")),
        ("Mass", _v("mass", " M_earth") + "  (minimum mass — radial velocity)"),
        ("Radius", _v("radius", " R_earth") + "  (archive estimate — never measured)"),
        ("Equilibrium temperature", _v("teq_used", " K") + "  (our value, albedo 0.3; archive: 218 K at albedo 0)"),
        ("Orbital period", _v("orbper", " days")),
        ("Semi-major axis", _v("orbsmax", " AU")),
        ("Distance from Earth", _v("dist_pc", " pc") + "  =  " + _v("dist_ly", " light-years")),
        ("Discovered", _v("disc_year") + "  by  " + _v("method")),
        ("Host star", _v("hostname")),
        ("Star mass", _v("st_mass", " M_sun")),
        ("Star radius", _v("st_rad", " R_sun")),
        ("Star luminosity", "10^" + _v("st_lum") + " L_sun  (about 1/660 of the Sun)"),
        ("Star spectral type", _v("st_spectype")),
        ("Star temperature", _v("st_teff", " K")),
        ("Look in this project", "PHL-style orange rocky desert with white "
         "cloud streaks — NO blue oceans (red-dwarf light), even though "
         "its type label says Earth-like. No real photo exists."),
    ]
    data = [[Paragraph("<b>Field</b>", styles["cell_b"]),
             Paragraph("<b>Proxima Centauri b</b>", styles["cell_b"])]]
    for k, v in rows:
        data.append([Paragraph(k, styles["cell"]),
                     Paragraph(v, styles["cell"])])
    return _table(data, col_widths=[4.0 * cm, 12.5 * cm])


def build():
    arch = pd.read_csv(OUT / "archive_results.csv")
    doc = SimpleDocTemplate(str(BASE / "Exoplanet_Project_Report.pdf"),
                            pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                            topMargin=2 * cm, bottomMargin=2 * cm,
                            title=TITLE, author="")
    story = []
    story.append(P(TITLE, "title"))
    story.append(P(SUBTITLE, "subtitle"))
    story.append(P(
        "This project studies planets outside our Solar System — exoplanets — "
        "using real data and real physics, all computed in Python. It "
        "downloads the <b>entire NASA Exoplanet Archive — all 6,473 "
        "confirmed planets</b> — works out which of them could have liquid "
        "water, measures how much starlight they block, recreates the exact "
        "technique astronomers use to discover such worlds, and renders a "
        "realistic 3D portrait of <b>every single planet</b>. Every number "
        "in this report was produced by running the code in "
        "<font face='Courier' size='9'>exoplanets.py</font> and "
        "<font face='Courier' size='9'>render_planets.py</font>, not "
        "copied from anywhere."))

    story.append(P("1. Where the Idea Came From", "h1"))
    story.append(P(
        "For most of human history, planets were things that belonged to our "
        "own Solar System. That changed in 1995, when Michel Mayor and Didier "
        "Queloz found 51 Pegasi b — the first planet ever discovered around a "
        "Sun-like star — by watching its star wobble. Since then, NASA's "
        "Kepler space telescope (2009–2018) and its successor TESS "
        "(2018–present) have found more than 6,000 confirmed exoplanets by "
        "watching stars dim by a fraction of a percent as a planet crosses "
        "in front of them — the <b>transit method</b>. The NASA Exoplanet "
        "Archive collects them all, and it is free for anyone to download."))
    story.append(P(
        "The question that drives this project is the one that drives the "
        "whole field: <b>could any of these worlds support life?</b> The "
        "first step towards answering it is the <b>habitable zone</b> — the "
        "ring around a star where a rocky planet could keep liquid water on "
        "its surface. This project computes that zone for every star in the "
        "archive, checks which planets actually fall inside it, and then "
        "draws each world as it might look — because a list of numbers "
        "never quite answers what a planet is <i>like</i>."))

    story.append(P("2. What Was Done", "h1"))
    for item in [
        "<b>Live NASA data.</b> The full archive was downloaded with "
        "<font face='Courier' size='9'>astroquery</font> "
        "(<font face='Courier' size='9'>NasaExoplanetArchive.query_criteria"
        "</font>, <font face='Courier' size='9'>pscomppars</font> table — "
        "one composite row per confirmed planet): <b>6,473 planets</b>. "
        "The <font face='Courier' size='9'>ps</font> table was deliberately "
        "NOT used — it returns every published parameter set, about 40,000 "
        "rows for the same planets. The download is cached as "
        "<font face='Courier' size='9'>data/nasa_exoplanets.csv</font>; if "
        "the archive is unreachable the program falls back to the cache "
        "and says so in its output, never silently.",
        "<b>Featured catalogue.</b> The original hand-checked set of eight "
        "famous exoplanets (Proxima Centauri b, TRAPPIST-1e, Kepler-452b, "
        "HD 209458 b, 51 Pegasi b, Kepler-16b, GJ 1214 b, WASP-12b) is "
        "kept as a highlighted set and cross-checked against the archive's "
        "composite values (see Section 4).",
        "<b>Equilibrium temperature.</b> From the star's luminosity and the "
        "planet's distance, with an Earth-like albedo of 0.3: "
        "Teq = [L(1 − A) / (16πσa²)]<sup>1/4</sup>. Checked against Earth "
        "first: the code reproduces 254.6 K (expected ~255 K). Note the "
        "archive's own <font face='Courier' size='9'>st_lum</font> is "
        "log10(L/L_sun), so it is converted with 10**st_lum first; and "
        "the archive's own <font face='Courier' size='9'>pl_eqt</font> "
        "assumes albedo 0, so it runs ~6% hotter than our values.",
        "<b>Habitable zone.</b> Conservative inner/outer edges after "
        "Kopparapu et al. (2013): inner edge at 1.10× Earth's flux "
        "(runaway greenhouse), outer edge at 0.53× Earth's flux (maximum "
        "greenhouse). Computed for all 5,651 planets with complete data.",
        "<b>Transit depth.</b> (Rp/Rs)² for every planet with a measured "
        "radius and star radius (6,091 planets) — the fraction of "
        "starlight the planet blocks.",
        "<b>Kepler's third law check.</b> The semi-major axis predicted "
        "from the orbital period and stellar mass, compared with the "
        "measured value (the featured 8 agree within 2.5%).",
        "<b>Transit simulation and fitting.</b> A noisy HD 209458 b light "
        "curve was simulated and fitted back with SciPy, recovering Rp/Rs "
        "to within 0.2% — the same method used on real Kepler/TESS data.",
        "<b>Plots.</b> Habitable-zone diagram, mass–radius diagram, "
        "transit-depth distribution and a 3D scatter of all 5,612 planets "
        "with distance, temperature and radius — all saved in "
        "<font face='Courier' size='9'>output/</font>.",
        "<b>3D orbit view + 3D habitable zone.</b> The TRAPPIST-1 system "
        "in 3D (star as a glowing sphere, seven orbits at their real "
        "semi-major axes) and its habitable zone as a translucent green "
        "spherical shell. TRAPPIST-1 is used because it is a real "
        "single-star system; the archive's planets orbit ~4,865 different "
        "stars, so one shared star would be wrong.",
        "<b>Individual 3D portrait of EVERY planet.</b> "
        "<font face='Courier' size='9'>render_planets.py</font> renders "
        "one 1024×1024 portrait per archive planet "
        "(<font face='Courier' size='9'>output/planets/</font>), plus "
        "contact sheets of 100 planets each and an index CSV "
        "(<font face='Courier' size='9'>output/planets_index.csv</font>) "
        "recording every assumption. Earth is the realism benchmark: "
        "each planet's look comes from its own data — its radius, its "
        "temperature, and the light of its star (see the section 'How "
        "each planet's look is decided'). Temperate rocky worlds around "
        "dim red-dwarf stars look warm and dry like Proxima b; around "
        "Sun-like stars they look blue and ocean-covered like Earth; "
        "gas giants get banded clouds, redder the hotter. Textures are "
        "procedural (NumPy noise fields seeded by the planet's name, so "
        "every planet is unique) — <b>NOT real photographs</b>, and the "
        "figures say so. <b>Version 2 realism:</b> the portraits are "
        "drawn in the style of real space photographs — Earth's NASA "
        "Blue Marble photo and the PHL Proxima b image are the models, "
        "NOT the flat, glossy style of NASA artist illustrations. The "
        "lighting is photographic too: clouds cast soft shadows on the "
        "ground beneath them, blue oceans carry a bright sun-glint spot, "
        "the day side takes the colour of its own star (warm orange "
        "under a red dwarf, cool white-blue under a hot star), a warm "
        "twilight tint hugs the terminator, the limb glows with "
        "scattered atmosphere light, and a whisper of photographic "
        "grain stops smooth gradients from banding. Textures are "
        "1024×512 (latitude × longitude) so fine detail survives a "
        "close zoom.",
        "<b>Assumptions, documented.</b> Where a radius was never measured "
        "it is estimated from the mass with a rough mass-radius relation "
        "(or R = 1.5 R_earth if even the mass is missing); where the "
        "temperature is unknown, 500 K is assumed. Every assumption is "
        "written per planet in the index CSV — nothing is invented "
        "silently.",
        "<b>Full planet information (v3).</b> Every row of "
        "<font face='Courier' size='9'>output/planets_index.csv</font> "
        "now carries the planet's complete measured information — mass, "
        "radius, orbital period, semi-major axis, distance from Earth in "
        "parsecs and in light-years, discovery year and method, host-star "
        "name, and the star's mass, radius, luminosity, spectral type "
        "and effective temperature — all straight from the NASA archive. "
        "The interactive viewer shows all of it for the selected planet "
        "(see Section 6).",
        "<b>Host-star simulation (v3).</b> In the viewer, the selected "
        "planet's host star is drawn as a second glowing 3D sphere next "
        "to the planet, sized from the star's real radius and coloured "
        "from its real temperature and spectral type — a small deep-red "
        "ball for a red dwarf, a yellow-white one for a Sun-like star, "
        "a large blue-white one for a hot star — with a button to show "
        "or hide it (see Section 6).",
        "<b>Upgrade path (v3).</b> NASA har mahine naye planets confirm "
        "karta hai, isliye project me upgrade built-in hai: "
        "<font face='Courier' size='9'>python upgrade.py</font> latest "
        "archive download karke sirf naye aur badle hue planets dobara "
        "render karta hai — purani portraits ko chhede bina — aur index, "
        "plots aur ye PDF update kar deta hai. "
        "<font face='Courier' size='9'>--dry-run</font> pehle batata hai "
        "kya badlega, bina kuch likhe.",
    ]:
        story.append(P(item, "bullet"))

    story.append(P("3. Libraries Used", "h1"))
    story.append(P(
        "The project deliberately uses the standard scientific Python "
        "stack — each library earns its place by doing a job the others "
        "cannot do as well:"))
    story.append(libs_table())

    story.append(P("4. Results and Findings", "h1"))
    story.append(P("The whole archive, at a glance:"))
    story.append(archive_summary_table(arch))
    story.append(P(
        "Figure 1 — Habitable zones for the whole archive. The green band "
        "is the conservative habitable zone itself (between the 1.10x and "
        "0.53x Earth-flux lines); every dot is an archive planet, green "
        "dots are inside the zone, red dots are the featured planets.",
        "caption"))
    story.append(Image(str(OUT / "habitable_zone.png"), width=16.5 * cm,
                       height=9.9 * cm))
    story.append(P(
        "Figure 2 — Mass–radius diagram for the whole archive (log "
        "scales). Rocky Earth-sized planets sit at the bottom left; gas "
        "giants at the top right.", "caption"))
    story.append(Image(str(OUT / "mass_radius.png"), width=15 * cm,
                       height=10 * cm))
    story.append(P(
        "Figure 3 — How deep are transits? The distribution of transit "
        "depths for 6,079 archive planets (red line: Earth, 0.0084%).",
        "caption"))
    story.append(Image(str(OUT / "transit_depths.png"), width=15 * cm,
                       height=8.4 * cm))
    story.append(P(
        "Figure 4 — ALL planets in 3D: distance vs equilibrium "
        "temperature vs radius (log scales), coloured by habitable-zone "
        "status. Green = inside the zone (120 planets have all three "
        "quantities), red = too hot, blue = too cold.",
        "caption"))
    story.append(Image(str(OUT / "all_planets_3d.png"), width=16.5 * cm,
                       height=12.4 * cm))

    story.append(P("The 21 rocky habitable-zone planets", "h2"))
    story.append(P(
        "The most interesting subset of the archive — planets small enough "
        "to be rocky (R &lt; 2 R_earth) and temperate enough for liquid "
        "water. Sorted by equilibrium temperature:"))
    story.append(rocky_hz_table(arch))

    story.append(P("The featured 8", "h2"))
    story.append(P("Computed results for the highlighted catalogue:"))
    story.append(results_table())
    story.append(P(
        "Figure 5 — Simulated HD 209458 b transit (blue points, 0.15% "
        "noise) with the SciPy best fit (red) and the true model (dashed).",
        "caption"))
    story.append(Image(str(OUT / "transit_lightcurve.png"), width=16.5 * cm,
                       height=9.3 * cm))

    story.append(P("Cross-check: hand-entered catalogue vs the archive", "h2"))
    for item in [
        "<b>Periods and distances agree almost exactly</b> (within ~1%) "
        "for all eight featured planets — the hand-entered values were "
        "taken from the same archive, so this is expected, and it "
        "confirms the download is the same data.",
        "<b>Masses and radii differ for two planets.</b> 51 Pegasi b: the "
        "archive's newer mass is 193.9 M_earth against our 146.2 "
        "(+32.6%); GJ 1214 b: 8.41 vs 6.55 M_earth (+28.4%). The archive "
        "is a living database — newer papers revise old values, and the "
        "composite table picks the newest. HD 209458 b's mass differs by "
        "only +5.8% (232.0 vs 219.3 M_earth).",
        "<b>The archive's temperatures run ~10% hotter</b> than ours for "
        "the featured planets (e.g. HD 209458 b: 1,459 K vs our 1,316 K). "
        "That is the albedo assumption: the archive's pl_eqt uses albedo "
        "0, we use Earth's 0.3. Across all 5,931 planets that have both "
        "values, the median ratio is 1.06.",
        "<b>Some archive values are estimates, not measurements.</b> "
        "Kepler-452b's mass (3.29 M_earth), Proxima Centauri b's radius "
        "(1.02 R_earth) and 51 Pegasi b's radius (14.1 R_earth) were never "
        "measured — the composite table fills them in from mass-radius "
        "relations. Our hand catalogue honestly says 'unknown' for those, "
        "and the render index flags them as estimates.",
    ]:
        story.append(P(item, "bullet"))

    story.append(P("What the results mean", "h2"))
    for item in [
        "<b>124 planets are in the conservative habitable zone — but only "
        "21 are rocky.</b> Most habitable-zone planets are gas giants or "
        "mini-Neptunes with no solid surface. The 21 rocky ones cluster "
        "around small red dwarf stars (Proxima, TRAPPIST-1, Teegarden's "
        "Star, Wolf 1069), whose habitable zones sit very close in "
        "(0.02–0.06 AU).",
        "<b>TRAPPIST-1e is the best candidate of the featured set:</b> "
        "Earth-sized (0.92 R_earth), Earth-like temperature (228 K "
        "equilibrium), and it transits, so its radius — and one day its "
        "atmosphere — can be measured. Proxima b is temperamental for a "
        "different reason: its star flares violently, which may have "
        "stripped any atmosphere.",
        "<b>Kepler-452b is the near-miss.</b> The most Earth-like orbit in "
        "the catalogue (a 384-day year around a Sun-like star), but it sits "
        "0.3% inside the conservative inner edge — a touch too hot by the "
        "strict definition, though inside the wider 'optimistic' zone.",
        "<b>Hot Jupiters are unmistakable in transit.</b> HD 209458 b, "
        "Kepler-16b, GJ 1214 b and WASP-12b block 1.3–1.5% of their star's "
        "light — about 180 times deeper than Earth's 0.008% dip. That is "
        "why the first exoplanets we found were hot Jupiters, not Earths. "
        "Across the whole archive the median transit depth is 0.084%.",
        "<b>The transit fit works.</b> The fitted depth was 1.501% ± "
        "0.016% against a true 1.496%, recovering Rp/Rs = 0.1225 (true "
        "0.1223, 0.2% error).",
        "<b>Kepler's third law checks out.</b> The semi-major axis computed "
        "from period and stellar mass matches the measured value within "
        "2.5% for all eight featured planets, which confirms the catalogue "
        "numbers are internally consistent. For Kepler-16b the combined mass "
        "of both stars was used, because the planet orbits the binary pair.",
    ]:
        story.append(P(item, "bullet"))

    story.append(P("5. 3D Views", "h1"))
    story.append(P(
        "The archive's planets orbit ~4,865 different stars, so they "
        "cannot honestly be drawn around one shared star. The 3D orbit "
        "view therefore shows a real single system — TRAPPIST-1, with "
        "seven planets whose semi-major axes are measured values (Gillon "
        "et al. 2017). The orbits are drawn at their true sizes "
        "(0.0115–0.0619 AU, a factor of only ~5, so no scaling trick is "
        "needed); the planets' positions along the rings are spread out "
        "for visibility and the star/planet markers are not to scale. "
        "For ALL planets together, the honest 3D view is Figure 4 above "
        "(one point per planet) — and every planet has its own portrait "
        "below."))
    story.append(P(
        "Figure 6 — TRAPPIST-1 in 3D: the star (glowing sphere) and the "
        "seven orbits at their real sizes.", "caption"))
    story.append(Image(str(OUT / "orbits_3d.png"), width=15 * cm,
                       height=11.2 * cm))
    story.append(P(
        "Figure 7 — the TRAPPIST-1 habitable zone as a green spherical "
        "shell (0.0224–0.0323 AU, the same edges as in the tables above). "
        "The green planet inside the shell is TRAPPIST-1e; every other "
        "planet is red — outside the zone. TRAPPIST-1d misses the inner "
        "edge by only 0.6%.", "caption"))
    story.append(Image(str(OUT / "habitable_zone_3d.png"), width=15 * cm,
                       height=11.2 * cm))
    story.append(P(
        "Figure 8 — Earth (top left) is the reference, then one portrait "
        "per featured planet: procedural renders in the real-photo style "
        "for rocky worlds (oceans, continents, clouds with shadows, "
        "sun glint on the seas, ice caps, atmosphere glow, terminator "
        "with a twilight tint) and banded, swirling clouds for gas "
        "giants, each coloured by its own starlight and temperature. "
        "<b>These are NOT real photographs</b> — no telescope has ever "
        "imaged an exoplanet's surface; only Earth here is a real "
        "photo (NASA Blue Marble).", "caption"))
    story.append(Image(str(OUT / "planets_3d.png"), width=16.5 * cm,
                       height=17.6 * cm))
    story.append(P(
        "Figure 9 — one representative portrait per planet type, with the "
        "real count of that type in the archive.", "caption"))
    story.append(Image(str(OUT / "planet_types_3d.png"), width=16.5 * cm,
                       height=4.7 * cm))

    story.append(P("A portrait of every planet", "h2"))
    story.append(P(
        "Figure 10 shows eight of the 6,473 individual portraits — Earth "
        "as the reference, then seven archive planets spanning the types. "
        "The complete gallery (one 1024×1024 portrait per planet, contact "
        "sheets of 100, and the index of assumptions) is in "
        "<font face='Courier' size='9'>output/planets/</font> and "
        "<font face='Courier' size='9'>output/planets_index.csv</font> "
        "in the project folder and the ZIP — all 6,473 images are far too "
        "many to print here. Each portrait is unique: its continents, "
        "clouds and bands come from noise fields seeded by the planet's "
        "own name, and its colours come from its measured radius and "
        "temperature. Four planets could not be rendered at all — KIC "
        "10001893 b, c and d, and TOI-1634 c, have no measured radius, "
        "mass or temperature of any kind in the archive, so there is "
        "nothing to render from; they are listed as 'skipped' in the "
        "index, with the reason written next to each name."))
    story.append(P("How each planet's look is decided", "h2"))
    story.append(P(
        "No two planets in the gallery look the same, and no planet is a "
        "copy of Earth unless its own data says it should be. The look of "
        "each portrait is decided in three steps. <b>First, starlight:</b> "
        "a temperate rocky world is coloured by the luminosity of its "
        "star (archive column <font face='Courier' size='9'>st_lum</font>, "
        "log10 of the star's luminosity in Suns). Around a Sun-like star "
        "it keeps the blue Earth look — oceans, continents, clouds, ice "
        "caps. Around a dim red dwarf (log L below about −2, like Proxima "
        "Centauri and TRAPPIST-1) it turns warm and dry — ochre and rust "
        "rock, little or no ocean — because that is the light it actually "
        "sits in; in between, the two looks blend in proportion to the "
        "star's luminosity. <b>Second, published references:</b> the "
        "famous planets are matched to the artist impressions published "
        "by NASA, ESA and the Planetary Habitability Laboratory — "
        "TRAPPIST-1b volcanic like Io, 1c with a small ice cap on its "
        "night side, 1d with water only along the terminator, 1e and 1f "
        "as ocean worlds with large ice caps, 1g with a Neptune-like "
        "haze, 1h ice-covered like Europa; Kepler-452b extra cloudy; "
        "GJ 1214b a steamy waterworld; WASP-12b pitch black with a faint "
        "red glow (it reflects at most 6.4% of the light that hits it); "
        "HD 189733b deep blue; K2-18b a Hycean ocean under hydrogen haze; "
        "55 Cancri e a lava world. Proxima b keeps its PHL-style orange "
        "rocky look. <b>Third, temperature and size:</b> hot rocky worlds "
        "are dry and tan, frozen worlds are ice-white with blue-grey "
        "marbling, gas giants are banded (redder the hotter) and hazy "
        "mini-Neptunes are pale and cloudy. Above about 1,000 K a rocky "
        "world is MOLTEN, not Earth-like: dark basalt crust with glowing "
        "orange lava cracks and rivers, no oceans, no continents, no "
        "clouds, no ice caps — 55 Cancri e (1,829 K) is the example, and "
        "the same rule is applied to every rocky world hotter than "
        "1,000 K, not just the famous ones. Every reference used is "
        "written in that planet's row of "
        "<font face='Courier' size='9'>output/planets_index.csv</font>, "
        "and the star luminosity is recorded there too. All of it is "
        "still an artist's impression — no real photo of any exoplanet "
        "surface exists. <b>How the photo look is built (v2):</b> once a "
        "planet's surface texture is decided, it is lit like a real "
        "space photograph rather than a flat illustration — clouds cast "
        "soft shadows on the ground, oceans glint where the sun "
        "reflects, the day side is tinted by the star's own colour, the "
        "terminator carries a warm twilight band, and the limb fades "
        "into a broad atmospheric glow, with a touch of photographic "
        "grain. The reference for all of it is Earth as it actually "
        "looks from space (the NASA Blue Marble photo) and the PHL "
        "Proxima b image — not NASA's illustration style."))
    gallery = build_render_gallery(arch)
    story.append(P(
        "Figure 10 — eight individual portraits (representative sample of "
        "the full 6,473-planet gallery).", "caption"))
    story.append(Image(str(gallery), width=16.5 * cm, height=8.4 * cm))
    sheet = OUT / "contact_sheets" / "sheet_001.jpg"
    if sheet.exists():
        story.append(P(
            "Figure 11 — the first contact sheet (planets 1–100 of 6,473) "
            "— one sheet per hundred planets, 65 sheets in total.",
            "caption"))
        story.append(Image(str(sheet), width=16.5 * cm, height=16.5 * cm))

    story.append(P("6. Full Planet Information and the Star Simulation", "h1"))
    story.append(P(
        "Version 3 adds two things the earlier versions did not have: "
        "the complete measured information of every planet, and a "
        "simulation of its host star in the viewer. Both come straight "
        "from the NASA Exoplanet Archive — nothing is invented. A value "
        "the archive does not list is shown as a dash (—) in the viewer "
        "and left blank in the index CSV. Two gaps are worth knowing "
        "about: the archive publishes a spectral type for only about "
        "2,400 of the 6,473 planets and a star temperature for about "
        "6,160 — for the rest, the viewer colours the star from its "
        "luminosity instead (dim star = red dwarf look), and the type "
        "row simply stays blank."))
    story.append(P("What every field means", "h2"))
    story.append(full_info_field_table())
    story.append(P("Worked example — Proxima Centauri b", "h2"))
    story.append(P(
        "The closest exoplanet to Earth, and the one whose look was "
        "modelled on the PHL image. Every value below is read from the "
        "project's own index, so it matches the viewer exactly:"))
    story.append(proxima_example_table())
    story.append(P("How the star is simulated in the viewer", "h2"))
    for item in [
        "<b>Size from the star's real radius.</b> The star sphere's "
        "radius is 0.55 × (R_star)<sup>1/4</sup> in scene units (the "
        "planet is 1.0), clipped to 0.18–1.15 — so the Sun is 0.55, "
        "Proxima Centauri (0.14 R_sun) is 0.34, and even a giant star "
        "cannot swallow the scene. It is a log scale, because real star "
        "radii span a factor of a thousand.",
        "<b>Colour from the star's real temperature.</b> Below 3,000 K "
        "the star is deep red; 3,000–4,000 K red-orange; 4,000–5,000 K "
        "orange; 5,000–6,000 K yellow-white (the Sun, 5,778 K); "
        "6,000–7,500 K white; 7,500–10,000 K blue-white; above 10,000 K "
        "bright blue. If the temperature is missing, the spectral type "
        "decides (M = red, K = orange, G = yellow, F = white, A/B/O = "
        "blue); if that is missing too, the luminosity decides.",
        "<b>The planet is lit by its own star.</b> The scene's key light "
        "takes the star's colour, so a world around a red dwarf is lit "
        "warm orange and a world around a hot blue star is lit cool "
        "blue-white — the same starlight rule the portraits use.",
        "<b>Distance is NOT to scale.</b> The star is drawn next to the "
        "planet only so both can be seen together; in reality the star "
        "is hundreds of thousands of times further away than the planet "
        "is wide. The viewer says so under the star's information.",
        "<b>Show / hide.</b> The orange 'Star dikhao / chhupao' button "
        "toggles the star (and its glow) without touching the planet. "
        "The planet keeps rotating either way.",
    ]:
        story.append(P(item, "bullet"))

    story.append(P("7. Complete Code Listing", "h1"))
    story.append(P(
        "The full main program, exactly as run. It is also in the project "
        "folder as <font face='Courier' size='9'>exoplanets.py</font>."))
    code = (BASE / "exoplanets.py").read_text()
    code = code.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    story.append(Preformatted(code, styles["code"]))
    story.append(P(
        "The 3D system plots live in "
        "<font face='Courier' size='9'>plots_3d.py</font> (TRAPPIST-1 "
        "orbits, habitable-zone shell, portrait gallery, type gallery)."))
    code3d = (BASE / "plots_3d.py").read_text()
    code3d = code3d.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    story.append(Preformatted(code3d, styles["code"]))
    story.append(P(
        "The individual planet portraits live in "
        "<font face='Courier' size='9'>render_planets.py</font> "
        "(procedural textures, orthographic rendering, batch rendering, "
        "contact sheets, index CSV)."))
    coder = (BASE / "render_planets.py").read_text()
    coder = coder.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    story.append(Preformatted(coder, styles["code"]))

    story.append(P("8. Conclusion", "h1"))
    story.append(P(
        "6,473 real worlds, three programs, and a clear answer: temperate, "
        "potentially habitable planets do exist — but they are rare and "
        "hard to find. Only 124 of 6,473 confirmed planets sit in the "
        "conservative habitable zone, and only 21 of those are rocky. The "
        "two best-known candidates orbit red dwarfs, not Sun-like stars, "
        "and the most Earth-like orbit of all misses the strict habitable "
        "zone by a fraction of a percent. At the same time, the project "
        "shows that the tools of modern astronomy are within reach: with "
        "astroquery anyone can download the same database the "
        "professionals use, and with AstroPy units, a transit model and a "
        "least-squares fit, a student can reproduce the measurements that "
        "launched the field — check them against Kepler's laws and against "
        "Earth itself — and then draw every world as it might look. The "
        "next step would be to model real Kepler/TESS light curves "
        "instead of simulated ones, and to fetch the archive again as new "
        "planets are confirmed — the program already does the second part "
        "on every run. Version 3 adds the missing half of the story: "
        "every planet's complete measured information, and its host star "
        "drawn beside it in the viewer — so each world is no longer just "
        "a picture, but a place with a known mass, orbit, distance, "
        "history, and a real star lighting it."))

    story.append(P("Sources", "h1"))
    for s in [
        "NASA Exoplanet Archive — exoplanetarchive.ipac.caltech.edu "
        "(full pscomppars table, downloaded live with astroquery)",
        "Earth imagery reference: NASA Blue Marble — the style the "
        "rocky-planet renders follow (no NASA imagery is copied into "
        "this project; all textures are procedural)",
        "Published artist impressions matched for the famous planets: "
        "NASA TRAPPIST-1 system flyaround (science.nasa.gov); NASA/JPL "
        "Kepler-452b and Kepler-16b artist concepts; ESA/Hubble WASP-12b "
        "(2017, albedo 0.064) and HD 209458b; NASA/Hubble GJ 1214b "
        "waterworld; ESO 51 Pegasi b; Planetary Habitability Laboratory "
        "@ UPR Arecibo — Proxima b (PHL-style orange rocky look)",
        "Mayor &amp; Queloz 1995; Charbonneau et al. 2000; Hebb et al. 2009; "
        "Charbonneau et al. 2009; Doyle et al. 2011; Jenkins et al. 2015; "
        "Anglada-Escudé et al. 2016; Gillon et al. 2017 (discovery papers)",
        "Kopparapu et al. 2013, ApJ 765, 131 (habitable zone)",
        "NASA Kepler (2009–2018) and TESS (2018–) missions",
    ]:
        story.append(P(s, "bullet"))

    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print("Wrote", BASE / "Exoplanet_Project_Report.pdf")


if __name__ == "__main__":
    build()

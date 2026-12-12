#!/usr/bin/env python3
"""
Exoplanet Project — "Worlds Beyond the Sun"
===========================================
A complete, runnable astronomy project in Python.

What it does
------------
1. **Live NASA data.** It downloads the FULL NASA Exoplanet Archive with
   astroquery (the `pscomppars` table — one row per confirmed planet,
   composite parameters), caches it as data/nasa_exoplanets.csv, and works
   out for every planet with complete data: equilibrium temperature,
   habitable-zone edges and membership, transit depth. If the archive is
   unreachable it falls back to the cached CSV and says so loudly.
   (Why `pscomppars` and not `ps`? The `ps` table returns every published
   parameter set — about 40,000 rows for ~6,500 planets. `pscomppars`
   gives one composite row per planet, which is what a catalogue needs.)
   v3 also pulls the host star's spectral type (``st_spectype``) and
   effective temperature (``st_teff``) for the star simulation in the
   viewer; the archive lists a spectral type for only ~2,400 planets
   and a temperature for ~6,160 — missing values stay blank, never
   invented.
2. **Featured set.** The original hand-checked catalogue of 8 famous
   exoplanets (Proxima Centauri b, TRAPPIST-1e, Kepler-452b, HD 209458 b,
   51 Pegasi b, Kepler-16b, GJ 1214 b, WASP-12b) is kept, analysed with
   full Astropy units, and cross-checked against the archive values.
3. For every planet it computes, with Astropy constants:
     * equilibrium temperature  Teq  (albedo A = 0.3, like Earth)
     * stellar flux received, in units of Earth's flux
     * the conservative habitable-zone edges of its star
       (Kopparapu et al. 2013, runaway-greenhouse inner edge and
       maximum-greenhouse outer edge) and whether the planet lies inside
     * transit depth  (Rp / Rs)^2  — how much starlight the planet blocks
     * a Kepler's-third-law check for the featured set: the semi-major
       axis predicted from the orbital period and the star's mass,
       compared with the measured value
4. Simulates a transit light curve for HD 209458 b (NumPy + a trapezoid
   model), adds realistic noise, and fits it back with SciPy to recover
   Rp / Rs — the same idea real astronomers use on Kepler/TESS data.
5. Saves plots in output/ (including a 3D scatter of ALL archive planets
   and realistic 3D renders from plots_3d.py: the TRAPPIST-1 orbits in
   3D, its habitable zone as a 3D shell, Earth-style 3D spheres for the
   featured planets — artist's impressions inferred from radius,
   temperature and type, NOT photographs) and prints summary tables
   (pandas DataFrames) to the terminal.

Libraries used: astroquery (live NASA data), astropy (units + constants),
numpy, matplotlib, pandas, scipy.

Run:   python exoplanets.py
       python exoplanets.py --offline     (force the cached CSV, no download)
"""

import os
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")  # no display needed; save plots to files
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit

import astropy.units as u
import astropy.constants as const

# --------------------------------------------------------------------------
# Constants (Astropy — unit-safe, no hand-typed numbers)
# --------------------------------------------------------------------------
ALBEDO = 0.3          # Earth-like Bond albedo used for every Teq
SIGMA = const.sigma_sb
G = const.G

BASE = Path(__file__).resolve().parent
CACHE_PATH = BASE / "data" / "nasa_exoplanets.csv"

# Columns pulled from the NASA Exoplanet Archive (pscomppars table).
# NOTE: st_lum in the archive is log10(L / L_sun) — it is converted to
# linear solar luminosities (10**st_lum) before any calculation.
# v3: st_spectype (star spectral type, e.g. "G2 V") and st_teff (star
# effective temperature in K) are also pulled — they drive the host-star
# simulation in viewer_all.py. The archive itself lists a spectral type
# for only ~2,400 of the 6,473 planets and a temperature for ~6,160;
# missing values are left blank, never invented.
# v3.7: st_age (star age, Gyr), st_met ([Fe/H]), st_vsin (km/s),
# st_rotp (rotation period, days), st_dens (g/cm3), sy_vmag / sy_kmag
# (apparent V / K magnitudes) bhi pull hote hain — viewer me star ki
# poori detail ke liye. Coverage har column me alag hai; jo value
# archive me nahi hai, wahan blank rehta hai, kabhi invent nahi hota.
ARCHIVE_COLUMNS = [
    "pl_name", "hostname", "discoverymethod", "disc_year", "pl_orbper",
    "pl_orbsmax", "pl_bmasse", "pl_rade", "st_mass", "st_rad", "st_lum",
    "pl_eqt", "sy_dist", "st_spectype", "st_teff",
    "st_age", "st_met", "st_vsin", "st_rotp", "st_dens",
    "sy_vmag", "sy_kmag",
]

# --------------------------------------------------------------------------
# Featured catalogue of real exoplanets (hand-checked values)
#   mass / radius are in Earth units for rocky planets and Jupiter units
#   for gas giants (see the "mass_unit" / "radius_unit" columns).
#   mass_min = True  -> radial-velocity "minimum mass" (m sin i), not the
#                      true mass.  radius = None -> never measured (the
#                      planet does not transit, so we have no radius).
#   mass_total_msun -> for Kepler-16b the planet orbits a BINARY star, so
#                      Kepler's law needs the combined mass of both stars.
# Sources: NASA Exoplanet Archive; Anglada-Escude et al. 2016 (Proxima b);
# Gillon et al. 2017 (TRAPPIST-1e); Jenkins et al. 2015 (Kepler-452b);
# Charbonneau et al. 2000 (HD 209458 b); Mayor & Queloz 1995 (51 Peg b);
# Doyle et al. 2011 (Kepler-16b); Charbonneau et al. 2009 (GJ 1214 b);
# Hebb et al. 2009 (WASP-12b).
# --------------------------------------------------------------------------
CATALOGUE = [
    dict(name="Proxima Centauri b", star="Proxima Centauri",
         star_mass=0.122, star_radius=0.154, star_lum=0.0017, star_teff=3042,
         mass=1.07, mass_unit="earth", mass_min=True, radius=None,
         radius_unit="earth", period=11.186, a=0.0485,
         method="Radial velocity", year=2016),
    dict(name="TRAPPIST-1e", star="TRAPPIST-1",
         star_mass=0.0898, star_radius=0.1192, star_lum=0.000553, star_teff=2566,
         mass=0.692, mass_unit="earth", mass_min=False, radius=0.920,
         radius_unit="earth", period=6.101, a=0.02925,
         method="Transit", year=2017),
    dict(name="Kepler-452b", star="Kepler-452",
         star_mass=1.037, star_radius=1.11, star_lum=1.21, star_teff=5757,
         mass=None, mass_unit="earth", mass_min=False, radius=1.63,
         radius_unit="earth", period=384.84, a=1.046,
         method="Transit", year=2015),
    dict(name="HD 209458 b", star="HD 209458",
         star_mass=1.12, star_radius=1.16, star_lum=1.61, star_teff=6065,
         mass=0.69, mass_unit="jupiter", mass_min=False, radius=1.38,
         radius_unit="jupiter", period=3.5247, a=0.04747,
         method="Transit", year=1999),
    dict(name="51 Pegasi b", star="51 Pegasi",
         star_mass=1.11, star_radius=1.14, star_lum=1.30, star_teff=5780,
         mass=0.46, mass_unit="jupiter", mass_min=True, radius=None,
         radius_unit="jupiter", period=4.2308, a=0.0527,
         method="Radial velocity", year=1995),
    dict(name="Kepler-16b", star="Kepler-16 A+B (binary)",
         star_mass=0.69, star_radius=0.649, star_lum=0.148, star_teff=4450,
         mass=0.333, mass_unit="jupiter", mass_min=False, radius=0.7538,
         radius_unit="jupiter", period=228.776, a=0.7048,
         method="Transit", year=2011, mass_total_msun=0.89,
         note="Circumbinary planet: HZ uses the primary star only (approx.)"),
    dict(name="GJ 1214 b", star="GJ 1214",
         star_mass=0.157, star_radius=0.211, star_lum=0.0033, star_teff=3026,
         mass=6.55, mass_unit="earth", mass_min=False, radius=2.68,
         radius_unit="earth", period=1.5804, a=0.014,
         method="Transit", year=2009),
    dict(name="WASP-12b", star="WASP-12",
         star_mass=1.325, star_radius=1.69, star_lum=4.05, star_teff=6265,
         mass=1.465, mass_unit="jupiter", mass_min=False, radius=1.937,
         radius_unit="jupiter", period=1.09142, a=0.0232,
         method="Transit", year=2008),
]

# Archive names for the featured planets (the archive calls them
# "Proxima Cen b", "51 Peg b", ...).
FEATURED_ARCHIVE_NAMES = {
    "Proxima Centauri b": "Proxima Cen b",
    "TRAPPIST-1e": "TRAPPIST-1 e",
    "Kepler-452b": "Kepler-452 b",
    "HD 209458 b": "HD 209458 b",
    "51 Pegasi b": "51 Peg b",
    "Kepler-16b": "Kepler-16 b",
    "GJ 1214 b": "GJ 1214 b",
    "WASP-12b": "WASP-12 b",
}


# --------------------------------------------------------------------------
# Physics helpers — everything in Astropy quantities, so units always work
# --------------------------------------------------------------------------
def equilibrium_temperature(star_lum_lsun, semi_major_axis_au, albedo=ALBEDO):
    """Teq = [ L (1 - A) / (16 pi sigma a^2) ] ^ (1/4).  Returns a Quantity in K."""
    L = star_lum_lsun * const.L_sun
    a = semi_major_axis_au * u.au
    teq = ((L * (1 - albedo)) / (16 * np.pi * SIGMA * a ** 2)) ** 0.25
    return teq.to(u.K)


def habitable_zone(star_lum_lsun):
    """Conservative habitable zone (Kopparapu et al. 2013).

    Inner edge (runaway greenhouse): flux 1.10 x Earth's.
    Outer edge (maximum greenhouse): flux 0.53 x Earth's.
    d = sqrt(L / S) AU, where S is the flux in Earth units.
    Returns (inner_AU, outer_AU)."""
    inner = np.sqrt(star_lum_lsun / 1.10)
    outer = np.sqrt(star_lum_lsun / 0.53)
    return inner, outer


def stellar_flux_earth_units(star_lum_lsun, semi_major_axis_au):
    """Stellar flux at the planet, in units of the flux Earth receives."""
    return star_lum_lsun / semi_major_axis_au ** 2


def kepler_semi_major_axis(star_mass_msun, period_days):
    """Semi-major axis from Kepler's 3rd law: a^3 = G M P^2 / (4 pi^2)."""
    M = star_mass_msun * const.M_sun
    P = period_days * u.day
    a = ((G * M * P ** 2) / (4 * np.pi ** 2)) ** (1 / 3)
    return a.to(u.au)


def transit_depth(radius_planet, radius_star):
    """Transit depth = (Rp / Rs)^2, as a fraction (multiply by 100 for %)."""
    if radius_planet is None or radius_star is None:
        return None
    return (radius_planet / radius_star) ** 2


def to_solar_radii(value, unit):
    """Planet radius in solar radii, for the transit-depth calculation."""
    if value is None:
        return None
    if unit == "earth":
        return (value * const.R_earth).to(u.R_sun).value
    return (value * const.R_jup).to(u.R_sun).value


# --------------------------------------------------------------------------
# 1. NASA Exoplanet Archive — live download (astroquery) with cache fallback
# --------------------------------------------------------------------------
def download_archive(force_offline=False):
    """Download ALL confirmed planets from the NASA Exoplanet Archive.

    Uses astroquery (``pscomppars`` table: one composite row per planet).
    The result is cached as ``data/nasa_exoplanets.csv`` so the project
    keeps working offline. If the live download fails for any reason
    (no network, archive down), the cached copy is used instead — and
    the program says so clearly in its output, never silently.

    Returns (DataFrame, source_description).
    """
    CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
    if not force_offline:
        try:
            from astroquery.ipac.nexsci.nasa_exoplanet_archive import (
                NasaExoplanetArchive)
            print("Downloading the NASA Exoplanet Archive "
                  "(astroquery, pscomppars table) ...")
            tab = NasaExoplanetArchive.query_criteria(
                table="pscomppars", select=",".join(ARCHIVE_COLUMNS))
            df = tab.to_pandas()
            df.to_csv(CACHE_PATH, index=False)
            print(f"  LIVE download OK: {len(df)} planets "
                  f"(one row per planet) — cached to {CACHE_PATH}")
            return df, "live download from the NASA Exoplanet Archive"
        except Exception as exc:  # noqa: BLE001 — any failure -> cache
            print(f"  Live download FAILED ({type(exc).__name__}: {exc}).")
            print("  Falling back to the cached copy — results may be "
                  "older than the live archive.")
    else:
        print("Offline mode requested (--offline): skipping live download.")

    if not CACHE_PATH.exists():
        raise FileNotFoundError(
            "No live archive access and no cached copy at "
            f"{CACHE_PATH}. Run once with network access to create the cache.")
    df = pd.read_csv(CACHE_PATH)
    # An older cache (from before v3 / v3.7) has no st_spectype / st_teff
    # / new star columns: add them empty rather than crashing, and say so.
    for col in ("st_spectype", "st_teff", "st_age", "st_met", "st_vsin",
                "st_rotp", "st_dens", "sy_vmag", "sy_kmag"):
        if col not in df.columns:
            df[col] = pd.NA
            print(f"  (cached copy has no {col} column — that star field "
                  f"will be blank; re-run with network access to fetch it)")
    stamp = datetime.fromtimestamp(
        CACHE_PATH.stat().st_mtime).strftime("%Y-%m-%d %H:%M")
    print(f"  Using CACHED copy: {len(df)} planets "
          f"(cached {stamp}, from the NASA Exoplanet Archive)")
    return df, f"cached copy (saved {stamp})"


def analyse_archive(df):
    """Compute Teq, habitable-zone edges/membership and transit depth
    for every archive planet that has the data for it.

    NOTE on units: the archive's ``st_lum`` is log10(L / L_sun), so the
    linear luminosity is 10**st_lum.  The calculation is vectorised
    with NumPy + Astropy constants (in SI units) — the same formula as
    ``equilibrium_temperature`` above, just run on whole columns.
    Returns the enriched DataFrame (new columns: L_lsun, Teq_K,
    HZ_inner_AU, HZ_outer_AU, In_HZ, Flux_Earth, Transit_depth_pct).
    """
    out = df.copy()
    out["L_lsun"] = 10.0 ** out["st_lum"]
    L_w = out["L_lsun"].values * const.L_sun.value
    a_m = out["pl_orbsmax"].values * const.au.value
    with np.errstate(invalid="ignore", divide="ignore"):
        teq = ((L_w * (1 - ALBEDO))
               / (16 * np.pi * const.sigma_sb.value * a_m ** 2)) ** 0.25
    out["Teq_K"] = teq
    out["HZ_inner_AU"] = np.sqrt(out["L_lsun"] / 1.10)
    out["HZ_outer_AU"] = np.sqrt(out["L_lsun"] / 0.53)
    out["In_HZ"] = ((out["pl_orbsmax"] >= out["HZ_inner_AU"])
                    & (out["pl_orbsmax"] <= out["HZ_outer_AU"]))
    out["Flux_Earth"] = out["L_lsun"] / out["pl_orbsmax"] ** 2
    # Transit depth = (Rp / Rs)^2 ; Rp in Earth radii -> solar radii.
    r_sun = out["pl_rade"].values * (const.R_earth / const.R_sun).value
    with np.errstate(invalid="ignore", divide="ignore"):
        out["Transit_depth_pct"] = (r_sun / out["st_rad"].values) ** 2 * 100
    return out


def archive_summary(arch):
    """Counts + headline findings for the full archive. Returns a dict."""
    complete = arch.dropna(subset=["pl_orbsmax", "st_lum"])
    hz = complete[complete["In_HZ"]]
    rocky_hz = hz[hz["pl_rade"] < 2].sort_values("Teq_K")
    depth_ok = arch.dropna(subset=["pl_rade", "st_rad"])
    mass_radius_ok = arch.dropna(subset=["pl_bmasse", "pl_rade"])
    return {
        "total": len(arch),
        "complete": len(complete),
        "in_hz": int(hz["In_HZ"].sum()),
        "rocky_hz": rocky_hz,
        "hz_names": list(rocky_hz["pl_name"]),
        "depth_ok": len(depth_ok),
        "mass_radius_ok": len(mass_radius_ok),
        "methods": arch["discoverymethod"].value_counts().to_dict(),
        "year_min": int(arch["disc_year"].min()),
        "year_max": int(arch["disc_year"].max()),
    }


def cross_check_featured(df_feat, arch):
    """Compare the hand-entered featured catalogue against the archive's
    composite values and print the differences. The archive is a living
    database: some values are newer papers, and a few (Proxima b's radius,
    51 Peg b's radius, Kepler-452b's mass) are *estimates* the archive
    fills in from mass-radius relations — the report says so."""
    print("FEATURED PLANETS — hand-entered values vs NASA archive "
          "(composite row):")
    print(f"  {'Planet':<18} {'field':<8} {'ours':>10} {'archive':>10}  note")
    rows = []
    for _, r in df_feat.iterrows():
        arch_name = FEATURED_ARCHIVE_NAMES[r["Planet"]]
        match = arch[arch["pl_name"] == arch_name]
        if len(match) == 0:
            print(f"  {r['Planet']:<18} NOT IN ARCHIVE")
            continue
        a = match.iloc[0]
        checks = [
            ("period", r["Period_d"], a["pl_orbper"], "d"),
            ("a", r["a_AU"], a["pl_orbsmax"], "AU"),
            ("Teq", r["Teq_K"], a["pl_eqt"], "K"),
        ]
        if pd.notna(r["_mass_earth"]):
            checks.append(("mass", r["_mass_earth"], a["pl_bmasse"], "Mearth"))
        if pd.notna(r["_radius_earth"]):
            checks.append(("radius", r["_radius_earth"], a["pl_rade"], "Rearth"))
        for field, ours, theirs, unit in checks:
            if pd.isna(theirs):
                note = "archive: no value"
                print(f"  {r['Planet']:<18} {field:<8} {ours:>10} {'—':>10}  {note}")
            else:
                diff = 100 * (theirs - ours) / ours if ours else float("nan")
                flag = "" if abs(diff) < 5 else "   <-- differs >5%"
                print(f"  {r['Planet']:<18} {field:<8} {ours:>10.3f} "
                      f"{theirs:>10.3f}  ({diff:+.1f}%){flag}")
                rows.append((r["Planet"], field, ours, theirs, diff))
        # Archive-only estimates worth flagging:
        if r["Planet"] in ("Proxima Centauri b", "51 Pegasi b") \
                and not pd.isna(a["pl_rade"]):
            print(f"    (archive lists R = {a['pl_rade']:.2f} R_earth for "
                  f"{r['Planet']} — an ESTIMATE, the radius was never "
                  f"measured; our catalogue honestly says 'unknown')")
        if r["Planet"] == "Kepler-452b" and not pd.isna(a["pl_bmasse"]):
            print(f"    (archive lists M = {a['pl_bmasse']:.2f} M_earth for "
                  f"Kepler-452b — an ESTIMATE from a mass-radius relation; "
                  f"our catalogue honestly says 'unknown')")
    print()
    return rows


# --------------------------------------------------------------------------
# 2. Analyse the featured catalogue (unchanged from the original project)
# --------------------------------------------------------------------------
def analyse_catalogue():
    rows = []
    for p in CATALOGUE:
        teq = equilibrium_temperature(p["star_lum"], p["a"])
        hz_in, hz_out = habitable_zone(p["star_lum"])
        flux = stellar_flux_earth_units(p["star_lum"], p["a"])
        in_hz = hz_in <= p["a"] <= hz_out

        rp_sun = to_solar_radii(p["radius"], p["radius_unit"])
        depth = transit_depth(rp_sun, p["star_radius"])

        # Kepler's 3rd law check (binary system: use combined stellar mass)
        m_for_kepler = p.get("mass_total_msun", p["star_mass"])
        a_calc = kepler_semi_major_axis(m_for_kepler, p["period"]).value
        kepler_err = 100 * (a_calc - p["a"]) / p["a"]

        mass_earth = None
        if p["mass"] is not None:
            mass_earth = p["mass"] * (const.M_jup / const.M_earth).value \
                if p["mass_unit"] == "jupiter" else p["mass"]
        radius_earth = None
        if p["radius"] is not None:
            radius_earth = p["radius"] * (const.R_jup / const.R_earth).value \
                if p["radius_unit"] == "jupiter" else p["radius"]

        rows.append(dict(
            Planet=p["name"], Star=p["star"],
            Method=p["method"], Year=p["year"],
            Period_d=p["period"], a_AU=p["a"],
            a_kepler_AU=round(a_calc, 4), Kepler_err_pct=round(kepler_err, 2),
            Mass_Earth=(f"{mass_earth:.2f}" + (" (min)" if p["mass_min"] else ""))
                         if mass_earth is not None else "unknown",
            Radius_Earth=(f"{radius_earth:.2f}" if radius_earth is not None
                          else "unknown"),
            Flux_Earth=round(flux, 3),
            Teq_K=round(teq.value, 1),
            HZ_inner_AU=round(hz_in, 4), HZ_outer_AU=round(hz_out, 4),
            In_HZ="YES" if in_hz else "no",
            Transit_depth_pct=(round(depth * 100, 3) if depth is not None
                               else None),
            _mass_earth=mass_earth, _radius_earth=radius_earth,
            _in_hz=in_hz, _teq=teq.value, _a=p["a"],
            _hz_in=hz_in, _hz_out=hz_out, _lum=p["star_lum"],
        ))
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------
# 3. Earth sanity checks (must pass: Teq ~ 255 K, Earth transit ~ 0.008%)
# --------------------------------------------------------------------------
def earth_checks():
    teq_earth = equilibrium_temperature(1.0, 1.0)
    earth_depth = transit_depth(
        to_solar_radii(1.0, "earth"), 1.0) * 100  # percent
    print("Earth sanity checks (albedo 0.3):")
    print(f"  Earth equilibrium temperature : {teq_earth.value:.1f} K "
          f"(expected ~255 K)")
    print(f"  Earth transit depth vs Sun    : {earth_depth:.4f}% "
          f"(expected ~0.008%)")
    assert 250 < teq_earth.value < 260, "Earth Teq check failed!"
    assert 0.007 < earth_depth < 0.010, "Earth transit-depth check failed!"
    print("  -> both checks PASSED\n")


# --------------------------------------------------------------------------
# 4. Transit light-curve simulation + SciPy fit (HD 209458 b)
# --------------------------------------------------------------------------
def trapezoid_transit(t, depth, t0, t_total, t_flat):
    """Simple trapezoid transit model. t in days, depth as a fraction."""
    flux = np.ones_like(t)
    half_total, half_flat = t_total / 2, t_flat / 2
    dt = np.abs(t - t0)
    in_flat = dt <= half_flat
    in_ingress = (dt > half_flat) & (dt <= half_total)
    # linear ramp during ingress / egress
    ramp = (half_total - dt[in_ingress]) / (half_total - half_flat)
    flux[in_flat] = 1.0 - depth
    flux[in_ingress] = 1.0 - depth * ramp
    return flux


def simulate_and_fit_transit():
    print("Transit simulation — HD 209458 b (Rp/Rs = 0.122, depth ~1.5%):")
    rng = np.random.default_rng(42)  # fixed seed: same result every run
    t = np.linspace(-0.25, 0.25, 400)          # days around mid-transit
    true_depth = 0.01496                       # (Rp/Rs)^2 for HD 209458 b
    true_rp_rs = np.sqrt(true_depth)
    t_total, t_flat = 0.13, 0.09               # transit durations (days)
    clean = trapezoid_transit(t, true_depth, 0.0, t_total, t_flat)
    noise_sigma = 0.0015                       # 0.15% photometric noise
    observed = clean + rng.normal(0, noise_sigma, size=t.shape)

    # Fit the depth and mid-transit time back out of the noisy data
    def model(t, depth, t0):
        return trapezoid_transit(t, depth, t0, t_total, t_flat)

    popt, pcov = curve_fit(model, t, observed, p0=[0.01, 0.0],
                           bounds=([0.0, -0.05], [0.05, 0.05]))
    fit_depth, fit_t0 = popt
    fit_rp_rs = np.sqrt(fit_depth)
    depth_err = np.sqrt(pcov[0, 0])
    print(f"  True depth      : {true_depth * 100:.3f}%  (Rp/Rs = {true_rp_rs:.4f})")
    print(f"  Fitted depth    : {fit_depth * 100:.3f}% +/- {depth_err * 100:.3f}%")
    print(f"  Recovered Rp/Rs : {fit_rp_rs:.4f} "
          f"(true {true_rp_rs:.4f}, error {100 * abs(fit_rp_rs - true_rp_rs) / true_rp_rs:.1f}%)")
    print(f"  Fitted mid-transit time: {fit_t0:+.5f} d (true 0.0)\n")

    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(t * 24, observed * 100 - 100, ".", ms=3, alpha=0.5,
            label="Simulated observations (noise 0.15%)")
    ax.plot(t * 24, model(t, *popt) * 100 - 100, "r-", lw=2,
            label=f"SciPy best fit: depth {fit_depth * 100:.2f}%")
    ax.plot(t * 24, clean * 100 - 100, "k--", lw=1, label="True model")
    ax.set_xlabel("Time from mid-transit (hours)")
    ax.set_ylabel("Relative brightness change (%)")
    ax.set_title("Transit light curve — HD 209458 b (simulated)")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("output/transit_lightcurve.png", dpi=150)
    plt.close(fig)
    return fit_depth, fit_rp_rs


# --------------------------------------------------------------------------
# 5. Plots — featured set + the full archive (thousands of points)
# --------------------------------------------------------------------------
def plot_habitable_zones(df_feat, arch):
    """Habitable-zone diagram for the WHOLE archive.

    The green band is the conservative habitable zone itself: the region
    between the two flux lines L = 1.10 a^2 (inner edge) and
    L = 0.53 a^2 (outer edge). Every archive planet with a measured
    semi-major axis and stellar luminosity is one dot; green dots are
    inside the zone. The 8 featured planets are labelled."""
    comp = arch.dropna(subset=["pl_orbsmax", "L_lsun"]).copy()
    comp["hz"] = comp["In_HZ"]
    fig, ax = plt.subplots(figsize=(10, 6))
    a_grid = np.logspace(-3, 1.5, 200)
    ax.fill_between(a_grid, 0.53 * a_grid ** 2, 1.10 * a_grid ** 2,
                    color="green", alpha=0.18, zorder=1,
                    label="Conservative habitable zone")
    out = comp[~comp["hz"]]
    ax.scatter(out["pl_orbsmax"], out["L_lsun"], s=5, c="#666666",
               alpha=0.45, linewidths=0, zorder=3, label="Archive planets")
    inside = comp[comp["hz"]]
    ax.scatter(inside["pl_orbsmax"], inside["L_lsun"], s=14, c="green",
               alpha=0.85, linewidths=0, zorder=4,
               label=f"In habitable zone ({len(inside)})")
    for _, r in df_feat.iterrows():
        ax.scatter([r["_a"]], [r["_lum"]], s=110, c="red",
                   edgecolor="white", linewidths=1.2, zorder=6)
        # 51 Pegasi b sits almost on top of HD 209458 b — drop its label
        # below the dot so the two names don't print over each other.
        dx, dy = (7, -16) if r["Planet"] == "51 Pegasi b" else (7, 5)
        ax.annotate(r["Planet"], (r["_a"], r["_lum"]),
                    textcoords="offset points", xytext=(dx, dy), fontsize=9,
                    fontweight="bold", zorder=6)
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(1e-3, 30)
    ax.set_ylim(1e-5, 1e3)
    ax.set_xlabel("Distance from star (AU, log scale)")
    ax.set_ylabel("Star luminosity (L_sun, log scale)")
    ax.set_title(f"Habitable zones — all {len(comp)} archive planets with "
                 f"measured distance + luminosity")
    ax.legend(fontsize=9, loc="lower right")
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig("output/habitable_zone.png", dpi=150)
    plt.close(fig)


def plot_mass_radius(df_feat, arch):
    """Mass–radius diagram for the whole archive (log scales)."""
    sub = arch.dropna(subset=["pl_bmasse", "pl_rade"])
    fig, ax = plt.subplots(figsize=(9, 6))
    ax.scatter(sub["pl_bmasse"], sub["pl_rade"], s=5, c="steelblue",
               alpha=0.35, linewidths=0, zorder=3,
               label=f"Archive planets ({len(sub)})")
    for _, r in df_feat.iterrows():
        if r["_mass_earth"] is None or r["_radius_earth"] is None:
            continue
        ax.scatter([r["_mass_earth"]], [r["_radius_earth"]], s=110,
                   c="red" if r["_in_hz"] else "darkorange",
                   edgecolor="white", linewidths=1.2, zorder=6)
        ax.annotate(r["Planet"], (r["_mass_earth"], r["_radius_earth"]),
                    textcoords="offset points", xytext=(7, 5), fontsize=9,
                    fontweight="bold", zorder=6)
    ax.scatter([1], [1], marker="*", s=280, color="gold",
               edgecolor="black", zorder=6, label="Earth")
    ax.scatter([317.8], [11.2], marker="*", s=280, color="orange",
               edgecolor="black", zorder=6, label="Jupiter")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(0.05, 4000)
    ax.set_ylim(0.3, 40)
    ax.set_xlabel("Planet mass (Earth masses, log scale)")
    ax.set_ylabel("Planet radius (Earth radii, log scale)")
    ax.set_title("Mass–radius diagram — the whole archive "
                 "(red = featured, in habitable zone)")
    ax.legend(fontsize=9, loc="upper left")
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig("output/mass_radius.png", dpi=150)
    plt.close(fig)


def plot_transit_depth_distribution(arch):
    """Histogram of transit depths for all archive planets that have
    both a planet radius and a star radius."""
    depths = arch.dropna(subset=["Transit_depth_pct"])["Transit_depth_pct"]
    depths = depths[(depths > 0) & (depths < 50)]
    fig, ax = plt.subplots(figsize=(8, 4.5))
    bins = np.logspace(np.log10(0.001), np.log10(50), 40)
    ax.hist(depths, bins=bins, color="steelblue", alpha=0.8,
            edgecolor="white", linewidth=0.4)
    ax.axvline(0.0084, color="red", lw=2, label="Earth vs Sun (0.0084%)")
    ax.axvline(np.median(depths), color="green", lw=2, linestyle="--",
               label=f"Median: {np.median(depths):.3f}%")
    ax.set_xscale("log")
    ax.set_xlabel("Transit depth (%) — log scale")
    ax.set_ylabel("Number of planets")
    ax.set_title(f"How deep are transits?  {len(depths)} archive planets "
                 f"with a measurable depth")
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3, which="both")
    fig.tight_layout()
    fig.savefig("output/transit_depths.png", dpi=150)
    plt.close(fig)
    return len(depths), float(np.median(depths))


def plot_all_planets_3d(arch, out_path="output/all_planets_3d.png"):
    """3D scatter of ALL archive planets: semi-major axis vs equilibrium
    temperature vs radius (log scales), coloured by habitable-zone
    status — green inside the zone, red too hot, blue too cold.

    This is the honest '3D view of all planets': one point per planet.
    Drawing 6,000 separate orbits would be wrong (every planet orbits
    a different star) and 6,000 separate spheres unreadable."""
    from mpl_toolkits.mplot3d import Axes3D  # noqa: F401
    use = arch.dropna(subset=["pl_orbsmax", "Teq_K", "pl_rade"]).copy()
    use = use[(use["pl_orbsmax"] > 0) & (use["Teq_K"] > 0)
              & (use["pl_rade"] > 0)]
    # HZ status from the computed edges (not from Teq alone):
    in_hz = use["In_HZ"].values
    # "Too hot" = inside the inner edge; "too cold" = outside the outer edge.
    too_hot = (use["pl_orbsmax"].values < use["HZ_inner_AU"].values)
    too_cold = (use["pl_orbsmax"].values > use["HZ_outer_AU"].values)
    colors = np.where(in_hz, "green",
                      np.where(too_hot, "red", "royalblue"))
    fig = plt.figure(figsize=(10, 7.5))
    ax = fig.add_subplot(111, projection="3d")
    ax.scatter(np.log10(use["pl_orbsmax"]), np.log10(use["Teq_K"]),
               np.log10(use["pl_rade"]), c=colors, s=4, alpha=0.45,
               linewidths=0)
    # Featured planets, labelled (each with its own 3D offset so the
    # two near-twin temperate worlds, Proxima b and TRAPPIST-1e, don't
    # print on top of each other).
    for (name, a, teq, r), (dx, dy, dz) in zip([
            ("Proxima b", 0.0485, 228, 1.02),
            ("TRAPPIST-1e", 0.02925, 228, 0.92),
            ("Kepler-452b", 1.046, 261, 1.63),
            ("HD 209458 b", 0.04747, 1340, 15.58),
            ("WASP-12b", 0.0232, 2347, 22.03)],
            [(0.10, -0.10, 0.06), (0.10, 0.12, 0.06), (0.10, 0.04, 0.06),
             (0.10, 0.04, 0.06), (0.10, 0.04, 0.06)]):
        ax.scatter([np.log10(a)], [np.log10(teq)], [np.log10(r)],
                   s=90, c="gold", edgecolor="black", linewidths=1, zorder=6)
        ax.text(np.log10(a) + dx, np.log10(teq) + dy, np.log10(r) + dz,
                name, fontsize=9, fontweight="bold", zorder=7)
    ax.set_xlabel("log10(distance from star / AU)")
    ax.set_ylabel("log10(equilibrium temperature / K)")
    ax.set_zlabel("log10(radius / Earth radii)")
    ax.set_title(f"ALL planets in 3D — {len(use)} archive planets\n"
                 f"green = in habitable zone ({int(in_hz.sum())}), "
                 f"red = too hot, blue = too cold")
    ax.view_init(elev=22, azim=-60)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return len(use), int(in_hz.sum())


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    print("=" * 72)
    print("EXOPLANET PROJECT — Worlds Beyond the Sun")
    print("=" * 72 + "\n")

    # Make sure the output folder exists (a fresh checkout / fresh ZIP
    # extraction has no output/ yet, and saving a plot would otherwise
    # fail with FileNotFoundError).
    Path("output").mkdir(exist_ok=True)

    offline = "--offline" in sys.argv or bool(os.environ.get("EXOPLANET_OFFLINE"))
    earth_checks()

    # --- 1. The full NASA archive -------------------------------------
    raw, source = download_archive(force_offline=offline)
    arch = analyse_archive(raw)
    summ = archive_summary(arch)
    print(f"\nNASA EXOPLANET ARCHIVE ({source}):")
    print(f"  Confirmed planets downloaded : {summ['total']}")
    print(f"  With distance + luminosity   : {summ['complete']} "
          f"(Teq and habitable zone computable)")
    print(f"  In the conservative HZ      : {summ['in_hz']} "
          f"({len(summ['hz_names'])} of them rocky, R < 2 R_earth)")
    print(f"  Transit depth measurable     : {summ['depth_ok']}")
    print(f"  Mass AND radius known        : {summ['mass_radius_ok']}")
    print(f"  Discovery years              : {summ['year_min']}–{summ['year_max']}")
    print(f"  Discovery methods            : "
          + ", ".join(f"{k} {v}" for k, v in summ["methods"].items()))
    print(f"  Rocky habitable-zone planets : "
          + ", ".join(summ["hz_names"]))
    print()
    # Save the full computed archive for the report + for re-use.
    arch_cols = ["pl_name", "hostname", "discoverymethod", "disc_year",
                 "pl_orbper", "pl_orbsmax", "pl_bmasse", "pl_rade",
                 "st_mass", "st_rad", "st_lum", "L_lsun", "pl_eqt", "Teq_K",
                 "Flux_Earth", "HZ_inner_AU", "HZ_outer_AU", "In_HZ",
                 "Transit_depth_pct", "sy_dist", "st_spectype", "st_teff",
                 "st_age", "st_met", "st_vsin", "st_rotp", "st_dens",
                 "sy_vmag", "sy_kmag"]
    arch_out = arch[[c for c in arch_cols if c in arch.columns]]
    arch_out.to_csv("output/archive_results.csv", index=False)

    # --- 2. The featured 8 --------------------------------------------
    df = analyse_catalogue()
    display_cols = ["Planet", "Method", "Year", "Period_d", "a_AU",
                    "a_kepler_AU", "Kepler_err_pct", "Mass_Earth",
                    "Radius_Earth", "Flux_Earth", "Teq_K",
                    "HZ_inner_AU", "HZ_outer_AU", "In_HZ",
                    "Transit_depth_pct"]
    print("FEATURED CATALOGUE — computed results")
    display_df = df[display_cols].copy()
    # Planets whose radius was never measured have no transit depth: show "—"
    display_df["Transit_depth_pct"] = display_df["Transit_depth_pct"].fillna("—")
    print(display_df.to_string(index=False))
    print()

    hz = df[df["_in_hz"]]
    print(f"Featured planets inside the conservative habitable zone: "
          f"{len(hz)} of {len(df)}")
    for name in hz["Planet"]:
        print(f"  * {name}")
    print("  (Kepler-452b sits just 0.3% inside the inner edge — borderline,\n"
          "   slightly too hot for the conservative zone; it IS inside the\n"
          "   wider 'optimistic' habitable zone.)\n")

    cross_check_featured(df, arch)

    # --- 3. Transit simulation ----------------------------------------
    fit_depth, fit_rp_rs = simulate_and_fit_transit()

    # --- 4. Plots ------------------------------------------------------
    plot_habitable_zones(df, arch)
    plot_mass_radius(df, arch)
    n_depth, med_depth = plot_transit_depth_distribution(arch)
    n_3d, n_3d_hz = plot_all_planets_3d(arch)
    print(f"Transit depths: {n_depth} planets, median {med_depth:.3f}% "
          f"(Earth = 0.0084%)")
    print(f"All-planets 3D scatter: {n_3d} planets plotted, "
          f"{n_3d_hz} in the habitable zone\n")

    # 3D figures (plots_3d.py imports from this module, so import it here
    # — lazily, inside main — to avoid a circular import at module load).
    import plots_3d
    plots_3d.plot_orbits_3d()
    plots_3d.plot_habitable_zone_3d()
    plots_3d.plot_planet_appearances_3d(df)
    plots_3d.plot_planet_type_gallery(arch)
    print("Plots saved in output/:")
    print("  output/habitable_zone.png  (whole archive)")
    print("  output/mass_radius.png  (whole archive)")
    print("  output/transit_depths.png")
    print("  output/transit_lightcurve.png")
    print("  output/all_planets_3d.png  (whole archive, 3D scatter)")
    print("  output/orbits_3d.png")
    print("  output/habitable_zone_3d.png")
    print("  output/planets_3d.png  (artist's impressions, not photos)")
    print("  output/planet_types_3d.png  (one sphere per planet type)")

    display_df.to_csv("output/results.csv", index=False)
    print("  output/results.csv  (featured 8)")
    print("  output/archive_results.csv  (whole archive, computed)")
    print("\nDone. See README.md for the science behind every number.")
    print("For an individual 3D portrait of EVERY archive planet, run:")
    print("  python render_planets.py   (saves output/planets/*.jpg)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
upgrade.py — project ko dobara banaye bina upgrade karo (v3)
============================================================
Aage jab bhi NASA Exoplanet Archive me naye planets aayein ya purane
planets ke values badlein, poora project dobara banane ki zaroorat
nahi hai. Ye script:

1. Latest NASA archive download karti hai (astroquery, pscomppars —
   wahi tareeka jo exoplanets.py use karta hai) aur use
   data/nasa_exoplanets.csv me cache karti hai.
2. Purane cache se compare karke pehchanti hai:
   * NAYE planets  — archive me aaye, hamare paas nahi hain
   * BADLE hue planets — naam wahi, par mass / radius / period /
     distance / temperature / star values me se kuch badla hai
   * HATAYE hue planets — archive se gayab ho gaye (unke portraits
     disk par reh jate hain, index se hat jate hain)
3. SIRF naye + badle hue planets ki portraits dobara render karti
   hai (overwrite=True, sirf unke liye). Purani 6,469 portraits ko
   chheda nahi jata — wahi files, wahi bytes.
4. Index (output/planets_index.csv) dobara likhti hai — naye/badlay
   hue rows fresh, baaki rows jaise ke taise — aur contact sheets
   dobara banati hai.
5. exoplanets.py dobara chalakar archive_results.csv + plots refresh
   karti hai, aur report.py se PDF dobara banati hai.

Kuch bhi invent nahi hota: naye planets ke values archive se aate
hain, aur jo value archive me nahi hai wo blank rehti hai.

Run:
    python upgrade.py              (live download + upgrade)
    python upgrade.py --dry-run    (sirf batayega kya badlega, kuch
                                    nahi likhega — pehle ye chalakar
                                    dekh lena safe hai)
    python upgrade.py --offline    (cache se hi kaam chalao, test ke liye)
    python upgrade.py --workers 4  (parallel render, naye planets ke liye)
"""

import argparse
import sys
import time
from pathlib import Path

import pandas as pd

BASE = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE))

from exoplanets import analyse_archive, download_archive  # noqa: E402
import render_planets as rp  # noqa: E402

# Columns whose change means "planet badla hai — dobara render karo".
# Render ke inputs (radius, mass, temperature, star light) + index me
# dikhne wali poori information — koi bhi badle to portrait/index dono
# fresh hone chahiye.
COMPARE_COLUMNS = [
    "pl_bmasse", "pl_rade", "pl_orbper", "pl_orbsmax", "pl_eqt",
    "st_mass", "st_rad", "st_lum", "st_spectype", "st_teff",
    "sy_dist", "discoverymethod", "disc_year", "hostname",
]


def _missing(v):
    """NaN, None ya khaali string — teeno ka matlab hai 'archive me
    value nahi hai'."""
    if v is None:
        return True
    try:
        if pd.isna(v):
            return True
    except (TypeError, ValueError):
        pass
    return isinstance(v, str) and v.strip() == ""


def _same(a, b):
    """NaN-safe equality: dono missing hon to 'same' (dono me value
    nahi hai); numbers ko tolerance se compare karo (CSV round-trip
    me 0.04848 aur 0.048480000000000001 ek hi value hain); strings
    ko strip karke compare karo."""
    if _missing(a) and _missing(b):
        return True
    if _missing(a) or _missing(b):
        return False
    try:
        fa, fb = float(a), float(b)
        if fa == fb:
            return True
        return abs(fa - fb) <= 1e-9 * max(1.0, abs(fa), abs(fb))
    except (TypeError, ValueError):
        pass
    try:
        return str(a).strip() == str(b).strip()
    except (TypeError, ValueError):
        return a == b


def diff_archives(old_df, new_df):
    """Compare two archive DataFrames.

    Returns (new_names, changed, removed_names) where changed is a
    dict {pl_name: [columns that changed]}. Comparison is by planet
    name; a planet is 'changed' if ANY compare column differs."""
    old = old_df.set_index("pl_name")
    new = new_df.set_index("pl_name")
    old_names = set(old.index)
    new_names_set = set(new.index)
    added = sorted(new_names_set - old_names)
    removed = sorted(old_names - new_names_set)
    changed = {}
    for name in sorted(new_names_set & old_names):
        diffs = []
        for col in COMPARE_COLUMNS:
            if col not in old.columns or col not in new.columns:
                continue
            if not _same(old.at[name, col], new.at[name, col]):
                diffs.append(col)
        if diffs:
            changed[name] = diffs
    return added, changed, removed


def run_upgrade(offline=False, dry_run=False, workers=4):
    """Full upgrade. Returns (n_new, n_changed, n_removed)."""
    t0 = time.time()
    cache = BASE / "data" / "nasa_exoplanets.csv"
    old_df = None
    if cache.exists():
        old_df = pd.read_csv(cache)
        print(f"Purana cache: {len(old_df)} planets "
              f"({cache})")
    else:
        print("Koi purana cache nahi hai — pehli baar full download hoga.")

    new_df, source = download_archive(force_offline=offline)
    print(f"Naya archive ({source}): {len(new_df)} planets")

    if old_df is None:
        # No previous cache: everything is "new" — full render path.
        print("Pehli baar hai, isliye saare planets naye hain.")
        added, changed, removed = list(new_df["pl_name"]), {}, []
    else:
        added, changed, removed = diff_archives(old_df, new_df)

    print(f"\nNaye planets      : {len(added)}")
    if added:
        print("  " + ", ".join(added[:20])
              + (" ..." if len(added) > 20 else ""))
    print(f"Badle hue planets : {len(changed)}")
    for name in list(changed)[:20]:
        print(f"  {name}: {', '.join(changed[name])}")
    if len(changed) > 20:
        print(f"  ... aur {len(changed) - 20} aur")
    print(f"Hataye hue planets: {len(removed)}")
    if removed:
        print("  " + ", ".join(removed[:20])
              + (" ..." if len(removed) > 20 else ""))

    if dry_run:
        print("\n--dry-run: kuch bhi likha / render nahi kiya. "
              "Upgrade karne ke liye bina --dry-run ke chalao.")
        return len(added), len(changed), len(removed)

    if not added and not changed and not removed:
        print("\nSab kuch up to date hai — kuch karne ko nahi. "
              f"({time.time() - t0:.0f}s)")
        return 0, 0, 0

    # --- Re-render ONLY new + changed planets -------------------------
    arch = analyse_archive(new_df)
    todo = sorted(set(added) | set(changed))
    subset = arch[arch["pl_name"].isin(todo)].copy()
    print(f"\nSirf {len(subset)} planets dobara render ho rahe hain "
          f"(purani portraits ko chheda nahi jayega)...")
    sub_rows, _n_ok, _n_skip, dt = rp.render_all(
        subset, overwrite=True, workers=workers)
    print(f"  ... {len(sub_rows)} portraits fresh ({dt:.0f}s)")

    # --- Merge index: old rows stay, new/changed rows replace ---------
    import csv
    old_rows = []
    index_path = rp.INDEX_PATH
    if index_path.exists():
        with open(index_path, newline="") as f:
            old_rows = list(csv.DictReader(f))
    fresh = {r["pl_name"]: r for r in sub_rows}
    merged = []
    for r in old_rows:
        if r["pl_name"] in removed or r["pl_name"] in fresh:
            continue  # hataya gaya, ya fresh row se replace hoga
        merged.append(r)
    merged.extend(sub_rows)
    # Archive order me rakho (naye planets apni jagah par aayenge).
    order = {name: i for i, name in enumerate(new_df["pl_name"])}
    merged.sort(key=lambda r: order.get(r["pl_name"], len(order)))
    rp.write_index(merged)
    rp.make_contact_sheets(merged)
    if removed:
        print(f"Note: {len(removed)} hataye hue planets ki portraits "
              f"disk par reh gayi hain (output/planets/), sirf index "
              f"se hati hain — delete karni hon to haath se karo.")

    # --- Refresh computed results + plots + PDF ------------------------
    print("\narchive_results.csv + plots refresh ho rahe hain "
          "(exoplanets.py)...")
    import exoplanets
    _argv = sys.argv
    sys.argv = ["exoplanets.py", "--offline"] \
        if offline else ["exoplanets.py"]
    try:
        exoplanets.main()
    finally:
        sys.argv = _argv
    print("\nPDF dobara ban rahi hai (report.py)...")
    import report
    report.build()
    print(f"\nUpgrade poora! Naye: {len(added)}, badle: {len(changed)}, "
          f"hataye: {len(removed)}  (kul {time.time() - t0:.0f}s)")
    return len(added), len(changed), len(removed)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--dry-run", action="store_true",
                    help="sirf batayo kya badlega, kuch mat likho")
    ap.add_argument("--offline", action="store_true",
                    help="live download mat karo, cache use karo")
    ap.add_argument("--workers", type=int, default=4,
                    help="parallel render workers (default 4)")
    args = ap.parse_args()
    run_upgrade(offline=args.offline, dry_run=args.dry_run,
                workers=args.workers)


if __name__ == "__main__":
    main()

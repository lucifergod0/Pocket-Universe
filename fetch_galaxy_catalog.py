#!/usr/bin/env python3
"""fetch_galaxy_catalog.py — Bulk galaxy catalog for the Universal Cosmic Atlas.

Downloads a real all-sky galaxy catalog (GLADE) and builds the local
SQLite database the viewer serves as its bulk-galaxy layer.

Catalogs tried, in order:
  1. GLADE+  (~22.5 million galaxies, ~6 GB, elysium.elte.hu)
     — tried first; if that host is unreachable the script falls back.
  2. GLADE v2.4 (~3.26 million objects, ~2.97 million galaxies, 457 MB,
     glade.elte.hu) — the version shipped and tested with v4.1.

What is stored (data/glade/glade.db):
  Only objects flagged G (galaxy). Quasars (Q) are NOT stored — the
  viewer shows galaxies; quasars would need their own layer.
  Per galaxy: PGC number, all catalog names (GWGC / HyperLEDA / 2MASS /
  SDSS), RA/Dec (degrees), luminosity distance (Mpc + million light-years),
  redshift, B/J/K magnitudes, absolute B magnitude (catalogue value),
  redshift flag. Missing values stay NULL — the viewer shows "Unknown".

  Display name = first available of GWGC / HyperLEDA / 2MASS / SDSS name,
  else "PGC <number>" (or "GLADE <number>" when even the PGC number is
  missing — every galaxy has a name).

  Distance: d_L from the catalog when present; else computed from z
  with a flat Lambda-CDM integral (H0=70, Omega_m=0.3); else NULL
  (viewer puts it on the map edge shell, direction exact, depth labelled
  nominal — never invented).

  Tier (for progressive loading): tier 0 = 60,000 brightest, tier 1 =
  next 240,000, tier 2 = next 700,000, tier 3 = the rest (~2M).
  The viewer loads tier 0 first, more as you zoom in.

Usage (in the extracted exoplanet-project-v3 folder):
    python fetch_galaxy_catalog.py
Then restart the viewer (python viewer_all.py). Needs internet once;
needs ~600 MB free for the download + ~300 MB for the database.
Stdlib + numpy only. Progress is printed; safe to re-run (rebuilds).
"""

import math
import os
import sqlite3

import numpy as np
import sys
import time
import urllib.request

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data", "glade")
DB_PATH = os.path.join(DATA_DIR, "glade.db")
META_PATH = os.path.join(DATA_DIR, "meta.json")

SOURCES = [
    ("GLADE+", "https://elysium.elte.hu/GLADE+.txt", 40),
    ("GLADE v2.4", "https://glade.elte.hu/GLADE_2.4.txt", 22),
]

# Tiers by prominence rank (brightest first): cumulative cutoffs.
TIER_CUTS = [60000, 300000, 1000000]

# Flat Lambda-CDM (H0=70 km/s/Mpc, Omega_m=0.3, Omega_L=0.7) for the
# few objects that have z but no catalog distance.
_C = 299792.458  # km/s
_H0 = 70.0
_OM = 0.3
_OL = 0.7


def _ez(z):
    return math.sqrt(_OM * (1.0 + z) ** 3 + _OL)


def luminosity_distance_mpc(z):
    """Luminosity distance (Mpc) from redshift — Simpson integral."""
    if z is None or z <= 0:
        return None
    n = 200
    h = z / n
    s = _ez(0.0) + _ez(z)
    for i in range(1, n):
        s += (4.0 if i % 2 else 2.0) * _ez(i * h)
    dc = (_C / _H0) * (h / 3.0) * s  # comoving distance, Mpc
    return dc * (1.0 + z)


def _f(tok):
    if tok is None or tok == "null" or tok == "":
        return None
    try:
        return float(tok)
    except ValueError:
        return None


def _name(tok):
    if tok is None or tok == "null" or tok == "":
        return None
    return tok


def _download(url, dest):
    print("Downloading %s ..." % url, flush=True)
    req = urllib.request.Request(url, headers={"User-Agent": "CosmicAtlas/4.1"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        total = int(resp.headers.get("Content-Length") or 0)
        got = 0
        t0 = time.time()
        with open(dest, "wb") as fh:
            while True:
                chunk = resp.read(1024 * 1024)
                if not chunk:
                    break
                fh.write(chunk)
                got += len(chunk)
                if total and got % (50 * 1024 * 1024) < 1024 * 1024:
                    el = time.time() - t0
                    print("  %d / %d MB (%.0f MB/s)"
                          % (got // 1048576, total // 1048576,
                             got / 1048576 / max(el, 1e-9)), flush=True)
    print("Downloaded %d bytes." % got, flush=True)
    return got


def _probe(url):
    """True when the URL answers (HEAD)."""
    try:
        req = urllib.request.Request(url, method="HEAD",
                                     headers={"User-Agent": "CosmicAtlas/4.1"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.status == 200
    except Exception as exc:  # noqa: BLE001 - any failure = unreachable
        print("  probe failed (%s)" % exc, flush=True)
        return False


def parse_and_build(txt_path, ncols, source_name):
    """Parse a GLADE txt file and build glade.db. Returns stats dict."""
    print("Parsing %s (%d columns) ..." % (source_name, ncols), flush=True)
    rows = []  # (pgc, name, gwgc, leda, tmass, sdss, ra, dec, dist_mpc, z,
    #         b, j, k, b_abs, flag2, prominence)
    n_lines = n_q = n_c = 0
    t0 = time.time()
    with open(txt_path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            n_lines += 1
            if n_lines % 500000 == 0:
                print("  %d lines read, %d galaxies kept (%.0fs)"
                      % (n_lines, len(rows), time.time() - t0), flush=True)
            parts = line.split()
            if len(parts) != ncols:
                continue
            if ncols == 22:
                (pgc, gwgc, leda, tmass, sdss, flag, ra, dec, dl, _dle,
                 z, b, _be, b_abs, j, _je, h, _he, k, _ke, flag2,
                 _extra) = parts
                cat_no = pgc
            else:  # GLADE+ : 40 columns (col 1 = GLADE no, col 2 = PGC no)
                (cat_no, pgc, gwgc, leda, tmass, _wise, sdss, flag, ra,
                 dec, b, _be, _bf, b_abs, j, _je, h, _he, k, _ke, w1,
                 _w1e, w2, _w2e, _w1f, _bj, _bje, z, _zcmb, _zf, _ve,
                 _ze, dl, _dle, _df, _mstar, _mstar_e, _mstar_f, _mr,
                 _mr_e) = parts
            if flag != "G":
                if flag == "Q":
                    n_q += 1
                else:
                    n_c += 1
                continue
            try:
                pgc_i = int(pgc)
            except (TypeError, ValueError):
                pgc_i = None  # most GLADE rows have no PGC number — not a skip
            ra_f = _f(ra)
            dec_f = _f(dec)
            if ra_f is None or dec_f is None:
                continue
            dl_f = _f(dl)
            z_f = _f(z)
            if dl_f is None and z_f is not None:
                dl_f = luminosity_distance_mpc(z_f)
            b_f = _f(b)
            j_f = _f(j)
            k_f = _f(k)
            prom = b_f if b_f is not None else (
                j_f if j_f is not None else (
                    k_f if k_f is not None else 99.0))
            disp = (_name(gwgc) or _name(leda) or _name(tmass)
                    or _name(sdss)
                    or ("PGC %d" % pgc_i if pgc_i is not None
                        else ("GLADE %s" % cat_no if ncols == 40
                              else "GLADE %d" % n_lines)))
            try:
                flag2_i = int(flag2)
            except (TypeError, ValueError):
                flag2_i = 0
            rows.append((pgc_i, disp, _name(gwgc), _name(leda),
                         _name(tmass), _name(sdss), ra_f, dec_f, dl_f,
                         z_f, b_f, j_f, k_f, _f(b_abs), flag2_i, prom))
    print("Parsed %d lines: %d galaxies, %d quasars skipped, %d other "
          "skipped (%.0fs)." % (n_lines, len(rows), n_q, n_c,
                                time.time() - t0), flush=True)

    # Tier by prominence (brightest first).
    print("Assigning tiers ...", flush=True)
    order = sorted(range(len(rows)), key=lambda i: rows[i][15])
    tiers = [3] * len(rows)
    for rank, idx in enumerate(order):
        if rank < TIER_CUTS[0]:
            tiers[idx] = 0
        elif rank < TIER_CUTS[1]:
            tiers[idx] = 1
        elif rank < TIER_CUTS[2]:
            tiers[idx] = 2

    print("Building database %s ..." % DB_PATH, flush=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("PRAGMA journal_mode=OFF")
    cur.execute("PRAGMA synchronous=OFF")
    cur.execute("""CREATE TABLE galaxies(
        id INTEGER PRIMARY KEY,
        pgc INTEGER, name TEXT,
        name_gwgc TEXT, name_leda TEXT, name_2mass TEXT, name_sdss TEXT,
        ra REAL, dec REAL,
        dist_mpc REAL, dist_mly REAL, z REAL,
        b_mag REAL, j_mag REAL, k_mag REAL, b_abs REAL,
        flag2 INTEGER, tier INTEGER)""")
    t0 = time.time()
    batch = []
    for i, r in enumerate(rows):
        (pgc_i, disp, gwgc, leda, tmass, sdss, ra_f, dec_f, dl_f, z_f,
         b_f, j_f, k_f, b_abs_f, flag2_i, _prom) = r
        dist_mly = dl_f * 3.26156 if dl_f is not None else None
        batch.append((pgc_i, disp, gwgc, leda, tmass, sdss, ra_f, dec_f,
                      dl_f, dist_mly, z_f, b_f, j_f, k_f, b_abs_f,
                      flag2_i, tiers[i]))
        if len(batch) >= 50000:
            cur.executemany(
                "INSERT INTO galaxies(pgc,name,name_gwgc,name_leda,"
                "name_2mass,name_sdss,ra,dec,dist_mpc,dist_mly,z,b_mag,"
                "j_mag,k_mag,b_abs,flag2,tier) VALUES (?,?,?,?,?,?,?,?,?,"
                "?,?,?,?,?,?,?,?)", batch)
            batch = []
            print("  %d / %d inserted (%.0fs)"
                  % (i + 1, len(rows), time.time() - t0), flush=True)
    if batch:
        cur.executemany(
            "INSERT INTO galaxies(pgc,name,name_gwgc,name_leda,"
            "name_2mass,name_sdss,ra,dec,dist_mpc,dist_mly,z,b_mag,"
            "j_mag,k_mag,b_abs,flag2,tier) VALUES (?,?,?,?,?,?,?,?,?,"
            "?,?,?,?,?,?,?,?)", batch)
    con.commit()
    print("Creating indexes ...", flush=True)
    cur.execute("CREATE INDEX idx_tier_b ON galaxies(tier, b_mag)")
    cur.execute("CREATE INDEX idx_dec_ra ON galaxies(dec, ra)")
    cur.execute("CREATE INDEX idx_name ON galaxies(name)")
    cur.execute("CREATE INDEX idx_pgc ON galaxies(pgc)")
    con.commit()
    # Precomputed tier binaries — /api/sky inhe seedha serve karta hai
    # (DB query tier 3 par ~60 s leti thi; file read ~0.1 s).
    print("Writing precomputed sky tier binaries ...", flush=True)
    for tier in range(4):
        rows = cur.execute(
            "SELECT id, ra, dec, COALESCE(dist_mly, -1), "
            "COALESCE(b_mag, 99) FROM galaxies WHERE tier <= ? "
            "ORDER BY tier, b_mag", (tier,)).fetchall()
        n = len(rows)
        arr = np.array(rows, dtype=np.float64)
        data = np.empty((n, 4), dtype=np.float32)
        data[:, 0] = arr[:, 1]
        data[:, 1] = arr[:, 2]
        data[:, 2] = arr[:, 3]
        data[:, 3] = arr[:, 4]
        ids = arr[:, 0].astype(np.uint32)
        blob = np.uint32(n).tobytes() + data.tobytes() + ids.tobytes()
        with open(os.path.join(DATA_DIR, "sky_tier%d.bin" % tier),
                  "wb") as fh:
            fh.write(blob)
        print("  sky_tier%d.bin: %d galaxies, %d bytes"
              % (tier, n, len(blob)), flush=True)
    counts = {}
    for t in range(4):
        counts["tier%d" % t] = cur.execute(
            "SELECT COUNT(*) FROM galaxies WHERE tier=?", (t,)).fetchone()[0]
    counts["with_dist"] = cur.execute(
        "SELECT COUNT(*) FROM galaxies WHERE dist_mpc IS NOT NULL"
        ).fetchone()[0]
    counts["with_b"] = cur.execute(
        "SELECT COUNT(*) FROM galaxies WHERE b_mag IS NOT NULL").fetchone()[0]
    counts["total"] = cur.execute(
        "SELECT COUNT(*) FROM galaxies").fetchone()[0]
    con.close()
    import json
    meta = {"source": source_name, "galaxies": counts["total"],
            "tiers": {k: counts[k] for k in
                      ("tier0", "tier1", "tier2", "tier3")},
            "with_dist": counts["with_dist"],
            "with_b": counts["with_b"],
            "built": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}
    with open(META_PATH, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1)
    print("Done. %s" % meta, flush=True)
    return meta


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    txt_path = os.path.join(DATA_DIR, "catalog.txt")
    chosen = None
    for name, url, ncols in SOURCES:
        print("Probing %s ..." % name, flush=True)
        if _probe(url):
            chosen = (name, url, ncols)
            break
        print("  unreachable — trying next source.", flush=True)
    if chosen is None:
        print("ERROR: no catalog source reachable. Check internet and "
              "retry.", flush=True)
        return 1
    name, url, ncols = chosen
    print("Using %s." % name, flush=True)
    try:
        _download(url, txt_path)
    except Exception as exc:  # noqa: BLE001
        print("ERROR: download failed (%s)." % exc, flush=True)
        return 1
    parse_and_build(txt_path, ncols, name)
    print("Catalog ready. Restart the viewer:  python viewer_all.py",
          flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

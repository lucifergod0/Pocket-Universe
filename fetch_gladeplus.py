#!/usr/bin/env python3
"""fetch_gladeplus.py — GLADE+ (~22.5M galaxies) builder, streaming.

v4.2 Track A. GLADE+ source: https://elysium.elte.hu/GLADE+.txt
(~6 GB, 40 columns). Output: data/gladeplus/gladeplus.db + meta.json
+ sky_tier0-4.bin (same binary format as v4.1: uint32 count,
Float32[ra,dec,dist_mly,b] x n, Uint32 ids x n; cumulative tiers).

Why a separate script: fetch_galaxy_catalog.py keeps ALL parsed rows
in a Python list and sorts them in memory — for 22.5M rows that needs
many GB. This VM has ~385 MB RAM free, so everything here streams:
download in 1 MB chunks (resume with HTTP Range when the server
allows it), parse line-by-line, insert in 20k-row batches, assign
tiers with indexed SQL cutoffs (no in-memory sort), write tier bins
in 200k-row chunks from a DB cursor.

Tiers (cumulative, brightest first, by B mag else J else K else 99):
  tier 0 = 100,000 | tier 1 = 500,000 | tier 2 = 2,000,000
  tier 3 = 8,000,000 | tier 4 = rest (~22.5M).
Tier cutoffs are magnitude thresholds from the sorted prominence
distribution, so a tier can be a few rows over its nominal count when
many galaxies share the exact cutoff magnitude — meta.json reports
the EXACT counts, never the nominal ones.

Only flag "G" (galaxy) rows are stored; quasars ("Q") are skipped.
Missing values stay NULL — never invented. Distance: catalog d_L
when present, else flat Lambda-CDM (H0=70, Omega_m=0.3) from z,
else NULL.

Usage (in the extracted exoplanet-project-v3 folder):
    python fetch_gladeplus.py
Needs internet once; ~6 GB download + ~2-3 GB for the DB + ~450 MB
for the tier bins. Safe to re-run (rebuilds). Stdlib + numpy only.

NOTE (2026-12-05): elysium.elte.hu was UNREACHABLE from this VM —
HEAD/GET/Range all failed with RemoteDisconnected / empty reply after
~10.8 s (4 attempts); glade.elte.hu (GLADE v2.4) answered 200 in the
same session. The viewer therefore keeps serving GLADE v2.4 and
reports gladeplus as unavailable until this script succeeds somewhere
with working network (e.g. Lucifer's machine, where the site loads
in a browser).
"""

import hashlib
import json
import math
import os
import sqlite3
import sys
import time
import urllib.request

import numpy as np

BASE = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE, "data", "gladeplus")
DB_PATH = os.path.join(DATA_DIR, "gladeplus.db")
META_PATH = os.path.join(DATA_DIR, "meta.json")
TXT_PATH = os.path.join(DATA_DIR, "GLADE+.txt")

URL = "https://elysium.elte.hu/GLADE+.txt"
NCOLS = 40
BATCH = 20000
CHUNK = 200000

# Cumulative tier cutoffs (brightest-first rank).
TIER_CUTS = [100000, 500000, 2000000, 8000000]

_C = 299792.458
_H0 = 70.0
_OM = 0.3
_OL = 0.7


def _ez(z):
    return math.sqrt(_OM * (1.0 + z) ** 3 + _OL)


def luminosity_distance_mpc(z):
    if z is None or z <= 0:
        return None
    n = 200
    h = z / n
    s = _ez(0.0) + _ez(z)
    for i in range(1, n):
        s += (4.0 if i % 2 else 2.0) * _ez(i * h)
    dc = (_C / _H0) * (h / 3.0) * s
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


def _probe(url):
    try:
        req = urllib.request.Request(url, method="HEAD",
                                     headers={"User-Agent": "CosmicAtlas/4.2"})
        with urllib.request.urlopen(req, timeout=25) as resp:
            return resp.status == 200
    except Exception as exc:  # noqa: BLE001
        print("  probe failed (%s)" % exc, flush=True)
        return False


def _download(url, dest):
    """Streaming download with Range resume when the server allows it."""
    have = os.path.getsize(dest) if os.path.exists(dest) else 0
    headers = {"User-Agent": "CosmicAtlas/4.2"}
    if have:
        headers["Range"] = "bytes=%d-" % have
        print("Resuming download at %d bytes ..." % have, flush=True)
    else:
        print("Downloading %s ..." % url, flush=True)
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=60) as resp:
        if have and resp.status != 206:
            print("  server ignored Range — restarting from 0.", flush=True)
            have = 0
            mode = "wb"
        else:
            mode = "ab" if have else "wb"
        total = int(resp.headers.get("Content-Length") or 0) + have
        got = have
        t0 = time.time()
        with open(dest, mode) as fh:
            while True:
                chunk = resp.read(1024 * 1024)
                if not chunk:
                    break
                fh.write(chunk)
                got += len(chunk)
                if total and got % (100 * 1024 * 1024) < 1024 * 1024:
                    el = time.time() - t0
                    print("  %d / %d MB (%.1f MB/s)"
                          % (got // 1048576, total // 1048576,
                             (got - have) / 1048576 / max(el, 1e-9)),
                          flush=True)
    print("Downloaded %d bytes total." % got, flush=True)
    return got


def parse_and_build(txt_path):
    """Stream-parse GLADE+.txt into gladeplus.db. Returns stats dict."""
    print("Parsing %s (streaming, 20k-row batches) ..." % txt_path,
          flush=True)
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute("PRAGMA journal_mode=OFF")
    cur.execute("PRAGMA synchronous=OFF")
    cur.execute("PRAGMA cache_size=-20000")
    cur.execute("""CREATE TABLE galaxies(
        id INTEGER PRIMARY KEY,
        pgc INTEGER, name TEXT,
        name_gwgc TEXT, name_leda TEXT, name_2mass TEXT, name_sdss TEXT,
        ra REAL, dec REAL,
        dist_mpc REAL, dist_mly REAL, z REAL,
        b_mag REAL, j_mag REAL, k_mag REAL, b_abs REAL,
        flag2 INTEGER, tier INTEGER, prom REAL)""")
    con.commit()
    n_lines = n_g = n_q = n_c = n_bad = 0
    batch = []
    t0 = time.time()
    with open(txt_path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            n_lines += 1
            if n_lines % 1000000 == 0:
                print("  %d lines, %d galaxies kept (%.0fs)"
                      % (n_lines, n_g, time.time() - t0), flush=True)
            parts = line.split()
            if len(parts) != NCOLS:
                n_bad += 1
                continue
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
                pgc_i = None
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
                        else "GLADE %s" % cat_no))
            try:
                flag2_i = int(_zf)
            except (TypeError, ValueError):
                flag2_i = 0
            dist_mly = dl_f * 3.26156 if dl_f is not None else None
            batch.append((pgc_i, disp, _name(gwgc), _name(leda),
                          _name(tmass), _name(sdss), ra_f, dec_f, dl_f,
                          dist_mly, z_f, b_f, j_f, k_f, _f(b_abs),
                          flag2_i, 4, prom))
            n_g += 1
            if len(batch) >= BATCH:
                cur.executemany(
                    "INSERT INTO galaxies(pgc,name,name_gwgc,name_leda,"
                    "name_2mass,name_sdss,ra,dec,dist_mpc,dist_mly,z,"
                    "b_mag,j_mag,k_mag,b_abs,flag2,tier,prom) VALUES "
                    "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", batch)
                batch = []
    if batch:
        cur.executemany(
            "INSERT INTO galaxies(pgc,name,name_gwgc,name_leda,"
            "name_2mass,name_sdss,ra,dec,dist_mpc,dist_mly,z,"
            "b_mag,j_mag,k_mag,b_abs,flag2,tier,prom) VALUES "
            "(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)", batch)
    con.commit()
    print("Parsed %d lines: %d galaxies, %d quasars skipped, %d other "
          "skipped, %d bad lines (%.0fs)."
          % (n_lines, n_g, n_q, n_c, n_bad, time.time() - t0), flush=True)

    # Tier assignment via magnitude cutoffs (indexed; no in-memory sort).
    print("Assigning tiers (indexed cutoffs) ...", flush=True)
    cur.execute("CREATE INDEX idx_prom ON galaxies(prom)")
    con.commit()
    total = cur.execute("SELECT COUNT(*) FROM galaxies").fetchone()[0]
    cuts = []
    for cut in TIER_CUTS:
        if cut >= total:
            cuts.append(None)
            continue
        v = cur.execute(
            "SELECT prom FROM galaxies ORDER BY prom LIMIT 1 OFFSET ?",
            (cut - 1,)).fetchone()[0]
        cuts.append(v)
        print("  tier cutoff rank %d -> prom %.4f" % (cut, v), flush=True)
    lo = None
    for t, hi in enumerate(cuts):
        if hi is None:
            break
        if lo is None:
            cur.execute("UPDATE galaxies SET tier=? WHERE prom<=?",
                        (t, hi))
        else:
            cur.execute("UPDATE galaxies SET tier=? WHERE prom>? AND "
                        "prom<=?", (t, lo, hi))
        lo = hi
        con.commit()
        print("  tier %d done (%.0fs)" % (t, time.time() - t0), flush=True)
    # Remaining rows (incl. prom == 99 with no magnitude) stay tier 4.
    print("Creating indexes ...", flush=True)
    cur.execute("CREATE INDEX idx_tier_b ON galaxies(tier, b_mag)")
    cur.execute("CREATE INDEX idx_dec_ra ON galaxies(dec, ra)")
    cur.execute("CREATE INDEX idx_name ON galaxies(name)")
    cur.execute("CREATE INDEX idx_pgc ON galaxies(pgc)")
    cur.execute("CREATE INDEX idx_tier_prom ON galaxies(tier, prom)")
    con.commit()

    # Precomputed tier binaries, streamed from a cursor in chunks.
    print("Writing precomputed sky tier binaries ...", flush=True)
    tier_counts = {}
    for tier in range(5):
        n = cur.execute(
            "SELECT COUNT(*) FROM galaxies WHERE tier <= ?",
            (tier,)).fetchone()[0]
        tier_counts["tier%d" % tier] = cur.execute(
            "SELECT COUNT(*) FROM galaxies WHERE tier=?",
            (tier,)).fetchone()[0]
        path = os.path.join(DATA_DIR, "sky_tier%d.bin" % tier)
        with open(path, "wb") as fh:
            fh.write(np.uint32(n).tobytes())
            q = cur.execute(
                "SELECT id, ra, dec, COALESCE(dist_mly, -1), "
                "COALESCE(b_mag, 99) FROM galaxies WHERE tier <= ? "
                "ORDER BY tier, prom", (tier,))
            written = 0
            while True:
                rows = q.fetchmany(CHUNK)
                if not rows:
                    break
                arr = np.array(rows, dtype=np.float64)
                data = np.empty((len(rows), 4), dtype=np.float32)
                data[:, 0] = arr[:, 1]
                data[:, 1] = arr[:, 2]
                data[:, 2] = arr[:, 3]
                data[:, 3] = arr[:, 4]
                fh.write(data.tobytes())
                fh.write(arr[:, 0].astype(np.uint32).tobytes())
                written += len(rows)
            assert written == n, (tier, written, n)
        print("  sky_tier%d.bin: %d galaxies, %d bytes"
              % (tier, n, os.path.getsize(path)), flush=True)
    counts = {"total": total}
    counts.update(tier_counts)
    counts["with_dist"] = cur.execute(
        "SELECT COUNT(*) FROM galaxies WHERE dist_mpc IS NOT NULL"
        ).fetchone()[0]
    counts["with_b"] = cur.execute(
        "SELECT COUNT(*) FROM galaxies WHERE b_mag IS NOT NULL").fetchone()[0]
    con.close()
    meta = {"source": "GLADE+", "galaxies": counts["total"],
            "tiers": {k: counts[k] for k in
                      ("tier0", "tier1", "tier2", "tier3", "tier4")},
            "with_dist": counts["with_dist"],
            "with_b": counts["with_b"],
            "built": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}
    with open(META_PATH, "w", encoding="utf-8") as fh:
        json.dump(meta, fh, indent=1)
    print("Done. %s" % meta, flush=True)
    return meta


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    print("Probing GLADE+ ...", flush=True)
    if not _probe(URL):
        print("ERROR: GLADE+ unreachable — elysium.elte.hu did not "
              "answer. Check internet and retry; GLADE v2.4 fallback "
              "keeps working in the viewer.", flush=True)
        return 1
    try:
        _download(URL, TXT_PATH)
    except Exception as exc:  # noqa: BLE001
        print("ERROR: download failed (%s)." % exc, flush=True)
        return 1
    h = hashlib.md5()
    with open(TXT_PATH, "rb") as fh:
        for blk in iter(lambda: fh.read(4 * 1024 * 1024), b""):
            h.update(blk)
    print("GLADE+.txt MD5: %s (%d bytes)"
          % (h.hexdigest(), os.path.getsize(TXT_PATH)), flush=True)
    parse_and_build(TXT_PATH)
    print("GLADE+ catalog ready. Restart the viewer:  python viewer_all.py",
          flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())

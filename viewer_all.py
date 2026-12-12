#!/usr/bin/env python3
"""
viewer_all.py — saare 6,469 planets ko mouse se ghumakar dekhne ka viewer
=========================================================================
* v4.2 — EXPANSION (Track A + B + C, merged): (1) GLADE+ support +
  coordinate (cone) search; (2) 14 nebulae + DSS2 real images +
  schematic cosmic web; (3) orbital controls + 5 dwarf planets +
  scale toggle. Details neeche Track A/B/C notes me hain.
* v4.3 — SMALL BODIES (Track A + B + C + D, merged 2026-12-06): (1) Bulk
  asteroids — poora MPCORB catalog (~1.6M objects) Solar Systems view me
  points layer (tiers 100k/500k/1M/all, epoch 2026-06-09 snapshot);
  (2) Asteroid belt (2.2-3.2 AU, 14,13,916 objects) + Kuiper belt
  (30-50 AU, 6,193 objects) toggleable 3D structures; (3) Dwarf planets
  complete — Pluto + Ceres REAL USGS/Dawn mosaics, 9 candidates (Orcus,
  Quaoar, Gonggong, Sedna, Salacia, Varuna, Varda, Ixion, Chaos);
  (4) 13 famous/visited asteroids — 5 real global maps (Vesta, Eros,
  Itokawa, Ryugu, Bennu), 8 real photos detail panel me + procedural
  globe. Detail: /api/asteroid/<id> (DB id, 1-based), /api/asteroids,
  /api/asteroids_meta, /api/asteroid_search, /api/belts_meta, /api/belt/*,
  /realimg/*. Koi value invent nahi ki gayi — real data ya "(estimate)".
  3D render is VM par test nahi ho sakta — user ko apni machine par
  check karna hai.
* v4.2 Track A (GLADE+ / coordinate search — is file me): (1) GLADE+ (~22.5M galaxies,
  data/gladeplus/gladeplus.db + sky_tier0-4.bin) jab maujood ho to
  /api/sky, /api/galaxy_search, /api/sky_box, /api/galaxy/<id> me
  ?catalog=gladeplus se serve hota hai; na ho to GLADE v2.4 fallback
  jaise ka waisa chalta hai. (2) /api/sky_meta dono catalogs ki
  availability sach-sach batata hai. (3) Naya /api/sky_cone endpoint
  (RA/Dec/radius + distance/redshift filter, RA wrap handled) aur
  Galaxy Map panel me coordinate search row (RA/Dec/radius + distance
  filter, "📍 Jaao" button). GLADE+ is VM se reachable nahi tha
  (elysium.elte.hu: RemoteDisconnected / empty reply, ~10.8 s, 4
  attempts, 2026-12-05) — isliye koi GLADE+ data is build me nahi hai;
  fetch_gladeplus.py (streaming, low-memory) usey baad me banane ke
  liye hai. Koi galaxy row invent nahi ki gayi.
* v4.3 Track A — BULK ASTEROIDS (MPCORB, Solar System view): poora Minor
  Planet Center catalog (~1,597,395 objects, data/asteroids/asteroids.db
  + sky_tier0-3.bin, build_asteroids.py se bana) Solar Systems view me
  points layer ki tarah — GLADE bulk pattern jaisa hi (cumulative tiers,
  brightest-first by H: 100k / 500k / 1M / all; "☄️ Load more asteroids"
  button). Positions heliocentric ecliptic AU hain, epoch 2026-06-09
  (JD 2461200.5, packed K2669) ka snapshot — orbits aage badhti rehti
  hain. JS me wahi log-compression lagti hai jo showSystem() planets par
  lagata hai (enhanced: 4.0 + 7.0*(log10(r)-logMin)/logSpan; physical:
  2.5 + 8.5*r/aMax; Sun system ke Mercury–Eris range se). Endpoints:
  /api/asteroids_meta, /api/asteroids?tier=N (binary, GLADE format),
  /api/asteroid/<id>, /api/asteroid_search. Diameter sirf 24 famous
  asteroids ka real hai (JPL SBDB); baaki NULL — viewer H se estimate
  dikhata hai (albedo 0.14, "(estimate)" label ke saath). disc_year
  arc-start (pehli observation) hai, formal discovery year nahi —
  MPCORB me discoverer hota hi nahi. (134340) Pluto MPCORB me hai
  (packed "D4340", a=39.34 AU) — dwarf-planet layer se alag, catalog
  row ke roop me.
* v4.3 Track B (Asteroid belt + Kuiper belt — is file me): Solar Systems
  view (sirf Sun) me MPCORB se real belt membership — main belt 2.2-3.2 AU
  (14,13,916 objects), Kuiper belt 30-50 AU (6,193 objects); points = har
  object ki asli heliocentric ecliptic position uske apne epoch par
  (dominant epoch 2026-06-09.0 TT, K2669). Data: data/asteroids/
  belt_main.bin, belt_kuiper.bin (uint32 count + Float32[x,y,z,H] +
  Uint32 rec_idx, 0-based) + belts_meta.json — build_belts.py se bane
  hain. Naye endpoints: /api/belts_meta, /api/belt/main, /api/belt/kuiper.
  Detail ke liye Track A ka /api/asteroid/<id> use hota hai (DB id =
  rec_idx + 1, 1-based). Band = radial range ka schematic visualization
  (labelled); points epoch ki snapshot hain, orbit nahi karte. Koi point
  invent nahi kiya gaya.
Usage (project folder me, PowerShell ya terminal me):

    python viewer_all.py

Phir browser (Brave/Chrome) me kholo:

    http://127.0.0.1:8000

Kya karta hai:
* output/planets_index.csv se saare planets ki list deta hai (search karo,
  kisi bhi planet par click karo).
* Kisi planet ko chunte hi uski equirectangular texture ON-DEMAND banata
  hai — wahi procedural texture jo render_planets.py ne portrait ke liye
  banayi thi (planet ke NAAM se seed, isliye look portrait jaisa hi
  rehta hai) — aur use Three.js ke globe par lapet kar dikhata hai.
  Mouse se pakad kar ghumao, scroll se zoom karo.
* Earth ke liye asli NASA Blue Marble photo use hoti hai
  (interactive/textures/earth.jpg), artist's impression nahi.
* v3 — FULL PLANET INFORMATION: info panel me us planet ki poori
  jaankari dikhti hai — mass, radius, orbital period, semi-major axis,
  Earth se doori (parsec aur light-years dono), discovery year aur
  method, host star ka naam, aur star ka mass, radius, luminosity,
  spectral type aur temperature. Jo value archive me nahi hai, wahan
  "—" dikhta hai — kuch bhi invent nahi kiya jata.
* v3 — STAR SIMULATION: planet ke saath uska host star bhi scene me
  ek chamakta hua 3D gola ban kar dikhta hai — uska size star ke asli
  radius se (log scale, taaki bade stars scene ko nigal na jayein) aur
  uska rang star ke asli temperature / spectral type se (laal dwarf =
  chhota gehra laal, Sun jaisa = peela-safed, garam neela star = bada
  neela-safed). STAR HAMESHA PLANET SE BADA DIKHTA HAI: size star aur
  planet ke asli radius ratio se banta hai (Suraj Dharti se 109 guna
  bada hai) — chhota se chhota laal dwarf bhi planet se ~1.7 guna bada
  dikhta hai, Suraj ~2.8 guna. Star planet se door bhi rakha gaya hai
  (planet edge + saaf gap), pehle jaisa chipka hua nahi. Star ke
  neeche uski jaankari bhi dikhti hai, aur ek button se star ko
  dikhaya/chhupaya ja sakta hai. NOTE: star ki doori aur size scene me
  scale par NAHI hain — dono ko sirf dikhane ke liye compress kiya
  gaya hai; asal me star planet se lakhon guna door aur sau guna bada
  hota hai.

* v3.1 — SOLAR SYSTEMS (alag section, planet view ko chhede bina):
  panel ke upar "Solar Systems" button se ek alag view khulta hai —
  usme NASA archive ke SAARE host stars hain (4,865 systems: 1,073
  multi-planet + 3,792 single-planet) AUR hamara apna Solar System
  (Sun + 8 planets, real data). Har system me star beech me bada
  chamakta gola hai, planets apni asli orbital period ke relative
  speed se uske around parikrama karte hain, orbit rings dikhte hain,
  planet sizes unke asli radius se hain. Kisi bhi planet par CLICK
  karo to uski poori detail panel me aa jati hai — bina click ke koi
  detail nahi dikhti. Saturn ke rings bhi hain. Hamare Solar System
  ke 8 planets ke textures REAL NASA PHOTOS hain (data/real_textures/:
  MESSENGER, Magellan/Venera, Viking/MRO, Juno/Cassini, Voyager 2,
  LRO, Blue Marble) — Earth aur baaki 7 sab real photo, koi procedural
  art nahi. Masters 4096x2048 hain (Uranus/Neptune 2048x1024 — unka
  4K source hi nahi hai).
* v3.1 — 4K TEXTURES: single-planet globe ab 4096x2048 (4K) texture
  load karta hai (/texture4k/), disk par cache hoti hai
  (interactive/textures/4k/) — pehli baar ek planet ~10 second leta
  hai, uske baad instant. System view ke chhote gole 1024x512
  texture use karte hain (screen par chhote dikhte hain, 4K waste
  hota). Dono hi wahi seeded texture functions hain, isliye look
  portraits jaisa hi hai — bas zyada sharp.
* v3.2 — SATELLITE SYSTEM VIEW + MOON TEXTURES: Solar Systems view
  me planet par click karne se detail panel me uski 4K 3D photo aati
  hai — us photo par tap karo to usi PARTICULAR planet ka apna
  satellite system khulta hai (beech me planet bada, uske saare
  chaand uske around; "← Wapas Solar System" se wapas). Har chaand
  ki apni accurate texture hai (/moontexture/ endpoint): 21 bade
  chaand real NASA mission mosaics (4K, data/moon_textures/), baaki
  ~409 apne asli type ke archetype (seeded, cratered, 4K). Solar
  Systems view me orbits badi hain (4.0–11.0) taaki Jupiter/Saturn
  ke chaand guzarte waqt dusre planets se na takrayein; planet aur
  moon ka size bilkul same hai (koi enlargement nahi).
* v3.3 — CLICK FIXES + MOON SLOWDOWN + PHOTO-REAL FINISH: (1) Star
  aur satellite par click ab pakka kaam karta hai — glow sprites
  (jo Systems view me star ke around chamakte hain) ab click ko
  kabhi intercept nahi karte (unki raycast band hai); click ke
  saare element IDs verify kiye gaye (55/55 maujood). Agar phir bhi
  click par data na aaye to samjho purani viewer_all.py chal rahi
  hai — ye file v4.2 hai, isey replace karna zaroori hai.
  (2) Har chaand ke around ek invisible bada click-target (hit
  sphere) hai — Systems view aur satellite view dono me — taaki
  1-2 pixel ke chaand par click aasani se lage; VISIBLE moon size
  bilkul same hai. (3) Tez chaand ab slow: koi bhi chaand 60 second
  se tez ek parikrama nahi karta (speed cap 0.10 rad/s; relative
  speed sahi hai — chhota period = tez, par sab cap ke andar).
  Earth ke Moon ki speed planet view me same hai (0.25 rad/s).
  (4) Exoplanet textures ka photo-real finish: viewer textures
  (main globe + 4K detail) me fine grain, soft mottling, gehre
  cloud shadows, aur globe par limb darkening (kinare halke
  andhere, jaise asli photo me). Portraits dobara render nahi
  hue; solar planets ab bhi real NASA photos hain.
* v3.4 — CURSOR ZOOM + DOUBLE-CLICK FOCUS: scroll-zoom ab mouse jis
  cheez par hai usi ki taraf hota hai (pehle hamesha scene ke CENTER
  (0,0,0) ki taraf hota tha, kyunki OrbitControls ka target hamesha
  (0,0,0) tha — is Three.js version me zoomToCursor hai hi nahi,
  isliye cursor-zoom haath se bana hai: window capture wheel handler
  OrbitControls ke wheel se pehle chalta hai, wahi 0.95^zoomSpeed
  factor). [v3.5 me badla: khaali jagah par scroll ab target hilata
  hi nahi, aur scroll kabhi focus lock nahi karta — upar v3.5 dekho.]
  Double-click kisi bhi
  chaand / planet / star par: target us par lock ho jata hai (chaand
  ghoomta rahe to bhi target har frame uske peeche chalta hai);
  chaand par focus ho to minDistance 0.08 (paas ja sakte ho), warna
  1.7. Drag karo ya khaali jagah par click karo to focus khatam,
  wapas center. Planet view, Solar Systems view aur satellite view —
  teeno me kaam karta hai. Click-for-detail, autoRotate, mini globe
  aur v3.3 ke hit spheres / moon speed cap jaise ke waise hain.
* v3.4 — STAR DATA UPAR: star par click karne par uska data (type,
  temperature, radius, mass, luminosity) pehle 10-11 khaali planet
  rows ("—") ke NEECHE dab jata tha, isliye dikhta hi nahi tha. Ab
  star par click ho to dono panels me planet wali rows chhup jati
  hain aur star ka data turant upar dikhta hai; planet ya chaand par
  click ho to rows wapas aa jati hain.
* v3.5 — STABLE ZOOM (v3.4 ka zoom idhar-udhar hilta tha, isliye):
  scroll-zoom ab kabhi focus lock nahi karta — har scroll sirf ek
  baar target ko mouse ke neeche wale point ki taraf shift karta hai
  aur usi waqt dolly karta hai, uske baad target bilkul ruk jata hai
  (animate me koi targetGoal lerp nahi). Khaali jagah par scroll karo
  to target hilta hi nahi — sirf current target ki taraf dolly hota
  hai (plane-fallback hata diya). Focus lock SIRF double-click par:
  lock hote hi camera ka autoRotate ruk jata hai taaki view chaand
  par steady rahe; focus khatam hote hi (drag, khaali click, view
  change) autoRotate wapas aa jata hai. Lock hone par scroll dobara
  pick nahi karta — wahi locked chaand follow hota hai.
* v3.6 — HAR CHAAND ALAG DIKHEGA: pehle ek hi type (jaise
  rock_dark) ke saare chaand ek hi texture share karte the — seed
  sirf archetype key se banta tha, isliye Himalia ho ya Carme,
  craters bhi same jagah par the. Ab archetype texture har chaand
  ke APNE NAAM se seed hoti hai — rang aur type wahi rahega (dark
  D-type rock, jo asal me sahi hai), par mottling aur craters har
  chaand ke alag honge. 21 real-photo wale chaand jaise ke waise
  hain (unka seed badla nahi). Disk cache ab per-moon hai
  (archetype_<key>_<size>_<name-hash>.jpg), isliye pehli baar ek
  system kholne par textures banne me thoda time lagega, uske
  baad instant.
* v3.7 — REAL SUN + POORI STAR DETAIL: (1) Suraj ab plain rang ka
  gola nahi — uski REAL photo texture hai (data/real_textures/
  sun.jpg, NASA SDO-based equirectangular, 4K 4096x2048, Solar
  System Scope se) — planet view ka star, Solar Systems view ka
  central star, aur detail panel ka mini-globe, teeno me. Baaki
  host stars ki koi real photo exist hi nahi karti, isliye wo
  apne rang ke chamakte gole hi rehte hain — kuch fake nahi.
  (2) Star ki poori detail: age, metallicity [Fe/H], density,
  rotation period, spin (v sin i), V aur K magnitude, absolute
  magnitude, system me planets ki ginti, habitable-zone range
  (estimate), main-sequence lifetime (estimate), aur star ki
  doori — sab dono panels me. Archive se aaye fields (st_age,
  st_met, st_logg, st_vsin, st_rotp, st_dens, sy_vmag, sy_kmag) NASA
  Exoplanet Archive pscomppars se liye gaye hain; jo value
  archive me nahi hai wahan "—" hai, kuch invent nahi kiya.
  Suraj ke liye uske real values hardcoded hain (age 4.6 Gyr,
  [Fe/H] 0.0, density 1.41, rotation 25.4 d, V mag -26.74,
  absolute mag 4.83, 8 planets).
* v3.8 — HAR STAR KI SURFACE + TYPE-MATCHED ANIMATION: (1) Har host
  star ko apni SURFACE TEXTURE mili — Suraj ki REAL SDO photo
  (v3.7 wali, unchanged); baaki stars ki unke spectral type ki
  procedural texture (O/B fierce bright blue-white granulation, A
  crisp white, F yellow-white, G Suraj jaisi warm orange-yellow, K
  orange bade granules + dark spots, M deep red dark spots) — ye
  ARTIST'S IMPRESSIONS hain, real photos nahi (kisi telescope ne
  kisi aur star ki surface aise photograph nahi ki); class real
  spectral type se, na ho to temperature se, type kabhi invent nahi
  hota. Texture ek baar banke disk par cache hoti hai (per class),
  isliye pehli baar ke baad instant. Planet view, Solar Systems
  central star, aur detail-panel mini-globe — teeno me. (2) Animation
  bhi har star ke type ke hisaab se: O/B tez fierce (speed 2.2,
  strong glow), A bright white, F moderate, G Sun-like warm, K slow
  calm, M slow gentle red pulse, dim glow — rotation (granulation
  Suraj ki photo par dikhta hai) + pulsing glow/corona + smooth
  sine-noise emissive flicker, kabhi strobe nahi. "Star chhupao"
  star + glow dono chhupata hai.
* v3.9 — ANIMATION AB SAAF DIKHEGA (v3.8 ka fix): v3.8 ki animation
  itni halki thi (rotation 0.025 rad/s = ek chakkar ~4 minute, glow
  ±3%, flicker ±3-9%) ki plain gole par kuch dikhta hi nahi tha —
  Lucifer ne sahi kaha, "kuch animation nahi dikh raha". Ab: (1)
  rotation 0.21-0.30 rad/s — ek chakkar ~20-30 s, saaf dikhne layak;
  (2) star surface textures ka contrast badhaya (granulation amp
  0.28-0.34) + har class par chamkile active patches, taaki ghoomna
  aankh se dikhe (texture cache filename _v39 hai, taaki v3.8 wala
  halka cache dobara serve na ho); (3) glow pulse ±15-20% size aur
  opacity — star saaf "saans" leta dikhega; (4) flicker ±12-18%
  brightness, type-matched (O/B tez-strong, M dheere-halka). Sab
  smooth sine-noise, kabhi strobe nahi. Teeno jagah — planet view,
  Solar Systems central star, aur detail-panel mini-globe (portrait
  wali 3D photo — usme ab glow sprite bhi hai, sirf flicker nahi).
  Har host star par, har type par — koi star static ball nahi.
  Suraj ki real SDO photo unchanged; baaki stars artist's
  impressions hi hain.
* v3.11 — STAR KA NAAM DO BAAR NAHI: star par click karne par uska
  naam left panel (pname) aur right detail panel (dname) dono me
  do-do baar dikhta tha — fillStarOnly/fillDetailStarOnly main
  heading me '⭐ Sun' likhte the aur fillStarBlock/fillDetailStarBlock
  sub-heading (sname/dsname) me bhi wahi '⭐ Sun'. Ab star click par
  sub-heading chhupa di jati hai (text khaali + display none), naam
  sirf ek baar dikhta hai. Planet par wapas click karne par sub-heading
  wapas aa jati hai (fillStarBlock/fillDetailStarBlock display restore
  karte hain), kyunki wahan planet ka naam aur uske star ka naam do
  alag naam hain aur dono dikhne chahiye. Header badge ab v3.11.
* v3.11 — STAR ANIMATION AB SLOW MACHINE PAR BHI DIKHEGA: v3.10
  Lucifer ki machine par tha (badge v3.10 confirm) phir bhi star
  bilkul static lagta tha, dono views me, Suraj ki real photo par
  bhi. Rendered-frame test se asli wajah mili: star ki rotation
  `dt` se chalti thi aur dt 0.1s par clamp hota hai — slow render
  par (SwiftShader / purana GPU / 430 moons wala bhaari scene)
  rotation 10-30x dheere ho jati thi (1 fps par ek chakkar ~4 min,
  0.3 fps par ~14 min) — aankh se static hi lagta hai. Glow/flicker
  pehle se wall-clock se the, isliye wo hilte the, par soft glow ka
  badalna disc par padhna mushkil tha. Ab: (1) star rotation
  WALL-CLOCK se chalti hai (starDt = asli beeta waqt, max 1s cap) —
  fps kuch bhi ho, rotation hamesha poori speed se; (2) rotation
  tez — ek chakkar ~13-18 s (pehle ~20-30 s); (3) glow pulse bada
  (±21-28% size, ±17-25% opacity) aur flicker saaf (±16-22%).
  Sun ki real SDO photo ko chheda nahi — sirf animation ka hisaab
  badla hai. Planet view, Solar Systems view aur detail-panel
  mini-globe — teeno me.
* v3.10 — SURFACE AB SAAF DIKHEGA (v3.9 ka fix): v3.9 file Lucifer
  ki machine par thi (header me v3.9 confirm) aur animate loop bhi
  wired tha, phir bhi star ki satah par koi animation dikhta hi
  nahi tha. Wajah measure ki: per-type star textures bahut soft
  thi — /texture/__star_G__ ka pixel std sirf ~8-25, isliye chhote
  gole par soft dhabbon ka ghoomna aankh se pakda hi nahi jata tha;
  upar se bada additive glow satah ko aur dho deta tha. Ab: (1)
  star textures me bade, tez, asymmetric features — dark spots
  gehri (depth 0.45-0.70) umbra core ke saath, bright flare patches
  ADDITIVE safed ki taraf (strength 0.60-0.85), masks aadhi
  resolution par (kinare tez); (2) glow halka kam — sprite base
  opacity 0.85 -> 0.70 aur glowBase ~0.10 kam, taaki satah padhi
  ja sake (pulse ±15-20% aur speeds wahi hain); (3) header me
  VISIBLE "v3.10" badge — browser me hi dikhega kaunsi version
  chal rahi hai, taaki stale server kabhi doubt me na rahe.
  Texture cache filename _v310 hai. Suraj ki real SDO photo
  unchanged; baaki stars artist's impressions hi hain.

* v4.0 — UNIVERSAL COSMIC ATLAS (Phase 1): Galaxy Map + Universe Map —
  panel ke upar do naye buttons. Galaxy Map: 46 real galaxies (NED +
  NASA Archive se verified RA/Dec, distance, redshift, type, magnitude)
  — har galaxy ki apni procedural 3D disk (type ke hisaab se: spiral,
  barred, elliptical, lenticular, irregular, dwarf, ring, interacting;
  ye visualizations hain, real photos nahi). Universe Map: hierarchical
  zoom — Observable universe → 9 superclusters → 10 clusters + 16 groups
  → galaxies → solar systems (Milky Way ke andar Sun + 60 sabse paas ke
  exoplanet host stars, real positions). Click-for-details ONLY (hover
  par kuch nahi). Search galaxies/clusters/superclusters (M31 = Andromeda
  jaise aliases). Breadcrumb + scale indicator. Galaxy textures 1024
  (map) / 4096 (detail panel, 4K). Star animation block (v3.11) ko chheda
  nahi gaya. Data: NED via astroquery, NASA Exoplanet Archive;
  gala evaluate kiya — Phase 1 me orbit integration nahi hai, isliye
  zaroorat nahi padi. "Unknown" jahan value nahi hai — kuch invent nahi.
* v4.1 — COSMIC ATLAS, GALAXY QUALITY + BULK CATALOG: (1) Saari 46
  galaxies ki textures dobara bani — A1 / 4K quality, TYPE ke hisaab
  se (spiral/barred = Milky Way reference image jaisi neele arms +
  peela core/bar + laal HII patches; elliptical = smooth golden;
  lenticular = disk + bulge bina arms ke; irregular = scattered;
  dwarf = chhoti faint; ring = ring shape; interacting = distorted).
  Milky Way special-case: pitch 20 deg, peela bar/bulge, 140 HII
  dots. Cache _v41 — purana _v40 cache kabhi nahi jeet sakta.
  (2) BULK CATALOG: GLADE v2.4 se 2,966,448 galaxies
  (fetch_galaxy_catalog.py se bana data/glade/glade.db) Galaxy Map
  me points ke roop me — progressive tiers (60k / 300k / 1M / saari),
  server-side search/filter, click par full detail ("Unknown" jahan
  value nahi hai). Har galaxy ka naam (nahi to official catalog ID),
  position real RA/Dec + distance se (koi random placement nahi);
  no-distance galaxies map edge par grey points (nominal depth,
  labelled). Star animation block (v3.11) ko chheda nahi gaya.
* v4.2 Track B — GALAXY DETAIL (nebulae, real imagery, cosmic web):
  (1) 14 famous nebulae (Orion, Carina, Eagle, Lagoon, Trifid,
  Rosette, Tarantula, Crab, Ring, Dumbbell, Helix, Horsehead, Omega,
  North America) — real RA/Dec + distance (SIMBAD / Wikipedia se
  verified, CHANGES.md me source ke saath), Galaxy Map me clickable
  glowing markers (galaxies se alag), detail panel me real data +
  procedural texture jo saaf "visualization — artist's impression,
  not a real photo" likhi hai; show/hide toggle. (2) Real image:
  detail panel me DSS2 (Digitized Sky Survey, STScI) cutout — SDSS
  SkyServer is VM se reachable nahi tha (curl rc 52), isliye DSS hi
  use hua; load na ho to panel saaf likhta hai ki real image
  unavailable hai — procedural ko kabhi real photo nahi kaha jata.
  (3) Cosmic web layer — toggleable, default off: filaments sirf
  v4.0 COSMOS ke KNOWN supercluster/cluster positions se (nearest-
  neighbour + member-cluster links, code se derived) aur void bubbles
  unke beech ke gaps me; on-screen aur code me "Cosmic web —
  SCHEMATIC visualization from known cluster positions, NOT measured
  filament structure" label.
* v4.2 Track C — STELLAR ATLAS (orbital controls + dwarf planets):
  Solar Systems view me orbit controls — play/pause (purana orbitBtn),
  speed slider (0.1x–50x, default 1x; planets + moons dono par lagta
  hai) aur simulation timeline (epoch 2026-01-01; 1x par 10 sim-din
  per real second — display convention hai, planet angles schematic
  hain, ephemeris positions nahi). Scale toggle: enhanced (default,
  log-compressed orbits, pehle jaisa) vs physical (linear AU — inner
  planets chhote aur paas dikhte hain); dono modes me sysInfo me
  honest scale note. 5 dwarf planets (Ceres, Pluto, Haumea, Makemake,
  Eris) real data ke saath Solar System me — textures PROCEDURAL
  visualization hain (artist's impression, real photo nahi; Pluto/
  Ceres ke USGS equirectangular mosaics exist karte hain par is
  single-file viewer me bundle nahi hain). Star animation block
  (v3.11) ko chheda nahi gaya — byte-identical hai.
* v4.3 Track C — DWARF PLANETS, COMPLETE: Pluto + Ceres ab REAL PHOTO
  textures hain (data/real_textures/pluto.jpg + ceres.jpg — USGS
  Astrogeology global mosaics, New Horizons 300 m + Dawn 140 m,
  panchromatic/grayscale, 4096x2048 JPG; Pluto ka south polar region
  (~-35° se neeche) flyby ke waqt andhere me tha — koi image nahi hai,
  isliye woh hissa imaged mean tone se bhara gaya hai, aur yeh baat
  detail panel me saaf likhi hai). 9 dwarf-planet CANDIDATES bhi
  jud gaye (Orcus, Quaoar, Gonggong, Sedna, Salacia, Varuna, Varda,
  Ixion, Chaos) — real data (Wikipedia/JPL SBDB se verified; mass
  unknown jahan moon nahi hai), textures PROCEDURAL visualization
  (artist's impression, real photo nahi). Star animation block
  (v3.11) ko chheda nahi gaya — byte-identical hai.
Note: output/planets/*.jpg khud PORTRAIT hain (gole ki photo, taare wali
background ke saath) — unhe seedha globe par lapeta nahi ja sakta,
isliye texture yahan dobara banayi jati hai. Ek texture banne me
~0.1 second lagta hai, aur ek baar bani to memory me cache ho jati hai.
"""
import csv
import io
import json
import math
import struct
import sqlite3
import threading
import zlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

BASE = Path(__file__).resolve().parent
INDEX_PATH = BASE / "output" / "planets_index.csv"
EARTH_JPG = BASE / "interactive" / "textures" / "earth.jpg"
VENDOR = BASE / "interactive" / "vendor"

import render_planets as rp  # noqa: E402  (same texture functions as portraits)

# ---------------------------------------------------------------- index ---
with open(INDEX_PATH, newline="", encoding="utf-8-sig", errors="replace") as fh:
    ROWS = [r for r in csv.DictReader(fh) if r.get("file")]
BY_FILE = {r["file"]: r for r in ROWS}


def _st_lum_of(row):
    """Star luminosity (log10 L/L_sun) from the index row, or None."""
    v = row.get("st_lum", "")
    if v in ("", None):
        return None
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


# Planets per host star (index rows se gina — 4 skipped planets isme
# nahi hain, isliye ye "viewer me dikhaye jaane wale" planets ki ginti hai).
_HOST_COUNTS = {}
for _r in ROWS:
    _h = _r.get("hostname", "")
    if _h:
        _HOST_COUNTS[_h] = _HOST_COUNTS.get(_h, 0) + 1


def _sig3(x):
    """3 significant figures (e.g. 1234 -> '1.23e+03' nahi, '1230')."""
    if x is None:
        return ""
    try:
        x = float(x)
    except (TypeError, ValueError):
        return ""
    if x == 0:
        return "0"
    return f"{x:.3g}"


def _lum_lin(st):
    """Linear luminosity L/L_sun from the log10 value, or ''."""
    if st is None:
        return ""
    return _sig3(10 ** st)


def _hz_range(st):
    """Conservative habitable-zone range (AU) from luminosity — ESTIMATE
    (Kopparapu runaway-greenhouse / max-greenhouse limits, S_eff 1.11 /
    0.36; Suraj ke liye 0.95–1.67 AU deta hai, jo standard value hai)."""
    if st is None:
        return ""
    lum = 10 ** st
    inner = math.sqrt(lum / 1.11)
    outer = math.sqrt(lum / 0.36)
    return f"{inner:.2f}–{outer:.2f} AU (estimate)"


def _star_lifetime(mass_s):
    """Main-sequence lifetime ESTIMATE: t ~ 10 Gyr * (M/M_sun)^-2.5."""
    try:
        m = float(mass_s)
    except (TypeError, ValueError):
        return ""
    if m <= 0:
        return ""
    return f"{10 * m ** -2.5:.1f} Gyr (estimate)"


def _absmag(row):
    """Absolute V magnitude, apparent V (sy_vmag) + distance se."""
    try:
        m = float(row.get("st_vmag", ""))
        d = float(row.get("dist_pc", ""))
    except (TypeError, ValueError):
        return ""
    if d <= 0:
        return ""
    return f"{m - 5 * math.log10(d) + 5:.2f}"


def _star_dist(row):
    d = row.get("dist_pc", "")
    ly = row.get("dist_ly", "")
    if d in ("", None):
        return ""
    return f"{d} pc ({ly} light-years)"


def _planet_entry(r):
    st = _st_lum_of(r)
    try:
        kind = rp.classify_planet(float(r["radius_used"]),
                                  float(r["teq_used"]), None)[0]
    except (TypeError, ValueError):
        kind = None  # skipped planet — no radius/temperature at all
    # v3: full planet + host-star information, straight from the index
    # (which copied it from the NASA archive). '' stays '' — the
    # browser shows '—' for it; nothing is invented here.
    return {"name": r["pl_name"], "file": r["file"], "type": r["type"],
            "radius": r["radius_used"], "teq": r["teq_used"],
            "st_lum": ("" if st is None else round(st, 3)),
            # atmosphere-glow colour for the 3D globe: blue for Sun-like
            # starlight, warm rust for red-dwarf worlds (and per-planet
            # reference colours for the famous ones); lava worlds always
            # glow warm orange, never blue
            "atmo": rp.planet_hint(r["pl_name"], st, kind)["atmo"],
            "mass": r.get("mass", ""), "orbper": r.get("orbper", ""),
            "orbsmax": r.get("orbsmax", ""), "dist_pc": r.get("dist_pc", ""),
            "dist_ly": r.get("dist_ly", ""),
            "disc_year": r.get("disc_year", ""),
            "method": r.get("method", ""),
            "hostname": r.get("hostname", ""),
            "st_mass": r.get("st_mass", ""), "st_rad": r.get("st_rad", ""),
            "st_spectype": r.get("st_spectype", ""),
            "st_teff": r.get("st_teff", ""),
            # v3.7: archive se aaye naye star fields (NASA pscomppars;
            # index me column na ho to '' -> browser me '—').
            "st_age": r.get("st_age", ""), "st_met": r.get("st_met", ""),
            "st_vsin": r.get("st_vsin", ""), "st_rotp": r.get("st_rotp", ""),
            "st_dens": r.get("st_dens", ""), "st_vmag": r.get("st_vmag", ""),
            "st_kmag": r.get("st_kmag", ""), "st_logg": r.get("st_logg", ""),
            # v3.7: derived (standard formulae, "(estimate)" label ke saath
            # jahan estimate hai) — kabhi invent nahi, sirf maujood
            # data se compute.
            "st_lum_lin": _lum_lin(st), "st_absmag": _absmag(r),
            "st_nplanets": _HOST_COUNTS.get(r.get("hostname", ""), ""),
            "st_hz": _hz_range(st),
            "st_life": _star_lifetime(r.get("st_mass", "")),
            "st_dist": _star_dist(r),
            "assumptions": r.get("assumptions", "")}


PLANETS_JSON = json.dumps([
    {"name": "Earth — reference", "file": "__earth__", "type": "Rocky, temperate (Earth-like)",
     "radius": "1.00", "teq": "255", "st_lum": 0.0, "atmo": [0.2, 0.53, 1.0],
     "mass": "1.00", "orbper": "365.25", "orbsmax": "1.00",
     "dist_pc": "0", "dist_ly": "0", "disc_year": "—",
     "method": "— (home planet)", "hostname": "Sun",
     "st_mass": "1.00", "st_rad": "1.00", "st_spectype": "G2 V",
     "st_teff": "5778",
     # v3.7: Suraj ke real values (well-established, NASA data):
     # age 4.6 Gyr, [Fe/H] 0.0, density 1.41 g/cm3, rotation 25.4 d,
     # spin ~2 km/s, V mag -26.74, absolute mag 4.83, 8 planets.
     "st_age": "4.6", "st_met": "0.0", "st_dens": "1.41",
     "st_rotp": "25.4", "st_vsin": "2.0", "st_vmag": "-26.74",
     "st_kmag": "", "st_logg": "4.44", "st_absmag": "4.83", "st_lum_lin": "1.00",
     "st_nplanets": "8", "st_hz": "0.95–1.67 AU (estimate)",
     "st_life": "10.0 Gyr (estimate)",
     "st_dist": "1 AU (8.3 light-minutes)",
     "assumptions": "REAL PHOTO — NASA Blue Marble"},
    *[_planet_entry(r) for r in ROWS],
], ensure_ascii=False).encode("utf-8")

# ------------------------------------------------------- texture factory ---
_tex_cache = {}
_tex_lock = threading.Lock()       # memory-cache dict guard
_tex_gen_lock = threading.Lock()   # serialises ALL texture generation:
                                   # 4K generation patches rp.TEX_H/W and
                                   # rp.SIG_SCALE, so nothing else may
                                   # generate while a 4K texture is being
                                   # built (otherwise feature sizes break).

# 4K textures are cached on disk (first view ~10 s, afterwards instant).
TEX4K_DIR = BASE / "interactive" / "textures" / "4k"
SOLAR_DIR = BASE / "interactive" / "textures" / "solar"
SOLAR4K_DIR = BASE / "interactive" / "textures" / "solar4k"
STAR_TEX_DIR = BASE / "interactive" / "textures" / "stars"     # v3.8: per-type star surfaces
STAR_TEX4K_DIR = BASE / "interactive" / "textures" / "stars4k"  # (1024x512 / 4096x2048)

# ------------------------------------------------- our Solar System (v3.1) ---
# Real NASA data for the Sun's 8 planets. Used for their textures below
# AND mirrored in the page JS (SOLAR_SYSTEM) for the systems view.
# Earth reuses the real Blue Marble photo (__earth__).
SOLAR_FILES = {
    "__mercury__", "__venus__", "__mars__", "__jupiter__",
    "__saturn__", "__uranus__", "__neptune__",
}

# v4.2 Track C — 5 dwarf planets. v4.3: Pluto + Ceres ke liye REAL
# equirectangular photo textures ab data/real_textures/ me bundled hain
# (pluto.jpg: USGS New Horizons LORRI-MVIC global mosaic 300 m, Jul 2017;
# ceres.jpg: USGS Dawn FC global mosaic 140 m, Feb 2016 — dono
# panchromatic/grayscale, 4096x2048 JPG; texture_for_file me DWARF_FILES
# branch pehle _real_photo_jpeg try karta hai). Baaki dwarfs + 9
# candidates ki textures PROCEDURAL visualizations hain (make_texture_jpeg,
# seeded from the name — artist's impression, never presented as a real
# photo). Radius (Earth radii) and temperature (K) below are the same
# real values as the JS SOLAR_SYSTEM entries; they only seed the
# procedural texture. Pluto note: mosaic ka southern hissa (~-35° se
# neeche) flyby ke waqt andhere me tha — wahan koi image nahi hai;
# converted JPG me woh region imaged mean tone (DN ~109) se bhara gaya
# hai, taaki globe par kaala hissa na dikhe; detail panel me yeh saaf
# likha hai.
DWARF_FILES = {
    "__pluto__", "__ceres__", "__eris__", "__makemake__", "__haumea__",
    "__orcus__", "__quaoar__", "__gonggong__", "__sedna__", "__salacia__",
    "__varuna__", "__varda__", "__ixion__", "__chaos__",
}
DWARF_TEX = {
    "__pluto__": ("Pluto", 0.187, 44),
    "__ceres__": ("Ceres", 0.074, 167),
    "__eris__": ("Eris", 0.183, 42),
    "__makemake__": ("Makemake", 0.112, 34),
    "__haumea__": ("Haumea", 0.122, 32),
    # v4.3 — candidates (procedural only; teq: published mean jahan
    # milta hai, warna blackbody equilibrium estimate albedo + distance
    # se — assumptions text me saaf likha hai).
    "__orcus__": ("Orcus", 0.071, 44),
    "__quaoar__": ("Quaoar", 0.086, 44),
    "__gonggong__": ("Gonggong", 0.097, 33),
    "__sedna__": ("Sedna", 0.071, 12),
    "__salacia__": ("Salacia", 0.066, 42),
    "__varuna__": ("Varuna", 0.051, 41),
    "__varda__": ("Varda", 0.058, 44),
    "__ixion__": ("Ixion", 0.055, 43),
    "__chaos__": ("Chaos", 0.047, 40),
}

# v4.3 Track D — 13 famous/visited asteroids. Radius (Earth radii)
# and mass come from JPL SBDB (diameter + GM); teq is the blackbody
# estimate 278/sqrt(a) K (display + texture seed only). ASTEROID_TEX
# seeds the PROCEDURAL globe (make_texture_jpeg) for the 8 asteroids
# with no real global map; the 5 with a real map in REAL_FILES use
# that photo first and only fall back to procedural if the file is
# missing from disk, so a lost file can never crash the viewer.
# AST_PHOTOS: real spacecraft photo shown in the detail panel for
# the 8 procedural-globe asteroids (file in data/real_textures/).
ASTEROID_FILES = {
    "__vesta__", "__eros__", "__itokawa__", "__ryugu__", "__bennu__",
    "__mathilde__", "__gaspra__", "__ida__", "__lutetia__", "__67p__",
    "__arrokoth__", "__dinkinesh__", "__didymos__",
}
ASTEROID_TEX = {
    "__vesta__": ("Vesta", 0.041, 181),
    "__eros__": ("Eros", 0.00132, 230),
    "__itokawa__": ("Itokawa", 0.000026, 242),
    "__ryugu__": ("Ryugu", 0.000070, 255),
    "__bennu__": ("Bennu", 0.000038, 262),
    "__mathilde__": ("Mathilde", 0.00414, 171),
    "__gaspra__": ("Gaspra", 0.00096, 187),
    "__ida__": ("Ida", 0.00251, 164),
    "__lutetia__": ("Lutetia", 0.00769, 178),
    "__67p__": ("67P", 0.000267, 149),
    "__arrokoth__": ("Arrokoth", 0.0017, 42),
    "__dinkinesh__": ("Dinkinesh", 0.000056, 188),
    "__didymos__": ("Didymos", 0.000061, 217),
}
AST_PHOTOS = {
    "__mathilde__": "mathilde_photo.jpg",
    "__gaspra__": "gaspra_photo.jpg",
    "__ida__": "ida_photo.jpg",
    "__lutetia__": "lutetia_photo.jpg",
    "__67p__": "67p_photo.jpg",
    "__arrokoth__": "arrokoth_photo.jpg",
    "__dinkinesh__": "dinkinesh_photo.jpg",
    "__didymos__": "didymos_photo.jpg",
}

# Real NASA photo textures (data/real_textures/) — the 8 solar-system
# bodies now look like real space photos (MESSENGER, Magellan/Venera,
# Viking/MRO, Juno/Cassini, Voyager 2, LRO, Blue Marble), NOT procedural
# art. Masters are 4096x2048, except Uranus/Neptune (2048x1024 — no 4K
# source exists). Earth uses the 8K Blue Marble daymap, downscaled to 4K.
# v3.7: the Sun too — sun.jpg is a REAL equirectangular photo texture
# (NASA SDO-based, 4K 4096x2048, via SolarSystemScope); NOT a full-disk
# SDO snapshot (that is a circle on black and cannot wrap a sphere).
# Other host stars have NO real photo at all — they stay coloured
# glowing spheres; faking a texture for them would be dishonest.
REAL_TEX_DIR = BASE / "data" / "real_textures"
REAL_FILES = {
    "__mercury__": "mercury.jpg", "__venus__": "venus.jpg",
    "__mars__": "mars.jpg", "__jupiter__": "jupiter.jpg",
    "__saturn__": "saturn.jpg", "__uranus__": "uranus.jpg",
    "__neptune__": "neptune.jpg", "__moon__": "moon.jpg",
    "__earth__": "earth.jpg", "__sun__": "sun.jpg",
    "__pluto__": "pluto.jpg", "__ceres__": "ceres.jpg",
    # v4.3 Track D: famous/visited asteroids with a REAL global map
    # bundled in data/real_textures/ (Dawn, NEAR, Hayabusa, Hayabusa2,
    # OSIRIS-REx mosaics — see TRACK_NOTES.md for sources).
    "__vesta__": "vesta.jpg", "__eros__": "eros.jpg",
    "__itokawa__": "itokawa.jpg", "__ryugu__": "ryugu.jpg",
    "__bennu__": "bennu.jpg",
}


# ============================================================ v4.0 COSMIC ATLAS CATALOG
# Curated Phase 1 catalog — EMBEDDED (single-file replacement).
# Verified 2026-11-28 via astroquery: NED (RA/Dec/redshift/magnitude)
# for every galaxy/cluster/supercluster; NASA Exoplanet Archive
# pscomppars for the 60 nearest confirmed-planet host stars.
# Distances/diameters/masses: published redshift-independent values
# for the famous nearby objects; 'estimate' jahan Hubble flow se
# lagaya gaya. Missing values are null (UI shows 'Unknown').
# gala evaluate kiya — Phase 1 me orbit integration nahi hai,
# isliye uski zaroorat nahi padi (positions RA/Dec/distance se
# seedha banti hain).
COSMOS = json.loads(r"""{
 "meta": {
  "version": "v4.5.6 Expansion",
  "retrieved": "2026-11-28",
  "sources": "NED (NASA/IPAC Extragalactic Database) via astroquery; NASA Exoplanet Archive pscomppars via astroquery; published values (Bagchi et al. 2017; Tully et al. 2014; de Vaucouleurs) where NED has no entry",
  "counts": {
   "galaxies": 46,
   "groups": 16,
   "clusters": 10,
   "superclusters": 9,
   "near_host_stars": 60
  },
  "notes": "Curated catalog (46 famous galaxies) + GLADE v2.4 bulk catalog (2,966,448 galaxies, served via /api/sky tiers, see fetch_galaxy_catalog.py); positions are RA/Dec + distance (heliocentric); galaxy 3D shapes are procedural visualizations, not photos; missing values are null (UI shows 'Unknown')."
 },
 "galaxies": [
  {
   "id": "mw",
   "name": "Milky Way",
   "aliases": [
    "Akash Ganga",
    "Milky Way Galaxy"
   ],
   "catalog": "—",
   "ra": 266.4051,
   "dec": -29.0078,
   "z": 0.0,
   "mag": null,
   "dist_mly": 0.026,
   "dist_note": "published (distance to galactic centre)",
   "type": "SBbc (barred spiral)",
   "viz": "barred",
   "bulge": 0.55,
   "diam_kly": 100,
   "mass": "≈1.5×10¹² M☉",
   "stars": "100–400 billion",
   "group": "local",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Hamari galaxy — Suraj iske Orion Arm me, centre se ~26,000 light-years door hai.",
   "src": "NED + published"
  },
  {
   "id": "m31",
   "name": "Andromeda Galaxy",
   "aliases": [
    "M31",
    "Messier 31",
    "NGC 224"
   ],
   "catalog": "NGC 224",
   "ra": 10.68479,
   "dec": 41.26906,
   "z": -0.000991,
   "mag": "4.36",
   "dist_mly": 2.537,
   "dist_note": "published",
   "type": "SA(s)b (spiral)",
   "viz": "spiral",
   "bulge": 0.5,
   "diam_kly": 220,
   "mass": "≈1.5×10¹² M☉",
   "stars": "≈1 trillion",
   "group": "local",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Sabse paas ki badi spiral galaxy — ~4.5 billion saal me Milky Way se takrayegi.",
   "src": "NED + published"
  },
  {
   "id": "m33",
   "name": "Triangulum Galaxy",
   "aliases": [
    "M33",
    "Messier 33",
    "NGC 598"
   ],
   "catalog": "NGC 598",
   "ra": 23.46204,
   "dec": 30.66022,
   "z": -0.000598,
   "mag": "6.27",
   "dist_mly": 2.73,
   "dist_note": "published",
   "type": "SA(s)cd (spiral)",
   "viz": "spiral",
   "bulge": 0.25,
   "diam_kly": 60,
   "mass": "≈5×10¹⁰ M☉",
   "stars": "≈40 billion",
   "group": "local",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Local Group ki teesri badi galaxy.",
   "src": "NED + published"
  },
  {
   "id": "m51",
   "name": "Whirlpool Galaxy",
   "aliases": [
    "M51",
    "Messier 51",
    "NGC 5194"
   ],
   "catalog": "NGC 5194",
   "ra": 202.48417,
   "dec": 47.23056,
   "z": 0.002,
   "mag": "8.6",
   "dist_mly": 23,
   "dist_note": "published",
   "type": "SA(s)bc pec (spiral)",
   "viz": "spiral",
   "bulge": 0.35,
   "diam_kly": 76,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Grand-design spiral — chhoti saathi galaxy NGC 5195 se takra rahi hai.",
   "src": "NED + published"
  },
  {
   "id": "m104",
   "name": "Sombrero Galaxy",
   "aliases": [
    "M104",
    "Messier 104",
    "NGC 4594"
   ],
   "catalog": "NGC 4594",
   "ra": 189.99763,
   "dec": -11.62309,
   "z": 0.003633,
   "mag": "8.98",
   "dist_mly": 29.3,
   "dist_note": "published",
   "type": "SA(s)a (spiral)",
   "viz": "spiral",
   "bulge": 0.85,
   "diam_kly": 49,
   "mass": "≈8×10¹¹ M☉",
   "stars": null,
   "group": null,
   "cluster": "virgo",
   "supercluster": "laniakea",
   "note": "Bada bright bulge + patli dust lane — sombrero (topi) jaisi dikhti hai.",
   "src": "NED + published"
  },
  {
   "id": "m101",
   "name": "Pinwheel Galaxy",
   "aliases": [
    "M101",
    "Messier 101",
    "NGC 5457"
   ],
   "catalog": "NGC 5457",
   "ra": 210.80227,
   "dec": 54.34895,
   "z": 0.000804,
   "mag": "8.31",
   "dist_mly": 20.9,
   "dist_note": "published",
   "type": "SAB(rs)cd (spiral)",
   "viz": "spiral",
   "bulge": 0.3,
   "diam_kly": 170,
   "mass": null,
   "stars": null,
   "group": "m101",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Milky Way se ~70% badi spiral — face-on dikhti hai.",
   "src": "NED + published"
  },
  {
   "id": "m81",
   "name": "Bode's Galaxy",
   "aliases": [
    "M81",
    "Messier 81",
    "NGC 3031"
   ],
   "catalog": "NGC 3031",
   "ra": 148.88822,
   "dec": 69.06529,
   "z": -0.00013,
   "mag": "7.89",
   "dist_mly": 11.8,
   "dist_note": "published",
   "type": "SA(s)ab (spiral)",
   "viz": "spiral",
   "bulge": 0.55,
   "diam_kly": 90,
   "mass": null,
   "stars": null,
   "group": "m81",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "M82 ki saathi — dono ke beech gravitational interaction hai.",
   "src": "NED + published"
  },
  {
   "id": "m82",
   "name": "Cigar Galaxy",
   "aliases": [
    "M82",
    "Messier 82",
    "NGC 3034"
   ],
   "catalog": "NGC 3034",
   "ra": 148.9705,
   "dec": 69.67948,
   "z": 0.000897,
   "mag": "9.30",
   "dist_mly": 11.8,
   "dist_note": "published",
   "type": "I0 (starburst irregular)",
   "viz": "irregular",
   "bulge": 0.1,
   "diam_kly": 37,
   "mass": null,
   "stars": null,
   "group": "m81",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Starburst galaxy — M81 se takkar ke baad zabardast star formation.",
   "src": "NED + published"
  },
  {
   "id": "m63",
   "name": "Sunflower Galaxy",
   "aliases": [
    "M63",
    "Messier 63",
    "NGC 5055"
   ],
   "catalog": "NGC 5055",
   "ra": 198.95537,
   "dec": 42.02932,
   "z": 0.001668,
   "mag": "9.31",
   "dist_mly": 27,
   "dist_note": "published",
   "type": "SA(rs)bc (spiral)",
   "viz": "spiral",
   "bulge": 0.4,
   "diam_kly": 98,
   "mass": null,
   "stars": null,
   "group": "cvn1",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Flocculent spiral — baahein tukdon me dikhti hain.",
   "src": "NED + published"
  },
  {
   "id": "m64",
   "name": "Black Eye Galaxy",
   "aliases": [
    "M64",
    "Messier 64",
    "NGC 4826"
   ],
   "catalog": "NGC 4826",
   "ra": 194.18196,
   "dec": 21.68299,
   "z": 0.001364,
   "mag": "9.36",
   "dist_mly": 24,
   "dist_note": "published",
   "type": "SA(s)ab (spiral)",
   "viz": "spiral",
   "bulge": 0.5,
   "diam_kly": 53,
   "mass": null,
   "stars": null,
   "group": "cvn1",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Aankh jaisa kaala dust band — andar ka gas ulta ghoomta hai.",
   "src": "NED + published"
  },
  {
   "id": "m74",
   "name": "Phantom Galaxy",
   "aliases": [
    "M74",
    "Messier 74",
    "NGC 628"
   ],
   "catalog": "NGC 628",
   "ra": 24.17414,
   "dec": 15.78369,
   "z": 0.002192,
   "mag": "9.95",
   "dist_mly": 32,
   "dist_note": "published",
   "type": "SA(s)c (spiral)",
   "viz": "spiral",
   "bulge": 0.3,
   "diam_kly": 95,
   "mass": null,
   "stars": null,
   "group": "m74",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Perfect face-on grand-design spiral.",
   "src": "NED + published"
  },
  {
   "id": "m83",
   "name": "Southern Pinwheel Galaxy",
   "aliases": [
    "M83",
    "Messier 83",
    "NGC 5236"
   ],
   "catalog": "NGC 5236",
   "ra": 204.25396,
   "dec": -29.86542,
   "z": 0.001711,
   "mag": "8.20",
   "dist_mly": 15,
   "dist_note": "published",
   "type": "SAB(s)c (spiral)",
   "viz": "spiral",
   "bulge": 0.35,
   "diam_kly": 118,
   "mass": null,
   "stars": null,
   "group": "cena",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Dakshin aakash ki sabse bright spiral galaxies me se ek.",
   "src": "NED + published"
  },
  {
   "id": "m94",
   "name": "Cat's Eye Galaxy",
   "aliases": [
    "M94",
    "Messier 94",
    "NGC 4736"
   ],
   "catalog": "NGC 4736",
   "ra": 192.72109,
   "dec": 41.12046,
   "z": 0.001027,
   "mag": "8.99",
   "dist_mly": 16,
   "dist_note": "published",
   "type": "SA(r)ab (spiral)",
   "viz": "spiral",
   "bulge": 0.6,
   "diam_kly": 50,
   "mass": null,
   "stars": null,
   "group": "cvn1",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Bright inner ring + faint outer disk — do alag structures.",
   "src": "NED + published"
  },
  {
   "id": "m106",
   "name": "Messier 106",
   "aliases": [
    "M106",
    "Messier 106",
    "NGC 4258"
   ],
   "catalog": "NGC 4258",
   "ra": 184.7396,
   "dec": 47.30397,
   "z": 0.001538,
   "mag": "8.41V",
   "dist_mly": 23.7,
   "dist_note": "published",
   "type": "SAB(s)bc (spiral)",
   "viz": "spiral",
   "bulge": 0.4,
   "diam_kly": 135,
   "mass": null,
   "stars": null,
   "group": "cvn1",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Centre me supermassive black hole — maser se uska mass napaa gaya.",
   "src": "NED + published"
  },
  {
   "id": "m77",
   "name": "Cetus A",
   "aliases": [
    "M77",
    "Messier 77",
    "NGC 1068"
   ],
   "catalog": "NGC 1068",
   "ra": 40.6696,
   "dec": -0.01329,
   "z": 0.003793,
   "mag": "9.61",
   "dist_mly": 47,
   "dist_note": "published",
   "type": "SAB(rs)b (spiral)",
   "viz": "spiral",
   "bulge": 0.5,
   "diam_kly": 170,
   "mass": null,
   "stars": null,
   "group": "m77",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Active galaxy (Seyfert) — centre bahut bright hai.",
   "src": "NED + published"
  },
  {
   "id": "m87",
   "name": "Messier 87",
   "aliases": [
    "M87",
    "Virgo A",
    "NGC 4486"
   ],
   "catalog": "NGC 4486",
   "ra": 187.70593,
   "dec": 12.39112,
   "z": 0.004283,
   "mag": "9.59",
   "dist_mly": 53.5,
   "dist_note": "published",
   "type": "E0-1 pec (elliptical)",
   "viz": "elliptical",
   "bulge": 1.0,
   "diam_kly": 120,
   "mass": "≈2.4×10¹² M☉",
   "stars": null,
   "group": null,
   "cluster": "virgo",
   "supercluster": "laniakea",
   "note": "Centre me M87* black hole — 2019 me iski pehli photo li gayi (Event Horizon Telescope).",
   "src": "NED + published"
  },
  {
   "id": "m49",
   "name": "Messier 49",
   "aliases": [
    "M49",
    "NGC 4472"
   ],
   "catalog": "NGC 4472",
   "ra": 187.44484,
   "dec": 8.00048,
   "z": 0.003272,
   "mag": "9.37",
   "dist_mly": 55.9,
   "dist_note": "published",
   "type": "E2 (elliptical)",
   "viz": "elliptical",
   "bulge": 1.0,
   "diam_kly": 157,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": "virgo",
   "supercluster": "laniakea",
   "note": "Virgo Cluster ki sabse bright galaxies me se ek.",
   "src": "NED + published"
  },
  {
   "id": "m60",
   "name": "Messier 60",
   "aliases": [
    "M60",
    "NGC 4649"
   ],
   "catalog": "NGC 4649",
   "ra": 190.91665,
   "dec": 11.55261,
   "z": 0.003703,
   "mag": "9.81",
   "dist_mly": 56.7,
   "dist_note": "published",
   "type": "E2 (elliptical)",
   "viz": "elliptical",
   "bulge": 1.0,
   "diam_kly": 120,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": "virgo",
   "supercluster": "laniakea",
   "note": "Virgo Cluster ki giant elliptical galaxy.",
   "src": "NED + published"
  },
  {
   "id": "m59",
   "name": "Messier 59",
   "aliases": [
    "M59",
    "NGC 4621"
   ],
   "catalog": "NGC 4621",
   "ra": 190.5094,
   "dec": 11.64695,
   "z": 0.001558,
   "mag": "10.57",
   "dist_mly": 60,
   "dist_note": "published",
   "type": "E5 (elliptical)",
   "viz": "elliptical",
   "bulge": 1.0,
   "diam_kly": 90,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": "virgo",
   "supercluster": "laniakea",
   "note": "Virgo Cluster ki elliptical galaxy.",
   "src": "NED + published"
  },
  {
   "id": "m84",
   "name": "Messier 84",
   "aliases": [
    "M84",
    "NGC 4374"
   ],
   "catalog": "NGC 4374",
   "ra": 186.2656,
   "dec": 12.88698,
   "z": 0.003392,
   "mag": "10.09",
   "dist_mly": 60,
   "dist_note": "published",
   "type": "E1 (elliptical)",
   "viz": "elliptical",
   "bulge": 1.0,
   "diam_kly": 98,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": "virgo",
   "supercluster": "laniakea",
   "note": "Virgo Cluster ke centre ke paas ki elliptical galaxy.",
   "src": "NED + published"
  },
  {
   "id": "m86",
   "name": "Messier 86",
   "aliases": [
    "M86",
    "NGC 4406"
   ],
   "catalog": "NGC 4406",
   "ra": 186.54896,
   "dec": 12.94619,
   "z": -0.000747,
   "mag": "9.83",
   "dist_mly": 52,
   "dist_note": "published",
   "type": "E3 (elliptical)",
   "viz": "elliptical",
   "bulge": 1.0,
   "diam_kly": 105,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": "virgo",
   "supercluster": "laniakea",
   "note": "Virgo Cluster ki bright elliptical galaxy.",
   "src": "NED + published"
  },
  {
   "id": "m32",
   "name": "Messier 32",
   "aliases": [
    "M32",
    "NGC 221"
   ],
   "catalog": "NGC 221",
   "ra": 10.67438,
   "dec": 40.86539,
   "z": -0.00071,
   "mag": "9.03",
   "dist_mly": 2.48,
   "dist_note": "published",
   "type": "cE2 (compact dwarf elliptical)",
   "viz": "dwarf",
   "bulge": 1.0,
   "diam_kly": 8,
   "mass": null,
   "stars": null,
   "group": "local",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Andromeda ki satellite galaxy.",
   "src": "NED + published"
  },
  {
   "id": "m110",
   "name": "Messier 110",
   "aliases": [
    "M110",
    "NGC 205"
   ],
   "catalog": "NGC 205",
   "ra": 10.09195,
   "dec": 41.68539,
   "z": -0.000804,
   "mag": "8.92",
   "dist_mly": 2.69,
   "dist_note": "published",
   "type": "E5 pec (dwarf elliptical)",
   "viz": "dwarf",
   "bulge": 1.0,
   "diam_kly": 17,
   "mass": null,
   "stars": null,
   "group": "local",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Andromeda ki doosri satellite galaxy.",
   "src": "NED + published"
  },
  {
   "id": "ngc5128",
   "name": "Centaurus A",
   "aliases": [
    "NGC 5128",
    "Cen A"
   ],
   "catalog": "NGC 5128",
   "ra": 201.36506,
   "dec": -43.01911,
   "z": 0.001825,
   "mag": "7.84",
   "dist_mly": 13.7,
   "dist_note": "published",
   "type": "S0 pec (lenticular)",
   "viz": "lenticular",
   "bulge": 0.7,
   "diam_kly": 60,
   "mass": null,
   "stars": null,
   "group": "cena",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Radio galaxy — beech me moti dust lane aur active black hole.",
   "src": "NED + published"
  },
  {
   "id": "ngc253",
   "name": "Sculptor Galaxy",
   "aliases": [
    "NGC 253",
    "Silver Coin Galaxy"
   ],
   "catalog": "NGC 253",
   "ra": 11.88804,
   "dec": -25.28808,
   "z": 0.000807,
   "mag": "7.09B",
   "dist_mly": 11.4,
   "dist_note": "published",
   "type": "SAB(s)c (spiral)",
   "viz": "spiral",
   "bulge": 0.4,
   "diam_kly": 70,
   "mass": null,
   "stars": null,
   "group": "sculptor",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Starburst spiral — Sculptor Group ki sabse bright.",
   "src": "NED + published"
  },
  {
   "id": "ngc1300",
   "name": "NGC 1300",
   "aliases": [
    "NGC 1300"
   ],
   "catalog": "NGC 1300",
   "ra": 49.92094,
   "dec": -19.41115,
   "z": 0.005264,
   "mag": "11.42",
   "dist_mly": 61.3,
   "dist_note": "published",
   "type": "SBbc (barred spiral)",
   "viz": "barred",
   "bulge": 0.4,
   "diam_kly": 110,
   "mass": null,
   "stars": null,
   "group": "eridanus",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Classic barred spiral — seedha bar dikhta hai.",
   "src": "NED + published"
  },
  {
   "id": "ngc891",
   "name": "NGC 891",
   "aliases": [
    "NGC 891"
   ],
   "catalog": "NGC 891",
   "ra": 35.63711,
   "dec": 42.34832,
   "z": 0.001761,
   "mag": "10.81",
   "dist_mly": 30,
   "dist_note": "published",
   "type": "SA(s)b (spiral)",
   "viz": "spiral",
   "bulge": 0.4,
   "diam_kly": 120,
   "mass": null,
   "stars": null,
   "group": "ngc1023",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Edge-on spiral — side se dikhti hai, dust lane saaf dikhta hai.",
   "src": "NED + published"
  },
  {
   "id": "ngc4565",
   "name": "Needle Galaxy",
   "aliases": [
    "NGC 4565"
   ],
   "catalog": "NGC 4565",
   "ra": 189.08655,
   "dec": 25.98769,
   "z": 0.004276,
   "mag": "10.42",
   "dist_mly": 42,
   "dist_note": "published",
   "type": "SA(s)b (spiral)",
   "viz": "spiral",
   "bulge": 0.4,
   "diam_kly": 120,
   "mass": null,
   "stars": null,
   "group": "comai",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Edge-on spiral — sui jaisi patli dikhti hai.",
   "src": "NED + published"
  },
  {
   "id": "ngc4038",
   "name": "Antennae Galaxy (NGC 4038)",
   "aliases": [
    "NGC 4038",
    "Antennae"
   ],
   "catalog": "NGC 4038",
   "ra": 180.47089,
   "dec": -18.86762,
   "z": 0.005417,
   "mag": "11.20",
   "dist_mly": 45,
   "dist_note": "published",
   "type": "SB(s)m pec (interacting)",
   "viz": "interacting",
   "bulge": 0.3,
   "diam_kly": 35,
   "mass": null,
   "stars": null,
   "group": "ngc4038",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Do galaxies takra rahi hain — lambi tidal tails (antennae) bani hain.",
   "src": "NED + published"
  },
  {
   "id": "ngc4039",
   "name": "Antennae Galaxy (NGC 4039)",
   "aliases": [
    "NGC 4039",
    "Antennae"
   ],
   "catalog": "NGC 4039",
   "ra": 180.47295,
   "dec": -18.8862,
   "z": 0.005474,
   "mag": "11.08",
   "dist_mly": 45,
   "dist_note": "published",
   "type": "SB(s)m pec (interacting)",
   "viz": "interacting",
   "bulge": 0.3,
   "diam_kly": 35,
   "mass": null,
   "stars": null,
   "group": "ngc4038",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Antennae pair ki doosri galaxy — NGC 4038 se takra rahi hai.",
   "src": "NED + published"
  },
  {
   "id": "eso350-40",
   "name": "Cartwheel Galaxy",
   "aliases": [
    "Cartwheel",
    "ESO 350-40",
    "PGC 2248"
   ],
   "catalog": "ESO 350-40",
   "ra": 9.4214,
   "dec": -33.71631,
   "z": 0.030187,
   "mag": "15.18",
   "dist_mly": 500,
   "dist_note": "published",
   "type": "Ring galaxy",
   "viz": "ring",
   "bulge": 0.2,
   "diam_kly": 150,
   "mass": null,
   "stars": null,
   "group": "eso350",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Ring galaxy — chhoti galaxy ke takkar se ring bani; centre peela, ring neela.",
   "src": "NED + published"
  },
  {
   "id": "pgc54559",
   "name": "Hoag's Object",
   "aliases": [
    "Hoag's Object",
    "PGC 54559"
   ],
   "catalog": "PGC 54559",
   "ra": 229.31005,
   "dec": 21.58554,
   "z": 0.042423,
   "mag": "16.2B",
   "dist_mly": 600,
   "dist_note": "published",
   "type": "Ring galaxy",
   "viz": "ring",
   "bulge": 0.3,
   "diam_kly": 120,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Perfect ring — peeli core + neela ring, beech me khaali; kaise bani, abhi bhi mystery hai.",
   "src": "NED + published"
  },
  {
   "id": "lmc",
   "name": "Large Magellanic Cloud",
   "aliases": [
    "LMC"
   ],
   "catalog": "LMC",
   "ra": 80.89417,
   "dec": -69.75611,
   "z": 0.000927,
   "mag": "0.9",
   "dist_mly": 0.163,
   "dist_note": "published",
   "type": "Irr / SB(s)m (irregular)",
   "viz": "irregular",
   "bulge": 0.1,
   "diam_kly": 14,
   "mass": "≈1×10¹⁰ M☉",
   "stars": "≈30 billion",
   "group": "local",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Milky Way ki sabse badi satellite galaxy — sirf dakshin golardh se dikhti hai.",
   "src": "NED + published"
  },
  {
   "id": "smc",
   "name": "Small Magellanic Cloud",
   "aliases": [
    "SMC"
   ],
   "catalog": "SMC",
   "ra": 13.18667,
   "dec": -72.82861,
   "z": 0.000486,
   "mag": "2.7",
   "dist_mly": 0.2,
   "dist_note": "published",
   "type": "Irr (irregular)",
   "viz": "irregular",
   "bulge": 0.1,
   "diam_kly": 7,
   "mass": "≈7×10⁹ M☉",
   "stars": "≈3 billion",
   "group": "local",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Milky Way ki satellite galaxy — LMC ki saathi.",
   "src": "NED + published"
  },
  {
   "id": "ngc147",
   "name": "NGC 147",
   "aliases": [
    "NGC 147",
    "Caldwell 17"
   ],
   "catalog": "NGC 147",
   "ra": 8.3005,
   "dec": 48.50875,
   "z": -0.000644,
   "mag": "10.47",
   "dist_mly": 2.5,
   "dist_note": "published",
   "type": "dSph (dwarf spheroidal)",
   "viz": "dwarf",
   "bulge": 1.0,
   "diam_kly": 10,
   "mass": null,
   "stars": null,
   "group": "local",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Andromeda ki dwarf satellite galaxy.",
   "src": "NED + published"
  },
  {
   "id": "ngc185",
   "name": "NGC 185",
   "aliases": [
    "NGC 185",
    "Caldwell 18"
   ],
   "catalog": "NGC 185",
   "ra": 9.74118,
   "dec": 48.33741,
   "z": -0.000674,
   "mag": "10.10",
   "dist_mly": 2.1,
   "dist_note": "published",
   "type": "dSph (dwarf spheroidal)",
   "viz": "dwarf",
   "bulge": 1.0,
   "diam_kly": 12,
   "mass": null,
   "stars": null,
   "group": "local",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Andromeda ki dwarf satellite galaxy.",
   "src": "NED + published"
  },
  {
   "id": "m65",
   "name": "Messier 65",
   "aliases": [
    "M65",
    "NGC 3623"
   ],
   "catalog": "NGC 3623",
   "ra": 169.73298,
   "dec": 13.09231,
   "z": 0.002679,
   "mag": "10.25",
   "dist_mly": 35,
   "dist_note": "published",
   "type": "SAB(rs)a (spiral)",
   "viz": "spiral",
   "bulge": 0.5,
   "diam_kly": 90,
   "mass": null,
   "stars": null,
   "group": "leotriplet",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Leo Triplet ki pehli galaxy.",
   "src": "NED + published"
  },
  {
   "id": "m66",
   "name": "Messier 66",
   "aliases": [
    "M66",
    "NGC 3627"
   ],
   "catalog": "NGC 3627",
   "ra": 170.06254,
   "dec": 12.99161,
   "z": 0.002408,
   "mag": "9.65",
   "dist_mly": 35,
   "dist_note": "published",
   "type": "SAB(s)b (spiral)",
   "viz": "spiral",
   "bulge": 0.45,
   "diam_kly": 95,
   "mass": null,
   "stars": null,
   "group": "leotriplet",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Leo Triplet ki doosri galaxy — distorted arms.",
   "src": "NED + published"
  },
  {
   "id": "m98",
   "name": "Messier 98",
   "aliases": [
    "M98",
    "NGC 4192"
   ],
   "catalog": "NGC 4192",
   "ra": 183.45124,
   "dec": 14.90053,
   "z": -0.000474,
   "mag": "10.95",
   "dist_mly": 44,
   "dist_note": "published",
   "type": "SAB(s)ab (spiral)",
   "viz": "spiral",
   "bulge": 0.5,
   "diam_kly": 104,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": "virgo",
   "supercluster": "laniakea",
   "note": "Virgo Cluster ki edge-on spiral.",
   "src": "NED + published"
  },
  {
   "id": "m99",
   "name": "Messier 99",
   "aliases": [
    "M99",
    "NGC 4254"
   ],
   "catalog": "NGC 4254",
   "ra": 184.70681,
   "dec": 14.41649,
   "z": 0.008026,
   "mag": "10.44",
   "dist_mly": 50,
   "dist_note": "published",
   "type": "SA(s)c (spiral)",
   "viz": "spiral",
   "bulge": 0.3,
   "diam_kly": 87,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": "virgo",
   "supercluster": "laniakea",
   "note": "Virgo Cluster ki face-on spiral.",
   "src": "NED + published"
  },
  {
   "id": "m100",
   "name": "Messier 100",
   "aliases": [
    "M100",
    "NGC 4321"
   ],
   "catalog": "NGC 4321",
   "ra": 185.72859,
   "dec": 15.82164,
   "z": 0.00524,
   "mag": "9.84B",
   "dist_mly": 55,
   "dist_note": "published",
   "type": "SAB(s)bc (spiral)",
   "viz": "spiral",
   "bulge": 0.35,
   "diam_kly": 107,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": "virgo",
   "supercluster": "laniakea",
   "note": "Virgo Cluster ki grand-design spiral.",
   "src": "NED + published"
  },
  {
   "id": "m108",
   "name": "Messier 108",
   "aliases": [
    "M108",
    "NGC 3556"
   ],
   "catalog": "NGC 3556",
   "ra": 167.87881,
   "dec": 55.67433,
   "z": 0.002322,
   "mag": "10.69",
   "dist_mly": 46,
   "dist_note": "published",
   "type": "SB(s)cd (barred spiral)",
   "viz": "barred",
   "bulge": 0.3,
   "diam_kly": 110,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": "ursamajor",
   "supercluster": "laniakea",
   "note": "Ursa Major Cluster ki edge-on barred spiral.",
   "src": "NED + published"
  },
  {
   "id": "m109",
   "name": "Messier 109",
   "aliases": [
    "M109",
    "NGC 3992"
   ],
   "catalog": "NGC 3992",
   "ra": 179.39985,
   "dec": 53.37471,
   "z": 0.003491,
   "mag": "10.60",
   "dist_mly": 55,
   "dist_note": "published",
   "type": "SB(rs)bc (barred spiral)",
   "viz": "barred",
   "bulge": 0.4,
   "diam_kly": 120,
   "mass": null,
   "stars": null,
   "group": null,
   "cluster": "ursamajor",
   "supercluster": "laniakea",
   "note": "Ursa Major Cluster ki barred spiral.",
   "src": "NED + published"
  },
  {
   "id": "ngc300",
   "name": "NGC 300",
   "aliases": [
    "NGC 300"
   ],
   "catalog": "NGC 300",
   "ra": 13.7227,
   "dec": -37.68421,
   "z": 0.000491,
   "mag": "8.95",
   "dist_mly": 6.1,
   "dist_note": "published",
   "type": "SA(s)d (spiral)",
   "viz": "spiral",
   "bulge": 0.25,
   "diam_kly": 77,
   "mass": null,
   "stars": null,
   "group": "sculptor",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Sculptor Group ki face-on spiral.",
   "src": "NED + published"
  },
  {
   "id": "ic342",
   "name": "Hidden Galaxy",
   "aliases": [
    "IC 342",
    "Caldwell 5"
   ],
   "catalog": "IC 342",
   "ra": 56.70209,
   "dec": 68.09637,
   "z": 0.000103,
   "mag": "9.10",
   "dist_mly": 10.7,
   "dist_note": "published",
   "type": "SAB(rs)cd (spiral)",
   "viz": "spiral",
   "bulge": 0.3,
   "diam_kly": 75,
   "mass": null,
   "stars": null,
   "group": "ic342",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Milky Way ki dust ke peeche chhupi hui — isliye 'Hidden Galaxy'.",
   "src": "NED + published"
  },
  {
   "id": "ngc6946",
   "name": "Fireworks Galaxy",
   "aliases": [
    "NGC 6946",
    "Caldwell 12"
   ],
   "catalog": "NGC 6946",
   "ra": 308.71801,
   "dec": 60.15391,
   "z": 0.000133,
   "mag": "8.23B",
   "dist_mly": 18,
   "dist_note": "published",
   "type": "SAB(rs)cd (spiral)",
   "viz": "spiral",
   "bulge": 0.3,
   "diam_kly": 65,
   "mass": null,
   "stars": null,
   "group": "ic342",
   "cluster": null,
   "supercluster": "laniakea",
   "note": "Fireworks Galaxy — isme 10 supernovae dekhe gaye hain, sabse zyada.",
   "src": "NED + published"
  }
 ],
 "groups": [
  {
   "id": "local",
   "name": "Local Group",
   "ra": 10.68,
   "dec": 41.27,
   "dist_mly": 1.25,
   "dist_note": "derived (MW–M31 midpoint)",
   "diam_mly": 10,
   "diam_note": "published",
   "supercluster": "laniakea",
   "members": [
    "lmc",
    "m110",
    "m31",
    "m32",
    "m33",
    "mw",
    "ngc147",
    "ngc185",
    "smc"
   ],
   "note": "Hamara group — Milky Way, Andromeda, Triangulum aur ~80 dwarf galaxies.",
   "src": "published"
  },
  {
   "id": "m81",
   "name": "M81 Group",
   "ra": 148.89,
   "dec": 69.07,
   "dist_mly": 11.8,
   "dist_note": "published",
   "diam_mly": 2,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "m81",
    "m82"
   ],
   "note": "M81 aur M82 ka group.",
   "src": "published"
  },
  {
   "id": "sculptor",
   "name": "Sculptor Group",
   "ra": 11.89,
   "dec": -25.29,
   "dist_mly": 11.4,
   "dist_note": "published",
   "diam_mly": 4,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "ngc253",
    "ngc300"
   ],
   "note": "Sculptor Galaxy aur NGC 300 ka group.",
   "src": "published"
  },
  {
   "id": "cvn1",
   "name": "Canes Venatici I Group",
   "ra": 192.72,
   "dec": 41.12,
   "dist_mly": 16,
   "dist_note": "published",
   "diam_mly": 4,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "m106",
    "m63",
    "m64",
    "m94"
   ],
   "note": "M94, M106, M63, M64 ka group.",
   "src": "published"
  },
  {
   "id": "leotriplet",
   "name": "Leo Triplet",
   "ra": 170.06,
   "dec": 12.99,
   "dist_mly": 35,
   "dist_note": "published",
   "diam_mly": 0.6,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "m65",
    "m66"
   ],
   "note": "M65 aur M66 — gravitationally interacting pair.",
   "src": "published"
  },
  {
   "id": "cena",
   "name": "Centaurus A Group",
   "ra": 201.37,
   "dec": -43.02,
   "dist_mly": 13.7,
   "dist_note": "published",
   "diam_mly": 3,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "m83",
    "ngc5128"
   ],
   "note": "Centaurus A aur M83 ka group.",
   "src": "published"
  },
  {
   "id": "m101",
   "name": "M101 Group",
   "ra": 210.8,
   "dec": 54.35,
   "dist_mly": 20.9,
   "dist_note": "published",
   "diam_mly": 5,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "m101"
   ],
   "note": "Pinwheel Galaxy ka group.",
   "src": "published"
  },
  {
   "id": "m51",
   "name": "M51 Group",
   "ra": 202.48,
   "dec": 47.23,
   "dist_mly": 23,
   "dist_note": "published",
   "diam_mly": 1,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [],
   "note": "Whirlpool Galaxy aur uski saathi NGC 5195 ka group.",
   "src": "published"
  },
  {
   "id": "m74",
   "name": "M74 Group",
   "ra": 24.17,
   "dec": 15.78,
   "dist_mly": 32,
   "dist_note": "published",
   "diam_mly": 5,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "m74"
   ],
   "note": "Phantom Galaxy ka group.",
   "src": "published"
  },
  {
   "id": "m77",
   "name": "M77 Group",
   "ra": 40.67,
   "dec": -0.01,
   "dist_mly": 47,
   "dist_note": "published",
   "diam_mly": 3,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "m77"
   ],
   "note": "M77 (Cetus A) ka group.",
   "src": "published"
  },
  {
   "id": "eridanus",
   "name": "Eridanus Group",
   "ra": 49.92,
   "dec": -19.41,
   "dist_mly": 61.3,
   "dist_note": "published",
   "diam_mly": 4,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "ngc1300"
   ],
   "note": "NGC 1300 ka group.",
   "src": "published"
  },
  {
   "id": "ngc1023",
   "name": "NGC 1023 Group",
   "ra": 35.64,
   "dec": 42.35,
   "dist_mly": 30,
   "dist_note": "published",
   "diam_mly": 2,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "ngc891"
   ],
   "note": "NGC 891 ka group.",
   "src": "published"
  },
  {
   "id": "comai",
   "name": "Coma I Group",
   "ra": 189.09,
   "dec": 25.99,
   "dist_mly": 42,
   "dist_note": "published",
   "diam_mly": 3,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "ngc4565"
   ],
   "note": "Needle Galaxy (NGC 4565) ka group.",
   "src": "published"
  },
  {
   "id": "ngc4038",
   "name": "NGC 4038 Group",
   "ra": 180.47,
   "dec": -18.87,
   "dist_mly": 45,
   "dist_note": "published",
   "diam_mly": 0.5,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "ngc4038",
    "ngc4039"
   ],
   "note": "Antennae galaxies ka group.",
   "src": "published"
  },
  {
   "id": "ic342",
   "name": "IC 342 Group",
   "ra": 56.7,
   "dec": 68.1,
   "dist_mly": 10.7,
   "dist_note": "published",
   "diam_mly": 3,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "ic342",
    "ngc6946"
   ],
   "note": "Hidden Galaxy aur Fireworks Galaxy ka group.",
   "src": "published"
  },
  {
   "id": "eso350",
   "name": "ESO 350 Group",
   "ra": 9.42,
   "dec": -33.72,
   "dist_mly": 500,
   "dist_note": "published",
   "diam_mly": 1,
   "diam_note": "estimate",
   "supercluster": "laniakea",
   "members": [
    "eso350-40"
   ],
   "note": "Cartwheel Galaxy ka chhota group.",
   "src": "published"
  }
 ],
 "clusters": [
  {
   "id": "virgo",
   "name": "Virgo Cluster",
   "aliases": [
    "Virgo Cluster"
   ],
   "ra": 187.69717,
   "dec": 12.33897,
   "z": 0.00436,
   "mag": "10.3J",
   "dist_mly": 53.8,
   "dist_note": "published",
   "diam_mly": 15,
   "members": "≈1,300",
   "member_galaxies": [
    "m100",
    "m104",
    "m49",
    "m59",
    "m60",
    "m84",
    "m86",
    "m87",
    "m98",
    "m99"
   ],
   "supercluster": "laniakea",
   "note": "Sabse paas ka bada cluster — 1,300 se zyada galaxies, centre me M87.",
   "src": "NED + published"
  },
  {
   "id": "coma",
   "name": "Coma Cluster",
   "aliases": [
    "Coma Cluster",
    "Abell 1656"
   ],
   "ra": 194.953,
   "dec": 27.981,
   "z": 0.023997,
   "mag": "13.5J",
   "dist_mly": 321,
   "dist_note": "published",
   "diam_mly": 20,
   "members": "1,000+",
   "member_galaxies": [],
   "supercluster": "comasc",
   "note": "Sabse mashhoor rich cluster — 1,000 se zyada galaxies, do giant ellipticals centre me.",
   "src": "NED + published"
  },
  {
   "id": "fornax",
   "name": "Fornax Cluster",
   "aliases": [
    "Fornax Cluster",
    "Abell S0373"
   ],
   "ra": 54.62083,
   "dec": -35.45028,
   "z": 0.004753,
   "mag": "10.3J",
   "dist_mly": 62,
   "dist_note": "published",
   "diam_mly": 6,
   "members": "≈58",
   "member_galaxies": [],
   "supercluster": "laniakea",
   "note": "Virgo ke baad doosra sabse paas ka rich cluster.",
   "src": "NED + published"
  },
  {
   "id": "perseus",
   "name": "Perseus Cluster",
   "aliases": [
    "Perseus Cluster",
    "Abell 426"
   ],
   "ra": 49.95319,
   "dec": 41.51154,
   "z": 0.017195,
   "mag": "12.5J",
   "dist_mly": 240,
   "dist_note": "published",
   "diam_mly": 15,
   "members": "≈1,000",
   "member_galaxies": [],
   "supercluster": "perseus-pisces",
   "note": "Sabse bright X-ray cluster — centre me giant galaxy NGC 1275.",
   "src": "NED + published"
  },
  {
   "id": "hydra",
   "name": "Hydra Cluster",
   "aliases": [
    "Hydra Cluster",
    "Abell 1060"
   ],
   "ra": 159.17796,
   "dec": -27.52858,
   "z": 0.012389,
   "mag": "12.7J",
   "dist_mly": 158,
   "dist_note": "published",
   "diam_mly": 10,
   "members": "≈157",
   "member_galaxies": [],
   "supercluster": "laniakea",
   "note": "Hydra–Centaurus Supercluster ka hissa.",
   "src": "NED + published"
  },
  {
   "id": "centaurus",
   "name": "Centaurus Cluster",
   "aliases": [
    "Centaurus Cluster",
    "Abell 3526"
   ],
   "ra": 192.20392,
   "dec": -41.31167,
   "z": 0.01041,
   "mag": "13.2J",
   "dist_mly": 170,
   "dist_note": "published",
   "diam_mly": 10,
   "members": "≈300",
   "member_galaxies": [],
   "supercluster": "laniakea",
   "note": "Great Attractor ke paas ka cluster.",
   "src": "NED + published"
  },
  {
   "id": "norma",
   "name": "Norma Cluster",
   "aliases": [
    "Norma Cluster",
    "Abell 3627"
   ],
   "ra": 243.6032,
   "dec": -60.86691,
   "z": 0.016248,
   "mag": "13.5J",
   "dist_mly": 220,
   "dist_note": "published",
   "diam_mly": 10,
   "members": null,
   "member_galaxies": [],
   "supercluster": "laniakea",
   "note": "Great Attractor ka centre — Milky Way isi taraf khinch rahi hai.",
   "src": "NED + published"
  },
  {
   "id": "hercules",
   "name": "Hercules Cluster",
   "aliases": [
    "Hercules Cluster",
    "Abell 2151"
   ],
   "ra": 241.31206,
   "dec": 17.74292,
   "z": 0.036482,
   "mag": "13.8J",
   "dist_mly": 500,
   "dist_note": "published",
   "diam_mly": 15,
   "members": "≈300",
   "member_galaxies": [],
   "supercluster": "herculessc",
   "note": "Hercules Supercluster ka sabse rich cluster.",
   "src": "NED + published"
  },
  {
   "id": "leo",
   "name": "Leo Cluster",
   "aliases": [
    "Leo Cluster",
    "Abell 1367"
   ],
   "ra": 176.15607,
   "dec": 19.76245,
   "z": 0.021888,
   "mag": "13.5J",
   "dist_mly": 330,
   "dist_note": "published",
   "diam_mly": 10,
   "members": null,
   "member_galaxies": [],
   "supercluster": "comasc",
   "note": "Coma Supercluster ka hissa — spiral-rich cluster.",
   "src": "NED + published"
  },
  {
   "id": "ursamajor",
   "name": "Ursa Major Cluster",
   "aliases": [
    "UMa Cluster"
   ],
   "ra": null,
   "dec": null,
   "z": null,
   "mag": null,
   "dist_mly": 55,
   "dist_note": "estimate (z=0.003, Hubble flow)",
   "diam_mly": 12,
   "members": "≈60",
   "member_galaxies": [
    "m108",
    "m109"
   ],
   "supercluster": "laniakea",
   "note": "Spiral-rich cluster — M108 aur M109 iske members hain.",
   "src": "NED + published"
  }
 ],
 "superclusters": [
  {
   "id": "laniakea",
   "name": "Laniakea Supercluster",
   "aliases": [
    "Laniakea"
   ],
   "ra": 263.0,
   "dec": -39.0,
   "z": null,
   "dist_mly": 250,
   "diam_mly": 520,
   "members": "≈100,000 galaxies",
   "member_clusters": [
    "virgo",
    "fornax",
    "hydra",
    "centaurus",
    "norma",
    "ursamajor"
   ],
   "note": "Hamara supercluster — 'immense heaven' (Hawaiian). Milky Way isi me hai.",
   "src": "NED + published"
  },
  {
   "id": "virgosc",
   "name": "Virgo Supercluster (Local Supercluster)",
   "aliases": [
    "Virgo Supercluster",
    "Local Supercluster"
   ],
   "ra": 187.697,
   "dec": 12.339,
   "z": 0.00436,
   "dist_mly": 54,
   "diam_mly": 110,
   "members": "≈100 groups & clusters",
   "member_clusters": [
    "virgo",
    "fornax",
    "ursamajor"
   ],
   "note": "Local Supercluster — Virgo Cluster, Local Group aur Ursa Major Cluster isme hain.",
   "src": "published (centre = Virgo Cluster)"
  },
  {
   "id": "shapley",
   "name": "Shapley Supercluster",
   "aliases": [
    "Shapley Supercluster",
    "SCl 124"
   ],
   "ra": 196.491,
   "dec": -33.067,
   "z": 0.048,
   "dist_mly": 650,
   "diam_mly": 200,
   "members": ">8,000 galaxies, ~28 clusters",
   "member_clusters": [],
   "note": "Sabse massive paas ka supercluster — iski gravity poora Local Group khinchti hai.",
   "src": "NED + published"
  },
  {
   "id": "comasc",
   "name": "Coma Supercluster",
   "aliases": [
    "Coma Supercluster",
    "SCl 117"
   ],
   "ra": 186.028,
   "dec": 23.923,
   "z": 0.023,
   "dist_mly": 300,
   "diam_mly": 300,
   "members": "Coma + Leo clusters",
   "member_clusters": [
    "coma",
    "leo"
   ],
   "note": "Coma Cluster aur Leo Cluster ka supercluster.",
   "src": "NED + published (diameter estimate)"
  },
  {
   "id": "perseus-pisces",
   "name": "Perseus–Pisces Supercluster",
   "aliases": [
    "Perseus-Pisces Supercluster",
    "Perseus-Pisces Chain"
   ],
   "ra": 62.0,
   "dec": 18.0,
   "z": null,
   "dist_mly": 250,
   "diam_mly": 300,
   "members": "≈1,000+ galaxies (chain)",
   "member_clusters": [
    "perseus"
   ],
   "note": "Lambi chain jaisi structure — Perseus Cluster iska hissa hai.",
   "src": "NED + published (diameter estimate)"
  },
  {
   "id": "herculessc",
   "name": "Hercules Supercluster",
   "aliases": [
    "Hercules Supercluster"
   ],
   "ra": 236.763,
   "dec": 18.346,
   "z": 0.033356,
   "dist_mly": 500,
   "diam_mly": 330,
   "members": "≈300+ galaxies",
   "member_clusters": [
    "hercules"
   ],
   "note": "Hercules Cluster ka supercluster.",
   "src": "NED + published (diameter estimate)"
  },
  {
   "id": "horologium",
   "name": "Horologium–Reticulum Supercluster",
   "aliases": [
    "Horologium-Reticulum Supercluster",
    "Horologium Supercluster"
   ],
   "ra": 48.998,
   "dec": -49.117,
   "z": null,
   "dist_mly": 700,
   "diam_mly": 550,
   "members": "Unknown",
   "member_clusters": [],
   "note": "Sabse bade superclusters me se ek — ~550 million light-years across (estimate).",
   "src": "NED + published (distance/diameter estimates)"
  },
  {
   "id": "pisces-cetus",
   "name": "Pisces–Cetus Supercluster",
   "aliases": [
    "Pisces-Cetus Supercluster"
   ],
   "ra": 9.224,
   "dec": -20.425,
   "z": null,
   "dist_mly": 800,
   "diam_mly": 1000,
   "members": "Unknown",
   "member_clusters": [],
   "note": "Sabse lambi filament structures me se ek — ~1 billion light-years lambi (estimate).",
   "src": "NED + published (distance/diameter estimates)"
  },
  {
   "id": "saraswati",
   "name": "Saraswati Supercluster",
   "aliases": [
    "Saraswati"
   ],
   "ra": 354.421,
   "dec": 0.276,
   "z": 0.276,
   "dist_mly": 4000,
   "diam_mly": 652,
   "members": "≥43 clusters, mass 2×10¹⁶ M☉",
   "member_clusters": [],
   "note": "2017 me Indian astronomers (IUCAA/IISER Pune, Bagchi et al.) ne discover kiya — centre: Abell 2631.",
   "src": "published (Bagchi et al. 2017, ApJ 844:25; centre = Abell 2631, NED)"
  }
 ],
 "near_hosts": [
  {
   "host": "Proxima Cen",
   "ra": 217.3934657,
   "dec": -62.6761821,
   "dist_pc": 1.30119,
   "spectype": "M5.5 V",
   "teff": 2900.0,
   "planets": 2,
   "disc_year": 2016
  },
  {
   "host": "Barnard's star",
   "ra": 269.4486144,
   "dec": 4.7379808,
   "dist_pc": 1.82655,
   "spectype": "M3.5-4 V",
   "teff": 3195.0,
   "planets": 4,
   "disc_year": 2025
  },
  {
   "host": "eps Eri",
   "ra": 53.2284306,
   "dec": -9.4581715,
   "dist_pc": 3.2026,
   "spectype": "K2 V",
   "teff": 5020.38,
   "planets": 1,
   "disc_year": 2000
  },
  {
   "host": "GJ 887",
   "ra": 346.5027573,
   "dec": -35.8473489,
   "dist_pc": 3.28679,
   "spectype": "M1 V",
   "teff": 3688.0,
   "planets": 4,
   "disc_year": 2020
  },
  {
   "host": "Ross 128",
   "ra": 176.9376036,
   "dec": 0.7992898,
   "dist_pc": 3.37454,
   "spectype": "M4",
   "teff": 3192.0,
   "planets": 1,
   "disc_year": 2017
  },
  {
   "host": "Gl 725 A",
   "ra": 280.6834312,
   "dec": 59.638109,
   "dist_pc": 3.5214,
   "spectype": "M3",
   "teff": 3433.0,
   "planets": 1,
   "disc_year": 2025
  },
  {
   "host": "GJ 15 A",
   "ra": 4.6126677,
   "dec": 44.0247296,
   "dist_pc": 3.56228,
   "spectype": "M1",
   "teff": 3607.0,
   "planets": 2,
   "disc_year": 2014
  },
  {
   "host": "tau Cet",
   "ra": 26.0093029,
   "dec": -15.9337987,
   "dist_pc": 3.60304,
   "spectype": "G8.5V",
   "teff": 5310.0,
   "planets": 3,
   "disc_year": 2017
  },
  {
   "host": "eps Ind A",
   "ra": 330.8714021,
   "dec": -56.7969023,
   "dist_pc": 3.63857,
   "spectype": "K5 V",
   "teff": 4700.0,
   "planets": 1,
   "disc_year": 2019
  },
  {
   "host": "GJ 1061",
   "ra": 54.0032486,
   "dec": -44.5143104,
   "dist_pc": 3.67278,
   "spectype": "M5.5 V",
   "teff": 2953.0,
   "planets": 3,
   "disc_year": 2020
  },
  {
   "host": "YZ Cet",
   "ra": 18.1330792,
   "dec": -16.9962434,
   "dist_pc": 3.71207,
   "spectype": "M4.5 V",
   "teff": 3151.0,
   "planets": 3,
   "disc_year": 2017
  },
  {
   "host": "Teegarden's Star",
   "ra": 43.2691449,
   "dec": 16.8649024,
   "dist_pc": 3.83078,
   "spectype": "M7.0 V",
   "teff": 3034.0,
   "planets": 3,
   "disc_year": 2019
  },
  {
   "host": "Kapteyn",
   "ra": 77.9586613,
   "dec": -45.0430198,
   "dist_pc": 3.93305,
   "spectype": "M2.0V",
   "teff": 3550.0,
   "planets": 1,
   "disc_year": 2014
  },
  {
   "host": "Wolf 1061",
   "ra": 247.5748276,
   "dec": -12.6676866,
   "dist_pc": 4.30592,
   "spectype": "M3.5",
   "teff": 3342.0,
   "planets": 3,
   "disc_year": 2015
  },
  {
   "host": "GJ 9066",
   "ra": 30.0588307,
   "dec": 13.0443172,
   "dist_pc": 4.471,
   "spectype": "M5.0 V",
   "teff": 3154.0,
   "planets": 1,
   "disc_year": 2020
  },
  {
   "host": "GJ 674",
   "ra": 262.1700476,
   "dec": -46.8989826,
   "dist_pc": 4.54896,
   "spectype": "M2.5",
   "teff": 3600.0,
   "planets": 1,
   "disc_year": 2007
  },
  {
   "host": "GJ 687",
   "ra": 264.1041731,
   "dec": 68.3336741,
   "dist_pc": 4.54939,
   "spectype": "M3.0V",
   "teff": 3413.0,
   "planets": 2,
   "disc_year": 2020
  },
  {
   "host": "GJ 876",
   "ra": 343.3239737,
   "dec": -14.2665958,
   "dist_pc": 4.67517,
   "spectype": "M2.5V",
   "teff": 3293.74,
   "planets": 4,
   "disc_year": 2005
  },
  {
   "host": "GJ 1002",
   "ra": 1.6764641,
   "dec": -7.5462123,
   "dist_pc": 4.84867,
   "spectype": "M5.5 V",
   "teff": 3024.0,
   "planets": 2,
   "disc_year": 2022
  },
  {
   "host": "GJ 832",
   "ra": 323.3912616,
   "dec": -49.0125169,
   "dist_pc": 4.96435,
   "spectype": "M2/3 V",
   "teff": 3472.0,
   "planets": 1,
   "disc_year": 2008
  },
  {
   "host": "GJ 682",
   "ra": 264.2610245,
   "dec": -44.3232519,
   "dist_pc": 5.00671,
   "spectype": "M3.5 V",
   "teff": 3028.0,
   "planets": 2,
   "disc_year": 2014
  },
  {
   "host": "GJ 3323",
   "ra": 75.4868824,
   "dec": -6.9485133,
   "dist_pc": 5.37484,
   "spectype": "M4",
   "teff": 3159.0,
   "planets": 2,
   "disc_year": 2017
  },
  {
   "host": "GJ 251",
   "ra": 103.7002499,
   "dec": 33.2664632,
   "dist_pc": 5.58057,
   "spectype": "M3.0 V",
   "teff": 3342.0,
   "planets": 2,
   "disc_year": 2025
  },
  {
   "host": "GJ 411",
   "ra": 165.834471,
   "dec": 35.972317,
   "dist_pc": 5.675773,
   "spectype": "M1.5 V",
   "teff": 3719.0,
   "planets": 2,
   "disc_year": 2019
  },
  {
   "host": "GJ 229",
   "ra": 92.6435993,
   "dec": -21.8677233,
   "dist_pc": 5.75624,
   "spectype": "M1.5V",
   "teff": 3564.0,
   "planets": 2,
   "disc_year": 2014
  },
  {
   "host": "HD 180617",
   "ra": 289.2277322,
   "dec": 5.1631615,
   "dist_pc": 5.91059,
   "spectype": "M2.5 V",
   "teff": 3534.0,
   "planets": 1,
   "disc_year": 2018
  },
  {
   "host": "GJ 273",
   "ra": 111.852091,
   "dec": 5.225807,
   "dist_pc": 5.921535,
   "spectype": "M3.5",
   "teff": 3382.0,
   "planets": 2,
   "disc_year": 2017
  },
  {
   "host": "HD 20794",
   "ra": 49.9997666,
   "dec": -43.0666533,
   "dist_pc": 6.00278,
   "spectype": "G8",
   "teff": 5401.0,
   "planets": 4,
   "disc_year": 2017
  },
  {
   "host": "HN Lib",
   "ra": 218.5684823,
   "dec": -12.5170062,
   "dist_pc": 6.24442,
   "spectype": "M4.0 V",
   "teff": 3347.0,
   "planets": 1,
   "disc_year": 2023
  },
  {
   "host": "GJ 896 A",
   "ra": 352.9700384,
   "dec": 19.9370011,
   "dist_pc": 6.26022,
   "spectype": "M3.5 V",
   "teff": 3345.0,
   "planets": 1,
   "disc_year": 2022
  },
  {
   "host": "GJ 581",
   "ra": 229.8564725,
   "dec": -7.7226935,
   "dist_pc": 6.2981,
   "spectype": "M3.0 V",
   "teff": 3500.0,
   "planets": 3,
   "disc_year": 2007
  },
  {
   "host": "GJ 338 B",
   "ra": 138.5916722,
   "dec": 52.6835211,
   "dist_pc": 6.33256,
   "spectype": "M0 V",
   "teff": 4014.0,
   "planets": 1,
   "disc_year": 2020
  },
  {
   "host": "GJ 625",
   "ra": 246.3557854,
   "dec": 54.3033625,
   "dist_pc": 6.47249,
   "spectype": "M2",
   "teff": 3499.0,
   "planets": 1,
   "disc_year": 2017
  },
  {
   "host": "HD 219134",
   "ra": 348.3372026,
   "dec": 57.1696255,
   "dist_pc": 6.53127,
   "spectype": "K3 V",
   "teff": 4913.0,
   "planets": 6,
   "disc_year": 2015
  },
  {
   "host": "Gl 725 B",
   "ra": 280.695353,
   "dec": 59.62706,
   "dist_pc": 6.842357,
   "spectype": "M4",
   "teff": 3379.0,
   "planets": 1,
   "disc_year": 2026
  },
  {
   "host": "LTT 1445 A",
   "ra": 45.4624781,
   "dec": -16.5944956,
   "dist_pc": 6.86929,
   "spectype": "M3.0",
   "teff": 3340.0,
   "planets": 2,
   "disc_year": 2022
  },
  {
   "host": "GJ 393",
   "ra": 157.2288672,
   "dec": 0.8378485,
   "dist_pc": 7.03149,
   "spectype": "M2.0 V",
   "teff": 3579.0,
   "planets": 1,
   "disc_year": 2021
  },
  {
   "host": "GJ 4274",
   "ra": 335.7805478,
   "dec": -17.6104078,
   "dist_pc": 7.23556,
   "spectype": "M4.5 V",
   "teff": 3228.0,
   "planets": 2,
   "disc_year": 2026
  },
  {
   "host": "GJ 667 C",
   "ra": 259.7510609,
   "dec": -34.9977651,
   "dist_pc": 7.24396,
   "spectype": "M1.5 V",
   "teff": 3350.0,
   "planets": 5,
   "disc_year": 2012
  },
  {
   "host": "GJ 514",
   "ra": 202.5040424,
   "dec": 10.3725387,
   "dist_pc": 7.61778,
   "spectype": "M0.5-1.0 V",
   "teff": 3728.0,
   "planets": 1,
   "disc_year": 2022
  },
  {
   "host": "GJ 3378",
   "ra": 90.2951302,
   "dec": 59.5931917,
   "dist_pc": 7.72274,
   "spectype": "M4 V",
   "teff": 3340.0,
   "planets": 1,
   "disc_year": 2026
  },
  {
   "host": "GJ 1151",
   "ra": 177.7304866,
   "dec": 48.3732334,
   "dist_pc": 8.03625,
   "spectype": "M 4.5V",
   "teff": 3280.0,
   "planets": 1,
   "disc_year": 2023
  },
  {
   "host": "GJ 486",
   "ra": 191.981531,
   "dec": 9.7494181,
   "dist_pc": 8.07426,
   "spectype": "M3.5 V",
   "teff": 3317.0,
   "planets": 1,
   "disc_year": 2021
  },
  {
   "host": "Gl 686",
   "ra": 264.4764878,
   "dec": 18.5959509,
   "dist_pc": 8.15728,
   "spectype": "M1.0 V",
   "teff": 3656.0,
   "planets": 1,
   "disc_year": 2018
  },
  {
   "host": "GJ 1289",
   "ra": 355.7813464,
   "dec": 36.5363314,
   "dist_pc": 8.35147,
   "spectype": "M4.5 Ve",
   "teff": 3296.0,
   "planets": 1,
   "disc_year": 2024
  },
  {
   "host": "61 Vir",
   "ra": 199.596455,
   "dec": -18.3157745,
   "dist_pc": 8.50332,
   "spectype": "G5 V",
   "teff": 5577.0,
   "planets": 3,
   "disc_year": 2009
  },
  {
   "host": "CD Cet",
   "ra": 48.3530155,
   "dec": 4.7751881,
   "dist_pc": 8.60715,
   "spectype": "M5.0 V",
   "teff": 3130.0,
   "planets": 1,
   "disc_year": 2020
  },
  {
   "host": "HD 192310",
   "ra": 303.8284712,
   "dec": -27.0337556,
   "dist_pc": 8.79687,
   "spectype": "K3V",
   "teff": 5166.0,
   "planets": 2,
   "disc_year": 2011
  },
  {
   "host": "GJ 849",
   "ra": 332.4229938,
   "dec": -4.6408317,
   "dist_pc": 8.80058,
   "spectype": "M3.5",
   "teff": 3467.0,
   "planets": 2,
   "disc_year": 2006
  },
  {
   "host": "GJ 433",
   "ra": 173.8619194,
   "dec": -32.5436302,
   "dist_pc": 9.06456,
   "spectype": "M2V",
   "teff": 3461.0,
   "planets": 3,
   "disc_year": 2013
  },
  {
   "host": "GJ 367",
   "ra": 146.121464,
   "dec": -45.7790165,
   "dist_pc": 9.41263,
   "spectype": "M1.0 V",
   "teff": 3522.0,
   "planets": 3,
   "disc_year": 2023
  },
  {
   "host": "GJ 357",
   "ra": 144.0074644,
   "dec": -21.6650634,
   "dist_pc": 9.44181,
   "spectype": "M2.5 V",
   "teff": 3505.0,
   "planets": 3,
   "disc_year": 2019
  },
  {
   "host": "HD 285968",
   "ra": 70.7353853,
   "dec": 18.953358,
   "dist_pc": 9.47045,
   "spectype": "M2 V",
   "teff": 3703.49,
   "planets": 1,
   "disc_year": 2008
  },
  {
   "host": "GJ 3512",
   "ra": 130.3316616,
   "dec": 59.4918364,
   "dist_pc": 9.48637,
   "spectype": "M5.5 V",
   "teff": 3141.0,
   "planets": 2,
   "disc_year": 2020
  },
  {
   "host": "G 192-15",
   "ra": 90.6220931,
   "dec": 49.861939,
   "dist_pc": 9.53114,
   "spectype": "M5.0 V",
   "teff": 2999.0,
   "planets": 2,
   "disc_year": 2025
  },
  {
   "host": "Wolf 1069",
   "ra": 306.5242477,
   "dec": 58.5753044,
   "dist_pc": 9.58341,
   "spectype": "M5.0 V",
   "teff": 3158.0,
   "planets": 1,
   "disc_year": 2023
  },
  {
   "host": "GJ 680",
   "ra": 263.8072214,
   "dec": -48.6788427,
   "dist_pc": 9.67315,
   "spectype": "K5",
   "teff": 3563.0,
   "planets": 1,
   "disc_year": 2022
  },
  {
   "host": "AU Mic",
   "ra": 311.2911369,
   "dec": -31.34245,
   "dist_pc": 9.7221,
   "spectype": "M1 V",
   "teff": 3540.0,
   "planets": 4,
   "disc_year": 2021
  },
  {
   "host": "GJ 436",
   "ra": 175.5505363,
   "dec": 26.7030669,
   "dist_pc": 9.75321,
   "spectype": "M2.5 V",
   "teff": 3586.11,
   "planets": 1,
   "disc_year": 2004
  },
  {
   "host": "Gl 49",
   "ra": 15.6687321,
   "dec": 62.3454386,
   "dist_pc": 9.8528,
   "spectype": "M1.5 V",
   "teff": 3805.0,
   "planets": 1,
   "disc_year": 2019
  }
 ]
}""")
COSMOS_JSON = json.dumps(COSMOS).encode("utf-8")


# ============================================================ v4.2 Track B
# Famous nebulae + schematic cosmic web. Positions/distances VERIFIED
# (SIMBAD / Wikipedia infobox values, 2026-12-05; har entry ka source
# CHANGES.md me hai). RA/Dec decimal degrees (J2000). dist_ly: published
# value; koi estimate invent nahi kiya — jahan value disputed hai wahan
# sabse zyada cited (Wikipedia/SIMBAD) value li gayi hai. ang_size:
# apparent size arcmin me (lamba axis). type_key: marker colour ke liye.
NEBULAE = [
    {"id": "m42", "name": "Orion Nebula", "catalog": "M42 / NGC 1976",
     "type": "Emission + reflection nebula (H II region)",
     "type_key": "emission", "ra": 83.8221, "dec": -5.3911,
     "dist_ly": 1267, "ang_size": 85, "constellation": "Orion",
     "note": "Sabse paas ka massive star-forming region.",
     "src": "Wikipedia / SIMBAD (RA 05h 35m 17.3s, Dec -05° 23′ 28″; 1,267±5.4 ly)"},
    {"id": "ngc3372", "name": "Carina Nebula", "catalog": "NGC 3372",
     "type": "Emission nebula (H II region)",
     "type_key": "emission", "ra": 161.2792, "dec": -59.8667,
     "dist_ly": 7500, "ang_size": 120, "constellation": "Carina",
     "note": "Milky Way ke sabse bade star-forming regions me se ek; Eta Carinae isi me hai.",
     "src": "Wikipedia / SIMBAD (RA 10h 45m 07s, Dec -59° 52′ 00″; ~7,500 ly)"},
    {"id": "m16", "name": "Eagle Nebula", "catalog": "M16 / NGC 6611",
     "type": "Emission nebula (H II region)",
     "type_key": "emission", "ra": 274.7, "dec": -13.8067,
     "dist_ly": 7000, "ang_size": 7, "constellation": "Serpens",
     "note": "Pillars of Creation yahin hain.",
     "src": "Wikipedia / SIMBAD (RA 18h 18m 48s, Dec -13° 48′ 24″; ~7,000 ly)"},
    {"id": "m8", "name": "Lagoon Nebula", "catalog": "M8 / NGC 6523",
     "type": "Emission nebula (H II region)",
     "type_key": "emission", "ra": 270.9458, "dec": -24.3867,
     "dist_ly": 4100, "ang_size": 90, "constellation": "Sagittarius",
     "note": "Naked eye se dikhne wala bright stellar nursery.",
     "src": "Wikipedia / SIMBAD (RA 18h 03m 47s, Dec -24° 23′ 12″; ~4,100 ly)"},
    {"id": "m20", "name": "Trifid Nebula", "catalog": "M20 / NGC 6514",
     "type": "Emission + reflection + dark nebula",
     "type_key": "emission", "ra": 270.675, "dec": -22.9717,
     "dist_ly": 5200, "ang_size": 28, "constellation": "Sagittarius",
     "note": "Teen dark dust lanes isey teen hisson me baantti hain.",
     "src": "Wikipedia / SIMBAD (RA 18h 02m 42s, Dec -22° 58′ 18″; ~5,200 ly)"},
    {"id": "ngc2237", "name": "Rosette Nebula", "catalog": "NGC 2237",
     "type": "Emission nebula (H II region)",
     "type_key": "emission", "ra": 97.9875, "dec": 4.9417,
     "dist_ly": 5200, "ang_size": 80, "constellation": "Monoceros",
     "note": "Beech me NGC 2244 young star cluster hai.",
     "src": "Wikipedia / SIMBAD (RA 06h 31m 57s, Dec +04° 56′ 30″; ~5,200 ly)"},
    {"id": "ngc2070", "name": "Tarantula Nebula", "catalog": "NGC 2070 / 30 Doradus",
     "type": "Emission nebula (giant H II starburst region)",
     "type_key": "emission", "ra": 84.6733, "dec": -69.0928,
     "dist_ly": 162000, "ang_size": 40, "constellation": "Dorado",
     "note": "Local Group ka sabse bada aur active star-forming region — Large Magellanic Cloud me hai.",
     "src": "Wikipedia / SIMBAD (RA 05h 38m 41.6s, Dec -69° 05′ 34″; ~162,000 ly, LMC distance)"},
    {"id": "m1", "name": "Crab Nebula", "catalog": "M1 / NGC 1952",
     "type": "Supernova remnant",
     "type_key": "remnant", "ra": 83.6332, "dec": 22.0145,
     "dist_ly": 6500, "ang_size": 6, "constellation": "Taurus",
     "note": "1054 AD ke supernova ka bacha hua hissa; beech me pulsar hai.",
     "src": "Wikipedia / SIMBAD (RA 05h 34m 31.97s, Dec +22° 00′ 52.1″; ~6,500 ly)"},
    {"id": "m57", "name": "Ring Nebula", "catalog": "M57 / NGC 6720",
     "type": "Planetary nebula",
     "type_key": "planetary", "ra": 283.3962, "dec": 33.0292,
     "dist_ly": 2300, "ang_size": 1.4, "constellation": "Lyra",
     "note": "Marte hue Sun jaise star ki gas shell — upar se dikhne wala ring.",
     "src": "Wikipedia / SIMBAD (RA 18h 53m 35.08s, Dec +33° 01′ 45″; 2.3 kly)"},
    {"id": "m27", "name": "Dumbbell Nebula", "catalog": "M27 / NGC 6853",
     "type": "Planetary nebula",
     "type_key": "planetary", "ra": 299.9014, "dec": 22.7211,
     "dist_ly": 1360, "ang_size": 8, "constellation": "Vulpecula",
     "note": "Pehli discover ki gayi planetary nebula (1764).",
     "src": "Wikipedia / SIMBAD (RA 19h 59m 36.34s, Dec +22° 43′ 16.1″; 1.36 kly)"},
    {"id": "ngc7293", "name": "Helix Nebula", "catalog": "NGC 7293",
     "type": "Planetary nebula",
     "type_key": "planetary", "ra": 337.4106, "dec": -20.8372,
     "dist_ly": 650, "ang_size": 25, "constellation": "Aquarius",
     "note": "Sabse paas ki bright planetary nebulae me se ek.",
     "src": "Wikipedia / SIMBAD (RA 22h 29m 38.55s, Dec -20° 50′ 13.8″; ~650 ly)"},
    {"id": "b33", "name": "Horsehead Nebula", "catalog": "Barnard 33",
     "type": "Dark nebula",
     "type_key": "dark", "ra": 85.2458, "dec": -2.4583,
     "dist_ly": 1500, "ang_size": 8, "constellation": "Orion",
     "note": "Bright nebula IC 434 ke saamne dark gas-dust silhouette.",
     "src": "Wikipedia / SIMBAD (RA 05h 40m 59.0s, Dec -02° 27′ 30.0″; ~1,500 ly)"},
    {"id": "m17", "name": "Omega Nebula", "catalog": "M17 / NGC 6618",
     "type": "Emission nebula (H II region)",
     "type_key": "emission", "ra": 275.1958, "dec": -16.1717,
     "dist_ly": 5500, "ang_size": 46, "constellation": "Sagittarius",
     "note": "Swan Nebula bhi kehte hain.",
     "src": "Wikipedia / SIMBAD (RA 18h 20m 47s, Dec -16° 10′ 18″; ~5,500 ly)"},
    {"id": "ngc7000", "name": "North America Nebula", "catalog": "NGC 7000",
     "type": "Emission nebula (H II region)",
     "type_key": "emission", "ra": 314.6996, "dec": 44.5281,
     "dist_ly": 2590, "ang_size": 120, "constellation": "Cygnus",
     "note": "Shape North America continent jaisi dikhti hai.",
     "src": "Wikipedia / SIMBAD (RA 20h 58m 47.9s, Dec +44° 31′ 41″; ~2,590 ly)"},
]
NEBULAE_JSON = json.dumps(
    {"nebulae": NEBULAE,
     "meta": {"count": len(NEBULAE),
              "sources": "SIMBAD (CDS) + Wikipedia infobox values, verified 2026-12-05",
              "note": "Positions/distances are catalog values. 3D markers and detail-panel "
                      "images are procedural visualizations, not real photos."}}
).encode("utf-8")


def _web_xyz(ra, dec, d_mly):
    """Linear 3D position in Mly (cosmicRealPos ka Python twin)."""
    rar = math.radians(ra or 0.0)
    decr = math.radians(dec or 0.0)
    d = d_mly or 0.0
    return (d * math.cos(decr) * math.cos(rar),
            d * math.sin(decr),
            -d * math.cos(decr) * math.sin(rar))


def _build_cosmic_web():
    """SCHEMATIC cosmic web — sirf v4.0 COSMOS ke KNOWN positions se.

    Filaments: (a) har supercluster ka nearest supercluster neighbour
    (linear 3D distance se, RA/Dec/dist_mly se) — duplicates hatakar;
    (b) har supercluster se uske member_clusters (COSMOS me listed).
    Voids: 4 sabse door supercluster pairs ke beech ke gaps — centre =
    pair ka midpoint, radius = separation ka 42%. Ye MEASURED filament
    structure NAHI hai — sirf known cluster positions se bana schematic
    hai; UI aur code dono me aisa hi likha hai.
    """
    scs = [s for s in COSMOS.get("superclusters", [])
           if s.get("ra") is not None and s.get("dist_mly")]
    clus = {c["id"]: c for c in COSMOS.get("clusters", [])
            if c.get("ra") is not None and c.get("dist_mly")}
    pos = {s["id"]: _web_xyz(s["ra"], s["dec"], s["dist_mly"]) for s in scs}

    def _dist(a, b):
        pa, pb = pos[a], pos[b]
        return math.sqrt(sum((x - y) ** 2 for x, y in zip(pa, pb)))

    filaments = []
    seen = set()
    for s in scs:
        others = [o for o in scs if o["id"] != s["id"]]
        if not others:
            continue
        near = min(others, key=lambda o: _dist(s["id"], o["id"]))
        key = tuple(sorted((s["id"], near["id"])))
        if key not in seen:
            seen.add(key)
            filaments.append({"a": {"kind": "supercluster", "id": s["id"]},
                              "b": {"kind": "supercluster", "id": near["id"]},
                              "basis": "nearest supercluster neighbour"})
    for s in scs:
        for cid in s.get("member_clusters") or []:
            if cid in clus:
                filaments.append({"a": {"kind": "supercluster", "id": s["id"]},
                                  "b": {"kind": "cluster", "id": cid},
                                  "basis": "member cluster (COSMOS)"})
    pairs = []
    for i, a in enumerate(scs):
        for b in scs[i + 1:]:
            pairs.append((_dist(a["id"], b["id"]), a, b))
    pairs.sort(key=lambda t: -t[0])
    voids = []
    for sep, a, b in pairs[:4]:
        pa, pb = pos[a["id"]], pos[b["id"]]
        mid = tuple((x + y) / 2 for x, y in zip(pa, pb))
        dist_mid = math.sqrt(sum(v * v for v in mid))
        dec = math.degrees(math.asin(max(-1.0, min(1.0, mid[1] / dist_mid)))) \
            if dist_mid else 0.0
        ra = math.degrees(math.atan2(-mid[2], mid[0])) % 360.0
        voids.append({"name": "Schematic void — %s ↔ %s" % (a["name"], b["name"]),
                      "ra": round(ra, 2), "dec": round(dec, 2),
                      "dist_mly": round(math.sqrt(sum(v * v for v in mid)), 1),
                      "radius_mly": round(sep * 0.42, 1),
                      "between": [a["id"], b["id"]]})
    return {"filaments": filaments, "voids": voids,
            "label": "Cosmic web — SCHEMATIC visualization from known "
                     "cluster positions, NOT measured filament structure",
            "method": "Filaments: nearest-neighbour + member-cluster links "
                      "between the 9 superclusters / 10 clusters of the v4.0 "
                      "COSMOS catalog. Voids: midpoints of the 4 most distant "
                      "supercluster pairs (radius 42% of separation). "
                      "No measured filament data used.",
            "counts": {"filaments": len(filaments), "voids": len(voids)}}


COSMIC_WEB = _build_cosmic_web()
COSMIC_WEB_JSON = json.dumps(COSMIC_WEB).encode("utf-8")


# ============================================================ v4.0 COSMIC ATLAS
# Galaxy textures — procedural 3D galaxy disks (square, black background).
# Ye PHOTOS nahi hain: kisi telescope ne in galaxies ko aise upar se
# photograph nahi kiya — ye unke TYPE ki procedural ARTIST'S IMPRESSIONS
# hain (v4.1 A1 quality — Milky Way reference image jaisi: neele arms,
# peela core, laal HII patches; elliptical smooth golden, ring/lenticular/
# irregular/dwarf/interacting har type apni pehchan ke saath). Seeded
# (viz + naam) isliye har galaxy distinct dikhti hai aur har run me ek
# jaisi; bulge factor catalog se aata hai. UI me saaf likha hai ki ye
# visualization hai. Background pure black hai, taaki THREE.AdditiveBlending
# se sirf galaxy chamke, kaala hissa na dikhe.
# Sizes: map view 1024x1024 (fast, disk chhote dikhte hain), detail
# panel 4096x4096 (4K — user ki quality rule: size ki koi limit nahi).
# Disk cache: interactive/textures/galaxies[/4k]/, suffix _v41 (v4.1).
GALAXY_TEX_DIR = BASE / "interactive" / "textures" / "galaxies"
GALAXY_TEX4K_DIR = BASE / "interactive" / "textures" / "galaxies4k"
GALAXY_VIZ = {"spiral", "barred", "elliptical", "lenticular",
              "irregular", "dwarf", "ring", "interacting"}


_GALAXY_BULGE = {g["id"]: float(g.get("bulge") or 0.55)
                  for g in COSMOS.get("galaxies", [])}


def _galaxy_rgb(viz, name, size, bulge=0.55):
    """Square RGB float array (size x size, 0..1), galaxy centred.

    v4.1 — A1 quality, har TYPE apni pehchan ke saath (Lucifer ki rule):
    * spiral / barred — Milky Way reference image jaisi: neele broad
      spiral arms (2 main + spurs), peela bright bulge (barred me bar),
      arms ke along laal HII dots, thin blue disk, dust lanes. Milky Way
      (name "mw") ke liye fixed reference params (pitch 12 deg, 140 HII).
    * elliptical — smooth golden ellipsoid, r^1/4 profile, koi arms nahi.
    * lenticular — bada golden bulge + smooth pale disk, patli dust ring.
    * irregular — scattered blue clumps + HII, koi symmetry nahi.
    * dwarf — chhoti faint diffuse blob, pale blue-white.
    * ring — bright blue-white ring + faint golden core.
    * interacting — do offset golden cores + tidal arcs + clumps.
    Ye PHOTOS nahi hain — procedural ARTIST'S IMPRESSIONS hain (sirf
    Sun ki photo real hai). UI me saaf likha hai ki ye visualization hai.
    Background pure black (AdditiveBlending). Seeded (viz + naam) — har
    galaxy distinct aur har run me ek jaisi. Bulge factor catalog se aata
    hai (Sombrero 0.85, dwarfs 1.0, M33 0.25).
    """
    rng = np.random.default_rng(zlib.crc32((viz + "|" + name).encode("utf-8")))
    s = int(size)
    yy = np.arange(s, dtype=np.float32)[:, None]
    xx = np.arange(s, dtype=np.float32)[None, :]
    x = (xx - s / 2) / (s / 2)
    y = (yy - s / 2) / (s / 2)
    r = np.sqrt(x * x + y * y)
    th = np.arctan2(y, x)

    def _mottle(n=48):
        """Smooth large-scale cloudy field (0..1)."""
        small = rng.standard_normal((n, n)).astype(np.float32)
        small = (small - small.min()) / (np.ptp(small) + 1e-9)
        return np.array(Image.fromarray((small * 255).astype(np.uint8)).resize(
            (s, s), Image.BILINEAR), dtype=np.float32) / 255.0

    def _hii(pts):
        """Red HII dots: pts = list of (x, y, sigma_frac, amp)."""
        if not pts:
            return np.zeros((s, s), dtype=np.float32)
        img = Image.new("L", (s, s), 0)
        dr = ImageDraw.Draw(img)
        for (px, py, sg, amp) in pts:
            cx = (px + 1.0) * 0.5 * s
            cy = (py + 1.0) * 0.5 * s
            rad = max(1.0, sg * s)
            dr.ellipse([cx - rad, cy - rad, cx + rad, cy + rad],
                       fill=int(min(1.0, amp) * 255))
        img = img.filter(ImageFilter.GaussianBlur(max(1.0, s / 1024.0)))
        return np.array(img, dtype=np.float32) / 255.0

    def _arm_points(n, pitch, arms=2, scatter=0.09, inter=0.10):
        """Points lying on log-spiral arms (HII dots ke liye)."""
        pts = []
        tanp = np.tan(np.deg2rad(pitch))
        for _ in range(n):
            rr = float(rng.uniform(0.15, 0.95))
            if rng.random() > np.exp(-(rr - 0.15) / 0.45) + 0.15:
                continue
            k = int(rng.integers(0, arms))
            base = np.log(max(rr, 1e-3)) / tanp + k * (2 * np.pi / arms)
            if rng.random() < inter:
                ang = float(rng.uniform(-np.pi, np.pi))
            else:
                ang = base + float(rng.normal(0, scatter))
            pts.append((rr * np.cos(ang), rr * np.sin(ang),
                        float(rng.uniform(0.002, 0.006)),
                        float(rng.uniform(0.6, 1.0))))
        return pts

    def _speckle(bright, density=0.9986, gain=2.2):
        sp = (rng.random((s, s), dtype=np.float32) > density).astype(np.float32)
        return sp * np.clip(bright * gain, 0, 1) * 0.9

    def _finish(rgb, bright):
        rgb = rgb / (1.0 + 0.9 * rgb)
        rgb = np.sqrt(np.clip(rgb, 0, 1)) * np.clip(bright, 0, 1.15)[..., None]
        rgb = np.clip(rgb, 0, 1)
        # Saturation boost — neela aur peela tone-map me dhul na jaaye.
        lum = rgb.mean(axis=2, keepdims=True)
        rgb = np.clip(lum + (rgb - lum) * 1.5, 0, 1)
        seed = zlib.crc32(np.ascontiguousarray(
            (rgb[::16, ::16] * 255).astype(np.uint8)).tobytes())
        grng = np.random.default_rng(seed)
        grain = grng.standard_normal((s, s, 1)).astype(np.float32) * 0.012
        return np.clip(rgb + grain, 0, 1)

    mot = 0.6 + 0.8 * _mottle()
    mot_fine = 0.7 + 0.6 * _mottle(96)

    if viz in ("spiral", "barred"):
        is_mw = (name == "mw")
        # Reference jaisi khuli sweeping arms (pitch ~20 deg) — tight
        # pinwheel nahi. Arms centre ke paas fade (core peela dikhe).
        pitch = 20.0 if is_mw else float(rng.uniform(17.0, 23.0))
        tanp = np.tan(np.deg2rad(pitch))
        arm_phase = th - np.log(np.maximum(r, 1e-3)) / tanp
        arm = (0.5 + 0.5 * np.cos(2.0 * arm_phase)) ** 1.5
        arm *= np.exp(-r / 0.45) * (r < 0.98)
        arm *= mot * mot_fine
        arm *= np.clip((r - 0.08) / 0.20, 0, 1)
        arm2 = (0.5 + 0.5 * np.cos(2.0 * arm_phase + 1.9)) ** 2.0
        arm2 *= np.exp(-r / 0.5) * (r < 0.98) * 0.38 * mot
        arm2 *= np.clip((r - 0.08) / 0.20, 0, 1)  # spurs bhi centre me na ghusein
        arm = arm + arm2
        disk = np.exp(-r / 0.32) * (r < 1.0)
        core = np.exp(-((r / 0.13) ** 2)) + np.exp(-r / 0.20) * 0.5
        ib = core * (0.35 + 0.65 * bulge)
        idisk = disk * 0.5 * (0.6 + 0.4 * mot)
        iarm = arm * 1.35
        dust = np.maximum(0.0, np.cos(2.0 * arm_phase + 0.55)) ** 6.0
        dust *= np.exp(-r / 0.35) * (r < 0.9)
        dust *= np.clip((r - 0.10) / 0.15, 0, 1)  # core peela saaf rahe
        ibar = np.zeros_like(r)
        if viz == "barred":
            ba = 0.5 if is_mw else float(rng.uniform(0, np.pi))
            u = x * np.cos(ba) + y * np.sin(ba)
            v = -x * np.sin(ba) + y * np.cos(ba)
            blen = 0.34 if is_mw else 0.30
            ibar = np.exp(-((u / blen) ** 2) - ((v / 0.08) ** 2))
            ib = ib + ibar * (1.1 if is_mw else 0.6)
        bright = ib + idisk + iarm
        bright = bright * (1.0 - 0.55 * dust)
        n_hii = 140 if is_mw else int(rng.integers(80, 130))
        hii = _hii(_arm_points(n_hii, pitch))
        col_b = np.array([1.0, 0.80, 0.45], dtype=np.float32)
        col_bar = np.array([1.0, 0.68, 0.30], dtype=np.float32)
        col_d = np.array([0.16, 0.28, 0.85], dtype=np.float32)
        col_a = np.array([0.35, 0.58, 1.0], dtype=np.float32)
        col_h = np.array([1.0, 0.16, 0.30], dtype=np.float32)
        rgb = (ib[..., None] * col_b + ibar[..., None] * col_bar
               + idisk[..., None] * col_d
               + iarm[..., None] * col_a + hii[..., None] * col_h * 0.9)
        # Star grain: reference me poori disk taaron se bhari hai.
        # Arms + disk ki brightness ke hisaab se random star pixels.
        wmap = np.clip(iarm + idisk * 0.7, 0, 1.0)
        n_star = 60000 if size >= 2048 else 25000
        tries = 0
        placed = 0
        while placed < n_star and tries < n_star * 6:
            k = 9000
            ys = rng.integers(0, size, k)
            xs = rng.integers(0, size, k)
            acc = rng.random(k) < wmap[ys, xs]
            ys, xs = ys[acc], xs[acc]
            tries += k
            if len(ys) == 0:
                continue
            take = min(len(ys), n_star - placed)
            ys, xs = ys[:take], xs[:take]
            sc = rng.uniform(0.6, 1.0, take)
            tint = rng.uniform(0, 1, take)
            rgb[ys, xs, 0] += sc * (0.75 + 0.25 * tint)
            rgb[ys, xs, 1] += sc * (0.85 + 0.15 * tint)
            rgb[ys, xs, 2] += sc
            placed += take
        bright = bright + _speckle(bright)
        return _finish(rgb, bright)

    if viz == "elliptical":
        flat = float(rng.uniform(0.62, 0.85))
        re = np.sqrt(x * x + (y / flat) ** 2)
        prof = np.exp(-1.9 * np.power(np.maximum(re, 1e-3), 0.25))
        prof = prof + np.exp(-re / 0.25) * 0.5
        prof = prof * (0.88 + 0.24 * _mottle(32)) * 1.7
        t = np.clip((re - 0.05) / 0.75, 0, 1)
        col_core = np.array([1.0, 0.90, 0.68], dtype=np.float32)
        col_mid = np.array([1.0, 0.76, 0.38], dtype=np.float32)
        col_out = np.array([0.68, 0.46, 0.18], dtype=np.float32)
        w1 = np.clip(1.0 - t / 0.45, 0, 1)
        w3 = np.clip((t - 0.45) / 0.55, 0, 1)
        w2 = 1.0 - w1 - w3
        col = (w1[..., None] * col_core + w2[..., None] * col_mid
               + w3[..., None] * col_out)
        rgb = prof[..., None] * col
        bright = prof + _speckle(prof, density=0.9992, gain=1.6)
        return _finish(rgb, bright)

    if viz == "lenticular":
        core = np.exp(-((r / 0.13) ** 2)) + np.exp(-r / 0.20) * 0.5
        ib = core * (0.4 + 0.6 * bulge)
        disk = np.exp(-r / 0.30) * (r < 1.0) * (0.75 + 0.25 * _mottle(48))
        ring_dust = np.exp(-(((r - 0.34) / 0.035) ** 2))
        bright = (ib + disk * 1.0) * (1.0 - 0.35 * ring_dust)
        col_b = np.array([1.0, 0.87, 0.60], dtype=np.float32)
        col_d = np.array([0.62, 0.64, 0.74], dtype=np.float32)
        rgb = ib[..., None] * col_b + disk[..., None] * col_d
        bright = bright + _speckle(bright, density=0.9990, gain=1.5)
        return _finish(rgb, bright)

    if viz == "irregular":
        disk = np.exp(-r / 0.38) * (r < 1.0) * (0.5 + 0.5 * _mottle(40))
        clump = np.zeros_like(r)
        centres = []
        for _ in range(10):
            cx0, cy0 = rng.uniform(-0.4, 0.4, 2)
            sg = float(rng.uniform(0.05, 0.18))
            centres.append((cx0, cy0, sg))
            clump = clump + float(rng.uniform(0.4, 1.0)) * np.exp(
                -(((x - cx0) ** 2 + (y - cy0) ** 2) / (sg * sg)))
        clump = np.clip(clump, 0, 1.3)
        pts = []
        for (cx0, cy0, sg) in centres:
            for _ in range(6):
                pts.append((cx0 + float(rng.normal(0, sg * 0.6)),
                            cy0 + float(rng.normal(0, sg * 0.6)),
                            float(rng.uniform(0.004, 0.014)),
                            float(rng.uniform(0.5, 1.0))))
        hii = _hii(pts)
        bright = disk * 0.7 + clump * 0.85
        col_d = np.array([0.40, 0.50, 0.90], dtype=np.float32)
        col_a = np.array([0.62, 0.74, 1.0], dtype=np.float32)
        col_h = np.array([1.0, 0.25, 0.38], dtype=np.float32)
        rgb = (disk[..., None] * col_d * 0.7 + clump[..., None] * col_a * 0.9
               + hii[..., None] * col_h * 0.9)
        bright = bright + _speckle(bright)
        return _finish(rgb, bright)

    if viz == "dwarf":
        rr = r * 1.35
        core = np.exp(-((rr / 0.14) ** 2)) * 0.8
        disk = np.exp(-rr / 0.20) * 0.35 * (0.7 + 0.3 * _mottle(32))
        bright = (core + disk) * 1.25
        col = np.array([0.78, 0.83, 1.0], dtype=np.float32)
        rgb = bright[..., None] * col
        bright = bright + _speckle(bright, density=0.9990, gain=1.5)
        return _finish(rgb, bright)

    if viz == "ring":
        ring = np.exp(-(((r - 0.42) / 0.055) ** 2))
        ring = ring * (0.65 + 0.7 * _mottle(64))
        core = np.exp(-((r / 0.07) ** 2)) * 0.9 + np.exp(-r / 0.15) * 0.3
        disk = np.exp(-r / 0.35) * 0.10 * (0.7 + 0.3 * mot)
        bright = ring * 1.1 + core * 0.8 + disk
        col_r = np.array([0.65, 0.80, 1.0], dtype=np.float32)
        col_b = np.array([1.0, 0.85, 0.60], dtype=np.float32)
        rgb = (ring[..., None] * col_r + core[..., None] * col_b
               + disk[..., None] * col_r * 0.5)
        bright = bright + _speckle(bright, density=0.9990, gain=1.8)
        return _finish(rgb, bright)

    if viz == "interacting":
        ox, oy = 0.16, -0.10
        r2 = np.sqrt((x - ox) ** 2 + (y - oy) ** 2)
        core2 = np.exp(-((r2 / 0.07) ** 2))
        core = np.exp(-((r / 0.10) ** 2)) + np.exp(-r / 0.16) * 0.5
        pitch = float(rng.uniform(11.0, 16.0))
        tanp = np.tan(np.deg2rad(pitch))
        arm_phase = th - np.log(np.maximum(r, 1e-3)) / tanp
        arm = (0.5 + 0.5 * np.cos(2.0 * arm_phase)) ** 1.4
        arm *= np.exp(-r / 0.45) * (r < 0.98)
        arm *= mot * mot_fine
        arm2 = (0.5 + 0.5 * np.cos(2.0 * (np.arctan2(y - oy, x - ox)
                        - np.log(np.maximum(r2, 1e-3)) / tanp))) ** 1.4
        arm2 *= np.exp(-r2 / 0.4)
        arc = np.exp(-(((r - 0.62) / 0.07) ** 2))
        arc *= np.clip(0.5 + 0.5 * np.cos(th - 0.6), 0, 1) ** 1.5
        disk = np.exp(-r / 0.32) * (r < 1.0)
        ib = core * (0.35 + 0.65 * bulge) + core2 * 0.8
        idisk = disk * 0.5 * mot
        iarm = arm * 0.7 + arm2 * 0.7 + arc * 0.5
        bright = ib + idisk + iarm
        pts = []
        for _ in range(60):
            ang = float(rng.uniform(-np.pi, np.pi))
            rr = float(rng.uniform(0.45, 0.8))
            pts.append((rr * np.cos(ang), rr * np.sin(ang),
                        float(rng.uniform(0.004, 0.014)),
                        float(rng.uniform(0.5, 1.0))))
        hii = _hii(pts)
        col_b = np.array([1.0, 0.85, 0.55], dtype=np.float32)
        col_d = np.array([0.30, 0.42, 0.88], dtype=np.float32)
        col_a = np.array([0.55, 0.72, 1.0], dtype=np.float32)
        col_h = np.array([1.0, 0.25, 0.38], dtype=np.float32)
        rgb = (ib[..., None] * col_b + idisk[..., None] * col_d
               + iarm[..., None] * col_a + hii[..., None] * col_h * 0.9)
        bright = bright + _speckle(bright)
        return _finish(rgb, bright)

    raise ValueError(viz)


def _galaxy_jpeg(viz, name, hi):
    """JPEG bytes for one galaxy texture (disk-cached; memory cache bhi).
    hi=False: 1024x1024 (map view). hi=True: 4096x4096 (4K, detail panel).
    Cache filename me _v41 hai — v4.1 me SAARI galaxy textures nayi bani
    hain (A1 quality, type-wise), isliye purana _v40 cache kabhi nahi
    jeet sakta."""
    if viz not in GALAXY_VIZ:
        raise ValueError(viz)
    safe = "".join(c for c in name.lower() if c.isalnum() or c in "-_")
    if not safe:
        raise ValueError(name)
    key = ("galaxy", viz, safe, hi)
    with _tex_lock:
        if key in _tex_cache:
            return _tex_cache[key]
    cdir = GALAXY_TEX4K_DIR if hi else GALAXY_TEX_DIR
    cpath = cdir / (viz + "_" + safe + "_v41.jpg")
    if cpath.is_file():
        data = cpath.read_bytes()
    else:
        with _tex_gen_lock:
            rgb = _galaxy_rgb(viz, safe, 4096 if hi else 1024,
                            bulge=_GALAXY_BULGE.get(safe, 0.55))
            pil = Image.fromarray((rgb * 255).astype(np.uint8), mode="RGB")
            buf = io.BytesIO()
            pil.save(buf, format="JPEG", quality=95, optimize=True)
            data = buf.getvalue()
        cdir.mkdir(parents=True, exist_ok=True)
        cpath.write_bytes(data)
    with _tex_lock:
        _tex_cache[key] = data
    return data


def _real_photo_jpeg(fname, hi):
    """JPEG bytes from the real photo for a solar-system body, resized
    to the requested size (1024x512 / 4096x2048). Returns None when no
    real photo exists for this body. The resized result is cached on
    disk — and the cache is only trusted when it is newer than the
    photo, so an old procedural cache file can never win."""
    src = REAL_TEX_DIR / REAL_FILES[fname]
    if not src.is_file():
        return None
    cdir = SOLAR4K_DIR if hi else SOLAR_DIR
    cpath = cdir / (fname.strip("_") + ".jpg")
    if cpath.is_file() and cpath.stat().st_mtime >= src.stat().st_mtime:
        return cpath.read_bytes()
    with _tex_gen_lock:
        img = Image.open(src).convert("RGB")
        tw, th = (4096, 2048) if hi else (1024, 512)
        if img.size != (tw, th):
            img = img.resize((tw, th), Image.LANCZOS)
        buf = io.BytesIO()
        img.save(buf, format="JPEG", quality=95, optimize=True)
        data = buf.getvalue()
    cdir.mkdir(parents=True, exist_ok=True)
    cpath.write_bytes(data)
    return data


def _jpeg_bytes(rgb, cloud):
    # Photo-real finish (v3.3, viewer textures only — portraits
    # dobara render nahi hote): cloud shadows gehre + fine grain +
    # soft large-scale mottling, taaki smooth procedural fields
    # bade 4K globe par flat na lagein. Grain ka seed texture se
    # hi banta hai, isliye ek hi planet hamesha ek jaisa dikhta hai.
    if cloud is not None and np.any(cloud):
        shadow = np.roll(np.roll(cloud, 6, axis=0), 10, axis=1)
        rgb = np.array(rgb, dtype=np.float64) * (1 - 0.12 * shadow[..., None])
    img = rp.composite_clouds(rgb, cloud)
    seed = zlib.crc32(np.ascontiguousarray(img[::16, ::16]).tobytes())
    rng = np.random.default_rng(seed)
    h, w = img.shape[:2]
    grain = rng.standard_normal((h, w, 1)).astype(np.float32) * 0.012
    img = img + grain
    sh, sw = max(h // 64, 2), max(w // 64, 2)
    small = rng.standard_normal((sh, sw, 1)).astype(np.float32)
    small = (small - small.min()) / (np.ptp(small) + 1e-9)
    mottle = np.array(
        Image.fromarray((small[..., 0] * 255).astype(np.uint8)).resize(
            (w, h), Image.BILINEAR), dtype=np.float32) / 255.0
    img = img * (0.97 + 0.06 * mottle[..., None])
    img = np.clip(img, 0, 1)
    pil = Image.fromarray((img * 255).astype(np.uint8), mode="RGB")
    buf = io.BytesIO()
    pil.save(buf, format="JPEG", quality=95, optimize=True)
    return buf.getvalue()


class _hi_res:
    """Temporarily run the texture functions at 4096x2048 (4K).

    The smooth-field sigmas scale with TEX_H via SIG_SCALE, so all
    three globals must move together — otherwise features come out
    4x too fine. Only ever used while _tex_gen_lock is held."""

    def __enter__(self):
        self._old = (rp.TEX_H, rp.TEX_W, rp.SIG_SCALE)
        rp.TEX_H, rp.TEX_W = 2048, 4096
        rp.SIG_SCALE = 2.0 * rp.TEX_H / 384.0
        return self

    def __exit__(self, *exc):
        rp.TEX_H, rp.TEX_W, rp.SIG_SCALE = self._old
        return False


def _solar_texture_rgb(fname):
    """(rgb, cloud) for one of our Solar System's planets.

    PROCEDURAL FALLBACK ONLY — the live viewer now prefers the real
    NASA photos in data/real_textures/ (see _real_photo_jpeg). This
    runs only when a real photo file is missing. Explicit looks per
    planet (NASA reference look), NOT the generic exoplanet classifier
    — e.g. Venus must be creamy clouds, never a blue ocean world.
    Seeded from the name, so the picture is identical on every run."""
    rng = np.random.default_rng(zlib.crc32(fname.encode("utf-8")))
    if fname == "__mercury__":
        rgb, cloud = rp._texture_for("rocky_hot", rng, 440)
        grey = rgb.mean(axis=2, keepdims=True)
        rgb = 0.4 * rgb + 0.6 * grey  # Mercury: grey cratered rock
        return rgb, cloud
    if fname == "__venus__":
        # Thick cream clouds over warm ochre land — fully cloud-covered.
        return rp._earth_like_texture(rng, 737, warmth=1.0, cloud_boost=2.5)
    if fname == "__mars__":
        rgb, cloud = rp._texture_for("rocky_hot", rng, 210)
        rgb = np.clip(rgb * np.array([1.15, 0.82, 0.66]), 0, 1)  # red tint
        return rgb, cloud
    if fname == "__jupiter__":
        palette = [(0.85, 0.78, 0.62), (0.72, 0.58, 0.40),
                   (0.55, 0.42, 0.28), (0.92, 0.88, 0.76)]
        return rp._banded_texture(rng, 110, hot=False, palette=palette,
                                  storm=False)
    if fname == "__saturn__":
        palette = [(0.88, 0.80, 0.60), (0.78, 0.68, 0.48),
                   (0.68, 0.58, 0.40), (0.94, 0.88, 0.70)]
        return rp._banded_texture(rng, 81, hot=False, palette=palette,
                                  storm=False)
    if fname == "__uranus__":
        palette = [(0.62, 0.82, 0.84), (0.55, 0.76, 0.80),
                   (0.70, 0.86, 0.88), (0.58, 0.78, 0.82)]
        return rp._banded_texture(rng, 58, hot=False, palette=palette,
                                  storm=False)
    if fname == "__neptune__":
        palette = [(0.10, 0.25, 0.55), (0.15, 0.35, 0.70),
                   (0.08, 0.20, 0.45), (0.25, 0.45, 0.75)]
        return rp._banded_texture(rng, 47, hot=False, palette=palette,
                                  storm=False)
    raise ValueError(fname)


def _is_star_tex(fname):
    # v3.8: __star_O__ ... __star_M__, __star_X__ (neutral default)
    return (len(fname) == 10 and fname.startswith("__star_")
            and fname.endswith("__") and fname[7] in "OBAFGKMX")


# v3.8: STAR SURFACES — har host star ko Suraj jaisi surface texture.
# Sirf Suraj ki photo REAL hai (NASA SDO). Baaki stars ki surface ko
# kisi telescope ne aise photograph nahi kiya — ye unke TYPE ki
# procedural ARTIST'S IMPRESSIONS hain (seeded, isliye har run me ek
# jaisi): O/B fierce bright blue-white granulation, A crisp white,
# F yellow-white, G Suraj jaisi warm orange-yellow granulation, K
# orange bade cooler granules + dark spots, M deep red dark spots
# ke saath, X neutral warm. Class viewer se aati hai (spectral type,
# na ho to temperature) — type kabhi invent nahi hota.
_STAR_SURFACE = {
    # base RGB (0..1), granulation amplitude, dark-spot count, spot depth,
    # bright-patch count, bright-patch strength. v3.10: features BAHUT
    # tez kar diye — v3.9 ki texture measure karne par pixel std sirf
    # ~8-25 nikla (soft gaussian dhabbe), isliye chhote gole par ghoomna
    # aankh se dikhta hi nahi tha. Ab: dark spots gehri (depth 0.45-0.70,
    # umbra core ke saath) + bright patches safed ki taraf additive
    # (strength 0.60-0.85) + bade sigma — bade, tez, asymmetric dhabbe,
    # jinhe ghoomte hue saaf dekha ja sake. O/B/A par bhi halke dark
    # patches hain (garam taaron par bhi brightness variations hote
    # hain) — bina unke inka rotation dikhta hi nahi, kyunki safed ki
    # taraf brighten karne ki jagah hi nahi bachti. Rang per-type
    # wahi hain.
    "O": ((0.72, 0.82, 1.00), 0.34, 4, 0.35, 7, 0.85),
    "B": ((0.66, 0.76, 1.00), 0.32, 4, 0.35, 7, 0.80),
    "A": ((0.93, 0.95, 1.00), 0.28, 3, 0.30, 6, 0.75),
    "F": ((1.00, 0.96, 0.86), 0.30, 3, 0.45, 6, 0.75),
    "G": ((1.00, 0.80, 0.43), 0.30, 6, 0.55, 6, 0.70),
    "K": ((1.00, 0.62, 0.24), 0.32, 10, 0.65, 5, 0.65),
    "M": ((0.78, 0.24, 0.12), 0.30, 14, 0.70, 4, 0.60),
    "X": ((1.00, 0.83, 0.52), 0.28, 4, 0.50, 5, 0.70),
}


def _star_surface_rgb(cls):
    """(rgb, None) — ek spectral class ki equirectangular star surface.

    Granulation = do smooth random fields (bade blotches + fine grain),
    PIL se upscale; K/M par dark cooler spots (gaussian dhabbe, x me
    wrap-around taaki seam na dikhe) — v3.10: mask ko clip(mask*1.8)
    se tez kiya + har spot ke beech me umbra core (aadha sigma, aur
    gehra) taaki dhabbe ke kinare saaf dikhein; har class par chamkile
    active patches (v3.9) — v3.10: multiplicative nahi, ADDITIVE
    safed ki taraf (rgb + (1-rgb)*bright*mask), taaki flare regions
    sach me chamkein. Masks ab aadhi resolution (h//2) par bante hain,
    isliye kinare pehle se tez hain. Ye bade asymmetric nishan hi
    rotation ko dikhne layak banate hain. Grid rp.TEX_H x rp.TEX_W
    par banta hai — _hi_res ke andar 4K. Seeded sirf class se,
    isliye deterministic."""
    base, amp, nspots, depth, nbright, bright = _STAR_SURFACE.get(cls, _STAR_SURFACE["X"])
    rng = np.random.default_rng(zlib.crc32(("star:" + cls).encode("utf-8")))
    h, w = rp.TEX_H, rp.TEX_W

    def _smooth_field(sh, sw):
        small = rng.standard_normal((sh, sw)).astype(np.float32)
        small = (small - small.min()) / (np.ptp(small) + 1e-9)  # 0..1
        return np.array(
            Image.fromarray((small * 255).astype(np.uint8)).resize(
                (w, h), Image.BILINEAR), dtype=np.float32) / 255.0

    def _blob_mask(n, sig_lo, sig_hi, core=False):
        # v3.10: aadhi resolution par mask — kinare tez; x wrap-around.
        sh, sw = max(h // 2, 16), max(w // 2, 32)
        yy, xx = np.mgrid[0:sh, 0:sw].astype(np.float32)
        mask = np.zeros((sh, sw), dtype=np.float32)
        for _ in range(n):
            cy = rng.uniform(0, sh)
            cx = rng.uniform(0, sw)
            sig = rng.uniform(sh * sig_lo, sh * sig_hi)
            if core:
                sig *= 0.45  # umbra: chhota, gehra core
            dy = yy - cy
            dx = np.minimum(np.abs(xx - cx), sw - np.abs(xx - cx))
            mask += np.exp(-(dx * dx + dy * dy) / (2 * sig * sig))
        # Tez kinare: core ko chauda karo (clip *1.8), phir upscale.
        mask = np.clip(mask * 1.8, 0, 1)
        return np.array(
            Image.fromarray((mask * 255).astype(np.uint8)).resize(
                (w, h), Image.BILINEAR), dtype=np.float32) / 255.0

    # Bade granules (K/M: bade cooler cells) + fine grain.
    coarse = _smooth_field(max(h // 32, 4), max(w // 32, 8))
    fine = _smooth_field(max(h // 4, 16), max(w // 4, 32))
    field = (0.65 * coarse + 0.35 * fine - 0.5) * 2.0  # -1..1
    rgb = np.ones((h, w, 3), dtype=np.float64) * np.array(base)
    rgb = rgb * (1.0 + amp * field[..., None])
    # Dark cooler spots (K/M zyada, F/G halke): gehri dhabbe + umbra core.
    if nspots:
        mask = _blob_mask(nspots, 0.06, 0.22)
        rgb = rgb * (1.0 - depth * mask[..., None])
        core = _blob_mask(nspots, 0.06, 0.22, core=True)
        rgb = rgb * (1.0 - min(0.85, depth * 1.3) * core[..., None])
    # Chamkile active patches (v3.9): bade, tez, asymmetric — inhi se
    # rotation aankh se dikhta hai. v3.10: ADDITIVE safed ki taraf.
    if nbright:
        mask = _blob_mask(nbright, 0.07, 0.24)
        rgb = rgb + (1.0 - rgb) * bright * mask[..., None]
    return np.clip(rgb, 0, 1), None


def _star_surface_jpeg(cls, hi):
    """JPEG bytes for one spectral class (disk-cached; memory cache
    texture_for_file me hai). hi=False: 1024x512 grid; hi=True: 4K.
    v3.10: filename me _v310 hai — v3.9 wala cache (halki texture)
    dobara serve na ho, isliye naya naam; purani files disk par padi
    reh sakti hain, wo kabhi use nahi hongi."""
    cdir = STAR_TEX4K_DIR if hi else STAR_TEX_DIR
    cpath = cdir / ("star_" + cls + "_v310.jpg")
    if cpath.is_file():
        return cpath.read_bytes()
    with _tex_gen_lock:
        if hi:
            with _hi_res():
                rgb, cloud = _star_surface_rgb(cls)
        else:
            rgb, cloud = _star_surface_rgb(cls)
        data = _jpeg_bytes(rgb, cloud)
    cdir.mkdir(parents=True, exist_ok=True)
    cpath.write_bytes(data)
    return data


def make_texture_jpeg(pl_name, radius_used, teq_used, st_lum=None):
    """Equirectangular (lat/lon) texture, wahi look jo portrait me hai.
    ``st_lum`` (star luminosity) decides the warm/dry vs blue look of
    temperate rocky worlds — same rule as the portraits."""
    _kind, _label, _r, _t, _a, rgb, cloud, _atmo, _rim = rp.texture_for_named_planet(
        pl_name, radius_used, teq_used, st_lum=st_lum,
        rng=np.random.default_rng(zlib.crc32(pl_name.encode("utf-8"))))
    # Same cloud blend as the portraits (white clouds + soft shadow
    # on the ground beneath them) so a globe matches its portrait.
    return _jpeg_bytes(rgb, cloud)


def texture_for_file(fname, hi=False):
    """JPEG bytes for a globe texture.

    hi=False: 1024x512 (fast, ~0.1 s) — system-view small globes.
    hi=True:  4096x2048 (4K, ~10 s first time) — the big single-planet
    globe. 4K and solar textures are cached on disk, so a planet is
    slow only the very first time it is ever viewed."""
    key = (fname, hi)
    with _tex_lock:
        if key in _tex_cache:
            return _tex_cache[key]
    if fname == "__earth__":
        data = _real_photo_jpeg(fname, hi)
        if data is None:
            data = EARTH_JPG.read_bytes()  # real Blue Marble, 2048x1024
    elif fname == "__sun__":
        # v3.7: real Sun photo ONLY (data/real_textures/sun.jpg) — koi
        # procedural fallback nahi. File na ho to fail loudly, taaki
        # nakli Suraj kabhi na dikhe.
        data = _real_photo_jpeg(fname, hi)
        if data is None:
            raise ValueError(fname)
    elif _is_star_tex(fname):
        # v3.8: per-type star surface (artist's impression — Sun ke
        # alawa kisi star ki real surface photo exist nahi karti).
        data = _star_surface_jpeg(fname[7], hi)
    elif fname in SOLAR_FILES or fname == "__moon__":
        data = _real_photo_jpeg(fname, hi)
        if data is None and fname in SOLAR_FILES:
            # No real photo on disk: procedural fallback (old behaviour).
            cdir = SOLAR4K_DIR if hi else SOLAR_DIR
            cpath = cdir / (fname.strip("_") + ".jpg")
            if cpath.is_file():
                data = cpath.read_bytes()
            else:
                with _tex_gen_lock:
                    if hi:
                        with _hi_res():
                            rgb, cloud = _solar_texture_rgb(fname)
                    else:
                        rgb, cloud = _solar_texture_rgb(fname)
                    data = _jpeg_bytes(rgb, cloud)
                cdir.mkdir(parents=True, exist_ok=True)
                cpath.write_bytes(data)
        if data is None:
            raise ValueError(fname)
    elif fname in DWARF_FILES:
        # v4.2 Track C: dwarf planets — procedural visualization only
        # (see DWARF_TEX note above). _solar_texture_rgb would raise
        # ValueError for these names, so they never go through it.
        # v4.3: Pluto + Ceres ke liye REAL photo pehle try hoti hai
        # (data/real_textures/pluto.jpg / ceres.jpg); file na ho to
        # procedural fallback — baaki dwarfs/candidates hamesha
        # procedural hain.
        data = _real_photo_jpeg(fname, hi) if fname in REAL_FILES else None
        if data is not None:
            with _tex_lock:
                _tex_cache[key] = data
            return data
        _dname, _dr, _dt = DWARF_TEX[fname]
        with _tex_gen_lock:
            if hi:
                with _hi_res():
                    data = make_texture_jpeg(_dname, _dr, _dt, st_lum=0.0)
            else:
                data = make_texture_jpeg(_dname, _dr, _dt, st_lum=0.0)
    elif fname in ASTEROID_FILES:
        # v4.3 Track D: famous/visited asteroids — REAL global map
        # first (data/real_textures/, via _real_photo_jpeg), procedural
        # visualization only when no real map is bundled for this body.
        data = _real_photo_jpeg(fname, hi) if fname in REAL_FILES else None
        if data is None:
            _aname, _ar, _at = ASTEROID_TEX[fname]
            with _tex_gen_lock:
                if hi:
                    with _hi_res():
                        data = make_texture_jpeg(_aname, _ar, _at, st_lum=0.0)
                else:
                    data = make_texture_jpeg(_aname, _ar, _at, st_lum=0.0)
    else:
        row = BY_FILE[fname]
        if hi:
            cpath = TEX4K_DIR / (fname + ".jpg")
            if cpath.is_file():
                data = cpath.read_bytes()
            else:
                with _tex_gen_lock:
                    with _hi_res():
                        data = make_texture_jpeg(
                            row["pl_name"], float(row["radius_used"]),
                            float(row["teq_used"]), st_lum=_st_lum_of(row))
                TEX4K_DIR.mkdir(parents=True, exist_ok=True)
                cpath.write_bytes(data)
        else:
            with _tex_gen_lock:
                data = make_texture_jpeg(
                    row["pl_name"], float(row["radius_used"]),
                    float(row["teq_used"]), st_lum=_st_lum_of(row))
    with _tex_lock:
        _tex_cache[key] = data
    return data


# ------------------------------------------------------------- moon textures --
# Har chaand ki apni ACCURATE texture — 4K level, zoom par na fate.
# * 21 bade chaand ke liye ASLI NASA mission mosaics hain
#   (data/moon_textures/, sab 4096x2048 JPEG): Earth's Moon (LRO),
#   Io/Europa/Ganymede/Callisto (Galileo/Voyager), Titan/Enceladus/
#   Mimas/Iapetus/Dione/Tethys/Rhea/Phoebe (Cassini), Miranda/Ariel/
#   Umbriel/Titania/Oberon (Voyager 2), Triton (Voyager 2),
#   Phobos/Deimos (Viking). Titan ko orange tint diya gaya hai (uski
#   IR mosaic grayscale hoti hai; visible light me Titan opaque orange
#   hai). Europa/Triton/Uranus moons ke unmapped (kaale) hisse unke
#   surface tone se bhare gaye hain — koi invented feature nahi.
# * Baaki ~409 chhote chaand ke liye koi global map exist hi nahi karta
#   (sirf kuch pixels ke telescope data) — unke liye unke ASLI TYPE ke
#   hisaab se archetype texture banti hai: naam se pehchane jaane wale
#   ~40 moons ka type table me hai (Amalthea laal-bhoori, Hyperion
#   tan sponge, Janus/Epimetheus barfeele, ...), baaki family default
#   se (Jupiter/Saturn/Uranus/Neptune ke irregular chaand gehri
#   cratered chattan hote hain — dark reddish-grey, albedo ~0.05).
#   Archetype bhi 4096x2048 procedural hai (seeded noise + craters),
#   disk par cache hota hai — generic grey ball kahin nahi.
# Sizes: system view 1024x512 (chaand screen par chhote hain),
# satellite view 2048x1024, detail-panel mini globe 4096x2048 (4K).
# Har chaand ki apni texture hoti hai (v3.6: seed naam se) — ek hi
# type ke chaand ka rang same, craters alag. Isliye dikhai dene
# wale har chaand ki GPU me apni copy hoti hai.
MOON_TEX_DIR = BASE / "data" / "moon_textures"
MOON_ARCH_DIR = BASE / "interactive" / "moon_textures"

# Asli photo wale chaand (lowercase naam -> data/moon_textures/ file).
MOON_REAL = {
    "moon", "io", "europa", "ganymede", "callisto",
    "titan", "enceladus", "mimas", "iapetus", "dione", "tethys",
    "rhea", "phoebe", "miranda", "ariel", "umbriel", "titania",
    "oberon", "triton", "phobos", "deimos",
}

# Archetype keys: base RGB, crater darkness, mottle strength.
# rock_dark = gehri cratered chattan (irregular chaand, albedo ~0.05)
# rock_grey = grey cratered chattan (inner chhote chaand)
# rock_red  = laal-bhoori chattan (Amalthea, Thebe jaise)
# ice_grey  = grey-safed barfili satah (Janus/Epimetheus, Nereid)
# ice_white = chamkili safed barf (Helene/Telesto/Calypso trojans)
# tan_sponge = Hyperion jaisi tan, sponge-jaisi porous satah
ARCHETYPES = {
    "rock_dark":  ((72, 66, 60), 0.55, 0.9),
    "rock_grey":  ((128, 126, 122), 0.5, 0.8),
    "rock_red":   ((150, 105, 78), 0.5, 0.8),
    "ice_grey":   ((178, 176, 170), 0.35, 0.6),
    "ice_white":  ((212, 210, 205), 0.25, 0.5),
    "tan_sponge": ((172, 142, 105), 0.45, 1.0),
}

# Naam se pehchane jaane wale chaand ka asli type (NASA data se).
MOON_TYPE = {
    # Jupiter inner
    "metis": "rock_dark", "adrastea": "rock_dark",
    "amalthea": "rock_red", "thebe": "rock_red",
    # Jupiter irregulars (Himalia/Carme/Ananke/Pasiphae groups — dark D-type)
    "himalia": "rock_dark", "elara": "rock_dark", "pasiphae": "rock_dark",
    "sinope": "rock_dark", "carme": "rock_dark", "ananke": "rock_dark",
    "callirrhoe": "rock_dark", "themisto": "rock_dark", "leda": "rock_dark",
    "dia": "rock_dark", "chaldene": "rock_dark", "harpalyke": "rock_dark",
    "kale": "rock_dark", "kalyke": "rock_dark", "erinome": "rock_dark",
    "eukelade": "rock_dark", "hegemone": "rock_dark", "arche": "rock_dark",
    "helike": "rock_dark", "euporie": "rock_dark", "orthosie": "rock_dark",
    "euanthe": "rock_dark", "thyone": "rock_dark", "mneme": "rock_dark",
    "aoede": "rock_dark", "kallichore": "rock_dark", "sponde": "rock_dark",
    "autonoe": "rock_dark", "eurydome": "rock_dark", "carmel": "rock_dark",
    # Saturn inner (bright icy)
    "pan": "ice_grey", "daphnis": "ice_grey", "atlas": "ice_grey",
    "prometheus": "ice_grey", "pandora": "ice_grey",
    "janus": "ice_grey", "epimetheus": "ice_grey",
    "helene": "ice_white", "telesto": "ice_white", "calypso": "ice_white",
    "hyperion": "tan_sponge",
    # Saturn irregulars (dark, Phoebe jaisi)
    "tarvos": "rock_dark", "albiorix": "rock_dark", "bebhionn": "rock_dark",
    "erriapus": "rock_dark", "skathi": "rock_dark", "greip": "rock_dark",
    "mundilfari": "rock_dark", "suttungr": "rock_dark", "hyrrokkin": "rock_dark",
    "farbauti": "rock_dark", "thrymr": "rock_dark", "ymir": "rock_dark",
    "narvi": "rock_dark", "kari": "rock_dark", "fenrir": "rock_dark",
    "surtur": "rock_dark", "logi": "rock_dark", "fornjot": "rock_dark",
    # Uranus small (bahut dark, albedo ~0.05)
    "cordelia": "rock_dark", "ophelia": "rock_dark", "bianca": "rock_dark",
    "cressida": "rock_dark", "desdemona": "rock_dark", "juliet": "rock_dark",
    "portia": "rock_dark", "rosalind": "rock_dark", "belinda": "rock_dark",
    "perdita": "rock_dark", "puck": "rock_dark", "mab": "ice_grey",
    "cupid": "rock_dark", "francisco": "rock_dark", "margaret": "rock_dark",
    "ferdinand": "rock_dark", "trinculo": "rock_dark",
    # Neptune small
    "naiad": "rock_dark", "thalassa": "rock_dark", "despina": "rock_dark",
    "galatea": "rock_dark", "larissa": "rock_dark", "proteus": "rock_dark",
    "hippocamp": "rock_dark", "nereid": "ice_grey", "psamathe": "rock_dark",
    "sao": "rock_dark", "laomedeia": "rock_dark",
}

# Family default (table me naam na ho to): sab irregular/dark hain,
# sirf Saturn ke inner chaand barfeele hote hain — wo table me hain.
MOON_FAMILY_DEFAULT = {
    "jupiter": "rock_dark", "saturn": "rock_dark",
    "uranus": "rock_dark", "neptune": "rock_dark",
    "mars": "rock_dark", "earth": "rock_grey",
}


def _moon_archetype_jpeg(key, size, seed_name=None):
    """Archetype texture (procedural, seeded): mottled rock/ice + craters.
    Seed har chaand ke NAAM se banta hai (v3.6) — ek hi type ke chaand
    ka rang/type same rahega, par craters har ek ke alag honge.
    Disk cache: pehli baar ~1-2 s, uske baad instant."""
    if seed_name:
        tag = f"{zlib.crc32(seed_name.lower().encode()):08x}"
        cpath = MOON_ARCH_DIR / f"archetype_{key}_{size}_{tag}.jpg"
        seed = "moon-" + key + "-" + seed_name.lower()
    else:
        cpath = MOON_ARCH_DIR / f"archetype_{key}_{size}.jpg"
        seed = "moon-" + key
    if cpath.is_file():
        return cpath.read_bytes()
    with _tex_gen_lock:
        if cpath.is_file():
            return cpath.read_bytes()
        w = size
        h = size // 2
        base, crater_dark, mottle = ARCHETYPES[key]
        rng = np.random.default_rng(zlib.crc32(seed.encode()))
        # Large-scale mottling: low-res noise, upsampled smooth.
        small = rng.random((h // 32, w // 32))
        field = np.asarray(
            Image.fromarray((small * 255).astype(np.uint8)).resize(
                (w, h), Image.BICUBIC), dtype=np.float32) / 255.0
        field = 1.0 + (field - 0.5) * 2 * mottle * 0.35
        rgb = np.zeros((h, w, 3), dtype=np.float32)
        for c in range(3):
            rgb[:, :, c] = base[c] * field
        # Fine grain.
        rgb += rng.normal(0, 7, (h, w, 1))
        # Craters: dark disc + bright lower rim (light from top-left).
        img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))
        from PIL import ImageDraw
        draw = ImageDraw.Draw(img, "RGBA")
        n_cr = 900 if size >= 2048 else 450
        for _ in range(n_cr):
            cx, cy = rng.uniform(0, w), rng.uniform(0, h)
            r = float(rng.uniform(2, 26) * (size / 1024.0))
            dark = int(255 * crater_dark * rng.uniform(0.5, 1.0))
            draw.ellipse([cx - r, cy - r, cx + r, cy + r],
                         fill=(0, 0, 0, dark))
            draw.arc([cx - r, cy - r, cx + r, cy + r],
                     start=20, end=160,
                     fill=(255, 255, 255, int(90 * rng.uniform(0.5, 1.0))),
                     width=max(1, int(r * 0.25)))
        buf = io.BytesIO()
        img.convert("RGB").save(buf, format="JPEG", quality=90, optimize=True)
        data = buf.getvalue()
    MOON_ARCH_DIR.mkdir(parents=True, exist_ok=True)
    cpath.write_bytes(data)
    return data


def _moon_texture_jpeg(name, parent, size):
    """JPEG bytes for one moon: real NASA mosaic (21 moons) ya uske
    asli type ka archetype. ``size`` = 1024 / 2048 / 4096 (width)."""
    key = ("moon", name.lower(), (parent or "").lower(), size)
    with _tex_lock:
        if key in _tex_cache:
            return _tex_cache[key]
    lname = name.lower()
    if lname in MOON_REAL:
        src = MOON_TEX_DIR / (lname + ".jpg")
        if src.is_file():
            with _tex_gen_lock:
                img = Image.open(src).convert("RGB")
                if img.size != (size, size // 2):
                    img = img.resize((size, size // 2), Image.LANCZOS)
                buf = io.BytesIO()
                img.save(buf, format="JPEG", quality=90, optimize=True)
                data = buf.getvalue()
        else:
            data = None
    else:
        data = None
    if data is None:
        akey = MOON_TYPE.get(lname)
        if akey is None:
            akey = MOON_FAMILY_DEFAULT.get((parent or "").lower(),
                                           "rock_dark")
        data = _moon_archetype_jpeg(akey, size, seed_name=name)
    with _tex_lock:
        _tex_cache[key] = data
    return data


# -------------------------------------------------------------- viewer page --
PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Exoplanet 3D Viewer — saare 6,469 planets</title>
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; overflow: hidden; background: #000;
    font-family: system-ui, -apple-system, "Segoe UI", sans-serif; color: #e8e8f0; }
  #scene { position: fixed; inset: 0; display: block; }
  #panel { position: fixed; left: 14px; top: 14px; width: 320px; max-width: calc(100vw - 28px);
    background: rgba(8, 10, 24, 0.85); border: 1px solid #2a2f55; border-radius: 14px;
    padding: 14px 16px; backdrop-filter: blur(4px); max-height: calc(100vh - 28px); overflow: auto; }
  #panel h1 { font-size: 18px; margin: 0 0 8px; }
  #verBadge { font-size: 11px; color: #8fd0ff; background: #1d2547; border: 1px solid #3a4170;
    border-radius: 5px; padding: 1px 6px; vertical-align: middle; margin-left: 6px; font-weight: normal; }
  #panel h2 { font-size: 15px; margin: 8px 0; color: #9fd8ff; }
  #search { width: 100%; padding: 8px 10px; border-radius: 8px; border: 1px solid #3a4170;
    background: #141a36; color: #e8e8f0; font-size: 14px; }
  #list { margin-top: 8px; max-height: 260px; overflow: auto; }
  #list button { display: block; width: 100%; text-align: left; background: none; border: none;
    color: #dfe3f5; padding: 6px 8px; font-size: 13px; cursor: pointer; border-radius: 6px; }
  #list button:hover { background: #1d2547; }
  #list button.active { background: #2456a8; font-weight: 700; }
  .row { display: flex; justify-content: space-between; gap: 10px;
    font-size: 13px; padding: 3px 0; border-bottom: 1px solid rgba(255,255,255,0.07); }
  .row b { text-align: right; font-weight: 600; }
  #randomBtn { margin-top: 8px; width: 100%; padding: 8px; border-radius: 8px;
    background: #2456a8; color: #fff; border: 1px solid #7fb8ff; font-size: 13px; cursor: pointer; }
  #starBtn { margin-top: 8px; width: 100%; padding: 8px; border-radius: 8px;
    background: #7a4d12; color: #ffe9c4; border: 1px solid #ffb347; font-size: 13px; cursor: pointer; }
  #sysBtn { margin-top: 0; margin-bottom: 8px; width: 100%; padding: 9px; border-radius: 8px;
    background: #3a1d6e; color: #e6d9ff; border: 1px solid #a07fff; font-size: 14px; font-weight: 700; cursor: pointer; }
  #galaxyBtn { margin-top: 0; margin-bottom: 8px; width: 100%; padding: 9px; border-radius: 8px;
    background: #1d3a6e; color: #d9ecff; border: 1px solid #5ea8ff; font-size: 14px; font-weight: 700; cursor: pointer; }
  #universeBtn { margin-top: 0; margin-bottom: 8px; width: 100%; padding: 9px; border-radius: 8px;
    background: #0f3a3a; color: #c9fff4; border: 1px solid #4dd8c0; font-size: 14px; font-weight: 700; cursor: pointer; }
  #camPauseBtn { margin-top: 0; margin-bottom: 8px; width: 100%; padding: 9px; border-radius: 8px;
    background: #3a3a10; color: #fff6c9; border: 1px solid #d8c24d; font-size: 14px; font-weight: 700; cursor: pointer; }
  #galaxySearch, #universeSearch { width: 100%; padding: 8px 10px; border-radius: 8px; border: 1px solid #3a4170;
    background: #141a36; color: #e8e8f0; font-size: 14px; margin-bottom: 8px; }
  #galaxyList, #universeList { margin-top: 8px; max-height: 260px; overflow: auto; }
  #galaxyList button, #universeList button { display: block; width: 100%; text-align: left; background: none; border: none;
    color: #dfe3f5; padding: 6px 8px; font-size: 13px; cursor: pointer; border-radius: 6px; }
  #galaxyList button:hover, #universeList button:hover { background: #1d2547; }
  #galaxyToUniverseBtn, #universeToGalaxyBtn, #galaxyBackBtn, #universeBackBtn,
  #galaxyResetBtn, #universeResetBtn, #cosmicZoomBtn, #cosmicUpBtn, #cosmicSystemBtn { margin-top: 8px; width: 100%; padding: 8px; border-radius: 8px;
    background: #2456a8; color: #fff; border: 1px solid #7fb8ff; font-size: 13px; cursor: pointer; }
  #galaxyBackBtn, #universeBackBtn { background: #3a3f5e; border-color: #6a719e; }
  #cosmicZoomBtn { background: #1d6e4a; border-color: #5ed8a0; }
  #cosmicUpBtn { background: #3a3f5e; border-color: #6a719e; }
  #cosmicSystemBtn { background: #3a1d6e; border-color: #a07fff; }
  #cosmicPanel { position: fixed; right: 14px; top: 14px; width: 320px; max-width: calc(100vw - 28px);
    background: rgba(8, 10, 24, 0.88); border: 1px solid #2a2f55; border-radius: 14px;
    padding: 14px 16px; backdrop-filter: blur(4px); max-height: calc(100vh - 28px); overflow: auto;
    display: none; z-index: 5; }
  #cosmicPanel h2 { font-size: 15px; margin: 8px 0; color: #9fd8ff; }
  #cosmicMini { width: 100%; height: 288px; display: block; border-radius: 10px; background: #000; }
  #cosmicClose { position: absolute; right: 10px; top: 10px; background: #1d2547; color: #dfe3f5;
    border: 1px solid #3a4170; border-radius: 6px; padding: 2px 8px; cursor: pointer; font-size: 13px; }
  #crumbBar { position: fixed; top: 12px; left: 50%; transform: translateX(-50%);
    background: rgba(8, 10, 24, 0.88); border: 1px solid #2a2f55; border-radius: 10px;
    padding: 6px 12px; font-size: 13px; z-index: 6; display: none; max-width: calc(100vw - 360px);
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  #crumbBar button { background: none; border: none; color: #9fd8ff; cursor: pointer; font-size: 13px; padding: 0; }
  #crumbBar button:hover { text-decoration: underline; }
  #scaleBar { position: fixed; left: 14px; bottom: 12px; background: rgba(8, 10, 24, 0.8);
    border: 1px solid #2a2f55; border-radius: 8px; padding: 5px 10px; font-size: 12px;
    color: #9aa3c0; z-index: 6; display: none; max-width: calc(100vw - 28px); }
  #orbitBtn, #backBtn, #satBackBtn, #scaleBtn, #beltMainBtn, #beltKuiperBtn, #astRemoveBtn { margin-top: 8px; width: 100%; padding: 8px; border-radius: 8px;
    background: #2456a8; color: #fff; border: 1px solid #7fb8ff; font-size: 13px; cursor: pointer; }
  #scaleBtn { background: #3a3f5e; border-color: #6a719e; }
  #speedSlider { width: 100%; margin-top: 4px; }
  #orbitControls label { font-size: 13px; color: #dfe3f5; }
  #backBtn { background: #3a3f5e; border-color: #6a719e; }
  #satBackBtn { background: #5e3a5e; border-color: #a06ea0; display: none; }
  #sysSearch { width: 100%; padding: 8px 10px; border-radius: 8px; border: 1px solid #3a4170;
    background: #141a36; color: #e8e8f0; font-size: 14px; margin-bottom: 8px; }
  #sysList { margin-top: 8px; max-height: 260px; overflow: auto; }
  #sysList button { display: block; width: 100%; text-align: left; background: none; border: none;
    color: #dfe3f5; padding: 6px 8px; font-size: 13px; cursor: pointer; border-radius: 6px; }
  #sysList button:hover { background: #1d2547; }
  #sysList button.active { background: #2456a8; font-weight: 700; }
  #detailPanel { position: fixed; right: 14px; top: 14px; width: 320px; max-width: calc(100vw - 28px);
    background: rgba(8, 10, 24, 0.88); border: 1px solid #2a2f55; border-radius: 14px;
    padding: 14px 16px; backdrop-filter: blur(4px); max-height: calc(100vh - 28px); overflow: auto;
    display: none; z-index: 5; }
  #detailPanel h2 { font-size: 15px; margin: 8px 0; color: #9fd8ff; }
  #miniScene { width: 100%; height: 288px; display: block; border-radius: 10px; background: #000; }
  #detailClose { position: absolute; right: 10px; top: 10px; background: #1d2547; color: #dfe3f5;
    border: 1px solid #3a4170; border-radius: 6px; padding: 2px 8px; cursor: pointer; font-size: 13px; }
  #systemSelect { width: 100%; padding: 8px; border-radius: 8px; border: 1px solid #3a4170;
    background: #141a36; color: #e8e8f0; font-size: 13px; }
  #sysInfo { margin-top: 8px; }
  .note { font-size: 11px; color: #9aa3c0; margin-top: 6px; line-height: 1.4; }
  #error { position: fixed; left: 50%; top: 45%; transform: translate(-50%, -50%);
    display: none; background: #5a1620; border: 1px solid #a33; border-radius: 10px;
    padding: 16px 20px; max-width: 420px; font-size: 14px; line-height: 1.5; }
</style>
</head>
<body>
<canvas id="scene"></canvas>
<div id="panel">
  <h1>&#129680; Exoplanet 3D Viewer <span id="verBadge">v4.5.6</span></h1>
  <button id="sysBtn">🌌 Solar Systems</button>
  <button id="galaxyBtn">🌠 Galaxy Map</button>
  <button id="universeBtn">🪐 Universe Map</button>
  <button id="camPauseBtn">⏸️ Pause camera</button>
  <div id="planetMode">
  <input id="search" type="text" placeholder="Planet dhoondho... (jaise: proxima, trappist, kepler)">
  <div id="list"></div>
  <button id="randomBtn">🎲 Random planet</button>
  <button id="starBtn">⭐ Hide star</button>
  </div>
  <div id="systemMode" style="display:none">
  <input id="sysSearch" type="text" placeholder="System dhoondho... (jaise: trappist, kepler, sun)">
  <select id="systemSelect"></select>
  <div id="sysList"></div>
  <div id="sysInfo" class="note"></div>
  <input id="astSearch" type="text" placeholder="Asteroid dhoondho... (jaise: ceres, eros, 433)">
  <div id="astList"></div>
  <button id="astTierBtn" style="display:none">☄️ Load more asteroids</button>
  <button id="astRemoveBtn" style="display:none">☄️ Hide asteroids (24 real only)</button>
  <div id="astInfo" class="note"></div>
  <div class="note">☄️ Asteroid positions MPCORB epoch 2026-06-09 ka snapshot hain — orbits aage badhti rehti hain, aaj ki exact position nahi. Bahut door wale objects (Kuiper belt se bahar) edge par dikhaye gaye hain.</div>
  <button id="orbitBtn">⏸ Pause orbit</button>
  <div id="orbitControls">
    <label for="speedSlider">Orbit speed: <b id="speedVal">1.0×</b></label>
    <input id="speedSlider" type="range" min="0.1" max="50" step="0.1" value="1">
    <div id="simTime" class="note" title="Simulation clock — 10 sim-days per real second at 1×. Planet starting angles are schematic, not real ephemeris positions.">Sim date: 2026-01-01 • +0 din</div>
    <button id="scaleBtn">📏 Scale: enhanced (physical par badlo)</button>
    <button id="beltMainBtn">☄️ Hide asteroid belt</button>
    <button id="beltKuiperBtn">🧊 Hide Kuiper belt</button>
    <div class="note">☄️ Points = MPCORB ke real objects — epoch 2026-06-09 par unki asli jagah (heliocentric ecliptic). Halka band = belt region (schematic) — sirf radial range dikhata hai. Points orbit nahi karte, epoch ki snapshot hain. Kisi point par click karo — us asteroid ki detail aayegi.</div>
  </div>
  <button id="backBtn">← Planets wali view</button>
  <button id="satBackBtn">← Wapas Solar System</button>
  </div>
  <div id="galaxyMode" style="display:none">
  <input id="galaxySearch" type="text" placeholder="Galaxy dhoondho... (jaise: andromeda, M31, whirlpool)">
  <div id="galaxyList"></div>
  <div id="galaxyInfo" class="note"></div>
  <button id="bulkTierBtn" style="display:none">🌌 Load more galaxies</button>
  <div id="coneRow" style="margin-top:6px">
  <input id="coneRA" type="text" inputmode="decimal" placeholder="RA° (0–360)" style="width:32%">
  <input id="coneDec" type="text" inputmode="decimal" placeholder="Dec° (−90–90)" style="width:32%">
  <input id="coneRadius" type="text" inputmode="decimal" placeholder="Radius°" style="width:28%">
  <input id="coneDistMin" type="text" inputmode="decimal" placeholder="Dist min (Mly)" style="width:48%">
  <input id="coneDistMax" type="text" inputmode="decimal" placeholder="Dist max (Mly)" style="width:48%">
  <button id="coneGoBtn">📍 Jaao</button>
  <div id="coneMsg" class="note"></div>
  </div>
  <button id="galaxyResetBtn">🎥 Camera reset</button>
  <button id="nebulaToggleBtn">✨ Show nebulae</button>
  <button id="cosmicWebToggleBtn">🕸️ Show cosmic web (schematic)</button>
  <div class="note">✨ Nebulae: real RA/Dec + distance (SIMBAD / Wikipedia). 🕸️ Cosmic web: SCHEMATIC visualization from known cluster positions — measured filament structure nahi hai.</div>
  <button id="galaxyToUniverseBtn">🪐 Universe Map</button>
  <button id="galaxyBackBtn">← Planets wali view</button>
  </div>
  <div id="universeMode" style="display:none">
  <input id="universeSearch" type="text" placeholder="Supercluster / cluster / galaxy dhoondho... (jaise: laniakea, virgo, shapley)">
  <div id="universeList"></div>
  <div id="universeInfo" class="note"></div>
  <button id="universeResetBtn">🎥 Camera reset (Universe)</button>
  <button id="universeToGalaxyBtn">🌠 Galaxy Map</button>
  <button id="universeBackBtn">← Planets wali view</button>
  </div>
  <h2 id="pname">—</h2>
  <div id="texStatus" class="note" style="display:none"></div>
  <div class="row"><span>Type</span><b id="ptype">—</b></div>
  <div class="row"><span>Mass</span><b id="pmass">—</b></div>
  <div class="row"><span>Radius</span><b id="pradius">—</b></div>
  <div class="row"><span>Temperature</span><b id="pteq">—</b></div>
  <div class="row"><span>Orbital period</span><b id="porbper">—</b></div>
  <div class="row"><span>Distance from star</span><b id="porbsmax">—</b></div>
  <div class="row"><span>Distance from Earth</span><b id="pdist">—</b></div>
  <div class="row"><span>Discovered</span><b id="pdisc">—</b></div>
  <div class="row"><span>Discovery method</span><b id="pmethod">—</b></div>
  <div class="row"><span>Assumptions</span><b id="passump">—</b></div>
  <h2 id="sname">—</h2>
  <div class="row"><span>Star type</span><b id="sstype">—</b></div>
  <div class="row"><span>Star temperature</span><b id="steff">—</b></div>
  <div class="row"><span>Star radius</span><b id="srad">—</b></div>
  <div class="row"><span>Star mass</span><b id="smass">—</b></div>
  <div class="row"><span>Star luminosity</span><b id="slum">—</b></div>
  <div class="row"><span>Star luminosity (linear)</span><b id="slumlin">—</b></div>
  <div class="row"><span>Star age</span><b id="sage">—</b></div>
  <div class="row"><span>Star metallicity [Fe/H]</span><b id="smet">—</b></div>
  <div class="row"><span>Star density</span><b id="sdens">—</b></div>
  <div class="row"><span>Star surface gravity (log g)</span><b id="slogg">—</b></div>
  <div class="row"><span>Star rotation period</span><b id="srotp">—</b></div>
  <div class="row"><span>Star spin (v sin i)</span><b id="svsin">—</b></div>
  <div class="row"><span>Star brightness (V mag)</span><b id="svmag">—</b></div>
  <div class="row"><span>Star brightness (K mag)</span><b id="skmag">—</b></div>
  <div class="row"><span>Star absolute magnitude</span><b id="sabsmag">—</b></div>
  <div class="row"><span>Planets in system</span><b id="snplan">—</b></div>
  <div class="row"><span>Habitable zone</span><b id="shz">—</b></div>
  <div class="row"><span>Star lifetime</span><b id="slife">—</b></div>
  <div class="row"><span>Star distance</span><b id="sdist">—</b></div>
  <div class="note">Star planet se hamesha bada dikhaya gaya hai, par uska size aur doori scene me scale par nahi hain — dono ko sirf dikhane ke liye compress kiya gaya hai (asal me Suraj Dharti se 109 guna bada aur lakhon guna door hota hai). "—" ka matlab hai archive me wo value nahi hai.<br>Upgrade: terminal me <b>python upgrade.py</b> chalao — naya NASA data aa jayega aur sirf naye/badlay hue planets dobara banenge (README: "Aage upgrade kaise karein").</div>
</div>
<div id="detailPanel">
  <button id="detailClose">✕</button>
  <canvas id="miniScene" width="288" height="288"></canvas>
  <h2 id="dname">—</h2>
  <div class="row"><span>Type</span><b id="dtype">—</b></div>
  <div class="row"><span>Mass</span><b id="dmass">—</b></div>
  <div class="row"><span>Radius</span><b id="dradius">—</b></div>
  <div class="row"><span>Temperature</span><b id="dteq">—</b></div>
  <div class="row"><span>Orbital period</span><b id="dorbper">—</b></div>
  <div class="row"><span>Distance from star</span><b id="dorbsmax">—</b></div>
  <div class="row"><span>Distance from Earth</span><b id="ddist">—</b></div>
  <div class="row"><span>Discovered</span><b id="ddisc">—</b></div>
  <div class="row"><span>Discovery method</span><b id="dmethod">—</b></div>
  <div class="row"><span>Assumptions</span><b id="dassump">—</b></div>
  <div class="row"><span>Satellites</span><b id="dsat">—</b></div>
  <h2 id="dsname">—</h2>
  <div class="row"><span>Star type</span><b id="dsstype">—</b></div>
  <div class="row"><span>Star temperature</span><b id="dsteff">—</b></div>
  <div class="row"><span>Star radius</span><b id="dsrad">—</b></div>
  <div class="row"><span>Star mass</span><b id="dsmass">—</b></div>
  <div class="row"><span>Star luminosity</span><b id="dslum">—</b></div>
  <div class="row"><span>Star luminosity (linear)</span><b id="dslumlin">—</b></div>
  <div class="row"><span>Star age</span><b id="dsage">—</b></div>
  <div class="row"><span>Star metallicity [Fe/H]</span><b id="dsmet">—</b></div>
  <div class="row"><span>Star density</span><b id="dsdens">—</b></div>
  <div class="row"><span>Star surface gravity (log g)</span><b id="dslogg">—</b></div>
  <div class="row"><span>Star rotation period</span><b id="dsrotp">—</b></div>
  <div class="row"><span>Star spin (v sin i)</span><b id="dsvsin">—</b></div>
  <div class="row"><span>Star brightness (V mag)</span><b id="dsvmag">—</b></div>
  <div class="row"><span>Star brightness (K mag)</span><b id="dskmag">—</b></div>
  <div class="row"><span>Star absolute magnitude</span><b id="dsabsmag">—</b></div>
  <div class="row"><span>Planets in system</span><b id="dsnplan">—</b></div>
  <div class="row"><span>Habitable zone</span><b id="dshz">—</b></div>
  <div class="row"><span>Star lifetime</span><b id="dslife">—</b></div>
  <div class="row"><span>Star distance</span><b id="dsdist">—</b></div>
  <div class="note" id="detailPhotoNote">Upar wali photo 3D hai — mouse se pakad kar ghumao, scroll se zoom karo. Photo par tap karo to us planet ka satellite system khulega (uske chaand uske around ghoomte hue).</div>
</div>
<div id="cosmicPanel">
  <button id="cosmicClose">✕</button>
  <canvas id="cosmicMini" width="288" height="288"></canvas>
  <h2 id="cname">—</h2>
  <div class="row"><span>Kind</span><b id="ckind">—</b></div>
  <div class="row"><span>Type</span><b id="ctype">—</b></div>
  <div class="row"><span>Right ascension</span><b id="cra">—</b></div>
  <div class="row"><span>Declination</span><b id="cdec">—</b></div>
  <div class="row"><span>Distance</span><b id="cdist">—</b></div>
  <div class="row"><span>Redshift</span><b id="cz">—</b></div>
  <div class="row"><span>Size</span><b id="csize">—</b></div>
  <div class="row"><span>Mass</span><b id="cmass">—</b></div>
  <div class="row"><span>Stars</span><b id="cstars">—</b></div>
  <div class="row"><span>Apparent magnitude</span><b id="cmag">—</b></div>
  <div class="row"><span>Members</span><b id="cmembers">—</b></div>
  <div class="row"><span>Group / Cluster</span><b id="cparent">—</b></div>
  <div class="row"><span>Supercluster</span><b id="csuper">—</b></div>
  <div class="row"><span>Nearby objects</span><b id="cnear">—</b></div>
  <div class="row"><span>Source</span><b id="csrc">—</b></div>
  <div class="note" id="cnote">—</div>
  <button id="cosmicZoomBtn">🔍 Andar jao (zoom in)</button>
  <button id="cosmicUpBtn">↑ Ek level upar</button>
  <button id="cosmicSystemBtn">🪐 View system</button>
  <div class="note">Upar wali photo 3D hai — mouse se pakad kar ghumao, scroll se zoom karo. Galaxy ki shape procedural visualization hai (artist's impression) — real photo nahi. Positions aur data NED / NASA Archive se verified hain; "—" ka matlab hai catalog me wo value nahi hai.</div>
</div>
<div id="error"></div>
<div id="crumbBar"></div>
<div id="scaleBar"></div>
<script src="/vendor/three.min.js"></script>
<script src="/vendor/controls/OrbitControls.js"></script>
<script>
const canvas = document.getElementById('scene');
const renderer = new THREE.WebGLRenderer({ canvas, antialias: true });
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.outputEncoding = THREE.sRGBEncoding;
const scene = new THREE.Scene();
scene.background = new THREE.Color(0x000005);
const camera = new THREE.PerspectiveCamera(45, window.innerWidth / window.innerHeight, 0.1, 100);
camera.position.set(4.2, 1.2, 13.5); // planet (centre) + star (right, farther) dono frame me
{
  const n = 1800, pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const r = 28 + Math.random() * 20;
    const t = Math.random() * Math.PI * 2, p = Math.acos(2 * Math.random() - 1);
    pos[i*3] = r * Math.sin(p) * Math.cos(t);
    pos[i*3+1] = r * Math.cos(p);
    pos[i*3+2] = r * Math.sin(p) * Math.sin(t);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  scene.add(new THREE.Points(g, new THREE.PointsMaterial({ color: 0xffffff, size: 0.12 })));
}
const sun = new THREE.DirectionalLight(0xffffff, 2.6);
sun.position.set(5, 2, 3);
scene.add(sun);
scene.add(new THREE.AmbientLight(0x334466, 0.9));
const globe = new THREE.Mesh(
  new THREE.SphereGeometry(1, 96, 96),
  new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 })
);
// Limb darkening (v3.3): asli photo me gole ke kinare (limb) halke
// andhere dikhte hain — grazing angle par roshni kam padti hai.
// Ye fresnel term wahi karta hai. Agar shader replace na ho to
// kuch nahi badalta (safe fail) — globe pehle jaisa hi rehta hai.
function addLimbDarkening(mat) {
  mat.onBeforeCompile = (shader) => {
    shader.fragmentShader = shader.fragmentShader.replace(
      '#include <emissivemap_fragment>',
      `#include <emissivemap_fragment>
       float limbF = pow(1.0 - abs(dot(normalize(vViewPosition), normal)), 2.0);
       diffuseColor.rgb *= (1.0 - 0.30 * limbF);`
    );
  };
}
addLimbDarkening(globe.material);
scene.add(globe);
const atmo = new THREE.Mesh(
  new THREE.SphereGeometry(1.14, 96, 96),
  new THREE.MeshBasicMaterial({ color: 0x3388ff, transparent: true, opacity: 0.10,
    side: THREE.BackSide, blending: THREE.AdditiveBlending, depthWrite: false })
);
scene.add(atmo);
// --- Host star (v3): a glowing sphere beside the planet, built from the
// star's REAL data — size from st_rad (log scale), colour from st_teff /
// spectral type. NOT to scale in distance: it is placed next to the
// planet only so both can be seen together.
const starGroup = new THREE.Group();
starGroup.position.set(5.4, 0.6, -1.2); // updateStar sets the exact spot per planet
scene.add(starGroup);
const starMesh = new THREE.Mesh(
  new THREE.SphereGeometry(0.55, 64, 64),
  new THREE.MeshBasicMaterial({ color: 0xffe9a8 })
);
starGroup.add(starMesh);
function makeGlowTexture() {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const ctx = c.getContext('2d');
  const g = ctx.createRadialGradient(128, 128, 0, 128, 128, 128);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.25, 'rgba(255,255,255,0.55)');
  g.addColorStop(0.6, 'rgba(255,255,255,0.12)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 256, 256);
  return new THREE.CanvasTexture(c);
}
const starGlow = new THREE.Sprite(new THREE.SpriteMaterial({
  map: makeGlowTexture(), transparent: true, opacity: 0.70,
  blending: THREE.AdditiveBlending, depthWrite: false
}));
starGlow.scale.set(3.6, 3.6, 1);
starGlow.raycast = function () {}; // glow sirf dikhane ke liye — click kabhi na roke
starGroup.add(starGlow);
const controls = new THREE.OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.dampingFactor = 0.08;
controls.minDistance = 1.7;
controls.maxDistance = 18;
controls.autoRotate = true;
controls.autoRotateSpeed = 0.9;
const loader = new THREE.TextureLoader();
THREE.Cache.enabled = true; // ek hi texture URL dobara download na ho
const errBox = document.getElementById('error');
let PLANETS = [], current = -1;
let starVisible = true;
// --- v3.8: JALTE HUE STARS — har host star apne TYPE ke hisaab se
// animate hota hai (spectral type se; na ho to temperature se; kuch
// na ho to neutral default — type kabhi invent nahi hota). O/B:
// fierce, tez, bright blue-white glow; A: bright white; F:
// yellow-white; G: Suraj jaisa warm; K: orange, slow, calm; M:
// deep red, slow gentle pulse, dim glow. Suraj ki real photo par
// ghoomna (granulation) dikhta hai; baaki stars ki surface unke type
// ki procedural texture hai (artist's impression — real photo sirf
// Suraj ki hai).
function starNoise(t) {
  // Smooth pseudo-noise: 3 sine waves, range ~[-1, 1], koi tez jump nahi.
  return 0.5 * Math.sin(t * 0.9) + 0.3 * Math.sin(t * 1.7 + 1.3) + 0.2 * Math.sin(t * 2.9 + 2.1);
}
// Star ka spectral class — pehle real spectral type (st_spectype),
// na ho to temperature bands (st_teff), phir 'X' (neutral). Type
// kabhi invent nahi hota. Texture aur animation dono isi se bante hain.
function starClass(p) {
  const sp = (p.st_spectype || '').trim().toUpperCase();
  if (sp) {
    const c = sp.charAt(0); // "G2 V" -> G, "M5" -> M
    if ('OBAFGKM'.indexOf(c) >= 0) return c;
  }
  const teff = parseFloat(p.st_teff);
  if (!isNaN(teff) && teff > 0) {
    if (teff >= 30000) return 'O';
    if (teff >= 10000) return 'B';
    if (teff >= 7500) return 'A';
    if (teff >= 6000) return 'F';
    if (teff >= 5200) return 'G';
    if (teff >= 3700) return 'K';
    return 'M';
  }
  return 'X';
}
function starAnimProfile(p) {
  // Animation character star ke real type se (starClass dekho).
  // v3.9: amplitudes BAHUT badha diye — v3.8 wale itne halke the
  // (glow ±3%, flicker ±3-9%, rotation 0.025 rad/s = ek chakkar
  // ~4 minute) ki plain gole par kuch dikhta hi nahi tha. Ab:
  // rot = ghoomne ki speed rad/s (ek chakkar ~13-18 s, saaf dikhe,
  // blur nahi); flick = chamak ka amplitude (±16-22%); glowBase/
  // glowAmp = glow ki base opacity aur pulse amplitude; glowScaleAmp
  // = glow ke size ka pulse (±21-28%). Sab smooth sine-noise —
  // kabhi strobe/flash nahi. O/B sabse tez aur strong, M sabse
  // dheere aur halka.
  // v3.10: glowBase ~0.10 kam (0.70-0.77) — bada additive glow
  // satah ko dho deta tha, isliye features padhne mushkil the.
  // Pulse amplitudes (glowAmp, glowScaleAmp) aur speeds wahi hain.
  // v3.11: rotation tez (ek chakkar ~13-18 s), glow pulse bada
  // (±21-28% size, ±17-25% opacity), flicker saaf (±16-22%) —
  // taaki animation chhote gole par bhi aankh se pakdi jaye.
  // Rotation ab wall-clock se chalti hai (animate me starDt),
  // isliye ye speeds fps par depend nahi karti.
  const cls = starClass(p);
  switch (cls) {
    case 'O': // bahut garam blue-white — fierce, tez
    case 'B': return { speed: 2.8, flick: 0.22, glowBase: 0.72, glowAmp: 0.25, glowScaleAmp: 0.28, rot: 0.45 };
    case 'A': return { speed: 2.0, flick: 0.19, glowBase: 0.76, glowAmp: 0.22, glowScaleAmp: 0.25, rot: 0.42 };
    case 'F': return { speed: 1.6, flick: 0.18, glowBase: 0.77, glowAmp: 0.21, glowScaleAmp: 0.24, rot: 0.40 };
    case 'K': return { speed: 0.8, flick: 0.16, glowBase: 0.70, glowAmp: 0.18, glowScaleAmp: 0.22, rot: 0.35 };
    case 'M': return { speed: 0.5, flick: 0.16, glowBase: 0.62, glowAmp: 0.17, glowScaleAmp: 0.21, rot: 0.33 };
    case 'G': return { speed: 1.2, flick: 0.17, glowBase: 0.75, glowAmp: 0.20, glowScaleAmp: 0.23, rot: 0.38 };
    default: return { speed: 1.2, flick: 0.17, glowBase: 0.75, glowAmp: 0.20, glowScaleAmp: 0.23, rot: 0.38 }; // neutral
  }
}
let starBaseCol = [1, 1, 1]; // planet view ke star ka base rang (Sun = safed, baaki apna rang)
let starProfile = { speed: 1.2, flick: 0.17, glowBase: 0.75, glowAmp: 0.20, glowScaleAmp: 0.23, rot: 0.38 };
let lastStarT = 0; // v3.11: wall-clock rotation ke liye pichhle frame ka waqt (starDt isi se banta hai)
let starTexKey = ''; // planet view ke star par abhi kaunsi texture lagi hai ('__sun__' / '__star_M__' ...)
let starGlowBase = 3.6;      // planet-view glow ka base scale (updateStar set karta hai)
let sysStarGlow = null;      // Systems view ke central star ka glow sprite
let sysGlowBase = 3.2;       // uska base scale
let sysBaseCol = [1, 1, 1];  // Systems view ke central star ka base rang
let sysProfile = { speed: 1.2, flick: 0.17, glowBase: 0.75, glowAmp: 0.20, glowScaleAmp: 0.23, rot: 0.38 };
let miniIsStar = false;      // detail panel ka mini-globe abhi koi star dikha raha hai ya nahi
let miniProfile = { speed: 1.2, flick: 0.17, glowBase: 0.75, glowAmp: 0.20, glowScaleAmp: 0.23, rot: 0.38 };
let miniGlow = null;         // v3.9: detail panel ke mini-globe ka glow sprite (sirf star par)
let miniGlowBase = 3.4;      // uska base scale

// --- Right detail panel ka 3D photo (system mode click par): ek chhota
// alag 3D globe — mouse se ghumao, scroll se zoom karo. Planet ki wahi
// texture jo bade globe par hai; star par click par uske rang ka
// chamakta gola dikhta hai.
const miniCanvas = document.getElementById('miniScene');
const miniRenderer = new THREE.WebGLRenderer({ canvas: miniCanvas, antialias: true });
miniRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
miniRenderer.setSize(288, 288);
miniRenderer.outputEncoding = THREE.sRGBEncoding;
const miniScene = new THREE.Scene();
miniScene.background = new THREE.Color(0x000005);
const miniCamera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
miniCamera.position.set(0, 0.4, 3.4);
const miniSun = new THREE.DirectionalLight(0xffffff, 2.4);
miniSun.position.set(4, 2, 3);
miniScene.add(miniSun);
miniScene.add(new THREE.AmbientLight(0x445566, 1.0));
const miniGlobe = new THREE.Mesh(
  new THREE.SphereGeometry(1, 64, 64),
  new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 })
);
// v3.9: mini-globe ka glow — detail panel ki 3D photo (portrait) me
// star ka pulse dikhe, isliye mini scene me bhi glow sprite hai.
// Sirf star dikhate waqt visible; planet/chaand par chhupa rehta hai.
miniGlow = new THREE.Sprite(new THREE.SpriteMaterial({
  map: makeGlowTexture(), transparent: true, opacity: 0.70,
  blending: THREE.AdditiveBlending, depthWrite: false
}));
miniGlow.scale.set(miniGlowBase, miniGlowBase, 1);
miniGlow.visible = false;
miniScene.add(miniGlow);
let miniGlobeGen = 0; // pending mini-globe texture load ko invalidate
// karne ke liye — user jaldi switch kare to purana load naye globe
// par na lage.
addLimbDarkening(miniGlobe.material);
miniScene.add(miniGlobe);
const miniControls = new THREE.OrbitControls(miniCamera, miniRenderer.domElement);
miniControls.enableDamping = true;
miniControls.dampingFactor = 0.08;
miniControls.enablePan = false;
miniControls.minDistance = 1.8;
miniControls.maxDistance = 6;
miniControls.autoRotate = true;
miniControls.autoRotateSpeed = 1.2;

function setMiniGlobe(p, isStar) {
  miniGlobeGen++; // purana pending load (agar ho) cancel
  if (isStar) {
    // v3.8: har star ki surface texture — Sun ki REAL SDO photo, baaki
    // stars ki unke type ki procedural texture (artist's impression —
    // kisi telescope ne kisi aur star ki surface aise photograph
    // nahi ki). Photo khud chamke, isliye map + emissiveMap dono.
    miniIsStar = true;
    miniProfile = starAnimProfile(p);
    const col = starColour(p);
    if (miniGlow) { // v3.9: mini-globe ka glow usi star ke rang ka
      miniGlow.material.color.setRGB(col[0], col[1], col[2]);
      miniGlow.visible = true;
    }
    if (miniGlobe.material.map) miniGlobe.material.map.dispose();
    miniGlobe.material.map = null;
    miniGlobe.material.emissiveMap = null;
    miniGlobe.material.color.setRGB(col[0], col[1], col[2]);
    miniGlobe.material.emissive.setRGB(col[0], col[1], col[2]);
    miniGlobe.material.emissiveIntensity = 1;
    const texKey = (p.hostname === 'Sun') ? '__sun__' : '__star_' + starClass(p) + '__';
    const gen = miniGlobeGen;
    loader.load('/texture4k/' + texKey, (tex) => {
      if (gen !== miniGlobeGen) return; // tab tak koi aur detail khul gayi
      tex.encoding = THREE.sRGBEncoding;
      if (miniGlobe.material.map) miniGlobe.material.map.dispose();
      miniGlobe.material.map = tex;
      miniGlobe.material.emissiveMap = tex;
      miniGlobe.material.emissive.setRGB(1, 1, 1);
      miniGlobe.material.color.setRGB(1, 1, 1);
      miniGlobe.material.needsUpdate = true;
    });
    return;
  }
  setMiniGlobeFile(p.file);
}

function setMiniGlobeFile(file) {
  miniGlobeGen++; // pending Sun load (agar ho) cancel
  miniIsStar = false; // v3.8: planet dikh raha hai, star nahi
  miniGlobe.material.emissive.setRGB(0, 0, 0);
  miniGlobe.material.emissiveIntensity = 0;
  miniGlobe.material.emissiveMap = null;
  // Detail panel ki 3D photo hamesha 4K (4096x2048) texture se — wahi
  // jo badi single-planet view me hai. /texture/ (1024x512) yahan
  // bekaar/low-quality dikhta tha. Pehli baar ~10 s lag sakte hain,
  // uske baad disk cache se instant. Solar planets ke liye yahi
  // 4K real NASA photo deta hai (data/real_textures/).
  loader.load('/texture4k/' + encodeURIComponent(file), (tex) => {
    tex.encoding = THREE.sRGBEncoding;
    if (miniGlobe.material.map) miniGlobe.material.map.dispose();
    miniGlobe.material.map = tex;
    miniGlobe.material.needsUpdate = true;
  });
}

function setMiniGlobeMoon(m) {
  // Click kiye hue chaand ki apni 4K texture — real NASA mosaic
  // (Io, Europa, Titan...) ya uske asli type ka archetype.
  miniGlobeGen++; // pending Sun load (agar ho) cancel
  miniIsStar = false; // v3.8: chaand dikh raha hai, star nahi
  miniGlobe.material.emissive.setRGB(0, 0, 0);
  miniGlobe.material.emissiveIntensity = 0;
  miniGlobe.material.emissiveMap = null;
  loader.load('/moontexture/' + encodeURIComponent(m.name)
    + '?parent=' + encodeURIComponent(m.parent || '') + '&size=4096', (tex) => {
    tex.encoding = THREE.sRGBEncoding;
    if (miniGlobe.material.map) miniGlobe.material.map.dispose();
    miniGlobe.material.map = tex;
    miniGlobe.material.needsUpdate = true;
  });
}

// Detail panel me abhi kis planet ki detail khuli hai — usi ka
// satellite system view khulta hai jab photo par tap ho.
let currentDetailPlanet = null;

// Detail panel ki 3D photo par TAP (drag nahi) = us planet ka
// satellite system view. Tap = pointer down/up ke beech movement
// ~0 (6 px se kam); drag karne par kuch nahi hota.
let miniDownX = 0, miniDownY = 0;
miniCanvas.addEventListener('pointerdown', (e) => {
  miniDownX = e.clientX; miniDownY = e.clientY;
});
miniCanvas.addEventListener('pointerup', (e) => {
  const dx = e.clientX - miniDownX, dy = e.clientY - miniDownY;
  if (dx * dx + dy * dy > 36) return; // drag tha, tap nahi
  if (systemMode && currentDetailPlanet) enterSatView(currentDetailPlanet);
});

function satellitesText(p) {
  // Planet ke asli chaand (Solar System) — poori list se gin kar.
  // Exoplanets ke liye saaf keh do ki koi confirmed moon nahi hai.
  // v4.2 Track C: dwarf planets REAL_MOONS me nahi hain — unke known
  // moons yahan seedha likhe hain (Wikipedia), taaki galat "koi moon
  // nahi" message na aaye. In moons ka satellite view nahi bana hai.
  if (p.file === '__pluto__') return 'Charon, Styx, Nix, Kerberos, Hydra (kul 5 known)';
  if (p.file === '__haumea__') return 'Hiʻiaka, Namaka (kul 2 known)';
  if (p.file === '__eris__') return 'Dysnomia (kul 1 known)';
  if (p.file === '__makemake__') return 'MK 2 (kul 1 known)';
  if (p.file === '__ceres__') return 'Koi chaand nahi hai';
  // v4.3 Track C — candidates: moons wahi, seedha likhe (Wikipedia).
  if (p.file === '__orcus__') return 'Vanth (kul 1 known)';
  if (p.file === '__quaoar__') return 'Weywot (kul 1 confirmed; 1 aur unconfirmed)';
  if (p.file === '__gonggong__') return 'Xiangliu (kul 1 known)';
  if (p.file === '__salacia__') return 'Actaea (kul 1 known)';
  if (p.file === '__varda__') return 'Ilmarë (kul 1 known)';
  if (p.file === '__sedna__') return 'Koi chaand nahi hai';
  if (p.file === '__varuna__') return 'Koi confirmed chaand nahi hai (1 suspected, unconfirmed)';
  if (p.file === '__ixion__') return 'Koi chaand nahi hai';
  if (p.file === '__chaos__') return 'Koi confirmed chaand nahi hai (contact binary ho sakta hai)';
  // v4.3 Track D: asteroids — Ida/Dactyl, Didymos/Dimorphos aur
  // Dinkinesh/Selam ke chaand hain; baaki 10 ke koi confirmed chaand
  // nahi hai (exoplanet wala message yahan galat hota).
  if (p.name === 'Ida') return 'Dactyl (kul 1 known — Galileo 1993 me discover hua)';
  if (p.name === 'Didymos') return 'Dimorphos (kul 1 known — DART ne 26 Sep 2022 ko is par impact kiya)';
  if (p.name === 'Dinkinesh') return 'Selam (kul 1 known — Lucy flyby 2023 me discover hua; contact binary)';
  if (['Vesta', 'Eros', 'Itokawa', 'Ryugu', 'Bennu', 'Mathilde', 'Gaspra', 'Lutetia', '67P', 'Arrokoth'].indexOf(p.name) !== -1) return 'Koi confirmed chaand nahi hai';
  if (p.name in REAL_MOONS) {
    const moons = REAL_MOONS[p.name];
    if (!moons.length) return 'Koi chaand nahi hai';
    const majors = moons.filter((m) => (m.radius_km || 0) >= 150);
    const shown = moons.length <= 2 ? moons : majors;
    const extra = moons.length - shown.length;
    return shown.map((m) => m.name).join(', ')
      + (extra > 0 ? ' + ' + extra + ' aur chhote' : '')
      + ' (kul ' + moons.length + ' known)';
  }
  return 'Koi confirmed chaand nahi hai — abhi tak kisi exoplanet ka moon confirm nahi hua';
}

function fillMoonPanel(m) {
  // Chaand par click: uski detail right panel me, upar uski 3D photo.
  setDetailPlanetRows(true); // star ke baad chaand par click ho to rows wapas dikhao
  document.getElementById('miniScene').style.display = ''; // v4.3: asteroid detail ne chhupaya ho to wapas dikhao
  document.getElementById('dname').textContent = '🌙 ' + m.name + ' — ' + m.parent + ' ka chaand';
  document.getElementById('dtype').textContent = 'Natural satellite';
  document.getElementById('dmass').textContent = m.mass_me ? m.mass_me + ' M_earth' : '—';
  document.getElementById('dradius').textContent =
    m.radius_km.toLocaleString('en-IN') + ' km (' + (m.radius_km / 6371).toFixed(3) + ' R_earth)';
  document.getElementById('dteq').textContent = '—';
  document.getElementById('dorbper').textContent =
    Math.abs(m.period_d) + ' days (apne planet ke around)'
    + (m.period_d < 0 ? ' — retrograde (ulta ghumta hai)' : '');
  document.getElementById('dorbsmax').textContent =
    m.dist_km.toLocaleString('en-IN') + ' km (planet se doori)';
  document.getElementById('ddist').textContent = m.parent + ' ke around';
  document.getElementById('ddisc').textContent =
    m.disc === 'ancient' ? 'ancient (hamesha se known)' : m.disc;
  document.getElementById('dmethod').textContent = '—';
  document.getElementById('dassump').textContent =
    'REAL DATA — NASA. Size aur doori scene me dikhane ke liye compress ki gayi hain (asal doori bahut zyada hoti hai).';
  const parent = SOLAR_SYSTEM.planets.find((x) => x.name === m.parent);
  document.getElementById('dsat').textContent = parent ? satellitesText(parent) : '—';
  hideAstPhoto(); // v4.3 Track D: chaand ki detail me asteroid photo nahi
  fillDetailStarBlock(Object.assign({ hostname: 'Sun' }, SUN_DATA));
  currentDetailPlanet = parent || null; // photo tap = parent planet ka sat system
  setMiniGlobeMoon(m);
  document.getElementById('detailPhotoNote').textContent = 'Upar wali photo 3D hai — mouse se pakad kar ghumao, scroll se zoom karo. Photo par tap karo to us planet ka satellite system khulega (uske chaand uske around ghoomte hue).';
  document.getElementById('detailPanel').style.display = 'block';
}

// v3.7: Suraj ke real values (well-established, NASA data) — ek hi
// object, har jagah use hota hai (starData, 8 planets ki entries,
// chaand wali detail), taaki kahin purana/adhoora data na reh jaye.
const SUN_DATA = {
  st_spectype: 'G2 V', st_teff: '5778', st_rad: '1.00', st_mass: '1.00',
  st_lum: 0.0, st_age: '4.6', st_met: '0.0', st_dens: '1.41',
  st_rotp: '25.4', st_vsin: '2.0', st_vmag: '-26.74', st_kmag: '',
  st_logg: '4.44', st_absmag: '4.83', st_lum_lin: '1.00', st_nplanets: '8',
  st_hz: '0.95–1.67 AU (estimate)', st_life: '10.0 Gyr (estimate)',
  st_dist: '1 AU (8.3 light-minutes)'
};

// --- Our Solar System (v3.1): real NASA data for the Sun's 8 planets.
// Saare 8 planets + Moon ki textures REAL NASA PHOTOS hain
// (data/real_textures/ — MESSENGER, Magellan/Venera, Viking/MRO,
// Juno/Cassini, Voyager 2, LRO, Blue Marble), koi procedural art nahi.
// "dist_text" is the distance from Earth in AU (it changes as the
// planets move, so a range is given, never a fake exact number).
const SOLAR_SYSTEM = {
  star: 'Sun', solar: true,
  starData: Object.assign({ hostname: 'Sun' }, SUN_DATA),
  planets: [
    { name: 'Mercury', file: '__mercury__', type: 'Rocky, cratered (grey)', radius: '0.383', teq: '440', st_lum: 0.0, atmo: [0.6, 0.6, 0.6], mass: '0.055', orbper: '88', orbsmax: '0.387', dist_pc: '', dist_ly: '', dist_text: '0.5–1.5 AU', disc_year: 'ancient', method: 'naked eye', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA + REAL PHOTO — NASA (MESSENGER); grey cratered surface' },
    { name: 'Venus', file: '__venus__', type: 'Rocky, thick clouds (cream)', radius: '0.949', teq: '227', st_lum: 0.0, atmo: [0.9, 0.8, 0.6], mass: '0.815', orbper: '224.7', orbsmax: '0.723', dist_pc: '', dist_ly: '', dist_text: '0.28–1.7 AU', disc_year: 'ancient', method: 'naked eye', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA + REAL PHOTO — NASA (Magellan/Venera clouds); creamy cloud cover, surface 737 K (hottest planet)' },
    { name: 'Earth', file: '__earth__', type: 'Rocky, temperate (Earth-like)', radius: '1.00', teq: '255', st_lum: 0.0, atmo: [0.2, 0.53, 1.0], mass: '1.00', orbper: '365.25', orbsmax: '1.00', dist_pc: '', dist_ly: '', dist_text: '0 AU (home)', disc_year: '—', method: '— (home planet)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL PHOTO — NASA Blue Marble' },
    { name: 'Mars', file: '__mars__', type: 'Rocky, red desert', radius: '0.532', teq: '210', st_lum: 0.0, atmo: [0.9, 0.4, 0.2], mass: '0.107', orbper: '687', orbsmax: '1.524', dist_pc: '', dist_ly: '', dist_text: '0.37–2.7 AU', disc_year: 'ancient', method: 'naked eye', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA + REAL PHOTO — NASA (Viking/MRO); red desert + polar ice caps' },
    { name: 'Jupiter', file: '__jupiter__', type: 'Gas giant, banded', radius: '10.97', teq: '110', st_lum: 0.0, atmo: [0.8, 0.7, 0.5], mass: '317.8', orbper: '4333', orbsmax: '5.203', dist_pc: '', dist_ly: '', dist_text: '4.2–6.5 AU', disc_year: 'ancient', method: 'naked eye', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA + REAL PHOTO — NASA (Juno/Cassini); cream/brown bands + Great Red Spot' },
    { name: 'Saturn', file: '__saturn__', type: 'Gas giant, rings', radius: '9.14', teq: '81', st_lum: 0.0, atmo: [0.9, 0.8, 0.6], mass: '95.2', orbper: '10759', orbsmax: '9.537', dist_pc: '', dist_ly: '', dist_text: '8.0–11.0 AU', disc_year: 'ancient', method: 'naked eye', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA + REAL PHOTO — NASA (Cassini); pale gold bands, rings tilted ~27°' },
    { name: 'Uranus', file: '__uranus__', type: 'Ice giant, pale cyan', radius: '3.98', teq: '58', st_lum: 0.0, atmo: [0.6, 0.85, 0.85], mass: '14.5', orbper: '30687', orbsmax: '19.19', dist_pc: '', dist_ly: '', dist_text: '18.3–20.1 AU', disc_year: '1781', method: 'telescope (Herschel)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA + REAL PHOTO — NASA (Voyager 2); pale cyan, almost featureless' },
    { name: 'Neptune', file: '__neptune__', type: 'Ice giant, deep blue', radius: '3.86', teq: '47', st_lum: 0.0, atmo: [0.2, 0.4, 0.9], mass: '17.1', orbper: '60190', orbsmax: '30.07', dist_pc: '', dist_ly: '', dist_text: '29.0–31.0 AU', disc_year: '1846', method: 'telescope (Galle)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA + REAL PHOTO — NASA (Voyager 2); deep blue bands' },
    // v4.2 Track C — 5 DWARF PLANETS (real data; Wikipedia/NASA — see
    // CHANGES.md for sources). v4.3: Pluto + Ceres ki textures ab REAL
    // PHOTO hain (USGS mosaics, data/real_textures/ me bundled);
    // Haumea, Makemake, Eris + 9 candidates ki textures PROCEDURAL
    // VISUALIZATIONS hain (artist's impression, NOT real photos).
    // Haumea is really a fast-spinning triaxial ellipsoid
    // (~2,100×1,680×1,074 km); it is shown as a sphere using its mean
    // radius ≈780 km — shape is NOT to scale.
    { name: 'Ceres', file: '__ceres__', type: 'Dwarf planet, asteroid belt', radius: '0.074', teq: '167', st_lum: 0.0, atmo: [0.6, 0.6, 0.6], mass: '0.00016', orbper: '1680', orbsmax: '2.77', dist_pc: '', dist_ly: '', dist_text: '1.8–3.8 AU', disc_year: '1801', method: 'telescope (Piazzi)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA + REAL PHOTO — NASA/USGS Dawn FC global mosaic 140 m, Feb 2016 (data/real_textures/ceres.jpg; panchromatic/grayscale; mean radius 469.7 km; period 4.60 yr)' },
    { name: 'Pluto', file: '__pluto__', type: 'Dwarf planet, icy Kuiper belt', radius: '0.187', teq: '44', st_lum: 0.0, atmo: [0.85, 0.75, 0.6], mass: '0.0022', orbper: '90560', orbsmax: '39.48', dist_pc: '', dist_ly: '', dist_text: '38.5–40.5 AU', disc_year: '1930', method: 'telescope (Tombaugh)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA + REAL PHOTO — NASA/USGS New Horizons LORRI-MVIC global mosaic 300 m, Jul 2017 (data/real_textures/pluto.jpg; panchromatic/grayscale; mean radius 1,188.3 km; period 247.94 yr). South polar region (~-35° se neeche) flyby ke waqt andhere me tha — koi image nahi hai; woh hissa imaged mean tone se bhara gaya hai' },
    { name: 'Haumea', file: '__haumea__', type: 'Dwarf planet, elongated Kuiper belt', radius: '0.122', teq: '32', st_lum: 0.0, atmo: [0.85, 0.85, 0.8], mass: '0.00066', orbper: '103410', orbsmax: '43.12', dist_pc: '', dist_ly: '', dist_text: '42.1–44.1 AU', disc_year: '2004', method: 'telescope (Brown; Ortiz — disputed)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia (mean radius ≈780 km; period 283.12 yr; triaxial ≈2,100×1,680×1,074 km, shown as a sphere); PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    { name: 'Makemake', file: '__makemake__', type: 'Dwarf planet, Kuiper belt', radius: '0.112', teq: '34', st_lum: 0.0, atmo: [0.8, 0.5, 0.4], mass: '0.00053', orbper: '112365', orbsmax: '45.57', dist_pc: '', dist_ly: '', dist_text: '44.6–46.6 AU', disc_year: '2005', method: 'telescope (Brown/Trujillo/Rabinowitz)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia/NASA (diameter ≈1,430 km; period ≈307.6 yr); PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    { name: 'Eris', file: '__eris__', type: 'Dwarf planet, scattered disc', radius: '0.183', teq: '42', st_lum: 0.0, atmo: [0.9, 0.9, 0.9], mass: '0.0028', orbper: '204800', orbsmax: '67.99', dist_pc: '', dist_ly: '', dist_text: '67.0–69.0 AU', disc_year: '2005', method: 'telescope (Brown/Trujillo/Rabinowitz)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia (mean radius 1,163 km; period 560.7 yr); PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    // v4.3 Track C — 9 DWARF-PLANET CANDIDATES (real data, Wikipedia /
    // JPL SBDB se verified — see TRACK_NOTES.md; mass '—' jahan koi
    // moon nahi hai isliye mass measure nahi hua; teq published mean
    // jahan milta hai, warna blackbody equilibrium estimate albedo +
    // distance se, assumptions me saaf likha hai). Textures sab
    // PROCEDURAL VISUALIZATIONS hain (artist's impression, NOT real
    // photos — inme se kisi ki bhi global photo exist nahi karti).
    { name: 'Orcus', file: '__orcus__', type: 'Dwarf-planet candidate, plutino (2:3 resonant Kuiper belt)', radius: '0.071', teq: '44', st_lum: 0.0, atmo: [0.85, 0.85, 0.85], mass: '0.000092', orbper: '89557', orbsmax: '39.174', dist_pc: '', dist_ly: '', dist_text: '38.2–40.2 AU', disc_year: '2004', method: 'telescope (Brown/Trujillo/Rabinowitz)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia/JPL SBDB (diameter 910 km; period 245.19 yr; mass 5.48×10²⁰ kg, Orcus only; temp <44 K); CANDIDATE — IAU ne abhi dwarf planet confirm nahi kiya; PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    { name: 'Quaoar', file: '__quaoar__', type: 'Dwarf-planet candidate, classical Kuiper belt (ringed)', radius: '0.086', teq: '44', st_lum: 0.0, atmo: [0.85, 0.55, 0.45], mass: '0.000203', orbper: '105495', orbsmax: '43.694', dist_pc: '', dist_ly: '', dist_text: '42.7–44.7 AU', disc_year: '2002', method: 'telescope (Trujillo/Brown)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia/JPL SBDB (mean diameter 1,098 km, 2025 occultation; period 288.83 yr; mass 1.212×10²¹ kg; temp ≈44 K; 2 thin rings); CANDIDATE — IAU 2022–23 report me dwarf planet mana gaya; PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    { name: 'Gonggong', file: '__gonggong__', type: 'Dwarf-planet candidate, scattered disc (3:10 resonant)', radius: '0.097', teq: '33', st_lum: 0.0, atmo: [0.9, 0.45, 0.35], mass: '0.000293', orbper: '199837', orbsmax: '66.895', dist_pc: '', dist_ly: '', dist_text: '65.9–67.9 AU', disc_year: '2007', method: 'telescope (Schwamb/Brown/Rabinowitz)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia/JPL SBDB (mean diameter 1,230 km; period 547.13 yr; mass 1.75×10²¹ kg; teq ≈33 K estimated from albedo 0.14 + distance); CANDIDATE — dwarf status unconfirmed; PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    { name: 'Sedna', file: '__sedna__', type: 'Dwarf-planet candidate, detached (sednoid)', radius: '0.071', teq: '12', st_lum: 0.0, atmo: [0.9, 0.4, 0.3], mass: '—', orbper: '4160198', orbsmax: '506', dist_pc: '', dist_ly: '', dist_text: '505.0–507.0 AU', disc_year: '2003', method: 'telescope (Brown/Trujillo/Rabinowitz)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia/JPL SBDB (mean diameter 906 km, uncertainty +314/−258 km; period 11,390 yr; temp ≈12 K; mass UNKNOWN — koi moon nahi hai); CANDIDATE — dwarf status unconfirmed; PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    { name: 'Salacia', file: '__salacia__', type: 'Dwarf-planet candidate, classical Kuiper belt', radius: '0.066', teq: '42', st_lum: 0.0, atmo: [0.55, 0.55, 0.55], mass: '0.000081', orbper: '100073', orbsmax: '42.184', dist_pc: '', dist_ly: '', dist_text: '41.2–43.2 AU', disc_year: '2004', method: 'telescope (Roe/Brown/Barkume)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia/JPL SBDB (mean diameter 838 km; period 273.98 yr; system mass 4.86×10²⁰ kg incl. moon Actaea; teq ≈42 K estimated from albedo 0.041 + distance); CANDIDATE — dwarf status disputed (Grundy et al.: porous, maybe not solid); PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    { name: 'Varuna', file: '__varuna__', type: 'Dwarf-planet candidate, classical Kuiper belt', radius: '0.051', teq: '41', st_lum: 0.0, atmo: [0.8, 0.55, 0.45], mass: '—', orbper: '101980', orbsmax: '42.718', dist_pc: '', dist_ly: '', dist_text: '41.7–43.7 AU', disc_year: '2000', method: 'telescope (McMillan/Spacewatch)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia/JPL SBDB (mean diameter 654 km, uncertainty +154/−102 km; period 279.21 yr; mass UNKNOWN — koi confirmed moon nahi hai; teq ≈41 K estimated from albedo 0.127 + distance); CANDIDATE — dwarf status disputed (elongated Jacobi ellipsoid, likely not in equilibrium); PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    { name: 'Varda', file: '__varda__', type: 'Dwarf-planet candidate, classical Kuiper belt', radius: '0.058', teq: '44', st_lum: 0.0, atmo: [0.8, 0.6, 0.5], mass: '0.000045', orbper: '112868', orbsmax: '45.707', dist_pc: '', dist_ly: '', dist_text: '44.7–46.7 AU', disc_year: '2003', method: 'telescope (Larsen/Spacewatch)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia/JPL SBDB (area-equivalent diameter 740 km, 2018 occultation; period 309.02 yr; system mass 2.675×10²⁰ kg incl. moon Ilmarë; temp 44 K perihelion, JWST); CANDIDATE — dwarf status ambiguous (2026 reanalysis: 648 km volume-equivalent); PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    { name: 'Ixion', file: '__ixion__', type: 'Dwarf-planet candidate, plutino (2:3 resonant Kuiper belt)', radius: '0.055', teq: '43', st_lum: 0.0, atmo: [0.7, 0.45, 0.35], mass: '—', orbper: '90604', orbsmax: '39.497', dist_pc: '', dist_ly: '', dist_text: '38.5–40.5 AU', disc_year: '2001', method: 'telescope (Deep Ecliptic Survey)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia/JPL SBDB (mean diameter 697 km, 2020–23 occultations; period 248.06 yr; mass UNKNOWN — koi moon nahi hai; teq ≈43 K estimated from albedo 0.106 + distance; Wikipedia lists a 64 K brightness temperature, not a mean); CANDIDATE — transitional object, dwarf status unconfirmed; PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    { name: 'Chaos', file: '__chaos__', type: 'Dwarf-planet candidate, classical Kuiper belt (cubewano)', radius: '0.047', teq: '40', st_lum: 0.0, atmo: [0.8, 0.55, 0.45], mass: '—', orbper: '113199', orbsmax: '45.796', dist_pc: '', dist_ly: '', dist_text: '44.8–46.8 AU', disc_year: '1998', method: 'telescope (Deep Ecliptic Survey)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — Wikipedia/JPL SBDB (diameter 600 km, Herschel thermal; period 309.92 yr; mass UNKNOWN — koi confirmed moon nahi hai; teq ≈40 K estimated from albedo 0.10 + distance); CANDIDATE — size disputed, 2020–23 occultations suggest a compact/contact binary ~400–500 km equivalent, dwarf status weakest of the nine; PROCEDURAL VISUALIZATION — artist\'s impression, not a real photo' },
    // v4.3 Track D — 13 FAMOUS/VISITED ASTEROIDS (real data; JPL SBDB
    // + Wikipedia — see TRACK_NOTES.md for sources). 5 ke globe REAL
    // global mosaics hain (Vesta, Eros, Itokawa, Ryugu, Bennu); baaki 8
    // ka globe PROCEDURAL VISUALIZATION hai aur unki REAL PHOTO detail
    // panel me neeche dikhti hai (p.photo). Radius/mass SBDB se; teq
    // blackbody estimate 278/sqrt(a) K hai. 67P aur Arrokoth asal me
    // bilobate hain — yahan sphere dikhaye gaye hain, shape NOT to scale.
    { name: 'Vesta', file: '__vesta__', type: 'Asteroid, main belt (V-type)', radius: '0.041', teq: '181', st_lum: 0.0, atmo: [0.6, 0.6, 0.6], mass: '0.0000434', orbper: '1330', orbsmax: '2.36', dist_pc: '', dist_ly: '', dist_text: '1.4–3.4 AU', disc_year: '1807', method: 'telescope (Olbers)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 2.36 AU; period 3.63 yr; mean diameter 522.8 km) + Wikipedia (discovery 1807 Olbers; Dawn orbited 2011–2012); REAL PHOTO — Dawn FC HAMO global mosaic (USGS/NASA, 4096x2048); globe is the real mosaic, not art' },
    { name: 'Eros', file: '__eros__', type: 'Asteroid, Amor NEO (S-type)', radius: '0.00132', teq: '230', st_lum: 0.0, atmo: [0.7, 0.65, 0.55], mass: '1.12e-9', orbper: '643', orbsmax: '1.46', dist_pc: '', dist_ly: '', dist_text: '0.5–2.5 AU', disc_year: '1898', method: 'telescope (Witt)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 1.46 AU; period 1.76 yr; mean diameter 16.8 km) + Wikipedia (discovery 1898 Witt; NEAR Shoemaker orbited + landed 2000–2001); REAL PHOTO — NEAR MSI global basemap (NASA/JHUAPL, PDS, 4096x2048); globe is the real mosaic, not art' },
    { name: 'Itokawa', file: '__itokawa__', type: 'Asteroid, Apollo NEO (S-type)', radius: '0.000026', teq: '242', st_lum: 0.0, atmo: [0.75, 0.7, 0.6], mass: '5.3e-15', orbper: '556', orbsmax: '1.32', dist_pc: '', dist_ly: '', dist_text: '0.3–2.3 AU', disc_year: '1998', method: 'LINEAR survey', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 1.32 AU; period 1.52 yr; mean diameter 0.33 km; 535x294x209 m) + Wikipedia (discovery 1998 LINEAR; Hayabusa sampled 2005); REAL MAP — Stooke PDS global photomosaic from Hayabusa AMICA images (4096x2048); globe is the real mission-derived map, not art' },
    { name: 'Ryugu', file: '__ryugu__', type: 'Asteroid, Apollo NEO (Cb-type)', radius: '0.000070', teq: '255', st_lum: 0.0, atmo: [0.35, 0.32, 0.3], mass: '7.5e-14', orbper: '475', orbsmax: '1.19', dist_pc: '', dist_ly: '', dist_text: '0.2–2.2 AU', disc_year: '1999', method: 'LINEAR survey', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 1.19 AU; period 1.30 yr; mean diameter 0.896 km) + Wikipedia (discovery 1999 LINEAR; Hayabusa2 sampled 2018–2019); REAL PHOTO — Hayabusa2 ONC v-band global base map (JAXA/DARTS, Sugita et al. 2019; 2048x1024 from 1440x720 source); globe is the real mosaic, not art' },
    { name: 'Bennu', file: '__bennu__', type: 'Asteroid, Apollo NEO (B-type)', radius: '0.000038', teq: '262', st_lum: 0.0, atmo: [0.3, 0.28, 0.25], mass: '1.2e-14', orbper: '437', orbsmax: '1.13', dist_pc: '', dist_ly: '', dist_text: '0.1–2.1 AU', disc_year: '1999', method: 'LINEAR survey', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 1.13 AU; period 1.20 yr; mean diameter 0.484 km) + Wikipedia (discovery 1999 LINEAR; OSIRIS-REx sampled 2018–2021); REAL PHOTO — OSIRIS-REx OCAMS global PAN mosaic (USGS/NASA, 4096x2048); globe is the real mosaic, not art' },
    { name: 'Mathilde', file: '__mathilde__', type: 'Asteroid, main belt (C-type)', radius: '0.00414', teq: '171', st_lum: 0.0, atmo: [0.25, 0.23, 0.22], mass: '1.7e-8', orbper: '1570', orbsmax: '2.65', dist_pc: '', dist_ly: '', dist_text: '1.7–3.7 AU', disc_year: '1885', method: 'telescope (Palisa)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 2.65 AU; period 4.30 yr; diameter 52.8 km) + Wikipedia (discovery 1885 Palisa; NEAR flyby 27 Jun 1997); PROCEDURAL VISUALIZATION — globe is artist\'s impression, not a real photo (only one side imaged); REAL PHOTO neeche detail panel me hai (NEAR mosaic, PIA02477)', photo: 'mathilde_photo.jpg', photoCap: 'NEAR mosaic, 27 Jun 1997 (NASA/JPL/JHUAPL, PIA02477)' },
    { name: 'Gaspra', file: '__gaspra__', type: 'Asteroid, main belt (S-type)', radius: '0.00096', teq: '187', st_lum: 0.0, atmo: [0.7, 0.65, 0.55], mass: '', orbper: '1200', orbsmax: '2.21', dist_pc: '', dist_ly: '', dist_text: '1.2–3.2 AU', disc_year: '1916', method: 'telescope (Neujmin)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 2.21 AU; period 3.29 yr; diameter 12.2 km) + Wikipedia (discovery 1916 Neujmin; Galileo flyby 29 Oct 1991 — first asteroid flyby); PROCEDURAL VISUALIZATION — globe is artist\'s impression, not a real photo (only one side imaged); REAL PHOTO neeche detail panel me hai (Galileo mosaic, PIA00119)', photo: 'gaspra_photo.jpg', photoCap: 'Galileo mosaic, 29 Oct 1991 (NASA/JPL, PIA00119)' },
    { name: 'Ida', file: '__ida__', type: 'Asteroid, Koronis family (S-type)', radius: '0.00251', teq: '164', st_lum: 0.0, atmo: [0.7, 0.65, 0.55], mass: '6.9e-9', orbper: '1770', orbsmax: '2.86', dist_pc: '', dist_ly: '', dist_text: '1.9–3.9 AU', disc_year: '1884', method: 'telescope (Palisa)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 2.86 AU; period 4.84 yr; mean diameter 32 km; 59.8x25.4x18.6 km) + Wikipedia (discovery 1884 Palisa; Galileo flyby 28 Aug 1993; moon Dactyl — first asteroid moon); PROCEDURAL VISUALIZATION — globe is artist\'s impression, not a real photo (only one side imaged); REAL PHOTO neeche detail panel me hai (Galileo, Ida + Dactyl, PIA00333)', photo: 'ida_photo.jpg', photoCap: 'Galileo, 28 Aug 1993 — Ida + uska chaand Dactyl (NASA/JPL, PIA00333)' },
    { name: 'Lutetia', file: '__lutetia__', type: 'Asteroid, main belt (M-type)', radius: '0.00769', teq: '178', st_lum: 0.0, atmo: [0.65, 0.6, 0.55], mass: '2.8e-7', orbper: '1390', orbsmax: '2.43', dist_pc: '', dist_ly: '', dist_text: '1.4–3.4 AU', disc_year: '1852', method: 'telescope (Goldschmidt)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 2.43 AU; period 3.81 yr; diameter 98 km; 121x101x75 km) + Wikipedia (discovery 1852 Goldschmidt; Rosetta flyby 10 Jul 2010 — only ~half the surface seen); PROCEDURAL VISUALIZATION — globe is artist\'s impression, not a real photo; REAL PHOTO neeche detail panel me hai (Rosetta OSIRIS full globe)', photo: 'lutetia_photo.jpg', photoCap: 'Rosetta OSIRIS full globe, 10 Jul 2010 (ESA/MPS for OSIRIS Team)' },
    { name: '67P', file: '__67p__', type: 'Comet, Jupiter family (bilobate)', radius: '0.000267', teq: '149', st_lum: 0.0, atmo: [0.4, 0.35, 0.3], mass: '1.7e-12', orbper: '2350', orbsmax: '3.46', dist_pc: '', dist_ly: '', dist_text: '2.5–4.5 AU', disc_year: '1969', method: 'telescope (Churyumov/Gerasimenko)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 3.46 AU; period 6.43 yr; mean diameter 3.4 km; ~4.1x3.3x1.8 km) + Wikipedia (discovery 1969 Churyumov/Gerasimenko; Rosetta orbited 2014–2016); PROCEDURAL VISUALIZATION — globe is artist\'s impression, not a real photo (bilobate comet shown as a sphere — shape is NOT to scale; no global equirectangular photo mosaic exists); REAL PHOTO neeche detail panel me hai (Rosetta NavCam, PIA18423)', photo: '67p_photo.jpg', photoCap: 'Rosetta NavCam, 2014 (ESA/Rosetta/NAVCAM, PIA18423)' },
    { name: 'Arrokoth', file: '__arrokoth__', type: 'Kuiper belt object, contact binary', radius: '0.0017', teq: '42', st_lum: 0.0, atmo: [0.7, 0.45, 0.3], mass: '', orbper: '107000', orbsmax: '44.1', dist_pc: '', dist_ly: '', dist_text: '43.1–45.1 AU', disc_year: '2014', method: 'telescope (HST; Buie + New Horizons Search Team)', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 44.1 AU; period 293 yr) + Wikipedia (discovery 26 Jun 2014, HST; New Horizons flyby 1 Jan 2019; dimensions 34.5x19.8x13.8 km, two lobes Wenu + Weeyo; radius from volume-equivalent sphere); PROCEDURAL VISUALIZATION — globe is artist\'s impression, not a real photo (contact binary shown as a sphere — shape is NOT to scale; only one side imaged); REAL PHOTO neeche detail panel me hai (New Horizons colour composite)', photo: 'arrokoth_photo.jpg', photoCap: 'New Horizons, 1 Jan 2019 — near-natural colour composite (NASA/JHUAPL/SwRI)' },
    { name: 'Dinkinesh', file: '__dinkinesh__', type: 'Asteroid, main belt — binary', radius: '0.000056', teq: '188', st_lum: 0.0, atmo: [0.7, 0.65, 0.55], mass: '8.3e-14', orbper: '1190', orbsmax: '2.19', dist_pc: '', dist_ly: '', dist_text: '1.2–3.2 AU', disc_year: '1999', method: 'LINEAR survey', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 2.19 AU; period 3.26 yr; diameter 0.719 km) + Wikipedia (discovery 1999 LINEAR; Lucy flyby 1 Nov 2023; moon Selam — contact binary, 220 m, discovered in the flyby); PROCEDURAL VISUALIZATION — globe is artist\'s impression, not a real photo (only one side imaged); REAL PHOTO neeche detail panel me hai (Lucy family portrait, Dinkinesh + Selam)', photo: 'dinkinesh_photo.jpg', photoCap: 'Lucy L\'LORRI family portrait, 1 Nov 2023 — Dinkinesh + Selam (NASA/Goddard/SwRI/JHUAPL)' },
    { name: 'Didymos', file: '__didymos__', type: 'Asteroid, Apollo NEO (S-type) — binary', radius: '0.000061', teq: '217', st_lum: 0.0, atmo: [0.7, 0.65, 0.55], mass: '', orbper: '769', orbsmax: '1.64', dist_pc: '', dist_ly: '', dist_text: '0.6–2.6 AU', disc_year: '1996', method: 'Spacewatch survey', hostname: 'Sun', st_mass: '1.00', st_rad: '1.00', st_spectype: 'G2 V', st_teff: '5778', ...SUN_DATA, assumptions: 'REAL DATA — JPL SBDB (a 1.64 AU; period 2.11 yr; diameter 0.78 km) + Wikipedia (discovery 1996 Spacewatch; moon Dimorphos 160 m, discovered 2003; DART impacted Dimorphos 26 Sep 2022); PROCEDURAL VISUALIZATION — globe is artist\'s impression, not a real photo (only approach side imaged); REAL PHOTO neeche detail panel me hai (DART DRACO, Didymos + Dimorphos)', photo: 'didymos_photo.jpg', photoCap: 'DART DRACO, 26 Sep 2022 — last frame with both Didymos + Dimorphos (NASA/JHUAPL)' },
  ]
};

// --- Solar Systems view state (v3.1). Planet view is untouched by it.
let SYSTEMS = [];
let systemMode = false;
let currentSys = 0;      // abhi khula hua system (list me highlight ke liye)
let sysMeshes = [];      // {group, mesh, angle, speed, orbitR, data}
let sysMoons = [];        // {mesh, angle, speed, orbitR} — chaand, planet group ke child
let sysStarMesh = null;  // central star mesh of the shown system
let sysStarData = null;  // a planet entry of the shown system (star info)
let orbitOn = true;
const systemsGroup = new THREE.Group();
systemsGroup.visible = false;
scene.add(systemsGroup);
const sysClock = new THREE.Clock();
const raycaster = new THREE.Raycaster();
raycaster.camera = camera; // sprite raycast ko camera chahiye hota hai (v3.3)
const clickPos = new THREE.Vector2();

// Star colour from its real temperature (K); falls back to spectral
// type, then to luminosity. Returns [r, g, b] 0..1.
function starColour(p) {
  const teff = parseFloat(p.st_teff);
  if (!isNaN(teff) && teff > 0) {
    if (teff < 3000) return [1.0, 0.20, 0.05];   // deep red dwarf
    if (teff < 4000) return [1.0, 0.42, 0.10];   // red-orange
    if (teff < 5000) return [1.0, 0.62, 0.25];   // orange
    if (teff < 6000) return [1.0, 0.87, 0.45];   // yellow-white (Sun)
    if (teff < 7500) return [1.0, 0.97, 0.85];   // white
    if (teff < 10000) return [0.82, 0.89, 1.0];  // blue-white
    return [0.62, 0.77, 1.0];                    // hot blue star
  }
  const sp = (p.st_spectype || '').trim().toUpperCase();
  if (sp.startsWith('M')) return [1.0, 0.30, 0.08];
  if (sp.startsWith('K')) return [1.0, 0.60, 0.25];
  if (sp.startsWith('G')) return [1.0, 0.87, 0.45];
  if (sp.startsWith('F')) return [1.0, 0.95, 0.80];
  if (sp.startsWith('A')) return [0.85, 0.90, 1.0];
  if (sp.startsWith('B') || sp.startsWith('O')) return [0.62, 0.77, 1.0];
  // No temperature, no type: fall back to luminosity (dim = red dwarf).
  const lum = parseFloat(p.st_lum);
  if (!isNaN(lum) && lum < -1.5) return [1.0, 0.42, 0.10];
  return [1.0, 0.87, 0.45]; // assume Sun-like
}

function updateStar(p) {
  const col = starColour(p);
  starProfile = starAnimProfile(p); // v3.8: is star ke type ka animation
  starGlow.material.color.setRGB(col[0], col[1], col[2]);
  // v3.8: har star ki apni SURFACE TEXTURE — Sun ki REAL SDO photo
  // (data/real_textures/sun.jpg); baaki stars ki unke type ki
  // procedural texture (artist's impression — kisi telescope ne kisi
  // aur star ki surface aise photograph nahi ki).
  const texKey = (p.hostname === 'Sun') ? '__sun__' : '__star_' + starClass(p) + '__';
  if (starTexKey !== texKey) {
    starTexKey = texKey;
    if (starMesh.material.map) {
      starMesh.material.map.dispose();
      starMesh.material.map = null;
    }
    starBaseCol = [col[0], col[1], col[2]]; // texture aane tak star ka rang
    starMesh.material.color.setRGB(col[0], col[1], col[2]);
    loader.load('/texture4k/' + texKey, (tex) => {
      tex.encoding = THREE.sRGBEncoding;
      // Tab tak user kisi aur planet par ja chuka ho to texture
      // galat star par na lage — sirf ab bhi wahi star ho to lagao.
      if (starTexKey === texKey && PLANETS[current] && PLANETS[current].hostname === p.hostname) {
        if (starMesh.material.map) starMesh.material.map.dispose();
        starMesh.material.map = tex;
        starMesh.material.color.setRGB(1, 1, 1); // texture ka asli rang
        starBaseCol = [1, 1, 1];
        starMesh.material.needsUpdate = true;
      }
    });
  }
  // Star size: real ratio star-radius / planet-radius, compressed so the
  // scene stays viewable — but ALWAYS clearly bigger than the planet.
  // Sun/Earth true ratio is 109x; Proxima b's star is ~15x its planet.
  // Log-compressed: Sun -> ~2.8x planet, red dwarf -> ~2x planet.
  const sr = parseFloat(p.st_rad);   // star radius, solar radii
  const pr = parseFloat(p.radius);   // planet radius, Earth radii
  let ratio = 109; // fallback: Sun-like star, Earth-size planet
  if (!isNaN(sr) && sr > 0 && !isNaN(pr) && pr > 0) ratio = sr * 109.2 / pr;
  const starR = Math.min(2.8, Math.max(1.7, Math.pow(ratio, 0.25)));
  starMesh.scale.set(starR / 0.55, starR / 0.55, starR / 0.55);
  // Star ko planet se door rakho: planet edge + bada saaf gap, taaki
  // dono ke beech faasla dikhe (pehle star planet ke bilkul paas chipka
  // lagta tha — gap ab 5.0 hai, camera bhi peeche kar diya gaya hai).
  const gap = 5.0;
  starGroup.position.set(1 + starR + gap, 0.6, -1.2);
  const glow = starR * 3.0;
  starGlow.scale.set(glow, glow, 1);
  starGlowBase = glow; // v3.8: pulse isi base scale ke around hota hai
  // The planet is lit by ITS OWN star: tint the key light with the
  // star's colour, so a red-dwarf world gets warm light.
  sun.position.set(starGroup.position.x, 2.0, 1.5);
  sun.color.setRGB(col[0], col[1], col[2]);
}

// --- Real moons (NASA data) — sirf hamare Solar System ke planets ke.
// Exoplanets ke koi confirmed moon nahi hai (abhi tak koi exomoon
// confirm nahi hua), isliye unke liye kuch invent nahi kiya jata.
// radius_km / dist_km / period_d — real values, rounded.
const REAL_MOONS = {
  Mercury: [
  ],
  Venus: [
  ],
  Earth: [
    { name: 'Moon', parent: 'Earth', radius_km: 1738, mass_me: '0.0123', dist_km: 384399, period_d: 27.3216, disc: 'ancient' },
  ],
  Mars: [
    { name: 'Phobos', parent: 'Mars', radius_km: 11.08, mass_me: '', dist_km: 9375, period_d: 0.318, disc: '1877' },
    { name: 'Deimos', parent: 'Mars', radius_km: 6.27, mass_me: '', dist_km: 23458, period_d: 1.262, disc: '1877' },
  ],
  Jupiter: [
    { name: 'Io', parent: 'Jupiter', radius_km: 1821.6, mass_me: '0.01495', dist_km: 421800, period_d: 1.769, disc: '1610' },
    { name: 'Europa', parent: 'Jupiter', radius_km: 1560.8, mass_me: '0.00804', dist_km: 671100, period_d: 3.551, disc: '1610' },
    { name: 'Ganymede', parent: 'Jupiter', radius_km: 2632.27, mass_me: '0.02481', dist_km: 1070400, period_d: 7.155, disc: '1610' },
    { name: 'Callisto', parent: 'Jupiter', radius_km: 2410.3, mass_me: '0.01801', dist_km: 1882700, period_d: 16.69, disc: '1610' },
    { name: 'Amalthea', parent: 'Jupiter', radius_km: 83.5, mass_me: '', dist_km: 181400, period_d: 0.498, disc: '1892' },
    { name: 'Himalia', parent: 'Jupiter', radius_km: 69.8, mass_me: '', dist_km: 11461000, period_d: 250.56, disc: '1904' },
    { name: 'Elara', parent: 'Jupiter', radius_km: 39.95, mass_me: '', dist_km: 11741000, period_d: 259.64, disc: '1905' },
    { name: 'Pasiphae', parent: 'Jupiter', radius_km: 28.9, mass_me: '', dist_km: 23624000, period_d: 743.63, disc: '1908' },
    { name: 'Sinope', parent: 'Jupiter', radius_km: 17.5, mass_me: '', dist_km: 23939000, period_d: 758.9, disc: '1914' },
    { name: 'Lysithea', parent: 'Jupiter', radius_km: 21.1, mass_me: '', dist_km: 11717000, period_d: 259.2, disc: '1938' },
    { name: 'Carme', parent: 'Jupiter', radius_km: 23.3, mass_me: '', dist_km: 23404000, period_d: 734.17, disc: '1938' },
    { name: 'Ananke', parent: 'Jupiter', radius_km: 14.55, mass_me: '', dist_km: 21276000, period_d: 629.77, disc: '1951' },
    { name: 'Leda', parent: 'Jupiter', radius_km: 10.75, mass_me: '', dist_km: 11165000, period_d: 240.92, disc: '1974' },
    { name: 'Thebe', parent: 'Jupiter', radius_km: 49.3, mass_me: '', dist_km: 221900, period_d: 0.675, disc: '1979' },
    { name: 'Adrastea', parent: 'Jupiter', radius_km: 8.2, mass_me: '', dist_km: 129000, period_d: 0.298, disc: '1979' },
    { name: 'Metis', parent: 'Jupiter', radius_km: 21.5, mass_me: '', dist_km: 128000, period_d: 0.295, disc: '1979' },
    { name: 'Callirrhoe', parent: 'Jupiter', radius_km: 4.8, mass_me: '', dist_km: 24103000, period_d: 758.77, disc: '1999' },
    { name: 'Themisto', parent: 'Jupiter', radius_km: 4.5, mass_me: '', dist_km: 7284000, period_d: 130.02, disc: '1975/2000' },
    { name: 'Megaclite', parent: 'Jupiter', radius_km: 2.7, mass_me: '', dist_km: 23493000, period_d: 752.86, disc: '2000' },
    { name: 'Taygete', parent: 'Jupiter', radius_km: 2.5, mass_me: '', dist_km: 23280000, period_d: 732.41, disc: '2000' },
    { name: 'Chaldene', parent: 'Jupiter', radius_km: 1.9, mass_me: '', dist_km: 23100000, period_d: 723.72, disc: '2000' },
    { name: 'Harpalyke', parent: 'Jupiter', radius_km: 2.2, mass_me: '', dist_km: 20858000, period_d: 623.32, disc: '2000' },
    { name: 'Kalyke', parent: 'Jupiter', radius_km: 3.45, mass_me: '', dist_km: 23483000, period_d: 742.06, disc: '2000' },
    { name: 'Iocaste', parent: 'Jupiter', radius_km: 2.6, mass_me: '', dist_km: 21060000, period_d: 631.6, disc: '2000' },
    { name: 'Erinome', parent: 'Jupiter', radius_km: 1.6, mass_me: '', dist_km: 23196000, period_d: 728.46, disc: '2000' },
    { name: 'Isonoe', parent: 'Jupiter', radius_km: 1.9, mass_me: '', dist_km: 23155000, period_d: 726.23, disc: '2000' },
    { name: 'Praxidike', parent: 'Jupiter', radius_km: 3.5, mass_me: '', dist_km: 20908000, period_d: 625.39, disc: '2000' },
    { name: 'Autonoe', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 24046000, period_d: 760.95, disc: '2001' },
    { name: 'Thyone', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 20939000, period_d: 627.21, disc: '2001' },
    { name: 'Hermippe', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 21131000, period_d: 633.9, disc: '2001' },
    { name: 'Aitne', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 23229000, period_d: 730.18, disc: '2001' },
    { name: 'Eurydome', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 22865000, period_d: 717.33, disc: '2001' },
    { name: 'Euanthe', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 20797000, period_d: 620.49, disc: '2001' },
    { name: 'Euporie', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 19304000, period_d: 550.74, disc: '2001' },
    { name: 'Orthosie', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 20720000, period_d: 622.56, disc: '2001' },
    { name: 'Sponde', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 23487000, period_d: 748.34, disc: '2001' },
    { name: 'Kale', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 23217000, period_d: 729.47, disc: '2001' },
    { name: 'Pasithee', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 23004000, period_d: 719.44, disc: '2001' },
    { name: 'Hegemone', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 23577000, period_d: 739.88, disc: '2003' },
    { name: 'Mneme', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 21035000, period_d: 620.04, disc: '2003' },
    { name: 'Aoede', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 23980000, period_d: 761.5, disc: '2003' },
    { name: 'Thelxinoe', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 21164000, period_d: 628.09, disc: '2003' },
    { name: 'Arche', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 23355000, period_d: 731.95, disc: '2002' },
    { name: 'Kallichore', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 23288000, period_d: 728.73, disc: '2003' },
    { name: 'Helike', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 21069000, period_d: 626.32, disc: '2003' },
    { name: 'Carpo', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 17058000, period_d: 456.3, disc: '2003' },
    { name: 'Eukelade', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 23328000, period_d: 730.47, disc: '2003' },
    { name: 'Cyllene', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 23809000, period_d: 752, disc: '2003' },
    { name: 'Kore', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 24543000, period_d: 779.17, disc: '2003' },
    { name: 'Herse', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 22983000, period_d: 714.51, disc: '2003' },
    { name: 'S/2010 J 1', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 23314300, period_d: 723.2, disc: '2010' },
    { name: 'S/2010 J 2', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 20307200, period_d: 588.1, disc: '2010' },
    { name: 'Dia', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 12118000, period_d: 287, disc: '2000' },
    { name: 'S/2016 J 1', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 20595500, period_d: 602.7, disc: '2016' },
    { name: 'S/2003 J 18', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 20274000, period_d: 588, disc: '2003' },
    { name: 'S/2011 J 2', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 23329700, period_d: 726.8, disc: '2011' },
    { name: 'Eirene', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 23731800, period_d: 759.7, disc: '2003' },
    { name: 'Philophrosyne', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 22820000, period_d: 701.3, disc: '2003' },
    { name: 'S/2017 J 1', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 23484000, period_d: 734.2, disc: '2017' },
    { name: 'Eupheme', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 21199710, period_d: 627.8, disc: '2003' },
    { name: 'S/2003 J 19', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 22757000, period_d: 697.6, disc: '2003' },
    { name: 'Valetudo', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 18928100, period_d: 532, disc: '2016' },
    { name: 'S/2017 J 2', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 23241000, period_d: 723.8, disc: '2017' },
    { name: 'S/2017 J 3', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 20639300, period_d: 605.8, disc: '2017' },
    { name: 'Pandia', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 11494800, period_d: 251.8, disc: '2017' },
    { name: 'S/2017 J 5', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 23169400, period_d: 720.5, disc: '2017' },
    { name: 'S/2017 J 6', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 22394700, period_d: 684.7, disc: '2017' },
    { name: 'S/2017 J 7', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 20571500, period_d: 602.8, disc: '2017' },
    { name: 'S/2017 J 8', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 23174400, period_d: 720.7, disc: '2017' },
    { name: 'S/2017 J 9', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 21430000, period_d: 640.9, disc: '2017' },
    { name: 'Ersa', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 11453000, period_d: 250.4, disc: '2018' },
    { name: 'S/2011 J 1', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 20155300, period_d: 580.7, disc: '2011' },
    { name: 'S/2003 J 2', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 20554400, period_d: 602.02, disc: '2003' },
    { name: 'S/2003 J 4', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 22048600, period_d: 668.85, disc: '2003' },
    { name: 'S/2003 J 9', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 24168700, period_d: 767.6, disc: '2003' },
    { name: 'S/2003 J 10', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 22896000, period_d: 707.78, disc: '2003' },
    { name: 'S/2003 J 12', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 21557700, period_d: 646.64, disc: '2003' },
    { name: 'S/2003 J 16', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 20512500, period_d: 600.18, disc: '2003' },
    { name: 'S/2003 J 23', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 24678100, period_d: 792, disc: '2003' },
    { name: 'S/2003 J 24', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 23088000, period_d: 715.4, disc: '2003' },
    { name: 'S/2010 J 3', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 23862900, period_d: 753.28, disc: '2010' },
    { name: 'S/2010 J 4', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 22793400, period_d: 703.19, disc: '2010' },
    { name: 'S/2011 J 3', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 11797200, period_d: 261.77, disc: '2011' },
    { name: 'S/2011 J 6', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 23238700, period_d: 723.93, disc: '2011' },
    { name: 'S/2016 J 3', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 22213500, period_d: 676.37, disc: '2016' },
    { name: 'S/2016 J 4', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 23664100, period_d: 743.69, disc: '2016' },
    { name: 'S/2017 J 10', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 21523400, period_d: 645.09, disc: '2017' },
    { name: 'S/2017 J 11', parent: 'Jupiter', radius_km: 2, mass_me: '', dist_km: 22742300, period_d: 700.66, disc: '2017' },
    { name: 'S/2017 J 12', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 23270500, period_d: 725.4, disc: '2017' },
    { name: 'S/2017 J 13', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 22842700, period_d: 705.5, disc: '2017' },
    { name: 'S/2017 J 14', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 23412500, period_d: 732.04, disc: '2017' },
    { name: 'S/2017 J 15', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 23170300, period_d: 720.65, disc: '2017' },
    { name: 'S/2017 J 16', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 23007800, period_d: 713.13, disc: '2017' },
    { name: 'S/2017 J 17', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 11776100, period_d: 261.07, disc: '2017' },
    { name: 'S/2017 J 18', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 22923800, period_d: 709.24, disc: '2017' },
    { name: 'S/2018 J 2', parent: 'Jupiter', radius_km: 1.5, mass_me: '', dist_km: 11467500, period_d: 250.88, disc: '2018' },
    { name: 'S/2018 J 3', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 22826600, period_d: 704.56, disc: '2018' },
    { name: 'S/2018 J 4', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 16504300, period_d: 433.16, disc: '2018' },
    { name: 'S/2021 J 1', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 20667200, period_d: 606.99, disc: '2021' },
    { name: 'S/2021 J 2', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 21140600, period_d: 627.96, disc: '2021' },
    { name: 'S/2021 J 3', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 21495700, period_d: 643.85, disc: '2021' },
    { name: 'S/2021 J 4', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 22946700, period_d: 710.13, disc: '2021' },
    { name: 'S/2021 J 5', parent: 'Jupiter', radius_km: 1, mass_me: '', dist_km: 22831800, period_d: 704.8, disc: '2021' },
    { name: 'S/2021 J 6', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 23427200, period_d: 732.55, disc: '2021' },
    { name: 'S/2022 J 1', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 22015500, period_d: 667.34, disc: '2022' },
    { name: 'S/2022 J 2', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 22413200, period_d: 685.51, disc: '2022' },
    { name: 'S/2022 J 3', parent: 'Jupiter', radius_km: 0.5, mass_me: '', dist_km: 20912400, period_d: 617.82, disc: '2022' },
  ],
  Saturn: [
    { name: 'Mimas', parent: 'Saturn', radius_km: 198.2, mass_me: '1e-05', dist_km: 185540, period_d: 0.942, disc: '1789' },
    { name: 'Enceladus', parent: 'Saturn', radius_km: 252.1, mass_me: '2e-05', dist_km: 238040, period_d: 1.37, disc: '1789' },
    { name: 'Tethys', parent: 'Saturn', radius_km: 533.1, mass_me: '0.0001', dist_km: 294670, period_d: 1.888, disc: '1684' },
    { name: 'Dione', parent: 'Saturn', radius_km: 561.4, mass_me: '0.00018', dist_km: 377420, period_d: 2.737, disc: '1684' },
    { name: 'Rhea', parent: 'Saturn', radius_km: 763.8, mass_me: '0.00039', dist_km: 527070, period_d: 4.518, disc: '1672' },
    { name: 'Titan', parent: 'Saturn', radius_km: 2574.73, mass_me: '0.02252', dist_km: 1221870, period_d: 15.95, disc: '1655' },
    { name: 'Hyperion', parent: 'Saturn', radius_km: 135, mass_me: '', dist_km: 1500880, period_d: 21.28, disc: '1848' },
    { name: 'Iapetus', parent: 'Saturn', radius_km: 735.6, mass_me: '0.0003', dist_km: 3560840, period_d: 79.33, disc: '1671' },
    { name: 'Phoebe', parent: 'Saturn', radius_km: 106.5, mass_me: '', dist_km: 12947780, period_d: 550.31, disc: '1898' },
    { name: 'Janus', parent: 'Saturn', radius_km: 89.5, mass_me: '', dist_km: 151460, period_d: 0.695, disc: '1966/1980' },
    { name: 'Epimetheus', parent: 'Saturn', radius_km: 58.1, mass_me: '', dist_km: 151410, period_d: 0.694, disc: '1966/1980' },
    { name: 'Helene', parent: 'Saturn', radius_km: 17.6, mass_me: '', dist_km: 377420, period_d: 2.737, disc: '1980' },
    { name: 'Telesto', parent: 'Saturn', radius_km: 12.4, mass_me: '', dist_km: 294710, period_d: 1.888, disc: '1980/1981' },
    { name: 'Calypso', parent: 'Saturn', radius_km: 10.7, mass_me: '', dist_km: 294710, period_d: 1.888, disc: '1980/1981' },
    { name: 'Atlas', parent: 'Saturn', radius_km: 15.1, mass_me: '', dist_km: 137670, period_d: 0.602, disc: '1980' },
    { name: 'Prometheus', parent: 'Saturn', radius_km: 43.1, mass_me: '', dist_km: 139380, period_d: 0.613, disc: '1980' },
    { name: 'Pandora', parent: 'Saturn', radius_km: 40.7, mass_me: '', dist_km: 141720, period_d: 0.629, disc: '1980' },
    { name: 'Pan', parent: 'Saturn', radius_km: 14.1, mass_me: '', dist_km: 133580, period_d: 0.575, disc: '1981' },
    { name: 'Ymir', parent: 'Saturn', radius_km: 11, mass_me: '', dist_km: 23140400, period_d: 1315.58, disc: '2000' },
    { name: 'Paaliaq', parent: 'Saturn', radius_km: 14.5, mass_me: '', dist_km: 15200000, period_d: 686.95, disc: '2000' },
    { name: 'Tarvos', parent: 'Saturn', radius_km: 7.5, mass_me: '', dist_km: 17983000, period_d: 926.23, disc: '2000' },
    { name: 'Ijiraq', parent: 'Saturn', radius_km: 6, mass_me: '', dist_km: 11124000, period_d: 451.42, disc: '2000' },
    { name: 'Suttungr', parent: 'Saturn', radius_km: 3.5, mass_me: '', dist_km: 19459000, period_d: 1016.67, disc: '2000' },
    { name: 'Kiviuq', parent: 'Saturn', radius_km: 8, mass_me: '', dist_km: 11110000, period_d: 449.22, disc: '2000' },
    { name: 'Mundilfari', parent: 'Saturn', radius_km: 3.5, mass_me: '', dist_km: 18628000, period_d: 952.77, disc: '2000' },
    { name: 'Albiorix', parent: 'Saturn', radius_km: 14.3, mass_me: '', dist_km: 16182000, period_d: 783.45, disc: '2000' },
    { name: 'Skathi', parent: 'Saturn', radius_km: 4, mass_me: '', dist_km: 15540000, period_d: 728.2, disc: '2000' },
    { name: 'Erriapus', parent: 'Saturn', radius_km: 5, mass_me: '', dist_km: 17343000, period_d: 871.19, disc: '2000' },
    { name: 'Siarnaq', parent: 'Saturn', radius_km: 19.65, mass_me: '', dist_km: 18015400, period_d: 896.44, disc: '2000' },
    { name: 'Thrymr', parent: 'Saturn', radius_km: 3.5, mass_me: '', dist_km: 20314000, period_d: 1094.11, disc: '2000' },
    { name: 'Narvi', parent: 'Saturn', radius_km: 3.5, mass_me: '', dist_km: 19007000, period_d: 1003.86, disc: '2003' },
    { name: 'Methone', parent: 'Saturn', radius_km: 1.45, mass_me: '', dist_km: 194440, period_d: 1.01, disc: '2004' },
    { name: 'Pallene', parent: 'Saturn', radius_km: 2.22, mass_me: '', dist_km: 212280, period_d: 1.154, disc: '1981/2004' },
    { name: 'Polydeuces', parent: 'Saturn', radius_km: 1.3, mass_me: '', dist_km: 377200, period_d: 2.737, disc: '2004' },
    { name: 'Daphnis', parent: 'Saturn', radius_km: 3.8, mass_me: '', dist_km: 136500, period_d: 0.594, disc: '2005' },
    { name: 'Aegir', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 20751000, period_d: 1117.52, disc: '2004' },
    { name: 'Bebhionn', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 17119000, period_d: 834.84, disc: '2004' },
    { name: 'Bergelmir', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 19336000, period_d: 1005.74, disc: '2004' },
    { name: 'Bestla', parent: 'Saturn', radius_km: 3.5, mass_me: '', dist_km: 20192000, period_d: 1088.72, disc: '2004' },
    { name: 'Farbauti', parent: 'Saturn', radius_km: 2.5, mass_me: '', dist_km: 20377000, period_d: 1085.55, disc: '2004' },
    { name: 'Fenrir', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 22454000, period_d: 1260.35, disc: '2004' },
    { name: 'Fornjot', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 25146000, period_d: 1494.2, disc: '2004' },
    { name: 'Hati', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 19846000, period_d: 1038.61, disc: '2004' },
    { name: 'Hyrrokkin', parent: 'Saturn', radius_km: 4, mass_me: '', dist_km: 18437000, period_d: 931.86, disc: '2004' },
    { name: 'Kari', parent: 'Saturn', radius_km: 3.5, mass_me: '', dist_km: 22089000, period_d: 1230.97, disc: '2006' },
    { name: 'Loge', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 23058000, period_d: 1311.36, disc: '2006' },
    { name: 'Skoll', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 17665000, period_d: 878.29, disc: '2006' },
    { name: 'Surtur', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 22704000, period_d: 1297.36, disc: '2006' },
    { name: 'Anthe', parent: 'Saturn', radius_km: 0.9, mass_me: '', dist_km: 197700, period_d: 1.0365, disc: '2007' },
    { name: 'Jarnsaxa', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 18811000, period_d: 964.74, disc: '2006' },
    { name: 'Greip', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 18206000, period_d: 921.19, disc: '2006' },
    { name: 'Tarqeq', parent: 'Saturn', radius_km: 3.5, mass_me: '', dist_km: 18009000, period_d: 887.48, disc: '2007' },
    { name: 'Aegaeon', parent: 'Saturn', radius_km: 0.33, mass_me: '', dist_km: 167500, period_d: 0.808, disc: '2008' },
    { name: 'Gridr', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 19418000, period_d: 1010.55, disc: '2004' },
    { name: 'Angrboda', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 20636000, period_d: 1107.13, disc: '2004' },
    { name: 'Skrymir', parent: 'Saturn', radius_km: 4, mass_me: '', dist_km: 21163000, period_d: 1149.82, disc: '2004' },
    { name: 'Gerd', parent: 'Saturn', radius_km: 4, mass_me: '', dist_km: 21174000, period_d: 1150.69, disc: '2004' },
    { name: 'S/2004 S 26', parent: 'Saturn', radius_km: 4, mass_me: '', dist_km: 26676000, period_d: 1627.18, disc: '2004' },
    { name: 'Eggther', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 19976000, period_d: 1054.45, disc: '2004' },
    { name: 'S/2004 S 29', parent: 'Saturn', radius_km: 4, mass_me: '', dist_km: 16981000, period_d: 826.44, disc: '2004' },
    { name: 'Beli', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 20396000, period_d: 1087.84, disc: '2004' },
    { name: 'Gunnlod', parent: 'Saturn', radius_km: 4, mass_me: '', dist_km: 21214000, period_d: 1153.96, disc: '2004' },
    { name: 'Thiazzi', parent: 'Saturn', radius_km: 4, mass_me: '', dist_km: 24168000, period_d: 1403.18, disc: '2004' },
    { name: 'S/2004 S 34', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 24299000, period_d: 1414.59, disc: '2004' },
    { name: 'Alvaldi', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 22412000, period_d: 1253.08, disc: '2004' },
    { name: 'Geirrod', parent: 'Saturn', radius_km: 4, mass_me: '', dist_km: 21908000, period_d: 1211.02, disc: '2004' },
    { name: 'S/2004 S 7', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 20999000, period_d: 1140.24, disc: '2004' },
    { name: 'S/2004 S 12', parent: 'Saturn', radius_km: 2.5, mass_me: '', dist_km: 19878000, period_d: 1046.19, disc: '2004' },
    { name: 'S/2004 S 13', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 18404000, period_d: 933.48, disc: '2004' },
    { name: 'S/2004 S 17', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 19447000, period_d: 1014.7, disc: '2004' },
    { name: 'S/2004 S 21', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 22645000, period_d: 1272.61, disc: '2004' },
    { name: 'S/2004 S 24', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 22901000, period_d: 1294.25, disc: '2004' },
    { name: 'S/2004 S 28', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 22020000, period_d: 1220.31, disc: '2004' },
    { name: 'S/2004 S 31', parent: 'Saturn', radius_km: 4, mass_me: '', dist_km: 17568000, period_d: 869.65, disc: '2004' },
    { name: 'S/2004 S 36', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 23192000, period_d: 1319.07, disc: '2004' },
    { name: 'S/2004 S 37', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 15892000, period_d: 748.18, disc: '2004' },
    { name: 'S/2004 S 39', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 23575000, period_d: 1351.83, disc: '2004' },
    { name: 'S/2004 S 40', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 16075600, period_d: 765.92, disc: '2004' },
    { name: 'S/2004 S 41', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 18095000, period_d: 895.76, disc: '2004' },
    { name: 'S/2004 S 42', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 18240800, period_d: 910.61, disc: '2004' },
    { name: 'S/2004 S 43', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 18935000, period_d: 971.48, disc: '2004' },
    { name: 'S/2004 S 44', parent: 'Saturn', radius_km: 2.5, mass_me: '', dist_km: 19515400, period_d: 1014.98, disc: '2004' },
    { name: 'S/2004 S 45', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 19693600, period_d: 1058.95, disc: '2004' },
    { name: 'S/2004 S 46', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 20513000, period_d: 1107.57, disc: '2004' },
    { name: 'S/2004 S 47', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 16050600, period_d: 755.69, disc: '2004' },
    { name: 'S/2004 S 48', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 22136700, period_d: 1248.52, disc: '2004' },
    { name: 'S/2004 S 49', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 22399700, period_d: 1290.34, disc: '2004' },
    { name: 'S/2004 S 50', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 22346000, period_d: 1219.11, disc: '2004' },
    { name: 'S/2004 S 51', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 25208200, period_d: 1544.65, disc: '2004' },
    { name: 'S/2004 S 52', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 26448100, period_d: 1573.49, disc: '2004' },
    { name: 'S/2004 S 53', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 23279800, period_d: 1367.72, disc: '2004' },
    { name: 'S/2004 S 54', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 11265600, period_d: 446.42, disc: '2004' },
    { name: 'S/2004 S 55', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 11319500, period_d: 449.63, disc: '2004' },
    { name: 'S/2004 S 56', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 13661000, period_d: 596.13, disc: '2004' },
    { name: 'S/2004 S 57', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18119300, period_d: 910.59, disc: '2004' },
    { name: 'S/2004 S 58', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 18170500, period_d: 914.46, disc: '2004' },
    { name: 'S/2004 S 59', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19099100, period_d: 985.45, disc: '2004' },
    { name: 'S/2004 S 60', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19420700, period_d: 1010.44, disc: '2004' },
    { name: 'S/2004 S 61', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 20893400, period_d: 1127.53, disc: '2004' },
    { name: 'S/2005 S 4', parent: 'Saturn', radius_km: 2.5, mass_me: '', dist_km: 11324500, period_d: 448.63, disc: '2005' },
    { name: 'S/2005 S 5', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21366200, period_d: 1138.62, disc: '2005' },
    { name: 'S/2005 S 6', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17931200, period_d: 896.45, disc: '2005' },
    { name: 'S/2005 S 7', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18734500, period_d: 957.36, disc: '2005' },
    { name: 'S/2006 S 1', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 18790000, period_d: 963.37, disc: '2006' },
    { name: 'S/2006 S 3', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 22096000, period_d: 1227.21, disc: '2006' },
    { name: 'S/2006 S 9', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 14406600, period_d: 648.71, disc: '2006' },
    { name: 'S/2006 S 10', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18979900, period_d: 965.26, disc: '2006' },
    { name: 'S/2006 S 11', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19711900, period_d: 1018.45, disc: '2006' },
    { name: 'S/2006 S 12', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 19569800, period_d: 1043.16, disc: '2006' },
    { name: 'S/2006 S 13', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 19953800, period_d: 1061.74, disc: '2006' },
    { name: 'S/2006 S 14', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21062100, period_d: 1150.64, disc: '2006' },
    { name: 'S/2006 S 15', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 21799400, period_d: 1183.57, disc: '2006' },
    { name: 'S/2006 S 16', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21720700, period_d: 1217.36, disc: '2006' },
    { name: 'S/2006 S 17', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 22384900, period_d: 1262.48, disc: '2006' },
    { name: 'S/2006 S 18', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 22760700, period_d: 1324.09, disc: '2006' },
    { name: 'S/2006 S 19', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 23801100, period_d: 1324.68, disc: '2006' },
    { name: 'S/2006 S 20', parent: 'Saturn', radius_km: 2.5, mass_me: '', dist_km: 13193800, period_d: 563.89, disc: '2006' },
    { name: 'S/2006 S 21', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 15047400, period_d: 689.14, disc: '2006' },
    { name: 'S/2006 S 22', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 15139000, period_d: 695.44, disc: '2006' },
    { name: 'S/2006 S 23', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18176200, period_d: 914.89, disc: '2006' },
    { name: 'S/2006 S 24', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 18143200, period_d: 912.4, disc: '2006' },
    { name: 'S/2006 S 25', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18384900, period_d: 930.69, disc: '2006' },
    { name: 'S/2006 S 26', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18655900, period_d: 951.35, disc: '2006' },
    { name: 'S/2006 S 27', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19422100, period_d: 1010.55, disc: '2006' },
    { name: 'S/2006 S 28', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 22361800, period_d: 1248.46, disc: '2006' },
    { name: 'S/2006 S 29', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 25925400, period_d: 1558.48, disc: '2006' },
    { name: 'S/2007 S 2', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 16725000, period_d: 808.08, disc: '2007' },
    { name: 'S/2007 S 3', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 18975000, period_d: 977.8, disc: '2007' },
    { name: 'S/2007 S 5', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 15835700, period_d: 748.5, disc: '2007' },
    { name: 'S/2007 S 6', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18544900, period_d: 944.31, disc: '2007' },
    { name: 'S/2007 S 7', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 15931700, period_d: 742.79, disc: '2007' },
    { name: 'S/2007 S 8', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 17049000, period_d: 826.94, disc: '2007' },
    { name: 'S/2007 S 9', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 20174600, period_d: 1099.69, disc: '2007' },
    { name: 'S/2007 S 10', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 11380300, period_d: 453.26, disc: '2007' },
    { name: 'S/2007 S 11', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17602900, period_d: 871.95, disc: '2007' },
    { name: 'S/2009 S 1', parent: 'Saturn', radius_km: 0.15, mass_me: '', dist_km: 116900, period_d: 0.472, disc: '2009' },
    { name: 'S/2009 S 2', parent: 'Saturn', radius_km: null, mass_me: '', dist_km: 117059, period_d: 0.473, disc: '2009' },
    { name: 'S/2019 S 1', parent: 'Saturn', radius_km: 3, mass_me: '', dist_km: 11221000, period_d: 443.8, disc: '2019' },
    { name: 'S/2019 S 2', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 16559900, period_d: 796.22, disc: '2019' },
    { name: 'S/2019 S 3', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 17077200, period_d: 836.68, disc: '2019' },
    { name: 'S/2019 S 4', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17956700, period_d: 898.4, disc: '2019' },
    { name: 'S/2019 S 5', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19076900, period_d: 971.54, disc: '2019' },
    { name: 'S/2019 S 6', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 18198700, period_d: 905.41, disc: '2019' },
    { name: 'S/2019 S 7', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 20181300, period_d: 1093.86, disc: '2019' },
    { name: 'S/2019 S 8', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 20284400, period_d: 1080.6, disc: '2019' },
    { name: 'S/2019 S 9', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 20359000, period_d: 1104.27, disc: '2019' },
    { name: 'S/2019 S 10', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 20713400, period_d: 1129.53, disc: '2019' },
    { name: 'S/2019 S 11', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 20663700, period_d: 1097.33, disc: '2019' },
    { name: 'S/2019 S 12', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 20904500, period_d: 1130.4, disc: '2019' },
    { name: 'S/2019 S 13', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 20965800, period_d: 1132.9, disc: '2019' },
    { name: 'S/2019 S 14', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 17853000, period_d: 902, disc: '2019' },
    { name: 'S/2019 S 15', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21189700, period_d: 1156.21, disc: '2019' },
    { name: 'S/2019 S 16', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 23266700, period_d: 1360.26, disc: '2019' },
    { name: 'S/2019 S 17', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 22724100, period_d: 1322.15, disc: '2019' },
    { name: 'S/2019 S 18', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 23140700, period_d: 1349.74, disc: '2019' },
    { name: 'S/2019 S 19', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 23047200, period_d: 1342.57, disc: '2019' },
    { name: 'S/2019 S 20', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 23678600, period_d: 1343.58, disc: '2019' },
    { name: 'S/2019 S 21', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 26439000, period_d: 1572.06, disc: '2019' },
    { name: 'S/2019 S 22', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 11280600, period_d: 447.31, disc: '2019' },
    { name: 'S/2019 S 23', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 11288800, period_d: 447.8, disc: '2019' },
    { name: 'S/2019 S 24', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 11361100, period_d: 452.11, disc: '2019' },
    { name: 'S/2019 S 25', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 11306800, period_d: 448.87, disc: '2019' },
    { name: 'S/2019 S 26', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 11401300, period_d: 454.51, disc: '2019' },
    { name: 'S/2019 S 27', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 16179300, period_d: 768.34, disc: '2019' },
    { name: 'S/2019 S 28', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17684100, period_d: 877.99, disc: '2019' },
    { name: 'S/2019 S 29', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17345000, period_d: 852.85, disc: '2019' },
    { name: 'S/2019 S 30', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 17828600, period_d: 888.77, disc: '2019' },
    { name: 'S/2019 S 31', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17791000, period_d: 885.96, disc: '2019' },
    { name: 'S/2019 S 32', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 17712200, period_d: 880.08, disc: '2019' },
    { name: 'S/2019 S 33', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18930200, period_d: 972.41, disc: '2019' },
    { name: 'S/2019 S 34', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18317400, period_d: 925.57, disc: '2019' },
    { name: 'S/2019 S 35', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18429200, period_d: 934.06, disc: '2019' },
    { name: 'S/2019 S 36', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 20076300, period_d: 1062.04, disc: '2019' },
    { name: 'S/2019 S 37', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19980000, period_d: 1054.4, disc: '2019' },
    { name: 'S/2019 S 38', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 22356200, period_d: 1247.99, disc: '2019' },
    { name: 'S/2019 S 39', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 24139800, period_d: 1400.28, disc: '2019' },
    { name: 'S/2019 S 40', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 24549100, period_d: 1436.04, disc: '2019' },
    { name: 'S/2019 S 41', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 24773800, period_d: 1455.81, disc: '2019' },
    { name: 'S/2019 S 42', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 23850100, period_d: 1375.15, disc: '2019' },
    { name: 'S/2019 S 43', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 27185300, period_d: 1673.46, disc: '2019' },
    { name: 'S/2019 S 44', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 26083200, period_d: 1572.74, disc: '2019' },
    { name: 'S/2020 S 1', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 11338700, period_d: 450.83, disc: '2020' },
    { name: 'S/2020 S 2', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17869300, period_d: 907, disc: '2020' },
    { name: 'S/2020 S 3', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18054700, period_d: 896.35, disc: '2020' },
    { name: 'S/2020 S 4', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18235500, period_d: 910.34, disc: '2020' },
    { name: 'S/2020 S 5', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18391300, period_d: 933.52, disc: '2020' },
    { name: 'S/2020 S 6', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21265300, period_d: 1149.11, disc: '2020' },
    { name: 'S/2020 S 7', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17400000, period_d: 844.85, disc: '2020' },
    { name: 'S/2020 S 8', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21966700, period_d: 1201.72, disc: '2020' },
    { name: 'S/2020 S 9', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 25434100, period_d: 1565.23, disc: '2020' },
    { name: 'S/2020 S 10', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 25314800, period_d: 1479.87, disc: '2020' },
    { name: 'S/2020 S 11', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 11298100, period_d: 448.35, disc: '2020' },
    { name: 'S/2020 S 12', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 11330300, period_d: 450.27, disc: '2020' },
    { name: 'S/2020 S 13', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 11402800, period_d: 454.6, disc: '2020' },
    { name: 'S/2020 S 14', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 16078400, period_d: 761.16, disc: '2020' },
    { name: 'S/2020 S 15', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 16835100, period_d: 815.52, disc: '2020' },
    { name: 'S/2020 S 16', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17123200, period_d: 836.55, disc: '2020' },
    { name: 'S/2020 S 17', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17080300, period_d: 833.41, disc: '2020' },
    { name: 'S/2020 S 18', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17780100, period_d: 885.15, disc: '2020' },
    { name: 'S/2020 S 19', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 17871400, period_d: 891.98, disc: '2020' },
    { name: 'S/2020 S 20', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18133100, period_d: 911.64, disc: '2020' },
    { name: 'S/2020 S 21', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18638400, period_d: 950.01, disc: '2020' },
    { name: 'S/2020 S 22', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19230200, period_d: 995.61, disc: '2020' },
    { name: 'S/2020 S 23', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19589700, period_d: 1023.66, disc: '2020' },
    { name: 'S/2020 S 24', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 20633100, period_d: 1106.53, disc: '2020' },
    { name: 'S/2020 S 25', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 20748900, period_d: 1115.85, disc: '2020' },
    { name: 'S/2020 S 26', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21541200, period_d: 1180.37, disc: '2020' },
    { name: 'S/2020 S 27', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21656900, period_d: 1189.9, disc: '2020' },
    { name: 'S/2020 S 28', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 22512300, period_d: 1261.08, disc: '2020' },
    { name: 'S/2020 S 29', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 21938200, period_d: 1213.16, disc: '2020' },
    { name: 'S/2020 S 30', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21351300, period_d: 1164.79, disc: '2020' },
    { name: 'S/2020 S 31', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 22892500, period_d: 1293.17, disc: '2020' },
    { name: 'S/2020 S 32', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21397500, period_d: 1168.58, disc: '2020' },
    { name: 'S/2020 S 33', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 23430100, period_d: 1338.98, disc: '2020' },
    { name: 'S/2020 S 34', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 22873000, period_d: 1291.52, disc: '2020' },
    { name: 'S/2020 S 35', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 23277200, period_d: 1325.9, disc: '2020' },
    { name: 'S/2020 S 36', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 23272100, period_d: 1325.46, disc: '2020' },
    { name: 'S/2020 S 37', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 23229500, period_d: 1321.82, disc: '2020' },
    { name: 'S/2020 S 38', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 23609000, period_d: 1354.35, disc: '2020' },
    { name: 'S/2020 S 39', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 24697100, period_d: 1449.05, disc: '2020' },
    { name: 'S/2020 S 40', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 23311800, period_d: 1328.86, disc: '2020' },
    { name: 'S/2020 S 41', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 25397200, period_d: 1511.1, disc: '2020' },
    { name: 'S/2020 S 42', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 24750100, period_d: 1453.72, disc: '2020' },
    { name: 'S/2020 S 43', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 26232300, period_d: 1586.24, disc: '2020' },
    { name: 'S/2020 S 44', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 28043800, period_d: 1753.36, disc: '2020' },
    { name: 'S/2023 S 1', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 11207800, period_d: 442.99, disc: '2023' },
    { name: 'S/2023 S 2', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 11310900, period_d: 449.12, disc: '2023' },
    { name: 'S/2023 S 3', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17617600, period_d: 873.04, disc: '2023' },
    { name: 'S/2023 S 4', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 17945800, period_d: 897.55, disc: '2023' },
    { name: 'S/2023 S 5', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 25010600, period_d: 1476.73, disc: '2023' },
    { name: 'S/2023 S 6', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 11090800, period_d: 436.07, disc: '2023' },
    { name: 'S/2023 S 7', parent: 'Saturn', radius_km: 2, mass_me: '', dist_km: 11725400, period_d: 474.03, disc: '2023' },
    { name: 'S/2023 S 8', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 14327600, period_d: 640.29, disc: '2023' },
    { name: 'S/2023 S 9', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 15108800, period_d: 693.36, disc: '2023' },
    { name: 'S/2023 S 10', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 15426700, period_d: 715.36, disc: '2023' },
    { name: 'S/2023 S 11', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 15041200, period_d: 688.71, disc: '2023' },
    { name: 'S/2023 S 12', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 15806900, period_d: 741.97, disc: '2023' },
    { name: 'S/2023 S 13', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 16343300, period_d: 780.05, disc: '2023' },
    { name: 'S/2023 S 14', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 17170800, period_d: 840.04, disc: '2023' },
    { name: 'S/2023 S 15', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 17560100, period_d: 868.77, disc: '2023' },
    { name: 'S/2023 S 16', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 17246200, period_d: 845.58, disc: '2023' },
    { name: 'S/2023 S 17', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 17340200, period_d: 852.5, disc: '2023' },
    { name: 'S/2023 S 18', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 17229200, period_d: 844.33, disc: '2023' },
    { name: 'S/2023 S 19', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 17464000, period_d: 861.64, disc: '2023' },
    { name: 'S/2023 S 20', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18004000, period_d: 901.92, disc: '2023' },
    { name: 'S/2023 S 21', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 18624800, period_d: 948.97, disc: '2023' },
    { name: 'S/2023 S 22', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 18428000, period_d: 933.97, disc: '2023' },
    { name: 'S/2023 S 23', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19212500, period_d: 994.23, disc: '2023' },
    { name: 'S/2023 S 24', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19340900, period_d: 1004.22, disc: '2023' },
    { name: 'S/2023 S 25', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 19736100, period_d: 1035.16, disc: '2023' },
    { name: 'S/2023 S 26', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 20308700, period_d: 1080.53, disc: '2023' },
    { name: 'S/2023 S 27', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 19613700, period_d: 1025.54, disc: '2023' },
    { name: 'S/2023 S 28', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 20032700, period_d: 1058.58, disc: '2023' },
    { name: 'S/2023 S 29', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 20783300, period_d: 1118.63, disc: '2023' },
    { name: 'S/2023 S 30', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21318800, period_d: 1162.14, disc: '2023' },
    { name: 'S/2023 S 31', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 21210600, period_d: 1153.31, disc: '2023' },
    { name: 'S/2023 S 32', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 21035300, period_d: 1139.03, disc: '2023' },
    { name: 'S/2023 S 33', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 20754100, period_d: 1116.27, disc: '2023' },
    { name: 'S/2023 S 34', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 21370100, period_d: 1166.33, disc: '2023' },
    { name: 'S/2023 S 35', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 21972400, period_d: 1215.99, disc: '2023' },
    { name: 'S/2023 S 36', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 21856400, period_d: 1206.38, disc: '2023' },
    { name: 'S/2023 S 37', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 21949400, period_d: 1214.09, disc: '2023' },
    { name: 'S/2023 S 38', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 21849300, period_d: 1205.78, disc: '2023' },
    { name: 'S/2023 S 39', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 22078600, period_d: 1224.82, disc: '2023' },
    { name: 'S/2023 S 40', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 22318600, period_d: 1244.84, disc: '2023' },
    { name: 'S/2023 S 41', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 22335800, period_d: 1246.28, disc: '2023' },
    { name: 'S/2023 S 42', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 22403800, period_d: 1251.98, disc: '2023' },
    { name: 'S/2023 S 43', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 23496200, period_d: 1344.65, disc: '2023' },
    { name: 'S/2023 S 44', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 26287700, period_d: 1591.27, disc: '2023' },
    { name: 'S/2023 S 45', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 23419900, period_d: 1338.11, disc: '2023' },
    { name: 'S/2023 S 46', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 25366500, period_d: 1508.36, disc: '2023' },
    { name: 'S/2023 S 47', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 26653400, period_d: 1624.59, disc: '2023' },
    { name: 'S/2023 S 48', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 20439300, period_d: 1090.97, disc: '2023' },
    { name: 'S/2023 S 49', parent: 'Saturn', radius_km: 1.5, mass_me: '', dist_km: 22042000, period_d: 1221.77, disc: '2023' },
    { name: 'S/2023 S 50', parent: 'Saturn', radius_km: 1, mass_me: '', dist_km: 17611300, period_d: 872.57, disc: '2023' },
  ],
  Uranus: [
    { name: 'Ariel', parent: 'Uranus', radius_km: 578.9, mass_me: '', dist_km: 190900, period_d: 2.52, disc: '1851' },
    { name: 'Umbriel', parent: 'Uranus', radius_km: 582.4, mass_me: '', dist_km: 266000, period_d: 4.144, disc: '1851' },
    { name: 'Titania', parent: 'Uranus', radius_km: 788.9, mass_me: '', dist_km: 436300, period_d: 8.706, disc: '1787' },
    { name: 'Oberon', parent: 'Uranus', radius_km: 761.4, mass_me: '', dist_km: 583500, period_d: 13.46, disc: '1787' },
    { name: 'Miranda', parent: 'Uranus', radius_km: 235.8, mass_me: '', dist_km: 129900, period_d: 1.413, disc: '1948' },
    { name: 'Cordelia', parent: 'Uranus', radius_km: 20.1, mass_me: '', dist_km: 49800, period_d: 0.335, disc: '1986' },
    { name: 'Ophelia', parent: 'Uranus', radius_km: 21.4, mass_me: '', dist_km: 53800, period_d: 0.376, disc: '1986' },
    { name: 'Bianca', parent: 'Uranus', radius_km: 25.7, mass_me: '', dist_km: 59200, period_d: 0.435, disc: '1986' },
    { name: 'Cressida', parent: 'Uranus', radius_km: 39.8, mass_me: '', dist_km: 61800, period_d: 0.464, disc: '1986' },
    { name: 'Desdemona', parent: 'Uranus', radius_km: 32, mass_me: '', dist_km: 62700, period_d: 0.474, disc: '1986' },
    { name: 'Juliet', parent: 'Uranus', radius_km: 46.8, mass_me: '', dist_km: 64400, period_d: 0.493, disc: '1986' },
    { name: 'Portia', parent: 'Uranus', radius_km: 67.6, mass_me: '', dist_km: 66100, period_d: 0.513, disc: '1986' },
    { name: 'Rosalind', parent: 'Uranus', radius_km: 36, mass_me: '', dist_km: 69900, period_d: 0.558, disc: '1986' },
    { name: 'Belinda', parent: 'Uranus', radius_km: 40.3, mass_me: '', dist_km: 75300, period_d: 0.624, disc: '1986' },
    { name: 'Puck', parent: 'Uranus', radius_km: 81, mass_me: '', dist_km: 86000, period_d: 0.762, disc: '1985' },
    { name: 'Caliban', parent: 'Uranus', radius_km: 36.4, mass_me: '', dist_km: 7231100, period_d: 579.73, disc: '1997' },
    { name: 'Sycorax', parent: 'Uranus', radius_km: 93, mass_me: '', dist_km: 12179400, period_d: 1288.38, disc: '1997' },
    { name: 'Prospero', parent: 'Uranus', radius_km: 25, mass_me: '', dist_km: 16256000, period_d: 1978.29, disc: '1999' },
    { name: 'Setebos', parent: 'Uranus', radius_km: 24, mass_me: '', dist_km: 17418000, period_d: 2225.21, disc: '1999' },
    { name: 'Stephano', parent: 'Uranus', radius_km: 16, mass_me: '', dist_km: 8004000, period_d: 677.36, disc: '1999' },
    { name: 'Trinculo', parent: 'Uranus', radius_km: 9.5, mass_me: '', dist_km: 8504000, period_d: 749.24, disc: '2001' },
    { name: 'Francisco', parent: 'Uranus', radius_km: 11, mass_me: '', dist_km: 4276000, period_d: 266.56, disc: '2001' },
    { name: 'Margaret', parent: 'Uranus', radius_km: 10, mass_me: '', dist_km: 14345000, period_d: 1687.01, disc: '2003' },
    { name: 'Ferdinand', parent: 'Uranus', radius_km: 10, mass_me: '', dist_km: 20901000, period_d: 2887.21, disc: '2001' },
    { name: 'Perdita', parent: 'Uranus', radius_km: 15, mass_me: '', dist_km: 76417, period_d: 0.638, disc: '1986' },
    { name: 'Mab', parent: 'Uranus', radius_km: 12, mass_me: '', dist_km: 97736, period_d: 0.923, disc: '2003' },
    { name: 'Cupid', parent: 'Uranus', radius_km: 9, mass_me: '', dist_km: 74392, period_d: 0.613, disc: '2003' },
    { name: 'S/2025 U 1', parent: 'Uranus', radius_km: 4, mass_me: '', dist_km: 56250, period_d: 0.402, disc: '2025' },
    { name: 'S/2023 U 1', parent: 'Uranus', radius_km: 4, mass_me: '', dist_km: 7978000, period_d: 680.76, disc: '2023' },
  ],
  Neptune: [
    { name: 'Triton', parent: 'Neptune', radius_km: 1352.6, mass_me: '0.00358', dist_km: 354800, period_d: 5879, disc: '1846' },
    { name: 'Nereid', parent: 'Neptune', radius_km: 167.5, mass_me: '', dist_km: 5513900, period_d: 360.13, disc: '1949' },
    { name: 'Naiad', parent: 'Neptune', radius_km: 33, mass_me: '', dist_km: 48300, period_d: 0.295, disc: '1989' },
    { name: 'Thalassa', parent: 'Neptune', radius_km: 41, mass_me: '', dist_km: 50100, period_d: 0.311, disc: '1989' },
    { name: 'Despina', parent: 'Neptune', radius_km: 75, mass_me: '', dist_km: 52600, period_d: 0.334, disc: '1989' },
    { name: 'Galatea', parent: 'Neptune', radius_km: 89, mass_me: '', dist_km: 62000, period_d: 0.429, disc: '1989' },
    { name: 'Larissa', parent: 'Neptune', radius_km: 97, mass_me: '', dist_km: 73600, period_d: 0.554, disc: '1981/1989' },
    { name: 'Proteus', parent: 'Neptune', radius_km: 210, mass_me: '', dist_km: 117700, period_d: 1.122, disc: '1989' },
    { name: 'Halimede', parent: 'Neptune', radius_km: 30.5, mass_me: '', dist_km: 16590500, period_d: 1879, disc: '2002' },
    { name: 'Psamathe', parent: 'Neptune', radius_km: 19, mass_me: '', dist_km: 47646600, period_d: 9149, disc: '2003' },
    { name: 'Sao', parent: 'Neptune', radius_km: 20, mass_me: '', dist_km: 22239900, period_d: 2919, disc: '2002' },
    { name: 'Laomedeia', parent: 'Neptune', radius_km: 20, mass_me: '', dist_km: 23499900, period_d: 3168, disc: '2002' },
    { name: 'Neso', parent: 'Neptune', radius_km: 30, mass_me: '', dist_km: 49897800, period_d: 9805, disc: '2002' },
    { name: 'Hippocamp', parent: 'Neptune', radius_km: 17.4, mass_me: '', dist_km: 105300, period_d: 0.95, disc: '2004/2013' },
    { name: 'S/2002 N 5', parent: 'Neptune', radius_km: 19, mass_me: '', dist_km: 23414700, period_d: 3151, disc: '2002' },
    { name: 'S/2021 N 1', parent: 'Neptune', radius_km: 12.5, mass_me: '', dist_km: 50700200, period_d: 10043, disc: '2021' },
  ],
};

// Planet view ka Moon (Earth ke saath) — uski apni 4K real photo
// (NASA LRO) /moontexture/ endpoint se. System view ke chaand ab
// moonMaterialFor() se apni-apni accurate texture lete hain.
const moonMat = new THREE.MeshStandardMaterial({ color: 0xb5b5b5, roughness: 1, metalness: 0 });
loader.load('/moontexture/Moon?parent=Earth', (tex) => {
  tex.encoding = THREE.sRGBEncoding;
  moonMat.map = tex;
  moonMat.color.setRGB(1, 1, 1);
  moonMat.needsUpdate = true;
});

// --- Chaand ki textures: har chaand ki apni accurate texture
// (/moontexture/ endpoint — 21 bade chaand real NASA mosaics 4K,
// baaki apne asli type ka archetype). Ek hi URL wale saare chaand
// ek hi THREE.Texture/material share karte hain — Saturn ke 275
// chaand ka matlab 275 GPU copies NAHI. Size: system view 1024,
// satellite view 2048, detail panel 4K.
const moonMatCache = {};
function moonMaterialFor(name, parent, size) {
  const url = '/moontexture/' + encodeURIComponent(name)
    + '?parent=' + encodeURIComponent(parent || '')
    + '&size=' + (size || 1024);
  if (moonMatCache[url]) return moonMatCache[url];
  const mat = new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 });
  mat.userData.moonShared = true; // clearSystemScene isse dispose na kare
  loader.load(url, (tex) => {
    tex.encoding = THREE.sRGBEncoding;
    mat.map = tex;
    mat.needsUpdate = true;
  });
  moonMatCache[url] = mat;
  return mat;
}

// --- Earth's Moon (planet view only): real data — radius 0.27 R_earth,
// doori 384,400 km (~60 R_earth; yahan dikhane ke liye compress karke
// orbit 1.9 rakhi hai), period 27.3 din. Sirf Earth dikhate waqt dikhta
// hai; doosre planets par chhupa rehta hai. Click karo to uski detail
// right panel me aati hai.
const moonGroup = new THREE.Group();
moonGroup.visible = false;
scene.add(moonGroup);
const moonMesh = new THREE.Mesh(
  new THREE.SphereGeometry(0.27, 48, 48), moonMat
);
moonMesh.userData.moon = REAL_MOONS.Earth[0];
moonGroup.add(moonMesh);
{
  const pts = [];
  for (let k = 0; k <= 128; k++) {
    const t = (k / 128) * Math.PI * 2;
    pts.push(new THREE.Vector3(Math.cos(t) * 1.9, 0, Math.sin(t) * 1.9));
  }
  moonGroup.add(new THREE.Line(
    new THREE.BufferGeometry().setFromPoints(pts),
    new THREE.LineBasicMaterial({ color: 0x777788, transparent: true, opacity: 0.5 })));
}
let moonAngle = 0;

function val(v, suffix) {
  if (v === '' || v === null || v === undefined) return '—';
  return String(v) + (suffix || '');
}

function fillStarBlock(p) {
  document.getElementById('sname').textContent = '⭐ ' + (p.hostname || 'Unknown star');
  document.getElementById('sname').style.display = ''; // v3.11: planet click par sub-heading wapas dikhao (star click par chhupaya tha)
  document.getElementById('sstype').textContent = val(p.st_spectype);
  document.getElementById('steff').textContent = val(p.st_teff, ' K');
  document.getElementById('srad').textContent = val(p.st_rad, ' R_sun');
  document.getElementById('smass').textContent = val(p.st_mass, ' M_sun');
  document.getElementById('slum').textContent =
    (p.st_lum === '' || p.st_lum === null) ? '—'
    : '10^' + p.st_lum + ' L_sun';
  // v3.7: poori star detail (archive fields + derived; '' -> '—').
  document.getElementById('slumlin').textContent = val(p.st_lum_lin, ' L_sun');
  document.getElementById('sage').textContent = val(p.st_age, ' Gyr');
  document.getElementById('smet').textContent = val(p.st_met, ' [Fe/H]');
  document.getElementById('sdens').textContent = val(p.st_dens, ' g/cm³');
  document.getElementById('slogg').textContent = val(p.st_logg);
  document.getElementById('srotp').textContent = val(p.st_rotp, ' days');
  document.getElementById('svsin').textContent = val(p.st_vsin, ' km/s');
  document.getElementById('svmag').textContent = val(p.st_vmag, ' mag');
  document.getElementById('skmag').textContent = val(p.st_kmag, ' mag');
  document.getElementById('sabsmag').textContent = val(p.st_absmag, ' mag');
  document.getElementById('snplan').textContent = val(p.st_nplanets, ' known');
  document.getElementById('shz').textContent = val(p.st_hz);
  document.getElementById('slife').textContent = val(p.st_life);
  document.getElementById('sdist').textContent = val(p.st_dist);
}

function setPlanetRows(show) {
  // Star dikhate waqt planet wali rows chhupao — warna "—" ki deewaar
  // ke peeche star ka data dab jata hai; planet par wapas dikhao.
  ['ptype', 'pmass', 'pradius', 'pteq', 'porbper', 'porbsmax', 'pdist',
   'pdisc', 'pmethod', 'passump'].forEach((id) => {
    const el = document.getElementById(id);
    if (el && el.parentElement) el.parentElement.style.display = show ? '' : 'none';
  });
}

function setDetailPlanetRows(show) {
  // Right detail panel ke liye wahi: star par planet rows chhupao.
  ['dtype', 'dmass', 'dradius', 'dteq', 'dorbper', 'dorbsmax', 'ddist',
   'ddisc', 'dmethod', 'dassump', 'dsat'].forEach((id) => {
    const el = document.getElementById(id);
    if (el && el.parentElement) el.parentElement.style.display = show ? '' : 'none';
  });
}

function fillInfo(p) {
  // Info panel bharo — sirf click / selection par call hota hai,
  // hover par kabhi nahi.
  setPlanetRows(true);
  document.getElementById('pname').textContent = p.name;
  document.getElementById('ptype').textContent = p.type;
  document.getElementById('pmass').textContent = val(p.mass, ' M_earth');
  document.getElementById('pradius').textContent = val(p.radius, ' R_earth');
  document.getElementById('pteq').textContent = val(p.teq, ' K');
  document.getElementById('porbper').textContent = val(p.orbper, ' days');
  document.getElementById('porbsmax').textContent = val(p.orbsmax, ' AU');
  document.getElementById('pdist').textContent =
    p.dist_text ? p.dist_text
    : (p.dist_pc === '' || p.dist_pc === null) ? '—'
    : p.dist_pc + ' pc (' + p.dist_ly + ' light-years)';
  document.getElementById('pdisc').textContent = val(p.disc_year);
  document.getElementById('pmethod').textContent = val(p.method);
  document.getElementById('passump').textContent = p.assumptions || '—';
  fillStarBlock(p);
}

function fillStarOnly(p) {
  // Sirf star par click: star ki detail, planet wali rows blank.
  document.getElementById('pname').textContent = '⭐ ' + (p.hostname || 'Unknown star');
  ['ptype', 'pmass', 'pradius', 'pteq', 'porbper', 'porbsmax', 'pdist',
   'pdisc', 'pmethod', 'passump'].forEach((id) => {
    document.getElementById(id).textContent = '—';
  });
  setPlanetRows(false); // khaali rows chhupao taaki star ka data upar dikhe
  document.getElementById('panel').scrollTop = 0;
  fillStarBlock(p);
  // v3.11: star ka naam do baar na dikhe — pname me '⭐ Sun' hai hi,
  // isliye sname sub-heading chhupao (text bhi khaali, display bhi none).
  document.getElementById('sname').textContent = '';
  document.getElementById('sname').style.display = 'none';
}

function fillDetailStarBlock(p) {
  document.getElementById('dsname').textContent = '⭐ ' + (p.hostname || 'Unknown star');
  document.getElementById('dsname').style.display = ''; // v3.11: planet click par sub-heading wapas dikhao (star click par chhupaya tha)
  document.getElementById('dsstype').textContent = val(p.st_spectype);
  document.getElementById('dsteff').textContent = val(p.st_teff, ' K');
  document.getElementById('dsrad').textContent = val(p.st_rad, ' R_sun');
  document.getElementById('dsmass').textContent = val(p.st_mass, ' M_sun');
  document.getElementById('dslum').textContent =
    (p.st_lum === '' || p.st_lum === null) ? '—'
    : '10^' + p.st_lum + ' L_sun';
  // v3.7: poori star detail (archive fields + derived; '' -> '—').
  document.getElementById('dslumlin').textContent = val(p.st_lum_lin, ' L_sun');
  document.getElementById('dsage').textContent = val(p.st_age, ' Gyr');
  document.getElementById('dsmet').textContent = val(p.st_met, ' [Fe/H]');
  document.getElementById('dsdens').textContent = val(p.st_dens, ' g/cm³');
  document.getElementById('dslogg').textContent = val(p.st_logg);
  document.getElementById('dsrotp').textContent = val(p.st_rotp, ' days');
  document.getElementById('dsvsin').textContent = val(p.st_vsin, ' km/s');
  document.getElementById('dsvmag').textContent = val(p.st_vmag, ' mag');
  document.getElementById('dskmag').textContent = val(p.st_kmag, ' mag');
  document.getElementById('dsabsmag').textContent = val(p.st_absmag, ' mag');
  document.getElementById('dsnplan').textContent = val(p.st_nplanets, ' known');
  document.getElementById('dshz').textContent = val(p.st_hz);
  document.getElementById('dslife').textContent = val(p.st_life);
  document.getElementById('dsdist').textContent = val(p.st_dist);
}

// --- v4.3 Track D: real photo section, Solar System detail panel me ---
// detailPanel ke miniScene canvas ke neeche banta hai (HTML edit nahi).
// Sirf un asteroids ke liye jinka globe procedural hai (p.photo) —
// real-map wale asteroids ka globe khud hi real photo hai.
const astPhotoBox = document.createElement('div');
astPhotoBox.id = 'astPhotoBox';
astPhotoBox.style.display = 'none';
astPhotoBox.innerHTML = '<div class="note" id="astPhotoCap">Real photo: —</div>'
  + '<img id="astPhoto" style="width:100%;border-radius:10px;display:none;background:#000" alt="Real spacecraft photo">';
document.getElementById('miniScene').parentNode.insertBefore(
  astPhotoBox, document.getElementById('miniScene').nextSibling);
function hideAstPhoto() { astPhotoBox.style.display = 'none'; }
function updateAstPhoto(p) {
  const cap = document.getElementById('astPhotoCap');
  const img = document.getElementById('astPhoto');
  if (!p.photo) { astPhotoBox.style.display = 'none'; return; }
  astPhotoBox.style.display = 'block';
  img.style.display = 'none';
  cap.textContent = 'Real photo load ho rahi hai…';
  img.onload = () => {
    img.style.display = 'block';
    cap.textContent = 'Real photo: ' + (p.photoCap || 'spacecraft image')
      + ' — upar wala globe procedural visualization hai, real photo nahi.';
  };
  img.onerror = () => {
    img.style.display = 'none';
    cap.textContent = 'Real photo load nahi hui — upar procedural visualization dikhayi gayi hai, real photo nahi.';
  };
  img.src = '/realimg/' + encodeURIComponent(p.photo);
}

function fillDetailPanel(p) {
  // Right panel: upar 3D photo, neeche poori detail. Sirf click par.
  currentDetailPlanet = p; // photo tap = isi planet ka satellite system
  setDetailPlanetRows(true);
  document.getElementById('miniScene').style.display = ''; // v4.3: asteroid detail ne chhupaya ho to wapas dikhao
  document.getElementById('dname').textContent = p.name;
  document.getElementById('dtype').textContent = p.type;
  document.getElementById('dmass').textContent = val(p.mass, ' M_earth');
  document.getElementById('dradius').textContent = val(p.radius, ' R_earth');
  document.getElementById('dteq').textContent = val(p.teq, ' K');
  document.getElementById('dorbper').textContent = val(p.orbper, ' days');
  document.getElementById('dorbsmax').textContent = val(p.orbsmax, ' AU');
  document.getElementById('ddist').textContent =
    p.dist_text ? p.dist_text
    : (p.dist_pc === '' || p.dist_pc === null) ? '—'
    : p.dist_pc + ' pc (' + p.dist_ly + ' light-years)';
  document.getElementById('ddisc').textContent = val(p.disc_year);
  document.getElementById('dmethod').textContent = val(p.method);
  document.getElementById('dassump').textContent = p.assumptions || '—';
  document.getElementById('dsat').textContent = satellitesText(p);
  fillDetailStarBlock(p);
  setMiniGlobe(p, false);
  updateAstPhoto(p); // v4.3 Track D: procedural-globe asteroids ki real photo
  document.getElementById('detailPhotoNote').textContent = 'Upar wali photo 3D hai — mouse se pakad kar ghumao, scroll se zoom karo. Photo par tap karo to us planet ka satellite system khulega (uske chaand uske around ghoomte hue).';
  document.getElementById('detailPanel').style.display = 'block';
}

function fillDetailStarOnly(p) {
  hideAstPhoto(); // v4.3 Track D: star ki detail me asteroid photo nahi
  currentDetailPlanet = null; // star ka koi satellite system nahi
  document.getElementById('miniScene').style.display = ''; // v4.3: asteroid detail ne chhupaya ho to wapas dikhao
  document.getElementById('dname').textContent = '⭐ ' + (p.hostname || 'Unknown star');
  ['dtype', 'dmass', 'dradius', 'dteq', 'dorbper', 'dorbsmax', 'ddist',
   'ddisc', 'dmethod', 'dassump'].forEach((id) => {
    document.getElementById(id).textContent = '—';
  });
  document.getElementById('dsat').textContent = '—';
  setDetailPlanetRows(false); // khaali rows chhupao taaki star ka data upar dikhe
  document.getElementById('detailPanel').scrollTop = 0;
  fillDetailStarBlock(p);
  // v3.11: star ka naam do baar na dikhe — dname me '⭐ Sun' hai hi,
  // isliye dsname sub-heading chhupao (text bhi khaali, display bhi none).
  document.getElementById('dsname').textContent = '';
  document.getElementById('dsname').style.display = 'none';
  setMiniGlobe(p, true);
  document.getElementById('detailPhotoNote').textContent = 'Upar wali photo 3D hai — mouse se pakad kar ghumao, scroll se zoom karo. Photo par tap karo to us planet ka satellite system khulega (uske chaand uske around ghoomte hue).';
  document.getElementById('detailPanel').style.display = 'block';
}

function showPlanet(i) {
  if (i === current || !PLANETS[i]) return;
  clearFocus(); // naya planet — purana focus (e.g. Earth ka Moon) khatam
  current = i;
  const p = PLANETS[i];
  document.querySelectorAll('#list button').forEach((b) => b.classList.remove('active'));
  const btn = document.querySelector('#list button[data-i="' + i + '"]');
  if (btn) btn.classList.add('active');
  fillInfo(p);
  updateStar(p);
  // Moon sirf Earth ke saath dikhta hai.
  moonGroup.visible = (p.file === '__earth__');
  // Atmosphere glow follows the planet's starlight: blue for Sun-like
  // stars, warm rust for red-dwarf worlds, per-planet colours for the
  // famous ones (WASP-12b dark red, HD 189733b deep blue, ...).
  if (p.atmo) atmo.material.color.setRGB(p.atmo[0], p.atmo[1], p.atmo[2]);
  // 4K globe texture (4096x2048). Pehli baar ~10 second lagte hain —
  // uske baad disk cache se instant. Tab tak purana globe dikhta hai.
  const texStatus = document.getElementById('texStatus');
  texStatus.style.display = 'block';
  texStatus.textContent = '4K texture load ho rahi hai… (pehli baar ~10 second)';
  loader.load('/texture4k/' + encodeURIComponent(p.file),
    (tex) => {
      tex.encoding = THREE.sRGBEncoding;
      if (globe.material.map) globe.material.map.dispose();
      globe.material.map = tex;
      globe.material.needsUpdate = true;
      errBox.style.display = 'none';
      texStatus.style.display = 'none';
    },
    undefined,
    () => {
      texStatus.style.display = 'none';
      errBox.style.display = 'block';
      errBox.textContent = 'Texture nahi bani: ' + p.name;
    });
}

function renderList(filter) {
  const list = document.getElementById('list');
  list.innerHTML = '';
  const q = (filter || '').trim().toLowerCase();
  const matches = [];
  for (let i = 0; i < PLANETS.length; i++) {
    if (!q || PLANETS[i].name.toLowerCase().includes(q)) matches.push(i);
  }
  matches.forEach((i) => {
    const b = document.createElement('button');
    b.textContent = PLANETS[i].name;
    b.dataset.i = i;
    if (i === current) b.classList.add('active');
    b.addEventListener('click', () => showPlanet(i));
    list.appendChild(b);
  });
}

// ------------------------------------------------------- Solar Systems ---
// Planet view ko chhede bina, ek alag mode: saare NASA systems + hamara
// Solar System, star beech me, planets uske around parikrama karte hue.
// Detail SIRF click par dikhti hai — hover par kuch nahi.

function planetSceneRadius(rEarth) {
  const r = parseFloat(rEarth);
  if (isNaN(r) || r <= 0) return 0.12;
  return Math.min(0.34, Math.max(0.10, 0.09 + 0.08 * Math.pow(r, 0.4)));
}

function buildSystems() {
  const byStar = {};
  PLANETS.forEach((p) => {
    if (p.file === '__earth__') return; // Sun system alag se aata hai
    const host = (p.hostname || '').trim() || 'Unknown star';
    (byStar[host] = byStar[host] || []).push(p);
  });
  SYSTEMS = Object.keys(byStar).map((host) => ({
    star: host, solar: false, planets: byStar[host],
    starData: byStar[host][0],
  }));
  SYSTEMS.sort((a, b) => b.planets.length - a.planets.length
    || a.star.localeCompare(b.star));
  SYSTEMS.unshift({ star: 'Sun', solar: true, planets: SOLAR_SYSTEM.planets,
    starData: SOLAR_SYSTEM.planets[2] }); // Earth carries the Sun's data
  renderSystemOptions('');
  renderSysList('');
}

// Planet wali list jaisi hi — saare systems ke naam apne aap neeche
// list me aate hain, search se filter hote hain, click par system khulta
// hai. Kuch type kiye bina hi poori list dikhti hai.
function renderSysList(filter) {
  const list = document.getElementById('sysList');
  list.innerHTML = '';
  const q = (filter || '').trim().toLowerCase();
  SYSTEMS.forEach((sys, idx) => {
    if (q && sys.star.toLowerCase().indexOf(q) === -1) return;
    const b = document.createElement('button');
    b.textContent = (sys.solar ? '☀️ Our Solar System (Sun)' : '⭐ ' + sys.star)
      + ' — ' + sysPlanetCountText(sys);
    b.dataset.i = idx;
    if (idx === currentSys) b.classList.add('active');
    b.addEventListener('click', () => {
      document.getElementById('systemSelect').value = String(idx);
      showSystem(idx);
    });
    list.appendChild(b);
  });
  if (!list.children.length) {
    const d = document.createElement('div');
    d.className = 'note';
    d.textContent = 'Koi system nahi mila';
    list.appendChild(d);
  }
}

function renderSystemOptions(filter) {
  const sel = document.getElementById('systemSelect');
  const q = (filter || '').trim().toLowerCase();
  sel.innerHTML = '';
  SYSTEMS.forEach((sys, idx) => {
    if (q && sys.star.toLowerCase().indexOf(q) === -1) return;
    const opt = document.createElement('option');
    opt.value = idx;
    opt.textContent = (sys.solar ? '☀️ Our Solar System (Sun)' : '⭐ ' + sys.star)
      + ' — ' + sysPlanetCountText(sys);
    sel.appendChild(opt);
  });
  if (!sel.options.length) {
    const opt = document.createElement('option');
    opt.textContent = 'Koi system nahi mila';
    sel.appendChild(opt);
  }
}

function clearSystemScene() {
  while (systemsGroup.children.length) {
    const child = systemsGroup.children[0];
    systemsGroup.remove(child);
    child.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      // moonMat shared hai (planet view ka Moon) aur moonMaterialFor
      // wale shared materials bhi — inhe dispose mat karo, warna
      // saare chaand ki texture khatam ho jayegi.
      if (o.material && o.material !== moonMat && !o.material.userData.moonShared) {
        if (o.material.map) o.material.map.dispose();
        o.material.dispose();
      }
    });
  }
  sysMeshes = [];
  sysMoons = [];
  sysStarMesh = null;
  sysStarGlow = null; // v3.8: purana glow dispose ho gaya — reference hatao
  sysStarData = null;
  // v4.3 Track B: belt groups bhi systemsGroup ke child hain (scene se
  // nikal gaye) — references hatao taaki dobara ban sakein.
  beltPoints = { main: null, kuiper: null };
  beltGroups = { main: null, kuiper: null };
}

function showSystem(idx) {
  const sys = SYSTEMS[idx];
  if (!sys) return;
  clearFocus(); // system dobara banta hai — purane meshes par focus khatam
  currentSys = idx;
  clearSystemScene();
  sysStarData = sys.starData;
  const planets = sys.planets.slice().sort((a, b) => {
    const aa = parseFloat(a.orbsmax), bb = parseFloat(b.orbsmax);
    if (isNaN(aa) && isNaN(bb)) return 0;
    if (isNaN(aa)) return 1;
    if (isNaN(bb)) return -1;
    return aa - bb;
  });
  // Orbit radii: semi-major axis (AU) log scale par, taaki Mercury se
  // Neptune tak sab dikhe. System ko bada aur khula dikhane ke liye
  // orbits ab 4.0 se 11.0 tak faili hain (pehle 2.6 se 6.8) — poora
  // system screen par bada lage, chipka hua nahi. Asal doori scale
  // par nahi hai — Neptune Mercury se ~78 guna door hota hai, wo ek
  // screen me nahi aata.
  const axes = planets.map((p) => parseFloat(p.orbsmax)).filter((a) => !isNaN(a) && a > 0);
  const aMin = axes.length ? Math.min.apply(null, axes) : 1;
  const aMax = axes.length ? Math.max.apply(null, axes) : 1;
  const logMin = Math.log10(aMin), logMax = Math.log10(aMax);
  const logSpan = (logMax - logMin) || 1;
  const periods = planets.map((p) => parseFloat(p.orbper)).filter((x) => !isNaN(x) && x > 0);
  const pMin = periods.length ? Math.min.apply(null, periods) : 1;
  // Central star — hamesha sabse bada. Size star ke asli radius se.
  const sr = parseFloat(sys.starData.st_rad);
  const starR = Math.min(1.8, Math.max(1.0, 1.3 * Math.pow(isNaN(sr) || sr <= 0 ? 1 : sr, 0.25)));
  const col = starColour(sys.starData);
  sysStarMesh = new THREE.Mesh(
    new THREE.SphereGeometry(starR, 64, 64),
    new THREE.MeshBasicMaterial({ color: new THREE.Color(col[0], col[1], col[2]) })
  );
  // v3.8: har star ki surface texture — Sun ki REAL SDO photo, baaki
  // stars ki unke type ki procedural texture (artist's impression).
  const starCls = starClass(sys.starData);
  const starTexKey = (sys.starData.hostname === 'Sun') ? '__sun__' : '__star_' + starCls + '__';
  const thisStar = sysStarMesh;
  loader.load('/texture/' + starTexKey, (tex) => {
    tex.encoding = THREE.sRGBEncoding;
    if (sysStarMesh === thisStar) {
      if (thisStar.material.map) thisStar.material.map.dispose();
      thisStar.material.map = tex;
      thisStar.material.color.setRGB(1, 1, 1); // texture ka asli rang
      sysBaseCol = [1, 1, 1];
      thisStar.material.needsUpdate = true;
    }
  });
  sysStarMesh.userData.isStar = true;
  systemsGroup.add(sysStarMesh);
  const glow = new THREE.Sprite(new THREE.SpriteMaterial({
    map: makeGlowTexture(), color: new THREE.Color(col[0], col[1], col[2]),
    transparent: true, opacity: 0.70, blending: THREE.AdditiveBlending, depthWrite: false
  }));
  glow.scale.set(starR * 3.2, starR * 3.2, 1);
  glow.raycast = function () {}; // glow sirf dikhane ke liye — star par click kabhi na roke
  systemsGroup.add(glow);
  sysStarGlow = glow; // v3.8: pulse ke liye reference rakho
  sysGlowBase = starR * 3.2;
  sysBaseCol = [col[0], col[1], col[2]]; // v3.8: texture aane tak star ka rang; texture ke baad safed
  sysProfile = starAnimProfile(sys.starData); // v3.8: is star ke type ka animation
  // Light bhi star se aaye, taaki planets ki ek taraf roshni pade.
  sun.position.set(starR * 4, starR * 2, starR * 3);
  sun.color.setRGB(col[0], col[1], col[2]);
  planets.forEach((p, i) => {
    const a = parseFloat(p.orbsmax);
    // v4.2 Track C: scaleMode 'physical' = linear AU (2.5 + 8.5*a/aMax;
    // inner planets sach me paas aur chhote dikhte hain), 'enhanced'
    // (default) = pehle wala log-compressed layout (4.0–11.0).
    const orbitR = (!isNaN(a) && a > 0)
      ? (scaleMode === 'physical'
        ? 2.5 + 8.5 * a / aMax
        : 4.0 + 7.0 * (Math.log10(a) - logMin) / logSpan)
      : (scaleMode === 'physical' ? 2.5 + 1.0 * i : 4.0 + 1.5 * i);
    // Orbit ring
    const pts = [];
    for (let k = 0; k <= 128; k++) {
      const t = (k / 128) * Math.PI * 2;
      pts.push(new THREE.Vector3(Math.cos(t) * orbitR, 0, Math.sin(t) * orbitR));
    }
    const ringGeo = new THREE.BufferGeometry().setFromPoints(pts);
    systemsGroup.add(new THREE.Line(ringGeo, new THREE.LineBasicMaterial({
      color: 0x445588, transparent: true, opacity: 0.55 })));
    // Planet — size asli radius se (compressed), texture wahi look.
    const pr = planetSceneRadius(p.radius);
    const group = new THREE.Group();
    group.userData.planet = p; // Saturn ke rings par click bhi kaam kare
    const mesh = new THREE.Mesh(
      new THREE.SphereGeometry(pr, 48, 48),
      new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 })
    );
    mesh.userData.planet = p;
    loader.load('/texture/' + encodeURIComponent(p.file), (tex) => {
      tex.encoding = THREE.sRGBEncoding;
      mesh.material.map = tex;
      mesh.material.needsUpdate = true;
    });
    group.add(mesh);
    // v4.5.6: planet click target — chhote exoplanets screen par 1-2
    // pixel ke hote hain, click miss ho jata hai. Moon jaisa invisible
    // bada gola (sirf raycast ke liye) — dikhai dene wala size same.
    const pHit = new THREE.Mesh(
      new THREE.SphereGeometry(Math.min(Math.max(pr * 1.8, 0.25), 0.6), 8, 8),
      new THREE.MeshBasicMaterial({ transparent: true, opacity: 0,
        depthWrite: false }));
    pHit.userData.planet = p;
    group.add(pHit);
    if (p.name === 'Saturn') {
      // Saturn ke rings — ~27° tilt, planet se 1.35x se 2.3x tak.
      const ring = new THREE.Mesh(
        new THREE.RingGeometry(pr * 1.35, pr * 2.3, 64),
        new THREE.MeshBasicMaterial({ color: 0xd8c49a, side: THREE.DoubleSide,
          transparent: true, opacity: 0.9 })
      );
      ring.rotation.x = -Math.PI / 2 + 0.47;
      group.add(ring);
    }
    // Asli chaand — POORI list (Brihaspati 107, Shani 275, Uranus 29,
    // Neptune 16, Mars 2, Earth 1). Sirf Solar System ke planets ke;
    // exoplanets ke koi confirmed moon nahi hai, isliye wahan kuch
    // nahi banta. Chhote chaand dots hain; bade (radius >= 150 km)
    // wale ki orbit ring bhi dikhti hai. Sab par click karne se
    // unki detail right panel me aati hai.
    const moons = REAL_MOONS[p.name] || [];
    if (moons.length) {
      const logs = moons.map((m) => Math.log10(m.dist_km || 1));
      const dMin = Math.min.apply(null, logs), dMax = Math.max.apply(null, logs);
      const dSpan = (dMax - dMin) || 1;
      moons.forEach((m) => {
        const ratio = (m.radius_km || 2) / (parseFloat(p.radius) * 6371);
        const mr = Math.max(0.02, Math.min(pr * 0.4, pr * ratio));
        const mmesh = new THREE.Mesh(
          new THREE.SphereGeometry(mr, 16, 16),
          moonMaterialFor(m.name, p.name, 1024));
        mmesh.userData.moon = m;
        // Click target (v3.3): dikhai dene wala chaand screen par
        // 1-2 pixel ka hota hai — uske around ek invisible bada
        // gola, sirf raycast ke liye. VISIBLE moon size same hai.
        const hitR = Math.max(mr * 6, 0.10);
        const hit = new THREE.Mesh(
          new THREE.SphereGeometry(hitR, 8, 8),
          new THREE.MeshBasicMaterial({ transparent: true, opacity: 0,
            depthWrite: false }));
        hit.userData.moon = m;
        mmesh.add(hit);
        const morbitR = pr * 2.0 + 3.2 * pr * (Math.log10(m.dist_km || 1) - dMin) / dSpan;
        group.add(mmesh);
        if ((m.radius_km || 0) >= 150) {
          const mpts = [];
          for (let k = 0; k <= 64; k++) {
            const t = (k / 64) * Math.PI * 2;
            mpts.push(new THREE.Vector3(Math.cos(t) * morbitR, 0, Math.sin(t) * morbitR));
          }
          group.add(new THREE.Line(
            new THREE.BufferGeometry().setFromPoints(mpts),
            new THREE.LineBasicMaterial({ color: 0x666677, transparent: true, opacity: 0.4 })));
        }
        const per = Math.abs(m.period_d || 27.3);
        sysMoons.push({ mesh: mmesh, angle: Math.random() * Math.PI * 2,
          // v3.3: tez chaand slow — koi bhi chaand 60 s se tez ek
          // parikrama nahi karta (cap 0.10 rad/s; relative speed sahi).
          speed: Math.sign(m.period_d || 1) * Math.min(0.10, 0.35 * Math.sqrt(27.3 / per)),
          orbitR: morbitR });
      });
    }
    const per = parseFloat(p.orbper);
    const speed = (!isNaN(per) && per > 0)
      ? 0.30 * Math.sqrt(pMin / per) : 0.15;
    const angle = (i / planets.length) * Math.PI * 2; // shuruaat me alag-alag jagah
    group.position.set(Math.cos(angle) * orbitR, 0, Math.sin(angle) * orbitR);
    systemsGroup.add(group);
    sysMeshes.push({ group, mesh, angle, speed, orbitR, data: p });
  });
  document.getElementById('sysInfo').textContent =
    '⭐ ' + sys.star + ' — ' + sysPlanetCountText(sys) + ' • '
    + (sys.starData.st_spectype || 'type —') + ', '
    + (sys.starData.st_teff ? sys.starData.st_teff + ' K' : 'temp —')
    + ' • Kisi planet par click karo — uski detail yahan aayegi. • '
    + scaleNoteText();
  fillStarOnly(sys.starData);
  document.querySelectorAll('#sysList button').forEach((b) => {
    b.classList.toggle('active', parseInt(b.dataset.i, 10) === idx);
  });
  updateAsteroidVisibility(); // v4.3 Track A: Sun system khula to asteroids dikhao
  // v4.3 Track B: belts SIRF hamare Solar System me — doosre systems
  // me MPCORB belts ka matlab nahi (wahan ke asteroid belts ka data
  // nahi hai). clearSystemScene ne purane belt groups hata diye hain.
  if (sys.solar) buildBelts();
  else updateBeltBtns();
}

// --- Satellite system view: detail panel ki 3D photo par tap karo to
// usi PARTICULAR planet ka apna satellite system khulta hai — beech me
// planet bada (radius 1.0, 4K texture), uske saare chaand uske around
// orbit karte hue (apni accurate textures ke saath). Jupiter par tap =
// sirf Jupiter ke chaand, Saturn par tap = sirf Saturn ke — binding
// hamesha tapped planet (satPlanet) se hoti hai, koi generic system
// nahi. Jinke chaand nahi hain, wahan saaf message. Back button
// ("← Wapas Solar System") se wapas systems view.
let satMode = false;
let satPlanet = null;    // jis planet ka system khula hai (binding)
let satMoons = [];       // {mesh, angle, speed, orbitR}
let satGroup = null;     // scene me alag group
let satPlanetMesh = null;

function clearSatView() {
  clearFocus(); // satellite view band — uske chaand par focus khatam
  if (!satGroup) return;
  satGroup.traverse((o) => {
    if (o.geometry) o.geometry.dispose();
    if (o.material && !o.material.userData.moonShared) {
      if (o.material.map) o.material.map.dispose();
      o.material.dispose();
    }
  });
  scene.remove(satGroup);
  satGroup = null;
  satMoons = [];
  satPlanet = null;
  satPlanetMesh = null;
  satMode = false;
  document.getElementById('satBackBtn').style.display = 'none';
}

function enterSatView(p) {
  if (!p) return;
  if (satMode && satPlanet === p) return; // wahi planet dobara — kuch nahi
  clearSatView();
  satMode = true;
  satPlanet = p; // BINDING: aage sab kuch isi planet ka hai
  systemsGroup.visible = false;
  if (asteroidGroup) asteroidGroup.visible = false; // v4.3 Track A: satellite view me asteroids nahi
  document.getElementById('detailPanel').style.display = 'none';
  document.getElementById('sysSearch').style.display = 'none';
  document.getElementById('systemSelect').style.display = 'none';
  document.getElementById('sysList').style.display = 'none';
  document.getElementById('orbitBtn').style.display = 'none';
  document.getElementById('scaleBtn').style.display = 'none'; // v4.2 Track C: satellite view me scale toggle ka matlab nahi
  document.getElementById('backBtn').style.display = 'none';
  document.getElementById('satBackBtn').style.display = 'block';
  satGroup = new THREE.Group();
  scene.add(satGroup);
  // Beech me planet bada (radius 1.0), 4K texture.
  satPlanetMesh = new THREE.Mesh(
    new THREE.SphereGeometry(1, 64, 64),
    new THREE.MeshStandardMaterial({ roughness: 1, metalness: 0 })
  );
  satPlanetMesh.userData.planet = p;
  loader.load('/texture4k/' + encodeURIComponent(p.file), (tex) => {
    tex.encoding = THREE.sRGBEncoding;
    satPlanetMesh.material.map = tex;
    satPlanetMesh.material.needsUpdate = true;
  });
  satGroup.add(satPlanetMesh);
  if (p.name === 'Saturn') {
    // Saturn ke rings — ~27° tilt, planet se 1.35x se 2.3x tak.
    const ring = new THREE.Mesh(
      new THREE.RingGeometry(1.35, 2.3, 64),
      new THREE.MeshBasicMaterial({ color: 0xd8c49a, side: THREE.DoubleSide,
        transparent: true, opacity: 0.9 })
    );
    ring.rotation.x = -Math.PI / 2 + 0.47;
    satGroup.add(ring);
  }
  // SIRF isi planet ke chaand — REAL_MOONS[satPlanet.name] se.
  const moons = REAL_MOONS[p.name] || [];
  if (!moons.length) {
    // v4.2 Track C: dwarf planets ke moons REAL_MOONS me nahi hain —
    // "koi moon nahi" kehna Pluto/Haumea/Eris/Makemake ke liye galat
    // hota (unke known moons satellitesText me hain). Satellite view
    // sirf 8 planets ke liye bana hai.
    const dwarfMoons = { Pluto: 5, Haumea: 2, Eris: 1, Makemake: 1, Orcus: 1, Quaoar: 1, Gonggong: 1, Salacia: 1, Varda: 1 };
    // v4.3 Track D: asteroids ke moons (Ida/Dactyl, Didymos/Dimorphos,
    // Dinkinesh/Selam) — satellite view sirf 8 planets ke liye bana hai.
    const astMoons = { Ida: 'Dactyl', Didymos: 'Dimorphos', Dinkinesh: 'Selam' };
    document.getElementById('sysInfo').textContent =
      (p.name in dwarfMoons)
        ? '🛰️ ' + p.name + ' — iske ' + dwarfMoons[p.name] + ' known moon(s) hain, par dwarf planets ka satellite view is viewer me nahi bana hai.'
        : (p.name in astMoons)
          ? '🛰️ ' + p.name + ' — iska chaand ' + astMoons[p.name] + ' hai, par asteroids ka satellite view is viewer me nahi bana hai.'
          : '🛰️ ' + p.name + ' — is planet ke koi confirmed moons nahi hain.';
  } else {
    const logs = moons.map((m) => Math.log10(m.dist_km || 1));
    const dMin = Math.min.apply(null, logs), dMax = Math.max.apply(null, logs);
    const dSpan = (dMax - dMin) || 1;
    moons.forEach((m) => {
      const ratio = (m.radius_km || 2) / (parseFloat(p.radius) * 6371);
      const mr = Math.max(0.05, Math.min(0.35, ratio));
      const mmesh = new THREE.Mesh(
        new THREE.SphereGeometry(mr, 24, 24),
        moonMaterialFor(m.name, p.name, 2048));
      mmesh.userData.moon = m;
      // Click target (v3.3): invisible bada gola, sirf raycast ke
      // liye — visible size same rehta hai (chaand chhota hi dikhta hai).
      const hitR = Math.max(mr * 5, 0.15);
      const hit = new THREE.Mesh(
        new THREE.SphereGeometry(hitR, 8, 8),
        new THREE.MeshBasicMaterial({ transparent: true, opacity: 0,
          depthWrite: false }));
      hit.userData.moon = m;
      mmesh.add(hit);
      satGroup.add(mmesh);
      const morbitR = 2.2 + 3.4 * (Math.log10(m.dist_km || 1) - dMin) / dSpan;
      if ((m.radius_km || 0) >= 150) {
        const mpts = [];
        for (let k = 0; k <= 64; k++) {
          const t = (k / 64) * Math.PI * 2;
          mpts.push(new THREE.Vector3(Math.cos(t) * morbitR, 0, Math.sin(t) * morbitR));
        }
        satGroup.add(new THREE.Line(
          new THREE.BufferGeometry().setFromPoints(mpts),
          new THREE.LineBasicMaterial({ color: 0x666677, transparent: true, opacity: 0.4 })));
      }
      const per = Math.abs(m.period_d || 27.3);
      satMoons.push({ mesh: mmesh, angle: Math.random() * Math.PI * 2,
        // v3.3: tez chaand slow — cap 0.10 rad/s (sabse tez orbit ~63 s).
        speed: Math.sign(m.period_d || 1) * Math.min(0.10, 0.35 * Math.sqrt(27.3 / per)),
        orbitR: morbitR });
    });
    document.getElementById('sysInfo').textContent =
      '🛰️ ' + p.name + ' ka satellite system — ' + moons.length
      + ' chaand • Kisi chaand par click karo — uski detail aayegi.';
  }
  camera.position.set(0, 5.5, 13.5);
  controls.maxDistance = 30;
  controls.target.set(0, 0, 0);
}

function exitSatView() {
  // Wapas systems view — wahi system, wahi planet ki detail.
  const p = satPlanet;
  clearSatView();
  systemsGroup.visible = true;
  document.getElementById('sysSearch').style.display = '';
  document.getElementById('systemSelect').style.display = '';
  document.getElementById('sysList').style.display = '';
  document.getElementById('orbitBtn').style.display = '';
  document.getElementById('scaleBtn').style.display = ''; // v4.2 Track C
  document.getElementById('backBtn').style.display = '';
  showSystem(currentSys);
  camera.position.set(0, 12, 21);
  controls.maxDistance = 40;
  controls.target.set(0, 0, 0);
  if (p) fillDetailPanel(p);
}

function enterSystemsMode() {
  clearFocus(); // naya view — purana focus khatam
  systemMode = true;
  // v4.0: cosmic modes band — unke divs/panels chhupao.
  galaxyModeOn = false; universeModeOn = false;
  document.getElementById('galaxyMode').style.display = 'none';
  document.getElementById('universeMode').style.display = 'none';
  document.getElementById('cosmicPanel').style.display = 'none';
  document.getElementById('crumbBar').style.display = 'none';
  document.getElementById('scaleBar').style.display = 'none';
  galaxyGroup.visible = false; universeGroup.visible = false;
  document.getElementById('planetMode').style.display = 'none';
  document.getElementById('systemMode').style.display = 'block';
  document.getElementById('sysBtn').style.display = 'none';
  document.getElementById('detailPanel').style.display = 'none';
  globe.visible = false;
  atmo.visible = false;
  starGroup.visible = false;
  moonGroup.visible = false;
  systemsGroup.visible = true;
  camera.position.set(0, 12, 21); // bada system (orbit 11.0 tak) frame me aaye
  controls.maxDistance = 40; // bada system dekhne ke liye door tak zoom-out
  controls.target.set(0, 0, 0);
  showSystem(parseInt(document.getElementById('systemSelect').value, 10) || 0);
  initAsteroidLayer(); // v4.3 Track A: systems view khula — asteroids (sirf Sun system me) load karo
}

function exitSystemsMode() {
  clearSatView(); // satellite view se bhi yahi button kaam kare
  systemMode = false;
  document.getElementById('planetMode').style.display = 'block';
  document.getElementById('systemMode').style.display = 'none';
  document.getElementById('sysBtn').style.display = 'block';
  systemsGroup.visible = false;
  if (asteroidGroup) asteroidGroup.visible = false; // v4.3 Track A
  globe.visible = true;
  atmo.visible = true;
  starGroup.visible = starVisible;
  document.getElementById('detailPanel').style.display = 'none';
  camera.position.set(4.2, 1.2, 13.5);
  controls.maxDistance = 18; // planet view ka purana zoom-out limit wapas
  controls.target.set(0, 0, 0);
  if (PLANETS[current]) {
    // Panel wapas current planet ki detail par (systems mode me click
    // ki hui detail yahan nahi rehni chahiye); texture dobara load
    // nahi hoti — globe wahi hai, sirf chhupa tha.
    fillInfo(PLANETS[current]);
    updateStar(PLANETS[current]);
    moonGroup.visible = (PLANETS[current].file === '__earth__');
  }
  else if (PLANETS.length) showPlanet(0);
}

// --- Cursor zoom + double-click focus (v3.4) ---
// Bug: scroll-zoom hamesha scene ke CENTER (0,0,0) ki taraf hota tha,
// kyunki OrbitControls ka target hamesha (0,0,0) rehta tha — chaand
// par mouse rakh kar scroll karo to bhi zoom beech me hi hota tha.
// Is Three.js version me `zoomToCursor` hai hi nahi (vendored
// OrbitControls.js me 0 baar), isliye cursor-zoom haath se bana hai:
// window-level capture wheel handler OrbitControls ke apne wheel
// handler se PEHLE chalta hai (stopPropagation se uska handler
// kabhi nahi chalta) aur zoom khud karta hai — wahi 0.95^zoomSpeed
// factor jo OrbitControls use karta hai.
let focusObj = null;    // SIRF dblclick se lock hua object — har frame target uske peeche chalta hai (scroll kabhi lock nahi karta)
let savedAutoRotate = true; // focus lock par camera spin rokte hain — clear par ye wapas milta hai
let _zoomPausing = false, _zoomResumeT = null; // v4.5: scroll ke dauraan autoRotate pause
const _focusTmp = new THREE.Vector3();
const _diskTmp = new THREE.Vector3(); // v4.4 disk-fade ke liye

function clearFocus() {
  // Focus khatam — target wapas center (0,0,0), minDistance normal,
  // camera spin (autoRotate) wapas. View-enter functions khud target
  // set karte hain; yahan sirf focus state reset hota hai.
  focusObj = null;
  controls.minDistance = 1.7;
  controls.autoRotate = savedAutoRotate && !camPaused; // v4.4.1: pause ho to band hi rahe
}

// Hit object se focus karne layak object nikalo: chaand / planet /
// star / globe. Hit sphere (v3.3) chaand mesh ka child hai — walk-up
// se hamesha asli chaand mesh milta hai (hit sphere nahi). Planet
// group (rings samet) ka focus uska group hota hai. Orbit rings
// (Line) ka koi userData nahi — wo ignore hote hain (null).
function focusObjectFor(o) {
  let moon = null, planet = null, star = null;
  let cur = o;
  while (cur) {
    if (cur.userData && cur.userData.cosmic) return { obj: cur, isMoon: false };
    if (cur.userData && cur.userData.moon) moon = cur;
    if (cur.userData && cur.userData.planet) planet = cur;
    if (cur.userData && cur.userData.isStar) star = cur;
    if (cur === globe || cur === atmo) return { obj: globe, isMoon: false };
    if (cur === starGroup) return { obj: starGroup, isMoon: false };
    cur = cur.parent;
  }
  if (moon) return { obj: moon, isMoon: true };
  if (planet) return { obj: planet, isMoon: false };
  if (star) return { obj: star, isMoon: false };
  return null;
}

// Mouse ke neeche kya hai — pehla hit jis par focus ho sake, uska
// point. Kuch na lage to focusObj null — khaali jagah par scroll ya
// dblclick target ko chhedega hi nahi (v3.5: plane-fallback hata
// diya — wahi view ko idhar-udhar ghuma raha tha).
function pickZoomPoint() {
  let hits;
  if (galaxyModeOn) hits = raycaster.intersectObjects(galaxyGroup.children, true);
  else if (universeModeOn) hits = raycaster.intersectObjects(universeGroup.children, true);
  else if (satMode) hits = raycaster.intersectObjects(satGroup.children, true);
  else if (systemMode) hits = raycaster.intersectObjects(systemsGroup.children, true);
  else hits = raycaster.intersectObjects([globe, starGroup, moonGroup], true);
  for (const hit of hits) {
    const f = focusObjectFor(hit.object);
    if (f) return { point: hit.point.clone(), focusObj: f.obj, isMoon: f.isMoon };
  }
  return { point: null, focusObj: null, isMoon: false };
}

// Scroll-zoom (v3.5 — stable): focus lock SIRF double-click se
// hota hai, scroll se kabhi nahi. Scroll sirf ek kaam karta hai:
//   - focus locked hai to: dobara pick NAHI — sirf current target
//     ki taraf dolly (locked chaand hi follow hota rehta hai).
//   - focus nahi hai aur mouse kisi object (chaand/planet/star) par
//     hai to: target ek baar us point ki taraf shift, phir dolly.
//   - khaali jagah par hai to: Galaxy/Universe Map aur Solar Systems
//     me cursor-point ki taraf free zoom (v4.4/v4.5.5); planet view me
//     target hilta HI NAHI — sirf current target ki taraf dolly (v3.5 stable).
// Har scroll ke baad target bilkul ruk jata hai — animate() me koi
// targetGoal lerp nahi hai, isliye view kabhi idhar-udhar nahi hilta.
// Window capture listener — canvas ke apne wheel handler se pehle
// chalta hai; stopPropagation se OrbitControls ka wheel kabhi nahi
// chalta, zoom poora hum karte hain (wahi factor, wahi limits).
window.addEventListener('wheel', (e) => {
  if (e.target !== renderer.domElement) return; // mini globe / panel apna zoom khud sambhalte hain
  if (!controls.enabled || !controls.enableZoom) return;
  e.preventDefault();
  e.stopPropagation();
  // v4.4.2: zoom factor PEHLE nikalo — target shift usi ke proportion
  // me hoga (neeche), fixed jump nahi.
  // v4.5: wheel delta normalize — mouse notch (~120) = 1 step; trackpad
  // ke chhote deltas = chhota step (warna ek swipe me 30x zoom ho jata
  // hai). deltaMode: 0 = pixels, 1 = lines, 2 = pages.
  let dy = e.deltaY;
  if (e.deltaMode === 1) dy *= 33;
  else if (e.deltaMode === 2) dy *= 800;
  const steps = Math.max(0.2, Math.min(4, Math.abs(dy) / 120));
  const zf = (dy < 0)
    ? Math.pow(0.95, controls.zoomSpeed * steps)
    : 1 / Math.pow(0.95, controls.zoomSpeed * steps);
  // Zoom-to-cursor: target cursor-point ki taraf (1 - zf) shift kare —
  // zoom-in par ~5% per notch, zoom-out par ulta (negative) — taaki
  // cursor ke neeche wali cheez screen par wahi ruki rahe. Fixed 0.35
  // (v4.4) Galaxy Map me har notch ~9 units ka jump deta tha — view
  // idhar-udhar bhaagta tha. Focus lock NAHI hota, minDistance nahi badalta.
  if (!focusObj) {
    clickPos.x = (e.clientX / window.innerWidth) * 2 - 1;
    clickPos.y = -(e.clientY / window.innerHeight) * 2 + 1;
    raycaster.setFromCamera(clickPos, camera);
    const z = pickZoomPoint();
    if (z.focusObj) {
      controls.target.lerp(z.point, 1 - zf);
    } else if (galaxyModeOn || universeModeOn || systemMode) {
      // FREE zoom (v4.4 cosmic, v4.5.5 Solar Systems) — khaali jagah
      // par bhi cursor ke neeche wale point ki taraf: ray ko target
      // se guzarte hue camera-facing plane se intersect karo, phir
      // wahi proportional shift (v4.4.2 — fixed 0.35 nahi, isliye
      // v3.5 wala drift nahi hota).
      const dir = camera.getWorldDirection(new THREE.Vector3()).negate();
      const plane = new THREE.Plane().setFromNormalAndCoplanarPoint(dir, controls.target);
      const pt = new THREE.Vector3();
      if (raycaster.ray.intersectPlane(plane, pt)) controls.target.lerp(pt, 1 - zf);
    }
    // Khaali jagah (planet/system views): target ko chhedo hi mat (v3.5 stable).
  }
  // OrbitControls jaisa hi dolly — camera-target doori ko factor se
  // badlo, min/max distance se bandha.
  const off = camera.position.clone().sub(controls.target);
  const dist = off.length();
  let len = dist * zf;
  // v4.5.3: constant-speed zoom — percentage zoom (×0.95/notch) paas
  // aate hi crawl karne lagta hai: door (76) par ek notch 3.8 units,
  // middle ke paas (5) par sirf 0.25, aur 1.7 par 0.08 — isliye middle
  // me zoom slow lagta hai. Galaxy/Universe Map (v4.5.3) aur Solar
  // Systems (v4.5.5) me minimum absolute step (0.4 units/notch,
  // gesture ke hisaab se) rakho, taaki speed constant lage. Planet
  // view me percentage zoom waisa hi.
  const minStep = (galaxyModeOn || universeModeOn || systemMode) ? 0.4 * steps : 0;
  if (zf < 1 && dist - len < minStep) len = dist - minStep;
  if (zf > 1 && len - dist < minStep) len = dist + minStep;
  // v4.5.2: zoom-through — Galaxy/Universe Map me zoom kabhi nahi rukta.
  // v4.5.5: wahi Solar Systems me bhi. minDistance (1.7) par dolly
  // clamp ho jata tha, par target shift chalta rehta tha — isliye view
  // idhar-udhar bhaagta tha. Ab clamp lagte hi camera+target dono view
  // direction me aage badhte hain (object ke aar-paar) — zoom hamesha
  // aage badhta hai. Zoom-out par bhi wahi: maxDistance par peeche
  // hat-te hain. Planet view me clamp waisa hi rehta hai (planet ke
  // andar jaana nahi hai).
  if ((galaxyModeOn || universeModeOn || systemMode) && !focusObj) {
    if (len < controls.minDistance) {
      const step = Math.max((1 - zf) * Math.max(dist, 5), minStep);
      const dir = off.clone().normalize().negate(); // camera -> target (aage)
      controls.target.addScaledVector(dir, step);
      camera.position.addScaledVector(dir, step);
      len = controls.minDistance;
    } else if (len > controls.maxDistance) {
      const step = Math.max((zf - 1) * Math.max(dist, 5), minStep);
      const dir = off.clone().normalize(); // target -> camera (peeche)
      controls.target.addScaledVector(dir, step);
      camera.position.addScaledVector(dir, step);
      len = controls.maxDistance;
    }
  }
  len = Math.min(Math.max(len, controls.minDistance), controls.maxDistance);
  off.setLength(len);
  camera.position.copy(controls.target).add(off);
  maybeCosmicDescend(e); // v4.0: universe mode me paas zoom karo to andar jao
  // v4.5: scroll karte hi camera spin (autoRotate) 1.5s ke liye ruk jata
  // hai — zoom karte time view idhar-udhar nahi ghumta. Resume tabhi
  // jab pause button off ho aur koi focus lock na ho.
  _zoomPausing = true;
  controls.autoRotate = false;
  clearTimeout(_zoomResumeT);
  _zoomResumeT = setTimeout(() => {
    _zoomPausing = false;
    if (!camPaused && !focusObj) controls.autoRotate = true;
  }, 1500);
  controls.update();
}, { capture: true, passive: false });

// Double-click = focus (EKLAUTA tareeka focus lock karne ka):
// target us object ki current position par set ho jata hai, aur
// object ghoomta rahe to bhi target har frame uske peeche chalta hai
// (animate me). Lock hote hi camera ka autoRotate RUK jata hai
// taaki view chaand par steady rahe — focus khatam hote hi wapas
// aa jata hai (clearFocus). Chaand par focus ho to minDistance
// chhota (0.08) — warna paas ja hi nahi sakte.
renderer.domElement.addEventListener('dblclick', (e) => {
  if (!controls.enabled) return;
  clickPos.x = (e.clientX / window.innerWidth) * 2 - 1;
  clickPos.y = -(e.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(clickPos, camera);
  const z = pickZoomPoint();
  if (!z.focusObj) { clearFocus(); return; } // khaali jagah — focus khatam, wapas center
  focusObj = z.focusObj;
  controls.minDistance = z.isMoon ? 0.08 : 1.7;
  savedAutoRotate = controls.autoRotate || _zoomPausing; // v4.5: zoom-pause ke dauraan lock ho to 'ghoom raha tha' yaad rakho
  controls.autoRotate = false; // lock ke dauraan camera ghumna band — view steady rahe
  focusObj.getWorldPosition(_focusTmp);
  controls.target.copy(_focusTmp);
  controls.update();
});

// Drag (ghumana/pan) = focus khatam, wapas center. Click (bina
// hilaye) focus nahi todta — sirf 6px se zyada hila to drag mana.
let _downX = 0, _downY = 0;
renderer.domElement.addEventListener('pointerdown', (e) => {
  _downX = e.clientX; _downY = e.clientY;
});
renderer.domElement.addEventListener('pointerup', (e) => {
  const dx = e.clientX - _downX, dy = e.clientY - _downY;
  if (dx * dx + dy * dy > 36) clearFocus();
});

// Click = detail. Hover par kuch nahi hota — sirf click par.
renderer.domElement.addEventListener('click', (e) => {
  clickPos.x = (e.clientX / window.innerWidth) * 2 - 1;
  clickPos.y = -(e.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(clickPos, camera);
  if (galaxyModeOn || universeModeOn) {
    // v4.0: cosmic modes — galaxy/cluster/supercluster/star par click = detail.
    // Dense views (Virgo ki 10 galaxies, MW ke 61 stars) me objects overlap
    // karte hain — pehla (sabse paas) hit galat object de sakta hai (M87 ki
    // jagah M60, Proxima ki jagah Gl 686). Isliye saare hits me se woh object
    // chuno jiska CENTRE click ke sabse paas hai (screen space) — user jis
    // object ke centre par click karta hai wahi mile.
    const grp = galaxyModeOn ? galaxyGroup : universeGroup;
    const hits = raycaster.intersectObjects(grp.children, true);
    let best = null, bestD = Infinity;
    const _cv = new THREE.Vector3();
    const seenCosmic = new Set();
    for (const hit of hits) {
      let o = hit.object;
      while (o) {
        if (o.userData && o.userData.cosmic) {
          if (!seenCosmic.has(o)) {
            seenCosmic.add(o);
            o.getWorldPosition(_cv); _cv.project(camera);
            const d = (_cv.x - clickPos.x) * (_cv.x - clickPos.x)
              + (_cv.y - clickPos.y) * (_cv.y - clickPos.y);
            if (d < bestD) { bestD = d; best = o.userData.cosmic; }
          }
          break;
        }
        o = o.parent;
      }
    }
    // v4.5 bulk points: poora cloud (22M) raycast karna freeze kar deta
    // (aur bulkPoints.raycast no-op hai, to purana intersect kuch deta
    // hi nahi tha — bulk points kabhi clickable the hi nahi). Isliye
    // decimated pick-proxy (~200k) intersect karte hain. Named objects
    // (disk/label/marker) ki priority: unka centre click ke paas ho
    // (bestD chhota) to bulk check hi nahi hota — galat galaxy nahi khulti.
    if (galaxyModeOn && bulkPickPoints && (best === null || bestD > 0.004)) {
      raycaster.params.Points.threshold = 0.5;
      const ph = raycaster.intersectObject(bulkPickPoints, false);
      raycaster.params.Points.threshold = 1;
      if (ph.length) {
        const wp = new THREE.Vector3().fromBufferAttribute(
          bulkPickPoints.geometry.attributes.position, ph[0].index);
        _cv.copy(wp).project(camera);
        const d = (_cv.x - clickPos.x) * (_cv.x - clickPos.x)
          + (_cv.y - clickPos.y) * (_cv.y - clickPos.y);
        if (d < bestD) { bestD = d; best = { kind: 'glade', id: bulkPickIds[ph[0].index], catalog: bulkCatalog }; }
      }
    }
    if (best) { selectCosmic(best.kind, best.id, false, best.catalog); return; }
    clearFocus(); // khaali jagah par click — focus khatam
    return;
  }
  if (satMode) {
    // Satellite view: sirf isi planet ke chaand / planet par click.
    const hits = raycaster.intersectObjects(satGroup.children, true);
    for (const hit of hits) {
      let o = hit.object;
      while (o) {
        if (o.userData && o.userData.moon) {
          fillMoonPanel(o.userData.moon);
          return;
        }
        if (o.userData && o.userData.planet) {
          fillDetailPanel(o.userData.planet);
          return;
        }
        o = o.parent;
      }
    }
    clearFocus(); // khaali jagah par click — focus khatam, wapas center
    return;
  }
  if (!systemMode) {
    // Planet view: sirf chaand (Earth ka Moon) par click — uski detail.
    const hits = raycaster.intersectObject(moonMesh, false);
    if (hits.length) fillMoonPanel(moonMesh.userData.moon);
    else clearFocus(); // khaali jagah par click — focus khatam, wapas center
    return;
  }
  const hits = raycaster.intersectObjects(systemsGroup.children, true);
  for (const hit of hits) {
    let o = hit.object;
    while (o) {
      if (o.userData && o.userData.moon) {
        fillMoonPanel(o.userData.moon);
        return;
      }
      if (o.userData && o.userData.planet) {
        fillInfo(o.userData.planet);
        fillDetailPanel(o.userData.planet);
        return;
      }
      if (o.userData && o.userData.isStar && sysStarData) {
        fillStarOnly(sysStarData);
        fillDetailStarOnly(sysStarData);
        return;
      }
      o = o.parent;
    }
  }
  // v4.3 Track B: belt member points — planet/moon/star par click nahi
  // laga to belt points check karo (bulk-points pattern: Points ki
  // raycast band hai, isliye threshold se alag intersect karte hain).
  // Dense main belt me click sabse paas ke point ko chunta hai.
  // MERGE NOTE: belt bins me id 0-based rec_idx hai; Track A ka detail
  // endpoint 1-based DB id leta hai, isliye +1. Detail Track A ke
  // selectAsteroid se khulti hai (ek hi fillAsteroidPanel).
  for (const key of ['main', 'kuiper']) {
    const pts = beltPoints[key];
    if (!pts || !beltGroups[key] || !beltGroups[key].visible) continue;
    // v4.5.6: pts.raycast no-op hai (main intersect ko tez rakhne
    // ke liye) — intersectObject bhi wahi no-op call karta hai,
    // isliye belt par click kabhi kaam hi nahi karta tha. Prototype
    // raycast seedha call karo, phir distance se sort karo.
    raycaster.params.Points.threshold = 0.35;
    const ph = [];
    THREE.Points.prototype.raycast.call(pts, raycaster, ph);
    ph.sort((a, b) => a.distance - b.distance);
    raycaster.params.Points.threshold = 1;
    if (ph.length) {
      const cached = beltBinCache[key];
      if (cached) selectAsteroid(cached.ids[ph[0].index] + 1, true);
      return;
    }
  }
  // v4.3 Track A: asteroid points (raycast band hai, jaise bulkPoints) —
  // planet/chaand/star par click na laga ho to hi check karo.
  if (tryAsteroidClick()) return;
  clearFocus(); // khaali jagah par click — focus khatam, wapas center
});
// v4.5.2: hover-prefetch — jis galaxy/nebula/bulk-galaxy par mouse ho
// uski real (DSS2) image pehle se load kar lo, taaki click par turant
// dikhe. Throttled raycast (150ms), sirf Galaxy/Universe Map me.
let _hoverPrefetchT = 0, _hoverPrefetchKey = '';
renderer.domElement.addEventListener('pointermove', (e) => {
  if (!galaxyModeOn && !universeModeOn) return;
  const now = performance.now();
  if (now - _hoverPrefetchT < 150) return;
  _hoverPrefetchT = now;
  clickPos.x = (e.clientX / window.innerWidth) * 2 - 1;
  clickPos.y = -(e.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(clickPos, camera);
  const grp = galaxyModeOn ? galaxyGroup : universeGroup;
  const hits = raycaster.intersectObjects(grp.children, true);
  let target = null;
  for (const hit of hits) {
    let o = hit.object;
    while (o) {
      if (o.userData && o.userData.cosmic) { target = o.userData.cosmic; break; }
      o = o.parent;
    }
    if (target) break;
  }
  // Bulk points (pick-proxy) — curated object na mila ho to.
  if (!target && galaxyModeOn && bulkPickPoints) {
    raycaster.params.Points.threshold = 0.5;
    const ph = raycaster.intersectObject(bulkPickPoints, false);
    raycaster.params.Points.threshold = 1;
    if (ph.length) target = { kind: 'glade', id: bulkPickIds[ph[0].index], catalog: bulkCatalog };
  }
  if (!target || (target.kind !== 'galaxy' && target.kind !== 'nebula' && target.kind !== 'glade')) return;
  const key = target.kind + ':' + target.id;
  if (key === _hoverPrefetchKey) return;
  _hoverPrefetchKey = key;
  prefetchRealImage(target);
});

document.getElementById('search').addEventListener('input', (e) => renderList(e.target.value));
document.getElementById('randomBtn').addEventListener('click', () => {
  showPlanet(1 + Math.floor(Math.random() * (PLANETS.length - 1)));
  renderList(document.getElementById('search').value);
});
document.getElementById('starBtn').addEventListener('click', () => {
  starVisible = !starVisible;
  starGroup.visible = starVisible;
  document.getElementById('starBtn').textContent =
    starVisible ? '⭐ Hide star' : '⭐ Show star';
});
document.getElementById('detailClose').addEventListener('click', () => {
  document.getElementById('detailPanel').style.display = 'none';
});
document.getElementById('sysBtn').addEventListener('click', enterSystemsMode);
document.getElementById('backBtn').addEventListener('click', exitSystemsMode);
document.getElementById('satBackBtn').addEventListener('click', exitSatView);
document.getElementById('orbitBtn').addEventListener('click', () => {
  orbitOn = !orbitOn;
  document.getElementById('orbitBtn').textContent =
    orbitOn ? '⏸ Pause orbit' : '▶️ Resume orbit';
});

// ============================================ v4.2 Track C — ORBIT CONTROLS
// Solar Systems view: speed slider + simulation timeline + scale toggle.
// Sirf planet/moon orbit-angle updates aur orbitBtn handler ko chhoota
// hai — star-animation code (starAnimProfile / animate() ka star block)
// ko BILKUL nahi chheda gaya.
// --- Speed: 0.1x–50x, default 1x. animate() me sysMeshes, sysMoons aur
// satMoons — teeno ki angle updates par lagta hai.
// --- Timeline: fixed epoch 2026-01-01; 1x par 10 sim-din per real
// second (display convention — Earth ki visual orbit ~43 s me ~365
// sim-din hoti, isliye ~8.5 d/s hota; 10 d/s round figure hai).
// Planet ke shuruwaati angles schematic hain (barabar baante hue),
// real ephemeris positions NAHI — timeline sirf simulation clock hai.
// --- Scale: 'enhanced' (default, pehle wala log-compressed layout)
// ya 'physical' (linear AU). Toggle showSystem() dobara chalata hai
// (angles reset ho jate hain — ye jaan-boojh kar hai, taaki orbit
// rings aur click targets hamesha orbitR se mile rahein).
let orbitSpeed = 1;
let scaleMode = 'enhanced'; // 'enhanced' | 'physical'
let simDays = 0; // epoch 2026-01-01 se beete hue simulated din
let _lastSimShown = -1;
const SIM_EPOCH_MS = Date.UTC(2026, 0, 1);
const SIM_DAYS_PER_SEC = 10; // 1x par: 10 sim-din per real second

function sysPlanetCountText(sys) {
  // Dwarf planets ko "planet" ginna galat hota — Sun ke system ke
  // liye alag ginati, baaki systems ke liye pehle jaisi.
  if (sys.solar) return '8 planets + 5 dwarf planets + 9 candidates';
  return sys.planets.length + ' planet' + (sys.planets.length > 1 ? 's' : '');
}

function scaleNoteText() {
  if (scaleMode === 'physical') {
    return 'Scale: physical (linear AU) — inner planets are tiny and close together; no distance compression.';
  }
  return 'Scale: enhanced — distances compressed so all planets fit; real distances are far larger.';
}

function updateOrbitTimeline() {
  // Har frame likhne se bacho — sirf tab jab dikhaya hua din badle.
  const shown = Math.floor(simDays * 10);
  if (shown === _lastSimShown) return;
  _lastSimShown = shown;
  const d = new Date(SIM_EPOCH_MS + simDays * 86400000);
  const el = document.getElementById('simTime');
  if (el) {
    el.textContent = 'Sim date: ' + d.toISOString().slice(0, 10)
      + ' • +' + simDays.toFixed(1) + ' din • ' + orbitSpeed.toFixed(1) + '×';
  }
}

function updateScaleBtn() {
  const b = document.getElementById('scaleBtn');
  if (!b) return;
  b.textContent = (scaleMode === 'physical')
    ? '📏 Scale: physical — linear AU (enhanced par badlo)'
    : '📏 Scale: enhanced (physical par badlo)';
}

document.getElementById('speedSlider').addEventListener('input', (e) => {
  orbitSpeed = parseFloat(e.target.value) || 1;
  document.getElementById('speedVal').textContent = orbitSpeed.toFixed(1) + '×';
  updateOrbitTimeline();
});

document.getElementById('scaleBtn').addEventListener('click', () => {
  if (satMode) return; // satellite view me scale ka matlab nahi
  scaleMode = (scaleMode === 'physical') ? 'enhanced' : 'physical';
  updateScaleBtn();
  showSystem(currentSys); // dobara banao — rings + click targets naye orbitR se milte hain; sysInfo me naya scale note aata hai
});
// v4.3 Track B: belt toggles — Solar System me group dikhao/chhupao;
// doosre system me sirf flag badalta hai (wapas Sun par lagu hoga).
document.getElementById('beltMainBtn').addEventListener('click', () => {
  beltVisible.main = !beltVisible.main;
  if (beltGroups.main) beltGroups.main.visible = beltVisible.main;
  updateBeltBtns();
});
document.getElementById('beltKuiperBtn').addEventListener('click', () => {
  beltVisible.kuiper = !beltVisible.kuiper;
  if (beltGroups.kuiper) beltGroups.kuiper.visible = beltVisible.kuiper;
  updateBeltBtns();
});
document.getElementById('systemSelect').addEventListener('change', (e) => {
  showSystem(parseInt(e.target.value, 10) || 0);
});
document.getElementById('sysSearch').addEventListener('input', (e) => {
  renderSystemOptions(e.target.value);
  renderSysList(e.target.value);
  const sel = document.getElementById('systemSelect');
  if (sel.options.length) showSystem(parseInt(sel.value, 10) || 0);
});
window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

// ================================================== v4.0 COSMIC ATLAS ===
// Galaxy Map + Universe Map — existing Planet/Solar Systems views ko
// chhede bina, do naye modes. Data: /api/cosmos (NED + NASA Archive,
// verified — kabhi invent nahi). Galaxy shapes procedural visualizations
// hain (UI me labelled); positions RA/Dec + distance se real hain.
// Click-for-details ONLY — hover par kuch nahi (standing rule).
// Star animation block (v3.11) ko is section ne chheda nahi hai.
let COSMOS = null;
let galaxyModeOn = false, universeModeOn = false;
let cosmicLevel = 0; // universe mode: 0 universe, 1 supercluster, 2 cluster/group, 3 galaxy
let cosmicPath = []; // [{kind, id, name}] — breadcrumb
let lastCosmicSel = null; // {kind, id} — detail panel me khula object
const galaxyGroup = new THREE.Group();
const universeGroup = new THREE.Group();
galaxyGroup.visible = false; universeGroup.visible = false;
scene.add(galaxyGroup); scene.add(universeGroup);
let galaxyBuilt = false;
let galaxySpin = []; // {disk, speed}
let uniSpin = [];
let galaxyTexCache = {}; // "viz|id" -> THREE.Texture (shared; dispose nahi karte)
let galaxyTexLoaded = 0; // test counter — kitni galaxy textures load hui
let cosmicMeshByKey = {}; // "kind:id" -> Object3D (fly-to target ke liye)
let flyState = null;
let GAL_BY_ID = {}, GRP_BY_ID = {}, CLU_BY_ID = {}, SC_BY_ID = {};
let lastDescendT = 0;

function cosmicNorm(s) {
  return (s || '').toLowerCase().replace(/[^a-z0-9]/g, '');
}
function findCosmic(kind, id) {
  if (kind === 'galaxy') return GAL_BY_ID[id] || null;
  if (kind === 'group') return GRP_BY_ID[id] || null;
  if (kind === 'cluster') return CLU_BY_ID[id] || null;
  if (kind === 'supercluster') return SC_BY_ID[id] || null;
  if (kind === 'nebula') return NEB_BY_ID[id] || null; // v4.2 Track B
  if (kind === 'star') {
    if (id === 'Sun') return SUN_DATA;
    return (COSMOS ? COSMOS.near_hosts.find((h) => h.host === id) : null) || null;
  }
  return null;
}
function cosmicKindLabel(kind) {
  return { galaxy: '🌌 Galaxy', group: '👥 Galaxy group', cluster: '🌐 Galaxy cluster',
    supercluster: '🪐 Supercluster', star: '⭐ Star (exoplanet host)',
    nebula: '✨ Nebula', // v4.2 Track B
    glade: '🌌 Galaxy (GLADE catalog)' }[kind] || kind;
}
// RA (deg) -> "00h 42m 44s", Dec (deg) -> "+41° 16′ 09″"
function raToHMS(ra) {
  if (ra === null || ra === undefined || isNaN(ra)) return '—';
  const h = Math.floor(ra / 15), m = Math.floor((ra / 15 - h) * 60);
  const s = (((ra / 15 - h) * 60 - m) * 60).toFixed(0);
  return h + 'h ' + String(m).padStart(2, '0') + 'm ' + String(s).padStart(2, '0') + 's';
}
function decToDMS(dec) {
  if (dec === null || dec === undefined || isNaN(dec)) return '—';
  const sign = dec < 0 ? '−' : '+';
  const a = Math.abs(dec);
  const d = Math.floor(a), m = Math.floor((a - d) * 60);
  const s = (((a - d) * 60 - m) * 60).toFixed(0);
  return sign + d + '° ' + String(m).padStart(2, '0') + '′ ' + String(s).padStart(2, '0') + '″';
}
function fmtMly(d) {
  if (d === null || d === undefined || isNaN(d)) return '—';
  if (d < 0.01) return Math.round(d * 1000000).toLocaleString('en-IN') + ' light-years';
  if (d < 1) return (d * 1000).toFixed(0) + ' thousand light-years';
  if (d < 100) return d.toFixed(2).replace(/\.?0+$/, '') + ' million light-years';
  return Math.round(d).toLocaleString('en-IN') + ' million light-years';
}
// Heliocentric 3D position: RA/Dec se direction, distance log-compressed
// (0.163 Mly -> 6 units, 4000 Mly -> 32 units). Asli doori scale par
// nahi hai — LMC se Hoag's Object tak ka range ek screen me nahi aata.
function cosmicPos(ra, dec, distMly) {
  const d = Math.max(distMly || 0.163, 0.163);
  // v4.4: scale badha — 6+26 (map radius 32) se 8+40 (radius 48), taaki
  // galaxies/groups itne paas-paas na dikhen. Sabhi layers (GLADE bulk,
  // nebulae, cosmic web, universe levels) isi function se bante hain,
  // isliye poora map ek saath spread hota hai — positions consistent rehti hain.
  const r = 8 + 40 * (Math.log10(d) - Math.log10(0.163))
    / (Math.log10(4000) - Math.log10(0.163));
  const raR = ra * Math.PI / 180, decR = dec * Math.PI / 180;
  return new THREE.Vector3(
    r * Math.cos(decR) * Math.cos(raR),
    r * Math.sin(decR),
    -r * Math.cos(decR) * Math.sin(raR));
}
// Real (linear) 3D position in Mly — sirf "nearby objects" ke liye.
function cosmicRealPos(ra, dec, distMly) {
  const raR = ra * Math.PI / 180, decR = dec * Math.PI / 180;
  const d = distMly || 0;
  return new THREE.Vector3(
    d * Math.cos(decR) * Math.cos(raR),
    d * Math.sin(decR),
    -d * Math.cos(decR) * Math.sin(raR));
}
function galaxyDiskRadius(diamKly) {
  const d = parseFloat(diamKly);
  if (isNaN(d) || d <= 0) return 1.0;
  // v4.4: disks chhote — max 2.4 se 1.75, taaki paas wali galaxies overlap na karen.
  return Math.max(0.45, Math.min(1.75,
    0.45 + 1.3 * (Math.log10(d) - Math.log10(7)) / (Math.log10(220) - Math.log10(7))));
}
function hash01(str) {
  let h = 0;
  for (let i = 0; i < str.length; i++) h = (h * 31 + str.charCodeAt(i)) >>> 0;
  return h / 4294967295;
}
function makeLabelSprite(text, scale) {
  const c = document.createElement('canvas');
  let ctx = c.getContext('2d');
  ctx.font = '600 40px sans-serif';
  const w = Math.ceil(ctx.measureText(text).width) + 24;
  c.width = w; c.height = 56;
  ctx = c.getContext('2d');
  ctx.font = '600 40px sans-serif';
  ctx.fillStyle = 'rgba(225,232,255,0.95)';
  ctx.textBaseline = 'middle';
  ctx.fillText(text, 12, 30);
  const tex = new THREE.CanvasTexture(c);
  const sp = new THREE.Sprite(new THREE.SpriteMaterial({
    map: tex, transparent: true, depthWrite: false, sizeAttenuation: false }));
  // sizeAttenuation:false — label kabhi screen nahi bharta (paas jaane
  // par bhi). v4.2.2: base CHHOTA (factor 0.032, pehle 0.05) + har frame
  // camera distance se scale (updateLabelSizes) — door se chhota,
  // zoom karo to bada. scale.y NDC me hai — perspective factor
  // f=1/tan(fov/2)≈1.73 se guna hota hai.
  sp.userData.base = scale * 0.032;
  sp.userData.aspect = w / 56;
  sp.scale.set(sp.userData.base * sp.userData.aspect, sp.userData.base, 1);
  labelSprites.push(sp);
  return sp;
}
// v4.2.2: labels zoom ke saath bade/chhote hote hain (2026-12-06).
// Har frame: label ki camera se doori se uska screen size badalta hai —
// poora Galaxy Map dekh rahe ho (doori ~46) to label chhota, kisi galaxy
// ke paas zoom karo (doori ~6) to ~3x bada. Group clear hone par label
// registry se khud nikal jata hai (parent null ho jata hai).
const labelSprites = [];
const _labelTmp = new THREE.Vector3();
function updateLabelSizes() {
  if (!labelSprites.length) return;
  for (let i = labelSprites.length - 1; i >= 0; i--) {
    const sp = labelSprites[i];
    if (!sp.parent) { labelSprites.splice(i, 1); continue; }
    sp.getWorldPosition(_labelTmp);
    const d = camera.position.distanceTo(_labelTmp);
    const f = Math.min(3.0, Math.max(0.6, 36 / d)); // v4.4: map 1.5x bada — 24 se 36
    const sc = sp.userData.base * f;
    sp.scale.set(sc * sp.userData.aspect, sc, 1);
  }
}
function galaxyTexture(viz, id, hi) {
  const key = viz + '|' + id;
  if (!hi && galaxyTexCache[key]) return galaxyTexCache[key];
  const tex = loader.load('/galaxytexture' + (hi ? '4k' : '') + '/'
    + encodeURIComponent(viz) + '/' + encodeURIComponent(id), () => {
    galaxyTexLoaded++;
  });
  tex.encoding = THREE.sRGBEncoding;
  if (!hi) galaxyTexCache[key] = tex;
  return tex;
}
function makeGalaxyDisk(g, radius, forMini) {
  const tex = galaxyTexture(g.viz, g.id, false);
  const mat = new THREE.MeshBasicMaterial({
    map: tex, transparent: true, blending: THREE.AdditiveBlending,
    depthWrite: false, side: THREE.DoubleSide });
  const disk = new THREE.Mesh(new THREE.CircleGeometry(radius, 64), mat);
  disk.userData.cosmic = { kind: 'galaxy', id: g.id };
  // Deterministic tilt (naam se) — har galaxy ka apna angle.
  disk.rotation.x = -Math.PI / 2 + (hash01(g.id + 'tx') - 0.5) * 1.1;
  disk.rotation.y = (hash01(g.id + 'ty') - 0.5) * 0.9;
  // Hit sphere (v3.3 pattern): chhoti disk par click aasani se lage.
  const hit = new THREE.Mesh(
    new THREE.SphereGeometry(Math.max(radius * 1.6, 1.2), 8, 8), // v4.5: bada hit target
    new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false }));
  hit.userData.cosmic = { kind: 'galaxy', id: g.id };
  disk.add(hit);
  return disk;
}
function makeGlowSphere(radius, colorHex, opacity) {
  const m = new THREE.Mesh(
    new THREE.SphereGeometry(radius, 32, 32),
    new THREE.MeshBasicMaterial({ color: colorHex, transparent: true,
      opacity: opacity, depthWrite: false }));
  return m;
}
function superclusterColor(id) {
  const hues = { laniakea: 0x7fb8ff, virgosc: 0x9fd8ff, shapley: 0xffb347,
    comasc: 0xff9d7a, 'perseus-pisces': 0xc09dff, herculessc: 0x8affc1,
    horologium: 0xffe27a, 'pisces-cetus': 0x7ae0d8, saraswati: 0xff8ab0 };
  return hues[id] || 0x9fd8ff;
}
function starColourFromType(spectype, teff) {
  const sp = (spectype || '').trim().toUpperCase();
  const c = sp.charAt(0);
  const t = parseFloat(teff);
  if (c === 'O') return [0.62, 0.74, 1.0];
  if (c === 'B') return [0.7, 0.8, 1.0];
  if (c === 'A') return [0.85, 0.9, 1.0];
  if (c === 'F') return [1.0, 0.95, 0.8];
  if (c === 'G') return [1.0, 0.9, 0.6];
  if (c === 'K') return [1.0, 0.7, 0.4];
  if (c === 'M') return [1.0, 0.45, 0.3];
  if (!isNaN(t)) {
    if (t > 10000) return [0.7, 0.8, 1.0];
    if (t > 7500) return [0.85, 0.9, 1.0];
    if (t > 6000) return [1.0, 0.95, 0.8];
    if (t > 5200) return [1.0, 0.9, 0.6];
    if (t > 3700) return [1.0, 0.7, 0.4];
    return [1.0, 0.45, 0.3];
  }
  return [1.0, 1.0, 1.0];
}

// --- Camera fly-to (smooth, scale-aware) ---
function flyCameraTo(pos, tgt, dur) {
  flyState = { p0: camera.position.clone(), p1: pos.clone(),
    t0: controls.target.clone(), t1: tgt.clone(),
    start: performance.now(), dur: dur || 1400,
    auto: controls.autoRotate };
  controls.autoRotate = false;
  controls.enabled = false;
}

// --- Cosmic mini-globe (detail panel ki 3D photo) ---
const cosmicMiniCanvas = document.getElementById('cosmicMini');
const cosmicMiniRenderer = new THREE.WebGLRenderer({ canvas: cosmicMiniCanvas, antialias: true });
cosmicMiniRenderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
const cosmicMiniScene = new THREE.Scene();
const cosmicMiniCamera = new THREE.PerspectiveCamera(40, 1, 0.1, 100);
cosmicMiniCamera.position.set(0, 2.4, 5.4);
const cosmicMiniControls = new THREE.OrbitControls(cosmicMiniCamera, cosmicMiniRenderer.domElement);
cosmicMiniControls.enableDamping = false;
let cosmicMiniDisk = null, cosmicMiniSphere = null, cosmicMiniStars = null;
function cosmicMiniVisible() {
  return document.getElementById('cosmicPanel').style.display === 'block'
    && document.getElementById('cosmicMini').style.display !== 'none';
}
function clearCosmicMini() {
  while (cosmicMiniScene.children.length) {
    const o = cosmicMiniScene.children[0];
    cosmicMiniScene.remove(o);
    o.traverse((x) => {
      if (x.geometry) x.geometry.dispose();
      // Material hamesha dispose karo; texture sirf tab jab shared
      // cache ki nahi hai (keepTex = galaxy texture cache).
      if (x.material) {
        if (x.material.map && !x.material.userData.keepTex) x.material.map.dispose();
        x.material.dispose();
      }
    });
  }
  cosmicMiniDisk = null; cosmicMiniSphere = null; cosmicMiniStars = null;
}
function setCosmicMini(kind, id) {
  clearCosmicMini();
  if (kind === 'glade') {
    // Generic disk — GLADE me type nahi hai, isliye koi specific shape
    // nahi; 'generic' naam se ek fixed spiral texture banti hai.
    const tex = galaxyTexture('spiral', 'generic', true);
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true,
      blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    mat.userData.keepTex = true;
    cosmicMiniDisk = new THREE.Mesh(new THREE.CircleGeometry(1.9, 64), mat);
    cosmicMiniDisk.rotation.x = -Math.PI / 2 + 0.5;
    cosmicMiniScene.add(cosmicMiniDisk);
    cosmicMiniCamera.position.set(0, 2.4, 5.4);
    cosmicMiniControls.target.set(0, 0, 0);
    return;
  }
  const obj = findCosmic(kind, id);
  if (!obj) return;
  if (kind === 'galaxy') {
    const tex = galaxyTexture(obj.viz, obj.id, true); // 4K portrait
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true,
      blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    mat.userData.keepTex = true;
    cosmicMiniDisk = new THREE.Mesh(new THREE.CircleGeometry(1.9, 64), mat);
    cosmicMiniDisk.rotation.x = -Math.PI / 2 + 0.5;
    cosmicMiniScene.add(cosmicMiniDisk);
  } else if (kind === 'cluster' || kind === 'group' || kind === 'supercluster') {
    const col = kind === 'supercluster' ? superclusterColor(id)
      : kind === 'cluster' ? 0xffb347 : 0x7fb8ff;
    cosmicMiniSphere = makeGlowSphere(1.1, col, 0.4);
    cosmicMiniScene.add(cosmicMiniSphere);
    // Andar ke member points (schematic — sirf dikhane ke liye).
    const n = kind === 'supercluster' ? 260 : 120;
    const pos = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const rr = 0.3 + Math.random() * 0.8;
      const t = Math.random() * Math.PI * 2, p = Math.acos(2 * Math.random() - 1);
      pos[i * 3] = rr * Math.sin(p) * Math.cos(t);
      pos[i * 3 + 1] = rr * Math.sin(p) * Math.sin(t) * 0.5;
      pos[i * 3 + 2] = rr * Math.cos(p);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    cosmicMiniStars = new THREE.Points(geo, new THREE.PointsMaterial({
      color: 0xffffff, size: 0.05, transparent: true, opacity: 0.9 }));
    cosmicMiniScene.add(cosmicMiniStars);
  } else if (kind === 'nebula') {
    // v4.2 Track B — procedural nebula visualization (artist's
    // impression, real photo nahi) + glow sphere. Real image alag se
    // detail panel me DSS2 section me aati hai (updateRealImage).
    const col = nebulaColorHex(obj);
    cosmicMiniSphere = makeGlowSphere(1.0, col, 0.55);
    cosmicMiniScene.add(cosmicMiniSphere);
    const tex = makeNebulaTexture(col, obj.id);
    const mat = new THREE.MeshBasicMaterial({ map: tex, transparent: true,
      blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide });
    cosmicMiniDisk = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 3.6), mat);
    cosmicMiniScene.add(cosmicMiniDisk);
    const n = 140, pos = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const rr = 0.2 + Math.random() * 1.4;
      const t = Math.random() * Math.PI * 2, p = Math.acos(2 * Math.random() - 1);
      pos[i * 3] = rr * Math.sin(p) * Math.cos(t);
      pos[i * 3 + 1] = rr * Math.sin(p) * Math.sin(t) * 0.5;
      pos[i * 3 + 2] = rr * Math.cos(p);
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    cosmicMiniStars = new THREE.Points(geo, new THREE.PointsMaterial({
      color: 0xffffff, size: 0.05, transparent: true, opacity: 0.9 }));
    cosmicMiniScene.add(cosmicMiniStars);
  } else if (kind === 'star') {
    const col = id === 'Sun' ? [1, 1, 1]
      : starColourFromType(obj.spectype || obj.st_spectype, obj.teff || obj.st_teff);
    cosmicMiniSphere = new THREE.Mesh(
      new THREE.SphereGeometry(1.0, 48, 48),
      new THREE.MeshBasicMaterial({ color: new THREE.Color(col[0], col[1], col[2]) }));
    cosmicMiniScene.add(cosmicMiniSphere);
    const texKey = id === 'Sun' ? '__sun__'
      : '__star_' + (obj.spectype || obj.st_spectype || 'G').trim().charAt(0).toUpperCase() + '__';
    loader.load('/texture/' + texKey, (tex) => {
      tex.encoding = THREE.sRGBEncoding;
      if (cosmicMiniSphere && cosmicMiniSphere.parent) {
        cosmicMiniSphere.material.map = tex;
        cosmicMiniSphere.material.color.setRGB(1, 1, 1);
        cosmicMiniSphere.material.needsUpdate = true;
      }
    });
  }
  cosmicMiniCamera.position.set(0, 2.4, 5.4);
  cosmicMiniControls.target.set(0, 0, 0);
}

// --- Nearby objects (real 3D distance se, Mly me) ---
function nearestCosmic(kind, id, n) {
  const obj = findCosmic(kind, id);
  if (!obj || obj.ra === null || obj.ra === undefined) return [];
  const pool = [];
  const p0 = cosmicRealPos(obj.ra, obj.dec, obj.dist_mly || 0);
  const add = (k, o, dOverride) => {
    if (k === kind && o.id === id) return;
    if (o.ra === null || o.ra === undefined) return;
    const p = cosmicRealPos(o.ra, o.dec, dOverride !== undefined ? dOverride : (o.dist_mly || 0));
    pool.push({ kind: k, name: o.name, d: p0.distanceTo(p) });
  };
  if (kind === 'galaxy') COSMOS.galaxies.forEach((g) => add('galaxy', g));
  if (kind === 'cluster') COSMOS.clusters.forEach((c) => add('cluster', c));
  if (kind === 'supercluster') COSMOS.superclusters.forEach((s) => add('supercluster', s));
  if (kind === 'group') COSMOS.groups.forEach((g) => add('group', g));
  pool.sort((a, b) => a.d - b.d);
  return pool.slice(0, n || 3);
}

// v4.4.1: galaxy/nebula (curated + GLADE) ke liye KEVAL real (DSS2) view —
// mini-globe (procedural 3D) load/dikhao hi mat. Baaki kinds
// (supercluster/cluster/group/star) ke liye koi real photo nahi hai,
// isliye wahan mini-globe hi dikhta hai.
function showCosmicMini(kind, id) {
  const mini = document.getElementById('cosmicMini');
  if (kind === 'galaxy' || kind === 'nebula' || kind === 'glade') {
    mini.style.display = 'none';
    clearCosmicMini();
  } else {
    mini.style.display = 'block';
    setCosmicMini(kind, id);
  }
}

// --- Detail panel (cosmic) ---
function fillCosmicPanel(kind, id) {
  const obj = findCosmic(kind, id);
  if (!obj) return;
  const set = (el, v) => { document.getElementById(el).textContent = v; };
  const dash = (v) => (v === null || v === undefined || v === '' ? '—' : v);
  let name = obj.name, type = '', ra = obj.ra, dec = obj.dec, dist = '', z = '',
    size = '', mass = '', stars = '', mag = '', members = '', parent = '',
    supercl = '', src = obj.src || 'NED + published', note = obj.note || '';
  if (kind === 'galaxy') {
    type = obj.type;
    dist = fmtMly(obj.dist_mly) + (obj.dist_note ? ' (' + obj.dist_note + ')' : '');
    z = (obj.z === null || obj.z === undefined) ? '—' : obj.z.toFixed(6);
    size = obj.diam_kly ? ('≈' + obj.diam_kly.toLocaleString('en-IN') + ' light-years across') : '—';
    mass = dash(obj.mass);
    stars = dash(obj.stars);
    mag = obj.mag ? obj.mag + ' (NED)' : '—';
    members = '—';
    parent = obj.group ? (GRP_BY_ID[obj.group] ? GRP_BY_ID[obj.group].name : obj.group)
      : obj.cluster ? (CLU_BY_ID[obj.cluster] ? CLU_BY_ID[obj.cluster].name : obj.cluster) : '—';
    supercl = SC_BY_ID[obj.supercluster] ? SC_BY_ID[obj.supercluster].name : '—';
    note = (obj.note ? obj.note + ' ' : '') + '3D shape procedural visualization hai (artist\'s impression) — real photo nahi.';
  } else if (kind === 'group') {
    type = 'Galaxy group';
    dist = fmtMly(obj.dist_mly);
    z = '—';
    size = obj.diam_mly ? ('≈' + obj.diam_mly + ' million light-years across' + (obj.diam_note === 'estimate' ? ' (estimate)' : '')) : '—';
    mass = '—'; stars = '—'; mag = '—';
    members = obj.members.length + ' galaxies: ' + obj.members.map((m) => GAL_BY_ID[m] ? GAL_BY_ID[m].name : m).join(', ');
    parent = '—';
    supercl = SC_BY_ID[obj.supercluster] ? SC_BY_ID[obj.supercluster].name : '—';
  } else if (kind === 'cluster') {
    type = 'Galaxy cluster';
    dist = fmtMly(obj.dist_mly);
    z = (obj.z === null || obj.z === undefined) ? '—' : obj.z.toFixed(6);
    size = obj.diam_mly ? ('≈' + obj.diam_mly + ' million light-years across') : '—';
    mass = '—'; stars = '—';
    mag = obj.mag ? obj.mag + ' (NED)' : '—';
    members = (obj.members ? obj.members + ' galaxies' : 'Unknown') +
      (obj.member_galaxies.length ? ' — catalog me: ' + obj.member_galaxies.map((m) => GAL_BY_ID[m] ? GAL_BY_ID[m].name : m).join(', ') : '');
    parent = '—';
    supercl = SC_BY_ID[obj.supercluster] ? SC_BY_ID[obj.supercluster].name : '—';
  } else if (kind === 'supercluster') {
    type = 'Supercluster';
    dist = fmtMly(obj.dist_mly);
    z = (obj.z === null || obj.z === undefined) ? '—' : obj.z.toFixed(6);
    size = obj.diam_mly ? ('≈' + obj.diam_mly + ' million light-years across') : '—';
    mass = '—'; stars = '—'; mag = '—';
    members = dash(obj.members) +
      (obj.member_clusters.length ? ' — catalog clusters: ' + obj.member_clusters.map((m) => CLU_BY_ID[m] ? CLU_BY_ID[m].name : m).join(', ') : ' (is Phase 1 catalog me iske clusters nahi hain)');
    parent = '—'; supercl = '— (sabse upar ka level)';
  } else if (kind === 'nebula') {
    // v4.2 Track B — nebula detail: real catalog data (RA/Dec/dist_ly
    // SIMBAD/Wikipedia se verified). 3D photo procedural visualization
    // hai — real photo nahi (note me saaf likha hai); real image alag
    // DSS2 section me aati hai (neeche updateRealImage call).
    type = obj.type;
    dist = obj.dist_ly ? ('≈' + obj.dist_ly.toLocaleString('en-IN') + ' light-years') : 'Unknown';
    z = '—';
    size = obj.ang_size ? ('≈' + obj.ang_size + ' arcmin across (aasmaan par)') : '—';
    mass = '—'; stars = '—'; mag = '—';
    members = '—';
    parent = obj.id === 'ngc2070' ? 'Large Magellanic Cloud (Milky Way ka satellite)' : 'Milky Way';
    supercl = 'Laniakea Supercluster';
    note = (obj.note ? obj.note + ' ' : '') + 'Upar wali 3D photo procedural visualization hai (artist\'s impression) — real photo nahi.';
  } else if (kind === 'star') {
    const isSun = id === 'Sun';
    name = isSun ? 'Sun' : obj.host;
    type = isSun ? (obj.st_spectype || 'G2 V') : (obj.spectype || '—');
    ra = obj.ra; dec = obj.dec;
    dist = isSun ? '0 (hamara star)' : (obj.dist_pc.toFixed(2) + ' pc (' + (obj.dist_pc * 3.26156).toFixed(1) + ' light-years)');
    z = '—';
    size = isSun ? '1.00 R_sun' : '—';
    mass = isSun ? '1.00 M_sun' : '—';
    stars = isSun ? '8 planets' : (obj.planets + ' confirmed planet' + (obj.planets > 1 ? 's' : ''));
    mag = '—';
    members = isSun ? 'Solar System' : (obj.planets + ' confirmed planets (NASA Exoplanet Archive)');
    parent = 'Milky Way';
    supercl = 'Laniakea Supercluster';
    src = isSun ? 'NASA (Sun data)' : 'NASA Exoplanet Archive (retrieved 2026-11-28)';
    note = isSun ? 'Hamara star — Solar Systems view me iska poora system hai.'
      : 'Is star ke confirmed planets NASA Exoplanet Archive se hain.';
  }
  set('cname', name);
  set('ckind', cosmicKindLabel(kind));
  set('ctype', type || '—');
  set('cra', raToHMS(ra));
  set('cdec', decToDMS(dec));
  set('cdist', dist || '—');
  set('cz', z || '—');
  set('csize', size || '—');
  set('cmass', mass || '—');
  set('cstars', stars || '—');
  set('cmag', mag || '—');
  set('cmembers', members || '—');
  set('cparent', parent || '—');
  set('csuper', supercl || '—');
  const near = nearestCosmic(kind, id, 3);
  set('cnear', near.length ? near.map((x) => x.name + ' (~' + fmtMly(x.d) + ')').join(', ') : '—');
  set('csrc', src);
  set('cnote', note || '—');
  // "Andar jao" button — sirf tab jab is object ke andar koi level hai.
  const zoomBtn = document.getElementById('cosmicZoomBtn');
  const canZoom = (kind === 'supercluster' && cosmicLevel === 0)
    || ((kind === 'cluster' || kind === 'group') && cosmicLevel === 1)
    || (kind === 'galaxy' && (universeModeOn ? cosmicLevel === 2 : true));
  zoomBtn.style.display = canZoom ? 'block' : 'none';
  zoomBtn.textContent = kind === 'galaxy' ? '🔍 Is galaxy ke andar jao' : '🔍 Andar jao (zoom in)';
  // "Ek level upar" — sirf Universe Map me, level 0 se upar.
  document.getElementById('cosmicUpBtn').style.display =
    (universeModeOn && cosmicLevel > 0) ? 'block' : 'none';
  // Host star ka system — Solar Systems view me kholo.
  const sysBtn2 = document.getElementById('cosmicSystemBtn');
  if (kind === 'star') {
    const hostName = id === 'Sun' ? 'Sun' : obj.host;
    const found = (typeof SYSTEMS !== 'undefined')
      && SYSTEMS.some((s) => s.star === hostName);
    sysBtn2.style.display = found ? 'block' : 'none';
    sysBtn2.textContent = '🪐 View ' + hostName + ' system';
  } else {
    sysBtn2.style.display = 'none';
  }
  // v4.2 Track B — real DSS image (sirf galaxy/nebula ke liye; baaki
  // kinds par box chhupa do). Procedural ko kabhi real photo nahi kaha.
  if (kind === 'galaxy' || kind === 'nebula') {
    // v4.4: DSS field object ke angular size se match — taaki galaxy
    // frame bhar dikhe, chhota blob nahi. v4.5.2: field helper se (hover
    // prefetch wahi URL banata hai, taaki click par cache hit ho).
    updateRealImage(ra, dec, realImageFieldFor(kind, obj));
  } else hideRealImage();
  showCosmicMini(kind, id);
  document.getElementById('cosmicPanel').style.display = 'block';
  document.getElementById('detailPanel').style.display = 'none';
}
// --- v4.1: GLADE bulk galaxy detail (server se, cache ke saath) ---
const GLADE_CACHE = {};
async function selectGlade(id, fly, catalog) {
  catalog = catalog || bulkCatalog || 'glade';
  lastCosmicSel = { kind: 'glade', id, catalog };
  const key = catalog + ':' + id;
  let g = GLADE_CACHE[key] || GLADE_CACHE[id];
  if (!g) {
    try {
      const r = await fetch('/api/galaxy/' + id + '?catalog=' + catalog);
      if (!r.ok) throw new Error('galaxy ' + r.status);
      g = await r.json();
      g._catalog = catalog;
      GLADE_CACHE[key] = g;
    } catch (e) {
      console.warn('GLADE galaxy detail nahi mili:', e);
      return;
    }
  }
  fillGladePanel(g);
  if (fly !== false && g.ra !== null && g.ra !== undefined) {
    const pos = cosmicPos(g.ra, g.dec, g.dist_mly ? g.dist_mly : 4000);
    const dir = camera.position.clone().sub(controls.target);
    if (dir.lengthSq() < 0.01) dir.set(0, 0.4, 1);
    dir.normalize();
    flyCameraTo(pos.clone().add(dir.multiplyScalar(6)), pos, 1400);
  }
}
function fillGladePanel(g) {
  const set = (el, v) => { document.getElementById(el).textContent = v; };
  const distTxt = (g.dist_mly !== null && g.dist_mly !== undefined)
    ? fmtMly(g.dist_mly) + ' (d_L = ' + (g.dist_mly / 3.26156).toFixed(1) + ' Mpc)'
    : 'Unknown — map edge par nominal depth par dikhayi gayi hai';
  set('cname', g.name);
  set('ckind', '🌌 Galaxy (' + (g._catalog === 'gladeplus' ? 'GLADE+' : 'GLADE') + ' catalog)');
  set('ctype', 'Galaxy — type Unknown (GLADE me morphology nahi hai)');
  set('cra', raToHMS(g.ra));
  set('cdec', decToDMS(g.dec));
  set('cdist', distTxt);
  set('cz', (g.z === null || g.z === undefined) ? '—' : g.z.toFixed(6));
  set('csize', '—');
  set('cmass', '—');
  set('cstars', '—');
  let magTxt = '—';
  if (g.b_mag !== null) {
    magTxt = g.b_mag.toFixed(2) + ' (B, GLADE)'
      + (g.b_abs !== null ? ' • abs ' + g.b_abs.toFixed(2) : '')
      + (g.j_mag !== null ? ' • J ' + g.j_mag.toFixed(2) : '')
      + (g.k_mag !== null ? ' • K ' + g.k_mag.toFixed(2) : '');
  }
  set('cmag', magTxt);
  set('cmembers', '—');
  const other = [];
  if (g.pgc) other.push('PGC ' + g.pgc);
  if (g.name_gwgc) other.push(g.name_gwgc);
  if (g.name_leda) other.push(g.name_leda);
  if (g.name_2mass) other.push(g.name_2mass);
  if (g.name_sdss) other.push(g.name_sdss);
  set('cparent', other.length ? other.join(', ') : '—');
  set('csuper', '—');
  set('cnear', '…');
  set('csrc', (g._catalog === 'gladeplus')
    ? 'GLADE+ (~22.5M galaxies) — NASA NED se derived; detail panel me type Unknown dikhta hai kyunki GLADE+ me morphology nahi hai'
    : 'GLADE v2.4 (Dálya et al.) — 2,966,448 galaxies; NASA NED se derived');
  set('cnote', 'Ye galaxy ' + (g._catalog === 'gladeplus' ? 'GLADE+' : 'GLADE') + ' catalog se hai. Iska 3D disk generic visualization hai (type unknown, isliye koi specific shape nahi) — real photo nahi. Jo values catalog me nahi hain wo "—" dikhayi gayi hain, invent nahi ki gayin.');
  document.getElementById('cosmicZoomBtn').style.display = 'none';
  document.getElementById('cosmicUpBtn').style.display = 'none';
  document.getElementById('cosmicSystemBtn').style.display = 'none';
  // v4.2 Track B — GLADE galaxy ki bhi real DSS image dikhao.
  updateRealImage(g.ra, g.dec, 30);
  showCosmicMini('glade', g.id);
  document.getElementById('cosmicPanel').style.display = 'block';
  document.getElementById('detailPanel').style.display = 'none';
  if (g.ra !== null && g.ra !== undefined && g.dec !== null && g.dec !== undefined) {
    const ra0 = g.ra - 3, ra1 = g.ra + 3;
    const dec0 = Math.max(-90, g.dec - 3), dec1 = Math.min(90, g.dec + 3);
    fetch('/api/sky_box?ra0=' + ra0 + '&ra1=' + ra1 + '&dec0=' + dec0 + '&dec1=' + dec1 + '&max=4&catalog=' + (g._catalog || 'glade'))
      .then((r) => r.json()).then((rows) => {
        const near = rows.filter((x) => x.id !== g.id).slice(0, 3);
        set('cnear', near.length ? near.map((x) => x.name).join(', ') : '—');
      }).catch(() => set('cnear', '—'));
  } else set('cnear', '—');
}
function selectCosmic(kind, id, fly, catalog) {
  if (kind === 'glade') { selectGlade(id, fly, catalog || bulkCatalog); return; }
  lastCosmicSel = { kind, id };
  fillCosmicPanel(kind, id);
  if (fly === false) return;
  const key = kind + ':' + id;
  const mesh = cosmicMeshByKey[key];
  if (mesh) {
    const target = new THREE.Vector3();
    mesh.getWorldPosition(target);
    const dir = camera.position.clone().sub(controls.target);
    if (dir.lengthSq() < 0.01) dir.set(0, 0.4, 1);
    dir.normalize();
    const dist = kind === 'galaxy' ? 8 : (kind === 'cluster' || kind === 'group') ? 16 : 34;
    flyCameraTo(target.clone().add(dir.multiplyScalar(dist)), target, 1400);
  }
}

// --- Lists + search ---
function renderGalaxyList(filter) {
  const list = document.getElementById('galaxyList');
  list.innerHTML = '';
  const q = cosmicNorm(filter);
  const gs = COSMOS.galaxies.slice().sort((a, b) => {
    if (a.id === 'mw') return -1;
    if (b.id === 'mw') return 1;
    return a.name.localeCompare(b.name);
  });
  let shown = 0;
  gs.forEach((g) => {
    if (q && !(cosmicNorm(g.name).includes(q)
      || g.aliases.some((a) => cosmicNorm(a).includes(q))
      || cosmicNorm(g.catalog).includes(q))) return;
    shown++;
    const b = document.createElement('button');
    b.textContent = '🌌 ' + g.name + ' — ' + fmtMly(g.dist_mly);
    b.addEventListener('click', () => selectCosmic('galaxy', g.id));
    list.appendChild(b);
  });
  if (!shown) {
    const d = document.createElement('div');
    d.className = 'note'; d.textContent = 'Koi galaxy nahi mili';
    list.appendChild(d);
  }
}
function renderUniverseList(filter) {
  const list = document.getElementById('universeList');
  list.innerHTML = '';
  const q = cosmicNorm(filter);
  const match = (o) => !q || cosmicNorm(o.name).includes(q)
    || (o.aliases || []).some((a) => cosmicNorm(a).includes(q));
  let shown = 0;
  const section = (title, items, kind, emoji) => {
    const hit = items.filter(match);
    if (!hit.length) return;
    const h = document.createElement('div');
    h.className = 'note'; h.style.color = '#9fd8ff'; h.style.marginTop = '6px';
    h.textContent = title;
    list.appendChild(h);
    hit.forEach((o) => {
      shown++;
      const b = document.createElement('button');
      b.textContent = emoji + ' ' + o.name;
      b.addEventListener('click', () => selectUniverseObject(kind, o.id));
      list.appendChild(b);
    });
  };
  section('Superclusters', COSMOS.superclusters, 'supercluster', '🪐');
  section('Clusters', COSMOS.clusters, 'cluster', '🌐');
  section('Groups', COSMOS.groups, 'group', '👥');
  section('Galaxies', COSMOS.galaxies, 'galaxy', '🌌');
  if (!shown) {
    const d = document.createElement('div');
    d.className = 'note'; d.textContent = 'Koi object nahi mila';
    list.appendChild(d);
  }
}
// Universe list se select — hierarchy me uski jagah par le jao.
function selectUniverseObject(kind, id) {
  if (!universeModeOn) enterUniverseMode();
  if (kind === 'supercluster') {
    jumpCosmicPath([{ kind: 'universe', id: null, name: '🌌 Universe' },
      { kind: 'supercluster', id, name: SC_BY_ID[id].name }]);
  } else if (kind === 'cluster' || kind === 'group') {
    const o = findCosmic(kind, id);
    const sc = SC_BY_ID[o.supercluster];
    jumpCosmicPath([{ kind: 'universe', id: null, name: '🌌 Universe' },
      { kind: 'supercluster', id: sc.id, name: sc.name },
      { kind, id, name: o.name }]);
  } else if (kind === 'galaxy') {
    const g = GAL_BY_ID[id];
    const path = [{ kind: 'universe', id: null, name: '🌌 Universe' }];
    const sc = SC_BY_ID[g.supercluster];
    path.push({ kind: 'supercluster', id: sc.id, name: sc.name });
    if (g.cluster) {
      const c = CLU_BY_ID[g.cluster];
      path.push({ kind: 'cluster', id: c.id, name: c.name });
    } else if (g.group) {
      const gr = GRP_BY_ID[g.group];
      path.push({ kind: 'group', id: gr.id, name: gr.name });
    }
    path.push({ kind: 'galaxy', id, name: g.name });
    jumpCosmicPath(path);
  }
  selectCosmic(kind, id);
}

// --- v4.1: GLADE bulk catalog layer (Galaxy Map) ---
// v4.2.1: default catalog GLADE+ hai (maujood ho to) — tiers 0 = 1,00,068,
// 1 = 5,00,062, 2 = 20,00,001, 3 = 80,00,020, 4 = saari 2,24,31,348.
// GLADE+ na ho to v2.4 fallback (tiers 0-3, saari 2,966,448).
// Server binary deta hai (uint32 count + Float32
// [ra,dec,dist_mly,b] + Uint32 ids) — browser me sab ek saath load
// nahi hota, tier by tier. No-distance galaxies grey points (edge
// shell, nominal depth). 1M points ki raycast har click par bhaari
// hoti, isliye bulkPoints.raycast band hai — click handler alag se
// sirf bulk points ko intersect karta hai.
// v4.2.1: bulk layer default GLADE+ hai (maujood ho to), warna GLADE v2.4.
// bulkMeta poora /api/sky_meta response rehta hai (cone search uske
// .catalogs ko padhta hai); bulkCatMeta = chune hue catalog ka meta.
let bulkPoints = null, bulkIds = null, bulkTier = -1, bulkMeta = null, bulkCatMeta = null, bulkCatalog = 'glade', bulkLoading = false;
let bulkPickPoints = null, bulkPickIds = null; // v4.5: bulk click ke liye decimated pick-proxy
async function fetchBulkMeta() {
  try {
    const r = await fetch('/api/sky_meta');
    bulkMeta = await r.json();
    const cats = (bulkMeta && bulkMeta.catalogs) || {};
    if (cats.gladeplus && cats.gladeplus.available) { bulkCatalog = 'gladeplus'; bulkCatMeta = cats.gladeplus; }
    else { bulkCatalog = 'glade'; bulkCatMeta = (cats.glade && cats.glade.available) ? cats.glade : bulkMeta; }
  } catch (e) { bulkMeta = { available: false }; bulkCatMeta = null; bulkCatalog = 'glade'; }
  return bulkMeta;
}
function bulkMaxTier() { return (bulkCatalog === 'gladeplus') ? 4 : 3; }
function bulkCatName() { return (bulkCatalog === 'gladeplus') ? 'GLADE+' : 'GLADE'; }
function bulkTierCounts() {
  const t = bulkCatMeta && bulkCatMeta.tiers;
  if (!t) return (bulkCatalog === 'gladeplus') ? [100068, 500062, 2000001, 8000020, 22431348] : [60000, 300000, 1000000, 2966448];
  const out = [];
  let sum = 0;
  // meta.json tiers dict hain {"tier0":..} — numeric index se 0 milta tha,
  // isliye counter "0 GLADE galaxies" dikhata tha (2026-12-06 fix).
  for (let i = 0; i <= bulkMaxTier(); i++) { sum += ((t["tier" + i] !== undefined ? t["tier" + i] : t[i]) || 0); out.push(sum); }
  return out;
}
async function loadBulkTier(tier) {
  if (bulkLoading || tier === bulkTier) return;
  if (!bulkMeta) await fetchBulkMeta();
  if (!bulkMeta || !bulkMeta.available) return;
  bulkLoading = true;
  const btn = document.getElementById('bulkTierBtn');
  if (btn) btn.textContent = '⏳ Galaxies load ho rahi hain (tier ' + tier + ')...';
  try {
    const r = await fetch('/api/sky?tier=' + tier + (bulkCatalog === 'gladeplus' ? '&catalog=gladeplus' : ''));
    if (!r.ok) throw new Error('sky ' + r.status);
    const buf = await r.arrayBuffer();
    const n = new DataView(buf).getUint32(0, true);
    const vals = new Float32Array(buf, 4, n * 4);
    bulkIds = new Uint32Array(buf, 4 + n * 16, n);
    const pos = new Float32Array(n * 3);
    const col = new Float32Array(n * 3);
    const v = new THREE.Vector3();
    for (let i = 0; i < n; i++) {
      const ra = vals[i * 4], dec = vals[i * 4 + 1], d = vals[i * 4 + 2], b = vals[i * 4 + 3];
      const dMly = (d > 0) ? d : 4000; // NULL distance -> edge shell (d DB me pehle se Mly me hai)
      v.copy(cosmicPos(ra, dec, dMly));
      pos[i * 3] = v.x; pos[i * 3 + 1] = v.y; pos[i * 3 + 2] = v.z;
      let rr, gg, bb;
      if (d <= 0) { rr = 0.42; gg = 0.42; bb = 0.48; } // grey — depth nominal
      else {
        const t = Math.max(0, Math.min(1, (20 - b) / 8)); // B~12 bright, B~20 faint
        rr = 0.45 + 0.55 * t; gg = 0.55 + 0.45 * t; bb = 0.9 + 0.1 * t;
      }
      col[i * 3] = rr; col[i * 3 + 1] = gg; col[i * 3 + 2] = bb;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
    if (bulkPoints) {
      galaxyGroup.remove(bulkPoints);
      bulkPoints.geometry.dispose();
      bulkPoints.material.dispose();
    }
    bulkPoints = new THREE.Points(geo, new THREE.PointsMaterial({
      size: 0.14, vertexColors: true, transparent: true, opacity: 0.9,
      sizeAttenuation: true, depthWrite: false }));
    bulkPoints.raycast = function () {}; // v4.5: recursive raycast se 22M points freeze hote — click ke liye alag pick-proxy hai
    galaxyGroup.add(bulkPoints);
    // v4.5: bulk pick-proxy — poora cloud (22M) raycast karna freeze kar
    // deta, isliye har Nth point ka chhota proxy (max ~200k). Click
    // handler sirf isi ko intersect karta hai; proxy index -> asli bulk id.
    // Proxy scene me hai (galaxyGroup me nahi) taaki recursive raycasts
    // (wheel/pickZoomPoint) use kabhi na chhuen. Opacity 0 — dikhta nahi,
    // raycast chalta hai.
    const PICK_MAX = 200000;
    const stride = Math.max(1, Math.floor(n / PICK_MAX));
    const pn = Math.ceil(n / stride);
    const ppos = new Float32Array(pn * 3);
    const pcol = new Float32Array(pn * 3);
    bulkPickIds = new Uint32Array(pn);
    for (let i = 0, j = 0; i < n; i += stride, j++) {
      ppos[j * 3] = pos[i * 3]; ppos[j * 3 + 1] = pos[i * 3 + 1]; ppos[j * 3 + 2] = pos[i * 3 + 2];
      pcol[j * 3] = col[i * 3]; pcol[j * 3 + 1] = col[i * 3 + 1]; pcol[j * 3 + 2] = col[i * 3 + 2];
      bulkPickIds[j] = bulkIds[i];
    }
    const pgeo = new THREE.BufferGeometry();
    pgeo.setAttribute('position', new THREE.BufferAttribute(ppos, 3));
    pgeo.setAttribute('color', new THREE.BufferAttribute(pcol, 3));
    if (bulkPickPoints) {
      scene.remove(bulkPickPoints);
      bulkPickPoints.geometry.dispose();
      bulkPickPoints.material.dispose();
    }
    bulkPickPoints = new THREE.Points(pgeo, new THREE.PointsMaterial({
      size: 0.14, vertexColors: true, transparent: true, opacity: 0,
      sizeAttenuation: true, depthWrite: false }));
    scene.add(bulkPickPoints);
    bulkTier = tier;
    updateBulkUI();
  } catch (e) {
    console.warn('Bulk galaxies load nahi hui:', e);
    if (btn) btn.textContent = '⚠️ Bulk galaxies load nahi hui — dobara try karo';
  } finally { bulkLoading = false; }
}
function updateBulkUI() {
  const btn = document.getElementById('bulkTierBtn');
  const info = document.getElementById('galaxyInfo');
  const counts = bulkTierCounts();
  const maxT = bulkMaxTier();
  const catName = bulkCatName();
  const names = (bulkCatalog === 'gladeplus')
    ? ['1,00,068 sabse bright', '5,00,062', '20,00,001', '80,00,020', '2,24,31,348 (saari)']
    : ['60,000 sabse bright', '3,00,000', '10,00,000', '29,66,448 (saari)'];
  if (btn) {
    if (!bulkMeta || !bulkMeta.available) {
      btn.style.display = 'none';
    } else if (bulkTier < maxT) {
      btn.style.display = 'block';
      btn.textContent = '🌌 Load more galaxies — ' + names[bulkTier + 1] + ' (tier ' + (bulkTier + 1) + ')';
    } else {
      btn.style.display = 'block';
      btn.textContent = '✅ All ' + catName + ' galaxies loaded (' + names[maxT] + ')';
    }
  }
  if (info) {
    if (!bulkMeta || !bulkMeta.available) {
      info.textContent = '🌌 46 famous galaxies — positions RA/Dec + distance se real hain (log scale). 3D shapes procedural visualizations hain. Bulk catalog (GLADE, ~3M galaxies) nahi mila — data/glade/glade.db banane ke liye terminal me: python fetch_galaxy_catalog.py';
    } else {
      info.textContent = '🌌 46 famous galaxies + ' + (bulkTier >= 0 ? counts[bulkTier].toLocaleString('en-IN') : '0') + ' ' + catName + ' galaxies (tier ' + bulkTier + ') — positions RA/Dec + distance se real hain (log scale). Grey points = distance unknown (edge par, nominal depth). 3D shapes procedural visualizations hain. Kisi galaxy/point par click karo — uski detail aayegi.';
    }
  }
  updateScaleBar();
}
async function initBulkLayer() {
  await fetchBulkMeta();
  if (bulkMeta && bulkMeta.available) loadBulkTier(0);
  else updateBulkUI();
}

// ================================================== v4.3 Track A ===
// Bulk asteroids (MPCORB) — Solar Systems view. GLADE bulk pattern
// jaisa hi: cumulative tiers (brightest-first by H), binary bins
// (uint32 count + Float32[x, y, z, H] + Uint32 ids), progressive
// "Aur asteroids dikhao" button, click par detail panel.
// FARQ: positions heliocentric ecliptic AU hain (RA/Dec nahi) aur
// epoch 2026-06-09 (JD 2461200.5, packed K2669) ka SNAPSHOT hain —
// orbits aage badhti rehti hain, isliye aaj ki exact position nahi.
// Scene position ke liye WAHI log-compression lagti hai jo showSystem()
// planets par lagata hai (neeche asteroidScenePos) — same logMin /
// logMax / aMax (Sun system ke Mercury–Eris orbsmax se), taaki asteroid
// planets ke saath same scale par baithe. Direction (angle +
// inclination) wahi rehti hai — sirf radial distance compress hoti
// hai; r Sun ke aMin se chhota ho to 2.2 se neeche nahi (star ke andar
// na ghuse), bahut door wale (r > ~68 AU) 14.0 par clamp (edge par).
// Layer sirf Sun (solar) system me dikhta hai — MPCORB Sun ke around
// ke objects ka catalog hai. State `var` hai (hoisted) taaki
// showSystem()/enterSystemsMode() ke hooks (is section se pehle
// defined) kabhi TDZ me na fasein.
var asteroidGroup = new THREE.Group();
asteroidGroup.visible = false;
scene.add(asteroidGroup);
var astPoints = null, astIds = null, astAU = null; // astAU: Float32 [x,y,z,H] x n (epoch AU)
var astTier = -1, astMeta = null, astLoading = false, astLastScale = null;
var astHidden = false, astRealPoints = null, astRealIds = null, astRealXYZ = null, astRealLoaded = false;
var astSearchToken = 0;
const AST_EPOCH = '2026-06-09';
const AST_CACHE = {};
function isSunSystem() {
  const sys = (typeof SYSTEMS !== 'undefined') ? SYSTEMS[currentSys] : null;
  return !!(sys && sys.solar);
}
function sunSystemLogRange() {
  // showSystem() ke EXACT inputs: Sun system ke planets (+ dwarf
  // planets) ke orbsmax se aMin/aMax. Na mile to Mercury–Eris constants.
  const sys = (typeof SYSTEMS !== 'undefined')
    ? SYSTEMS.find((s) => s.solar) : null;
  const axes = (sys ? sys.planets : [])
    .map((p) => parseFloat(p.orbsmax)).filter((a) => !isNaN(a) && a > 0);
  const aMin = axes.length ? Math.min.apply(null, axes) : 0.387;
  const aMax = axes.length ? Math.max.apply(null, axes) : 67.99;
  return { logMin: Math.log10(aMin), logMax: Math.log10(aMax), aMax };
}
function asteroidScenePos(x, y, z) {
  // showSystem() ka orbitR formula, EXACT — sirf `a` ki jagah is
  // asteroid ki epoch par asal heliocentric doori `r`:
  //   enhanced: 4.0 + 7.0 * (log10(r) - logMin) / (logMax - logMin)
  //   physical: 2.5 + 8.5 * r / aMax
  const r = Math.sqrt(x * x + y * y + z * z) || 1;
  const range = sunSystemLogRange();
  const logSpan = (range.logMax - range.logMin) || 1;
  let orbitR = (scaleMode === 'physical')
    ? 2.5 + 8.5 * r / range.aMax
    : 4.0 + 7.0 * (Math.log10(r) - range.logMin) / logSpan;
  orbitR = Math.max(2.2, Math.min(14.0, orbitR));
  const s = orbitR / r;
  return [x * s, y * s, z * s];
}
async function fetchAstMeta() {
  if (astMeta) return astMeta;
  try {
    const r = await fetch('/api/asteroids_meta');
    astMeta = await r.json();
  } catch (e) { astMeta = { available: false }; }
  return astMeta;
}
function astMaxTier() { return 3; }
function astTierCounts() {
  const t = astMeta && astMeta.tiers;
  if (!t) return [100000, 500000, 1000000, 1597395];
  const out = [];
  for (let i = 0; i <= astMaxTier(); i++) {
    out.push((t['tier' + i] !== undefined ? t['tier' + i] : t[i]) || 0);
  }
  return out;
}
function buildAstGeometry() {
  if (!astAU) return;
  const n = astAU.length / 4;
  const pos = new Float32Array(n * 3);
  const col = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const p = asteroidScenePos(astAU[i * 4], astAU[i * 4 + 1], astAU[i * 4 + 2]);
    pos[i * 3] = p[0]; pos[i * 3 + 1] = p[1]; pos[i * 3 + 2] = p[2];
    const H = astAU[i * 4 + 3];
    const t = Math.max(0, Math.min(1, (18 - H) / 12)); // H~6 bright, H~18 faint
    col[i * 3] = 0.45 + 0.55 * t;
    col[i * 3 + 1] = 0.48 + 0.47 * t;
    col[i * 3 + 2] = 0.62 + 0.18 * t;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  if (astPoints) {
    asteroidGroup.remove(astPoints);
    astPoints.geometry.dispose();
    astPoints.material.dispose();
  }
  astPoints = new THREE.Points(geo, new THREE.PointsMaterial({
    size: 0.09, vertexColors: true, transparent: true, opacity: 0.9,
    sizeAttenuation: true, depthWrite: false }));
  astPoints.raycast = function () {}; // click handler alag se karta hai
  asteroidGroup.add(astPoints);
  astLastScale = scaleMode;
}
// v4.3.1: 24 REAL asteroids (SBDB diameter wale) — bulk hatane par ye
// rehte hain. 9 pehle se 3D globe hain (has_globe), baaki 15 sunehre
// points. Positions bulk jaisi hi asteroidScenePos se banti hain.
function buildRealAsteroidGeometry() {
  if (!astRealXYZ) return;
  const n = astRealXYZ.length / 3;
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    const p = asteroidScenePos(astRealXYZ[i * 3], astRealXYZ[i * 3 + 1], astRealXYZ[i * 3 + 2]);
    pos[i * 3] = p[0]; pos[i * 3 + 1] = p[1]; pos[i * 3 + 2] = p[2];
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  if (astRealPoints) {
    asteroidGroup.remove(astRealPoints);
    astRealPoints.geometry.dispose();
    astRealPoints.material.dispose();
  }
  astRealPoints = new THREE.Points(geo, new THREE.PointsMaterial({
    size: 0.22, color: 0xffd27a, transparent: true, opacity: 1,
    sizeAttenuation: true, depthWrite: false }));
  astRealPoints.raycast = function () {};
  asteroidGroup.add(astRealPoints);
  astRealPoints.visible = astHidden;
  astLastScale = scaleMode;
}
async function loadRealAsteroids() {
  if (astRealLoaded) return;
  astRealLoaded = true; // ek baar hi try karo
  try {
    const r = await fetch('/api/asteroids_real');
    const rows = await r.json();
    const xyz = [], ids = [];
    for (const a of rows) {
      if (a.has_globe) continue; // ye 9 pehle se 3D globe hain
      xyz.push(a.x, a.y, a.z); ids.push(a.id);
    }
    astRealXYZ = new Float32Array(xyz);
    astRealIds = new Uint32Array(ids);
    buildRealAsteroidGeometry();
    updateAsteroidVisibility();
  } catch (e) { console.warn('Real asteroids load nahi hue:', e); }
}
function rebuildAsteroidPositions() {
  if (astAU && astPoints) buildAstGeometry();
  if (astRealXYZ && astRealPoints) buildRealAsteroidGeometry();
}
async function loadAstTier(tier) {
  if (astLoading || tier === astTier) return;
  if (!astMeta) await fetchAstMeta();
  if (!astMeta || !astMeta.available) return;
  astLoading = true;
  const btn = document.getElementById('astTierBtn');
  if (btn) btn.textContent = '⏳ Asteroids load ho rahe hain (tier ' + tier + ')...';
  try {
    const r = await fetch('/api/asteroids?tier=' + tier);
    if (!r.ok) throw new Error('asteroids ' + r.status);
    const buf = await r.arrayBuffer();
    const n = new DataView(buf).getUint32(0, true);
    astAU = new Float32Array(buf, 4, n * 4);
    astIds = new Uint32Array(buf, 4 + n * 16, n);
    buildAstGeometry();
    astTier = tier;
    updateAsteroidVisibility();
    updateAstUI();
  } catch (e) {
    console.warn('Asteroids load nahi hue:', e);
    if (btn) btn.textContent = '⚠️ Asteroids load nahi hue — dobara try karo';
  } finally { astLoading = false; }
}
function updateAstUI() {
  const btn = document.getElementById('astTierBtn');
  const info = document.getElementById('astInfo');
  const counts = astTierCounts();
  const maxT = astMaxTier();
  const inSun = !!systemMode && !satMode && isSunSystem();
  if (btn) {
    if (!inSun || !astMeta || !astMeta.available || astHidden) {
      btn.style.display = 'none';
    } else if (astTier < maxT) {
      btn.style.display = 'block';
      btn.textContent = '☄️ Load more asteroids — '
        + counts[astTier + 1].toLocaleString('en-IN') + ' (tier ' + (astTier + 1) + ')';
    } else {
      btn.style.display = 'block';
      btn.textContent = '✅ All asteroids loaded ('
        + counts[maxT].toLocaleString('en-IN') + ')';
    }
  }
  const rbtn = document.getElementById('astRemoveBtn');
  if (rbtn) {
    if (!inSun || !astMeta || !astMeta.available) {
      rbtn.style.display = 'none';
    } else {
      rbtn.style.display = 'block';
      rbtn.textContent = astHidden
        ? '☄️ Show asteroids (1.6M)'
        : '☄️ Hide asteroids (24 real only)';
    }
  }
  if (info) {
    if (!systemMode || satMode) {
      info.textContent = '';
    } else if (!isSunSystem()) {
      info.textContent = '☄️ Asteroids sirf Solar System (Sun) me dikhte hain — MPCORB catalog Sun ke around ke objects ka hai.';
    } else if (!astMeta || !astMeta.available) {
      info.textContent = '☄️ Bulk asteroid catalog (MPCORB, ~16 lakh objects) nahi mila — data/asteroids/asteroids.db banane ke liye: python build_asteroids.py';
    } else if (astHidden) {
      info.textContent = '☄️ Bulk asteroids hidden — showing only the 24 real asteroids (9 as 3D globes + 15 gold markers). These 24 have real diameters (JPL SBDB). Use "Show asteroids" to restore the full layer.';
    } else {
      info.textContent = '☄️ ' + (astTier >= 0 ? counts[astTier].toLocaleString('en-IN') : '0')
        + ' asteroids (tier ' + astTier + ', MPCORB, epoch ' + AST_EPOCH + ') — positions us din ka snapshot hain, orbits aage badhti rehti hain. Kisi point par click karo — uski detail aayegi.';
    }
  }
}
function updateAsteroidVisibility() {
  // Sirf systems view + Sun system + sat view nahi — warna chhupa do.
  // v4.3.1: astHidden ho to bulk points chhupte hain, 24 real wale dikhte hain.
  const show = !!systemMode && !satMode && isSunSystem();
  if (astPoints) astPoints.visible = !astHidden;
  if (astRealPoints) astRealPoints.visible = astHidden;
  if (asteroidGroup) asteroidGroup.visible = show && (astTier >= 0 || (astHidden && !!astRealPoints));
  if (show) {
    if (astHidden) {
      loadRealAsteroids();
      if (astRealXYZ && astRealPoints && astLastScale !== scaleMode) rebuildAsteroidPositions();
    }
    else if (astMeta && astMeta.available && astTier < 0) loadAstTier(0);
    else if (astPoints && astLastScale !== scaleMode) rebuildAsteroidPositions();
  }
  updateAstUI();
}
async function initAsteroidLayer() {
  if (!systemMode) return;
  await fetchAstMeta();
  if (astMeta && astMeta.available && isSunSystem()) loadAstTier(0);
  else updateAstUI();
}
function tryAsteroidClick() {
  // Systems-view click handler se call hota hai — planet/chaand/star
  // par click na laga ho to hi. Points ki raycast band hai, isliye
  // alag se intersect (GLADE bulk points jaisa).
  if (!systemMode || satMode || !isSunSystem() || (!astPoints && !astRealPoints)) return false;
  // v4.5.6: astPoints/astRealPoints ki raycast no-op hai — isliye
  // intersectObject hamesha [] deta tha; asteroid par click kabhi
  // kaam nahi karta tha. Prototype raycast seedha call karo.
  raycaster.params.Points.threshold = 0.35;
  if (astPoints && astPoints.visible) {
    const ph = [];
    THREE.Points.prototype.raycast.call(astPoints, raycaster, ph);
    ph.sort((a, b) => a.distance - b.distance);
    if (ph.length) {
      raycaster.params.Points.threshold = 1;
      selectAsteroid(astIds[ph[0].index], true);
      return true;
    }
  }
  if (astRealPoints && astRealPoints.visible) {
    const pr = [];
    THREE.Points.prototype.raycast.call(astRealPoints, raycaster, pr);
    pr.sort((a, b) => a.distance - b.distance);
    raycaster.params.Points.threshold = 1;
    if (pr.length) { selectAsteroid(astRealIds[pr[0].index], true); return true; }
  }
  raycaster.params.Points.threshold = 1;
  return false;
}
async function selectAsteroid(id, fly) {
  let a = AST_CACHE[id];
  if (!a) {
    try {
      const r = await fetch('/api/asteroid/' + id);
      if (!r.ok) throw new Error('asteroid ' + r.status);
      a = await r.json();
      AST_CACHE[id] = a;
    } catch (e) {
      console.warn('Asteroid detail nahi mili:', e);
      return;
    }
  }
  // Detail hamesha Sun system me dikhti hai — aur system khula ho to wapas Sun par lao.
  if (typeof SYSTEMS !== 'undefined') {
    const sunIdx = SYSTEMS.findIndex((s) => s.solar);
    if (sunIdx >= 0 && currentSys !== sunIdx) {
      const sel = document.getElementById('systemSelect');
      if (sel) sel.value = String(sunIdx);
      showSystem(sunIdx);
    }
  }
  fillAsteroidInfo(a);
  fillAsteroidPanel(a);
  if (fly !== false && a.x !== null && a.x !== undefined) {
    const p = asteroidScenePos(a.x, a.y, a.z);
    const pos = new THREE.Vector3(p[0], p[1], p[2]);
    const dir = camera.position.clone().sub(controls.target);
    if (dir.lengthSq() < 0.01) dir.set(0, 0.4, 1);
    dir.normalize();
    flyCameraTo(pos.clone().add(dir.multiplyScalar(4)), pos, 1400);
  }
}
function astDiamText(a) {
  if (a.diam_km !== null && a.diam_km !== undefined) {
    return a.diam_km.toLocaleString('en-IN') + ' km (' + (a.diam_src || 'JPL SBDB') + ' — real measurement)';
  }
  if (a.diam_est_km) {
    return '≈ ' + a.diam_est_km.toLocaleString('en-IN')
      + ' km (estimate — H=' + a.H + ' se, albedo 0.14 maana gaya)';
  }
  return '—';
}
function astPeriodText(a) {
  if (a.period_days === null || a.period_days === undefined) return '—';
  return a.period_days.toLocaleString('en-IN', { maximumFractionDigits: 0 })
    + ' days (' + (a.period_days / 365.25).toFixed(2) + ' yr)';
}
function setMiniGlobeAsteroid() {
  // Generic grey gola — kisi random asteroid ki real photo nahi hoti,
  // isliye visualization saaf label ke saath (dassump + note me).
  miniGlobeGen++;
  miniIsStar = false;
  if (miniGlow) miniGlow.visible = false;
  miniGlobe.material.emissive.setRGB(0, 0, 0);
  miniGlobe.material.emissiveIntensity = 0;
  miniGlobe.material.emissiveMap = null;
  if (miniGlobe.material.map) miniGlobe.material.map.dispose();
  miniGlobe.material.map = null;
  miniGlobe.material.color.setRGB(0.55, 0.55, 0.58);
  miniGlobe.material.needsUpdate = true;
}
function fillAsteroidPanel(a) {
  const set = (el, v) => { document.getElementById(el).textContent = v; };
  currentDetailPlanet = null; // asteroid ka koi satellite system nahi — mini tap kuch na kare
  setDetailPlanetRows(true);
  const title = '☄️ ' + (a.name ? '(' + a.designation + ') ' + a.name : a.designation);
  set('dname', title);
  const beltTxt = (a.a >= 2.2 && a.a <= 3.2) ? 'Main-belt asteroid'
    : (a.a >= 30 && a.a <= 50) ? 'Kuiper belt object' : 'Asteroid';
  set('dtype', beltTxt + ' — Minor Planet Center (MPCORB)');
  set('dmass', '—');
  set('dradius', astDiamText(a));
  set('dteq', '—');
  set('dorbper', astPeriodText(a));
  set('dorbsmax', (a.a !== null && a.a !== undefined) ? a.a.toFixed(4) + ' AU (semi-major axis)' : '—');
  set('ddist', (a.r_au !== null && a.r_au !== undefined)
    ? a.r_au.toFixed(3) + ' AU (Sun se, epoch ' + AST_EPOCH + ' par)' : '—');
  set('ddisc', (a.disc_year || '—'));
  set('dmethod', '—');
  const elTxt = ['e', 'i', 'node', 'peri', 'M'].map((k) => k + ' = ' + ((a[k] === null || a[k] === undefined) ? '—' : a[k].toFixed(2))).join(', ');
  set('dassump', 'MPCORB orbit data — positions epoch ' + AST_EPOCH
    + ' ka snapshot hain; orbits aage badhti rehti hain. Diameter '
    + ((a.diam_km !== null && a.diam_km !== undefined)
      ? 'JPL SBDB se real hai.'
      : 'H se estimate hai (albedo 0.14 maana gaya) — real measurement nahi.')
    + ' Discovery year MPCORB me nahi hai — pehli observation (arc start) '
    + (a.disc_year || '—') + ' dikhayi gayi hai. Orbit elements: ' + elTxt + '.');
  set('dsat', '—');
  fillDetailStarBlock(Object.assign({ hostname: 'Sun' }, SUN_DATA));
  setMiniGlobeAsteroid();
  document.getElementById('detailPhotoNote').textContent =
    'Upar wala grey gola generic visualization hai — is asteroid ki koi real photo nahi hai. Mouse se ghumao, scroll se zoom karo.';
  document.getElementById('detailPanel').style.display = 'block';
}
function fillAsteroidInfo(a) {
  // Left panel bhi asteroid ki detail se bharo (planet wali rows jaisi).
  setPlanetRows(true);
  const title = '☄️ ' + (a.name ? '(' + a.designation + ') ' + a.name : a.designation);
  document.getElementById('pname').textContent = title;
  document.getElementById('ptype').textContent = 'Asteroid — Minor Planet Center (MPCORB)';
  document.getElementById('pmass').textContent = '—';
  document.getElementById('pradius').textContent = astDiamText(a);
  document.getElementById('pteq').textContent = '—';
  document.getElementById('porbper').textContent = astPeriodText(a);
  document.getElementById('porbsmax').textContent =
    (a.a !== null && a.a !== undefined) ? a.a.toFixed(4) + ' AU' : '—';
  document.getElementById('pdist').textContent =
    (a.r_au !== null && a.r_au !== undefined) ? a.r_au.toFixed(3) + ' AU (Sun se, epoch par)' : '—';
  document.getElementById('pdisc').textContent = a.disc_year || '—';
  document.getElementById('pmethod').textContent = '—';
  document.getElementById('passump').textContent =
    'MPCORB — positions epoch ' + AST_EPOCH + ' ka snapshot; diameter '
    + ((a.diam_km !== null && a.diam_km !== undefined) ? 'JPL SBDB real.' : 'H-based estimate (albedo 0.14).');
  fillStarBlock(Object.assign({ hostname: 'Sun' }, SUN_DATA));
  document.getElementById('panel').scrollTop = 0;
}
document.getElementById('astTierBtn').addEventListener('click', () => {
  if (astTier < astMaxTier()) loadAstTier(astTier + 1);
});
document.getElementById('astRemoveBtn').addEventListener('click', () => {
  astHidden = !astHidden;
  if (astHidden) loadRealAsteroids();
  updateAsteroidVisibility();
});
document.getElementById('astSearch').addEventListener('input', (e) => {
  const q = e.target.value.trim();
  const list = document.getElementById('astList');
  const token = ++astSearchToken;
  if (q.length < 2) { list.innerHTML = ''; return; }
  setTimeout(async () => {
    if (token !== astSearchToken) return;
    try {
      const r = await fetch('/api/asteroid_search?q=' + encodeURIComponent(q) + '&limit=12');
      if (!r.ok) throw new Error('search ' + r.status);
      const rows = await r.json();
      if (token !== astSearchToken) return;
      list.innerHTML = '';
      rows.forEach((row) => {
        const b = document.createElement('button');
        b.textContent = '☄️ ' + (row.name ? '(' + row.designation + ') ' + row.name : row.designation)
          + ' — H ' + (row.H !== null && row.H !== undefined ? row.H : '—');
        b.addEventListener('click', () => {
          list.innerHTML = '';
          selectAsteroid(row.id, true);
        });
        list.appendChild(b);
      });
    } catch (err) { console.warn('Asteroid search nahi hui:', err); }
  }, 250);
});

// ================================================== v4.2 Track B ===
// Nebulae + schematic cosmic web + real DSS imagery (Galaxy Map).
// (1) Nebulae: /api/nebulae se 14 verified nebulae — Galaxy Map me
// clickable glowing markers (galaxies se alag rang/shape), click par
// detail panel (fillCosmicPanel 'nebula' branch). Toggle default off.
// (2) Cosmic web: /api/cosmicweb se filaments + void bubbles —
// SCHEMATIC visualization from known cluster positions, NOT measured
// filament structure (label HTML note + data me bhi hai). Toggle
// default off. (3) Real image: detail panel me DSS2 cutout
// (updateRealImage) — SDSS is VM se reachable nahi tha, isliye DSS.
// Procedural textures ko kabhi real photo nahi kaha jata.
var NEB_BY_ID = {};
let NEBULAE_DATA = null, nebulaGroup = null, nebulaBuilt = false, nebulaeVisible = false;
let COSMIC_WEB_DATA = null, webGroup = null, webBuilt = false, webVisible = false;
const NEBULA_COLORS = { emission: 0xff6b81, planetary: 0x7fe0d8,
  remnant: 0xc09dff, dark: 0xd8a05a };
function nebulaColorHex(n) {
  return NEBULA_COLORS[n.type_key] || 0xff6b81;
}
// Procedural nebula texture (canvas) — VISUALIZATION, artist's
// impression; real photo nahi. Sirf detail-panel mini scene ke liye.
function makeNebulaTexture(colorHex, seedStr) {
  const c = document.createElement('canvas');
  c.width = c.height = 256;
  const ctx = c.getContext('2d');
  const col = new THREE.Color(colorHex);
  const base = 'rgba(' + Math.round(col.r * 255) + ',' + Math.round(col.g * 255)
    + ',' + Math.round(col.b * 255) + ',';
  const rnd = (() => { let h = 0; const s = String(seedStr); for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0; return () => { h = (h * 1103515245 + 12345) >>> 0; return h / 4294967296; }; })();
  for (let i = 0; i < 26; i++) {
    const x = 128 + (rnd() - 0.5) * 170, y = 128 + (rnd() - 0.5) * 170;
    const r = 18 + rnd() * 55, a = 0.10 + rnd() * 0.22;
    const g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, base + a + ')');
    g.addColorStop(1, base + '0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 256, 256);
  }
  const core = ctx.createRadialGradient(128, 128, 0, 128, 128, 60);
  core.addColorStop(0, 'rgba(255,255,255,0.55)');
  core.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = core;
  ctx.fillRect(0, 0, 256, 256);
  for (let i = 0; i < 90; i++) {
    ctx.fillStyle = 'rgba(255,255,255,' + (0.25 + rnd() * 0.6) + ')';
    ctx.fillRect(30 + rnd() * 196, 30 + rnd() * 196, 1.4, 1.4);
  }
  return new THREE.CanvasTexture(c);
}
function updateNebulaBtn() {
  const b = document.getElementById('nebulaToggleBtn');
  if (b) b.textContent = nebulaeVisible ? '✨ Hide nebulae' : '✨ Show nebulae';
}
function updateWebBtn() {
  const b = document.getElementById('cosmicWebToggleBtn');
  if (b) b.textContent = webVisible ? '🕸️ Hide cosmic web (schematic)' : '🕸️ Show cosmic web (schematic)';
}
async function ensureNebulaLayer() {
  if (nebulaBuilt) return true;
  if (!COSMOS) return false;
  try {
    const r = await fetch('/api/nebulae');
    if (!r.ok) throw new Error('nebulae ' + r.status);
    const data = await r.json();
    NEBULAE_DATA = data.nebulae || [];
    nebulaGroup = new THREE.Group();
    nebulaGroup.visible = false;
    NEBULAE_DATA.forEach((n) => {
      NEB_BY_ID[n.id] = n;
      const pos = cosmicPos(n.ra, n.dec, n.dist_ly / 1e6);
      const col = nebulaColorHex(n);
      const glow = makeGlowSphere(0.42, col, 0.85);
      glow.position.copy(pos);
      glow.userData.cosmic = { kind: 'nebula', id: n.id };
      nebulaGroup.add(glow);
      const hit = new THREE.Mesh(
        new THREE.SphereGeometry(0.95, 8, 8),
        new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false }));
      hit.position.copy(pos);
      hit.userData.cosmic = { kind: 'nebula', id: n.id };
      nebulaGroup.add(hit);
      const label = makeLabelSprite('✨ ' + n.name, 0.8);
      label.position.copy(pos).add(new THREE.Vector3(0, 1.1, 0));
      label.userData.cosmic = { kind: 'nebula', id: n.id };
      nebulaGroup.add(label);
      cosmicMeshByKey['nebula:' + n.id] = glow;
    });
    galaxyGroup.add(nebulaGroup);
    nebulaBuilt = true;
    return true;
  } catch (e) {
    console.warn('Nebulae load nahi hui:', e);
    return false;
  }
}
async function ensureCosmicWebLayer() {
  if (webBuilt) return true;
  if (!COSMOS) return false;
  try {
    const r = await fetch('/api/cosmicweb');
    if (!r.ok) throw new Error('cosmicweb ' + r.status);
    COSMIC_WEB_DATA = await r.json();
    webGroup = new THREE.Group();
    webGroup.visible = false;
    const endPos = (e) => {
      const o = e.kind === 'supercluster' ? SC_BY_ID[e.id] : CLU_BY_ID[e.id];
      if (!o || o.ra === null || o.ra === undefined) return null;
      return cosmicPos(o.ra, o.dec, o.dist_mly);
    };
    (COSMIC_WEB_DATA.filaments || []).forEach((f) => {
      const p1 = endPos(f.a), p2 = endPos(f.b);
      if (!p1 || !p2) return;
      const geo = new THREE.BufferGeometry().setFromPoints([p1, p2]);
      const line = new THREE.Line(geo, new THREE.LineBasicMaterial({
        color: 0x4d7dd1, transparent: true, opacity: 0.45 }));
      line.raycast = function () {};
      webGroup.add(line);
    });
    (COSMIC_WEB_DATA.voids || []).forEach((v) => {
      const pos = cosmicPos(v.ra, v.dec, v.dist_mly);
      const r0 = cosmicPos(v.ra, v.dec, v.dist_mly).length();
      const r1 = cosmicPos(v.ra, v.dec, v.dist_mly + v.radius_mly).length();
      const rad = Math.max(1.5, r1 - r0);
      const sph = new THREE.Mesh(
        new THREE.SphereGeometry(rad, 32, 32),
        new THREE.MeshBasicMaterial({ color: 0x3355aa, transparent: true,
          opacity: 0.05, depthWrite: false }));
      sph.position.copy(pos);
      sph.raycast = function () {};
      webGroup.add(sph);
      const edge = new THREE.Mesh(
        new THREE.SphereGeometry(rad, 24, 24),
        new THREE.MeshBasicMaterial({ color: 0x4d7dd1, transparent: true,
          opacity: 0.10, wireframe: true, depthWrite: false }));
      edge.position.copy(pos);
      edge.raycast = function () {};
      webGroup.add(edge);
      const label = makeLabelSprite(v.name + ' (schematic)', 0.85);
      label.position.copy(pos).add(new THREE.Vector3(0, rad + 0.8, 0));
      label.raycast = function () {};
      webGroup.add(label);
    });
    galaxyGroup.add(webGroup);
    webBuilt = true;
    return true;
  } catch (e) {
    console.warn('Cosmic web load nahi hua:', e);
    return false;
  }
}
document.getElementById('nebulaToggleBtn').addEventListener('click', async () => {
  const btn = document.getElementById('nebulaToggleBtn');
  if (!COSMOS) { btn.textContent = '⏳ Catalog load ho raha hai…'; return; }
  if (!nebulaBuilt && !(await ensureNebulaLayer())) {
    btn.textContent = '⚠️ Nebulae load nahi hui — dobara try karo';
    return;
  }
  nebulaeVisible = !nebulaeVisible;
  if (nebulaGroup) nebulaGroup.visible = nebulaeVisible;
  updateNebulaBtn();
});
document.getElementById('cosmicWebToggleBtn').addEventListener('click', async () => {
  const btn = document.getElementById('cosmicWebToggleBtn');
  if (!COSMOS) { btn.textContent = '⏳ Catalog load ho raha hai…'; return; }
  if (!webBuilt && !(await ensureCosmicWebLayer())) {
    btn.textContent = '⚠️ Cosmic web load nahi hua — dobara try karo';
    return;
  }
  webVisible = !webVisible;
  if (webGroup) webGroup.visible = webVisible;
  updateWebBtn();
});
// buildGalaxyMap() cosmicMeshByKey ko reset karta hai — uske baad
// nebula entries dobara register karo (markers raycast se click hote
// hain, par fly-to lookup ke liye map chahiye).
document.getElementById('galaxyBtn').addEventListener('click', () => {
  if (nebulaBuilt && NEBULAE_DATA) {
    NEBULAE_DATA.forEach((n) => {
      if (nebulaGroup) {
        const glow = nebulaGroup.children.find((o) =>
          o.userData && o.userData.cosmic && o.userData.cosmic.id === n.id
          && o.geometry && o.geometry.type === 'SphereGeometry'
          && o.material && o.material.opacity > 0.5);
        if (glow) cosmicMeshByKey['nebula:' + n.id] = glow;
      }
    });
  }
});
// --- v4.2 Track B: real image (DSS2) section, cosmic detail panel me ---
// cosmicPanel ke cosmicMini canvas ke neeche banta hai (HTML edit nahi).
const realImgBox = document.createElement('div');
realImgBox.id = 'crealimgBox';
realImgBox.style.display = 'none';
realImgBox.innerHTML = '<div class="note" id="crealimgCap">Real image: —</div>'
  + '<img id="crealimg" style="width:100%;border-radius:10px;display:none;background:#000" alt="Real telescope image (DSS2)">';
document.getElementById('cosmicMini').parentNode.insertBefore(
  realImgBox, document.getElementById('cosmicMini').nextSibling);
function dssCutoutUrl(ra, dec, fieldArcmin) {
  return 'https://archive.stsci.edu/cgi-bin/dss_search?v=poss2ukstu_red&r='
    + ra.toFixed(4) + '&d=' + dec.toFixed(4) + '&e=J2000&h=' + fieldArcmin
    + '&w=' + fieldArcmin + '&f=gif&c=none&fov=NONE&v3=';
}
function hideRealImage() { realImgBox.style.display = 'none'; }
// v4.5.2: real-image field — click aur hover-prefetch dono ke liye ek hi
// computation, taaki prefetch wala URL click wale URL se bilkul mile
// (warna browser cache miss ho jata hai).
function realImageFieldFor(kind, obj) {
  if (kind === 'galaxy' && obj && obj.diam_kly && obj.dist_mly) {
    const angArcmin = (obj.diam_kly / (obj.dist_mly * 1000)) * 3438;
    return Math.round(Math.max(8, Math.min(60, angArcmin * 1.8)));
  }
  if (kind === 'nebula' && obj && obj.ang_size) {
    return Math.round(Math.max(30, Math.min(120, obj.ang_size * 2)));
  }
  return 30;
}
// v4.5.2: real-image prefetch — STScI ko har DSS2 image banane me ~2s
// lagte hain, isliye click ke baad wait karna padta tha. Hover karte hi
// image background me load ho jati hai; click par wahi URL browser
// cache se turant dikhta hai. URL -> Image map.
const realImgPrefetch = {};
function prefetchDss(ra, dec, field) {
  if (ra === null || ra === undefined || dec === null || dec === undefined) return;
  const url = dssCutoutUrl(ra, dec, field);
  if (realImgPrefetch[url]) return; // already prefetched / in flight
  const im = new Image();
  im.src = url;
  realImgPrefetch[url] = im;
}
function prefetchRealImage(t) {
  if (!t) return;
  if (t.kind === 'glade') {
    const catalog = t.catalog || bulkCatalog || 'glade';
    const key = catalog + ':' + t.id;
    const g = GLADE_CACHE[key] || GLADE_CACHE[t.id];
    if (g && g.ra !== null && g.ra !== undefined) { prefetchDss(g.ra, g.dec, 30); return; }
    fetch('/api/galaxy/' + t.id + '?catalog=' + catalog)
      .then(r => r.ok ? r.json() : null)
      .then(g2 => {
        if (g2 && g2.ra !== null && g2.ra !== undefined) {
          g2._catalog = catalog;
          GLADE_CACHE[key] = g2;
          prefetchDss(g2.ra, g2.dec, 30);
        }
      })
      .catch(() => {});
    return;
  }
  const obj = (t.kind === 'galaxy') ? GAL_BY_ID[t.id]
    : (t.kind === 'nebula' ? NEB_BY_ID[t.id] : null);
  if (!obj || obj.ra === null || obj.ra === undefined) return;
  prefetchDss(obj.ra, obj.dec, realImageFieldFor(t.kind, obj));
}
// SDSS SkyServer is VM se reachable nahi tha (curl rc 52, HTTP 000) —
// isliye DSS2 (STScI) hi real-image source hai; VM se M31 par test kiya:
// HTTP 200, 2,892,748 bytes GIF. Load fail ho to panel saaf likhta hai.
function updateRealImage(ra, dec, fieldArcmin) {
  const cap = document.getElementById('crealimgCap');
  const img = document.getElementById('crealimg');
  realImgBox.style.display = 'block';
  if (ra === null || ra === undefined || dec === null || dec === undefined) {
    img.style.display = 'none';
    cap.textContent = 'Real image: unavailable — is object ke liye position nahi hai.';
    return;
  }
  const url = dssCutoutUrl(ra, dec, fieldArcmin);
  img.style.display = 'none';
  cap.textContent = 'Real image load ho rahi hai… (DSS2, STScI)';
  img.onload = () => {
    img.style.display = 'block';
    cap.innerHTML = 'Real image: DSS2 red (Digitized Sky Survey, STScI), '
      + fieldArcmin + '′ field. ';
    const a = document.createElement('a');
    a.href = url; a.target = '_blank'; a.rel = 'noopener';
    a.textContent = 'STScI DSS par kholo';
    a.style.color = '#9fd8ff';
    cap.appendChild(a);
  };
  img.onerror = () => {
    img.style.display = 'none';
    cap.textContent = 'Real image load nahi hui (DSS/STScI is network se unreachable) — dobara click karke try karo.';
  };
  img.src = url;
}

// --- Galaxy Map scene ---
function buildGalaxyMap() {
  if (galaxyBuilt) return;
  galaxyBuilt = true;
  cosmicMeshByKey = {};
  galaxySpin = [];
  // Milky Way — beech me badi halki disk (hum iske andar hain) + Sun marker.
  const mw = GAL_BY_ID['mw'];
  const mwDisk = makeGalaxyDisk(mw, 4.5, false);
  mwDisk.material.opacity = 0.55;
  mwDisk.position.set(0, 0, 0);
  galaxyGroup.add(mwDisk);
  galaxySpin.push({ disk: mwDisk, speed: 0.02 });
  cosmicMeshByKey['galaxy:mw'] = mwDisk;
  const sunMark = new THREE.Mesh(
    new THREE.SphereGeometry(0.22, 24, 24),
    new THREE.MeshBasicMaterial({ color: 0xffe9a8 }));
  sunMark.userData.cosmic = { kind: 'star', id: 'Sun' };
  galaxyGroup.add(sunMark);
  cosmicMeshByKey['star:Sun'] = sunMark;
  const sunLabel = makeLabelSprite('Sun (hum yahan hain)', 0.9);
  sunLabel.position.set(0, 0.9, 0);
  sunLabel.userData.cosmic = { kind: 'star', id: 'Sun' };
  galaxyGroup.add(sunLabel);
  COSMOS.galaxies.forEach((g) => {
    if (g.id === 'mw') return;
    const pos = cosmicPos(g.ra, g.dec, g.dist_mly);
    const disk = makeGalaxyDisk(g, galaxyDiskRadius(g.diam_kly), false);
    disk.position.copy(pos);
    galaxyGroup.add(disk);
    galaxySpin.push({ disk, speed: 0.02 + hash01(g.id) * 0.03 });
    cosmicMeshByKey['galaxy:' + g.id] = disk;
    const label = makeLabelSprite(g.name, 0.85);
    label.position.copy(pos).add(new THREE.Vector3(0, galaxyDiskRadius(g.diam_kly) + 0.7, 0));
    label.userData.cosmic = { kind: 'galaxy', id: g.id };
    galaxyGroup.add(label);
  });
  document.getElementById('galaxyInfo').textContent =
    '🌌 ' + COSMOS.galaxies.length + ' galaxies — positions RA/Dec + distance se real hain (log scale — asli doori scale par nahi). 3D shapes procedural visualizations hain. Kisi galaxy par click karo — uski detail aayegi.';
}

// --- Universe Map scene (hierarchical levels) ---
function clearUniverseGroup() {
  while (universeGroup.children.length) {
    const child = universeGroup.children[0];
    universeGroup.remove(child);
    child.traverse((o) => {
      if (o.geometry) o.geometry.dispose();
      // Galaxy textures shared cache me hain — unhe dispose mat karo.
      if (o.material && !o.material.userData.keepTex) {
        if (o.material.map) o.material.map.dispose();
        o.material.dispose();
      }
    });
  }
  uniSpin = [];
  cosmicMeshByKey = {};
}
function addUniverseLabel(obj, pos, text, scale) {
  const label = makeLabelSprite(text, scale || 1.1);
  label.position.copy(pos).add(new THREE.Vector3(0, 1.2, 0));
  label.userData.cosmic = { kind: obj.kind, id: obj.id };
  universeGroup.add(label);
}
function buildUniverseLevel() {
  clearUniverseGroup();
  const path = cosmicPath;
  cosmicLevel = path.length - 1; // 0 = universe, 1 = supercluster, ...
  let scaleText = '';
  if (cosmicLevel === 0) {
    // Observable universe — superclusters + schematic cosmic web.
    COSMOS.superclusters.forEach((sc) => {
      const pos = cosmicPos(sc.ra, sc.dec, sc.dist_mly);
      const rad = Math.max(1.8, Math.min(5.0,
        2.0 + 3.0 * (Math.log10(sc.diam_mly) - Math.log10(110)) / (Math.log10(1000) - Math.log10(110))));
      const sph = makeGlowSphere(rad, superclusterColor(sc.id), 0.30);
      sph.position.copy(pos);
      sph.userData.cosmic = { kind: 'supercluster', id: sc.id };
      universeGroup.add(sph);
      const core = makeGlowSphere(rad * 0.25, superclusterColor(sc.id), 0.9);
      core.position.copy(pos);
      core.userData.cosmic = { kind: 'supercluster', id: sc.id };
      universeGroup.add(core);
      cosmicMeshByKey['supercluster:' + sc.id] = sph;
      addUniverseLabel({ kind: 'supercluster', id: sc.id }, pos, sc.name, 1.3);
    });
    // Cosmic web — schematic points + filaments (illustrative, not real).
    const n = 1200, posArr = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const rr = 9 + Math.random() * 38;
      const t = Math.random() * Math.PI * 2, p = Math.acos(2 * Math.random() - 1);
      posArr[i * 3] = rr * Math.sin(p) * Math.cos(t);
      posArr[i * 3 + 1] = rr * Math.sin(p) * Math.sin(t);
      posArr[i * 3 + 2] = rr * Math.cos(p);
    }
    const webGeo = new THREE.BufferGeometry();
    webGeo.setAttribute('position', new THREE.BufferAttribute(posArr, 3));
    const web = new THREE.Points(webGeo, new THREE.PointsMaterial({
      color: 0x8899bb, size: 0.16, transparent: true, opacity: 0.45 }));
    web.raycast = function () {};
    universeGroup.add(web);
    const linkPairs = [['laniakea', 'shapley'], ['laniakea', 'virgosc'],
      ['comasc', 'perseus-pisces'], ['comasc', 'herculessc']];
    linkPairs.forEach(([a, b]) => {
      const A = SC_BY_ID[a], B = SC_BY_ID[b];
      if (!A || !B) return;
      const p1 = cosmicPos(A.ra, A.dec, A.dist_mly);
      const p2 = cosmicPos(B.ra, B.dec, B.dist_mly);
      const geo = new THREE.BufferGeometry().setFromPoints([p1, p2]);
      const line = new THREE.Line(geo, new THREE.LineBasicMaterial({
        color: 0x3355aa, transparent: true, opacity: 0.35 }));
      line.raycast = function () {};
      universeGroup.add(line);
    });
    scaleText = '🌌 Observable universe — 9 superclusters (log scale). Chhote dots cosmic web hain (schematic — illustrative, real galaxies nahi).';
    camera.position.set(0, 63, 143); // v4.4: map 1.5x bada
    controls.maxDistance = 480;
  } else if (cosmicLevel === 1) {
    // Supercluster ke andar — uske clusters + groups + galaxies.
    const sc = SC_BY_ID[path[1].id];
    const centre = cosmicPos(sc.ra, sc.dec, sc.dist_mly);
    const scGlow = makeGlowSphere(3.2, superclusterColor(sc.id), 0.16);
    scGlow.position.copy(centre);
    scGlow.userData.cosmic = { kind: 'supercluster', id: sc.id };
    scGlow.raycast = function () {}; // decorative glow — member clusters ko block na kare
    universeGroup.add(scGlow);
    cosmicMeshByKey['supercluster:' + sc.id] = scGlow;
    const placeMember = (o, kind, radius, colorHex, labelScale) => {
      const op = cosmicPos(o.ra, o.dec, o.dist_mly);
      const pos = centre.clone().add(op.clone().sub(centre).multiplyScalar(0.55));
      const sph = makeGlowSphere(radius, colorHex, kind === 'cluster' ? 0.55 : 0.5);
      sph.position.copy(pos);
      sph.userData.cosmic = { kind, id: o.id };
      universeGroup.add(sph);
      cosmicMeshByKey[kind + ':' + o.id] = sph;
      addUniverseLabel({ kind, id: o.id }, pos, o.name, labelScale);
      return pos;
    };
    const memberPos = {};
    sc.member_clusters.forEach((cid) => {
      const c = CLU_BY_ID[cid];
      if (c) memberPos[cid] = placeMember(c, 'cluster', 1.5, 0xffb347, 1.1);
    });
    COSMOS.groups.forEach((gr) => {
      if (gr.supercluster === sc.id) {
        memberPos['g:' + gr.id] = placeMember(gr, 'group', 0.9, 0x7fb8ff, 0.9);
      }
    });
    // Member galaxies — apne cluster/group ke paas chhoti disks.
    COSMOS.galaxies.forEach((g) => {
      if (g.supercluster !== sc.id || g.id === 'mw') return;
      let base = centre;
      if (g.cluster && memberPos[g.cluster]) base = memberPos[g.cluster];
      else if (g.group && memberPos['g:' + g.group]) base = memberPos['g:' + g.group];
      const gp = cosmicPos(g.ra, g.dec, g.dist_mly);
      const pos = base.clone().add(gp.clone().sub(centre).multiplyScalar(0.28));
      pos.x += (hash01(g.id + 'x') - 0.5) * 1.2;
      pos.y += (hash01(g.id + 'y') - 0.5) * 0.8;
      pos.z += (hash01(g.id + 'z') - 0.5) * 1.2;
      const disk = makeGalaxyDisk(g, Math.max(0.5, galaxyDiskRadius(g.diam_kly) * 0.6), false);
      disk.position.copy(pos);
      universeGroup.add(disk);
      uniSpin.push({ disk, speed: 0.03 });
      cosmicMeshByKey['galaxy:' + g.id] = disk;
    });
    scaleText = '🪐 ' + sc.name + ' — ~' + sc.diam_mly + ' million light-years across. Clusters/groups par click karo, phir Andar jao.';
    camera.position.copy(centre).add(new THREE.Vector3(0, 18, 45)); // v4.4: map 1.5x bada
    controls.maxDistance = 180;
  } else if (cosmicLevel === 2) {
    // Cluster/group ke andar — uski galaxies.
    const node = path[2];
    const obj = findCosmic(node.kind, node.id);
    const centre = cosmicPos(obj.ra, obj.dec, obj.dist_mly);
    const glow = makeGlowSphere(node.kind === 'cluster' ? 3.0 : 2.0,
      node.kind === 'cluster' ? 0xffb347 : 0x7fb8ff, 0.16);
    glow.position.copy(centre);
    glow.userData.cosmic = { kind: node.kind, id: node.id };
    glow.raycast = function () {}; // decorative glow — member galaxies ko block na kare
    universeGroup.add(glow);
    cosmicMeshByKey[node.kind + ':' + node.id] = glow;
    const members = node.kind === 'cluster' ? obj.member_galaxies : obj.members;
    members.forEach((gid) => {
      const g = GAL_BY_ID[gid];
      if (!g) return;
      const gp = cosmicPos(g.ra, g.dec, g.dist_mly);
      const pos = centre.clone().add(gp.clone().sub(centre).multiplyScalar(0.6));
      pos.x += (hash01(g.id + 'x') - 0.5) * 1.6;
      pos.y += (hash01(g.id + 'y') - 0.5) * 1.0;
      pos.z += (hash01(g.id + 'z') - 0.5) * 1.6;
      const disk = makeGalaxyDisk(g, galaxyDiskRadius(g.diam_kly) * 0.8, false);
      disk.position.copy(pos);
      universeGroup.add(disk);
      uniSpin.push({ disk, speed: 0.03 });
      cosmicMeshByKey['galaxy:' + g.id] = disk;
      addUniverseLabel({ kind: 'galaxy', id: g.id }, pos, g.name, 0.9);
    });
    scaleText = (node.kind === 'cluster' ? '🌐 ' : '👥 ') + obj.name
      + ' — ' + members.length + ' galaxies (catalog me). Kisi galaxy par click karo, phir Andar jao.';
    camera.position.copy(centre).add(new THREE.Vector3(0, 13, 33)); // v4.4: map 1.5x bada
    controls.maxDistance = 135; // v4.4: map 1.5x bada
  } else {
    // Galaxy ke andar — uske satellites / solar systems.
    const g = GAL_BY_ID[path[3].id];
    const disk = makeGalaxyDisk(g, 3.4, false);
    universeGroup.add(disk);
    uniSpin.push({ disk, speed: 0.05 });
    cosmicMeshByKey['galaxy:' + g.id] = disk;
    if (g.id === 'mw') {
      // Sun + 60 nearest exoplanet host stars (NASA Archive, real RA/Dec/dist).
      const sunMesh = new THREE.Mesh(
        new THREE.SphereGeometry(0.3, 32, 32),
        new THREE.MeshBasicMaterial({ color: 0xffe9a8 }));
      sunMesh.userData.cosmic = { kind: 'star', id: 'Sun' };
      universeGroup.add(sunMesh);
      cosmicMeshByKey['star:Sun'] = sunMesh;
      loader.load('/texture/__sun__', (tex) => {
        tex.encoding = THREE.sRGBEncoding;
        sunMesh.material.map = tex;
        sunMesh.material.color.setRGB(1, 1, 1);
        sunMesh.material.needsUpdate = true;
      });
      const sunLabel = makeLabelSprite('Sun', 0.8);
      sunLabel.position.set(0, 0.8, 0);
      sunLabel.userData.cosmic = { kind: 'star', id: 'Sun' };
      universeGroup.add(sunLabel);
      COSMOS.near_hosts.forEach((h) => {
        const dpc = h.dist_pc;
        const r = 0.7 + 4.3 * (Math.log10(dpc) - Math.log10(1.3)) / (Math.log10(9.86) - Math.log10(1.3));
        const raR = h.ra * Math.PI / 180, decR = h.dec * Math.PI / 180;
        const pos = new THREE.Vector3(
          r * Math.cos(decR) * Math.cos(raR),
          r * Math.sin(decR),
          -r * Math.cos(decR) * Math.sin(raR));
        const col = starColourFromType(h.spectype, h.teff);
        const sm = new THREE.Mesh(
          new THREE.SphereGeometry(0.09 + hash01(h.host) * 0.05, 16, 16),
          new THREE.MeshBasicMaterial({ color: new THREE.Color(col[0], col[1], col[2]) }));
        sm.position.copy(pos);
        sm.userData.cosmic = { kind: 'star', id: h.host };
        universeGroup.add(sm);
        cosmicMeshByKey['star:' + h.host] = sm;
        // Hit sphere — chhote taare par click aasani se lage.
        const hit = new THREE.Mesh(
          new THREE.SphereGeometry(0.3, 8, 8),
          new THREE.MeshBasicMaterial({ transparent: true, opacity: 0, depthWrite: false }));
        hit.userData.cosmic = { kind: 'star', id: h.host };
        sm.add(hit);
      });
      scaleText = '🌌 Inside the Milky Way — the Sun + 60 nearest exoplanet host stars (NASA Archive, real positions, log scale). Click a star to view its system.';
    } else if (g.id === 'm31') {
      // Andromeda ke satellites (catalog me hain).
      ['m32', 'm110', 'ngc147', 'ngc185'].forEach((sid) => {
        const s = GAL_BY_ID[sid];
        if (!s) return;
        const sp = cosmicPos(s.ra, s.dec, s.dist_mly);
        const mp = cosmicPos(g.ra, g.dec, g.dist_mly);
        const dir = sp.clone().sub(mp).normalize();
        const pos = dir.multiplyScalar(1.6 + hash01(sid) * 1.2);
        pos.y += (hash01(sid + 'y') - 0.5) * 0.8;
        const disk2 = makeGalaxyDisk(s, 0.55, false);
        disk2.position.copy(pos);
        universeGroup.add(disk2);
        uniSpin.push({ disk: disk2, speed: 0.03 });
        cosmicMeshByKey['galaxy:' + sid] = disk2;
        addUniverseLabel({ kind: 'galaxy', id: sid }, pos, s.name, 0.8);
      });
      scaleText = '🌌 Andromeda ke andar — uski 4 satellite galaxies (M32, M110, NGC 147, NGC 185). Individual stars itni door se resolve nahi hote.';
    } else {
      scaleText = '🌌 ' + g.name + ' ke andar — is galaxy ke individual stars/solar systems Phase 1 catalog me nahi hain (itni door se resolve nahi hote).';
    }
    camera.position.set(0, 5, 12);
    controls.maxDistance = 40;
  }
  controls.target.set(0, 0, 0);
  // Camera target: level 0/1/2 me scene centre (0,0,0) nahi — centre pe rakho.
  if (cosmicLevel === 1 || cosmicLevel === 2) {
    const node = path[cosmicLevel];
    const obj = findCosmic(node.kind, node.id);
    const c = cosmicPos(obj.ra, obj.dec, obj.dist_mly);
    controls.target.copy(c);
    camera.position.copy(c).add(new THREE.Vector3(0, cosmicLevel === 1 ? 18 : 13, cosmicLevel === 1 ? 45 : 33)); // v4.4: map 1.5x bada
  }
  document.getElementById('universeInfo').textContent = scaleText;
  renderCrumb();
  updateScaleBar();
}
function renderCrumb() {
  const bar = document.getElementById('crumbBar');
  if (!universeModeOn) {
    bar.style.display = galaxyModeOn ? 'block' : 'none';
    if (galaxyModeOn) bar.textContent = '🌌 Galaxy Map — ' + COSMOS.galaxies.length + ' galaxies'
      + ((bulkMeta && bulkMeta.available && bulkTier >= 0) ? ' + ' + bulkTierCounts()[bulkTier].toLocaleString('en-IN') + ' ' + bulkCatName() : '');
    return;
  }
  bar.style.display = 'block';
  bar.innerHTML = '';
  cosmicPath.forEach((seg, i) => {
    if (i > 0) {
      const sep = document.createElement('span');
      sep.textContent = ' › ';
      bar.appendChild(sep);
    }
    const b = document.createElement('button');
    b.textContent = seg.name;
    if (i === cosmicPath.length - 1) b.style.fontWeight = '700';
    b.addEventListener('click', () => jumpCosmicPath(cosmicPath.slice(0, i + 1)));
    bar.appendChild(b);
  });
}

// ================================================== v4.3 Track B ===
// Asteroid belt + Kuiper belt — SIRF Solar Systems view, SIRF Sun.
// Membership SIRF real MPCORB a-ranges se: main belt 2.2-3.2 AU,
// Kuiper belt 30-50 AU (build_belts.py; data/asteroids/). Points =
// har object ki asli heliocentric ecliptic position uske apne epoch
// par (dominant epoch 2026-06-09.0 TT, K2669) — scene me wahi
// log-compression lagti hai jo showSystem() planets par lagata hai
// (beltOrbitR), isliye belt sahi radii par baithta hai. Band = sirf
// radial range ka schematic visualization, real points nahi. Points
// orbit NAHI karte — epoch ki snapshot hain (1.4M orbits har frame
// propagate karna possible nahi, aur epoch position hi sach hai).
const BELT_DEFS = {
  main: { a0: 2.2, a1: 3.2, color: 0xc8a878,
    label: 'Asteroid Belt (2.2–3.2 AU)', bin: 'main', size: 0.07,
    midA: 2.7, labelAngle: -0.6 },
  kuiper: { a0: 30, a1: 50, color: 0x7fb8ff,
    label: 'Kuiper Belt (30–50 AU)', bin: 'kuiper', size: 0.09,
    midA: 40, labelAngle: 2.4 },
};
let beltVisible = { main: true, kuiper: true }; // default: DONO ON
let beltBinCache = { main: null, kuiper: null }; // {n, vals: Float32Array[x,y,z,H], ids: Uint32Array rec_idx}
let beltPoints = { main: null, kuiper: null };   // THREE.Points (belt group ke child)
let beltGroups = { main: null, kuiper: null };   // THREE.Group per belt (systemsGroup ke child)
let beltMeta = null, beltMetaTried = false, beltMetaFailed = false;
let beltBuildSeq = 0; // scale toggle par purana pending load discard karo

function beltSolarAxes() {
  // Solar System ke planets ki asli semi-major axes (Mercury 0.387 —
  // Neptune 30.07 AU) — showSystem() inhi se logMin/logSpan banata hai.
  const axes = SOLAR_SYSTEM.planets.map((p) => parseFloat(p.orbsmax))
    .filter((a) => !isNaN(a) && a > 0);
  return { aMin: Math.min.apply(null, axes), aMax: Math.max.apply(null, axes) };
}

function beltOrbitR(rAU) {
  // showSystem() ka WAHI formula, Solar System ke axes se — taaki
  // belt points aur band hamesha planet orbit rings se milein.
  // Enhanced (default): 4.0 + 7.0*(log10(r)-logMin)/logSpan (range
  // 4.0-11.0; main belt 6.80-7.40, Kuiper 11.00-11.82).
  // Physical: 2.5 + 8.5*r/aMax (main belt 3.12-3.40, Kuiper 10.98-16.63).
  const ax = beltSolarAxes();
  if (scaleMode === 'physical') return 2.5 + 8.5 * rAU / ax.aMax;
  const logMin = Math.log10(ax.aMin);
  const logSpan = Math.log10(ax.aMax) - logMin;
  return 4.0 + 7.0 * (Math.log10(rAU) - logMin) / logSpan;
}

function buildBelts() {
  // Band + labels turant (bina fetch); points /api/belt/* se async.
  beltBuildSeq++;
  const info = document.getElementById('sysInfo');
  if (info) delete info.dataset.belts;
  for (const key of ['main', 'kuiper']) {
    const def = BELT_DEFS[key];
    const grp = new THREE.Group();
    const r0 = beltOrbitR(def.a0), r1 = beltOrbitR(def.a1);
    // Schematic band: radial range ka halka translucent ring.
    const band = new THREE.Mesh(
      new THREE.RingGeometry(r0, r1, 128),
      new THREE.MeshBasicMaterial({ color: def.color, transparent: true,
        opacity: 0.10, side: THREE.DoubleSide, depthWrite: false }));
    band.rotation.x = -Math.PI / 2;
    band.raycast = function () {}; // band par click kuch na kare
    grp.add(band);
    // Kinare: do patli outlines taaki range saaf dikhe.
    for (const rr of [r0, r1]) {
      const pts = [];
      for (let k = 0; k <= 128; k++) {
        const t = (k / 128) * Math.PI * 2;
        pts.push(new THREE.Vector3(Math.cos(t) * rr, 0, Math.sin(t) * rr));
      }
      grp.add(new THREE.Line(
        new THREE.BufferGeometry().setFromPoints(pts),
        new THREE.LineBasicMaterial({ color: def.color, transparent: true,
          opacity: 0.35 })));
    }
    // Label — makeLabelSprite + v4.2.2 zoom-dependent sizing
    // (updateLabelSizes; animate() me systemMode par bhi chalta hai).
    const lr = beltOrbitR(def.midA);
    const lab = makeLabelSprite(def.label, 0.9);
    lab.position.set(Math.cos(def.labelAngle) * lr, 0.4,
      Math.sin(def.labelAngle) * lr);
    grp.add(lab);
    grp.visible = beltVisible[key];
    systemsGroup.add(grp);
    beltGroups[key] = grp;
    loadBeltPoints(key, beltBuildSeq);
  }
  updateBeltBtns();
  fetchBeltMeta();
}

async function loadBeltPoints(key, seq) {
  const def = BELT_DEFS[key];
  try {
    let cached = beltBinCache[key];
    if (!cached) {
      const r = await fetch('/api/belt/' + def.bin);
      if (!r.ok) throw new Error('belt ' + r.status);
      const buf = await r.arrayBuffer();
      const n = new DataView(buf).getUint32(0, true);
      cached = { n: n,
        vals: new Float32Array(buf, 4, n * 4),
        ids: new Uint32Array(buf, 4 + n * 16, n) };
      beltBinCache[key] = cached;
    }
    if (seq !== beltBuildSeq) return; // scale toggle ho gaya — purana load discard
    const n = cached.n;
    const pos = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const x = cached.vals[i * 4], y = cached.vals[i * 4 + 1],
        z = cached.vals[i * 4 + 2];
      const rAU = Math.sqrt(x * x + y * y + z * z);
      const s = rAU > 0 ? beltOrbitR(rAU) / rAU : 0;
      // Ecliptic (x, y, z) -> scene (x, z, -y): ecliptic north = up.
      pos[i * 3] = x * s;
      pos[i * 3 + 1] = z * s;
      pos[i * 3 + 2] = -y * s;
    }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
    if (beltPoints[key]) {
      if (beltPoints[key].parent) beltPoints[key].parent.remove(beltPoints[key]);
      beltPoints[key].geometry.dispose();
      beltPoints[key].material.dispose();
      beltPoints[key] = null;
    }
    const pts = new THREE.Points(geo, new THREE.PointsMaterial({
      color: def.color, size: def.size, transparent: true, opacity: 0.85,
      sizeAttenuation: true, depthWrite: false }));
    pts.raycast = function () {}; // click alag se (threshold) handle hota hai
    pts.userData.beltKey = key;
    if (beltGroups[key]) beltGroups[key].add(pts);
    beltPoints[key] = pts;
  } catch (e) {
    console.warn('Belt points load nahi hue (' + key + '):', e);
    beltMetaFailed = true;
    updateBeltBtns();
  }
}

async function fetchBeltMeta() {
  if (beltMeta) { updateBeltSysInfo(); return; }
  if (beltMetaTried) return;
  beltMetaTried = true;
  try {
    const r = await fetch('/api/belts_meta');
    if (!r.ok) throw new Error('belts_meta ' + r.status);
    beltMeta = await r.json();
  } catch (e) {
    console.warn('belts_meta nahi mila:', e);
    beltMetaFailed = true;
  }
  updateBeltSysInfo();
  updateBeltBtns();
}

function updateBeltSysInfo() {
  const el = document.getElementById('sysInfo');
  if (!el || !SYSTEMS[currentSys] || !SYSTEMS[currentSys].solar) return;
  if (el.dataset.belts) return; // ek baar hi jodo
  if (beltMeta && beltMeta.belts) {
    el.dataset.belts = '1';
    el.textContent += ' • ☄️ Asteroid belt: '
      + beltMeta.belts.main.members.toLocaleString('en-IN')
      + ' objects (2.2–3.2 AU) • 🧊 Kuiper belt: '
      + beltMeta.belts.kuiper.members.toLocaleString('en-IN')
      + ' objects (30–50 AU) • Points epoch 2026-06-09 ki asli positions hain.';
  }
}

function updateBeltBtns() {
  const bm = document.getElementById('beltMainBtn');
  const bk = document.getElementById('beltKuiperBtn');
  if (bm) bm.textContent = beltMetaFailed
    ? '⚠️ Asteroid belt data nahi mila'
    : (beltVisible.main ? '☄️ Hide asteroid belt' : '☄️ Show asteroid belt');
  if (bk) bk.textContent = beltMetaFailed
    ? '⚠️ Kuiper belt data nahi mila'
    : (beltVisible.kuiper ? '🧊 Hide Kuiper belt' : '🧊 Show Kuiper belt');
}

function updateScaleBar() {
  const bar = document.getElementById('scaleBar');
  if (galaxyModeOn) {
    bar.style.display = 'block';
    const bulkTxt = (bulkMeta && bulkMeta.available && bulkTier >= 0)
      ? ' • +' + bulkTierCounts()[bulkTier].toLocaleString('en-IN') + ' ' + bulkCatName() + ' galaxies'
      : '';
    bar.textContent = 'Scale: log distance (asli doori scale par nahi) • 46 galaxies' + bulkTxt + ' • Click = detail';
  } else if (universeModeOn) {
    bar.style.display = 'block';
    const labels = ['Observable universe (~93 billion ly across)',
      'Supercluster (~100–650 million ly)',
      'Cluster / Group (~1–20 million ly)',
      'Galaxy (~10,000–220,000 light-years)'];
    bar.textContent = 'Scale: ' + labels[cosmicLevel] + ' • log distance • Click = detail • Scroll = zoom (paas jao to andar jayega)';
  } else {
    bar.style.display = 'none';
  }
}
function jumpCosmicPath(path) {
  cosmicPath = path.slice();
  buildUniverseLevel();
  if (lastCosmicSel) {
    const top = cosmicPath[cosmicPath.length - 1];
    if (top.kind !== 'universe') selectCosmic(top.kind, top.id, false);
  }
}
function cosmicDescend() {
  if (universeModeOn) {
    if (!lastCosmicSel || cosmicLevel >= 3) return;
    const sel = lastCosmicSel;
    const depth = { supercluster: 1, cluster: 2, group: 2, galaxy: 3 }[sel.kind];
    if (depth !== cosmicLevel + 1) return;
    const obj = findCosmic(sel.kind, sel.id);
    if (!obj) return;
    cosmicPath.push({ kind: sel.kind, id: sel.id, name: obj.name });
    buildUniverseLevel();
    selectCosmic(sel.kind, sel.id, false);
  } else if (galaxyModeOn) {
    // Galaxy Map se seedha Universe Map ke galaxy level par.
    if (!lastCosmicSel || lastCosmicSel.kind !== 'galaxy') return;
    selectUniverseObject('galaxy', lastCosmicSel.id);
  }
}
function cosmicAscend() {
  if (!universeModeOn || cosmicLevel <= 0) return;
  cosmicPath.pop();
  buildUniverseLevel();
}
let lastDescendT2 = 0;
function maybeCosmicDescend(e) {
  if (!universeModeOn || cosmicLevel >= 3) return;
  const now = performance.now();
  if (now - lastDescendT2 < 1200) return;
  if (camera.position.distanceTo(controls.target) > 12) return;
  clickPos.x = (e.clientX / window.innerWidth) * 2 - 1;
  clickPos.y = -(e.clientY / window.innerHeight) * 2 + 1;
  raycaster.setFromCamera(clickPos, camera);
  const hits = raycaster.intersectObjects(universeGroup.children, true);
  for (const hit of hits) {
    let o = hit.object;
    while (o) {
      if (o.userData && o.userData.cosmic) {
        const c = o.userData.cosmic;
        const depth = { supercluster: 1, cluster: 2, group: 2, galaxy: 3 }[c.kind];
        if (depth === cosmicLevel + 1) {
          lastDescendT2 = now;
          selectCosmic(c.kind, c.id, false);
          cosmicDescend();
          return;
        }
      }
      o = o.parent;
    }
  }
}

// --- Mode enter/exit ---
function hideAllModes() {
  document.getElementById('planetMode').style.display = 'none';
  document.getElementById('systemMode').style.display = 'none';
  document.getElementById('galaxyMode').style.display = 'none';
  document.getElementById('universeMode').style.display = 'none';
  document.getElementById('detailPanel').style.display = 'none';
  document.getElementById('cosmicPanel').style.display = 'none';
  globe.visible = false; atmo.visible = false;
  starGroup.visible = false; moonGroup.visible = false;
  systemsGroup.visible = false;
  galaxyGroup.visible = false; universeGroup.visible = false;
}
function enterGalaxyMode() {
  if (systemMode) exitSystemsMode();
  if (satMode) clearSatView();
  clearFocus();
  galaxyModeOn = true; universeModeOn = false;
  hideAllModes();
  document.getElementById('galaxyMode').style.display = 'block';
  galaxyGroup.visible = true;
  buildGalaxyMap();
  renderGalaxyList('');
  initBulkLayer();
  // v4.5.2: Galaxy Map khulte hi 6 sabse mashhoor galaxies ki real
  // images background me prefetch karo — in par click turant dikhega.
  ['m31', 'm51', 'm101', 'm81', 'm104', 'm33'].forEach((id, i) => {
    setTimeout(() => {
      const o = GAL_BY_ID[id];
      if (o) prefetchDss(o.ra, o.dec, realImageFieldFor('galaxy', o));
    }, i * 400);
  });
  camera.far = 2000; camera.updateProjectionMatrix();
  camera.position.set(0, 30, 70); // v4.4: map 1.5x bada — camera door se
  controls.maxDistance = 240;
  controls.target.set(0, 0, 0);
  renderCrumb();
  updateScaleBar();
}
function enterUniverseMode() {
  if (systemMode) exitSystemsMode();
  if (satMode) clearSatView();
  clearFocus();
  universeModeOn = true; galaxyModeOn = false;
  hideAllModes();
  document.getElementById('universeMode').style.display = 'block';
  universeGroup.visible = true;
  if (!cosmicPath.length) cosmicPath = [{ kind: 'universe', id: null, name: '🌌 Universe' }];
  renderUniverseList('');
  camera.far = 2000; camera.updateProjectionMatrix();
  buildUniverseLevel();
  renderCrumb();
  updateScaleBar();
}
function exitCosmicMode() {
  clearFocus();
  galaxyModeOn = false; universeModeOn = false;
  document.getElementById('galaxyMode').style.display = 'none';
  document.getElementById('universeMode').style.display = 'none';
  document.getElementById('planetMode').style.display = 'block';
  document.getElementById('cosmicPanel').style.display = 'none';
  document.getElementById('crumbBar').style.display = 'none';
  document.getElementById('scaleBar').style.display = 'none';
  galaxyGroup.visible = false; universeGroup.visible = false;
  globe.visible = true; atmo.visible = true;
  starGroup.visible = starVisible;
  camera.far = 100; camera.updateProjectionMatrix();
  camera.position.set(4.2, 1.2, 13.5);
  controls.maxDistance = 18;
  controls.target.set(0, 0, 0);
  if (PLANETS[current]) {
    fillInfo(PLANETS[current]);
    updateStar(PLANETS[current]);
    moonGroup.visible = (PLANETS[current].file === '__earth__');
  } else if (PLANETS.length) showPlanet(0);
}
function buildCosmicData() {
  COSMOS.galaxies.forEach((g) => { GAL_BY_ID[g.id] = g; });
  COSMOS.groups.forEach((g) => { GRP_BY_ID[g.id] = g; });
  COSMOS.clusters.forEach((c) => { CLU_BY_ID[c.id] = c; });
  COSMOS.superclusters.forEach((s) => { SC_BY_ID[s.id] = s; });
  renderGalaxyList('');
  renderUniverseList('');
  window.__cosmicReady = true;
}

// --- Cosmic mode listeners ---
document.getElementById('galaxyBtn').addEventListener('click', enterGalaxyMode);
document.getElementById('universeBtn').addEventListener('click', enterUniverseMode);
document.getElementById('galaxyBackBtn').addEventListener('click', exitCosmicMode);
document.getElementById('universeBackBtn').addEventListener('click', exitCosmicMode);
document.getElementById('galaxyToUniverseBtn').addEventListener('click', enterUniverseMode);
document.getElementById('bulkTierBtn').addEventListener('click', () => {
  if (bulkTier < bulkMaxTier()) loadBulkTier(bulkTier + 1);
});
document.getElementById('universeToGalaxyBtn').addEventListener('click', enterGalaxyMode);
let gladeSearchToken = 0;
document.getElementById('galaxySearch').addEventListener('input', (e) => {
  renderGalaxyList(e.target.value);
  const q = e.target.value.trim();
  const token = ++gladeSearchToken;
  if (q.length < 2) return;
  setTimeout(async () => {
    if (token !== gladeSearchToken) return;
    if (document.getElementById('galaxySearch').value.trim() !== q) return;
    try {
      if (!bulkMeta) await fetchBulkMeta();
      const r = await fetch('/api/galaxy_search?q=' + encodeURIComponent(q) + '&limit=12&catalog=' + bulkCatalog);
      const rows = await r.json();
      if (token !== gladeSearchToken) return;
      if (!rows.length) return;
      const list = document.getElementById('galaxyList');
      const h = document.createElement('div');
      h.className = 'note'; h.style.color = '#9fd8ff'; h.style.marginTop = '6px';
      h.textContent = '🔭 ' + bulkCatName() + ' catalog (' + rows.length + ' results)';
      list.appendChild(h);
      rows.forEach((row) => {
        const b = document.createElement('button');
        b.textContent = '🌌 ' + row.name + ((row.b_mag !== null && row.b_mag < 99) ? ' — B ' + row.b_mag.toFixed(1) : '');
        b.addEventListener('click', () => selectCosmic('glade', row.id, undefined, bulkCatalog));
        list.appendChild(b);
      });
    } catch (err) { /* catalog na ho to search sirf 46 me hi rahe */ }
  }, 350);
});

// --- v4.2 Track A: coordinate (cone) search — Galaxy Map ---
// /api/sky_cone: RA/Dec/radius + distance filter; camera us direction
// me fly karta hai, brightest results galaxy list me aate hain.
// Catalog: GLADE+ maujood ho to wahi, warna GLADE v2.4. Catalog na ho
// to saaf message — koi fake result nahi.
const GLADEPLUS_CACHE = {};
async function selectConeGalaxy(id, catalog) {
  lastCosmicSel = { kind: 'glade', id };
  const key = catalog + ':' + id;
  let g = GLADEPLUS_CACHE[key] || GLADE_CACHE[id];
  if (!g) {
    try {
      const r = await fetch('/api/galaxy/' + id + '?catalog=' + catalog);
      if (!r.ok) throw new Error('galaxy ' + r.status);
      g = await r.json();
      GLADEPLUS_CACHE[key] = g;
    } catch (e) { console.warn('GLADE galaxy detail nahi mili:', e); return; }
  }
  fillGladePanel(g);
  if (catalog === 'gladeplus') {
    document.getElementById('csrc').textContent = 'GLADE+ (~22.5M galaxies) — NASA NED se derived; detail panel me type Unknown dikhta hai kyunki GLADE+ me morphology nahi hai';
  }
  if (g.ra !== null && g.ra !== undefined) {
    const pos = cosmicPos(g.ra, g.dec, g.dist_mly ? g.dist_mly : 4000);
    const dir = camera.position.clone().sub(controls.target);
    if (dir.lengthSq() < 0.01) dir.set(0, 0.4, 1);
    dir.normalize();
    flyCameraTo(pos.clone().add(dir.multiplyScalar(6)), pos, 1400);
  }
}
document.getElementById('coneGoBtn').addEventListener('click', async () => {
  const msg = document.getElementById('coneMsg');
  const num = (id) => { const v = parseFloat(document.getElementById(id).value); return isNaN(v) ? null : v; };
  const ra = num('coneRA'), dec = num('coneDec'), radius = num('coneRadius');
  const dmin = num('coneDistMin'), dmax = num('coneDistMax');
  if (ra === null || dec === null || radius === null || ra < 0 || ra > 360 || dec < -90 || dec > 90 || radius <= 0 || radius > 90) {
    msg.textContent = '⚠️ RA 0–360°, Dec −90–90°, radius 0–90° daalo.';
    return;
  }
  if ((dmin !== null && dmax !== null && dmin > dmax) || (dmin !== null && dmin < 0) || (dmax !== null && dmax < 0)) {
    msg.textContent = '⚠️ Distance filter galat hai (min ≤ max, dono ≥ 0).';
    return;
  }
  if (!bulkMeta) await fetchBulkMeta();
  const catalogs = (bulkMeta && bulkMeta.catalogs) || {};
  let catalog = 'glade';
  if (catalogs.gladeplus && catalogs.gladeplus.available) catalog = 'gladeplus';
  else if (!(catalogs.glade && catalogs.glade.available) && !(bulkMeta && bulkMeta.available)) {
    msg.textContent = '⚠️ Bulk catalog nahi mila — data/glade/glade.db banane ke liye terminal me: python fetch_galaxy_catalog.py';
    return;
  }
  msg.textContent = '⏳ Cone search chal rahi hai...';
  let url = '/api/sky_cone?catalog=' + catalog + '&ra=' + ra + '&dec=' + dec + '&radius=' + radius;
  if (dmin !== null) url += '&dist_min=' + dmin;
  if (dmax !== null) url += '&dist_max=' + dmax;
  try {
    const r = await fetch(url);
    if (!r.ok) { msg.textContent = '⚠️ Cone search nahi chali (' + r.status + ': ' + (await r.text()) + ')'; return; }
    const rows = await r.json();
    const list = document.getElementById('galaxyList');
    list.innerHTML = '';
    const h = document.createElement('div');
    h.className = 'note'; h.style.color = '#9fd8ff'; h.style.marginTop = '6px';
    h.textContent = '📍 RA ' + ra + '°, Dec ' + dec + '°, radius ' + radius + '° — ' + rows.length + ' galaxies (' + (catalog === 'gladeplus' ? 'GLADE+' : 'GLADE v2.4') + ', brightest first)';
    list.appendChild(h);
    msg.textContent = rows.length ? ('✅ ' + rows.length + ' galaxies mili — sabse bright upar hai. Kisi par click karo.') : 'Koi galaxy nahi mili is cone me — radius badha kar try karo.';
    if (rows.length) {
      const first = rows[0];
      const d0 = (first.dist_mly && first.dist_mly > 0) ? first.dist_mly : 1000;
      const pos = cosmicPos(ra, dec, d0);
      const dir = camera.position.clone().sub(controls.target);
      if (dir.lengthSq() < 0.01) dir.set(0, 0.4, 1);
      dir.normalize();
      flyCameraTo(pos.clone().add(dir.multiplyScalar(8)), pos, 1400);
      rows.forEach((row) => {
        const b = document.createElement('button');
        b.textContent = '🌌 ' + row.name + ((row.b_mag !== null && row.b_mag < 99) ? ' — B ' + row.b_mag.toFixed(1) : '') + ((row.dist_mly !== null && row.dist_mly > 0) ? ' — ' + fmtMly(row.dist_mly) : '');
        b.addEventListener('click', () => selectConeGalaxy(row.id, catalog));
        list.appendChild(b);
      });
    }
  } catch (err) { msg.textContent = '⚠️ Cone search nahi chali — server se connect nahi ho raha.'; }
});
document.getElementById('universeSearch').addEventListener('input', (e) => renderUniverseList(e.target.value));
document.getElementById('galaxyResetBtn').addEventListener('click', () => {
  camera.position.set(0, 30, 70); // v4.4: map 1.5x bada
  controls.target.set(0, 0, 0);
});
// v4.4.1: camera pause — autoRotate band/chalu (har view me kaam karta hai).
let camPaused = false;
document.getElementById('camPauseBtn').addEventListener('click', () => {
  camPaused = !camPaused;
  controls.autoRotate = !camPaused && !focusObj;
  document.getElementById('camPauseBtn').textContent =
    camPaused ? '▶️ Resume camera' : '⏸️ Pause camera';
});
document.getElementById('universeResetBtn').addEventListener('click', () => {
  jumpCosmicPath([{ kind: 'universe', id: null, name: '🌌 Universe' }]);
});
document.getElementById('cosmicClose').addEventListener('click', () => {
  document.getElementById('cosmicPanel').style.display = 'none';
});
document.getElementById('cosmicZoomBtn').addEventListener('click', cosmicDescend);
document.getElementById('cosmicUpBtn').addEventListener('click', cosmicAscend);
document.getElementById('cosmicSystemBtn').addEventListener('click', () => {
  if (!lastCosmicSel || lastCosmicSel.kind !== 'star') return;
  const hostName = lastCosmicSel.id === 'Sun' ? 'Sun' : lastCosmicSel.id;
  const idx = SYSTEMS.findIndex((s) => s.star === hostName);
  if (idx < 0) return;
  exitCosmicMode();
  enterSystemsMode();
  document.getElementById('systemSelect').value = String(idx);
  showSystem(idx);
});

fetch('/api/planets').then((r) => r.json()).then((data) => {
  // Earth upar hi rahe, baaki saare planets naam se A-Z sorted
  data.sort((a, b) => {
    if (a.file === '__earth__') return -1;
    if (b.file === '__earth__') return 1;
    return a.name.localeCompare(b.name);
  });
  PLANETS = data;
  renderList('');
  buildSystems();
  showPlanet(0); // Earth first
});
fetch('/api/cosmos').then((r) => r.json()).then((c) => {
  COSMOS = c;
  buildCosmicData();
}).catch((err) => {
  console.warn('Cosmic catalog nahi mila:', err);
});
(function animate() {
  requestAnimationFrame(animate);
  const dt = Math.min(sysClock.getDelta(), 0.1);
  if (moonGroup.visible) {
    moonAngle += dt * 0.25; // ~27 din ki parikrama, dikhane layak speed
    moonMesh.position.set(Math.cos(moonAngle) * 1.9, 0, Math.sin(moonAngle) * 1.9);
  }
  if (systemMode && !satMode && orbitOn) {
    // v4.2 Track C: orbitSpeed planets + moons dono par lagta hai;
    // simDays sirf tab badhta hai jab orbit chal rahi ho.
    simDays += dt * orbitSpeed * SIM_DAYS_PER_SEC;
    updateOrbitTimeline();
    for (const m of sysMeshes) {
      m.angle += m.speed * dt * orbitSpeed;
      m.group.position.set(Math.cos(m.angle) * m.orbitR, 0, Math.sin(m.angle) * m.orbitR);
    }
    for (const m of sysMoons) {
      m.angle += m.speed * dt * orbitSpeed;
      m.mesh.position.set(Math.cos(m.angle) * m.orbitR, 0, Math.sin(m.angle) * m.orbitR);
    }
  }
  if (satMode && orbitOn) {
    // Satellite view: usi planet ke chaand uske around.
    simDays += dt * orbitSpeed * SIM_DAYS_PER_SEC;
    updateOrbitTimeline();
    for (const m of satMoons) {
      m.angle += m.speed * dt * orbitSpeed;
      m.mesh.position.set(Math.cos(m.angle) * m.orbitR, 0, Math.sin(m.angle) * m.orbitR);
    }
  }
  // v4.0 COSMIC ATLAS — camera fly-to + galaxy spin + cosmic mini-globe.
  // (Star animation block neeche alag hai — use chheda nahi gaya.)
  if (flyState) {
    const k = Math.min(1, (performance.now() - flyState.start) / flyState.dur);
    const s = k * k * (3 - 2 * k); // smoothstep
    camera.position.lerpVectors(flyState.p0, flyState.p1, s);
    controls.target.lerpVectors(flyState.t0, flyState.t1, s);
    if (k >= 1) { const a = flyState.auto; flyState = null; controls.enabled = true; controls.autoRotate = a && !camPaused; }
  }
  if (galaxyModeOn) {
    for (const g of galaxySpin) g.disk.rotation.z += g.speed * dt;
  }
  if (universeModeOn) {
    for (const g of uniSpin) g.disk.rotation.z += g.speed * dt;
  }
  // v4.4: galaxy disks paas jaane par fade — warna disk poori screen bhar
  // deta hai (pale-blue washout). Camera disk se ~2x radius ke andar aaye
  // to opacity dheere-dheere kam; hit sphere alag hai, click chalta rehta hai.
  if (galaxyModeOn || universeModeOn) {
    const spin = galaxyModeOn ? galaxySpin : uniSpin;
    for (const g of spin) {
      const d = camera.position.distanceTo(g.disk.getWorldPosition(_diskTmp));
      const r = (g.disk.geometry.parameters && g.disk.geometry.parameters.radius) || 1;
      if (g.disk.userData.baseOp === undefined) g.disk.userData.baseOp = g.disk.material.opacity;
      g.disk.material.opacity = g.disk.userData.baseOp
        * Math.min(1, Math.max(0.06, (d - r * 0.6) / (r * 2)));
    }
  }
  if (cosmicMiniVisible()) {
    cosmicMiniControls.update();
    if (cosmicMiniDisk) cosmicMiniDisk.rotation.z += 0.12 * dt;
    if (cosmicMiniSphere) cosmicMiniSphere.rotation.y += 0.1 * dt;
    cosmicMiniRenderer.render(cosmicMiniScene, cosmicMiniCamera);
  }
  if (document.getElementById('detailPanel').style.display === 'block') {
    miniControls.update();
    miniRenderer.render(miniScene, miniCamera);
  }
  // v3.9: JALTE HUE STARS — har host star apne TYPE ke hisaab se
  // animate hota hai (spectral type se; na ho to temperature se;
  // kuch na ho to neutral default — type kabhi invent nahi hota).
  // O/B: tez, fierce, bright blue-white glow; A: bright white; F:
  // yellow-white; G: Suraj jaisa warm; K: orange, slow, calm; M:
  // deep red, slow gentle pulse, dim glow. Gola SAAF dikhne layak
  // ghoomta hai (ek chakkar ~13-18 s; satah par bade dhabbe/chamak
  // hain isliye rotation dikhta hai), glow saaf "saans" leta hai
  // (±21-28% size aur opacity), chamak ±16-22% flicker karti hai.
  // Sab smooth sine-noise, kabhi strobe/flash nahi. Sirf chhoti
  // per-frame updates — koi shader recompile nahi, performance par
  // koi asar nahi. v3.8 wale amplitudes itne halke the ki plain
  // gole par kuch dikhta hi nahi tha — isliye v3.9 me sab badhaya.
  const starT = performance.now() / 1000;
  // v3.11: star rotation WALL-CLOCK se (starDt = asli beeta waqt).
  // Pehle rotation `dt` se chalti thi aur dt 0.1s par clamp hota
  // hai — slow render par (1 fps) rotation 10x dheere ho jati thi
  // aur star bilkul static lagta tha. Ab fps kuch bhi ho, rotation
  // hamesha poori speed se chalti hai (1s cap — tab lambe waqt tak
  // background me raha ho to ek frame me bahut bada jump na aaye).
  // Glow/flicker pehle se wall-clock (starT) se the.
  const starDt = lastStarT ? Math.min(starT - lastStarT, 1.0) : 0.016;
  lastStarT = starT;
  if (starGroup.visible) { // planet view ka star (glow starGroup me hai,
    const f = starNoise(starT * starProfile.speed); // isliye "Star chhupao" use bhi chhupa deta hai)
    const f2 = starNoise(starT * starProfile.speed * 0.6 + 5);
    starMesh.rotation.y += starProfile.rot * starDt;
    // MeshBasicMaterial me emissive nahi hota — chamak color se badalti hai.
    starMesh.material.color.setRGB(
      starBaseCol[0] * (1 + starProfile.flick * f),
      starBaseCol[1] * (1 + starProfile.flick * f),
      starBaseCol[2] * (1 + starProfile.flick * f));
    starGlow.material.opacity = Math.min(1, Math.max(0.15, starProfile.glowBase + starProfile.glowAmp * f2));
    const gs = starGlowBase * (1 + starProfile.glowScaleAmp * f2);
    starGlow.scale.set(gs, gs, 1);
  }
  if (systemMode && sysStarMesh) { // Solar Systems view ka central star
    const f = starNoise(starT * sysProfile.speed);
    const f2 = starNoise(starT * sysProfile.speed * 0.6 + 5);
    sysStarMesh.rotation.y += sysProfile.rot * starDt;
    sysStarMesh.material.color.setRGB(
      sysBaseCol[0] * (1 + sysProfile.flick * f),
      sysBaseCol[1] * (1 + sysProfile.flick * f),
      sysBaseCol[2] * (1 + sysProfile.flick * f));
    if (sysStarGlow) {
      sysStarGlow.material.opacity = Math.min(1, Math.max(0.15, sysProfile.glowBase + sysProfile.glowAmp * f2));
      const gs2 = sysGlowBase * (1 + sysProfile.glowScaleAmp * f2);
      sysStarGlow.scale.set(gs2, gs2, 1);
    }
  }
  if (miniIsStar && document.getElementById('detailPanel').style.display === 'block') {
    // v3.9: detail panel ka mini-globe (portrait wali 3D photo) bhi
    // poora animate hota hai — rotation + glow pulse + flicker, sab
    // type ke hisaab se. Sirf flicker se portrait me kuch dikhta
    // nahi tha, isliye glow sprite bhi joda.
    miniGlobe.rotation.y += miniProfile.rot * starDt; // detail panel ka mini-globe (star)
    const f = starNoise(starT * miniProfile.speed);
    const f2 = starNoise(starT * miniProfile.speed * 0.6 + 5);
    miniGlobe.material.emissiveIntensity = 1 + miniProfile.flick * 1.6 * f;
    if (miniGlow) {
      miniGlow.visible = true;
      miniGlow.material.opacity = Math.min(1, Math.max(0.15, miniProfile.glowBase + miniProfile.glowAmp * f2));
      const ms = miniGlowBase * (1 + miniProfile.glowScaleAmp * f2);
      miniGlow.scale.set(ms, ms, 1);
    }
  } else if (miniGlow) {
    miniGlow.visible = false; // planet/chaand ki photo par glow nahi
  }
  // v3.5 focus follow: SIRF double-click se locked object ke peeche
  // target chalta hai. Wheel-zoom ka koi targetGoal nahi hai — scroll
  // ke baad target bilkul ruk jata hai, isliye view kabhi
  // idhar-udhar nahi hilta.
  if (focusObj) {
    focusObj.getWorldPosition(_focusTmp);
    controls.target.lerp(_focusTmp, 0.25);
  }
  // v4.2.2: labels zoom ke saath bade/chhote (camera distance se).
  if (galaxyModeOn || universeModeOn || systemMode) updateLabelSizes();
  controls.update();
  renderer.render(scene, camera);
})();
</script>
</body>
</html>
"""


# ------------------------------------------------------------------- server --

# --- v4.1: GLADE bulk galaxy catalog (2,966,448 galaxies) ---
# fetch_galaxy_catalog.py se bana data/glade/glade.db (SQLite) + meta.json.
# DB na ho to endpoints available:false dete hain — Galaxy Map tab bhi
# 46 famous galaxies ke saath kaam karta hai. Koi value invent nahi
# hoti: NULL distance -> -1 (JS edge shell par grey point), NULL B mag
# -> 99 (sabse faint). Tiers cumulative hain: 0=60k, 1=300k, 2=1M, 3=all.
GLADE_DIR = BASE / "data" / "glade"
GLADE_DB = GLADE_DIR / "glade.db"
try:
    GLADE_META = json.loads((GLADE_DIR / "meta.json").read_text()) \
        if (GLADE_DIR / "meta.json").is_file() else None
except Exception:
    GLADE_META = None


# --- v4.2 Track A: GLADE+ (~22.5M galaxies) — optional, alag folder ---
# data/gladeplus/gladeplus.db + meta.json + sky_tier0-4.bin (5 tiers,
# cumulative: 0=100k brightest, 1=500k, 2=2M, 3=8M, 4=rest). Folder na
# ho to GLADE+ "available": false — GLADE v2.4 fallback chalta rehta
# hai; koi fake row nahi banti. fetch_gladeplus.py se banta hai.
GLADEPLUS_DIR = BASE / "data" / "gladeplus"
GLADEPLUS_DB = GLADEPLUS_DIR / "gladeplus.db"
GLADEPLUS_TIERS = 5
try:
    GLADEPLUS_META = json.loads((GLADEPLUS_DIR / "meta.json").read_text()) \
        if (GLADEPLUS_DIR / "meta.json").is_file() else None
except Exception:
    GLADEPLUS_META = None


# ------------------------------------------------- v4.3 Track B: belts ---
# MPCORB se bane belt data files (build_belts.py). Na hon to endpoints
# 404 dete hain — viewer bina belts ke bhi chalta hai (toggle par
# warning). Members table: 84-byte records, ascending rec_idx order.
BELTS_DIR = BASE / "data" / "asteroids"
try:
    BELTS_META = json.loads((BELTS_DIR / "belts_meta.json").read_text()) \
        if (BELTS_DIR / "belts_meta.json").is_file() else None
except Exception:
    BELTS_META = None


def _packed_epoch_jd(packed):
    """MPC packed epoch (5 chars, .0 TT) -> Julian Date (TT)."""
    def _val(ch):
        if "1" <= ch <= "9":
            return ord(ch) - ord("0")
        return ord(ch) - ord("A") + 10
    century = {"I": 1800, "J": 1900, "K": 2000, "L": 2100}[packed[0]]
    y = century + int(packed[1:3])
    m = _val(packed[3])
    d = _val(packed[4])
    if m <= 2:
        y -= 1
        m += 12
    a = y // 100
    b = 2 - a + a // 4
    return (math.floor(365.25 * (y + 4716))
            + math.floor(30.6001 * (m + 1)) + d + b - 1524.5)


def _belt_binary(name):
    """belt_main.bin / belt_kuiper.bin ke bytes, ya None (file nahi hai)."""
    if name not in ("main", "kuiper"):
        return None
    p = BELTS_DIR / ("belt_main.bin" if name == "main"
                     else "belt_kuiper.bin")
    return p.read_bytes() if p.is_file() else None


def _resolve_catalog(name):
    """'glade' | 'gladeplus' (sirf jab uska DB maujood ho), warna None."""
    if name == "gladeplus" and GLADEPLUS_DB.is_file():
        return "gladeplus"
    if name in (None, "", "glade") and GLADE_DB.is_file():
        return "glade"
    if name == "gladeplus":
        return None
    if name in (None, "", "glade"):
        return None
    return None  # unknown catalog name — kabhi silently glade na bane


def _catalog_db(catalog):
    """Catalog ke liye SQLite connection, ya None (DB nahi hai)."""
    cat = _resolve_catalog(catalog)
    if cat == "gladeplus":
        return sqlite3.connect(str(GLADEPLUS_DB))
    if cat == "glade":
        return sqlite3.connect(str(GLADE_DB))
    return None


def _glade_db():
    if not GLADE_DB.is_file():
        return None
    return sqlite3.connect(str(GLADE_DB))


def _catalog_meta_dict(meta):
    if meta is None:
        return {"available": False}
    return {"available": True,
            "source": meta.get("source"),
            "galaxies": meta.get("galaxies"),
            "with_dist": meta.get("with_dist"),
            "with_b": meta.get("with_b"),
            "tiers": meta.get("tiers"),
            "built": meta.get("built")}


def _glade_meta():
    # v4.2 Track A: "catalogs" me DONO catalogs ki availability sach-sach;
    # top-level fields pehle jaise GLADE v2.4 ke hain (purana JS waisa hi
    # chale — bulkMeta.available / bulkMeta.tiers).
    cats = {"glade": _catalog_meta_dict(GLADE_META),
            "gladeplus": _catalog_meta_dict(GLADEPLUS_META)}
    if GLADE_META is None and GLADEPLUS_META is None:
        return {"available": False,
                "catalogs": cats,
                "note": "Bulk catalog nahi mila — data/glade/glade.db "
                        "banane ke liye: python fetch_galaxy_catalog.py"}
    return {"available": True,
            "source": GLADE_META.get("source"),
            "galaxies": GLADE_META.get("galaxies"),
            "with_dist": GLADE_META.get("with_dist"),
            "with_b": GLADE_META.get("with_b"),
            "tiers": GLADE_META.get("tiers"),
            "built": GLADE_META.get("built"),
            "catalogs": cats,
            "note": "No-distance galaxies map edge par hain (nominal "
                    "depth) — real depth nahi; type 'Unknown' — GLADE me "
                    "morphology nahi hai."}


def _sky_binary(tier, catalog="glade"):
    """tier<=N galaxies — binary: uint32 count, phir Float32[ra, dec,
    dist_mly, b] x n, phir Uint32 ids x n. dist_mly NULL -> -1, b NULL
    -> 99. dist_mly DB me PEHLE SE million light-years me hai (d_L Mpc
    x 3.26156) — JS use seedha Mly samajhta hai, dobara convert nahi.
    Precomputed sky_tier{N}.bin se serve hota hai (DB query
    tier 3 par ~60 s leti thi — ab file read ~0.1 s); file na ho to DB
    fallback. v4.2 Track A: catalog="gladeplus" par data/gladeplus/
    ke bins (5 tiers) serve hote hain."""
    cat = _resolve_catalog(catalog)
    if cat is None:
        return None
    pre = (GLADEPLUS_DIR if cat == "gladeplus" else GLADE_DIR) / ("sky_tier%d.bin" % tier)
    if pre.is_file():
        return pre.read_bytes()
    db = _catalog_db(cat)
    if db is None:
        return None
    rows = db.execute(
        "SELECT id, ra, dec, COALESCE(dist_mly, -1), COALESCE(b_mag, 99) "
        "FROM galaxies WHERE tier <= ? ORDER BY tier, (b_mag IS NULL), b_mag",
        (tier,)).fetchall()
    db.close()
    n = len(rows)
    arr = np.array(rows, dtype=np.float64)
    data = np.empty((n, 4), dtype=np.float32)
    data[:, 0] = arr[:, 1]
    data[:, 1] = arr[:, 2]
    data[:, 2] = arr[:, 3]
    data[:, 3] = arr[:, 4]
    ids = arr[:, 0].astype(np.uint32)
    return (np.uint32(n).tobytes() + data.tobytes() + ids.tobytes())


_GLADE_COLS = ("id", "pgc", "name", "name_gwgc", "name_leda",
               "name_2mass", "name_sdss", "ra", "dec", "dist_mpc",
               "dist_mly", "z", "b_mag", "j_mag", "k_mag", "b_abs",
               "flag2", "tier")


def _glade_galaxy(gid, catalog="glade"):
    db = _catalog_db(catalog)
    if db is None:
        return None
    row = db.execute(
        "SELECT " + ", ".join(_GLADE_COLS) + " FROM galaxies WHERE id = ?",
        (gid,)).fetchone()
    db.close()
    return dict(zip(_GLADE_COLS, row)) if row else None


def _glade_search(q, limit=20, catalog="glade"):
    """Name search — priority: PGC exact (numeric) > exact name > prefix
    (max 10, taaki contains ko jagah mile) > contains. 'NGC 4736' ->
    'NGC4736' exact match (GLADE names me space nahi hota).
    v4.2 Track A: catalog="gladeplus" par GLADE+ DB me dhoondhta hai."""
    db = _catalog_db(catalog)
    if db is None:
        return []
    q = (q or "").strip()
    if len(q) < 2:
        return []
    q2 = q.replace(" ", "")
    out, seen = [], set()

    def add(rows):
        for r in rows:
            if r[0] not in seen:
                out.append({"id": r[0], "name": r[1], "b_mag": r[2]})
                seen.add(r[0])
            if len(out) >= limit:
                return True
        return False

    if q.isdigit():
        if add(db.execute(
                "SELECT id, name, b_mag FROM galaxies WHERE pgc = ? LIMIT ?",
                (int(q), limit)).fetchall()):
            db.close()
            return out
    # Exact name (space wala aur space hata kar — dono).
    for qq in (q, q2):
        if add(db.execute(
                "SELECT id, name, b_mag FROM galaxies WHERE name = ? "
                "LIMIT ?", (qq, limit)).fetchall()):
            db.close()
            return out
    # Prefix — max 10, taaki contains results (jaise NGC4736) dab na jayein.
    add(db.execute(
        "SELECT id, name, b_mag FROM galaxies WHERE name LIKE ? "
        "ORDER BY (b_mag IS NULL), b_mag LIMIT 10", (q + "%",)).fetchall())
    if q2 != q:
        add(db.execute(
            "SELECT id, name, b_mag FROM galaxies WHERE name LIKE ? "
            "ORDER BY (b_mag IS NULL), b_mag LIMIT 10", (q2 + "%",)).fetchall())
    if len(out) < limit:
        add(db.execute(
            "SELECT id, name, b_mag FROM galaxies WHERE name LIKE ? "
            "ORDER BY (b_mag IS NULL), b_mag LIMIT ?", ("%" + q + "%", limit)).fetchall())
    db.close()
    return out[:limit]


def _sky_box(ra0, ra1, dec0, dec1, limit=500, catalog="glade"):
    """RA/Dec box ke andar ki galaxies (nearby ke liye). RA wrap
    (ra0 > ra1, 0 deg ke paar) handle hota hai.
    v4.2 Track A: catalog="gladeplus" par GLADE+ DB se."""
    db = _catalog_db(catalog)
    if db is None:
        return []
    where = "dec BETWEEN ? AND ? AND "
    args = [dec0, dec1]
    if ra0 <= ra1:
        where += "ra BETWEEN ? AND ?"
        args += [ra0, ra1]
    else:
        where += "(ra >= ? OR ra <= ?)"
        args += [ra0, ra1]
    rows = db.execute(
        "SELECT id, name, ra, dec, dist_mly, b_mag FROM galaxies WHERE "
        + where + " ORDER BY (b_mag IS NULL), b_mag LIMIT ?", args + [limit]).fetchall()
    db.close()
    return [{"id": r[0], "name": r[1], "ra": r[2], "dec": r[3],
             "dist_mly": r[4], "b_mag": r[5]} for r in rows]


# --- v4.2 Track A: cone (coordinate) search ---
def _sky_cone(catalog, ra, dec, radius, dist_min=None, dist_max=None,
              z_min=None, z_max=None, limit=500):
    """(ra, dec) ke aas-paas `radius` deg ke andar ki galaxies —
    brightest first, max `limit`. RA wrap (0/360) aur poles handle hote
    hain: pehle SQL se bounding box (RA half-width dec ke cos se
    chauda, pole ke paas poora 360), phir Python me great-circle
    angular separation se exact filter. dist (Mly) / z filter lage hon
    to NULL wali rows bahar (filter ka matlab hi range hai). Values
    yahan assume ki jati hain ke handler ne validate kar li hain
    (ra 0-360, dec -90..90, 0 < radius <= 90)."""
    db = _catalog_db(catalog)
    if db is None:
        return []
    dec_lo = max(-90.0, dec - radius)
    dec_hi = min(90.0, dec + radius)
    cosd = max(math.cos(math.radians(dec)), 0.05)
    ra_half = min(180.0, radius / cosd)
    where = "dec BETWEEN ? AND ? AND "
    args = [dec_lo, dec_hi]
    ra_lo, ra_hi = ra - ra_half, ra + ra_half
    if ra_lo >= 0 and ra_hi <= 360:
        where += "ra BETWEEN ? AND ?"
        args += [ra_lo, ra_hi]
    elif ra_lo < 0 and ra_hi <= 360:
        where += "(ra >= ? OR ra <= ?)"
        args += [ra_lo + 360.0, ra_hi]
    elif ra_lo >= 0 and ra_hi > 360:
        where += "(ra >= ? OR ra <= ?)"
        args += [ra_lo, ra_hi - 360.0]
    else:  # pole ke bilkul paas — poora RA range
        where += "1"
    if dist_min is not None:
        where += " AND dist_mly >= ?"
        args.append(dist_min)
    if dist_max is not None:
        where += " AND dist_mly <= ?"
        args.append(dist_max)
    if z_min is not None:
        where += " AND z >= ?"
        args.append(z_min)
    if z_max is not None:
        where += " AND z <= ?"
        args.append(z_max)
    # Box thoda bada bhi ho sakta hai (RA half-width cos se) — isliye
    # candidate limit 4x rakhte hain, exact cone filter ke baad limit.
    rows = db.execute(
        "SELECT id, name, ra, dec, dist_mly, b_mag FROM galaxies WHERE "
        + where + " ORDER BY (b_mag IS NULL), b_mag LIMIT ?",
        args + [limit * 4]).fetchall()
    db.close()
    ra_r, dec_r = math.radians(ra), math.radians(dec)
    sin_d, cos_d = math.sin(dec_r), math.cos(dec_r)
    out = []
    for r in rows:
        rr, dd = math.radians(r[2]), math.radians(r[3])
        cos_sep = (sin_d * math.sin(dd)
                   + cos_d * math.cos(dd) * math.cos(rr - ra_r))
        sep = math.degrees(math.acos(max(-1.0, min(1.0, cos_sep))))
        if sep <= radius + 1e-9:
            out.append({"id": r[0], "name": r[1], "ra": r[2], "dec": r[3],
                        "dist_mly": r[4], "b_mag": r[5]})
        if len(out) >= limit:
            break
    return out


# --- v4.3 Track A: bulk asteroids (MPCORB) ---
# data/asteroids/asteroids.db + meta.json + sky_tier0-3.bin, banane ke
# liye: python build_asteroids.py (track-a). Folder na ho to endpoints
# available:false / 404 dete hain — baaki viewer jaise ka waisa chalta
# hai. Tiers cumulative hain, brightest-first by H: 0=100k, 1=500k,
# 2=1M, 3=all (~1,597,395). Bin format GLADE jaisa hi: uint32 count,
# phir Float32[x, y, z, H] (H NULL -> 99), phir Uint32 ids.
# x, y, z = heliocentric ecliptic AU, har object ke apne epoch par
# (dominant epoch 2026-06-09, JD 2461200.5, packed K2669).
# Diameter: sirf 24 famous asteroids ka real hai (JPL SBDB); baaki
# NULL — detail endpoint H se estimate deta hai (albedo 0.14, labelled
# "(estimate)"). disc_year = arc-start (pehli observation), formal
# discovery year nahi; disc_by hamesha NULL (MPCORB me discoverer
# hota hi nahi).
ASTEROIDS_DIR = BASE / "data" / "asteroids"
ASTEROIDS_DB = ASTEROIDS_DIR / "asteroids.db"
ASTEROID_TIERS = [100000, 500000, 1000000, 1597395]  # cumulative; tier3 = all
try:
    ASTEROIDS_META = json.loads((ASTEROIDS_DIR / "meta.json").read_text()) \
        if (ASTEROIDS_DIR / "meta.json").is_file() else None
except Exception:
    ASTEROIDS_META = None


def _asteroids_db():
    if not ASTEROIDS_DB.is_file():
        return None
    return sqlite3.connect(str(ASTEROIDS_DB))


def _asteroids_meta():
    if ASTEROIDS_META is None:
        return {"available": False,
                "note": "Bulk asteroid catalog nahi mila — "
                        "data/asteroids banane ke liye: "
                        "python build_asteroids.py"}
    return {"available": True,
            "source": ASTEROIDS_META.get("source"),
            "objects": ASTEROIDS_META.get("objects"),
            "epoch": ASTEROIDS_META.get("epoch"),
            "epoch_jd": ASTEROIDS_META.get("epoch_jd"),
            "tiers": ASTEROIDS_META.get("tiers"),
            "with_diameter": ASTEROIDS_META.get("with_diameter"),
            "built": ASTEROIDS_META.get("built"),
            "note": "Positions heliocentric ecliptic AU, epoch "
                    + str(ASTEROIDS_META.get("epoch"))
                    + " ka snapshot — orbits aage badhti rehti hain."}


def _asteroid_xyz(a, e, i_deg, node_deg, peri_deg, M_deg):
    """Kepler solution -> heliocentric ecliptic (x, y, z) AU, J2000.
    Scalars ke liye hai (detail endpoint + DB fallback); build script
    me iska vectorized version hai."""
    Mr = math.radians(((M_deg + 180.0) % 360.0) - 180.0)
    E = Mr + e * math.sin(Mr)
    for _ in range(100):
        f = E - e * math.sin(E) - Mr
        if abs(f) < 1e-13:
            break
        E -= f / (1.0 - e * math.cos(E))
    x_orb = a * (math.cos(E) - e)
    y_orb = a * math.sqrt(1.0 - e * e) * math.sin(E)
    w = math.radians(peri_deg)
    O = math.radians(node_deg)
    ii = math.radians(i_deg)
    cw, sw = math.cos(w), math.sin(w)
    cO, sO = math.cos(O), math.sin(O)
    ci, si = math.cos(ii), math.sin(ii)
    x = (cw * cO - sw * sO * ci) * x_orb + (-sw * cO - cw * sO * ci) * y_orb
    y = (cw * sO + sw * cO * ci) * x_orb + (-sw * sO + cw * cO * ci) * y_orb
    z = (sw * si) * x_orb + (cw * si) * y_orb
    return x, y, z


def _asteroid_binary(tier):
    """tier<=N asteroids — binary: uint32 count, phir Float32[x, y, z,
    H] x n, phir Uint32 ids x n. Precomputed sky_tier{N}.bin se serve
    hota hai; file na ho to DB fallback (vectorized Kepler)."""
    tier = max(0, min(3, tier))
    pre = ASTEROIDS_DIR / ("sky_tier%d.bin" % tier)
    if pre.is_file():
        return pre.read_bytes()
    db = _asteroids_db()
    if db is None:
        return None
    n = ASTEROID_TIERS[tier]
    rows = db.execute(
        "SELECT id, a, e, i, node, peri, M, COALESCE(H, 99) FROM asteroids "
        "WHERE id <= ? ORDER BY id", (n,)).fetchall()
    db.close()
    if not rows:
        return None
    arr = np.array(rows, dtype=np.float64)
    ids = arr[:, 0].astype(np.uint32)
    a, e = arr[:, 1], arr[:, 2]
    M = np.deg2rad(np.mod(arr[:, 6] + 180.0, 360.0) - 180.0)
    E = M + e * np.sin(M)
    for _ in range(100):
        f = E - e * np.sin(E) - M
        if np.max(np.abs(f)) < 1e-13:
            break
        E = E - f / (1.0 - e * np.cos(E))
    x_orb = a * (np.cos(E) - e)
    y_orb = a * np.sqrt(1.0 - e * e) * np.sin(E)
    w = np.deg2rad(arr[:, 5])
    O = np.deg2rad(arr[:, 4])
    ii = np.deg2rad(arr[:, 3])
    cw, sw = np.cos(w), np.sin(w)
    cO, sO = np.cos(O), np.sin(O)
    ci, si = np.cos(ii), np.sin(ii)
    x = (cw * cO - sw * sO * ci) * x_orb + (-sw * cO - cw * sO * ci) * y_orb
    y = (cw * sO + sw * cO * ci) * x_orb + (-sw * sO + cw * cO * ci) * y_orb
    z = (sw * si) * x_orb + (cw * si) * y_orb
    data = np.empty((len(rows), 4), dtype=np.float32)
    data[:, 0] = x
    data[:, 1] = y
    data[:, 2] = z
    data[:, 3] = arr[:, 7]
    return (np.uint32(len(rows)).tobytes() + data.tobytes()
            + ids.tobytes())


_ASTEROID_COLS = ("id", "designation", "name", "a", "e", "i", "node",
                  "peri", "M", "epoch", "H", "diam_km", "diam_src",
                  "disc_year", "disc_by")


# v4.3.1: the 24 asteroids with REAL SBDB diameters — the "real" set that
# stays visible when the bulk layer is removed. has_globe = already a
# first-class 3D body in the viewer (9 of them); JS draws markers only
# for the other 15.
_AST_REAL_GLOBES = {"1", "4", "433", "951", "243", "25143", "253",
                    "162173", "101955"}

def _asteroids_real():
    db = _asteroids_db()
    if db is None:
        return []
    rows = db.execute(
        "SELECT id, designation, name, H, diam_km, a, e, i, node, peri, M "
        "FROM asteroids WHERE diam_km IS NOT NULL ORDER BY name").fetchall()
    db.close()
    out = []
    for r in rows:
        x, y, z = _asteroid_xyz(r[5], r[6], r[7], r[8], r[9], r[10])
        out.append({"id": r[0], "designation": r[1], "name": r[2],
                    "H": r[3], "diam_km": r[4], "x": x, "y": y, "z": z,
                    "has_globe": r[1] in _AST_REAL_GLOBES})
    return out


def _asteroid(aid):
    db = _asteroids_db()
    if db is None:
        return None
    row = db.execute(
        "SELECT " + ", ".join(_ASTEROID_COLS)
        + " FROM asteroids WHERE id = ?", (aid,)).fetchone()
    db.close()
    if not row:
        return None
    d = dict(zip(_ASTEROID_COLS, row))
    x, y, z = _asteroid_xyz(d["a"], d["e"], d["i"], d["node"],
                            d["peri"], d["M"])
    d["x"], d["y"], d["z"] = x, y, z
    d["r_au"] = math.sqrt(x * x + y * y + z * z)
    d["period_days"] = (d["a"] ** 1.5) * 365.25 if d["a"] else None
    # H-based diameter estimate — sirf tab jab real value na ho; albedo
    # 0.14 maana gaya hai aur UI "(estimate)" label dikhata hai.
    d["diam_est_km"] = None
    if d["diam_km"] is None and d["H"] is not None:
        d["diam_est_km"] = round(
            1329.0 / math.sqrt(0.14) * (10.0 ** (-d["H"] / 5.0)), 3)
    d["epoch_str"] = "2026-06-09" if abs(d["epoch"] - 2461200.5) < 0.01 \
        else None
    return d


def _asteroid_search(q, limit=12):
    """Designation / name search — priority: number exact > designation
    exact > name exact > designation prefix > name prefix > contains.
    Brightest-first (H) ordering."""
    db = _asteroids_db()
    if db is None:
        return []
    q = (q or "").strip()
    if len(q) < 2:
        db.close()
        return []
    out, seen = [], set()

    def add(rows):
        for r in rows:
            if r[0] not in seen:
                out.append({"id": r[0], "designation": r[1],
                            "name": r[2], "H": r[3]})
                seen.add(r[0])
            if len(out) >= limit:
                return True
        return False

    qnum = q.strip("()").strip()
    if qnum.isdigit():
        if add(db.execute(
                "SELECT id, designation, name, H FROM asteroids "
                "WHERE designation = ? LIMIT ?", (qnum, limit)).fetchall()):
            db.close()
            return out
    for qq in (q, q.replace(" ", "")):
        if add(db.execute(
                "SELECT id, designation, name, H FROM asteroids "
                "WHERE designation = ? OR name = ? LIMIT ?",
                (qq, qq, limit)).fetchall()):
            db.close()
            return out
    add(db.execute(
        "SELECT id, designation, name, H FROM asteroids "
        "WHERE designation LIKE ? ORDER BY (H IS NULL), H LIMIT 10",
        (q + "%",)).fetchall())
    add(db.execute(
        "SELECT id, designation, name, H FROM asteroids "
        "WHERE name LIKE ? ORDER BY (H IS NULL), H LIMIT 10",
        (q + "%",)).fetchall())
    if len(out) < limit:
        add(db.execute(
            "SELECT id, designation, name, H FROM asteroids "
            "WHERE name LIKE ? ORDER BY (H IS NULL), H LIMIT ?",
            ("%" + q + "%", limit)).fetchall())
    db.close()
    return out[:limit]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass  # terminal saaf rakho

    def _send(self, code, ctype, data):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        try:
            if path in ("/", "/index.html"):
                self._send(200, "text/html; charset=utf-8", PAGE.encode("utf-8"))
            elif path == "/api/planets":
                self._send(200, "application/json", PLANETS_JSON)
            elif path == "/api/cosmos":
                self._send(200, "application/json", COSMOS_JSON)
            elif path == "/api/nebulae":
                # v4.2 Track B — 14 famous nebulae (verified catalog data).
                self._send(200, "application/json", NEBULAE_JSON)
            elif path == "/api/cosmicweb":
                # v4.2 Track B — SCHEMATIC cosmic web (known positions se).
                self._send(200, "application/json", COSMIC_WEB_JSON)
            elif path == "/api/sky_meta":
                self._send(200, "application/json",
                           json.dumps(_glade_meta()).encode())
            elif path == "/api/sky":
                q = parse_qs(urlparse(self.path).query)
                catalog = q.get("catalog", ["glade"])[0]
                try:
                    tier = int(q.get("tier", ["0"])[0])
                except ValueError:
                    tier = 0
                # v4.2 Track A: GLADE+ ke 5 tiers (0-4), GLADE v2.4 ke 4 (0-3)
                tier = max(0, min(4 if catalog == "gladeplus" else 3, tier))
                data = _sky_binary(tier, catalog)
                if data is None:
                    self._send(404, "text/plain",
                               b"no such catalog - run fetch_galaxy_catalog.py")
                else:
                    self._send(200, "application/octet-stream", data)
            elif path.startswith("/api/galaxy/"):
                try:
                    gid = int(path[len("/api/galaxy/"):])
                except ValueError:
                    self._send(404, "text/plain", b"bad galaxy id")
                    return
                # v4.2 Track A: ?catalog=gladeplus se GLADE+ ki detail
                catalog = parse_qs(urlparse(self.path).query).get(
                    "catalog", ["glade"])[0]
                row = _glade_galaxy(gid, catalog)
                if row is None:
                    self._send(404, "text/plain", b"unknown galaxy")
                    return
                self._send(200, "application/json",
                           json.dumps(row).encode())
            elif path == "/api/galaxy_search":
                q = parse_qs(urlparse(self.path).query)
                if q.get("catalog", ["glade"])[0] == "gladeplus" \
                        and _resolve_catalog("gladeplus") is None:
                    self._send(404, "text/plain",
                               b"no such catalog - run fetch_gladeplus.py")
                    return
                try:
                    limit = int(q.get("limit", ["20"])[0])
                except ValueError:
                    limit = 20
                self._send(200, "application/json",
                           json.dumps(_glade_search(
                               q.get("q", [""])[0],
                               max(1, min(50, limit)),
                               q.get("catalog", ["glade"])[0])).encode())
            elif path == "/api/sky_box":
                q = parse_qs(urlparse(self.path).query)
                if q.get("catalog", ["glade"])[0] == "gladeplus" \
                        and _resolve_catalog("gladeplus") is None:
                    self._send(404, "text/plain",
                               b"no such catalog - run fetch_gladeplus.py")
                    return
                try:
                    ra0 = float(q.get("ra0", ["0"])[0])
                    ra1 = float(q.get("ra1", ["360"])[0])
                    dec0 = float(q.get("dec0", ["-90"])[0])
                    dec1 = float(q.get("dec1", ["90"])[0])
                    limit = int(q.get("max", ["500"])[0])
                except ValueError:
                    self._send(400, "text/plain", b"bad box")
                    return
                self._send(200, "application/json",
                           json.dumps(_sky_box(ra0, ra1, dec0, dec1,
                                               max(1, min(2000, limit)),
                                               q.get("catalog", ["glade"])[0])).encode())
            elif path == "/api/sky_cone":
                # v4.2 Track A: coordinate (cone) search. Params: ra
                # (deg 0-360), dec (deg -90..90), radius (deg 0-90),
                # optional dist_min/dist_max (Mly), z_min/z_max.
                # Bad input -> 400 plain message, kabhi crash nahi.
                q = parse_qs(urlparse(self.path).query)

                def _cone_float(name):
                    v = q.get(name, [None])[0]
                    if v is None:
                        return None
                    try:
                        return float(v)
                    except ValueError:
                        return "bad"

                ra = _cone_float("ra")
                dec = _cone_float("dec")
                radius = _cone_float("radius")
                dmin = _cone_float("dist_min")
                dmax = _cone_float("dist_max")
                zmin = _cone_float("z_min")
                zmax = _cone_float("z_max")
                bad = None
                if ra == "bad" or dec == "bad" or radius == "bad" \
                        or dmin == "bad" or dmax == "bad" \
                        or zmin == "bad" or zmax == "bad":
                    bad = "bad cone: numbers only"
                elif ra is None or dec is None or radius is None:
                    bad = "bad cone: ra, dec and radius are required"
                elif not (0 <= ra <= 360):
                    bad = "bad cone: ra must be 0-360"
                elif not (-90 <= dec <= 90):
                    bad = "bad cone: dec must be -90..90"
                elif not (0 < radius <= 90):
                    bad = "bad cone: radius must be 0-90"
                elif dmin is not None and dmax is not None and dmin > dmax:
                    bad = "bad cone: dist_min must be <= dist_max"
                elif zmin is not None and zmax is not None and zmin > zmax:
                    bad = "bad cone: z_min must be <= z_max"
                if bad is not None:
                    self._send(400, "text/plain", bad.encode())
                    return
                catalog = q.get("catalog", ["glade"])[0]
                if catalog not in ("glade", "gladeplus"):
                    self._send(400, "text/plain",
                               b"bad cone: unknown catalog")
                    return
                if _resolve_catalog(catalog) is None:
                    self._send(404, "text/plain",
                               b"no such catalog - run fetch_galaxy_catalog.py")
                    return
                self._send(200, "application/json",
                           json.dumps(_sky_cone(
                               catalog, ra, dec, radius, dmin, dmax,
                               zmin, zmax)).encode())
            elif path == "/api/asteroids_meta":
                # v4.3 Track A — bulk asteroid catalog availability.
                self._send(200, "application/json",
                           json.dumps(_asteroids_meta()).encode())
            elif path == "/api/asteroids_real":
                # v4.3.1 — the 24 asteroids with real SBDB diameters.
                self._send(200, "application/json",
                           json.dumps(_asteroids_real()).encode())
            elif path == "/api/asteroids":
                # v4.3 Track A — binary tiers (?tier=0..3, GLADE format).
                q = parse_qs(urlparse(self.path).query)
                try:
                    tier = int(q.get("tier", ["0"])[0])
                except ValueError:
                    tier = 0
                data = _asteroid_binary(max(0, min(3, tier)))
                if data is None:
                    self._send(404, "text/plain",
                               b"no asteroid catalog - run build_asteroids.py")
                else:
                    self._send(200, "application/octet-stream", data)
            elif path.startswith("/api/asteroid/"):
                # v4.3 Track A — ek asteroid ki poori detail.
                try:
                    aid = int(path[len("/api/asteroid/"):])
                except ValueError:
                    self._send(404, "text/plain", b"bad asteroid id")
                    return
                row = _asteroid(aid)
                if row is None:
                    self._send(404, "text/plain", b"unknown asteroid")
                    return
                self._send(200, "application/json",
                           json.dumps(row).encode())
            elif path == "/api/asteroid_search":
                # v4.3 Track A — designation / name search.
                q = parse_qs(urlparse(self.path).query)
                try:
                    limit = int(q.get("limit", ["12"])[0])
                except ValueError:
                    limit = 12
                self._send(200, "application/json",
                           json.dumps(_asteroid_search(
                               q.get("q", [""])[0],
                               max(1, min(50, limit)))).encode())
            elif path == "/api/belts_meta":
                # v4.3 Track B: belt counts/ranges/epoch (belts_meta.json).
                if BELTS_META is None:
                    self._send(404, "text/plain",
                               b"no belt data - run build_belts.py (v4.3 Track B)")
                else:
                    self._send(200, "application/json",
                               json.dumps(BELTS_META).encode())
            elif path.startswith("/api/belt/"):
                # v4.3 Track B: belt point bins (binary, Track A format:
                # uint32 count + Float32[x,y,z,H] + Uint32 rec_idx).
                data = _belt_binary(path[len("/api/belt/"):])
                if data is None:
                    self._send(404, "text/plain",
                               b"no belt data - run build_belts.py (v4.3 Track B)")
                else:
                    self._send(200, "application/octet-stream", data)
            elif path.startswith("/galaxytexture4k/"):
                parts = path[len("/galaxytexture4k/"):].split("/", 1)
                if len(parts) != 2:
                    self._send(404, "text/plain", b"not found")
                    return
                try:
                    self._send(200, "image/jpeg",
                               _galaxy_jpeg(parts[0], parts[1], hi=True))
                except ValueError:
                    self._send(404, "text/plain", b"unknown galaxy")
            elif path.startswith("/galaxytexture/"):
                parts = path[len("/galaxytexture/"):].split("/", 1)
                if len(parts) != 2:
                    self._send(404, "text/plain", b"not found")
                    return
                try:
                    self._send(200, "image/jpeg",
                               _galaxy_jpeg(parts[0], parts[1], hi=False))
                except ValueError:
                    self._send(404, "text/plain", b"unknown galaxy")
            elif path.startswith("/texture/"):
                fname = path[len("/texture/"):]
                if fname not in BY_FILE and fname != "__earth__" \
                        and fname != "__moon__" and fname != "__sun__" \
                        and fname not in SOLAR_FILES and fname not in DWARF_FILES \
                        and fname not in ASTEROID_FILES \
                        and not _is_star_tex(fname):
                    self._send(404, "text/plain", b"unknown planet")
                    return
                self._send(200, "image/jpeg", texture_for_file(fname))
            elif path.startswith("/texture4k/"):
                fname = path[len("/texture4k/"):]
                if fname not in BY_FILE and fname != "__earth__" \
                        and fname != "__moon__" and fname != "__sun__" \
                        and fname not in SOLAR_FILES and fname not in DWARF_FILES \
                        and fname not in ASTEROID_FILES \
                        and not _is_star_tex(fname):
                    self._send(404, "text/plain", b"unknown planet")
                    return
                self._send(200, "image/jpeg",
                           texture_for_file(fname, hi=True))
            elif path.startswith("/realimg/"):
                # v4.3 Track D: real spacecraft photo for the detail
                # panel (data/real_textures/<name>_photo.jpg). Only
                # files listed in AST_PHOTOS are served — no free
                # directory read, no hotlink to an outside site.
                fname = unquote(path[len("/realimg/"):])
                if fname not in AST_PHOTOS.values():
                    self._send(404, "text/plain", b"unknown photo")
                    return
                fpath = REAL_TEX_DIR / fname
                if not fpath.is_file():
                    self._send(404, "text/plain", b"photo not on disk")
                    return
                self._send(200, "image/jpeg", fpath.read_bytes())
            elif path.startswith("/moontexture/"):
                name = unquote(path[len("/moontexture/"):])
                if not name:
                    self._send(404, "text/plain", b"unknown moon")
                    return
                q = parse_qs(urlparse(self.path).query)
                parent = q.get("parent", [""])[0]
                try:
                    size = int(q.get("size", ["1024"])[0])
                except ValueError:
                    size = 1024
                if size not in (1024, 2048, 4096):
                    size = 1024
                self._send(200, "image/jpeg",
                           _moon_texture_jpeg(name, parent, size))
            elif path.startswith("/vendor/"):
                f = (VENDOR / path[len("/vendor/"):]).resolve()
                if VENDOR not in f.parents or not f.is_file():
                    self._send(404, "text/plain", b"not found")
                    return
                self._send(200, "application/javascript", f.read_bytes())
            else:
                self._send(404, "text/plain", b"not found")
        except Exception as exc:  # noqa: BLE001
            self._send(500, "text/plain", f"error: {exc}".encode())


def main():
    port = 8000
    while True:
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            port += 1
    print(f"Exoplanet 3D Viewer — saare {len(BY_FILE) + 1} planets (Earth + {len(BY_FILE)} exoplanets)", flush=True)
    print(f"Browser me kholo:  http://127.0.0.1:{port}", flush=True)
    print("Band karne ke liye Ctrl+C dabao.", flush=True)
    srv.serve_forever()


if __name__ == "__main__":
    main()

# lhist_tab.py: exp024's tool over the ledger's R histograms (analysis session, 2026-11-28; EXPLOG "exp024" 06a5c09 as
# amended by "exp024 amendment" e88b38e, which governs; settled by the reviewer in 353b29b). Descriptive: no predictions.
#   python tools/lhist_tab.py DIR [--checks] [--bad params|hist|rec|stamp|dirty3|srcdiff] [--nofig] [--ref022 DIR] [--ref020 DIR]
#   python tools/lhist_tab.py probe FILE ARM [--testJ N] [--nofig] [--bad hist|rec]   (the data checks and the code path on
#       a probe, writing beside it in lhist_probe/; its output is not a reading)
#   python tools/lhist_tab.py selftest [--bad sign|floor|overlap|phase|rate|pool|origin|noj|jrec|all|capshare|capfloor|capyr|reporigin]
# Review 2026-11-28 (notes/review/2026-11-28-lhist_tab.md, 6cac1f0) applied: cap - stock and born - stock are read against
# the stock with both origins pooled (point 2); the captured share has the floor (point 3); plants for the captured
# share's origin and floor, captures per year, the reproduction's origin and the pooled stock (point 4); the summaries
# the registration does not ask for are labelled the tool's (point 5).
# Writes DIR/analysis/: lhist_m2_channels.tsv, lhist_m3_records.tsv, lhist_m3_phases.tsv, lhist_m3b_rates.tsv,
# lhist_m4_records.tsv, and figs/ (Measure 1, two PNGs per run); the summary goes to stdout.
#
# Data. Each run's years[].ledgerHist record (src/world.js newLedgerHist / lhAdd / lhYearEnd, 3179cf3): years [from, to]
# (0-based year indices; label = index + 1, the labels jump_tab and the phases use), and per channel k and origin o
# (0 = captured itself, gsc 0; 1 = herd-born): h[k][o] = 20 counts, R bucket min(19, floor(20 R)); s[k][o] = [n, summed R,
# summed fear, summed R x fear]. Channels: walk (goat-days walking with the herder at midday), stock (the herd at each year
# end, goat-years), the events spooked, caught, ranOff, rejoined, refetched, and the flows cap, born, bornW, exIn, lostRun,
# lostNight, culled, died, exOut. The first record covers year index 9 alone; then every 10 years.
#
# Reading rules (amendment point 5):
# - A histogram (a channel, origin, seed and record or phase) is read only if n >= 20; else, and when empty, "not read".
#   Its mean R is summed R / n (exact, from s). Pooling over records sums counts, n and summed R.
# - Overlap = sum over buckets of min(a_k / n_a, b_k / n_b): 1 = the same distribution, 0 = disjoint. A difference or
#   overlap is read only when both its histograms are read. Each difference is the first named minus the second.
# - A per-bucket rate is read only where its denominator in that bucket is >= 20.
# - Records and phases: a 10-year record belongs to the phase that holds its middle year. The amendment writes it
#   "from + 4.5" on the record's from; this tool takes from and to as 0-based indices and compares the middle label
#   (from + to) / 2 + 1 = from + 5.5 with the phases' labels, so record index 400-409 (labels 401-410) has middle 405.5.
#   A phase a..b holds a middle m when a - 1 < m <= b, so the phases partition the records (a <= m <= b would leave a
#   half-year gap between b and b + 1). A record split 5 / 5 by a boundary (J or J + 100 ending in 5) goes to the later
#   phase; with the middle taken as index from + 4.5 it would go to the earlier one (selftest --bad phase). The record holding J (from + 1 <= J <= to + 1) is
#   also printed on its own.
# - Phases (prereg): J = jump_tab's establishment year as exp020 found it (jump_tab.herd_series(d, 100) after label 500,
#   jump_tab.jump at herd >= 100 held 400 years), from this batch's own year rows. A = 401..J, B = J+1..J+100,
#   C = J+101..last label. A seed with no J by the last label - 400: A runs to the end and the seed is named (exp020's
#   rule). J is printed beside the J the same function gives on exp022's run of the arm and seed (HPH20, HPH10) and
#   exp020's (HPH20 = REF, LOAD05), with --ref022 / --ref020.
#
# Measures (prereg; the amendment's points 1, 3, 4):
#  1. Figures per run (figs/): (a) herd (histHerd) and wild (hist - histHerd) R distributions by hist row, each column
#     normalised, with J; (b) each channel's R distribution by record and origin, each column normalised, records not read
#     left blank, with J.
#  2. Per seed and phase, each channel's pooled R distribution and mean, by origin (lhist_m2_channels.tsv; stdout: seeds
#     read, median (min to max) over them of the mean R).
#  3. Pairs: spooked - walk, ranOff - spooked, rejoined - ranOff, refetched - ranOff, lostRun - refetched, cap - stock,
#     born - stock; per record (lhist_m3_records.tsv) and per phase (lhist_m3_phases.tsv; stdout), the difference in means
#     and the overlap. The five event pairs are read by origin. cap - stock and born - stock are read with both origins
#     pooled on both sides (origin "all" in the tsvs; review point 2): the goats coming in against the herd they join.
#     Their per-origin rows (cap has origin 0 only, born origin 1 only) stay in the tsvs and stdout as descriptive. For HPH20 and LOAD05 the first five mean differences reproduce what exp020's
#     follow-up scored (amendment point 1): stdout prints them as a reproduction, in exp020's phases A = 401..J-100,
#     T = max(401, J-99)..J, B, C (ledger_tab.phases), records by the same middle-year rule, herd-born, median (min to max)
#     over seeds, beside the scored medians quoted from EXPLOG (exp020 follow-up, "Where the lost herd-born goats are
#     selected" and its LOAD05 paragraph). exp020's phases are year-exact; a 10-year record straddling a boundary moves
#     whole, so the reproduction need not be exact. The block is the tool's addition: it quotes both sets of medians
#     and does not judge them a match or a miss (review point 5).
#  3b. Per-bucket rates, per seed, phase and origin (lhist_m3b_rates.tsv; stdout: per bucket, median over the seeds read
#     and their count): ranOff / walk and lostRun / walk (per 1000 walking goat-days), lostRun / ranOff and
#     refetched / ranOff (per goat that ran off).
#  4. Herd and wild per record (lhist_m4_records.tsv): histHerd against hist - histHerd at the same hist rows, the rows whose
#     year lies in the record pooled the same way for both (2 rows per record at histPeriod 5, 1 at 10); their overlap and
#     difference in means (herd - wild; bucket-midpoint means, as jump_tab.mean_counts, since hist keeps no summed R); the
#     captured share of the stock (stock o0 n / stock n, ledgerHist; not read at stock n < 20, review point 3); captures
#     per year (cap n / the record's years; a count of events, no floor). stdout: per phase, the median over the phase's
#     read records per seed, then median (min to max) over seeds (the tool's summary, not registered); and the J record
#     per seed.
#     Measure 5 is dropped (amendment point 1).
# Checks (the tool stops on any; --checks prints them and stops):
#  - each run's parameters equal its job in tools/exp024.jsonl (every key=value), with logLedgerHist 1, logLedger off,
#    ledgerHistEvery 10, and recordEvery / histPeriod as runyears thins them (1 / 5 at 1600 years, 2 / 10 at 3200); every
#    stamp carries its seed, run name, and the commit and dirty flag the raw entry records for that seed (STAMPS); every
#    run reaches its registered length;
#  - year rows every recordEvery years to the last index; hist rows every histPeriod years;
#  - records: the first is 9-9, then each 10 years and following on, the last ending at the last index; in each, every
#    histogram's counts sum to its n;
#  - annual arms: each record's stock n equals the year rows' herded summed over its years;
#  - each hist row: histHerd R <= hist R in every bucket, and histHerd's count equals herded at that year's row;
#  - every record with middle label >= 401 lies in exactly one phase.
# --bad on the data (each must stop the tool): params (one run's herdPerHerder changed), hist (one histHerd bucket raised
# above hist), rec (the middle record dropped).
# The selftest (planted data) runs first; each of its bad cases must fail.
import glob, json, math, os, re, statistics, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jump_tab, ledger_tab

HERE = os.path.dirname(os.path.abspath(__file__))
CH = ["walk", "stock", "spooked", "caught", "ranOff", "rejoined", "refetched",
      "cap", "born", "bornW", "exIn", "lostRun", "lostNight", "culled", "died", "exOut"]
PAIRS = [("spooked", "walk"), ("ranOff", "spooked"), ("rejoined", "ranOff"), ("refetched", "ranOff"),
         ("lostRun", "refetched"), ("cap", "stock"), ("born", "stock")]
POOLED = [("cap", "stock"), ("born", "stock")]   # Measure 3 reads these with both origins pooled (review point 2)
RATES = [("ranOff", "walk", 1000), ("lostRun", "walk", 1000), ("lostRun", "ranOff", 1), ("refetched", "ranOff", 1)]
ARMS = {"HPH20": 1600, "HPH10": 3200, "LOAD05": 1600}
# The batch's stamps, by seed, as the raw entry records them (EXPLOG "exp024 results (raw)", 800a0a5, and its note
# 6b62d33), accepted as the reviewer's notes/review/2026-11-28-exp024-raw.md (ae40a6a) point 3 asks: s1-2 at 33100f0, s3 at
# 1ae0a57, s4-8 at 1ae0a57 dirty (tracked files outside src and runyears modified in the shared checkout). This accepts
# exactly this batch: a run whose commit or dirty flag is not its seed's entry stops the tool, so only 33100f0 and 1ae0a57
# pass, and dirty only on s4-8. For each commit the tool runs `git diff --quiet 3179cf3 <commit> -- src tools/runyears.mjs
# load.mjs` and stops unless it exits 0 (the code the prereg registered). --bad dirty3 marks HPH20 s3's stamp dirty;
# --bad srcdiff adds 3179cf3's parent, which differs in src, to the commits checked; --bad stamp gives LOAD05 s2 s4's entry.
STAMPS = {1: ("v0.1.0-436-g33100f0", False), 2: ("v0.1.0-436-g33100f0", False), 3: ("v0.1.0-437-g1ae0a57", False),
          **{s: ("v0.1.0-437-g1ae0a57-dirty", True) for s in range(4, 9)}}
CODE_AT = "3179cf3"; CODE_PATHS = ["src", "tools/runyears.mjs", "load.mjs"]
def stamp_hash(c):
    m = re.search(r"-g([0-9a-f]{7,40})(-dirty)?$", c or "")
    return m.group(1) if m else None
def code_same(h):
    r = subprocess.run(["git", "diff", "--quiet", CODE_AT, h, "--"] + CODE_PATHS, cwd=os.path.dirname(HERE))
    return r.returncode == 0
def check_code(bad=None):
    hs = sorted({stamp_hash(c) for c, _ in STAMPS.values()})
    if bad == "srcdiff": hs.append(CODE_AT + "~1")
    for h in hs:
        if h is None or not code_same(h): die(f"commit {h}: git diff {CODE_AT} {h} -- {' '.join(CODE_PATHS)} is not empty")
    return hs
FLOOR = 20
NB = 20
EVERY = 10
# exp020 follow-up, scored (EXPLOG, the table under "Where the lost herd-born goats are selected", and "Later phases" /
# "LOAD05" below it): herd-born medians over seeds. Keys: (arm, phase, step).
SCORED = {("HPH20", "A", "d1"): -0.0000, ("HPH20", "A", "d2"): +0.0000, ("HPH20", "A", "d3"): +0.0014,
          ("HPH20", "A", "d4"): -0.0034, ("HPH20", "A", "d7"): +0.0172,
          ("HPH20", "T", "d1"): +0.0013, ("HPH20", "T", "d2"): +0.0000, ("HPH20", "T", "d3"): +0.0011,
          ("HPH20", "T", "d4"): -0.0039, ("HPH20", "T", "d7"): +0.0273,
          ("HPH20", "B", "d1"): +0.0160, ("HPH20", "B", "d7"): +0.0307,
          ("HPH20", "C", "d1"): +0.0464, ("HPH20", "C", "d7"): +0.0698,
          ("LOAD05", "T", "d1"): +0.0071, ("LOAD05", "T", "d3"): +0.0008, ("LOAD05", "T", "d7"): +0.0070,
          ("LOAD05", "B", "d1"): +0.0078, ("LOAD05", "B", "d3"): +0.0001, ("LOAD05", "B", "d7"): +0.0105}
STEPS = [("d1", "spooked", "walk"), ("d2", "ranOff", "spooked"), ("d3", "rejoined", "ranOff"),
         ("d4", "refetched", "ranOff"), ("d7", "lostRun", "refetched")]

def die(m): print("check failed: " + m); sys.exit(1)
def params(d): return d.get("_parameters") or d.get("params") or {}

# ---- histograms: (counts[20], n, summed R or None) ----
def hz(): return [[0] * NB, 0, 0.0]
def lh_get(L, k, o, bad=None):
    if bad == "origin": o = 1 - o
    return [list(L["h"][k][o]), L["s"][k][o][0], L["s"][k][o][1]]
def addh(a, b):
    for i in range(NB): a[0][i] += b[0][i]
    a[1] += b[1]
    a[2] = None if a[2] is None or b[2] is None else a[2] + b[2]
    return a
def pooled(hs):
    t = hz()
    for h in hs: addh(t, h)
    return t
def ok(h, bad=None): return h is not None and h[1] >= (1 if bad == "floor" else FLOOR) and h[1] > 0
def mean(h, bad=None):
    if not ok(h, bad): return None
    if h[2] is not None: return h[2] / h[1]
    return jump_tab.mean_counts(h[0])
def diff(a, b, bad=None):
    x, y = mean(a, bad), mean(b, bad)
    if x is None or y is None: return None
    return y - x if bad == "sign" else x - y
def overlap(a, b, bad=None):
    if not (ok(a, bad) and ok(b, bad)): return None
    na, nb = sum(a[0]), sum(b[0])
    if bad == "overlap": return sum(min(x, y) for x, y in zip(a[0], b[0])) / max(na, nb)   # wrong: unnormalised
    return sum(min(x / na, y / nb) for x, y in zip(a[0], b[0]))
def rates(num, den, scale, bad=None):
    fl = 1 if bad == "rate" else FLOOR
    return [(num[0][i] / den[0][i] * scale) if den[0][i] >= fl else None for i in range(NB)]

# ---- records and phases ----
def mid_label(L, bad=None):
    f, t = L["years"]
    return f + 4.5 if bad == "phase" else (f + t) / 2 + 1
def phases(J, last, bad=None):
    if J is None: return {"A": (401, last - 400 if bad == "noj" else last)}
    ph = {"A": (401, J), "B": (J + 1, min(J + 100, last))}
    if J + 101 <= last: ph["C"] = (J + 101, last)
    return ph
def in_phase(recs, ph, bad=None):
    out = {p: [] for p in ph}
    for L in recs:
        m = mid_label(L, bad)
        for p, (a, b) in ph.items():
            if a - 1 < m <= b: out[p].append(L)
    return out
def jrec(recs, J, bad=None):
    if J is None: return None
    for L in recs:
        f, t = L["years"]
        if (f <= J <= t if bad == "jrec" else f + 1 <= J <= t + 1): return L
    return None
def hist_in(d, L, bad=None):
    f, t = L["years"]
    if bad == "pool": t += 5
    return [i for i, y in enumerate(d["histYears"]) if f <= y <= t]
def herd_wild(d, idx):
    H, W = hz(), hz(); H[2] = W[2] = None
    for i in idx:
        hh, ha = d["histHerd"]["R"][i], d["hist"]["R"][i]
        for k in range(NB): H[0][k] += hh[k]; W[0][k] += ha[k] - hh[k]
    H[1], W[1] = sum(H[0]), sum(W[0])
    return H, W
def lh_all(L, k, bad=None):
    if bad == "all" and k == "stock": return lh_get(L, k, 0)                              # wrong: the captured stock only
    return addh(lh_get(L, k, 0), lh_get(L, k, 1))
def pair_all(Ls, a, b, bad=None):
    A = pooled(lh_all(L, a, bad) for L in Ls); B = pooled(lh_all(L, b, bad) for L in Ls)
    return diff(A, B), overlap(A, B)
def capshare(L, bad=None):
    s0, s1 = L["s"]["stock"][0][0], L["s"]["stock"][1][0]; n = s0 + s1
    if n < (1 if bad == "capfloor" else FLOOR): return None
    return (s1 if bad == "capshare" else s0) / n
def capyr(L, bad=None):
    f, t = L["years"]
    return (L["s"]["cap"][0][0] + L["s"]["cap"][1][0]) / ((t - f) if bad == "capyr" else (t - f + 1))
def rep_steps(Ls, bad=None):
    o = 0 if bad == "reporigin" else 1                                                    # herd-born, as exp020 scored
    return {st: diff(pooled(lh_get(L, a, o) for L in Ls), pooled(lh_get(L, b, o) for L in Ls)) for st, a, b in STEPS}
def J_of(d):
    hs = [r for r in jump_tab.herd_series(d, 100) if r[0] > 500]
    return jump_tab.jump(hs, lambda v: v >= 100, 400)[0] if hs else None

def med(xs):
    xs = [x for x in xs if x is not None]
    return (statistics.median(xs), min(xs), max(xs), len(xs)) if xs else None
def fs(v, p=4): return "not read" if v is None else f"{v:+.{p}f}"
def fm(m, p=4, sign=True):
    if m is None: return "not read"
    f = (lambda x: f"{x:+.{p}f}") if sign else (lambda x: f"{x:.{p}f}")
    return f"{f(m[0])} ({f(m[1])} to {f(m[2])}; {m[3]})"

# ---- selftest ----
def selftest(bad=None):
    def H(c): return [list(c), sum(c), sum(n * (k + 0.5) / NB for k, n in enumerate(c))]
    a = H([20] + [0] * 19); b = H([0, 40] + [0] * 18); c = H([20, 20] + [0] * 18)
    e = H([40, 40] + [0] * 18)
    oa, ob, oc, oe = overlap(a, a, bad), overlap(a, b, bad), overlap(c, b, bad), overlap(a, e, bad)
    if None in (oa, ob, oc, oe) or abs(oa - 1) > 1e-12 or abs(ob) > 1e-12 or abs(oc - 0.5) > 1e-12 or abs(oe - 0.5) > 1e-12:
        sys.exit(f"selftest failed: overlap (same 1, disjoint 0, half 0.5, half at unequal n): {oa} {ob} {oc} {oe}")
    big = H([0, 0, 30] + [0] * 17); big2 = H([0, 0, 0, 0, 40] + [0] * 15)
    if abs(diff(big2, big, bad) - (4.5 / 20 - 2.5 / 20)) > 1e-12: sys.exit("selftest failed: sign (first named minus second)")
    h19 = H([19] + [0] * 19); h20 = H([20] + [0] * 19); h0 = H([0] * 20)
    if mean(h19, bad) is not None or mean(h20, bad) is None or mean(h0, bad) is not None or overlap(h19, h20, bad) is not None:
        sys.exit("selftest failed: floor (19 not read, 20 read, empty not read, a pair needs both)")
    r = rates(H([5, 5] + [0] * 18), H([19, 20] + [0] * 18), 1, bad)
    if r[0] is not None or r[1] != 0.25 or r[2] is not None: sys.exit("selftest failed: rate floor (bucket denominator 19 not read, 20 read)")
    recs = [{"years": [9, 9]}] + [{"years": [f, f + 9]} for f in range(10, 1600, 10)]
    ph = phases(405, 1600); P = in_phase(recs, ph, bad)
    if P["A"] or P["B"][0]["years"] != [400, 409] or len(P["B"]) != 10 or P["C"][0]["years"] != [500, 509]:
        sys.exit(f"selftest failed: phase (J 405: record 400-409, labels 401-410, middle 405.5, goes to B; A empty; B 10 records; C from 500-509)")
    P = in_phase(recs, phases(406, 1600), bad)
    if [L["years"] for L in P["A"]] != [[400, 409]] or P["B"][0]["years"] != [410, 419]: sys.exit("selftest failed: phase (J 406: 400-409 alone in A)")
    P = in_phase(recs, ledger_tab.phases(767, 1600), bad)
    if [L["years"] for L in P["A"]][-1] != [660, 669] or P["T"][0]["years"] != [670, 679] or P["T"][-1]["years"] != [760, 769] or P["B"][0]["years"] != [770, 779]:
        sys.exit("selftest failed: phase (exp020's phases at J 767: A to 660-669, T 670-679 to 760-769, B from 770-779)")
    if sum(len(v) for v in P.values()) != len([L for L in recs if mid_label(L) >= 401]): sys.exit("selftest failed: phase cover")
    if jrec(recs, 410, bad)["years"] != [400, 409] or jrec(recs, 411, bad)["years"] != [410, 419]: sys.exit("selftest failed: jrec (J 410 in 400-409)")
    nj = phases(None, 1600, bad)
    if nj != {"A": (401, 1600)}: sys.exit("selftest failed: noj (no J: A runs to the end)")
    d = {"histYears": [399, 404, 409, 414], "hist": {"R": [[50] * 20] * 4}, "histHerd": {"R": [[10] * 20, [10] + [0] * 19, [0, 10] + [0] * 18, [30] * 20]}}
    idx = hist_in(d, {"years": [400, 409]}, bad); Hh, Ww = herd_wild(d, idx)
    if idx != [1, 2] or Hh[0][:2] != [10, 10] or Hh[1] != 20 or Ww[1] != 1980 or Ww[0][0] != 90:
        sys.exit("selftest failed: pool (hist rows 404 and 409 in record 400-409, herd and wild from the same rows)")
    L = {"h": {"walk": [[1] * 20, [2] * 20]}, "s": {"walk": [[20, 10.0, 0, 0], [40, 20.0, 0, 0]]}}
    if lh_get(L, "walk", 1, bad)[1] != 40: sys.exit("selftest failed: origin (o1 = herd-born)")
    def LP(cells):
        L = {"years": [400, 409], "h": {c: [[0] * NB, [0] * NB] for c in CH}, "s": {c: [[0, 0.0, 0, 0], [0, 0.0, 0, 0]] for c in CH}}
        for (c, o), cnt in cells.items(): h = H(cnt); L["h"][c][o] = h[0]; L["s"][c][o] = [h[1], h[2], 0, 0]
        return L
    def at(k, n): return [n if i == k else 0 for i in range(NB)]
    L1 = LP({("stock", 0): at(2, 30), ("stock", 1): at(10, 10), ("cap", 0): at(2, 5)})
    if capshare(L1, bad) != 0.75: sys.exit(f"selftest failed: capshare (stock 30 captured, 10 herd-born: 0.750): {capshare(L1, bad)}")
    if capyr(L1, bad) != 0.5: sys.exit(f"selftest failed: capyr (5 captures in record 400-409: 0.50 a year): {capyr(L1, bad)}")
    L2 = LP({("stock", 0): at(2, 14), ("stock", 1): at(10, 5)})
    if capshare(L2, bad) is not None: sys.exit("selftest failed: capfloor (stock n 19: not read)")
    L3 = LP({("cap", 0): at(2, 20), ("born", 1): at(10, 20), ("stock", 0): at(2, 20), ("stock", 1): at(10, 20)})
    c3, b3 = pair_all([L3], "cap", "stock", bad), pair_all([L3], "born", "stock", bad)
    if None in c3 + b3 or abs(c3[0] + 0.2) > 1e-12 or abs(b3[0] - 0.2) > 1e-12 or abs(c3[1] - 0.5) > 1e-12:
        sys.exit(f"selftest failed: all (cap - stock against both origins: -0.2, overlap 0.5; born - stock +0.2): {c3} {b3}")
    L4 = LP({("spooked", 0): at(2, 20), ("walk", 0): at(2, 20), ("spooked", 1): at(6, 20), ("walk", 1): at(2, 20)})
    r4 = rep_steps([L4], bad)
    if r4["d1"] is None or abs(r4["d1"] - 0.2) > 1e-12 or r4["d2"] is not None:
        sys.exit(f"selftest failed: reporigin (the reproduction reads origin 1: d1 +0.2, origin 0 would give 0): {r4['d1']}")
    if statistics.median([1, 2, 3, 4]) != 2.5 or med([None, 1, 3]) != (2, 1, 3, 2): sys.exit("selftest failed: median")
    print("selftest: overlap (same 1, disjoint 0, half 0.5, half at n 20 against 80); sign; floor (19 / 20 / empty / pair); rate floor by bucket; "
          "record middle label (J 405 -> 400-409 in B, J 406 -> in A); phase cover; J record; no J; herd and wild pooled "
          "over the same hist rows; origin; captured share (0.750; n 19 not read); captures per year (0.50); "
          "cap / born against both origins of the stock; the reproduction on origin 1; median: ok")

# ---- job list and checks ----
def jobs():
    J = {}
    for line in open(os.path.join(HERE, "exp024.jsonl"), encoding="utf-8"):
        if not line.strip(): continue
        c = json.loads(line)["cmd"]; run = c[c.index("--run") + 1]
        kv = dict(a.split("=", 1) for a in c if "=" in a and not a.startswith("--"))
        J[run] = (int(c[2]), kv)
    return J
def same(a, v):
    try: return float(a) == float(v)
    except (TypeError, ValueError): return str(a) == v

def check_run(d, arm, s, job, stamp, bad=None, probe=False):
    # probe=True (the probe mode): the data checks only, at the probe's own length and recordEvery; no job, stamp or length
    name = f"{arm} s{s}"; P = params(d); rows = d["years"]
    if probe: years, k = rows[-1]["year"] + 1, int(P.get("recordEvery", 1))
    else:
        years, kv = job
        if years != ARMS[arm]: die(f"{name}: job length {years}, registered {ARMS[arm]}")
        kv = dict(kv)
        if bad == "params" and arm == "HPH10" and s == 1: kv["herdPerHerder"] = "20"
        for x, v in kv.items():
            if not same(P.get(x), v): die(f"{name}: {x} = {P.get(x)}, job {v}")
        k = 1 if years <= 1600 else 2
        want = {"logLedgerHist": 1, "ledgerHistEvery": 10, "recordEvery": k, "histPeriod": 5 * k}
        for x, v in want.items():
            if P.get(x) != v: die(f"{name}: {x} = {P.get(x)}, need {v}")
        if P.get("logLedger"): die(f"{name}: logLedger {P.get('logLedger')}, need off")
        i = P.get("id") or {}
        want_c, want_d = STAMPS[s]
        if bad == "stamp" and arm == "LOAD05" and s == 2: want_c, want_d = STAMPS[4]
        if bad == "dirty3" and arm == "HPH20" and s == 3: i = dict(i, commit=i.get("commit", "") + "-dirty", dirty=True)
        if i.get("commit") != want_c or i.get("dirty") is not want_d or i.get("seed") != s or i.get("run") != f"{arm}_seed{s}":
            die(f"{name}: stamp {i.get('commit')} dirty {i.get('dirty')} seed {i.get('seed')} run {i.get('run')}; need {want_c} dirty {want_d}")
        stamp.add((i.get("commit"), i.get("dirty")))
    if rows[-1]["year"] != years - 1: die(f"{name}: last year row {rows[-1]['year']}, need {years - 1}")
    yr = [r["year"] for r in rows]
    if yr != list(range(k - 1, years, k)): die(f"{name}: year rows are not every {k} years from {k - 1}")
    hp = int(P.get("histPeriod", 5 * k))
    if d["histYears"] != list(range(hp - 1, years, hp)): die(f"{name}: hist rows are not every {hp} years")
    recs = [r["ledgerHist"] for r in rows if "ledgerHist" in r]
    if bad == "rec" and s == 1 and (probe or arm == "LOAD05"): m = len(recs) // 2; recs = recs[:m] + recs[m + 1:]
    if recs[0]["years"] != [9, 9]: die(f"{name}: first record {recs[0]['years']}")
    for a, b in zip(recs, recs[1:]):
        if b["years"][0] != a["years"][1] + 1 or b["years"][1] - b["years"][0] + 1 != EVERY: die(f"{name}: record {b['years']} after {a['years']}")
    if recs[-1]["years"][1] != years - 1: die(f"{name}: last record ends {recs[-1]['years'][1]}")
    byy = {r["year"]: r for r in rows}
    for L in recs:
        for c in CH:
            for o in (0, 1):
                if sum(L["h"][c][o]) != L["s"][c][o][0]: die(f"{name} {L['years']} {c}[{o}]: counts {sum(L['h'][c][o])} != n {L['s'][c][o][0]}")
        if k == 1:
            f, t = L["years"]; hs = sum(byy[y]["herded"] or 0 for y in range(f, t + 1))
            if hs != L["s"]["stock"][0][0] + L["s"]["stock"][1][0]: die(f"{name} {L['years']}: stock n != herded summed {hs}")
    if bad == "hist" and s == 1 and (probe or arm == "HPH20"):
        i0 = next(i for i, r in enumerate(d["hist"]["R"]) if sum(r)); b0 = d["hist"]["R"][i0].index(max(d["hist"]["R"][i0]))
        d["histHerd"]["R"][i0] = list(d["histHerd"]["R"][i0]); d["histHerd"]["R"][i0][b0] = d["hist"]["R"][i0][b0] + 1
    for i, y in enumerate(d["histYears"]):
        hh, ha = d["histHerd"]["R"][i], d["hist"]["R"][i]
        if any(x > z for x, z in zip(hh, ha)): die(f"{name} hist row year {y}: histHerd above hist")
        if y in byy and sum(hh) != (byy[y]["herded"] or 0): die(f"{name} hist row year {y}: histHerd count {sum(hh)} != herded {byy[y]['herded']}")
    return recs

# ---- per run ----
def analyse(d, recs, J, last):
    ph = phases(J, last); P = in_phase(recs, ph)
    seen = sum(len(v) for v in P.values()); need = len([L for L in recs if mid_label(L) >= 401])
    if seen != need: die(f"phase cover: {seen} records in phases, {need} from label 401")
    ph20 = ledger_tab.phases(J, last); P20 = in_phase(recs, ph20)
    out = {"J": J, "ph": ph, "nrec": {p: len(v) for p, v in P.items()}, "m2": {}, "m3": {}, "m3b": {}, "m3rec": [],
           "m4rec": [], "rep": {}, "jrec": None}
    for p, Ls in P.items():
        for o in (0, 1):
            ph_h = {c: pooled(lh_get(L, c, o) for L in Ls) for c in CH}
            for c in CH: out["m2"][(p, c, o)] = ph_h[c]
            for a, b in PAIRS: out["m3"][(p, a, b, o)] = (diff(ph_h[a], ph_h[b]), overlap(ph_h[a], ph_h[b]))
            for a, b, sc in RATES: out["m3b"][(p, a, b, o)] = rates(ph_h[a], ph_h[b], sc)
        for a, b in POOLED: out["m3"][(p, a, b, "all")] = pair_all(Ls, a, b)
    for p, Ls in P20.items():
        for st, v in rep_steps(Ls).items(): out["rep"][(p, st)] = v
    phase_of = {}
    for p, Ls in P.items():
        for L in Ls: phase_of[tuple(L["years"])] = p
    for L in recs:
        f, t = L["years"]; p = phase_of.get((f, t), "-")
        row = {"years": (f, t), "phase": p, "pairs": {}}
        for o in (0, 1):
            for a, b in PAIRS:
                A, B = lh_get(L, a, o), lh_get(L, b, o); row["pairs"][(a, b, o)] = (diff(A, B), overlap(A, B))
        for a, b in POOLED: row["pairs"][(a, b, "all")] = pair_all([L], a, b)
        out["m3rec"].append(row)
        Hh, Ww = herd_wild(d, hist_in(d, L))
        m4 = {"years": (f, t), "phase": p, "nhist": len(hist_in(d, L)), "nherd": Hh[1], "nwild": Ww[1],
              "ov": overlap(Hh, Ww), "dm": diff(Hh, Ww), "capshare": capshare(L), "capyr": capyr(L)}
        out["m4rec"].append(m4)
    jr = jrec(recs, J)
    if jr is not None:
        out["jrec"] = (tuple(jr["years"]), next(r for r in out["m3rec"] if r["years"] == tuple(jr["years"])),
                       next(r for r in out["m4rec"] if r["years"] == tuple(jr["years"])))
    return out

def fig(d, recs, J, arm, s, path):
    import numpy as np, matplotlib
    matplotlib.use("Agg"); import matplotlib.pyplot as plt
    ys = d["histYears"]; lab = [y + 1 for y in ys]
    def norm(rows):
        M = np.full((NB, len(rows)), np.nan)
        for j, r in enumerate(rows):
            n = sum(r)
            if n >= FLOOR: M[:, j] = np.array(r) / n
        return M
    Hm = norm(d["histHerd"]["R"]); Wm = norm([[a - b for a, b in zip(x, y)] for x, y in zip(d["hist"]["R"], d["histHerd"]["R"])])
    fg, ax = plt.subplots(2, 1, figsize=(12, 6), sharex=True)
    for a, M, t in ((ax[0], Hm, "herd (histHerd)"), (ax[1], Wm, "wild (hist - histHerd)")):
        a.imshow(M, origin="lower", aspect="auto", extent=[lab[0], lab[-1], 0, 1], cmap="viridis", interpolation="nearest")
        a.set_ylabel("R"); a.set_title(f"{arm} s{s}: {t}, share per R bucket by hist row (n < {FLOOR} blank)", fontsize=9)
        if J: a.axvline(J, color="r", lw=1)
    ax[1].set_xlabel("year"); fg.tight_layout(); fg.savefig(path + "_herdwild.png", dpi=90); plt.close(fg)
    fg, ax = plt.subplots(len(CH), 2, figsize=(14, 2.0 * len(CH)), sharex=True)
    x0, x1 = recs[0]["years"][0] + 1, recs[-1]["years"][1] + 1
    for i, c in enumerate(CH):
        for o in (0, 1):
            M = norm([L["h"][c][o] for L in recs]); a = ax[i][o]
            a.imshow(M, origin="lower", aspect="auto", extent=[x0, x1, 0, 1], cmap="viridis", interpolation="nearest")
            a.set_title(f"{c}, {'captured' if o == 0 else 'herd-born'}", fontsize=8); a.tick_params(labelsize=7)
            if J: a.axvline(J, color="r", lw=0.8)
    fg.suptitle(f"{arm} s{s}: R distribution per 10-year record (share per bucket; n < {FLOOR} blank); J red", fontsize=10)
    fg.tight_layout(); fg.savefig(path + "_channels.png", dpi=80); plt.close(fg)

# ---- output ----
def summarise(res, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    seeds = lambda arm: sorted(res[arm])
    with open(os.path.join(out_dir, "lhist_m2_channels.tsv"), "w", encoding="utf-8") as f:
        f.write("arm\tseed\tphase\tchannel\torigin\tn\tmeanR\t" + "\t".join(f"b{k}" for k in range(NB)) + "\n")
        for arm in res:
            for s in seeds(arm):
                for (p, c, o), h in res[arm][s]["m2"].items():
                    f.write(f"{arm}\t{s}\t{p}\t{c}\t{o}\t{h[1]}\t{'' if mean(h) is None else f'{mean(h):.6f}'}\t" + "\t".join(map(str, h[0])) + "\n")
    with open(os.path.join(out_dir, "lhist_m3_phases.tsv"), "w", encoding="utf-8") as f:
        f.write("arm\tseed\tphase\tfirst\tsecond\torigin\tdiff\toverlap\n")
        for arm in res:
            for s in seeds(arm):
                for (p, a, b, o), (dm, ov) in res[arm][s]["m3"].items():
                    f.write(f"{arm}\t{s}\t{p}\t{a}\t{b}\t{o}\t{'' if dm is None else f'{dm:.6f}'}\t{'' if ov is None else f'{ov:.6f}'}\n")
    with open(os.path.join(out_dir, "lhist_m3_records.tsv"), "w", encoding="utf-8") as f:
        f.write("arm\tseed\tfrom\tto\tphase\tfirst\tsecond\torigin\tdiff\toverlap\n")
        for arm in res:
            for s in seeds(arm):
                for r in res[arm][s]["m3rec"]:
                    for (a, b, o), (dm, ov) in r["pairs"].items():
                        f.write(f"{arm}\t{s}\t{r['years'][0]}\t{r['years'][1]}\t{r['phase']}\t{a}\t{b}\t{o}\t{'' if dm is None else f'{dm:.6f}'}\t{'' if ov is None else f'{ov:.6f}'}\n")
    with open(os.path.join(out_dir, "lhist_m3b_rates.tsv"), "w", encoding="utf-8") as f:
        f.write("arm\tseed\tphase\tnum\tden\torigin\tper\t" + "\t".join(f"b{k}" for k in range(NB)) + "\n")
        for arm in res:
            for s in seeds(arm):
                for (p, a, b, o), v in res[arm][s]["m3b"].items():
                    sc = next(x for aa, bb, x in RATES if (aa, bb) == (a, b))
                    f.write(f"{arm}\t{s}\t{p}\t{a}\t{b}\t{o}\t{sc}\t" + "\t".join('' if x is None else f'{x:.6f}' for x in v) + "\n")
    with open(os.path.join(out_dir, "lhist_m4_records.tsv"), "w", encoding="utf-8") as f:
        f.write("arm\tseed\tfrom\tto\tphase\thistRows\tnHerd\tnWild\toverlap\tdiffHerdWildMidpoint\tcapturedShare\tcapturesPerYear\n")
        for arm in res:
            for s in seeds(arm):
                for m in res[arm][s]["m4rec"]:
                    g = lambda v, p=6: "" if v is None else f"{v:.{p}f}"
                    f.write(f"{arm}\t{s}\t{m['years'][0]}\t{m['years'][1]}\t{m['phase']}\t{m['nhist']}\t{m['nherd']}\t{m['nwild']}\t"
                            f"{g(m['ov'])}\t{g(m['dm'])}\t{g(m['capshare'])}\t{g(m['capyr'], 2)}\n")
    O = {0: "captured", 1: "herd-born", "all": "both"}
    for arm in res:
        S = seeds(arm); PH = ["A", "B", "C"]
        print(f"\n=== {arm} ({len(S)} seeds) ===")
        print("Measure 2: each channel's mean R per seed and phase, by origin; median (min to max; seeds read) over the seeds read")
        for p in PH:
            for o in (0, 1):
                for c in CH:
                    print(f"  {p} {O[o]:9s} {c:9s} {fm(med([mean(res[arm][s]['m2'].get((p, c, o))) for s in S]), 4, False)}")
        print("Measure 3: pairs per phase: difference in means (first - second) and overlap; median (min to max; seeds read)")
        print("  cap - stock and born - stock, Measure 3's reading: both origins pooled on both sides")
        for p in PH:
            for a, b in POOLED:
                v = [res[arm][s]["m3"].get((p, a, b, "all")) for s in S]
                print(f"  {p} {'both':9s} {a + ' - ' + b:22s} diff {fm(med([x[0] for x in v if x]))}  overlap {fm(med([x[1] for x in v if x]), 3, False)}")
        print("  the event pairs by origin; cap - stock and born - stock by origin are descriptive (cap has origin 0 only, born 1 only)")
        if arm in ("HPH20", "LOAD05"):
            print("  (the first five mean differences reproduce what exp020's follow-up scored for this arm; reproduction below)")
        for p in PH:
            for o in (0, 1):
                for a, b in PAIRS:
                    v = [res[arm][s]["m3"].get((p, a, b, o)) for s in S]
                    print(f"  {p} {O[o]:9s} {a + ' - ' + b:22s} diff {fm(med([x[0] for x in v if x]))}  overlap {fm(med([x[1] for x in v if x]), 3, False)}")
        print("Measure 3b: per-bucket rates per phase and origin; per bucket (R k/20 to (k+1)/20), median over the seeds read [seeds read]")
        for p in PH:
            for o in (0, 1):
                for a, b, sc in RATES:
                    cells = []
                    for k in range(NB):
                        m = med([res[arm][s]["m3b"][(p, a, b, o)][k] for s in S if (p, a, b, o) in res[arm][s]["m3b"]])
                        cells.append("-" if m is None else f"{m[0]:.3f}[{m[3]}]")
                    unit = "per 1000 walking goat-days" if sc == 1000 else "per goat that ran off"
                    print(f"  {p} {O[o]:9s} {a}/{b} ({unit}): " + " ".join(cells))
        print("Measure 4: herd - wild per record (same hist rows); the tool's summary, not registered: per seed, the median over the phase's read records; then median (min to max; seeds)")
        for p in PH:
            for key, lab, pr, sg in (("ov", "overlap", 3, False), ("dm", "herd - wild mean R (midpts)", 4, True), ("capshare", "captured share of stock", 3, False), ("capyr", "captures per year", 2, False)):
                per = []
                for s in S:
                    rs = [m[key] for m in res[arm][s]["m4rec"] if m["phase"] == p]
                    x = med(rs); per.append(None if x is None else x[0])
                print(f"  {p} {lab:27s} {fm(med(per), pr, sg)}")
        print("The J record, per seed (Measure 3 diff / overlap: event pairs herd-born, cap and born against both origins; Measure 4)")
        for s in S:
            jr = res[arm][s]["jrec"]
            if jr is None: print(f"  s{s}: no J"); continue
            (f, t), r3, r4 = jr
            pr = "; ".join(f"{a}-{b} {fs(dm)} / {'not read' if ov is None else f'{ov:.3f}'}"
                           for (a, b), (dm, ov) in ((ab, r3["pairs"][ab + ("all" if ab in POOLED else 1,)]) for ab in PAIRS))
            ov = "not read" if r4["ov"] is None else f"{r4['ov']:.3f}"
            cs = "not read" if r4["capshare"] is None else f"{r4['capshare']:.3f}"
            print(f"  s{s}: J {res[arm][s]['J']}, record {f + 1}-{t + 1} ({r3['phase']}): {pr}; herd-wild overlap {ov}, diff (midpoints) {fs(r4['dm'])}, "
                  f"captured share {cs}, captures per year {r4['capyr']:.2f}")
        if arm in ("HPH20", "LOAD05"):
            print(f"Reproduction of exp020's scored steps, the tool's addition (herd-born; exp020's phases A 401..J-100, T, B, C; records by "
                  f"middle year): median (min to max; seeds read) | scored median (exp020{' REF' if arm == 'HPH20' else ' LOAD05'}); quoted, not judged")
            for p in ("A", "T", "B", "C"):
                for st, a, b in STEPS:
                    m = med([res[arm][s]["rep"].get((p, st)) for s in S])
                    sc = SCORED.get((arm, p, st))
                    print(f"  {p} {st} {a + ' - ' + b:22s} {fm(m)} | {'-' if sc is None else f'{sc:+.4f}'}")

def main():
    a = sys.argv[1:]
    bad = a[a.index("--bad") + 1] if "--bad" in a else None
    if a and a[0] == "selftest": selftest(bad); return
    selftest()
    if a and a[0] == "probe":
        f, arm = a[1], a[2]; d = json.load(open(f, encoding="utf-8"))
        recs = check_run(d, arm, 1, None, set(), bad, probe=True)
        print(f"probe data checks: rows, hist rows, records, counts{', stock = herded' if int(params(d).get('recordEvery', 1)) == 1 else ''}, hist bounds: ok")
        J = int(a[a.index("--testJ") + 1]) if "--testJ" in a else J_of(d)
        last = d["years"][-1]["year"] + 1
        print(f"probe {f} as {arm}: {len(recs)} records, J {J}{' (--testJ: not a reading)' if '--testJ' in a else ''}")
        res = {arm: {1: analyse(d, recs, J, last)}}
        summarise(res, os.path.join(os.path.dirname(f), "lhist_probe"))
        if "--nofig" not in a: fig(d, recs, J, arm, 1, os.path.join(os.path.dirname(f), "lhist_probe", f"{arm}_s1"))
        return
    D = a[0]; out = os.path.join(D, "analysis"); figs = os.path.join(out, "figs")
    ref022 = a[a.index("--ref022") + 1] if "--ref022" in a else None
    ref020 = a[a.index("--ref020") + 1] if "--ref020" in a else None
    hs = check_code(bad)
    print(f"code: git diff {CODE_AT} <commit> -- {' '.join(CODE_PATHS)} empty for {', '.join(hs)}")
    JB = jobs(); stamp = set(); res = {}; Js = {}
    files = {}
    for f in glob.glob(os.path.join(D, "*.json")):
        m = re.match(r"(.+)_seed(\d+)\.json$", os.path.basename(f))
        if m: files[(m.group(1), int(m.group(2)))] = f
    want = {(arm, s) for arm in ARMS for s in range(1, 9)}
    if set(files) != want: die(f"runs found {sorted(files)} != the 24 registered")
    for arm in ARMS:
        res[arm] = {}
        for s in range(1, 9):
            d = json.load(open(files[(arm, s)], encoding="utf-8"))
            recs = check_run(d, arm, s, JB[f"{arm}_seed{s}"], stamp, bad)
            J = J_of(d); Js[(arm, s)] = J; last = d["years"][-1]["year"] + 1
            ph = phases(J, last)
            if "--checks" in a:
                P = in_phase(recs, ph); n = sum(len(v) for v in P.values())
                print(f"{arm} s{s}: params, stamp, rows, hist rows, {len(recs)} records, counts{', stock = herded' if last <= 1600 else ''}, "
                      f"hist bounds: ok; {n} records from label 401, each in one phase")
                continue
            res[arm][s] = analyse(d, recs, J, last)
            if "--nofig" not in a:
                os.makedirs(figs, exist_ok=True); fig(d, recs, J, arm, s, os.path.join(figs, f"{arm}_s{s}"))
            del d
    if stamp != set(STAMPS.values()): die(f"stamps {sorted(stamp)} != the raw entry's {sorted(set(STAMPS.values()))}")
    print(f"checks: 24 runs; stamps by seed as the raw entry 800a0a5 records them ({', '.join(f'{c} dirty {d}' for c, d in sorted(stamp))}); all checks pass")
    if "--checks" in a: return
    print("\nJ (label; jump_tab herd >= 100, 100-year mean, after 500, held 400) from this batch's rows, beside exp022's and exp020's runs of the same arm and seed")
    for arm in ARMS:
        for s in range(1, 9):
            r22 = r20 = "-"
            if ref022 and arm in ("HPH20", "HPH10"):
                r22 = J_of(json.load(open(os.path.join(ref022, f"{arm}_seed{s}.json"), encoding="utf-8")))
            if ref020 and arm in ("HPH20", "LOAD05"):
                r20 = J_of(json.load(open(os.path.join(ref020, f"{'REF' if arm == 'HPH20' else arm}_seed{s}.json"), encoding="utf-8")))
            J = Js[(arm, s)]; nr = res[arm][s]["nrec"]
            print(f"  {arm} s{s}: J {J if J else 'none (A runs to the end)'} | exp022 {r22} | exp020 {r20} | records A {nr.get('A', 0)} B {nr.get('B', 0)} C {nr.get('C', 0)}")
    summarise(res, out)

if __name__ == "__main__": main()

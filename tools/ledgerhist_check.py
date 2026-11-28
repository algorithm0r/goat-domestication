# ledgerhist_check.py: are the ledger's R histograms (logLedgerHist, World.lhAdd / lhYearEnd) right? (steward, 2026-11-28)
#   python tools/ledgerhist_check.py FILE.json [--bad count|bucket|ledger]
# Checks, each must hold (exit 1 on the first that does not):
#  1. every ledgerHist record covers ledgerHistEvery years (years [from, to], to + 1 a multiple of it), and consecutive
#     records follow on (the next from = this to + 1), apart from the first, which covers one year only (year
#     ledgerHistEvery - 1, before herding, normally empty: the accumulator starts at that year end);
#  2. per record, channel and origin: the histogram's 20 counts sum to the record's count n (s[k][o][0]);
#  3. the summed R lies inside the bounds the buckets allow: sum over buckets of count x k/20 <= summed R <= count x (k+1)/20;
#  4. with annual year rows (recordEvery 1; not in a thinned run such as exp024's HPH10), the counts over the record's years equal the year rows' own counters, summed:
#     cap = captured, born + bornW = herdBirths, lostRun = runOffLost, lostRun + lostNight = escaped, spooked = spooked,
#     caught = alarmCaught, ranOff = ranOff, rejoined = rejoined, refetched = refetched, stock = herded summed;
#  5. if the run also has the per-camp ledger (logLedger; off in exp024's batch, so check 5 runs on its LHon470 probe only), every channel's count and summed R over the record's years and
#     camps equal the ledger's (summed R to 1e-3 per record).
# --bad shows the checks can fail: count adds one to a bucket of the first non-empty histogram (2 must fail); bucket moves
# every goat of the first histogram with 5 or more to the bucket at the far end from their mean (3 must fail: a single
# goat moved can sit inside the bounds' slack of n/20); ledger adds one to the first record's spooked count n and one bucket (4 or 5
# must fail); sumr adds 0.01 to the summed R of the first ranOff histogram with a goat, counts untouched (5 must fail).
import json, sys

PAIRS = [("captured", ["cap"]), ("herdBirths", ["born", "bornW"]), ("runOffLost", ["lostRun"]), ("escaped", ["lostRun", "lostNight"]),
         ("spooked", ["spooked"]), ("alarmCaught", ["caught"]), ("ranOff", ["ranOff"]), ("rejoined", ["rejoined"]),
         ("refetched", ["refetched"]), ("herded", ["stock"])]

def fail(m): print("FAIL:", m); sys.exit(1)

def main():
    f = sys.argv[1]; bad = sys.argv[sys.argv.index("--bad") + 1] if "--bad" in sys.argv else None
    d = json.load(open(f, encoding="utf-8")); P = d.get("_parameters") or d.get("params") or {}
    every = int(P.get("ledgerHistEvery", 10)); rows = d["years"]; recs = [r for r in rows if "ledgerHist" in r]
    if not recs: fail("no ledgerHist records")
    if bad == "count":
        r = next(r for r in recs if any(sum(h) for v in r["ledgerHist"]["h"].values() for h in v))
        k, o = next((k, o) for k, v in r["ledgerHist"]["h"].items() for o in (0, 1) if sum(v[o])); r["ledgerHist"]["h"][k][o][0] += 1
    if bad == "bucket":
        r, k, o = next((r, k, o) for r in recs for k, v in r["ledgerHist"]["h"].items() for o in (0, 1) if sum(v[o]) >= 5)
        v = r["ledgerHist"]["h"][k][o]; n = sum(v); up = r["ledgerHist"]["s"][k][o][1] < 0.5 * n
        v[:] = [0] * 20; v[19 if up else 0] = n                     # all to the far end from their mean
    if bad == "sumr":
        r = next(r for r in recs if r["ledgerHist"]["s"]["ranOff"][1][0]); r["ledgerHist"]["s"]["ranOff"][1][1] += 0.01
    if bad == "ledger":
        r = recs[0]["ledgerHist"]; r["s"]["spooked"][1][0] += 1; r["h"]["spooked"][1][19] += 1; r["s"]["spooked"][1][1] += 0.975
    prev = None; nrec = nch = 0; worstR = 0.0
    for r in recs:
        L = r["ledgerHist"]; y0, y1 = L["years"]
        if (y1 + 1) % every: fail(f"record ending {y1}: not a multiple of ledgerHistEvery {every}")
        if prev is not None and y0 != prev + 1: fail(f"record {y0}-{y1} does not follow {prev}")
        if prev is not None and y1 - y0 + 1 != every: fail(f"record {y0}-{y1} is not {every} years")
        prev = y1; nrec += 1
        for k, v in L["h"].items():
            for o in (0, 1):
                n, sR = L["s"][k][o][0], L["s"][k][o][1]; nch += 1
                if sum(v[o]) != n: fail(f"{y0}-{y1} {k}[{o}]: buckets sum {sum(v[o])} != n {n}")
                lo = sum(c * i / 20 for i, c in enumerate(v[o])); hi = sum(c * (i + 1) / 20 for i, c in enumerate(v[o]))
                if not (lo - 1e-3 <= sR <= hi + 1e-3): fail(f"{y0}-{y1} {k}[{o}]: summed R {sR} outside the buckets' bounds [{lo:.4f}, {hi:.4f}]")
        span = [y for y in rows if y0 <= y["year"] <= y1]
        if len(span) == y1 - y0 + 1:                                          # annual rows over the record: check 4
            for key, chans in PAIRS:
                a = sum(y.get(key) or 0 for y in span); b = sum(L["s"][c][o][0] for c in chans for o in (0, 1))
                if a != b: fail(f"{y0}-{y1}: year rows' {key} {a} != ledgerHist {'+'.join(chans)} {b}")
            if all("ledger" in y for y in span):                              # check 5
                for k in L["s"]:
                    if k in ("walk", "stock"): continue
                    n = sR = 0.0
                    for y in span:
                        for c in y["ledger"]:
                            src = c["ev"] if k in c["ev"] else c["flow"]
                            for o in (0, 1): n += src[k][o][0]; sR += src[k][o][1]
                    m = sum(L["s"][k][o][0] for o in (0, 1)); mR = sum(L["s"][k][o][1] for o in (0, 1))
                    if n != m: fail(f"{y0}-{y1} {k}: ledger count {n} != ledgerHist {m}")
                    worstR = max(worstR, abs(sR - mR))
                    if abs(sR - mR) > 1e-3: fail(f"{y0}-{y1} {k}: ledger summed R {sR:.4f} != ledgerHist {mR:.4f}")
                n = sum(c["day"]["walk"][o][0] for y in span for c in y["ledger"] for o in (0, 1)); m = sum(L["s"]["walk"][o][0] for o in (0, 1))
                if n != m: fail(f"{y0}-{y1} walk: ledger goat-days {n} != ledgerHist {m}")
    print(f"PASS {f}: {nrec} records of {every} years, {nch} channel-origin histograms; worst summed-R gap against the ledger {worstR:.5f}"
          f"{' (no annual ledger)' if worstR == 0 else ''}")

if __name__ == "__main__": main()

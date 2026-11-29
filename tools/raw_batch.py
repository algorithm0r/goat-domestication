# raw_batch.py: the raw entry's batch checks, printed per run (steward, 2026-11-28; first used for exp024).
#   python tools/raw_batch.py <results folder> <cpuslot batch id> <job list .jsonl> [ref=ARM]
# For each job in the list (in order; job i is cpuslot-logs/<batch>-<i:05d>.log/.exit):
#  - the run name in its command, its requested years and its log's own run line ("expNNN/RUN: Y years, goats G, S s, M MB");
#  - exit code; host (mint if the log says "on mint", else desktop); the db client's BSON packet size; JSON bytes on disk;
#  - any log line with error, exception, warn (case-insensitive; the db client's packet-size advisory is counted apart),
#    and any "NOT copied" line;
#  - from the JSON: storeError (the db client's failed-save marker), complete, extinct, rows, first and last row year, the stamp (PARAMETERS.id: commit, dirty, host, seed, run),
#    and whether the last row year + 1 reaches the requested years less the thinning step k (rows every k years).
#  - with ref=ARM: every parameter that differs from ARM's run of the same seed, apart from id.
# Exit 1 if any job's exit is not 0, a JSON is missing or incomplete, or a stamp is dirty or names another run or seed.
# --bad dirty marks the first run's stamp dirty in memory (must exit 1).
import json, os, re, sys, math

def main():
    args = [a for a in sys.argv[1:] if '=' not in a and not a.startswith('--')]
    opt = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
    bad = sys.argv[sys.argv.index('--bad') + 1] if '--bad' in sys.argv else None
    folder, batch, jobs = args[:3]; ref = opt.get('ref')
    J = [json.loads(l) for l in open(jobs, encoding='utf-8') if l.strip()]
    runs = {}; fails = []; commits = set(); adv = 0
    for i, job in enumerate(J):
        cmd = job['cmd']; name = cmd[cmd.index('--run') + 1]; years = int(cmd[2])
        base = os.path.join('cpuslot-logs', f'{batch}-{i:05d}')
        ex = open(base + '.exit').read().strip() if os.path.exists(base + '.exit') else 'missing'
        log = open(base + '.log', encoding='utf-8', errors='replace').read() if os.path.exists(base + '.log') else ''
        host = 'mint' if 'on mint' in log else 'desktop'
        m = re.search(r'packet is ([\d.]+) MB of BSON', log); bson = m.group(1) if m else '?'
        m = re.search(rf'/{re.escape(name)}: (\d+) years, goats (\d+), (\d+) s', log); line = m.groups() if m else None
        warn = [l for l in log.splitlines() if re.search(r'error|exception|warn', l, re.I) and 'packet is' not in l]
        adv += 'packet is' in log; notc = [l for l in log.splitlines() if 'NOT copied' in l]
        f = os.path.join(folder, name + '.json')
        if not os.path.exists(f): fails.append(f'{name}: no JSON'); continue
        d = json.load(open(f, encoding='utf-8')); P = d['_parameters']; st = dict(P.get('id') or {})
        if bad == 'dirty' and i == 0: st['dirty'] = True
        rows = d['years']; k = math.ceil(years / 1600)
        reach = rows[-1]['year'] + 1 >= years - k
        if ex != '0': fails.append(f'{name}: exit {ex}')
        if 'storeError' in d: fails.append(f'{name}: storeError {d["storeError"]}')
        if d.get('complete') is not True: fails.append(f'{name}: complete {d.get("complete")}')
        if st.get('dirty') is not False or st.get('run') != name or st.get('seed') != P.get('seed'): fails.append(f'{name}: stamp {st}')
        if not reach: fails.append(f'{name}: last row {rows[-1]["year"]} short of {years}')
        commits.add(st.get('commit'))
        runs[name] = P
        print(f'{name}: exit {ex}; {host}; log line {line}; BSON {bson} MB; JSON {os.path.getsize(f)} B; storeError {"storeError" in d}; complete {d.get("complete")};'
              f' extinct {d.get("extinct")}; rows {len(rows)} (years {rows[0]["year"]}-{rows[-1]["year"]}, k {k}); stamp {st.get("commit")}'
              f' dirty {st.get("dirty")} host {st.get("host")}; ledgerHist records {sum("ledgerHist" in r for r in rows)};'
              f' log warnings {len(warn)}; NOT copied lines {len(notc)}')
        for l in warn: print('   ', l[:200])
    if ref:
        print(f'parameters against {ref} of the same seed (id left out):')
        for name, P in runs.items():
            arm, s = name.rsplit('_seed', 1); R = runs.get(f'{ref}_seed{s}')
            if R is None or arm == ref: continue
            diff = {k: (R.get(k), P.get(k)) for k in set(P) | set(R) if k != 'id' and P.get(k) != R.get(k)}
            print(f'  {name}: {diff}')
    print(f'{len(J)} jobs; {len(runs)} JSON; commits {sorted(map(str, commits))}; packet-size advisories {adv}')
    if fails: print('FAIL:', *fails, sep='\n  '); sys.exit(1)
    print('PASS')

if __name__ == '__main__': main()

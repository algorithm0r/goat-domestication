# prej_fig.py: the herd's R distribution before and through takeoff, with the R of the goats that run off (steward,
# 2026-11-28; Chris: "show me before take-off data (histogram if we have it) that shows the R distributions of the herd
# and the run-offs"). Descriptive figure, exp020's ledger runs (annual rows and annual histograms).
#   python tools/prej_fig.py <folder> <ARM> <out.png> [seeds=1,2,...] [pool=10] [to=200]
# What exists: histHerd gives the herd's R distribution every year (20 buckets over R 0-1; a goat in bucket k has R in
# [k/20, (k+1)/20)). The ledger does NOT keep each run-off's R: per camp-year and origin (captured, herd-born) it keeps
# the count and the summed R of the goats spooked, ranOff, rejoined, refetched (ev) and lostRun (flow). So run-offs are
# drawn as mean R lines, pooled over `pool` years (sum R / count over the window, both origins, all camps), not as a
# distribution. J is ledger_tab's / load_tab's (jump_tab.herd_series(d, 100) after 500, jump at >= 100 held 400 years).
# Panels per seed: top, the herd's R distribution by year (share of herd goats per bucket) from 401 to J + `to`, with
# mean-R lines for the herd stock, the wild (hist - histHerd), ranOff, refetched and lostRun; bottom, herd size (herded, three
# camps) and, in red, the realized load (ledger day.load / day.days summed over camps; without a ledger, the row's loadMean),
# with the run's floor (minLoad) dotted. In a loadSwitchHerd run, red dotted lines mark each camp's switch year.
import json, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
import jump_tab

cmap = LinearSegmentedColormap.from_list('grain', ['#ffffff', '#3030ff', '#00e0ff', '#40ff40', '#ffff00', '#ff0000'])

def J_of(d):
    hs = [r for r in jump_tab.herd_series(d, 100) if r[0] > 500]
    return jump_tab.jump(hs, lambda v: v >= 100, 400)[0] if hs else None

def ev_sum(row, key):                     # (count, sum R) over camps and both origins, for an ev or flow key
    n = s = 0.0
    for c in row.get('ledger') or []:
        src = c['ev'] if key in c['ev'] else c['flow']
        for o in src[key]: n += o[0]; s += o[1]
    return n, s

def pooled_line(rows, key, y0, y1, pool):
    xs, ys = [], []
    for a in range(y0, y1 + 1, pool):
        n = s = 0.0
        for y in range(a, min(a + pool, y1 + 1)):
            if y in rows: dn, ds = ev_sum(rows[y], key); n += dn; s += ds
        if n >= 5: xs.append(a + pool / 2); ys.append(s / n)
    return xs, ys

def main():
    args = [a for a in sys.argv[1:] if '=' not in a]; opt = dict(a.split('=', 1) for a in sys.argv[1:] if '=' in a)
    folder, arm, out = args
    seeds = [int(s) for s in opt.get('seeds', '1,2,3,4').split(',')]; pool = int(opt.get('pool', 10)); after = int(opt.get('to', 200))
    fig, axs = plt.subplots(2, len(seeds), figsize=(4.2 * len(seeds) + 1, 6), squeeze=False,
                            gridspec_kw={'height_ratios': [3, 1]}, sharex='col')
    for j, s in enumerate(seeds):
        d = json.load(open(os.path.join(folder, f'{arm}_seed{s}.json')))
        J = J_of(d); rows = {r['year'] + 1: r for r in d['years']}          # year labels 1-based, as jump_tab
        y0 = 401; y1 = min((J or 1500) + after, max(rows))
        hy = [y + 1 for y in d['histYears']]; idx = [i for i, y in enumerate(hy) if y0 <= y <= y1]
        m = np.array([d['histHerd']['R'][i] for i in idx], float); tot = m.sum(1, keepdims=True)
        share = np.divide(m, tot, out=np.full_like(m, np.nan), where=tot > 0)
        yrs = np.array([hy[i] for i in idx], float); edges = np.append(yrs - 0.5, yrs[-1] + 0.5)
        ax = axs[0][j]
        ax.pcolormesh(edges, np.linspace(0, 1, 21), share.T, cmap=cmap, vmin=0, vmax=1, shading='flat')
        # stock mean R per year from the histogram (bucket midpoints), then the ledger's event means, pooled
        mh = [jump_tab.mean_counts(d['histHerd']['R'][i]) for i in idx]
        ax.plot(yrs, [np.nan if v is None else v for v in mh], color='k', lw=1.2, label='herd mean R')
        mw = [jump_tab.mean_counts([a - b for a, b in zip(d['hist']['R'][i], d['histHerd']['R'][i])]) for i in idx]   # wild = all - herd
        ax.plot(yrs, [np.nan if v is None else v for v in mw], color='#7a00a8', lw=1.2, ls=':', label='wild mean R')
        for key, col, lab in (('ranOff', '#d00000', 'ran off'), ('refetched', '#008000', 'fetched back'),
                              ('lostRun', '#ff8c00', 'lost on the run')):
            xs, ys = pooled_line(rows, key, y0, y1, pool)
            ax.plot(xs, ys, color=col, lw=1.4, marker='.', ms=3, label=f'{lab} ({pool}-y mean)')
        if J: ax.axvline(J, color='k', ls='--', lw=0.9)
        ax.set_ylim(0, 1); ax.set_title(f'{arm} s{s}  (J {J})', fontsize=9); ax.tick_params(labelsize=7)
        if j == 0: ax.set_ylabel('Reactivity (R)', fontsize=8)
        if j == len(seeds) - 1: ax.legend(fontsize=6, loc='lower left')
        hx = sorted(y for y in rows if y0 <= y <= y1)
        axs[1][j].plot(hx, [rows[y].get('herded') or 0 for y in hx], color='#444', lw=0.8)
        if J: axs[1][j].axvline(J, color='k', ls='--', lw=0.9)
        axs[1][j].tick_params(labelsize=7); axs[1][j].set_xlabel('year', fontsize=8)
        if j == 0: axs[1][j].set_ylabel('herd (3 camps)', fontsize=8)
        # realized load: the ledger's summed daily load over camps with a herder / their camp-days (ledger_tab's measure)
        ld = []
        for y in hx:
            L = D = 0.0
            for c in rows[y].get('ledger') or []: L += c['day']['load']; D += c['day']['days']
            if not D and rows[y].get('loadMean') is not None: L, D = rows[y]['loadMean'], 1   # no ledger: the row's loadMean (exp022 on)
            ld.append(L / D if D else np.nan)
        sw = next((rows[y]['loadSwitchYear'] for y in sorted(rows, reverse=True) if rows[y].get('loadSwitchYear')), None)
        for v in (sw or []):                                                  # loadSwitchHerd runs: each camp's switch year
            if v is not None:
                for a in (ax, axs[1][j]): a.axvline(v + 1, color='#d00000', ls=':', lw=0.8)
        fl = float((d.get('_parameters') or d.get('params') or {}).get('minLoad', 0.25))   # the run's floor
        a2 = axs[1][j].twinx(); a2.plot(hx, ld, color='#d00000', lw=0.8); a2.axhline(fl, color='#d00000', ls=':', lw=0.8)
        a2.set_ylim(0, max(1.0, np.nanmax(ld) * 1.05)); a2.tick_params(labelsize=7, colors='#d00000')
        if j == len(seeds) - 1: a2.set_ylabel('load (red; dotted = floor)', fontsize=8, color='#d00000')
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0, 100))
    fig.colorbar(sm, ax=axs.ravel().tolist(), fraction=0.02, pad=0.01, label='% of herd goats')   # all axes, so the columns stay aligned
    fig.savefig(out, dpi=130, bbox_inches='tight'); print(out)

if __name__ == '__main__': main()

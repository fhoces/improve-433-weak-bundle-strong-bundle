"""Deterministic tests of code/model.py against the paper's own statements (no random numbers,
no made-up data: every check is an identity, a theorem of the paper, or a numerical agreement
between two independent computations). Writes test/RESULT.txt with passed or failed per check."""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', 'code'))
import numpy as np
import model as M

results = []


def check(name, ok):
    results.append((name, bool(ok)))


p1 = M.fig1_params()
p4 = M.fig4_params()

# 1. Figure 1 caption: kappa = 0.875 and Omega_H about 0.55 (PAPER lines 466 to 468)
check('T1 kappa equals 0.875 at Figure 1 values', abs(p1.kappa - 0.875) < 1e-12)
check('T2 Omega_H rounds to 0.55 at Figure 1 values', round(p1.OmegaH, 2) == 0.55)

# 3. Lemma 1: the closed-form time split maximises t1^(a eta) (1-t1)^(1-a) against a fine grid
for p, tag in ((p1, 'Fig1'), (p4, 'Fig4')):
    a, e = p.alpha, p.eta
    f = lambda t: t ** (a * e) * (1 - t) ** (1 - a)
    t1, t2 = M.time_split(p)
    grid = np.linspace(1e-6, 1 - 1e-6, 100001)
    check(f'T3 Lemma 1 time split is the maximum ({tag})', f(t1) >= f(grid).max() - 1e-12 and abs(t1 + t2 - 1) < 1e-12)

# 4. Lemma 2: bundled worker keeps kappa > 1 - alpha of gross revenue
check('T4 Lemma 2 kappa > 1 - alpha', p1.kappa > 1 - p1.alpha and p4.kappa > 1 - p4.alpha)
P = 1.7
check('T4b Lemma 2 earnings identities', abs(M.wH(p4, P, 0.5, 0.6, 1.0) / (P * M.yH(p4, 0.5, 0.6, 1.0)) - p4.kappa) < 1e-12
      and abs(M.wU(p4, P, 0.6, 1.0, 0.3) / (P * M.yU(p4, 0.6, 1.0, 0.3)) - (1 - p4.alpha)) < 1e-12)

# 5. Proposition 1: unbundled earnings >= bundled earnings iff s1 <= s1*, on a grid of types
ok = True
for p in (p1, p4):
    for m in (0.0, 0.8, 2.0):
        for c in (0.05, 0.3, 0.45, 0.8):
            s1s = M.s1_star(p, m, c)
            for s1 in np.linspace(p.s1lo, p.s1hi, 41):
                if abs(s1 - s1s) < 1e-9:
                    continue
                for s2 in np.linspace(p.s2lo, p.s2hi, 41):
                    prefers_U = M.wU(p, 1.0, s2, m, c) >= M.wH(p, 1.0, s1, s2, m)
                    ok &= (prefers_U == (s1 <= s1s))
check('T5 Proposition 1 sorting cutoff (grid of types)', ok)

# 6. Proposition 1: s1* strictly increasing in m and strictly decreasing in c
ms = np.linspace(0, 3, 31); cs = np.linspace(0, 0.95, 20)
check('T6 s1* increasing in m', all(np.all(np.diff([M.s1_star(p, m, 0.3) for m in ms]) > 0) for p in (p1, p4)))
check('T6b s1* decreasing in c', all(np.all(np.diff([M.s1_star(p, 1.0, c) for c in cs]) < 0) for p in (p1, p4)))

# 7. Corollary 1: 0 <= c lower <= c upper < 1 on the range of Figure 1, and both rise with m
lo_up = [M.c_cutoffs(p1, m) for m in np.linspace(0, 2.5, 26)]
check('T7 Corollary 1 ordering of the cutoffs', all(0 <= l <= u < 1 for l, u in lo_up))
check('T7b both cutoffs rise with m', np.all(np.diff([l for l, u in lo_up]) > 0) and np.all(np.diff([u for l, u in lo_up]) > 0))
# the cutoffs bound the region where both forms are chosen: at c inside (lower, upper), s1* lies inside the s1 support
m = 1.0; l, u = M.c_cutoffs(p1, m)
check('T7c s1* at the cutoffs equals the support bounds', abs(M.s1_star(p1, m, l) - p1.s1hi) < 1e-9 and abs(M.s1_star(p1, m, u) - p1.s1lo) < 1e-9)

# 8. Proposition 2: bU <= bH(s1) for every s1 <= s1*
ok = True
for m in (0.5, 1.5):
    for c in (0.3, 0.45):
        s1s = M.s1_star(p1, m, c)
        for s1 in np.linspace(p1.s1lo, min(s1s, p1.s1hi), 25):
            ok &= M.bU(p1, 0.5, m, c) <= M.bH(p1, s1, 0.5, m) * (1 + 1e-12)
check('T8 Proposition 2 accessibility of the unbundled role', ok)

# 9. Proposition 3: at a fixed price, unbundled employment rises with m (interior point)
tau, c = 0.35, 0.45
nu = [M.aggregates(p1, tau, m, c)['NU'] for m in (0.75, 0.80, 0.85)]
s1s = M.s1_star(p1, 0.8, c); b = M.bU(p1, tau, 0.8, c)
check('T9 interior point for Proposition 3', p1.s1lo < s1s < p1.s1hi and p1.s2lo < b < p1.s2hi)
check('T9b Proposition 3 fixed-price expansion', nu[0] < nu[1] < nu[2])
# equation (28): d ln bU / dm = -(alpha/(1-alpha)) d ln muA / dm, by central difference
h = 1e-5
lhs = (math.log(M.bU(p1, tau, 0.8 + h, c)) - math.log(M.bU(p1, tau, 0.8 - h, c))) / (2 * h)
rhs = -(p1.alpha / (1 - p1.alpha)) * (math.log(p1.muA(0.8 + h)) - math.log(p1.muA(0.8 - h))) / (2 * h)
check('T9c equation (28)', abs(lhs - rhs) < 1e-7)

# 10. Proposition 4: F(tau) = tau - Ubar Y(tau)^(1/eps) is increasing (unique root); solver residual
ok = True
for p in (p1, p4):
    for m, c in ((0.0, 0.05), (1.5, 0.45), (3.0, 0.8)):
        ts = np.linspace(0.01, 3, 120)
        F = [t - p.Ubar * max(M.sum_Y(p, t, m, c), 1e-300) ** (1 / p.eps) for t in ts]
        ok &= bool(np.all(np.diff(F) > 0))
check('T10 Proposition 4 fixed-point map is increasing', ok)
ok = True
for p in (p1, p4):
    for m in (0.0, 1.0, 3.0):
        for c in (0.05, 0.45, 0.8):
            r = M.equilibrium(p, m, c)
            ok &= abs(r['residual']) < 1e-10 and abs(r['P'] - r['P_demand']) < 1e-9 * r['P']
check('T10b equilibrium solves (31) and the demand curve (29)', ok)

# 11. Quadrature: adaptive result against an independent midpoint rule on a fine s1 grid
ok = True
for p in (p1, p4):
    for m, c, tau in ((0.8, 0.45, 0.35), (2.0, 0.8, 0.12), (0.0, 0.8, 0.10)):
        a, e = p.alpha, p.eta
        agg = M.aggregates(p, tau, m, c)
        n = 200000
        lo = max(agg['s1_star'], p.s1lo)
        if lo >= p.s1hi:
            continue
        x = lo + (np.arange(n) + 0.5) * (p.s1hi - lo) / n
        A = p.kappa * p.OmegaH * p.muH(m) ** (a * (1 - e))
        b = np.clip((tau / (A * x ** (a * e))) ** (1 / (1 - a)), p.s2lo, p.s2hi)
        NH = p.g * np.sum(p.s2hi - b) * (p.s1hi - lo) / n
        k = 2 - a
        YH = p.g * p.OmegaH * p.muH(m) ** (a * (1 - e)) * np.sum(x ** (a * e) * (p.s2hi ** k - b ** k) / k) * (p.s1hi - lo) / n
        ok &= abs(NH - agg['NH']) < 1e-6 and abs(YH - agg['YH']) < 1e-6
check('T11 quadrature agrees with an independent midpoint rule', ok)

# 12. Pure unbundling in the weak bundle of Figure 4 at m = 0 (c = 0.05 below c lower(0)), and
#     employment never above the population (unit mass)
l0, u0 = M.c_cutoffs(p4, 0.0)
r = M.equilibrium(p4, 0.0, 0.05)
check('T12 weak bundle of Figure 4 is pure unbundling at m = 0', 0.05 < l0 and r['NH'] == 0.0)
check('T12b labour income at most revenue, employment at most one', r['Wpop'] <= r['P'] * r['Y'] and r['N'] <= 1 + 1e-12)

# 13. Proposition 5 sign condition (36) agrees with the sign of the employment change in pure unbundling
m, h = 1.5, 1e-4
rm, rp = M.equilibrium(p4, m - h, 0.05), M.equilibrium(p4, m + h, 0.05)
dlnY = (math.log(rp['Y']) - math.log(rm['Y'])) / (2 * h)
dlnmu = (math.log(p4.muA(m + h)) - math.log(p4.muA(m - h))) / (2 * h)
falls = rp['N'] < rm['N']
check('T13 Proposition 5 condition (36) matches the employment change', falls == (dlnY / p4.eps > p4.alpha * dlnmu))

with open(os.path.join(HERE, 'RESULT.txt'), 'w') as f:
    for name, ok in results:
        f.write(f"{'passed' if ok else 'FAILED'}  {name}\n")
    f.write(f"{sum(o for _, o in results)} of {len(results)} passed\n")
print(open(os.path.join(HERE, 'RESULT.txt')).read())

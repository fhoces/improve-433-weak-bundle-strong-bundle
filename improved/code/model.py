"""The model of Garicano, Li and Wu (2026), "Weak Bundle, Strong Bundle", CEPR DP 21453,
solved numerically from the equations printed in the paper. Equation numbers refer to the paper.

Worker types s = (s1, s2) are uniform on [s1lo, s1hi] x [s2lo, s2hi]. Integrals over s2 are in
closed form; integrals over s1 use adaptive quadrature with the kinks of the bundled participation
threshold as break points. The endogenous-price equilibrium (31) is found by bracketing root search
on tau, which is unique by Proposition 4.
"""
from dataclasses import dataclass, field
from typing import Callable
import math
from scipy.integrate import quad
from scipy.optimize import brentq


@dataclass
class Params:
    alpha: float
    eta: float
    muH: Callable[[float], float]
    muA: Callable[[float], float]
    eps: float = None          # demand elasticity in P(Y) = Y^(-1/eps), (29)
    Ubar: float = None         # outside option
    s1lo: float = 0.2
    s1hi: float = 1.0
    s2lo: float = 0.2
    s2hi: float = 1.0
    quad_tol: float = 1e-12    # epsabs and epsrel of the s1 quadrature

    @property
    def kappa(self):           # (7)
        return 1 - self.alpha * (1 - self.eta)

    @property
    def OmegaH(self):          # (9)
        a, e, k = self.alpha, self.eta, self.kappa
        return (a * e / k) ** (a * e) * ((1 - a) / k) ** (1 - a)

    @property
    def g(self):               # uniform density
        return 1.0 / ((self.s1hi - self.s1lo) * (self.s2hi - self.s2lo))


def time_split(p):             # (6)
    return p.alpha * p.eta / p.kappa, (1 - p.alpha) / p.kappa


def yH(p, s1, s2, m):          # (8)
    return p.OmegaH * p.muH(m) ** (p.alpha * (1 - p.eta)) * s1 ** (p.alpha * p.eta) * s2 ** (1 - p.alpha)


def yU(p, s2, m, c):           # (5)
    return (1 - c) * p.muA(m) ** p.alpha * s2 ** (1 - p.alpha)


def wH(p, P, s1, s2, m):       # (11)
    return p.kappa * P * yH(p, s1, s2, m)


def wU(p, P, s2, m, c):        # (12)
    return (1 - p.alpha) * P * yU(p, s2, m, c)


def Gamma(p, m):               # (13)
    return p.muA(m) ** p.alpha / p.muH(m) ** (p.alpha * (1 - p.eta))


def s1_star(p, m, c):          # (15)
    a, e = p.alpha, p.eta
    return ((1 - a) * (1 - c) * Gamma(p, m) / (p.kappa * p.OmegaH)) ** (1 / (a * e))


def c_cutoffs(p, m):           # (17), (18): (c lower, c upper)
    a, e = p.alpha, p.eta
    base = p.kappa * p.OmegaH * p.muH(m) ** (a * (1 - e)) / ((1 - a) * p.muA(m) ** a)
    return 1 - base * p.s1hi ** (a * e), 1 - base * p.s1lo ** (a * e)


def bH(p, s1, tau, m):         # (21)
    a, e = p.alpha, p.eta
    return (tau / (p.kappa * p.OmegaH * p.muH(m) ** (a * (1 - e)) * s1 ** (a * e))) ** (1 / (1 - a))


def bU(p, tau, m, c):          # (22)
    a = p.alpha
    return (tau / ((1 - a) * (1 - c) * p.muA(m) ** a)) ** (1 / (1 - a))


def _clip2(p, b):
    return min(max(b, p.s2lo), p.s2hi)


def _I(p, b):                  # integral of s2^(1-alpha) from b to s2hi
    k = 2 - p.alpha
    return (p.s2hi ** k - b ** k) / k


def aggregates(p, tau, m, c):
    """Employment and gross output in each form at relative price tau, (23) to (26)."""
    a, e = p.alpha, p.eta
    s1s = s1_star(p, m, c)
    # unbundled: s1 < s1*, s2 >= bU
    wU_ = max(0.0, min(s1s, p.s1hi) - p.s1lo)
    b = _clip2(p, bU(p, tau, m, c))
    NU = p.g * wU_ * (p.s2hi - b)
    YU = p.g * (1 - c) * p.muA(m) ** a * wU_ * _I(p, b)
    # bundled: s1 >= s1*, s2 >= bH(s1)
    lo = max(s1s, p.s1lo)
    NH = YH = 0.0
    if lo < p.s1hi:
        A = p.kappa * p.OmegaH * p.muH(m) ** (a * (1 - e))
        brk = []
        for bb in (p.s2lo, p.s2hi):    # s1 where bH(s1) = bb
            x = (tau / (A * bb ** (1 - a))) ** (1 / (a * e))
            if lo < x < p.s1hi:
                brk.append(x)
        kw = dict(epsabs=p.quad_tol, epsrel=p.quad_tol, limit=200, points=brk or None)
        NH = p.g * quad(lambda s1: p.s2hi - _clip2(p, bH(p, s1, tau, m)), lo, p.s1hi, **kw)[0]
        cH = p.OmegaH * p.muH(m) ** (a * (1 - e))
        YH = p.g * cH * quad(lambda s1: s1 ** (a * e) * _I(p, _clip2(p, bH(p, s1, tau, m))), lo, p.s1hi, **kw)[0]
    return dict(NU=NU, YU=YU, NH=NH, YH=YH, s1_star=s1s)


def equilibrium(p, m, c):
    """Endogenous-price equilibrium (31): tau = Ubar * Y(tau)^(1/eps)."""
    F = lambda t: t - p.Ubar * max(sum_Y(p, t, m, c), 1e-300) ** (1 / p.eps)
    lo, hi = 1e-12, 1.0
    while F(hi) < 0:
        hi *= 2
    tau = brentq(F, lo, hi, xtol=1e-15, rtol=1e-14, maxiter=500)
    agg = aggregates(p, tau, m, c)
    Y = agg['YH'] + agg['YU']
    P = p.Ubar / tau
    a = p.alpha
    out = dict(tau=tau, P=P, Y=Y, N=agg['NH'] + agg['NU'],
               Wpop=P * (p.kappa * agg['YH'] + (1 - a) * agg['YU']),   # (38)
               residual=F(tau), P_demand=Y ** (-1 / p.eps), **agg)
    return out


def sum_Y(p, tau, m, c):
    agg = aggregates(p, tau, m, c)
    return agg['YH'] + agg['YU']


def chosen_earnings(p, P, s1, s2, m, c, outside=True):
    """Welfare of a fixed type, (20): max of the outside option, (39) and (41)."""
    v = max(wH(p, P, s1, s2, m), wU(p, P, s2, m, c))
    return max(v, p.Ubar) if outside else v


def fig4_params(**kw):
    d = dict(alpha=0.50, eta=0.85, muH=lambda m: 1 + 0.2 * m, muA=lambda m: 1.5 + 2 * m, eps=0.85, Ubar=0.40)
    d.update(kw)
    return Params(**d)


def fig1_params(**kw):         # Figures 1 to 3
    d = dict(alpha=0.50, eta=0.75, muH=lambda m: 1 + m, muA=lambda m: 1.5 + 1.5 * m, eps=0.8, Ubar=0.60)
    d.update(kw)
    return Params(**d)

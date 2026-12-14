"""RF copper for the FR-4 build (rev 0.2): first-cut dimensions, and how they were found.

Run from the repository root:  python3 scripts/kicad/rf_design.py
It prints every dimension and the numbers behind it. board.py and
patch_footprint.py import DESIGN from here, so the board is drawn from these
numbers and nowhere else. Plain Python, no packages, so KiCad's own Python can
import it too.

None of this is verified. The numbers come from closed-form models and need the
Momentum checks in docs/fr4_rf_redesign.md before boards are ordered.

Substrates (only the dielectric between the top copper and the ground plane matters):
  RO4350B  0.254 mm, Er 3.66 (Rogers' design value), loss tangent 0.0037. Rev 0.1,
           and the substrate Infineon's matching structures are drawn for.
  FR-4     0.2104 mm of 7628 prepreg, JLCPCB stack JLC04121H-7628. JLCPCB gives Er 4.4
           for impedance work, a low-frequency figure. FR-4's Er falls with frequency,
           so 4.3 is assumed at 24 GHz, give or take 0.15. Loss tangent 0.02, assumed.

Method:
  Lines     Hammerstad and Jensen (1980) for impedance and effective Er, with their
            correction for 35 um copper, and Kirschning and Jansen (1982) for the rise
            of effective Er with frequency.
  Matching  Infineon gives its matching structures and isolation stubs for RO4350B only,
            and does not publish the chip's own pad impedance. Each section is moved to
            FR-4 keeping its characteristic impedance and its electrical length at
            24.125 GHz. A chain of line sections with the same impedances and electrical
            lengths transforms any load the same way, so the chip's impedance is not
            needed. Not carried over exactly: the steps between sections, the ends of the
            taper and the pad itself. Momentum has to check those.
  Patch     Transmission-line model (Balanis, Antenna Theory, chapter 14), calibrated on
            the Momentum result for the RO4350B patch: 3.17 mm long, resonant at 24.2 GHz,
            75.5 % radiation efficiency, matched at a 1.09 mm inset.
"""
import math

C0 = 299.792458                 # speed of light in mm x GHz
ETA0 = 376.730313668            # impedance of free space, ohm
MU0 = 4e-7 * math.pi
SIGMA_CU = 5.8e7                # S/m
F0 = 24.125                     # GHz, middle of the band the chip is tuned to

ROGERS = dict(name="RO4350B, 0.254 mm", h=0.254, er=3.66, tand=0.0037, t=0.035)
FR4 = dict(name="FR-4 7628, 0.2104 mm", h=0.2104, er=4.3, tand=0.02, t=0.035)
ER_DOUBT = 0.15                 # +/- on FR-4's Er at 24 GHz
ROUGH = 2.0                     # extra conductor loss of JLCPCB's standard copper at 24 GHz (assumed)

# The rev 0.1 copper that is moved: Infineon UG133248 Fig. 13 and 17, and the patch simulated in
# Momentum (README, "Single patch element"). Lengths and widths in mm.
TAPER_R = (0.95, 0.30, 0.60)                        # length, start width, end width; from the pad's outer edge
MATCH_R = {"RX": [(1.10, 0.60), (1.30, 1.10)],      # the sections after the taper: length, width
           "TX": [(1.30, 0.60), (1.29, 1.10)]}
STUB_R = dict(w=0.34, l=1.75, via=0.15)             # isolation stub, and Infineon's via at its end (to In1)
PATCH_R = dict(W=4.07, L=3.17, inset=1.09, gap=0.20, feed=0.54, f=24.2, eta=0.755)
VIA = 0.2                                           # drill of our smallest through via
GAP = 0.20                                          # inset gap each side of the feed, kept as on rev 0.1


# ---- microstrip ----------------------------------------------------------------------------
def _z_air(u):
    f = 6 + (2 * math.pi - 6) * math.exp(-(30.666 / u) ** 0.7528)
    return ETA0 / (2 * math.pi) * math.log(f / u + math.sqrt(1 + (2 / u) ** 2))


def _e_static(u, er):
    a = 1 + math.log((u ** 4 + (u / 52) ** 2) / (u ** 4 + 0.432)) / 49 + math.log(1 + (u / 18.1) ** 3) / 18.7
    b = 0.564 * ((er - 0.9) / (er + 3)) ** 0.053
    return (er + 1) / 2 + (er - 1) / 2 * (1 + 10 / u) ** (-a * b)


def line(w, sub, f=F0):
    """A strip w mm wide on sub: (impedance in ohm, effective Er at f GHz)."""
    h, er, t = sub["h"], sub["er"], sub["t"]
    u = w / h
    du1 = t / (math.pi * h) * math.log(1 + 4 * math.e / (t / h / math.tanh(math.sqrt(6.517 * u)) ** 2))
    dur = 0.5 * (1 + 1 / math.cosh(math.sqrt(er - 1))) * du1
    e_r = _e_static(u + dur, er)
    z0 = _z_air(u + dur) / math.sqrt(e_r)
    e0 = e_r * (_z_air(u + du1) / _z_air(u + dur)) ** 2
    fn = f * h                                                   # Kirschning and Jansen, GHz x mm
    p1 = 0.27488 + (0.6315 + 0.525 / (1 + 0.0157 * fn) ** 20) * u - 0.065683 * math.exp(-8.7513 * u)
    p2 = 0.33622 * (1 - math.exp(-0.03442 * er))
    p3 = 0.0363 * math.exp(-4.6 * u) * (1 - math.exp(-(fn / 38.7) ** 4.97))
    p4 = 1 + 2.751 * (1 - math.exp(-(er / 15.916) ** 8))
    p = p1 * p2 * ((0.1844 + p3 * p4) * fn) ** 1.5763
    return z0, er - (er - e0) / (1 + p)


def width(z0, sub):
    """Strip width in mm for an impedance."""
    lo, hi = 0.02, 6.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if line(mid, sub)[0] > z0 else (lo, mid)
    return (lo + hi) / 2


def beta(w, sub):
    """Phase constant at F0, radians per mm."""
    return 2 * math.pi * F0 / C0 * math.sqrt(line(w, sub)[1])


def loss_db_per_mm(w, sub, rough=1.0):
    """Dielectric plus conductor loss of a line at F0 (conductor loss for a wide strip)."""
    z0, e = line(w, sub)
    er, lam = sub["er"], C0 / F0
    a_d = 8.686 * math.pi / lam * er * (e - 1) * sub["tand"] / (math.sqrt(e) * (er - 1))
    rs = math.sqrt(math.pi * F0 * 1e9 * MU0 / SIGMA_CU)
    a_c = 8.686 * rs / (z0 * w * 1e-3) * 1e-3 * rough
    return a_d + a_c


# ---- moving a structure from RO4350B to FR-4 --------------------------------------------------
def move_section(l, w):
    """Same impedance and electrical length on FR-4: (length, width)."""
    w2 = width(line(w, ROGERS)[0], FR4)
    return l * beta(w, ROGERS) / beta(w2, FR4), w2


def move_taper(l, w0, w1, n=200):
    """A linear taper, kept equal in end impedances and in electrical length: (length, w0, w1)."""
    theta = sum(beta(w0 + (w1 - w0) * (i + 0.5) / n, ROGERS) for i in range(n)) * l / n
    a, b = width(line(w0, ROGERS)[0], FR4), width(line(w1, ROGERS)[0], FR4)
    b_mean = sum(beta(a + (b - a) * (i + 0.5) / n, FR4) for i in range(n)) / n
    return theta / b_mean, a, b


def via_nh(h, d):
    """Inductance of a via d mm across through h mm of dielectric, nH (Goldfarb and Pucel, 1991)."""
    r = d / 2
    s = math.hypot(r, h)
    return 0.2 * (h * math.log((h + s) / r) + 1.5 * (r - s))


def move_stub():
    """The grounded isolation stub. Its via is shorter on FR-4, so the line grows a little
    to keep the electrical length of line plus via: (length, width)."""
    z = line(STUB_R["w"], ROGERS)[0]
    w2 = width(z, FR4)
    via = lambda nh: math.atan(2 * math.pi * F0 * nh / z)
    theta = beta(STUB_R["w"], ROGERS) * STUB_R["l"] + via(via_nh(ROGERS["h"], STUB_R["via"]))
    return (theta - via(via_nh(FR4["h"], VIA))) / beta(w2, FR4), w2


# ---- the patch -----------------------------------------------------------------------------------
def patch_width(sub):
    """Width for good radiation efficiency (Balanis 14-6). It gave the 4.07 mm of rev 0.1."""
    return C0 / (2 * F0) * math.sqrt(2 / (sub["er"] + 1))


def patch_f(W, L, sub):
    """Resonance of the TM010 mode, GHz, transmission-line model with fringing (Balanis 14-1 to 14-3)."""
    h, er = sub["h"], sub["er"]
    e = (er + 1) / 2 + (er - 1) / 2 * (1 + 12 * h / W) ** -0.5
    dl = 0.412 * h * (e + 0.3) * (W / h + 0.264) / ((e - 0.258) * (W / h + 0.8))
    return C0 / (2 * math.sqrt(e) * (L + 2 * dl))


K_F = PATCH_R["f"] / patch_f(PATCH_R["W"], PATCH_R["L"], ROGERS)    # the model's error, from Momentum


def patch_length(W, sub, f=F0):
    """Length that resonates at f, with the calibration applied."""
    lo, hi = 1.0, 6.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if K_F * patch_f(W, mid, sub) > f else (lo, mid)
    return (lo + hi) / 2


def patch_q(W, L, sub, rough=1.0):
    """Quality factors at F0: (total, radiation). Radiation Q from Jackson and Alexopoulos (1991)."""
    lam, er, h = C0 / F0, sub["er"], sub["h"]
    q_rad = 1 / (math.sqrt(2) * 3.771 * (er - 1) / er ** 2 * h / lam * W / L)
    q_d = 1 / sub["tand"]
    q_c = h * 1e-3 * math.sqrt(math.pi * F0 * 1e9 * MU0 * SIGMA_CU) / rough
    return 1 / (1 / q_rad + 1 / q_d + 1 / q_c), q_rad


def _j0(x, n=96):
    return sum(math.cos(x * math.sin(math.pi * (i + 0.5) / n)) for i in range(n)) / n


def edge_ohm(W, L, n=240):
    """Radiation resistance at the radiating edge, slots and their mutual conductance (Balanis 14-12 to 14-18)."""
    k = 2 * math.pi * F0 / C0
    g1 = g12 = 0.0
    for i in range(n):
        th = math.pi * (i + 0.5) / n
        c, s = math.cos(th), math.sin(th)
        x = (math.sin(k * W / 2 * c) / c) ** 2 * s ** 3
        g1 += x
        g12 += x * _j0(k * L * s)
    scale = math.pi / n / (120 * math.pi ** 2)
    return 1 / (2 * (g1 + g12) * scale)


def efficiency(W, L, sub, rough=1.0):
    q, q_rad = patch_q(W, L, sub, rough)
    return q / q_rad


def inset_for(W, L, sub, rough=1.0, z=50.0):
    """Inset depth for z ohm. Losses lower the edge resistance in proportion to the efficiency;
    the rev 0.1 patch, matched at 1.09 mm in Momentum, calibrates the model."""
    pr = PATCH_R
    r_r = z / math.cos(math.pi * pr["inset"] / pr["L"]) ** 2                    # what Momentum found
    model = lambda W_, L_, s, rg: edge_ohm(W_, L_) * efficiency(W_, L_, s, rg)
    r_edge = r_r * model(W, L, sub, rough) / model(pr["W"], pr["L"], ROGERS, 1.0)
    return L / math.pi * math.acos(math.sqrt(z / r_edge)), r_edge


# ---- the design ------------------------------------------------------------------------------------
def r2(x):
    return round(x + 1e-9, 2)


def design():
    w50 = width(50.0, FR4)
    lt, a, b = move_taper(*TAPER_R)
    match = {side: [move_section(l, w) for l, w in secs] for side, secs in MATCH_R.items()}
    ls, ws = move_stub()
    W = patch_width(FR4)
    L = patch_length(W, FR4)
    inset, _ = inset_for(W, L, FR4, ROUGH)
    return dict(
        substrate=FR4, w50=r2(w50),
        taper=(r2(lt), r2(a), r2(b)),
        match={side: [(r2(l), r2(w)) for l, w in secs] for side, secs in match.items()},
        stub=dict(l=r2(ls), w=r2(ws)),
        patch=dict(W=r2(W), L=r2(L), inset=r2(inset), gap=GAP, feed=r2(w50)),
    )


DESIGN = design()


def report():
    d = DESIGN
    p, pr = d["patch"], PATCH_R
    print("Substrates:", ROGERS["name"], "Er", ROGERS["er"], "|", FR4["name"], "Er", FR4["er"], "(assumed at 24 GHz)")
    print("\nModel check on RO4350B: 50 ohm is %.3f mm wide (Infineon draws 0.52 mm, the rev 0.1 patch used 0.54 mm)"
          % width(50.0, ROGERS))
    print("\n50 ohm line on FR-4: %.2f mm wide, effective Er %.2f" % (d["w50"], line(d["w50"], FR4)[1]))

    print("\nMatching structures, from the outer edge of the chip's pad outwards:")
    print("  %-9s %-24s %-24s %s" % ("", "RO4350B (Infineon)", "FR-4 (moved)", "impedance"))
    lt, a, b = d["taper"]
    print("  %-9s %-24s %-24s %.0f to %.0f ohm" % ("taper", "%.2f long, %.2f to %.2f" % TAPER_R,
          "%.2f long, %.2f to %.2f" % (lt, a, b), line(TAPER_R[1], ROGERS)[0], line(TAPER_R[2], ROGERS)[0]))
    for side in ("TX", "RX"):
        for (l, w), (l2, w2) in zip(MATCH_R[side], d["match"][side]):
            print("  %-9s %-24s %-24s %.0f ohm" % (side, "%.2f long, %.2f wide" % (l, w),
                  "%.2f long, %.2f wide" % (l2, w2), line(w, ROGERS)[0]))
        total_r = TAPER_R[0] + sum(l for l, _ in MATCH_R[side])
        total_f = lt + sum(l for l, _ in d["match"][side])
        print("  %-9s %-24s %-24s" % ("", "total %.2f" % total_r, "total %.2f" % total_f))

    s = d["stub"]
    print("\nIsolation stub: RO4350B %.2f wide, %.2f long, %.2f mm via (%.3f nH)  ->  FR-4 %.2f wide, %.2f long,"
          " %.1f mm via (%.3f nH). %.0f ohm."
          % (STUB_R["w"], STUB_R["l"], STUB_R["via"], via_nh(ROGERS["h"], STUB_R["via"]), s["w"], s["l"], VIA,
             via_nh(FR4["h"], VIA), line(STUB_R["w"], ROGERS)[0]))

    q_r, _ = patch_q(pr["W"], pr["L"], ROGERS)
    q_f, _ = patch_q(p["W"], p["L"], FR4, ROUGH)
    eta_r, eta_f = efficiency(pr["W"], pr["L"], ROGERS), efficiency(p["W"], p["L"], FR4, ROUGH)
    print("\nPatch            RO4350B (rev 0.1)    FR-4 (first cut)")
    print("  width          %.2f                 %.2f" % (pr["W"], p["W"]))
    print("  length         %.2f                 %.2f" % (pr["L"], p["L"]))
    print("  inset          %.2f                 %.2f   (edge resistance %.0f ohm on FR-4)"
          % (pr["inset"], p["inset"], inset_for(p["W"], p["L"], FR4, ROUGH)[1]))
    print("  feed, gaps     %.2f, %.2f           %.2f, %.2f" % (pr["feed"], pr["gap"], p["feed"], p["gap"]))
    print("  model calibration: resonance x %.4f, from 24.2 GHz in Momentum" % K_F)
    bw = lambda q: 0.667 / q * F0 * 1000                               # -10 dB band of a matched resonator, MHz
    k_bw = 480 / bw(q_r)                                               # Momentum gave 23.97 to 24.45 GHz
    print("  Q, -10 dB band %.0f, %.0f MHz (Momentum 480)   %.0f, about %.0f MHz after the same correction"
          % (q_r, bw(q_r), q_f, bw(q_f) * k_bw))
    k_eta = pr["eta"] / eta_r
    print("  efficiency     %.0f %% (Momentum)        about %.0f %%  (model %.2f x %.2f calibration)"
          % (100 * pr["eta"], 100 * eta_f * k_eta, eta_f, k_eta))
    d_gain = 10 * math.log10(eta_f / eta_r)
    print("  gain           6.05 dBi (Momentum)    about %.1f dBi, from the efficiency alone" % (6.05 + d_gain))

    print("\nResonance of the FR-4 patch if Er is not 4.3:")
    for er in (4.0, 4.1, 4.15, 4.2, 4.3, 4.4, 4.45, 4.5):
        sub = dict(FR4, er=er)
        print("  Er %.2f -> %.3f GHz" % (er, K_F * patch_f(p["W"], p["L"], sub)))
    dl = 0.025
    print("  and +/-%.3f mm of etching on the length moves it by about %.0f MHz"
          % (dl, 1000 * K_F * abs(patch_f(p["W"], p["L"] - dl, FR4) - patch_f(p["W"], p["L"] + dl, FR4)) / 2))

    run = 4.0 + (9.0 - (TAPER_R[0] + 1.2 + 2.5))                       # rough length of line from structure to patch
    print("\nLine loss at 24.125 GHz, per mm:  RO4350B %.3f dB, FR-4 %.3f dB (with %.0fx rough copper);"
          " about %.1f dB more per antenna over %.0f mm of line"
          % (loss_db_per_mm(0.52, ROGERS), loss_db_per_mm(d["w50"], FR4, ROUGH), ROUGH,
             run * (loss_db_per_mm(d["w50"], FR4, ROUGH) - loss_db_per_mm(0.52, ROGERS)), run))


if __name__ == "__main__":
    report()

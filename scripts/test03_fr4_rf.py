"""Test 03: checks for the FR-4 RF copper (rev 0.2), before any Momentum run.

Copy this file AND scripts/kicad/rf_design.py into the same folder, then run inside
the ADS Python console (Tools > Python Console) with:
    %run C:/Users/nicholascarrano/MCPtest_wrk/claude/test03_fr4_rf.py

Part 1, circuit simulator, nothing in the workspace is touched: Infineon's matching
structures and isolation stub on RO4350B against their FR-4 versions, with ADS's own
microstrip models (MSUB, MTAPER, MSTEP, MLIN). If the move to FR-4 worked, each pair
presents the same impedance to the chip. The dataset is copied into the workspace as
test03_matching for Data Display. Ports:
     1, 2   RO4350B TX structure   (1 is the chip side; 2 is 50 ohm line, 50 ohm load)
     3, 4   FR-4 TX structure
     5, 6   RO4350B RX structure
     7, 8   FR-4 RX structure
     9      RO4350B isolation stub, its via as an inductor to ground
    10      FR-4 isolation stub
    11, 12  10 mm of FR-4 50 ohm line
Plot S(1,1) with S(3,3), and S(5,5) with S(7,7), on one Smith chart each: the
traces should lie on top of each other. S(9,9) with S(10,10) likewise.

Part 2 draws NEW layout cells in patch_lib for Momentum, on the "cond" layer, with
pins. Nothing existing is modified:
    fr4_patch        FR-4 patch with a straight 4 mm feed, pin at the feed end
    fr4_match_tx     FR-4 TX structure plus 1 mm of 50 ohm line; P1 chip side, P2 line end
    fr4_match_rx     the same for RX
    ro4350_match_tx  Infineon's TX structure on RO4350B, laid out the same way
    ro4350_match_rx  the same for RX
Momentum setup is in docs/fr4_rf_redesign.md.
"""
import shutil
import sys
import traceback
from pathlib import Path

HERE = Path(r"C:/Users/nicholascarrano/MCPtest_wrk/claude")
OUT = HERE / "test03_out"
RESULT = HERE / "test03_result.txt"
# patch_lib has the layout layers (cond, hole) and the substrates. MCPtest_lib has only
# schematic layers, so a substrate there shows its layers as <undefined>.
LIB = "patch_lib"
lines = []


def log(*a):
    s = " ".join(str(x) for x in a)
    lines.append(s)
    print(s)


def structures(rf):
    """Each matching structure as (substrate, side, taper (l, w0, w1), [(l, w), ...], 50 ohm width)."""
    d = rf.DESIGN
    return [("R", "TX", rf.TAPER_R, rf.MATCH_R["TX"], 0.52), ("F", "TX", d["taper"], d["match"]["TX"], d["w50"]),
            ("R", "RX", rf.TAPER_R, rf.MATCH_R["RX"], 0.52), ("F", "RX", d["taper"], d["match"]["RX"], d["w50"])]


def netlist(rf):
    d = rf.DESIGN
    sub = {"R": rf.ROGERS, "F": rf.FR4}
    out = ["Options ResourceUsage=yes UseNutmegFormat=no"]
    for k, s in sub.items():
        out.append(f'model MSub{k} MSUB H={s["h"]} mm Er={s["er"]} Mur=1 Cond=5.8E+7 Hu=3.9e+34 mil '
                   f'T={s["t"]} mm TanD={s["tand"]} Rough=0 mm')
    port = 1
    for k, side, (lt, w0, w1), secs, w50 in structures(rf):
        n = f"{k}{side}"
        out.append(f"Port:P{port} {n}_0 0 Num={port} Z=50 Ohm")
        out.append(f'MTAPER:TAP_{n} {n}_0 {n}_1 Subst="MSub{k}" W1={w0} mm W2={w1} mm L={lt} mm')
        node, w_prev = 1, w1
        for i, (l, w) in enumerate(secs):
            if abs(w - w_prev) > 1e-9:
                out.append(f'MSTEP:ST_{n}{i} {n}_{node} {n}_{node + 1} Subst="MSub{k}" W1={w_prev} mm W2={w} mm')
                node += 1
            out.append(f'MLIN:TL_{n}{i} {n}_{node} {n}_{node + 1} Subst="MSub{k}" W={w} mm L={l} mm')
            node, w_prev = node + 1, w
        out.append(f'MSTEP:ST_{n}e {n}_{node} {n}_{node + 1} Subst="MSub{k}" W1={w_prev} mm W2={w50} mm')
        out.append(f'MLIN:TL_{n}e {n}_{node + 1} {n}_{node + 2} Subst="MSub{k}" W={w50} mm L=1.0 mm')
        out.append(f"Port:P{port + 1} {n}_{node + 2} 0 Num={port + 1} Z=50 Ohm")
        port += 2
    stubs = [("R", rf.STUB_R["w"], rf.STUB_R["l"], rf.via_nh(rf.ROGERS["h"], rf.STUB_R["via"])),
             ("F", d["stub"]["w"], d["stub"]["l"], rf.via_nh(rf.FR4["h"], rf.VIA))]
    for k, w, l, nh in stubs:
        out.append(f"Port:P{port} S{k}_0 0 Num={port} Z=50 Ohm")
        out.append(f'MLIN:STUB_{k} S{k}_0 S{k}_1 Subst="MSub{k}" W={w} mm L={l} mm')
        out.append(f"L:LV_{k} S{k}_1 0 L={nh:.4f} nH R=0")
        port += 1
    out.append(f"Port:P{port} L_0 0 Num={port} Z=50 Ohm")
    out.append(f'MLIN:TL_50 L_0 L_1 Subst="MSubF" W={d["w50"]} mm L=10 mm')
    out.append(f"Port:P{port + 1} L_1 0 Num={port + 1} Z=50 Ohm")
    out.append('S_Param:SP1 CalcS=yes CalcY=no CalcZ=no SweepVar="freq" SweepPlan="SP1_stim"')
    out.append("SweepPlan: SP1_stim Start=22 GHz Stop=26.25 GHz Step=0.125 GHz")
    return "\n".join(out) + "\n"


def outline_match(taper, secs, w50, tail=1.0):
    """Polygon of a structure along +x from x = 0 (chip side), with `tail` mm of 50 ohm line."""
    lt, w0, w1 = taper
    top = [(0.0, w0 / 2), (lt, w1 / 2)]
    x = lt
    for l, w in secs + [(tail, w50)]:
        if abs(top[-1][1] - w / 2) > 1e-9:
            top.append((x, w / 2))
        x += l
        top.append((x, w / 2))
    return top + [(px, -hy) for px, hy in reversed(top)], x


def outline_patch(p, lf=4.0):
    W, L, D, G, WF = p["W"], p["L"], p["inset"], p["gap"], p["feed"]
    xc = W / 2
    x1, x2, x3, x4 = xc - WF / 2 - G, xc - WF / 2, xc + WF / 2, xc + WF / 2 + G
    return [(0, 0), (x1, 0), (x1, D), (x2, D), (x2, -lf), (x3, -lf), (x3, D), (x4, D), (x4, 0),
            (W, 0), (W, L), (0, L)], (xc, -lf)


try:
    sys.path.insert(0, str(HERE))
    import rf_design as rf
    log("rf_design loaded; FR-4 Er", rf.FR4["er"], "| 50 ohm", rf.DESIGN["w50"], "mm | patch", rf.DESIGN["patch"])

    # ---- part 1: circuit check ---------------------------------------------------------
    import numpy as np
    from keysight.edatoolbox import ads
    import keysight.ads.dataset as dataset

    OUT.mkdir(parents=True, exist_ok=True)
    nl = netlist(rf)
    (HERE / "test03_netlist.txt").write_text(nl)
    ads.CircuitSimulator().run_netlist(nl, output_dir=str(OUT))
    ds_files = sorted(OUT.glob("*.ds"), key=lambda p: p.stat().st_mtime)
    if not ds_files:
        raise RuntimeError("no dataset produced; see the files in " + str(OUT))
    data_dir = HERE.parent / "data"
    data_dir.mkdir(exist_ok=True)
    shutil.copyfile(ds_files[-1], data_dir / "test03_matching.ds")
    log("dataset copied to workspace as: test03_matching")

    df = dataset.open(ds_files[-1])["SP1.SP"].to_dataframe().reset_index()
    f = df["freq"].to_numpy(dtype=float) / 1e9
    z = lambda s: 50 * (1 + s) / (1 - s)
    log("\nImpedance seen by the chip (port 1 side, far end in 50 ohm), ohm:")
    log("  GHz      TX RO4350B        TX FR-4           RX RO4350B        RX FR-4")
    for fq in (23.75, 24.0, 24.125, 24.25, 24.5):
        i = int(np.argmin(abs(f - fq)))
        row = [z(df[f"S[{p},{p}]"].to_numpy(dtype=complex)[i]) for p in (1, 3, 5, 7)]
        log(f"  {f[i]:<7.3f}  " + "  ".join(f"{v.real:6.1f}{v.imag:+7.1f}j" for v in row))
    i = int(np.argmin(abs(f - 24.125)))
    zs = [z(df[f"S[{p},{p}]"].to_numpy(dtype=complex)[i]) for p in (9, 10)]
    log("\nIsolation stub input at 24.125 GHz: RO4350B %s, FR-4 %s ohm" % (f"{zs[0]:.1f}", f"{zs[1]:.1f}"))
    s11 = df["S[11,11]"].to_numpy(dtype=complex)
    log("FR-4 50 ohm line, worst S11 22 to 26 GHz: %.1f dB" % (20 * np.log10(np.abs(s11).max())))

    # ---- part 2: layouts for Momentum ----------------------------------------------------------
    from keysight.ads import de
    from keysight.ads.de import db_uu

    # The cells go into patch_lib, so the MCPtest_wrk workspace has to be open in ADS.
    # If no workspace is open, open it. One that is already open is left alone.
    WRK = HERE.parent
    try:
        if de.workspace_is_open():
            log("\na workspace is already open; drawing into", LIB)
        else:
            de.open_workspace(str(WRK))
            log("\nopened workspace", WRK)
    except Exception as e:  # noqa: BLE001
        log("\ncould not check or open the workspace:", repr(e))

    def new_layout(cell):
        for i in range(1, 20):
            name = cell if i == 1 else f"{cell}_{i}"
            try:
                return db_uu.create_layout(f"{LIB}:{name}:layout"), name
            except Exception as e:  # noqa: BLE001
                if "not open" in str(e):
                    raise RuntimeError(
                        f"{LIB} is not open. In the ADS main window use File > Open > Workspace, "
                        f"choose {WRK}, then run this script again.") from e
                log(f"could not create {name}: {e!r}")
        raise RuntimeError("could not create a layout cell for " + cell)

    def draw(cell, poly, pins):
        design, name = new_layout(cell)
        k = 1e-3 * design.meter_to_uu_factor
        uu = lambda p: (p[0] * k, p[1] * k)
        layer = design.create_layer_id("cond")
        log("  cond layer id in", name, "->", repr(layer))
        design.add_polygon(layer, [uu(p) for p in poly])
        for pin, at in pins:
            term = design.add_term(design.find_or_add_net(pin), pin)
            design.add_pin(term, design.add_dot(layer, uu(at)))
        design.save_design()
        log("drew", f"{LIB}:{name}:layout")

    poly, feed = outline_patch(rf.DESIGN["patch"])
    draw("fr4_patch", poly, [("P1", feed)])
    for k, side, taper, secs, w50 in structures(rf):
        poly, x_end = outline_match(taper, secs, w50)
        cell = ("fr4" if k == "F" else "ro4350") + "_match_" + side.lower()
        draw(cell, poly, [("P1", (0.0, 0.0)), ("P2", (x_end, 0.0))])
    log("TEST03 FINISHED")
except Exception:
    log("TEST03 FAILED")
    log(traceback.format_exc())
finally:
    RESULT.write_text("\n".join(lines), encoding="utf-8")
    print("Result written to", RESULT)

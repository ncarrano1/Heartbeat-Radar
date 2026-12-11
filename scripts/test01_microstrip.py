"""Test 01: 50-ohm microstrip line, S-parameters 20-28 GHz.

Run inside the ADS Python console (Tools > Python Console) with:
    %run C:/Users/nicholascarrano/MCPtest_wrk/claude/test01_microstrip.py

It does not touch any design in the workspace. It runs a small netlist through
the circuit simulator and writes everything it learns to
    MCPtest_wrk/claude/test01_result.txt
"""
import os
import traceback
from pathlib import Path

HERE = Path(r"C:/Users/nicholascarrano/MCPtest_wrk/claude")
OUT = HERE / "test01_out"
RESULT = HERE / "test01_result.txt"
lines = []


def log(*a):
    s = " ".join(str(x) for x in a)
    lines.append(s)
    print(s)


NETLIST = """\
Options ResourceUsage=yes UseNutmegFormat=no
model MSub1 MSUB H=10 mil Er=3.66 Mur=1 Cond=5.8E+7 Hu=3.9e+34 mil T=0.7 mil TanD=0.0037 Rough=0 mil
MLIN:TL1 N__1 N__2 Subst="MSub1" W=21 mil L=200 mil
Port:Term1 N__1 0 Num=1 Z=50 Ohm Noise=yes
Port:Term2 N__2 0 Num=2 Z=50 Ohm Noise=yes
S_Param:SP1 CalcS=yes CalcY=no CalcZ=no SweepVar="freq" SweepPlan="SP1_stim"
SweepPlan: SP1_stim Start=20 GHz Stop=28 GHz Step=0.5 GHz
"""

try:
    import keysight.ads.de as de
    log("is_pde_app:", de.is_pde_app())
    log("workspace open:", de.workspace_is_open())

    OUT.mkdir(parents=True, exist_ok=True)

    from keysight.edatoolbox import ads
    sim = ads.CircuitSimulator()
    log("simulator object:", type(sim).__name__)
    log("simulator methods:", [m for m in dir(sim) if not m.startswith("_")])

    sim.run_netlist(NETLIST, output_dir=str(OUT))
    log("run_netlist returned")

    produced = sorted(p.name for p in OUT.iterdir())
    log("files produced:", produced)

    import keysight.ads.dataset as dataset
    ds_files = [p for p in OUT.iterdir() if p.suffix == ".ds"]
    if not ds_files:
        log("NO DATASET PRODUCED")
        for p in OUT.iterdir():
            if p.suffix in (".log", ".txt", ".out"):
                log("----", p.name, "----")
                log(p.read_text(errors="replace")[-3000:])
    for dsf in ds_files:
        d = dataset.open(dsf)
        log("dataset:", dsf.name)
        try:
            names = list(d.keys())
        except Exception:
            names = [n for n in dir(d) if not n.startswith("_")]
        log("blocks/attrs:", names)
        for name in names:
            try:
                df = d[name].to_dataframe().reset_index()
            except Exception as e:  # noqa: BLE001
                log("  could not read block", name, "->", repr(e))
                continue
            log("  block:", name, "columns:", list(df.columns), "rows:", len(df))
            df.to_csv(HERE / f"test01_{name.replace('.', '_')}.csv", index=False)
            log(df.head(20).to_string())
    # ---- make it visual -------------------------------------------------
    if ds_files:
        import shutil
        import numpy as np
        import matplotlib.pyplot as plt
        from IPython.core import getipython

        newest = max(ds_files, key=lambda p: p.stat().st_mtime)
        # copy into the workspace data folder so ADS Data Display can see it
        data_dir = HERE.parent / "data"
        data_dir.mkdir(exist_ok=True)
        shutil.copyfile(newest, data_dir / "test01_microstrip.ds")
        log("dataset copied to workspace as: test01_microstrip")

        df = dataset.open(newest)["SP1.SP"].to_dataframe().reset_index()
        f = df["freq"].to_numpy(dtype=float) / 1e9
        db = lambda x: 20 * np.log10(np.abs(x.to_numpy(dtype=complex)))

        ip = getipython.get_ipython()
        if ip is not None:
            ip.run_line_magic("matplotlib", "inline")
        fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 3.6))
        a1.plot(f, db(df["S[1,1]"]), lw=2)
        a1.set_title("Reflection, S11"); a1.set_ylabel("dB"); a1.set_xlabel("Frequency (GHz)")
        a2.plot(f, db(df["S[2,1]"]), lw=2)
        a2.set_title("Transmission, S21"); a2.set_ylabel("dB"); a2.set_xlabel("Frequency (GHz)")
        for a in (a1, a2):
            a.grid(alpha=0.3)
        fig.suptitle("50-ohm microstrip, 200 mil long, 10 mil RO4350B")
        fig.tight_layout()
        fig.savefig(HERE / "test01_plot.png", dpi=130)
        plt.show()
        log("plot saved: test01_plot.png")
    log("TEST01 FINISHED")
except Exception:
    log("TEST01 FAILED")
    log(traceback.format_exc())
finally:
    RESULT.write_text("\n".join(lines), encoding="utf-8")
    print("Result written to", RESULT)

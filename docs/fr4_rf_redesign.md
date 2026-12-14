# RF section on FR-4 (rev 0.2)

Rev 0.1 put the antennas on a 0.254 mm Rogers RO4350B layer, because Infineon's
matching structures are drawn for that material. A hybrid Rogers and FR-4 board
was quoted at $1,306 for one bare board, so rev 0.2 moves the whole board to
JLCPCB's standard four-layer FR-4 stack, estimated at about $208 for five boards
with two assembled (see [fab_inquiry.md](fab_inquiry.md)).

Only the RF copper changes: the two patches, the 50 ohm lines, the matching
structures and the isolation stubs. Placement and routing stay as they were.

**Status: first cut. Nothing here is verified.** The dimensions come from
closed-form models in `scripts/kicad/rf_design.py`. They need the checks at the
end of this page before boards are ordered.

## The stack

JLCPCB's JLC04121H-7628, 1.12 mm in all:

| Layer | Material | Thickness |
|---|---|---|
| L1, top copper | Parts, antennas, lines | 35 µm |
| Prepreg | FR-4, 7628 glass | 0.2104 mm |
| L2, ground | | 15 µm |
| Core | FR-4 | 0.6 mm |
| L3, supplies | | 15 µm |
| Prepreg | FR-4, 7628 glass | 0.2104 mm |
| L4, bottom copper | | 35 µm |

Only the 0.2104 mm of prepreg under the top layer matters for the RF copper. It is
close to the 0.254 mm of Rogers it replaces, so the structures keep roughly their
shape and shrink a little.

Two numbers for that layer are assumptions, not data:

- **Dielectric constant 4.3 at 24 GHz.** JLCPCB gives 4.4 for 7628 prepreg, a figure
  for impedance work at low frequency. FR-4's dielectric constant falls slowly with
  frequency, so 4.3 is used, with about 0.15 of doubt either way. This is the
  largest unknown in the design.
- **Loss tangent 0.02**, a typical FR-4 figure. RO4350B's is 0.0037.

## How the dimensions were found

**50 ohm lines.** A standard microstrip model (Hammerstad and Jensen, with
Kirschning and Jansen for the change with frequency). As a check, it gives
0.523 mm for 50 ohm on 0.254 mm RO4350B, against the 0.52 mm Infineon draws. On
the FR-4 layer it gives **0.38 mm**.

**Matching structures and isolation stubs.** Infineon publishes these for
RO4350B only, and does not publish the chip's own pad impedance, so they cannot
be designed from scratch. Instead each section is moved to FR-4 keeping two
things the same: its characteristic impedance (which sets the width) and its
electrical length at 24.125 GHz (which sets the length). A chain of line sections
with the same impedances and electrical lengths transforms any load the same
way, so the chip's impedance is not needed. What does not carry over exactly is
the effect of the steps between sections, the ends of the taper and the pad
itself; the Momentum check below covers those.

The stub also ends in a via, and our 0.2 mm via through 0.21 mm of FR-4 has less
inductance than Infineon's 0.15 mm via through 0.254 mm. The stub line is made a
little longer to keep the same total electrical length.

| Section | Infineon, RO4350B | FR-4 | Impedance |
|---|---|---|---|
| Taper from the pad | 0.95 long, 0.30 to 0.60 wide | 0.90 long, 0.21 to 0.44 wide | 67 to 46 ohm |
| TX first section | 1.30 long, 0.60 wide | 1.22 long, 0.44 wide | 46 ohm |
| TX second section | 1.29 long, 1.10 wide | 1.21 long, 0.82 wide | 31 ohm |
| RX first section | 1.10 long, 0.60 wide | 1.03 long, 0.44 wide | 46 ohm |
| RX second section | 1.30 long, 1.10 wide | 1.22 long, 0.82 wide | 31 ohm |
| Isolation stub | 0.34 wide, 1.75 long | 0.24 wide, 1.70 long | 63 ohm |
| Line after matching | 0.52 wide | 0.38 wide | 50 ohm |

All in mm. As a first check, the same line model gives the impedance each
structure presents to the chip, with 50 ohm at its far end. At 24.125 GHz:

| Structure | RO4350B | FR-4 |
|---|---|---|
| TX | 114 + 7j ohm | 110 + 6j ohm |
| RX | 106 + 39j ohm | 103 + 36j ohm |

The difference amounts to a mismatch of about -35 dB, which does not matter. It
comes mostly from FR-4's higher loss. This check uses the same model that produced
the dimensions, and it leaves out the steps and the pad, so it shows only that the
arithmetic is consistent, not that the copper works.

**Patch.** The standard transmission-line model of a patch (Balanis, *Antenna
Theory*, chapter 14), calibrated on the rev 0.1 patch: the model puts a 3.17 mm
RO4350B patch at 24.07 GHz, Momentum put it at 24.2 GHz, so the model's results
are raised by that 0.53 %. The inset depth comes from the edge resistance, which
falls on FR-4 because the substrate absorbs part of the power; the rev 0.1
patch, matched at a 1.09 mm inset in Momentum, calibrates that too.

| | Rev 0.1, RO4350B | Rev 0.2, FR-4 |
|---|---|---|
| Width | 4.07 mm | 3.82 mm |
| Length | 3.17 mm | 2.96 mm |
| Inset depth | 1.09 mm | 0.87 mm |
| Feed, gaps | 0.54, 0.20 mm | 0.38, 0.20 mm |
| -10 dB band | 480 MHz (Momentum) | 667 MHz (Momentum; estimate was 650) |
| Radiation efficiency | 76 % (Momentum) | 40.5 % (Momentum; estimate was 42) |
| Gain | 6.05 dBi (Momentum) | 3.11 dBi (Momentum; estimate was 3.5) |

The Momentum figures are from the checks below. Both gains include the 4 mm of
feed line drawn with the patch.

## What FR-4 costs, and why the radar still works

- **2.9 dB less gain per antenna** (Momentum: 3.11 dBi against 6.05 dBi), because
  FR-4 absorbs more than half the power the patch takes in. That figure already
  includes 4 mm of the feed line.
- **About 0.4 dB more per antenna** in the rest of the path: 0.24 dB in the
  matching structure (Momentum) and the remainder in the plain line, at an
  estimated 0.11 dB/mm on FR-4 against 0.03 dB/mm on RO4350B.
- So about 7 dB less signal in the round trip, transmit and receive.

The link budget in the README has 78 dB of margin over thermal noise at 1.5 m
with the RO4350B antennas, so about 71 dB on FR-4, and the limit on this radar
is leakage inside the chip, not signal strength. A loss of this size does not
change what the board can measure.

## The frequency risk

The patch's resonance depends on the dielectric constant, which is not known
well:

| Dielectric constant at 24 GHz | Resonance of the 2.96 mm patch |
|---|---|
| 4.15 | 24.51 GHz |
| 4.20 | 24.37 GHz |
| 4.30 (assumed) | 24.10 GHz |
| 4.40 | 23.84 GHz |
| 4.45 | 23.71 GHz |

An error of 0.15 moves the resonance by about 400 MHz. JLCPCB's etching, if it
holds 0.025 mm on the patch length, adds about 190 MHz. The patch's -10 dB band
is about 650 MHz wide, or 325 MHz either side, and the chip works from 24.0 to
24.25 GHz. So a board can come out with its antennas off-centre. That costs a few
dB more, not a failure; the fix is to measure the first boards and adjust the
patch length in a second order.

The lossy substrate helps here: it lowers the patch's Q, so the band is wider
than on RO4350B (650 MHz against 480 MHz).

## Checks to run

### 1. Circuit check in ADS (minutes)

Copy `scripts/test03_fr4_rf.py` and `scripts/kicad/rf_design.py` into
`MCPtest_wrk/claude`, then in the ADS Python console:

```
%run C:/Users/nicholascarrano/MCPtest_wrk/claude/test03_fr4_rf.py
```

It runs ADS's own microstrip models, which include the steps and taper ends, on
both versions of each structure, and writes `test03_result.txt` with the
impedance each presents to the chip. In Data Display, open `test03_matching` and
plot S(1,1) with S(3,3) (TX) and S(5,5) with S(7,7) (RX) on Smith charts: each
pair should lie together. It also draws the Momentum cells for the next steps.
The `MCPtest_wrk` workspace has to be open in ADS for that part; the script
opens it if no workspace is open.

**Result, 2026-12-14** (ADS 2027 circuit models; impedance seen by the chip with
the far end in 50 ohm):

| GHz | TX, RO4350B | TX, FR-4 | RX, RO4350B | RX, FR-4 |
|---|---|---|---|---|
| 23.750 | 113.3 + 8.5j | 108.6 + 17.3j | 104.2 + 38.9j | 96.7 + 42.3j |
| 24.000 | 113.4 + 3.2j | 109.7 + 12.9j | 107.4 + 35.5j | 99.8 + 39.9j |
| 24.125 | 113.2 + 0.6j | 110.0 + 10.6j | 108.9 + 33.6j | 101.3 + 38.5j |
| 24.250 | 112.9 - 2.0j | 110.2 + 8.3j | 110.3 + 31.7j | 102.8 + 37.1j |
| 24.500 | 111.8 - 7.1j | 110.2 + 3.7j | 113.0 + 27.4j | 105.6 + 34.0j |

- A chip matched to Infineon's structure sees the FR-4 one as a -26 to -28 dB
  reflection, which is 0.01 dB of loss. The structures pass this check.
- The FR-4 structure at 24.5 GHz looks like Infineon's at about 24.0 GHz: ADS's
  models make the FR-4 sections about 2 % shorter electrically than
  `rf_design.py` does. That is 0.02 to 0.03 mm, less than the etching tolerance
  and less than the doubt in the dielectric constant, so no dimension was
  changed. Momentum decides which model is nearer.
- Isolation stub: 751 + 3419j ohm on RO4350B, 493 + 1353j ohm on FR-4. Both are
  an open circuit next to 50 ohm. The FR-4 figure is lower because the line is
  lossier and the same 2 % short.
- The 0.38 mm line: S11 below -34.9 dB from 22 to 26 GHz, so within 2 ohm of
  50 ohm in ADS's model.
- The five Momentum cells are `fr4_patch`, `fr4_match_tx`, `fr4_match_rx`,
  `ro4350_match_tx` and `ro4350_match_rx`, drawn in `patch_lib`. The script first
  drew them in `MCPtest_lib`, which cannot be used for Momentum: that library has
  only schematic layers, so a substrate there shows `cond` and `hole` as
  `<undefined>` and fails its check. The copies left in `MCPtest_lib` are unused.

### 2. Momentum: the FR-4 patch

The FR-4 substrate is `fr4_jlc7628` in `patch_lib`, next to `ro4350_10mil`, which
it copies except for the dielectric (added 2026-12-14 by writing the files, not
through the ADS editor). ADS offers a cell only the substrates of
its own library, which is why the test03 cells are in `patch_lib` too:

- Material `FR4_JLC7628`: Er 4.3, loss tangent 0.02, the values in
  `rf_design.py`.
- **Its "value at" frequency is 24.125 GHz, not the default 1 GHz.** The
  material uses ADS's frequency-dependent (Svensson/Djordjevic) model, in which
  Er falls as frequency rises. With a loss tangent of 0.02, an Er of 4.3 entered
  at 1 GHz becomes about 4.13 at 24 GHz, which would move the patch up by about
  450 MHz and hide the thing being checked. The number in `rf_design.py` is
  meant at 24 GHz. (For RO4350B the same effect is 0.03 in Er, which is why it
  did not matter in rev 0.1.)
- Stack: air above; the `cond` layer, 35 µm copper, on 0.2104 mm of
  `FR4_JLC7628`; a ground plane below. No copper roughness, as in the RO4350B
  substrate, so Momentum's line loss will be a little below the estimate here.

Both were opened in ADS on 2026-12-14 and show the intended values:

![FR-4 substrate in the ADS substrate editor](images/32_fr4_substrate_ads.png)

![FR-4 material in ADS Material Definitions](images/33_fr4_material_ads.png)

Simulate the `fr4_patch` cell as the rev 0.1 patch was: Momentum Microwave,
adaptive sweep 20 to 28 GHz, 30 cells per wavelength, edge mesh on.

Wanted: resonance near 24.125 GHz, S11 below -10 dB from 24.0 to 24.25 GHz, and
the gain and efficiency. If the resonance is off, changing the length by 0.03 mm
moves it by about 230 MHz (longer is lower).

It is worth running the same cell at Er 4.15 and 4.45 too, to see the real spread.

**Result, 2026-12-14** (Momentum Microwave, `fr4_patch` on `fr4_jlc7628`, Er 4.3
and loss tangent 0.02 at 24.125 GHz):

![S11 of the FR-4 patch in Momentum](images/34_fr4_patch_s11.png)

| | Predicted by `rf_design.py` | Momentum |
|---|---|---|
| Resonance | 24.10 GHz | 24.09 GHz, S11 -28.7 dB |
| -10 dB band | about 650 MHz | 667 MHz, 23.76 to 24.43 GHz |
| S11 at 24.0, 24.125, 24.25 GHz | | -20.2, -26.0, -15.8 dB |
| Input impedance at 24.125 GHz | 50 ohm | 53.9 + 3.5j ohm |

The patch is matched across the chip's whole band with the first-cut dimensions,
so none were changed. The resonance sits 37 MHz below 24.125 GHz, which is
0.005 mm of patch length and far below what etching can hold. This confirms the
model against Momentum for the assumed Er; it says nothing about whether Er 4.3
is right, which only a built board can show.

Far field at 24.1 GHz, the resonance (the far field can be computed only at a
frequency Momentum solved, and 24.125 GHz was not one):

| | Rev 0.1, RO4350B, at 24.2 GHz | Estimate for FR-4 | Rev 0.2, FR-4, at 24.1 GHz |
|---|---|---|---|
| Directivity | 7.27 dBi | about 7 dBi | 7.04 dBi |
| Gain | 6.05 dBi | about 3.5 dBi | 3.11 dBi |
| Radiation efficiency | 75.5 % | about 42 % | 40.5 % |
| Beam peak | 12 degrees off boresight | | 13 degrees off boresight |

The gain is 0.4 dB below the estimate. The estimate was for the patch alone;
Momentum's figure includes the loss of the 4 mm feed line in the cell.

![Far field and currents of the FR-4 patch at 24.1 GHz](images/39_fr4_patch_far_field.png)

![Antenna parameters of the FR-4 patch](images/40_fr4_patch_antenna_parameters.png)

### 3. Momentum: the matching structures

Simulate `ro4350_match_tx` on the existing RO4350B substrate and `fr4_match_tx` on
the FR-4 one, both with 50 ohm ports at each end, and plot their S(1,1) on one
Smith chart over 23.5 to 24.75 GHz. Same for RX. Overlapping traces mean the FR-4
structure gives the chip the same load as Infineon's.

**Result, 2026-12-14** (Momentum Microwave, adaptive 20 to 28 GHz, each cell with
1 mm of 50 ohm line and 50 ohm ports; impedance seen at the chip end):

| GHz | TX, RO4350B | TX, FR-4 | RX, RO4350B | RX, FR-4 |
|---|---|---|---|---|
| 24.000 | 98.6 - 14.6j | 100.8 - 9.6j | 104.1 + 9.5j | 104.3 + 15.7j |
| 24.125 | 97.8 - 16.2j | 100.2 - 11.2j | 104.5 + 7.8j | 104.9 + 14.0j |
| 24.250 | 97.0 - 17.6j | 99.5 - 12.8j | 104.7 + 6.1j | 105.4 + 12.3j |

- A chip matched to Infineon's structure sees the FR-4 one as a reflection of
  -31 dB (TX) and -30.5 dB (RX), and no worse than -30 dB anywhere from 20 to
  28 GHz. That is 0.004 dB of loss. The FR-4 structures pass, with the steps and
  tapers now solved by the field solver, and no dimension was changed.
- The remaining difference is about +5j ohm, the same direction as the 2 % the
  circuit check found, and too small to act on.
- Loss inside the structure at 24.125 GHz: 0.39 dB on RO4350B against 0.63 dB on
  FR-4 (TX), and 0.38 against 0.60 dB (RX). So FR-4 costs about 0.24 dB more in
  each structure, which is inside the 0.7 dB per antenna allowed above.
- These impedances differ from the circuit check's (113 + 1j for TX) because the
  cells here include 1 mm of line and Momentum's own port reference. Only the
  comparison between the two substrates carries meaning, and both were solved the
  same way.
- Not covered: the chip's pad and the two isolation stubs, which were not drawn
  as Momentum cells.

Momentum's plots, RO4350B then FR-4, for TX:

![Infineon's TX structure on RO4350B](images/35_ro4350_match_tx_momentum.png)

![TX structure on FR-4](images/36_fr4_match_tx_momentum.png)

and for RX:

![Infineon's RX structure on RO4350B](images/37_ro4350_match_rx_momentum.png)

![RX structure on FR-4](images/38_fr4_match_rx_momentum.png)

### 4. Momentum: the final copper

The copper as it is on the board, drawn by `scripts/test04_fr4_final.py` (copy it
next to `rf_design.py` in `MCPtest_wrk/claude`, then `%run` it in the ADS Python
console as for test03). Its outlines were compared with the RF copper in
`heartbeat_radar.kicad_pcb` from the taper start outwards and match exactly, for
both TX and RX. It draws two cells in `patch_lib`:

| Cell | What it is | Ports |
|---|---|---|
| `fr4_final_tx` | The whole TX path: matching structure, line, mitred corner, line up to the patch, patch | P1 at the chip end |
| `fr4_final_pair` | The TX and RX paths together, 18 mm between the patch centres | P1 at the TX chip end, P2 at the RX one |

Simulate both on `fr4_jlc7628` with the same settings as the patch, and add
24.125 GHz as a single point to the frequency plan so the far field can be taken
there.

- `fr4_final_tx` answers whether the pieces still work once joined. S11 at the
  chip end should give about 100 - 11j ohm, which is what the matching structure
  presented with an ideal 50 ohm load in check 3; a large difference means the
  corner or the line length is disturbing the match. Its far field gives the
  gain of the whole path, to set against the patch's 3.11 dBi.
- `fr4_final_pair` gives the coupling from the transmit path to the receive
  path, S21. The rev 0.1 pair of patches gave 44.7 dB of isolation. The chip,
  its ground pad, the stubs and the vias are not in the cell, so the two chip
  ends face each other across 2.4 mm of bare board; the real board has grounded
  copper there, and this figure is a pessimistic one.

**Result, 2026-12-14** (Momentum Microwave on `fr4_jlc7628`; numbers read from
the datasets).

The whole TX path, `fr4_final_tx`:

![Layout of the whole TX path](images/41_fr4_final_tx_layout.png)

![S11 of the whole TX path at the chip end](images/42_fr4_final_tx_s11.png)

| GHz | Impedance at the chip end | Target (check 3) | Reflection against the target | Loss from it |
|---|---|---|---|---|
| 24.000 | 107.2 - 23.8j | 100.8 - 9.6j | -22.5 dB | 0.02 dB |
| 24.125 | 126.5 - 29.9j | 100.2 - 11.2j | -17.0 dB | 0.09 dB |
| 24.250 | 140.9 - 50.6j | 99.5 - 12.8j | -12.8 dB | 0.24 dB |

- The plot's S11 of -6 to -9 dB is against the 50 ohm port, not against the
  chip. The structure is meant to present about 100 ohm, which alone reads as
  -9.3 dB. The table measures against the target instead.
- The joined path is closest to the target near 24.0 GHz and drifts off towards
  24.25 GHz, where it costs 0.24 dB. That is the patch's narrow band seen
  through 8 mm of line. Moving the best point up by 125 MHz would take about
  0.015 mm off the patch length, less than etching holds and far less than the
  doubt in Er, so nothing was changed. The comparison assumes the chip is matched
  to the load Infineon's structure presents, which is the premise of the whole
  method.
- Far field at 24.125 GHz: gain 2.14 dBi, directivity 6.99 dBi, efficiency
  32.7 %. The patch alone gave 3.11 dBi at 24.1 GHz, so the matching structure
  and the extra line take 1.0 dB, which agrees with the 0.63 dB found for the
  structure plus about 4 mm more line. (At 24.1 GHz the same cell gave
  2.12 dBi, so the choice of frequency hardly matters.)

![Far field of the whole TX path](images/43_fr4_final_tx_far_field.png)

![Antenna parameters of the whole TX path](images/44_fr4_final_tx_antenna_parameters.png)

Both paths, `fr4_final_pair`:

![Layout of both paths](images/45_fr4_final_pair_layout.png)

![S-parameters of both paths](images/46_fr4_final_pair_sparams.png)

- Coupling from the TX chip end to the RX chip end, S21: -48.6 dB at 24.0 GHz,
  -56.2 dB at 24.125 GHz, and below -48 dB across 24.0 to 24.25 GHz. The rev 0.1
  pair of patches gave 44.7 dB. The deep notch near 24.25 GHz is two coupling
  routes cancelling and should not be relied on. Outside the band the worst is
  -37.6 dB at 26.3 GHz.
- The RX path at its chip end: 139 + 11j ohm at 24.125 GHz against a target of
  105 + 14j, a reflection of -17.0 dB, the same behaviour as TX.
- With port 1 driven and the RX path present, the gain is 2.05 dBi at
  24.1 GHz, against 2.12 dBi alone at the same frequency. The second antenna barely disturbs the first.

![Far field of the pair, port 1 driven](images/47_fr4_final_pair_far_field.png)

![Antenna parameters of the pair, port 1 driven](images/48_fr4_final_pair_antenna_parameters.png)

With this the Momentum checks of the FR-4 copper are done. Not covered by any
field simulation: the chip's pads, the isolation stubs and the vias. Not
knowable before a board exists: FR-4's dielectric constant at 24 GHz.

Send the results back and `rf_design.py` gets the corrections; `board.py --force`
then redraws the board from them.

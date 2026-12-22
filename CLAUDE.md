# Heartbeat Radar: notes for Claude Code

24 GHz continuous-wave vital-signs radar. One board: Infineon transceiver, two
patch antennas, DC-coupled I/Q baseband, 24-bit ADC, STM32, USB. Read
`README.md` first: it holds the design reasoning, link budget and simulation
results. This file holds what the README leaves out and how Nick wants the
work done.

## Where things stand

- The schematic is drawn in KiCad 10 in `hardware/`: a root sheet and four
  sub-sheets (power, radar, baseband, microcontroller). 82 parts, 72 nets.
  ERC reports 0 errors and 0 warnings.
- The board is drawn: 45 x 57.5 mm, four layers, through vias only. All nets
  are routed. KiCad's DRC reports 0 violations, 0 unconnected items and 0
  differences from the schematic.
- Both were drafted by script and checked only through KiCad's command-line
  tools (ERC, DRC, netlist export, plots). **Nick has not yet reviewed either
  in the KiCad editors.** PCBWay has seen the files but has not confirmed the
  stack or the rules. See "Open before ordering".
- **Rev 0.2 is in progress (2026-12-14): the board moves to JLCPCB's standard
  FR-4 stack, JLC04121H-7628,** because PCBWay quoted the hybrid Rogers board
  (rev 0.1) at $1,306.42 for one bare board and Nick chose the FR-4 route. The
  RF copper has first-cut FR-4 dimensions from `scripts/kicad/rf_design.py`.
  On 2026-12-14 the test03 circuit check passed and Momentum put the FR-4 patch
  at 24.09 GHz with a 667 MHz band, as predicted, for the assumed Er 4.3.
  Momentum also shows the FR-4 matching structures presenting the same
  impedance as Infineon's to within -30 dB, and gives the patch 3.14 dBi. The
  final copper was run too: the whole TX path has 2.14 dBi and sits within
  -13 dB of the target impedance across 24.0 to 24.25 GHz (best near 24.0),
  and TX to RX coupling is below -48 dB in band. No dimension was changed and
  the Momentum checks are done; the isolation stubs, the chip pads and the
  vias have no field check. **Ordering is on hold: Nick said on 2026-12-15
  that he is not ordering yet. JLCPCB stocks the
  radar chip under a second number, C534254 (51 on 2026-12-22, $1.31), found
  after a pre-order under C2151599 was cancelled. The JLCPCB parts file uses
  C534254. When he orders, he places the board and assembly order** (JLCPCB's quote of 2026-12-22 for 5 boards, 2 assembled,
  1.6 mm, Economic assembly: $156.31, or $252.57 delivered by DHL with US duty, read at
  checkout. One coupon per order, chosen only after "Submit Order". In the cart,
  `heartbeat_radar_fab_Y15` is the corrected board; `Y14` predates the U3 fix. At 1.2 mm JLCPCB assembles only as Standard, estimated at
  $310 to $340 delivered. Thickness not decided), with
  the settings in `docs/fab_inquiry.md`, and rechecks stock first. Rev 0.1 is in git
  history, last at commit 58dc7c7.
- No hardware exists and no Infineon evaluation kit will be bought.
- Antenna work is done in Keysight ADS 2027 (Momentum) in a Parallels Windows
  VM, by Nick. It resumes with the FR-4 checks (`scripts/test03_fr4_rf.py`,
  then `scripts/test04_fr4_final.py` for the final copper and the pair).

## Working rules

- **Claude may commit and push** (Nick said so on 2026-12-14; before that he
  made every commit himself). Commit finished work to `main` and push it, with
  a plain message saying what changed. Do not amend or force-push.
- He wants to learn alongside the work, not only receive a finished result.
  Explain decisions briefly as they are made.
- Scope is the heartbeat radar only. A car speed gun and multi-person sensing
  were dropped on purpose. Do not add them back.
- Math in Markdown is written as rendered math. In `README.md`, display
  equations use fenced `math` blocks, which GitHub renders reliably.
- Plots and diagrams are made in Python. ADS results are shown as native ADS
  Data Display plots, not matplotlib. Schematic images are KiCad's own plots.
- State what is verified and what is assumed. Several chip parameters are not
  in the datasheet (see "Unknowns").

## KiCad conventions

Schematic:

- Resistors use the US zigzag symbol (`Device:R_US`).
- The project is `hardware/heartbeat_radar`. Custom symbols and footprints are
  in the project-local libraries `hardware/lib/heartbeat_radar.kicad_sym` and
  `hardware/lib/heartbeat_radar.pretty`, not in the global libraries.
- Rails are global power symbols: `+5V`, `+3V3_RF`, `+3V3_A`, `+3V3_D`, `GND`,
  `VBUS`. Only signals cross sheets as sheet pins.
- Passives are 0603, except the four parts at the transceiver (C9, C10, C11,
  R3), which are 0402 as on Infineon's board.

Layout:

- Every top-side GND pad gets a via to the ground plane. (On the board, the
  ground pins of the USB-C connector go to its through-hole shield pads, and
  the two VSS pins of the STM32 go into its exposed pad, which has five vias.)
- No thermal reliefs on pours. Pad connections are solid.
- Net classes separate power from signal, each with a suitable width.
  Classes: Default (0.2 mm), Power (0.4 mm), RF (0.38 mm, the FR-4 50 ohm
  width from `rf_design.py`).
- A trace keeps one width along its whole length unless physically impossible.
  The RF matching sections are the deliberate exception: they are separate
  copper shapes with Infineon's dimensions.
- All parts are on the top side. Reference designators are on the assembly
  (Fab) layer, not the silkscreen, because the board is too dense for them.
  The silkscreen carries the test-point names and the board title.

## How the schematic and board were made, and how to check them

Each sheet and the board were drafted by a Python script in `scripts/kicad/`,
then re-saved by KiCad. The `.kicad_sch` and `.kicad_pcb` files are the source
of truth.

| Command, from the repository root | What it does |
|---|---|
| `python scripts/kicad/power_sheet.py` | Checks the power sheet's netlist against the intended connections |
| `python scripts/kicad/radar_sheet.py` | Same for the radar sheet |
| `python scripts/kicad/baseband_sheet.py` | Same for the baseband sheet, and checks the ADC and op-amp symbols against the datasheet pin tables |
| `python scripts/kicad/mcu_sheet.py` | Same for the microcontroller sheet, and checks the pin assignment |
| `python scripts/kicad/root_sheet.py` | Rewrites the root sheet and lists any sheet pin with nothing wired to it |
| `python scripts/footprint_check.py` | Checks the transceiver symbol and footprint against the datasheet and redraws image 18 |
| `python scripts/kicad/rf_design.py` | Prints the FR-4 dimensions of the RF copper and the numbers behind them. `board.py` and the patch footprint take their RF numbers from it |
| `python scripts/kicad/patch_footprint.py` | Rewrites the patch footprint from `rf_design.py` (`board.py --force` does this too) |
| `KICAD_PY scripts/kicad/board.py` | Runs DRC on the board, including the comparison with the schematic |
| `python scripts/kicad/export_images.py` | Re-exports the sheet images 21 to 25 and the board images 26 to 30 and 49 |
| `python scripts/kicad/housing_render.py` | Models the concept housing round a temporary copy of the board and renders images 50 and 51 |
| `python scripts/test_setup_diagram.py` | Redraws the test setup concept, image 52 |
| `python scripts/stackup_diagram.py` | Redraws the layer stack, image 31 |
| `python scripts/kicad/export_fab.py` | Writes Gerbers, drill files, a position file, a bill of materials, the JLCPCB-format BOM and placement file, and a zip of the board files into `hardware/fab/` |

`KICAD_PY` is the Python inside KiCad, the only one that has the `pcbnew`
module:
`/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`

- A sheet script and `board.py` leave an existing file alone. **`--force`
  replaces it with a fresh draft and discards anything edited in KiCad.** Do
  not use it once Nick has edited that file. `board.py --force` redraws the
  whole board: placement, RF copper, every track and via, and the planes.
- KiCad 10 keeps a local history in `hardware/.history`, which is a git
  repository of its own. It is in `hardware/.gitignore` and must not be
  committed.
- `board.py` holds the placement table and every route as coordinates in
  millimetres from the board's top-left corner. `board.py --pads U5 R4`
  prints pad positions, which is how routes were planned.
- After a change made in KiCad, the expected connections at the bottom of the
  sheet's script need the same change, or its check will report a mismatch.
- KiCad's ERC lists unconnected sheet pins for only one sheet at a time, so
  its count can be too low. `root_sheet.py` prints the real list.
- The scripts call `kicad-cli` at its macOS install path, set in
  `scripts/kicad/sch_writer.py`.

## Parts

| Ref | Part | Package | Notes |
|---|---|---|---|
| U5 | Infineon BGT24LTR11N16 | TSNP-16-9, 2.4 x 2.4 mm | Custom symbol and footprint, checked against the datasheet. Its 3D model in `hardware/lib/heartbeat_radar.3dshapes` is a plain body for pictures |
| U7 | TI ADS131M02IPWR | TSSOP-20 | Custom symbol, checked against TI's pin table |
| U6 | TI OPA2388IDR | SOIC-8 | Custom symbol. One half per channel |
| U2, U3, U4 | TI LP5907MFX-3.3/NOPB | SOT-23-5 | TPS7A20 is a pin-compatible alternative, and TI now points to it |
| U8 | ST STM32L432KCU6 | UFQFPN-32 | Pins assigned, see "Microcontroller" |
| Q1 | Infineon BSS209PW | SOT-323 | Divider supply switch, as on Infineon's board |
| U1 | ST USBLC6-2SC6 | SOT-23-6 | USB ESD protection. Not in the original plan |
| J1 | USB-C receptacle, USB 2.0, 16 pin | GCT USB4105 footprint | Placeholder choice. The board height puts its face flush with the bottom edge |
| AE1, AE2 | Patch antennas | `Antenna_Patch_24GHz_Inset`, project library | Copper only. Solder mask is opened over the patches |
| R5, R19 | 0 ohm links, not fitted | `R_0603_1608Metric_SharedPad`, project library | No courtyard: each sits with one pad on top of a pad of R4 or R17 |
| J2 | SWD header, 2x5, 1.27 mm | Vertical surface-mount footprint | Footprint matches Amphenol 20021121-00010C4LF (C150517). No key. Not tried with Nick's cable |
| Y1 | 32.768 kHz crystal | 3.2 x 1.5 mm | No part chosen. Load capacitors assume a 7 pF crystal |
| R26 | 1 ohm, in series with USB 5 V | 0603 | Damps the plug-in spike. Replaced ferrite bead FB1 on 2026-12-22. Do not swap it back for a bead |

Stock: the BGT24LTR11N16 was out of stock at JLCPCB on 2026-12-11 (pre-order
only) and in stock at DigiKey. The other ICs were in stock at JLCPCB in a
snapshot from 2026-11-24, the STM32 thinly (80). Check again before ordering.

### BGT24LTR11N16 pinout

From Table 8 of the datasheet (V1.33). Top view, exposed pad is VEE (ground)
and is pin 17 in the symbol and footprint.

| Pin | Name | Function | Connects to |
|---|---|---|---|
| 1 | VCC | Supply, 3.2 to 3.4 V | `+3V3_RF`, shares C9 (1 uF) with pin 16 |
| 2 | VEE | Ground | GND |
| 3 | RX | Receiver RF input | RX matching structure, then RX patch (AE2) |
| 4 | VEE | Ground | GND |
| 5 | TX_ON | Output power enable | PA3. Internal 98 kohm pull-up. Above 2 V on, below 0.8 V off |
| 6 | IFQ | Quadrature IF output | Q baseband channel |
| 7 | IFI | In-phase IF output | I baseband channel |
| 8 | DIV_OUT | Divider output | PA0 through R10 (100 ohm), about 2.95 MHz |
| 9 | VCC_DIV | Divider supply | `+3V3_RF` through Q1, C10 (1 uF) |
| 10 | VEE | Ground | GND, isolation stub |
| 11 | TX | Transmitter RF output | TX matching structure, then TX patch (AE1) |
| 12 | VEE | Ground | GND, isolation stub |
| 13 | R_TUNE | Band select | R3, 16 kohm to GND |
| 14 | V_TUNE | VCO tuning input, 0.7 to 2.5 V | V_PTAT through R4 by default. C11 (1 uF), TP6 |
| 15 | V_PTAT | PTAT voltage output | R4 to V_TUNE |
| 16 | VCC_PTAT | PTAT supply | `+3V3_RF`. This also selects divide-by-8192. Below 0.8 V it selects divide-by-16 |

Physical arrangement, as in the datasheet's pinout drawing: pins 1 to 5 are a
column of five on the right side (bottom to top), 6 to 8 are along the top
(right to left), 9 to 13 are a column of five on the left (top to bottom), and
14 to 16 are along the bottom (left to right). The corner pads (1, 5, 9, 13)
belong to the columns. TX and RX are on opposite sides.

Footprint, from the datasheet's Figures 3 and 5: 0.25 mm square pads, columns
at x = +/-1.05 mm with pads at y = 0, +/-0.5, +/-1.0 mm, rows at y = +/-1.05 mm
with pads at x = 0, +/-0.5 mm, exposed pad 1.5 x 1.5 mm. Stencil: 0.25 mm
round apertures and 1.2 x 1.3 mm on the exposed pad. It is drawn in the
orientation of the pinout drawing (pin 1 bottom right, TX left), which is
180 degrees from KiCad's usual pin 1 top left.

Limits: supply current 45 mA typical, 55 mA max. Divider 19 mA typical, 25 mA
max. PTAT 1.5 mA typical. Absolute maximum dissipation 300 mW.

### Radar sheet

- Divider switch: Q1 with R8 (100 kohm, gate to source) and R9 (1 kohm, gate
  series), Infineon's circuit from UG133248 Fig. 11. Infineon uses it on VCC;
  here it switches VCC_DIV only. `DIV_PWR_N` low turns the divider on.
- C13 (100 nF, gate to source) was added to slow the turn-on. Without it,
  charging C10 from the rail would pull `+3V3_RF` down by about 0.8 V.
- Worst case, VCC_DIV is about 3.21 V against a 3.2 V minimum (regulator at
  -2 %, 900 mohm in Q1).
- The transmitter is on at power-up until the microcontroller drives TX_ON.

### Tuning

- Default: R4 (0 ohm, fitted) connects V_PTAT to V_TUNE.
- Option: R5 (0 ohm, not fitted) connects the DAC path. PA4, R6 (10 kohm),
  C12 (1 uF), R7 (10 kohm), then C11 on V_TUNE: about 16 Hz per stage.
- R4 and R5 must share the V_TUNE pad in the layout, so only one can be
  fitted. That is what makes the two sources mutually exclusive.

### Baseband, per channel (I and Q identical)

1. IF pin, test point, 1 kohm series, 1 uF to GND (about 160 Hz).
2. OPA2388 half as a unity-gain buffer.
3. 1 kohm series, 1 uF to GND, test point.
4. ADS131M02 AINxP. I is channel 0, Q is channel 1. Both AINxN inputs go to
   the shared reference node VREF.

Reference node: R15 and R16 (1 kohm each) from `+3V3_A` give 1.65 V. R17
(0 ohm, fitted) connects the divider; R19 (0 ohm, not fitted) connects PA5
through R18 (1 kohm). R17 and R19 share the VREF pad in the layout. C18
(10 uF) and C19 (100 nF) on the node, TP11.

- The divider is 500 ohm on purpose. Each ADC input is about 340 kohm, so one
  channel shifts the shared node by 0.15 % of its own signal.
- The 10 uF gives a 32 Hz corner. Nothing practical filters at 0.1 to 3 Hz, so
  rail noise in the signal band reaches VREF at half amplitude.
- The 1 uF input capacitors have to be X7R. TI recommends C0G and 10 nF on the
  ADC inputs; this is a known departure.
- R20 and R21 (10 kohm) pull chip select and SYNC/RESET high, because TI says
  digital inputs must not float.

ADC settings: gain 1, 8 MHz clock from the MCU, OSR 16384, which gives 244
samples per second. The chain is DC-coupled on purpose. Do not add AC coupling
or analog offset removal.

### Power

USB 5 V, R26 (1 ohm), then three LP5907-3.3. U2 and U4 have EN tied to IN. U3 (analog)
is enabled by `+3V3_D`, because the STM32's VDDA must not lead its VDD by more than
0.3 V while VDD is below 1 V. Do not tie U3's EN back to `+5V`.

| Rail | Feeds | Capacitance on the rail |
|---|---|---|
| `+3V3_RF` | Transceiver VCC, VCC_PTAT, VCC_DIV through Q1 | 4.2 uF |
| `+3V3_A` | ADC analog supply, OPA2388, reference divider, STM32 VDDA through 10 ohm | 3.3 uF direct |
| `+3V3_D` | STM32, ADC digital supply | 8.1 uF |

Two limits shape the capacitor values. Keep to them when adding parts:

- **The LP5907 allows at most 10 uF on its output**, counting every
  decoupling capacitor on the rail, and needs 0.7 uF minimum effective on
  input and output. Regulator capacitors are 2.2 uF X7R for that reason.
- **USB allows at most 10 uF on VBUS at plug-in.** The total is 8.9 uF.

Both pins of each USB data line on the ESD part (U1) are wired together, so
the track must run across both pads and USB works if U1 is not fitted.

### Microcontroller

| Pin | Port | Signal | Function |
|---|---|---|---|
| 6 | PA0 | DIV_OUT | TIM2_CH1 or TIM2_ETR |
| 7 | PA1 | ADC_SCLK | SPI1_SCK |
| 8 | PA2 | ADC_SYNC_RST_N | GPIO |
| 9 | PA3 | TX_ON | GPIO |
| 10 | PA4 | VTUNE_DAC | DAC1_OUT1 |
| 11 | PA5 | REF_DAC | DAC1_OUT2 |
| 12 | PA6 | ADC_DOUT | SPI1_MISO |
| 13 | PA7 | ADC_DIN | SPI1_MOSI |
| 14 | PB0 | ADC_CS_N | SPI1_NSS or GPIO |
| 15 | PB1 | ADC_DRDY_N | External interrupt |
| 18 | PA8 | ADC_CLK | MCO, 8 MHz, through R24 (33 ohm) |
| 21, 22 | PA11, PA12 | USB_D_N, USB_D_P | USB, no crystal, no external resistors |
| 23, 24 | PA13, PA14 | SWDIO, SWCLK | SWD |
| 29 | PB6 | DIV_PWR_N | GPIO, low turns the divider on |
| 2, 3 | PC14, PC15 | Y1 | 32.768 kHz crystal on LSE |
| 31 | PH3 | BOOT0 | R23, 10 kohm to GND |

Free pins: PA9, PA10, PA15, PB3, PB4, PB5, PB7. The DAC outputs exist only on
PA4 and PA5, which is why SPI1 is on PA1, PA6 and PA7. TX_ON and DIV_PWR_N
were moved to PA3 and PB6 during layout, because those pins face the
transceiver once the chip is turned so its SPI pins face the ADC.

VDDA is also the DAC reference in this package. It is fed from `+3V3_A`
through R22 (10 ohm) so the two DAC outputs do not carry digital-rail noise.

There is no reset button, no LED and no way to force the USB bootloader.
Programming is by SWD only.

SWD header, 2x5, 1.27 mm pitch. This pinout matches Nick's existing
programming cable and must not be changed:

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | NRST | 2 | SWCLK |
| 3 | NC | 4 | SWDIO |
| 5 | GND | 6 | GND |
| 7 | 3.3 V | 8 | 3.3 V |
| 9 | NC | 10 | NC |

Pins 7 and 8 reach `+3V3_D` through R25 (0 ohm). Remove R25 if the programmer
drives 3.3 V on those pins, because that would back-feed the regulator.

## The board

45 x 57.5 mm, four M3 holes 4 mm in from the corners, and corners rounded to a
4 mm radius about those holes. Stack (rev 0.2), JLCPCB's standard
JLC04121H-7628: top copper 35 µm, 7628 prepreg 0.2104 mm, In1 15 µm, core
0.6 mm, In2 15 µm, 7628 prepreg 0.2104 mm, bottom copper 35 µm. 1.12 mm thick.
Rev 0.1 had 0.254 mm RO4350B under the top layer.

| Layer | Use |
|---|---|
| F.Cu | All parts, the RF copper, most signals |
| In1.Cu | Unbroken ground |
| In2.Cu | One area per rail: `+3V3_RF`, `+3V3_A`, `+3V3_D`, `+5V`. One signal track (REF_DAC) |
| B.Cu | Ground, and the tracks that have to cross something: the ADC bus, TX_ON, the DAC tuning link, reset |

In2 is the nearest plane to the bottom layer, so the bottom-layer tracks take
their return path from it:

- The boundary between `+3V3_A` and `+3V3_D` runs under the ADC body. The
  ADC's analog pins are over `+3V3_A`; its digital pins and the whole ADC bus
  are under `+3V3_D`. No bus track crosses a gap between areas. Keep it so if
  the areas or the bus are moved.
- REF_DAC runs in the gap between those two areas, so it cuts no slot under
  the bus.
- The tracks that still cross a gap are static or DC: TX_ON, the DAC tuning
  link, VBUS and CC2.

Rules the board was drawn to. JLCPCB's quote form accepts them, and the
0.2 mm vias cost extra there:
0.15 mm clearance (0.127 mm minimum), 0.2 mm tracks, vias 0.6 mm with a
0.3 mm drill, and 0.4 mm with a 0.2 mm drill around the transceiver, under IC
pins and in exposed pads. Vias are covered by solder mask.

RF section:

- The transceiver is turned 180 degrees from the datasheet drawing: RX and its
  patch (AE2) on the left, TX and AE1 on the right, IF pins towards the
  baseband. Patch centres are 9 mm either side of the chip.
- Matching structures are Infineon's (UG133248 Fig. 13), moved to FR-4 by
  `rf_design.py`, drawn as copper shapes that start 1.20 mm from the chip
  centre, where the outer edge of Infineon's 0.3 mm pad is. The footprint's own
  pads stay 0.25 mm.
- 50 ohm lines are 0.38 mm wide, with a mitred corner (Douville and James)
  where each turns up to its patch. Each patch edge is 4.0 mm from the line it
  comes off.
- Isolation stubs at pins 10 and 12 follow UG133248 Fig. 17, moved to FR-4:
  0.24 mm wide, 1.70 mm long. **One deviation:**
  Infineon ends each stub in a 0.15 mm via in a 0.34 mm pad, which needs blind
  vias. Here the via is 0.2 mm in a 0.4 mm pad.
- Four 0.2 mm vias in the transceiver's exposed pad. They are open to solder.
- R4, R5, C9, C11 and TP6 sit between the two patches, 4 to 6 mm from them.
- One track passes under RF copper: the DAC tuning link, on the bottom layer.
  It crosses under the plain 50 ohm TX line at a right angle, about 2.4 mm past
  the matching structure, with four ground vias round the crossing. In1 is solid
  ground under all the RF copper. Keep any future crossing off the matching
  structures and the patches.
- The empty area round the patches is deliberate ground margin: about 10 mm
  above them and 11.5 mm to each side, 0.8 to 0.9 of a wavelength. Nick chose
  to keep it (2026-12-12). Do not trim the board there.

## Open before ordering

- Nick's review of the schematic and the board in KiCad.
- Supply order: fixed 2026-12-22 (U3 enabled by `+3V3_D`, see "Power"). Check it on
  TP3 and TP4 at bring-up.
- A fab that can build it within budget. `docs/fab_inquiry.md` holds the
  stack, the rules, the questions, what three fabs' sites showed and PCBWay's
  quote; `hardware/fab/` holds the files. **PCBWay reviewed the hybrid board
  as drawn (submitted 2026-12-12, price seen 2026-12-14): $1,306.42 for one
  bare board, 13 to 14 days, plus $29 assembly labour before parts. Too
  expensive for Nick, so it was not ordered.** PCBWay also sent questions by
  email before finishing its review; they are not recorded here. The unpaid
  order sits in Nick's PCBWay account. PCBWay's standard etching tolerance
  (+/-2.5 mil) is about +/-450 MHz on the patch, so any fab has to be asked
  for a tighter one. JLCPCB cannot build the hybrid: in a Q&A reply on its
  own site, dated December 2025, it says it cannot mix materials in one
  board. Multi-CB is the other hybrid candidate found and has not been asked.
- Where to build it. Nick wants turnkey assembly at a price far below
  PCBWay's hybrid quote (said 2026-12-12 and 2026-12-14). On 2026-12-14 he
  chose to redesign for JLCPCB's FR-4 stack (rev 0.2). The
  routes and what is known about their cost are in `docs/fab_inquiry.md`.
  Sunstone was checked on 2026-12-12 and is not cheaper: its FR-4 price for
  this board is $1,330 for 5 against PCBWay's $237, and its via pad rules are
  coarser than the board's. An all-FR-4 board would mean redesigning the
  antennas and matching structures. **An all-FR-4 version at JLCPCB was
  estimated on 2026-12-14 at about $208 for 5 bare boards with 2 assembled,
  turnkey, shipped, before duty and tax (replaced by the 2026-12-22 quote):** boards $62.89 from JLCPCB's quote page (stack
  JLC04121H-7628, 0.2104 mm of 7628 prepreg under the top layer), assembly
  fees and parts worked out from its fee table and part pages, since its
  assembly price needs files uploaded and none were. The LCSC part numbers
  and the substitutions are in `docs/fab_inquiry.md`. The radar chip and the
  USB-C connector are on pre-order there; On 2026-12-22 both
  got in-stock numbers, C534254 and C3025063 (stock table in
  `docs/fab_inquiry.md`).
- (Done 2026-12-14: the FR-4 RF checks in `docs/fr4_rf_redesign.md`.)
- Whether the vias in the transceiver's exposed pad should be plugged.
- Whether to open the solder mask over the RF lines as well as the patches.
- The SWD header footprint, against the cable.
- Parts for Y1 and J1 (J1 is C3025063, USB4105-GF-A-060, in the JLCPCB parts file).
- Whether to keep the parts added beyond the original plan: U1, C1, C13, R10,
  R20, R21, R25 and the test points on the rails and on V_TUNE.
- Fiducials and panel details, if the board is to be machine-assembled.

## RF layout facts

- Antenna layer (rev 0.2): FR-4, 0.2104 mm of 7628 prepreg. Er 4.3 is assumed
  at 24 GHz (JLCPCB gives 4.4, a low-frequency figure) and loss tangent 0.02.
  Both are assumptions; Er is the largest unknown in the RF design. Rev 0.1
  used RO4350B 0.254 mm, Infineon's reference.
- **The RF numbers live in `scripts/kicad/rf_design.py`.** `board.py` and
  `patch_footprint.py` import them. Change them there, never in `board.py`,
  then run `board.py --force`. Method, tables and checks:
  `docs/fr4_rf_redesign.md`.
- Matching structures and stubs are Infineon's, moved to FR-4 keeping each
  section's impedance and electrical length, so the chip sees the same load
  without its own impedance being known. The steps and the pad are not carried
  over exactly; Momentum has to check them.
- Patch, first cut: 3.82 mm wide, 2.96 mm long, inset 0.87 mm with 0.20 mm
  gaps, 0.38 mm feed. The model is calibrated on the rev 0.1 patch (4.07 by
  3.17 mm, inset 1.09 mm, 0.54 mm feed), which Momentum put at 24.2 GHz with
  6.05 dBi. Expected on FR-4: about 3.5 dBi and a -10 dB band of about 650 MHz.
  Momentum on the FR-4 patch (2026-12-14, Er 4.3 assumed): 24.09 GHz, S11
  -28.7 dB, band 23.76 to 24.43 GHz, gain 3.14 dBi, directivity 7.06 dBi,
  efficiency 40.5 % at 24.125 GHz. About 7 dB less signal in the round trip than
  rev 0.1, leaving about 71 dB over thermal noise.
- ADS: Momentum cells and substrates are in `patch_lib` of `MCPtest_wrk`.
  `MCPtest_lib` has only schematic layers and cannot be used for Momentum.
- An error of 0.15 in Er moves the patch by about 400 MHz, and 0.025 mm of
  etching on its length by about 190 MHz. A first board may come out
  off-centre; the fix is to measure and adjust the length.
- Two patches, 18 mm centre to centre, no structure between.
- `hardware/fab/` holds rev 0.2 (regenerated 2026-12-22), including
  `heartbeat_radar-jlcpcb-bom.csv` and `-jlcpcb-cpl.csv` in JLCPCB's formats with
  LCSC numbers. `export_fab.py` corrects the placement file for JLCPCB's part
  drawings (nine rotations, and J1 moved 1.5 mm), checked in JLCPCB's preview on
  2026-12-22. The corrections belong to those LCSC numbers: check the preview again
  if a part is swapped. J1 has to be ticked by hand on JLCPCB's parts page. Rev 0.1's files are in git history.

## Unknowns

Not in the datasheet, and not measurable without hardware:

- DC level of the IF outputs.
- Size of the leakage offset on I and Q.
- Receiver noise near 1 Hz. The noise figure is specified at a 100 kHz IF.
- Input current of V_TUNE, which sets the DC drop across the DAC filter.
- On-resistance of Q1 at 3.3 V gate drive. The datasheet gives 2.5 V and 4.5 V.
- FR-4's dielectric constant and loss at 24 GHz, which set where the patches
  resonate and how much they radiate.

Also allow for up to 24 degrees of phase and +/-1 dB of amplitude imbalance
between I and Q. The design handles these with adjustment points (reference
divider, ADC gain in software, optional DAC links, test points), not by
guessing values.

## Datasheets

Expected in `docs/datasheets/`, which is listed in `.gitignore` so the PDFs
are not published. Only the two Infineon documents are there:

- Infineon BGT24LTR11N16 datasheet (V1.33)
- Infineon UG133248, user guide to the BGT24LTR11N16

The schematic also used these, read from copies fetched from the
manufacturers and not saved in the repository:

- TI LP5907, SNVS798Q
- TI ADS131M02, SBAS853A
- TI OPA2388, SBOS777D
- ST STM32L432KC, DS11451 Rev 4
- Infineon BSS209PW, Rev 1.32 (2011-07-13)
- ST USBLC6-2, DS4260 Rev 7, and TECH PUBLIC's USBLC6-2SC6, the copy JLCPCB fits
- GCT USB4105 drawing, Rev B4

If a file is missing, ask Nick for it or fetch it from the
manufacturer.

# Heartbeat Radar: notes for Claude Code

24 GHz continuous-wave vital-signs radar. One board: Infineon transceiver, two
patch antennas, DC-coupled I/Q baseband, 24-bit ADC, STM32, USB. Read
`README.md` first: it holds the design reasoning, link budget and simulation
results. This file holds what the README leaves out and how Nick wants the
work done.

## Where things stand

- Every block has a part chosen. See the block diagram at
  `docs/images/17_system_block_diagram.png`.
- Nothing has been drawn in KiCad yet. **The next job is the schematic.**
- No hardware exists and no Infineon evaluation kit will be bought.
- Antenna work was done in Keysight ADS 2027 (Momentum) in a Parallels
  Windows VM. It is paused until a KiCad layout exists.

## Working rules

- **Nick makes every git commit and push himself.** Write files into the repo
  and tell him what changed. Do not commit, push, or amend.
- He wants to learn alongside the work, not only receive a finished result.
  Explain decisions briefly as they are made.
- Scope is the heartbeat radar only. A car speed gun and multi-person sensing
  were dropped on purpose. Do not add them back.
- Math in Markdown is written as rendered math. In `README.md`, display
  equations use fenced `math` blocks, which GitHub renders reliably.
- Plots and diagrams are made in Python. ADS results are shown as native ADS
  Data Display plots, not matplotlib.
- State what is verified and what is assumed. Several chip parameters are not
  in the datasheet (see "Unknowns").

## KiCad conventions

Schematic:

- Resistors use the US zigzag symbol (`Device:R_US`).
- Put the schematic in `hardware/` (suggested project name `heartbeat_radar`).
- Custom symbols and footprints go in project-local libraries inside
  `hardware/`, not in the global libraries.

Layout, for later:

- Every top-side GND pad gets a via to the ground plane.
- No thermal reliefs on pours. Pad connections are solid.
- Net classes separate power from signal, each with a suitable width.
- A trace keeps one width along its whole length unless physically impossible.
  The RF matching sections are the deliberate exception: they are separate
  copper shapes with Infineon's dimensions.

## Parts

| Ref role | Part | Package | Notes |
|---|---|---|---|
| Transceiver | Infineon BGT24LTR11N16 | TSNP-16-9, 2.4 x 2.4 mm | Custom symbol and footprint needed |
| ADC | TI ADS131M02 | TSSOP-20 or WQFN-20 | Take the pinout from TI's datasheet. It has not been checked in this project |
| Buffer | TI OPA2388 | Dual op-amp | One half per channel |
| Regulators | TI LP5907-3.3, three of | SOT-23-5 preferred | TPS7A20 is a pin-compatible alternative |
| Microcontroller | ST STM32L432KC | UFQFPN-32 | Pins not assigned yet |
| Divider supply switch | Not chosen | | Infineon's board uses a BSS209PW P-channel MOSFET |
| Connector | USB-C, USB 2.0 full speed | | Needs 5.1 kohm on CC1 and CC2 |

Check distributor stock before fixing package variants.

### BGT24LTR11N16 pinout

From Table 8 of the datasheet (V1.33). Top view, exposed pad is VEE (ground).

| Pin | Name | Function | Connects to |
|---|---|---|---|
| 1 | VCC | Supply, 3.2 to 3.4 V | Radar rail, 1 uF close to the pin |
| 2 | VEE | Ground | GND |
| 3 | RX | Receiver RF input | RX matching structure, then RX patch |
| 4 | VEE | Ground | GND |
| 5 | TX_ON | Output power enable | MCU GPIO. Internal 98 kohm pull-up. Above 2 V on, below 0.8 V off |
| 6 | IFQ | Quadrature IF output | Q baseband channel |
| 7 | IFI | In-phase IF output | I baseband channel |
| 8 | DIV_OUT | Divider output | MCU timer input capture, about 2.95 MHz |
| 9 | VCC_DIV | Divider supply | Radar rail through the GPIO-controlled switch, 1 uF |
| 10 | VEE | Ground | GND, isolation stub |
| 11 | TX | Transmitter RF output | TX matching structure, then TX patch |
| 12 | VEE | Ground | GND, isolation stub |
| 13 | R_TUNE | Band select | 16 kohm to GND |
| 14 | V_TUNE | VCO tuning input, 0.7 to 2.5 V | V_PTAT by default. Optional MCU DAC path |
| 15 | V_PTAT | PTAT voltage output | V_TUNE, 1 uF on the node |
| 16 | VCC_PTAT | PTAT supply | Radar rail (3.3 V). This also selects divide-by-8192. Below 0.8 V it selects divide-by-16 |

Physical arrangement: pins 1 to 4 on the right side (bottom to top), 5 to 9
along the top (right to left), 10 to 12 on the left (top to bottom), 13 to 16
along the bottom (left to right). TX and RX are on opposite sides.

Footprint: 0.5 mm pitch, 0.25 mm square pads, pad rows 1.05 mm from the
centre, exposed pad 1.5 x 1.5 mm with ground vias for heat. Confirm every
dimension against the datasheet's package drawing before use.

Limits: supply current 45 mA typical, 55 mA max. Divider 19 mA typical, 25 mA
max. PTAT 1.5 mA typical. Absolute maximum dissipation 300 mW.

Infineon's evaluation-board support parts: 1 uF decoupling (C1, C5, C8),
16 kohm R_TUNE (R1), 100 kohm (R5) and 1 kohm (R6) around the BSS209PW
switch (Q1). Take the exact connections from the user guide schematic.

### Baseband, per channel (I and Q identical)

1. IF pin, 1 kohm series, 1 uF to GND (about 160 Hz).
2. OPA2388 half as a unity-gain buffer.
3. 1 kohm series, 1 uF to GND.
4. ADS131M02 AINxP. Both AINxN inputs go to one shared reference node.

Reference node: resistor divider from the analog rail, heavily filtered. Add a
zero-ohm link so a DAC can drive it instead, not fitted by default. Put a test
point on each IF output, each ADC input and the reference.

ADC settings: gain 1, about 250 samples per second, 8 MHz clock from the MCU.
The chain is DC-coupled on purpose. Do not add AC coupling or analog offset
removal.

### Tuning

- Default: V_PTAT wired to V_TUNE.
- Option: MCU DAC, two-stage RC filter, zero-ohm link to V_TUNE. Not fitted by
  default. The links must make the two sources mutually exclusive.

### Power

USB 5 V, ferrite bead, bulk capacitor, then three LP5907-3.3:

| Rail | Feeds |
|---|---|
| Radar | Transceiver VCC, VCC_PTAT, VCC_DIV through the switch |
| Analog | ADC analog supply, OPA2388, reference divider |
| Digital | STM32, ADC digital supply |

About 110 mA total. Give the rails distinct net names (suggested `+3V3_RF`,
`+3V3_A`, `+3V3_D`).

### Microcontroller

| Function | Peripheral |
|---|---|
| ADC data | SPI plus a DRDY interrupt pin |
| ADC clock | 8 MHz clock output (MCO or a timer channel) |
| PC link | USB full speed, crystal-less |
| Frequency readout | Timer input capture on DIV_OUT |
| Optional tuning | DAC channel |
| TX_ON | GPIO |
| Divider switch | GPIO |
| Sample-rate accuracy | 32.768 kHz crystal on LSE |
| Programming | SWD header below |

Pins are not assigned. The 32-pin package shares DAC, SPI, USB and LSE pins,
so check the assignment against the STM32L432KC datasheet's alternate-function
table before wiring.

SWD header, 2x5, 1.27 mm pitch. This pinout matches Nick's existing
programming cable and must not be changed:

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | NRST | 2 | SWCLK |
| 3 | NC | 4 | SWDIO |
| 5 | GND | 6 | GND |
| 7 | 3.3 V | 8 | 3.3 V |
| 9 | NC | 10 | NC |

## RF layout facts, for later

- Antenna layer: Rogers RO4350B, 0.254 mm, as the top of a hybrid stack with
  FR-4 below. Infineon's reference stack is four 35 um copper layers:
  RO4350B 0.254 mm, FR-4 0.5 mm, FR-4 0.25 mm.
- Patch: 4.07 mm wide, 3.17 mm long, inset 1.09 mm deep with 0.20 mm gaps,
  0.54 mm feed. Two patches, 18 mm centre to centre, no structure between.
- Matching structures and isolation stubs are copied from Infineon's user
  guide UG133248. Dimensions are in the README's "RF section".
- 50 ohm line width: Infineon uses 0.52 mm, the patch simulation used 0.54 mm.
  Pick one when the stackup is fixed.
- Once the copper exists, the antennas with their real bent feeds should be
  simulated once in Momentum before ordering.

## Unknowns

Not in the datasheet, and not measurable without hardware:

- DC level of the IF outputs.
- Size of the leakage offset on I and Q.
- Receiver noise near 1 Hz. The noise figure is specified at a 100 kHz IF.

Also allow for up to 24 degrees of phase and +/-1 dB of amplitude imbalance
between I and Q. The design handles these with adjustment points (reference
divider, ADC gain in software, optional DAC links, test points), not by
guessing values.

## Datasheets

Expected in `docs/datasheets/`, which should be listed in `.gitignore` so the
PDFs are not published:

- Infineon BGT24LTR11N16 datasheet (V1.33)
- Infineon UG133248, user guide to the BGT24LTR11N16
- TI ADS131M02, OPA2388, LP5907
- ST STM32L432KC

If a file is missing, ask Nick for it or fetch it from the manufacturer.

## Suggested order for the schematic

1. Create the KiCad project and project-local libraries in `hardware/`.
2. Make the BGT24LTR11N16 symbol and footprint. Check both against the
   datasheet.
3. Power sheet: USB-C, ferrite, three regulators.
4. Radar sheet: transceiver, decoupling, tuning, divider switch.
5. Baseband sheet: filters, buffers, ADC, reference.
6. MCU sheet: STM32, crystal, USB, SWD header. Assign pins here.
7. Run ERC and fix every error before layout starts.

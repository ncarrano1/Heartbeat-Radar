# Fab inquiry: Heartbeat Radar board, rev 0.1

What to send a board manufacturer to get a quote and a check of the design
rules. The manufacturing files are in `hardware/fab/`, written by
`python scripts/kicad/export_fab.py`. Send `heartbeat_radar_fab.zip` with the
text under "Message to send".

Nothing here has been confirmed by a fab. Every rule below is what the board
was drawn to, not what a particular fab has agreed to build.

## Outcome: PCBWay's reviewed price

The files went to PCBWay for review on 2026-12-12: one board, the hybrid stack
as drawn, with turnkey assembly. The reviewed price was seen on 2026-12-14.

| Item | Reviewed price, 1 board | What the online calculator had shown |
|---|---|---|
| Bare board | **$1,306.42**, build time 13 to 14 days | No price, 8 to 9 days |
| Assembly labour, turnkey | $29.00 | $88 |
| Parts | Not yet priced | Not part of the calculator |

- The board order is marked "Awaiting reply": PCBWay has issues to confirm
  before it finishes the review, sent to Nick by email. They are not recorded
  here, and the price could still change once they are settled.
- For scale, the calculator priced the same board in plain FR-4 at $237.05 for
  five. The Rogers hybrid stack is what drives the cost.
- **Too expensive for this project, so the board was not ordered** (Nick,
  2026-12-14). Nothing is paid until a price is accepted; the order sits
  unconfirmed in Nick's PCBWay account. The cheaper routes are under
  "Turnkey assembly and cheaper routes" below.

## The board

| | |
|---|---|
| Size | 45 x 57.5 mm, corners rounded to 4 mm radius |
| Layers | 4 copper layers |
| Finished thickness | About 1.16 mm |
| Vias | Through vias only. No blind, buried or laser vias |
| Parts | Top side only, 82 footprints |
| Quantity | 1, perhaps 2. Nick's choice, 2026-12-12 |

## Stack

The top dielectric is a high-frequency laminate because the top layer carries
24 GHz antennas and lines. The rest is ordinary FR-4. This is the order
Infineon uses on its reference board for the radar chip.

| Layer | Material | Thickness |
|---|---|---|
| Top copper | Copper | 35 um finished |
| Dielectric 1 | Rogers RO4350B | 0.254 mm (10 mil) |
| Inner 1, ground | Copper | 35 um |
| Dielectric 2 | FR-4 | 0.5 mm |
| Inner 2, supplies | Copper | 35 um |
| Dielectric 3 | FR-4 | 0.25 mm |
| Bottom copper | Copper | 35 um finished |

Only dielectric 1 matters electrically. The two FR-4 thicknesses can change to
suit the fab's standard build, as long as dielectric 1 stays RO4350B at
0.254 mm. A different high-frequency laminate (RO4003C, for example) has a
different dielectric constant and would move the antennas off frequency, so no
substitution without asking.

## Rules the board was drawn to

| Feature | Value on the board |
|---|---|
| Track width, minimum | 0.2 mm |
| Clearance, copper to copper | 0.15 mm rule. Design minimum set at 0.127 mm |
| Via, standard | 0.3 mm drill, 0.6 mm pad (0.15 mm ring). 103 holes |
| Via, small | 0.2 mm drill, 0.4 mm pad (0.1 mm ring). 61 holes, two of them with a 0.45 mm pad |
| Hole to hole, minimum | 0.25 mm |
| Copper to board edge | 0.3 mm |
| Plated slots | 4, 0.6 mm wide, for the USB-C connector's shell |
| Unplated holes | 4 x 3.2 mm (mounting), 2 x 0.65 mm (connector pegs) |
| Smallest pad pitch | 0.5 mm, 0.25 mm square pads (the radar chip, TSNP-16) |
| Solder mask | Covers all vias. Opened over the two antenna patches |
| Silkscreen | Top only |

## Points that need the fab's answer

1. Can you build this stack: RO4350B 0.254 mm as the top dielectric, FR-4
   below, four layers, about 1.2 mm? If not exactly, what is your nearest
   standard hybrid stack?
2. Are 0.2 mm drilled through vias with 0.4 mm pads acceptable in this
   thickness? If not, what is the smallest drill and pad you accept?
3. What are your minimum track width and clearance on the outer layers with
   35 um finished copper?
4. What etching tolerance can you hold on the top layer? The antenna feeds
   have 0.20 mm gaps and the 50 ohm lines are 0.52 mm wide, so the tolerance
   on those two numbers sets the antenna's frequency and match.
5. Four 0.2 mm vias sit inside the exposed pad of the radar chip and are open
   to solder. Do you recommend filling and capping them, and at what cost?
6. Surface finish: ENIG is assumed, for the 0.5 mm pitch chip. The antenna
   patches are exposed, so they would be plated too. Is immersion silver
   available as an alternative, and which do you recommend at 24 GHz?
7. Price and lead time for bare boards, and separately with assembly if you
   offer it.

## Message to send

> I would like a quote and a design-rule check for a small four-layer hybrid
> board, 45 x 57.5 mm, about 1.2 mm thick. The top dielectric is Rogers
> RO4350B, 0.254 mm; the other two are FR-4. It uses through vias only, the
> smallest with a 0.2 mm drill and a 0.4 mm pad. Gerber and drill files are
> attached.
>
> Before quoting, could you tell me:
>
> 1. Whether you can build this stack, or your nearest standard hybrid stack.
> 2. Your smallest through via (drill and pad) at this thickness.
> 3. Your minimum track and gap on outer layers with 35 um finished copper,
>    and your etching tolerance. The top layer carries 24 GHz antennas with
>    0.20 mm gaps.
> 4. Whether you recommend filling the four vias in the exposed pad of the
>    0.5 mm pitch chip.
> 5. Whether ENIG or immersion silver is the better finish for exposed
>    24 GHz patches.
>
> Quantity: [to be filled in]. Please quote bare boards, and assembly
> separately if you offer it.

## PCBWay: what its site shows

Read from pcbway.com on 2026-12-12: the "Advanced PCB" quote calculator and
the two capabilities pages. No files were uploaded and nothing was ordered.
These are PCBWay's published figures, not an engineer's answer on this board.

**Price.** The calculator gives no instant price for this board. With the
material set to high frequency it shows a dash and "Final price is subject to
our review", with or without the hybrid option ticked. The price comes after
the Gerbers are uploaded and reviewed, which needs an account.

| Entered in the calculator, 5 boards | Result |
|---|---|
| High frequency material, DK 3.48 to 3.5 (the group that holds RO4350) | No price, review needed. Build time 8 to 9 days |
| Same, with "Whole/Partially hybrid PCB" ticked | No price, review needed |
| Same board in Tg150 FR-4, for comparison only | $237.05, 8 to 9 days |
| Shipping to the US by DHL | $26.55 |

The FR-4 figure is a floor. The real board adds the Rogers laminate and the
hybrid lamination.

**Rules.** How the board compares with PCBWay's published limits:

| Feature | On the board | PCBWay's page | Verdict |
|---|---|---|---|
| Rogers 4000 series with FR-4 in one board | RO4350B on top, FR-4 below | Listed as a standard material combination | Offered |
| Smallest drill | 0.2 mm | 0.15 mm minimum; no surcharge from 0.2 mm; 0.2 mm allowed up to 1.6 mm thick | Fine |
| Via ring, small vias (61 holes) | 0.1 mm (4 mil) | 5 mil standard, 4 mil in the harder class, 3 mil minimum | Buildable, not standard |
| Via ring, other vias (103 holes) | 0.15 mm | 5 mil standard | Fine |
| Track and gap, outer layers, 35 um | 0.2 mm and 0.15 mm | 5/6 mil standard, 5/5 mil in the harder class | Just inside the harder class: 0.15 mm is 5.9 mil |
| Closest hole walls | 0.42 mm | 11 mil (0.28 mm) | Fine |
| Plated slot width | 0.6 mm | 0.5 mm minimum | Fine |
| Filling vias | 0.2 mm vias in the chip's pad | Plugs holes from 0.15 to 0.7 mm | Offered |
| Finish | ENIG assumed | ENIG and immersion silver both offered | Fine |
| Track width tolerance | See below | +/-20 % standard; +/-2.5 mil on widths over 15 mil | The one real concern |

**The etching tolerance is the risk.** PCBWay's standard tolerance on a wide
copper feature is +/-2.5 mil, about +/-0.064 mm. The patch is 3.17 mm long, and
its length sets the frequency, so that tolerance is about +/-2 %, or roughly
+/-450 MHz at 24 GHz. The simulated patch is matched from 23.97 to 24.45 GHz.
At the standard tolerance a board could land outside that band. This is a
first-order estimate, not a simulation. Ask for +/-1 mil (about +/-0.025 mm,
roughly +/-190 MHz) or better on the top layer, and say which features it
applies to: the two patches, their inset gaps and the 0.52 mm lines.

**Getting the real quote from PCBWay.** On the "Advanced PCB" page:

- PCB type: through hole board. Layers: 4. Size: 57.5 x 45 mm.
- Material: High Frequency PCBs, DK 3.48 to 3.5.
- Thickness: 1.2 mm. Min track/spacing: 5/5 mil. Min hole size: 0.2 mm.
- Surface finish: immersion gold (ENIG). Finished and inner copper: 1 oz.
- Under "Customized Services": tick "Whole/Partially hybrid PCB" and
  "Custom stackup".
- In "Other special request", paste:

> Hybrid stack, top to bottom: L1 copper, Rogers RO4350B 0.254 mm, L2 copper,
> FR-4 0.5 mm, L3 copper, FR-4 0.25 mm, L4 copper. Only the RO4350B thickness
> is critical; the FR-4 thicknesses may follow your standard build. No
> substitute for RO4350B without asking. The top layer carries 24 GHz patch
> antennas: please hold +/-1 mil on the patches, their 0.20 mm gaps and the
> 0.52 mm lines, or tell me what you can hold. Solder mask is open over the
> two patches on purpose. Please advise whether the four 0.2 mm vias in the
> pad of the 0.5 mm pitch chip should be filled.

Then save to cart and upload `hardware/fab/heartbeat_radar_fab.zip`. PCBWay
reviews the files and sets the price before anything is paid.

## Steps for PCBWay's reviewed price

Files, all in `hardware/fab/`:

| File | Goes where |
|---|---|
| `heartbeat_radar_fab.zip` | The Gerber upload. Board files only |
| `heartbeat_radar-bom.csv` | The assembly order's bill of materials |
| `heartbeat_radar-top-pos.csv` | The assembly order's position (centroid) file |

1. Sign in at pcbway.com, or make an account.
2. Open PCB Instant Quote, then Advanced PCB, and enter the options listed
   under "Getting the real quote from PCBWay" above, with your quantity.
3. Paste the stack note from that section into "Other special request".
4. Tick "Assembly Service" at the bottom of the form. In the assembly part
   choose Turnkey, top side, your quantity, 28 unique parts, 67 SMD parts,
   2 BGA/QFP parts, 0 through-hole parts.
5. Press Calculate, then Save to Cart.
6. In the cart, upload the zip to the board, and the bill of materials and
   position file to the assembly.
7. Submit for review. Nothing is paid at this point. PCBWay prices the board
   first; the parts price follows once its buyers have costed the bill of
   materials.
8. Read their reply before paying. Expect questions on the stack, the etching
   tolerance and the vias in the chip's pad.

Steps 5 to 7 follow PCBWay's own description of its ordering flow. They need
an account, so they were not walked through.

Check in the bill of materials before uploading: four parts are suggestions
nobody has confirmed (crystal, USB-C connector, SWD header), and
two orderable codes are from memory (the radar chip and the MOSFET).

## Turnkey assembly and cheaper routes

Nick wants turnkey assembly (the fab buys the parts and fits them) and a lower
price. Read from the vendors' sites on 2026-12-12.

**PCBWay assembly.** Its assembly calculator, set to turnkey, 5 boards, top
side only, 28 different parts, 67 placements, 2 leadless ICs, gives **$88 for
labour** ($17.60 a board; $246 for 20). Parts, stencil and the boards are
extra, and the figure is "subject to review". The reviewed figure for one
board came back at $29.00 (see "Outcome" above). The position file and the
bill of materials are in `hardware/fab/`.

**Routes, cheapest first:**

| Route | Design change | What is known about cost |
|---|---|---|
| All FR-4, four layers, at a low-cost turnkey fab such as JLCPCB | The antennas, the 50 ohm lines and the matching structures are redesigned for FR-4. Infineon's reference no longer applies | Quoted by JLCPCB on 2026-12-22: $156.31 for 5 bare boards with 2 assembled, $252.57 delivered with duty, before coupons. See below |
| Two-layer RO4350B at JLCPCB | The whole board is redrawn on two layers; thinnest core is 0.51 mm, so the RF copper is redesigned too | Boards from $47. Whether JLCPCB assembles Rogers boards was not established |
| Hybrid as drawn, turnkey at PCBWay | None | Reviewed: $1,306.42 for one bare board, plus $29 assembly labour. Parts extra. Too expensive |

**What FR-4 costs in performance.** First-order reasoning, not simulated:

- Loss: FR-4's loss tangent is about 0.02 against 0.0037. Expect a few dB less
  gain per antenna. The link budget has 78 dB over thermal noise, so this is
  affordable.
- Frequency: FR-4's dielectric constant is loosely controlled and not
  specified at 24 GHz. The patch could come out several percent off, more than
  its bandwidth. The usual answer is to build, measure and re-spin, which a
  cheap board allows.
- Isolation: Infineon's stubs and matching sections are dimensioned for
  RO4350B at 0.254 mm. On FR-4 they are a new design with no reference.

## JLCPCB, all FR-4: estimated price

Priced on 2026-12-14 for the board redrawn on FR-4, which has not been done
yet: the placement and routing stay, the RF copper changes. No files were
uploaded. The bare-board price is from JLCPCB's quote page. JLCPCB shows an
assembly price only after files are uploaded, so the assembly is worked out
from its published fee table (updated 2026-10-22) and the price of each part
on its parts pages. It is an estimate, not a quote. **Replaced by the quote of 2026-12-22 below; this
total left out US duty and sales tax.**

**Total: about $208** for 5 bare boards with 2 of them assembled, turnkey,
shipped to the US, before duty and sales tax. JLCPCB's minimums are 5 bare boards and 2
assembled. For comparison, PCBWay's reviewed price for one hybrid bare board
alone was $1,306.42.

| Item | Price |
|---|---|
| 5 bare boards | $62.89 |
| Assembly fees, 2 boards | $60.60 |
| Parts for 2 boards | $59.22 |
| Shipping by UPS | $24.82 |
| **Total** | **$207.53** |

**The bare boards.** Four layers, 57.5 x 45 mm, 1.2 mm nominal, ENIG, green,
0.2 mm minimum via, build time 3 to 4 days. Stack JLC04121H-7628: 35 µm top
copper, 0.2104 mm of 7628 prepreg (dielectric constant 4.4 by JLCPCB's
figure), 0.5 oz inner copper, a 0.6 mm core (4.6), and the same again below:
1.12 mm in all. The 7628 prepreg under the top layer is the closest JLCPCB
stack to the 0.254 mm of Rogers the RF copper was drawn for.

| Line | Price |
|---|---|
| Four-layer base price | $8.00 |
| ENIG finish | $16.90 |
| 0.2 mm vias | $16.86 |
| 4-wire Kelvin test, required with 0.2 mm vias | $16.71 |
| Tg155 FR-4, required with 0.2 mm vias | $3.37 |
| Confirm production file | $1.05 |
| Total, 5 boards | $62.89 |

Impedance control (+/-10 %, with a test coupon) would add $33.08. It is left
out: the 50 ohm lines are designed from JLCPCB's published stack either way.

**Assembly fees.** Economic PCBA, which allows one-sided assembly, four
layers and 0.5 mm pitch:

| Fee | Price |
|---|---|
| Setup | $8.18 |
| Stencil | $1.53 |
| 240 SMT joints a board | $0.77 |
| 4 through-hole joints a board (the USB-C shell) | $0.13 |
| X-ray of the two leadless chips (U5, U8) on 2 boards | $6.56 |
| Feeder loading, 14 extended parts at $3.07 | $42.98 |
| Confirm parts placement | $0.45 |
| Total | $60.60 |

**Parts**, matched to JLCPCB's library, with stock and prices read on
2026-12-14. R5 and R19 are not fitted; the test points and antennas are
copper only.

| Ref | LCSC | Part | Price for 2 boards |
|---|---|---|---|
| U8 | C1337280 | ST STM32L432KCU6 (179 in stock) | $21.59 |
| U5 | C2151599 | Infineon BGT24LTR11N16E6327XTSA1. Pre-order, 2 minimum | $12.05 |
| J1 | C3020560 | GCT USB4105-GF-A. Pre-order, 8 minimum | $10.25 |
| U7 | C2922448 | TI ADS131M02IPWR | $6.57 |
| U6 | C1517414 | TI OPA2388IDR | $4.17 |
| J2 | C150517 | Amphenol 20021121-00010C4LF, 2x5, 1.27 mm, SMD | $1.23 |
| U2, U3, U4 | C80670 | TI LP5907MFX-3.3/NOPB | $0.98 |
| C2 to C8 | C337443 | Taiyo Yuden EMK107BB7225KA-T, 2.2 µF 16 V X7R | $0.57 |
| Q1 | C151491 | Infineon BSS209PWH6327 | $0.43 |
| Y1 | C19723462 | huaxindianzi 3K32.768RQ, 32.768 kHz, 7 pF, 20 ppm | $0.34 |
| C12, C14 to C17, C20, C21, C27 | C106248 | YAGEO CC0603KRX7R7BB105, 1 µF 16 V X7R | $0.24 |
| FB1 | C113025 | Murata BLM18EG221TN1D, 220 ohm at 100 MHz, 1 A | $0.16 |
| U1 | C2827654 | TECH PUBLIC USBLC6-2SC6 | $0.09 |
| R3 | C25759 | 16 kohm 1 % 0402 | $0.01 |
| The other 37 capacitors and resistors | C14663, C52923, C19702, C21120, C19666, C1634, C23186, C21189, C25804, C25803, C21190, C22775, C22859, C23140 | JLCPCB basic parts, no loading fee | $0.56 |

Changes from `hardware/fab/heartbeat_radar-bom.csv`:

- U1: ST's own USBLC6-2SC6 is on pre-order at JLCPCB with a minimum of 71,
  so an in-stock part with the same number and pinout was priced. U1 is
  optional: USB works without it.
- FB1: the cheapest stocked bead is now on pre-order, and the suggested Murata
  BLM18PG221SN1D was not found, so the Murata BLM18EG221TN1D (1 A) was priced.
- Y1: a 7 pF, 20 ppm crystal in the same 3.2 x 1.5 mm size, in place of the
  suggested Abracon part.
- J2: an Amphenol 2x5, 1.27 mm SMD header in place of the suggested Samtec
  one. Still to be checked against Nick's cable.
- J1: the in-stock USB4105-GF-A-060 (C3025063, $1.46 each) would save about
  $7, if it fits the same footprint. Not checked.
- The orderable codes for U5 and Q1, marked "believed" in the bill of
  materials, are the ones JLCPCB lists.

Before ordering:

- The pre-order parts (U5, J1) are bought first, as a separate step, and have
  to reach JLCPCB before assembly starts. Their lead time is not shown.
- The RF copper has to be redesigned for FR-4 and simulated: patches, 50 ohm
  lines, matching structures and stubs. Infineon's reference does not cover
  FR-4, and JLCPCB's dielectric constant is not specified at 24 GHz.
- Prices and stock move. These were read on 2026-12-14.

Ways to cut it further, all design changes, none decided:

- 0.3 mm minimum vias instead of 0.2 mm save about $37 on the boards (the via
  line, the Kelvin test and the Tg155 material), but the layout round the
  transceiver and under IC pins would need rework.
- Basic X5R 2.2 µF capacitors (C23630) instead of X7R save $3.07. The LP5907
  accepts X5R.
- Every extended part left off saves $3.07 of loading. U1 is optional.

### Order settings and status (2026-12-14)

The radar chip was the only part JLCPCB's assembly form showed as short; the
USB-C connector was in stock by then. Nick pre-ordered 2 chips (C2151599,
$11.62 reference price) into his JLCPCB parts library. JLCPCB confirms the
price and lead time by email within 48 hours. The board and assembly order
waits for the chips to arrive there.

**Update, 2026-12-15: the pre-order failed.** JLCPCB emailed that the chip is out
of stock and could not be quoted, and refunded the $11.62. Other routes, from
web search results and not yet tried:

- JLCPCB Global Sourcing: JLCPCB buys from distributors such as DigiKey and
  holds the parts for assembly. 9 to 20 business days by its help pages. Orders
  cannot be cancelled or returned once paid.
- Consignment: buy the chips and ship them to JLCPCB. Extra handling and import
  charges apply, and support on Economic assembly is not confirmed.
- DigiKey listed about 1,288 in stock at about $6.58 each.

Settings chosen on the order form, which had changed since the estimate:

| Setting | Value |
|---|---|
| Layers, thickness | 4, 1.2 mm |
| Layer sequence | L1 `F_Cu.gtl`, L2 `In1_Cu.g1`, L3 `In2_Cu.g2`, L4 `B_Cu.gbl` |
| Layer stackup | JLC04121H-7628 (the form notes the real thickness, 1.1212 mm) |
| Surface finish, copper | ENIG, 1 oz outer, 0.5 oz inner |
| Impedance control | No requirement |
| Via covering | Plugged ("Tented" is no longer offered) |
| Min via hole/diameter | 0.2 mm / (0.3/0.35 mm) |
| Assembly | Economic, top side, 2 boards, confirm parts placement |
| Assembly files | `heartbeat_radar-jlcpcb-bom.csv`, `heartbeat_radar-jlcpcb-cpl.csv` |

Still to check when the order is placed: stock of every part again, pin 1 of
each IC in the placement preview, and how "Plugged" treats the open vias in the
ground pads of U5 and U8.

### Stock check and board review (2026-12-22)

For 2 assembled boards. Read from JLCPCB's part pages, except where marked LCSC
(its sister distributor; the two agreed closely on the parts read from both).

| Ref | LCSC number | Stock | Enough? |
|---|---|---|---|
| U5 radar chip | C2151599 | 0, pre-order only | No. The last pre-order was cancelled |
| U5, the same chip under a second number | **C534254** | **51, of which 46 can be ordered, $1.31** | **Yes** |
| J1 USB-C | C3020560 | **5, pre-order with a minimum of 8** | **No.** C3025063 replaces it |
| J1 alternative, USB4105-GF-A-060 | C3025063 | 2,885 | Yes |
| U8 STM32 | C1337280 | 83, of which 42 can be ordered | Yes, thin |
| Q1 | C151491 | 218 | Yes |
| U7 ADC | C2922448 | 7,023 | Yes |
| U6 op-amp | C1517414 | 9,231 | Yes |
| U2 to U4 regulators | C80670 | 32,780 | Yes |
| U1 ESD | C2827654 | 208,052 | Yes |
| J2 header | C150517 | 9,945 | Yes |
| Y1 crystal | C19723462 | 3,070 | Yes |
| R26, 1 ohm (replaced the bead FB1) | C22936 | 313,187 | Yes |
| 2.2 uF X7R | C337443 | 9,957 | Yes |
| The other 16 resistor and capacitor lines | see the BOM | 11,030 or more each (LCSC) | Yes |

C534254 is listed as Infineon "BGT 24LTR11N16 E6327", the same part number without
Infineon's packing suffix (XTSA1). Package, supply, frequency and output power on
the listing match the datasheet, and it is open to Economic assembly. Its price is
far below the other listing's $6, which has not been explained: look for the marking
LTR11 on the first board. The parts file for JLCPCB now uses this number.

Other 24 GHz chips JLCPCB had in stock (ADF5901, ADF5902, BGT24ATR11) do not fit:
different packages and pinouts, and the two ADI parts are transmitters only.

Checked against the makers' drawings:

- C3025063 is the same GCT connector with 0.60 mm shell stakes instead of
  0.95 mm. The board footprint is the one GCT recommends for all lengths.
- C150517 matches the J2 footprint: 6.30 mm over the pads, 2.40 mm long, same
  pin order, no locating posts. It has no shroud or key, so the cable can be
  plugged in backwards.

**USB plug-in spike, fixed.** The regulators' inputs have an absolute maximum of
6 V. A simple model of plugging into a live port (5.25 V, 0.3 to 2 m cable, the
ferrite bead FB1, about 7 uF of effective ceramic) peaked at 6.4 to 6.7 V. With
1 ohm in series it does not overshoot. So FB1 became R26, 1 ohm 0603 (C22936,
313,187 in stock, a basic part with no loading fee), at about 0.12 V drop. An
estimate, not a measurement.

**The parts file for JLCPCB now uses C534254 (U5), C3025063 (J1) and C22936
(R26),** and every line was in stock on 2026-12-22. The price estimate above was
made before these swaps.

Where pin 1 (or the opening) must be in JLCPCB's placement preview, with the USB
connector at the bottom: U1 bottom left; U2, U3, U4 top left; U5 top left; U6
bottom right; U7 top right; U8 top right; Q1 bottom right; J2 top left; J1 opening
towards the bottom edge.

### Chip recheck against the datasheets (2026-12-22)

Every pin of U1 to U8, Q1, J1, J2 and Y1 was read from the board file and compared
with the maker's datasheet for the part JLCPCB would fit. **No wiring, pinout or
footprint error was found**, and the board matches the schematic on every one of
these pins. U1 is TECH PUBLIC's copy of the ST part; its pinout is the same as ST's.
J2 was compared with the pinout Nick gave, not tried with the cable.

**One issue, fixed the same day: the order the supplies come up.** ST's datasheet (DS11451,
section 3.9) says VDDA must stay below VDD + 0.3 V while VDD is below 1 V. VDDA
comes from `+3V3_A` and VDD from `+3V3_D`, which has about twice the capacitance and
so probably rises more slowly. With all three
regulators started together, a simple model put VDDA 0 to 1.9 V ahead for some
tens of microseconds, depending on the two regulators. It is an estimate: TI does not
give the start-up current closely enough to say more. Damage was unlikely, but it was
outside ST's rule. U3's enable pin (3) now comes from `+3V3_D` instead of `+5V`, so the
analog rail starts after the digital one. TI guarantees the enable threshold only as
between 0.4 and 1.2 V, so check the order with an oscilloscope on TP3 and TP4.

Two points for the firmware and bring-up:

- The crystal (70 kohm, 7 pF, 1 pF shunt) needs about 0.76 uA/V. That is just over
  the STM32's medium-low drive setting (0.75), so use medium-high (LSEDRV = 10).
- DIV_OUT's guaranteed high level, 2.4 V, is only 0.04 V above the STM32's strictest
  input limit (0.7 x VDD at 3.37 V), and 0.49 V above ST's design figure. It should
  work, but look at it first if the divider count is unreliable.

### Quote (2026-12-22)

**JLCPCB's price is $156.31 for 5 boards with 2 assembled, before shipping and
duty. Its checkout page puts the delivered total at $252.57 with DHL, before any
coupon.** Both were read in its desktop app with the corrected files (U3 enabled by
`+3V3_D`) uploaded. All 28 part lines matched and were in stock. Nothing was ordered.

| 1.6 mm, Economic assembly | Price |
|---|---|
| 5 bare boards | $62.89 |
| Parts, 28 lines | $41.08 |
| Loading fee for parts it does not keep on the machine | $40.17 |
| Setup, stencil, soldering, checks | $12.17 |
| **Boards and assembly** | **$156.31** |
| Shipping, DHL, 2 to 4 business days | $34.02 |
| US customs duty, 35 % of the goods | $54.72 |
| Duty and tax disbursement fee | $7.52 |
| **Delivered, before coupons** | **$252.57** |

- **Pick DHL.** UPS, the default, comes to $268.99 and FedEx to $268.46. Shipping
  depends on the delivery address.
- **One coupon per order, and none confirmed for this one.** JLCPCB's help page says
  coupons cannot be combined, and that a PCB coupon and an assembly coupon are
  separate types. The cart applied a $20 assembly coupon by itself while two copies
  of the board were ticked, but shows no coupon for one copy. That fits the coupon's
  $100 minimum, since assembly for one copy is $93.42. The $15 assembly coupon has no
  such minimum and would give about $237.57, but neither the cart nor the checkout
  page showed it. Look for it on the payment page, after "Submit Order".
- **No sales tax line is shown.** JLCPCB charged 10.25 % on earlier orders, which
  would be about $16 here. Check the payment page for it.
- An earlier version of this section said about $185, which left out duty and the
  fee. The $208 estimate of 2026-12-14 left them out too. A later one said $260 to
  $270, which included sales tax.
- The cart holds the corrected board only, `heartbeat_radar_fab_Y15`. The copy from
  before the U3 fix, `Y14`, was removed on 2026-12-22.
- **At 1.2 mm, as the board file is drawn, the estimate is about $310 to $340
  delivered.** JLCPCB does not offer Economic assembly at 1.2 mm, and Standard costs
  more and grows the board to 71 x 71.5 mm with break-off rails.
- The quote is for stack JLC04161H-7628. It has the same layers above the ground
  plane as the drawn stack: 35 um copper, 0.2104 mm of 7628 prepreg, 15.2 um inner
  copper. Only the core changes, 1.065 mm for 0.6 mm. In1 is solid ground under all
  the RF copper, so the antennas and lines should behave the same. The board file
  still says 1.2 mm.
- **Tick J1 by hand on the parts page.** JLCPCB leaves the USB connector unticked,
  marked as difficult to assemble, and would ship the boards without it.

**Placement preview, checked.** With KiCad's own angles, JLCPCB's preview showed nine
parts turned the wrong way (U1 to U7, Q1 and J2) and the USB connector 1.5 mm too low.
`export_fab.py` now corrects these in the placement file. The corrected file was
uploaded again: every one sits on its pads, with pin 1 at the board's mark. J2 has no
pin 1 mark in the preview, but the part is the same both ways round. The corrections
belong to these LCSC part numbers; check the preview again if one is swapped.

## Sunstone: what its site shows

ASC Sunstone, Oregon, USA. Read from sunstone.com and its OneQuote form on
2026-12-12. No files were uploaded and nothing was saved or ordered.

- **Can it build the board?** Its materials page lists the Rogers RO4000
  series for multilayer boards, including hybrid stacks with FR-4. Turnkey
  assembly is offered in the same order through Screaming Circuits.
- **Price.** With "Rogers 4000 Series" selected, every price in the form turns
  to "Custom": it is a quote by request, not an instant price.
- **FR-4 price for comparison.** The same board in FR-4 (4 layers, 0.047 in,
  ENIG, 5 mil track and gap, 8 mil smallest drill) is **$266.06 a board for 5,
  $1,330 in all**, at the 3 week lead time, and $407.79 a board at 1 week. The
  8 mil drill forces its dearest tier. PCBWay's figure for the same FR-4 board
  is $237 for all 5.
- **Rules.** Against its published capabilities table:

| Feature | On the board | Sunstone's table | Verdict |
|---|---|---|---|
| Smallest drill | 0.2 mm (7.9 mil) | 8 mil in the reviewed tier, 5 mil custom | At the limit |
| Track and gap, outer, 1 oz | 0.2 and 0.15 mm | 5/5 mil, 4/4 reviewed, 3/3 custom | Fine |
| Via pad, outer layers | Small vias: hole + 0.2 mm. Others: hole + 0.3 mm | Finished hole + 10 mil (0.254 mm) | Small vias too small |
| Via pad, inner layers | Same pads as outer | Finished hole + 16 mil (0.41 mm) | Too small on both via sizes, by the table |
| Track width tolerance | Needs about +/-1 mil | 20 % standard, +/-1 mil in the custom tier | Available |

The via pads are the problem. By Sunstone's table the 61 small vias need
larger pads on every layer, and those are the vias at the radar chip and on
the isolation stubs. A custom quote may allow tighter pads; the table does not
say.

**Verdict.** Not a cheaper option. On the one like-for-like number, FR-4,
Sunstone is about five to six times PCBWay's price. What it offers instead is
US manufacture, the tight etching tolerance and engineers to talk to.

## Other candidates

Multi-CB advertises hybrid Rogers and FR-4 boards and has not been asked.
JLCPCB cannot build this board: in a reply on its own site dated
December 2025 it says it cannot mix materials in one board.

## What a fab's answer may change

- A larger minimum via changes the vias at the radar chip and the ends of the
  isolation stubs. Those are RF structures, so the Momentum run of the final
  copper should wait for this answer, or be repeated after it.
- A different FR-4 build changes only the board thickness.
- A different top laminate or thickness means resizing the antennas.

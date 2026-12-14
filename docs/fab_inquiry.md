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
nobody has confirmed (crystal, ferrite bead, USB-C connector, SWD header), and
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
| All FR-4, four layers, at a low-cost turnkey fab such as JLCPCB | The antennas, the 50 ohm lines and the matching structures are redesigned for FR-4. Infineon's reference no longer applies | Not priced. PCBWay's own FR-4 price for this board is $237 for 5, and low-cost fabs are well under that |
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

# Heartbeat Radar

A 24 GHz continuous-wave radar board with custom patch antennas that measures
one person's breathing and heart rate from 1 to 2 m away, without contact.

## How it works

The board transmits a steady 24 GHz tone and receives the reflection from the
person's chest. Chest motion changes the path length, which shows up as a phase
change in the received signal:

$$\Delta\phi = \frac{4\pi\,\Delta x}{\lambda}$$

A heartbeat moves the chest surface by roughly 0.3 mm, which is about 17 degrees
of phase at 24 GHz. Breathing is 10 to 100 times larger. The receiver's I and Q
outputs are digitised and the two motions are separated in software.

## Status

Early design. Done so far:

- A single inset-fed patch antenna has been drawn and simulated in Keysight
  ADS 2027 (Momentum Microwave).
- The transceiver has been chosen: Infineon BGT24LTR11N16 (1 TX, 1 RX, I/Q
  outputs, single-ended 50 ohm RF pins, no PLL needed for CW operation).
- A transmit and receive patch pair has been simulated for isolation. At
  18 mm spacing the coupling is -44.7 dB.

The project originally also covered a car speed gun. That was dropped to keep
the scope on vital signs, which removes the need for large antenna arrays.

## Design choices

| Item | Choice | Reason |
|---|---|---|
| Frequency | 24.0 to 24.25 GHz ISM band | Unlicensed, and a PCB patch antenna is still practical |
| Transceiver | Infineon BGT24LTR11N16 | In production, I/Q outputs, connects directly to a 50 ohm feed |
| Antennas | One patch for transmit, one for receive | About 6 dBi each is ample at 1 to 2 m |
| Patch spacing | 18 mm centre to centre | Gives about 45 dB of isolation with no extra structures |
| Baseband | DC-coupled I and Q, 0.1 to 3 Hz | Breathing and heartbeat sit in this band |

Signal strength is not the limit at this range. The limits are
transmit-to-receive leakage, low-frequency noise in the baseband, and separating
the heartbeat from breathing. The numbers are worked through in
[Link budget](#link-budget) below.

## Single patch element

Substrate: Rogers RO4350B, 0.254 mm (10 mil), design Er 3.66, 35 um copper.

| Dimension | Value |
|---|---|
| Patch width | 4.07 mm |
| Patch length (resonant) | 3.17 mm |
| Feed line width (50 ohm) | 0.54 mm |
| Feed line length | 4.00 mm |
| Inset depth | 1.09 mm |
| Inset gap, each side | 0.20 mm |

Simulated results at resonance:

| Quantity | Value |
|---|---|
| Resonant frequency | 24.2 GHz (target 24.125 GHz) |
| S11 at resonance | about -32 dB |
| -10 dB bandwidth | about 23.97 to 24.45 GHz |
| Directivity | 7.27 dBi |
| Gain | 6.05 dBi |
| Radiation efficiency | 75.5 % |
| Beam peak | 12 degrees off boresight, toward the feed |

### Layout

![Patch layout](docs/images/01_patch_layout.png)

### Substrate stack

![Substrate stack](docs/images/02_substrate_stack.png)

### EM setup

Momentum Microwave, adaptive sweep 20 to 28 GHz plus a second sweep across the
resonance, 30 cells per wavelength, edge mesh on.

![EM setup frequency plan](docs/images/03_em_setup_frequency_plan.png)

### Return loss

![S11](docs/images/04_s11_return_loss.png)

### Far field and surface currents at 24.2 GHz

![Far field and currents at resonance](docs/images/05_far_field_and_currents_24p2GHz.png)

![Antenna parameters](docs/images/06_antenna_parameters.png)

For comparison, the same structure at 20 GHz, away from resonance. The patch is
barely excited and the feed line does most of the radiating.

![Off resonance at 20 GHz](docs/images/07_off_resonance_20GHz.png)

## Transmit and receive pair

Two copies of the patch side by side, one port each, simulated in Momentum to
find how much transmit power couples directly into the receive antenna (S21).

| Configuration | S21 at 24.125 GHz | S11 at 24.125 GHz |
|---|---|---|
| 12 mm centre to centre | -35.1 dB | -18.8 dB |
| 18 mm centre to centre | -44.7 dB | -18.8 dB |
| 18 mm, with a grounded strip between the patches | -44.8 dB | -18.8 dB |

Findings:

- Both patches keep the single-patch resonance (24.2 GHz, about -32 dB), so
  they behave as independent antennas at these spacings.
- Coupling peaks at the patch resonance and falls to -45 dB or lower away from
  it, so the patches themselves are the leakage path, not the feed lines.
- Widening the spacing from 12 to 18 mm improved isolation by 9.6 dB. That is a
  much steeper fall-off than far-field spreading, which points to near-field
  coupling through the air above the board.
- A 1 mm grounded strip with 11 vias between the patches changed S21 by 0.1 dB.
  On a substrate this thin (about 2 % of a wavelength) very little power
  travels inside the dielectric, so there is almost nothing for a via fence to
  block. The strip is left off the design.

The chosen layout is 18 mm spacing with no strip.

### 12 mm spacing

![Pair layout at 12 mm](docs/images/08_pair_layout_12mm.png)

![Pair S-parameters at 12 mm](docs/images/09_pair_sparams_12mm.png)

### 18 mm spacing

![Pair layout at 18 mm](docs/images/10_pair_layout_18mm.png)

![Pair S-parameters at 18 mm](docs/images/11_pair_sparams_18mm.png)

### 18 mm spacing with a grounded strip

The substrate gained a via mapping on the `hole` layer, from the conductor
layer down to the ground plane.

![Substrate stack with via](docs/images/12_substrate_with_via.png)

The strip is 1 mm wide and 8 mm long, with eleven 0.3 mm vias at 0.75 mm pitch.

![Pair layout with grounded strip](docs/images/13_pair_strip_layout.png)

![Mesh with grounded strip and vias](docs/images/15_pair_strip_mesh.png)

![Pair S-parameters with grounded strip](docs/images/14_pair_strip_sparams.png)

## Link budget

### From Friis to the radar equation

The Friis equation gives the power received over a one-way link of length $R$:

```math
P_r = P_t \, G_t \, G_r \left( \frac{\lambda}{4 \pi R} \right)^2
```

A radar uses that path twice, with the target in the middle. Taking it in steps:

1. Power density arriving at the target, from the transmit antenna:

```math
S_{target} = \frac{P_t \, G_t}{4 \pi R^2}
```

2. The target intercepts that density over its radar cross-section $\sigma$ and
   re-radiates it:

```math
P_{refl} = S_{target} \, \sigma
```

3. Power density arriving back at the radar:

```math
S_{radar} = \frac{P_{refl}}{4 \pi R^2}
```

4. The receive antenna collects it over its effective aperture
   $A_e = G_r \lambda^2 / 4\pi$:

```math
P_r = S_{radar} \, A_e = \frac{P_t \, G_t \, G_r \, \lambda^2 \, \sigma}{(4 \pi)^3 \, R^4}
```

This is the radar equation. It is two Friis links in series, which is why the
received power falls as $R^4$ instead of $R^2$. In decibels, with a loss term
$L$ for the feed lines:

```math
P_r = P_t + G_t + G_r + 20 \log_{10} \lambda + 10 \log_{10} \sigma - 30 \log_{10}(4\pi) - 40 \log_{10} R - L
```

### Chest reflection at 1.5 m

| Term | Value | In dB | Source |
|---|---|---|---|
| Transmit power $P_t$ | 4 mW | +6.0 dBm | Assumed, middle of the chip's 2 to 10 dBm range |
| Transmit gain $G_t$ | | +6.05 dBi | Simulated single patch |
| Receive gain $G_r$ | | +6.05 dBi | Simulated single patch |
| Wavelength $\lambda$ | 12.44 mm at 24.125 GHz | -38.11 dB | $20\log_{10}\lambda$, with $\lambda$ in metres |
| Cross-section $\sigma$ | 0.5 m² | -3.01 dB | Assumed for a chest |
| $(4\pi)^3$ | | -32.98 dB | |
| Range $R$ | 1.5 m | -7.04 dB | $40\log_{10}R$ |
| Feed loss $L$ | | -2.0 dB | Assumed, both directions combined |
| **Received power $P_r$** | | **-65.0 dBm** | Sum of the rows above |

### Heartbeat signal

Chest motion $\Delta x$ phase-modulates the reflection. The peak phase deviation
for a 0.3 mm heartbeat is

```math
\beta = \frac{4 \pi \, \Delta x}{\lambda} = \frac{4 \pi \times 0.3\ \text{mm}}{12.44\ \text{mm}} = 0.303\ \text{rad} \approx 17.4^\circ
```

For a small deviation, each modulation sideband has amplitude $\beta/2$ relative
to the carrier:

```math
20 \log_{10} \left( \frac{\beta}{2} \right) = -16.4\ \text{dBc}
```

so the heartbeat component is about -65.0 - 16.4 = **-81.4 dBm**.

Breathing moves the chest by several millimetres. At 4 mm the deviation is about
4.0 rad, more than a full half-turn of phase, so the
small-signal approximation does not hold for it. This is why the receiver needs
both I and Q outputs: the phase has to be recovered with an arctangent, not read
from one channel.

### Noise floor and margin

Thermal noise in a bandwidth $B$ with receiver noise figure $NF$:

```math
N = -174\ \text{dBm/Hz} + NF + 10 \log_{10} B
```

Using the datasheet's 10 dB noise figure plus a 5 dB allowance, and $B = 1$ Hz:

```math
N = -174 + 15 + 0 = -159\ \text{dBm}
```

```math
\text{SNR} = -81.4 - (-159) \approx 78\ \text{dB}
```

That margin is against thermal noise only. It does not include flicker noise,
which is far higher than thermal noise below a few hertz, or noise carried in by
leakage. Even a 40 dB penalty from those would leave about 38 dB.

### Why isolation matters more than gain

With the simulated 44.7 dB of isolation between the transmit and receive
patches, the leakage reaching the receiver is

```math
P_{leak} = P_t - 44.7 = -38.7\ \text{dBm}
```

which is about 26 dB stronger than the chest reflection. It shows up as a large
DC offset on I and Q and brings the oscillator's phase noise with it. Adding
antenna gain raises the wanted signal by a few dB. Improving isolation lowers
the largest unwanted signal directly. Leakage inside the transceiver and
between the feed lines near its pins is not included in this figure and may be
larger than the antenna coupling.

## Scripts

`scripts/` holds Python scripts that run inside the ADS Python console
(Tools > Python Console) with `%run <path>`.

- `test01_microstrip.py`: simulates a 50 ohm microstrip line from 20 to 28 GHz
  and saves the dataset for Data Display.
- `test02_patch_layout.py`: draws the patch above as a layout cell.

The scripts contain absolute paths to one machine's workspace and need editing
before use elsewhere.

## Next steps

1. Simulate the feed routing from the transceiver's pads out to the two
   patches, where the lines run close together.
2. Fix the board stackup with the fab.
3. Design the baseband: low-drift DC-coupled I/Q amplifiers, anti-alias filter,
   high-resolution ADC, STM32.
4. Develop the signal processing on an Infineon BGT24LTR11 evaluation kit while
   the board is designed.
5. Lay out the board in KiCad with two or three patch variants on the panel.
6. Validate heart rate against a chest strap or pulse oximeter.

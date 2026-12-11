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

The project originally also covered a car speed gun. That was dropped to keep
the scope on vital signs, which removes the need for large antenna arrays.

## Design choices

| Item | Choice | Reason |
|---|---|---|
| Frequency | 24.0 to 24.25 GHz ISM band | Unlicensed, and a PCB patch antenna is still practical |
| Transceiver | Infineon BGT24LTR11N16 | In production, I/Q outputs, connects directly to a 50 ohm feed |
| Antennas | One patch for transmit, one for receive | About 6 dBi each is ample at 1 to 2 m |
| Baseband | DC-coupled I and Q, 0.1 to 3 Hz | Breathing and heartbeat sit in this band |

A link budget at 1.5 m puts the chest reflection near -65 dBm with single
patches and the heartbeat sideband about 16 dB below that, against thermal noise
near -159 dBm in a 1 Hz bandwidth. Signal strength is therefore not the limit.
The limits are transmit-to-receive leakage, low-frequency noise in the baseband,
and separating the heartbeat from breathing.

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

## Scripts

`scripts/` holds Python scripts that run inside the ADS Python console
(Tools > Python Console) with `%run <path>`.

- `test01_microstrip.py`: simulates a 50 ohm microstrip line from 20 to 28 GHz
  and saves the dataset for Data Display.
- `test02_patch_layout.py`: draws the patch above as a layout cell.

The scripts contain absolute paths to one machine's workspace and need editing
before use elsewhere.

## Next steps

1. Simulate a transmit and receive patch side by side and read the coupling
   between them (S21) against spacing and orientation. Target 35 dB or better.
2. Fix the board stackup with the fab.
3. Design the baseband: low-drift DC-coupled I/Q amplifiers, anti-alias filter,
   high-resolution ADC, STM32.
4. Develop the signal processing on an Infineon BGT24LTR11 evaluation kit while
   the board is designed.
5. Lay out the board in KiCad with two or three patch variants on the panel.
6. Validate heart rate against a chest strap or pulse oximeter.

# Heartbeat Radar

A 24 GHz radar board with custom patch antennas, intended to work as both a
car speed gun (CW Doppler) and a single-person vital-signs sensor (breathing
and heart rate).

## Status

Early antenna design. A single inset-fed patch has been drawn and simulated in
Keysight ADS 2027 (Momentum Microwave). The transceiver chip, board stackup and
array size are not chosen yet.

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

Shown with the Momentum mesh overlaid.

![Patch layout with mesh](docs/images/01_patch_layout.png)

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

1. Choose the 24 GHz transceiver chip and run the link budget for both modes.
2. Fix the board stackup with the fab.
3. Design the patch array and feed network (about 18 dBi wanted for the speed gun).
4. Simulate transmit and receive arrays together for isolation.

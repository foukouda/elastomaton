<p align="center" width="100%">
  <img alt="Logo" width="33%" src="logos/LOGO.svg">
</p>

<h1 align="center">ELASTOMATON</h1>

<p align="center">
  Motorised cyclic stretch tester for flexible, stretchable sensors
</p>

<p align="center" width="100%">
  <a href="LICENSE">
    <img alt="License: CERN-OHL-P v2" src="https://img.shields.io/badge/License-CERN--OHL--P%20v2-blue">
  </a>
  <img alt="Status" src="https://img.shields.io/badge/Status-Specification-orange">
  <img alt="Software: Python" src="https://img.shields.io/badge/Software-Python-3776AB">
</p>

***

## OVERVIEW

**ELASTOMATON** is an open bench tester that cyclically stretches a flexible coupon, such as a printed-electrode artificial-skin sample, under programmable strain profiles, while measuring the coupon's printed electrodes in real time.

One clamp is fixed and a linear actuator moves the other. A load cell measures the force, and separate contacts connect to the electrodes. Position, force and electrical data are logged together, on one clock.

<p align="center" width="100%">
  <img alt="CAD of the tester: linear module, moving clamp on the carriage and fixed clamp on the load cell" width="90%" src="CAO/mors_et_cellule/images/vue_ensemble.png">
</p>

Its tests must be repeatable, run unattended, and answer two questions:

1. How does the sensor's electrical response change under strain?
2. How does that response degrade with fatigue?

The project covers the whole machine:
- mechanical frame, clamps and guard
- motion: linear module, servo motor and drive
- force measurement and 4-wire resistance measurement
- motion and acquisition controller
- Python software for test control, logging and live plotting
- safety circuit

> ℹ️ The project is at the **specification stage**, with a first CAD of the clamps (see [Current CAD](#current-cad)). The values below are targets from the current draft specification, and several depend on the [open decisions](#open-decisions).

***

## DESIGN GOALS

- Characterise the electrical response of stretchable sensors under controlled strain
- Run fatigue tests of 100,000 cycles or more, unattended and repeatable
- Keep the mechanical clamping and the electrical contacts separate, so neither disturbs the other
- Log every quantity on one shared clock, so strain, force and resistance can be compared sample by sample
- Reject impossible test profiles before the motor moves
- Stop safely on any fault, with or without the PC
- Keep the design open, documented and easy to reproduce

***

## SPECIFICATIONS

Requirement IDs (M1, C1, S1…) are the ones used in the specification and in issues.

### Mechanical

| ID | Requirement |
| --- | --- |
| M1 | Uniaxial, horizontal stretch: a linear actuator moves one clamp, the other is fixed |
| M2 | Coupon: 20–100 mm gauge length, up to about 30 mm wide (to be confirmed) |
| M3 | At least 50 % strain at every gauge length, so 50 mm of stroke at 100 mm |
| M4 | Speed adjustable from 0.1 to 100 mm/s (the lower limit applies to constant-speed ramps) |
| M5 | Position resolution of 0.1 mm or better |
| M6 | Rubber-faced or serrated clamps with adjustable pressure, to avoid slip and tearing at the grips |
| M7–M8 | Zero-strain reference set by a pre-tension procedure |

### Test control

| ID | Requirement |
| --- | --- |
| C1 | Programmable strain amplitude (%), waveform (triangle, sine, trapezoid with hold), frequency (0.01–5 Hz) and dwell time |
| C2 | Programmable minimum strain for each cycle |
| C3 | Profiles outside the travel, speed or acceleration limits are rejected before the test, with the limit they exceed |
| C4 | 100,000+ cycles, time-based tests and ramp-to-failure tests |
| C5 | Relaxation: hold a fixed strain and record the force |
| C6 | Creep: hold a fixed force and record the strain (needs closed-loop force control) |
| C7–C8 | Pause and resume; automatic stop on slip, break or force limit |
| C9 | After a power cut or crash, data and cycle count are kept; motion never restarts without operator confirmation |

### Measurement and logging

| ID | Requirement |
| --- | --- |
| S1–S2 | Load cell of 5–50 N in series with the coupon, on the fixed-clamp side |
| S3 | Displacement from the motor encoder, ideally verified by an independent measurement |
| S4–S5 | 4-wire (Kelvin) resistance on selected electrode traces; the multiplexer switches both current and sense lines |
| S6 | Optional: capacitance or impedance readout |
| S7–S8 | Cycle number, time, position, force and resistance logged on one shared clock, to timestamped CSV |
| S9 | At least 50 samples per cycle for position and force (250 samples/s at 5 Hz) |
| S10 | Data saved continuously, split across files, with settings, coupon details, calibration and events |
| S11 | Optional: temperature and humidity logging |

### Electrical interface

| ID | Requirement |
| --- | --- |
| E1 | Electrode contacts separate from the clamps, or clamps electrically isolated |
| E2 | Contacts on the non-stretching region, or compliant (conductive elastomer, pogo pins) |
| E3 | Test current low enough not to heat or damage the traces |
| E4 | Servo noise controlled by shielding, earthing and cable routing, and checked on a reference resistor |

***

## OPERATING RANGE

**The maximum speed and the maximum frequency cannot be combined at every stroke.** For a cycle stroke *s* (clamp travel between the lowest and highest strain) and a peak speed *v*, the highest frequency is:

| Waveform | Highest frequency |
| --- | --- |
| Triangle | f = v / (2s) |
| Sine | f = v / (πs) |
| Trapezoid | f = 1 / (2s/v + total hold time per cycle) |

| Example at 50 % strain | Cycle stroke | Max. triangle at 100 mm/s | Max. sine at 100 mm/s | Speed needed for 5 Hz, triangle / sine |
| --- | --- | --- | --- | --- |
| 20 mm gauge length | 10 mm | 5 Hz | 3.18 Hz | 100 / 157 mm/s |
| 50 mm gauge length | 25 mm | 2 Hz | 1.27 Hz | 250 / 393 mm/s |
| 100 mm gauge length | 50 mm | 1 Hz | 0.64 Hz | 500 / 785 mm/s |

At 5 Hz and 100 mm/s, the stroke is limited to 10 mm (triangle) or 6.4 mm (sine). The triangle and trapezoid values assume instant changes in speed, so real limits are lower.

| Frequency | 5 Hz | 1 Hz | 0.1 Hz | 0.01 Hz |
| --- | --- | --- | --- | --- |
| **Time for 100,000 cycles** | 5.6 hours | 27.8 hours | 11.6 days | 116 days |

***

## SYSTEM ARCHITECTURE

```mermaid
flowchart LR
    PC["PC<br/>Python: control, logging, live plot"]
    MC["Motion and acquisition controller"]
    DRV["Servo drive<br/>A6-200RS"]
    MOT["Servo motor<br/>A6M40-100L2A1-M17"]
    LIN["Linear module<br/>LK60-40DL10S3-210"]
    MCL["Moving clamp"]
    CPN(["Coupon"])
    FCL["Fixed clamp"]
    LC["Load cell 5–50 N<br/>and amplifier"]
    CON["Electrode contacts"]
    MUX["Multiplexer<br/>current + sense lines"]
    OHM["4-wire resistance<br/>measurement"]
    ES["Emergency stop,<br/>limit switches"]

    PC <--> MC
    MC --> DRV --> MOT --> LIN --> MCL --> CPN --> FCL --> LC
    LC --> MC
    CPN --- CON --> MUX --> OHM --> MC
    ES --> DRV
```

| Subsystem | Role | Status |
| --- | --- | --- |
| PC software | Test profiles, limit checks, logging, live plot | First tool: [`software/jog_a6.py`](software/jog_a6.py) jogs the carriage from the keyboard over the drive's USB Modbus link, with software travel limits. Test profiles, logging and plot to be written |
| Motion and acquisition controller | Generates the waveform and timestamps all data, so PC delays affect neither | To be selected |
| Servo drive, motor, linear module | Moves the clamp | Part numbers confirmed on the product pages; manuals to read |
| Clamps and frame | Hold the coupon without slip or tearing | Clamps: first CAD, not validated. Frame: to be designed |
| Load cell and amplifier | Force, for stress-strain data and the force limit | To be selected |
| Electrode contacts, multiplexer, ohmmeter | 4-wire resistance on several traces | To be designed |
| Safety circuit | Emergency stop independent of the PC, limit switches, guard | To be designed |

***

## MOTION HARDWARE

The three motion components in the CAD are confirmed against the supplier's product pages (StepperOnline, 2 December 2026). The motor and drive are sold together as the kit [`A6-RS100L2A1-M17`](https://www.omc-stepperonline.com/fr/kit-de-servomoteur-ca-rs485-100w-serie-a6-3-000rpm-0-32nm-codeur-absolu-17-bits-ip67-a6-rs100l2a1-m17), with 3 m motor and encoder cables, and the module's page lists this kit as a compatible motor. Listed prices that day: €98.99 for the kit and €109.71 for the module. The manuals have not been read yet.

| Component | Part number | From the product page | Still to check |
| --- | --- | --- | --- |
| Linear module | [`LK60-40DL10S3-210`](https://www.omc-stepperonline.com/fr/serie-lk60-entrainement-par-vis-a-billes-charge-maximale-horizontale-verticale-20kg-6kg-course-210mm-pour-moteur-servo-lk60-40dl10s3-210) | 210 mm stroke; Ø 12 mm C7 ball screw, 10 mm lead; ± 0.01 mm position accuracy; 500 mm/s max; 170 N rated thrust; 20 kg horizontal payload; 3 NPN photoelectric sensors included; Ø 8 × 25 mm input shaft for a 40 mm, 100 W servo | Life; sensor wiring and positions |
| Servo motor | `A6M40-100L2A1-M17` | 220 VAC, 100 W; 0.32 Nm rated, 1.12 Nm peak; 3,000 rpm rated, 6,000 rpm max; 17-bit absolute magnetic encoder, single-turn (multi-turn needs the encoder cable with battery box); IP67; Ø 8 mm shaft; no brake | — |
| Servo drive | `A6-200RS` | 220 VAC single-phase, 200 W; pulse, RS485 or analogue control; 2 kHz speed-loop bandwidth | No STO (Safe Torque Off) is listed: the series sells separate `-STO` models. I/O connector and encoder output |

### Check against the specification

From the product pages, with 90 % screw efficiency assumed for the peak thrust:

| Check | Result | Assessment |
| --- | --- | --- |
| Stroke (M3) | 50 mm needed, 210 mm available | Sufficient, before end-stop margins |
| Gauge length range (M2, M3) | 20 mm gap to 150 mm needs 130 mm of travel | One fixed-clamp position covers the range |
| Speed (M4) | 100 mm/s needed, 500 mm/s available | Sufficient, with margin for D4 |
| Resolution (M5) | About 0.08 µm per encoder count; ± 0.01 mm module accuracy | Sufficient; clamp slip is not included |
| Thrust | 170 N rated; about 630 N from the motor's 1.12 Nm peak torque | **Far above the 5–50 N load cell range**: the drive's torque limit and overload protection are essential |
| Limit switches and homing (P3) | 3 sensors on the module; single-turn absolute encoder | Two sensors as limit switches, one for homing at each start-up, unless the battery encoder cable is fitted |
| Emergency stop (P4) | No STO listed for the `A6-200RS` | Cut the drive's power with a safety contactor, or choose an STO model; confirm in the manual |

***

## CURRENT CAD

The first clamps and load-cell mount, designed around the linear module, are in [`CAO/mors_et_cellule`](CAO/mors_et_cellule). **Work in progress**: strength, grip without slip and the load cell's capacity are not validated, and no load or slip test has been run yet. Design notes, open points and the checks done are in [ANALYSE.md](CAO/mors_et_cellule/ANALYSE.md) (in French).

<table>
  <tr>
    <td width="68%"><img alt="Load-cell side: printed support, load cell and fixed clamp" src="CAO/mors_et_cellule/images/cote_cellule.png"></td>
    <td width="32%"><img alt="Moving clamp, exploded view" src="CAO/mors_et_cellule/images/mors_mobile_eclate.png"></td>
  </tr>
  <tr>
    <td align="center"><sub>Load-cell side: printed support, load cell and fixed clamp</sub></td>
    <td align="center"><sub>Moving clamp, exploded: table, clamp plates, M5 and M6 screws</sub></td>
  </tr>
</table>

<p align="center" width="100%">
  <img alt="Top view of the tester" width="100%" src="CAO/mors_et_cellule/images/vue_dessus.png">
  <br><sub>Top view in the modelled position, with 185 mm between the clamps</sub>
</p>

| Part | Design | To check |
| --- | --- | --- |
| Clamps | Two 3D-printed PLA plates per clamp, 130 × 52 mm, for a 100 mm-wide coupon; closed by two M6 screws in heat-set inserts | Grip without slip; coupon width against M2 (up to about 30 mm) |
| Moving clamp | Printed table fixed to the carriage by four M5 × 20 screws; clamp held on the table by four M5 × 12 screws in heat-set inserts | Thread depth in the carriage |
| Load cell and fixed clamp | Load cell across the end of the module, on a printed support; fixed clamp on the cell's loaded end, as S2 requires | Cell capacity and load direction; bending from the off-centre mount; overload protection (P6) |
| Travel | Clamps 185 mm apart in the modelled position; from the module model, the carriage can move about 198 mm towards the load cell and 6 mm away from it | The clamps meet before the end of the module: limit switch and software limit positions. The 20–150 mm gauge-length range fits |

`Machine_cellule.step` includes the manufacturers' models of the linear module and the load cell; they remain under their manufacturers' terms (see [License](#license)). The renders are made from the STEP files by [`source/rendu.py`](CAO/mors_et_cellule/source/rendu.py).

A complete bench assembly, with the servo motor, the drive, a clamp on the carriage and a clamp on the load cell, is in [`CAO/banc`](CAO/banc) as STEP files exported from SolidWorks. It is also work in progress; see its [README](CAO/banc/README.md) (in French).

***

## TEST WORKFLOW

Planned sequence for one test:

```
1. Mount the coupon in both clamps; connect the electrode contacts on the non-stretching region
2. Enter the coupon's width and thickness (needed to compute stress)
3. Zero-strain reference: the moving clamp advances slowly until the force reaches a set threshold;
   that position becomes zero strain and the clamp separation becomes L₀
4. Define the profile: minimum strain, amplitude, waveform, frequency, dwell,
   then cycle count, duration or ramp-to-failure
5. The software checks the profile against travel, speed and acceleration limits
6. Run: live plot, pause / resume, automatic stop on slip, break or force limit
7. Data is saved continuously; the test can be analysed while it runs
```

***

## DATA OUTPUT

Each test produces timestamped CSV files and a record of its settings.

| Logged | Notes |
| --- | --- |
| Time | One shared clock for every quantity |
| Cycle number | Kept across pauses and restarts |
| Position and strain | Strain = ΔL / L₀ from clamp travel |
| Force and stress | Stress from the coupon's width and thickness |
| Resistance, per channel | Channels are read one after another, so each reading has its own channel number and timestamp |
| Events | Start, pause, resume, faults, open-circuit traces |
| Test record | Settings, coupon details, calibration data |

At 50 samples per cycle, 100,000 cycles produce 5 million rows, so data is split across several files.

***

## SAFETY

> ⚠️ The servo can push **170 N** continuously and about **630 N** at peak torque, far beyond what the coupon or a small load cell can take. The load cell needs mechanical overload protection, and the drive's torque must be limited.

> ⚠️ The emergency stop must work **without the PC or its software**. Its circuit is designed from the drive manual and a risk assessment. No STO input is listed for the `A6-200RS`, so the stop may have to cut the drive's power through a safety contactor.

> ⚠️ Mechanical end stops back up the limit switches. In the current CAD the clamps meet before the carriage reaches the end of the module, so the limits must stop it first. A guard keeps hands away from pinch points and contains a coupon if it breaks.

> ⚠️ Motion stops if communication with the PC is lost, and never restarts after a fault without operator confirmation.

***

## OPEN DECISIONS

| ID | Decision | Suggested starting point |
| --- | --- | --- |
| D1 | Coupon material, dimensions, maximum strain and expected force | Simple pull test on a sample. **Comes first**: load cell, clamps and electronics depend on it |
| D2 | Load cell range and accuracy | After D1; interchangeable cells if forces vary widely |
| D3 | Creep at constant force in the first version? | Start with relaxation, with a controller that can add force control |
| D4 | 5 Hz needed for strokes over 10 mm (triangle) or 6.4 mm (sine)? | Keep 100 mm/s and the operating range above; the module allows up to 500 mm/s if needed |
| D5 | Strain resolution | 0.1 % strain, or 0.02 mm at 20 mm gauge length |
| D6 | Number of traces, resistance range, accuracy, current, sampling rate | Measure sample traces, unstretched and stretched |
| D7 | Capacitance or impedance in the first version? | Start with resistance; keep contacts and wiring ready for it |
| D8 | Independent displacement measurement | Camera tracking marks on the coupon: measures real strain and reveals slip |
| D9 | Maximum strain for ramp-to-failure | After D1 |
| D10 | Are the module, motor and drive already bought? | Product pages checked (see [Motion hardware](#motion-hardware)); if not bought yet, check D1, D4 and D9 before ordering |

***

## DIRECTORY STRUCTURE

Planned layout, to be filled as the project grows:

    .
    ├─ docs          # Specification, decision log, test procedures
    ├─ CAO           # Mechanical CAD: clamps, load-cell mount, frame, guard (STEP, sources, renders)
    ├─ electronics   # Load-cell amplifier, multiplexer, contacts, safety circuit
    ├─ firmware      # Motion and acquisition controller
    ├─ logos         # Project logo
    ├─ software      # Python control, logging and live plot
    └─ data          # Example datasets and analysis notebooks

***

## CONTRIBUTING

Contributions are welcome: design reviews, mechanical and electronic design, software, test reports and documentation.

### Workflow

1. Create a branch off `main`: `feat/your-description`, `fix/your-description` or `docs/your-description`
2. Make your changes
3. Open a Pull Request against `main` with a clear description of the change and its rationale; cite the requirement IDs it affects

### Reporting issues and proposals

Open a GitHub Issue and include:
- the requirement or decision ID concerned (M3, D1…)
- the problem or proposal, with numbers, sketches or photos when relevant
- for a test result: coupon, profile, and the data file or plot

***

## LICENSE

Hardware design files in this repository are released under the **CERN Open Hardware Licence Version 2 – Permissive (CERN-OHL-P v2)**.

See [LICENSE](LICENSE) for the full licence text.

Under CERN-OHL-P v2:
- You may use, study, modify, and manufacture this design freely
- Derivative works do **not** need to remain open-source
- Modified files must carry a notice identifying the changes made and their author
- The original copyright and attribution notice must be preserved

```
Copyright The elastomaton contributors 2026.

This source describes Open Hardware and is licensed under the CERN-OHL-P v2.

You may redistribute and modify this documentation and make products using it
under the terms of the CERN-OHL-P v2 (https://cern.ch/cern-ohl). This
documentation is distributed WITHOUT ANY EXPRESS OR IMPLIED WARRANTY, INCLUDING
OF MERCHANTABILITY, SATISFACTORY QUALITY AND FITNESS FOR A PARTICULAR PURPOSE.
Please see the CERN-OHL-P v2 for applicable conditions.
```

> CAD models of commercial parts, if added to this repository, remain under their manufacturers' terms. The logo is not covered by the licence.

> For more on CERN-OHL licences: [cern.ch/cern-ohl](https://cern.ch/cern-ohl)

# Digital Current Control and Energy Recovery for an Inductive Load

An electrical engineering project to design, simulate, and evaluate
a programmable current-controlled power supply with energy recovery.

## Start here

We tell a coil what current we want. The controller chooses a voltage to try
to make that happen. These simulations show what works, what goes wrong,
and why each correction is needed.

Read **[How the current controller works](docs/learning_notes.md)** for a
step-by-step explanation in simple language, with graphs and examples.

![Current tracking with a voltage limit](docs/figures/05_voltage_limit.svg)

The controller sometimes asks for more than 6 V, but the simulated driver
can apply only 6 V. Current falls behind, and the integral correction keeps
growing. The guide explains what happens next.

## Project status

Python simulations now cover feedforward with P and PI current control,
resistance mismatch, integral gain comparison, and voltage saturation.
Anti-windup, converter models, and energy recovery remain future work.
Hardware implementation is a possible later stage.

## What are we building?

We are building a power converter that controls current through a coil.

The current will follow a programmed cycle:

1. Ramp up to a chosen current.
2. Hold that current.
3. Ramp down to zero.
4. Rest before the next cycle.

During ramp-down, the converter will return some of the coil's stored
magnetic energy to a DC-link capacitor for reuse.

The first version will control positive current using both positive
and negative voltage. Current reversal is outside the initial scope.

## Motivation

Accelerator magnet power supplies combine current control, power
conversion, measurement, and protection. Some also recover magnetic
energy between operating cycles.

This project explores those principles using a simplified inductive
load at a scale suitable for undergraduate development.

It is an independent educational project, not affiliated with CERN.

## Objectives

- Develop and verify an RL load model.
- Generate a feasible current reference waveform.
- Implement PI current control with voltage limits and anti-windup.
- Compare PI control with PI plus feedforward.
- Model an H-bridge using averaged and switching representations.
- Recover magnetic energy into a DC-link capacitor.
- Evaluate losses, digital control effects, and protection behaviour.
- Document reproducible results and design limitations.

## System concept

The planned system includes:

- A DC supply with explicitly defined reverse-power behaviour.
- A DC-link capacitor.
- An H-bridge power converter.
- An RL load representing a coil.
- Current and DC-link voltage measurements.
- A digital current controller.
- Protection and excess-energy handling.

The source connection must allow the capacitor's voltage rise during
energy recovery to be represented correctly.

## Fundamental equations

RL load:

    v = L(di/dt) + Ri

Stored magnetic energy:

    E_L = 0.5 L i²

Stored capacitor energy:

    E_C = 0.5 C V²

Current error:

    e = i_reference - i_measured

Feedforward voltage:

    v_ff = R i_reference + L(di_reference/dt)

## Development roadmap

- [ ] Verify the numerical RL model against its analytical solution.
- [x] Generate the ramp-hold-ramp-rest current reference.
- [x] Implement PI current control.
- [x] Add symmetric voltage saturation.
- [ ] Add anti-windup.
- [x] Implement feedforward with P and PI correction.
- [ ] Compare PI alone against PI plus feedforward under the same conditions.
- [ ] Develop the averaged H-bridge model.
- [ ] Develop the switching model and examine current ripple.
- [ ] Model the DC-link capacitor and energy recovery.
- [ ] Size components and introduce realistic losses.
- [ ] Include sampling, measurement errors, and control delay.
- [ ] Implement operating states and fault responses.
- [ ] Run a reproducible validation campaign.
- [ ] Prepare a technical report and demonstration.
- [ ] Evaluate the feasibility of a hardware prototype.

## Validation plan

The project will evaluate:

- Agreement between analytical and numerical RL responses.
- Maximum and RMS current tracking error.
- Current ripple during the hold interval.
- Response to voltage saturation and load parameter changes.
- Maximum DC-link capacitor voltage.
- Energy returned during ramp-down.
- Losses and overall energy balance.
- Behaviour during stopping and selected fault conditions.

Every reported result will identify its assumptions, measurement
boundary, and whether it comes from simulation or hardware.

## Tools

Requires Python 3, NumPy, and Matplotlib.

```bash
python -m pip install numpy matplotlib
python feedforward_p_control.py
python feedforward_pi_control.py
python error_resistance.py
python PI_check.py
python pi_gain_comparison.py
python pi_voltage_limits.py
```

Each script runs independently and displays its plots.

To rebuild the graphs in this README and the guide:

```bash
python scripts/generate_graphs.py
```

| Script | Purpose |
| --- | --- |
| `feedforward_p_control.py` | Feedforward plus P control with a matching 2 ohm model and coil. |
| `error_resistance.py` | P tracking with a 2 ohm model and 2.5 ohm actual coil. |
| `feedforward_pi_control.py` | PI tracking under the same mismatch, with Kp = 5 and Ki = 300. |
| `PI_check.py` | Longer-hold diagnostic with Ki = 100; changes the reference timing to inspect settling. |
| `pi_gain_comparison.py` | Compare Ki = 100 and 300 with independent initial states and the original cycle. |
| `pi_voltage_limits.py` | PI with a ±6 V applied-voltage limit; records requested voltage, applied voltage, and saturation duration. |

The normal cycle ramps to 2 A over 0–0.1 s, holds over 0.1–0.2 s,
ramps down over 0.2–0.3 s, and rests over 0.3–0.4 s.
The longer-hold diagnostic instead holds until 0.5 s, ramps down until
0.6 s, and rests until 0.7 s. All use L = 0.1 H and a 1 ms Euler step.

`RL_Response.py`, `current_reference.py`, and `pi_current_control.py`
are earlier development scripts. The feedforward scripts above are the
current tracking examples.

## Results

The scripts generate current-tracking plots. The gain comparison and
voltage-limit examples also plot voltage and print tracking measurements.

The voltage-limit example intentionally retains integral accumulation
during saturation to study windup before adding anti-windup. The ideal
RL model allows signed current; it does not yet enforce the planned
positive-current operating scope or model a converter and DC link.
Negative voltage alone does not establish recovered energy. Energy
recovery and hardware performance have not yet been evaluated.

## References

- CERN SIRIUS converter family:
  https://section-mpc.web.cern.ch/sirius

- CERN Electrical Power Converters Group:
  https://sy-dep-epc.web.cern.ch/epc-group


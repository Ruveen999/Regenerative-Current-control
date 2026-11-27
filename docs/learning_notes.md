# How the current controller works

These notes follow the order in which we built the simulation. Each step answers one question. All graphs come from the Python simulations in this repository.

## 1. What are we trying to do?

We want to control the current flowing through a coil. We tell the controller what current we want, and it chooses a voltage to try to produce that current.

The **reference current** is our target. The **actual current** is the current calculated by the coil model. Here, “actual” means simulated; we have not measured hardware.

| Time | What we want |
| --- | --- |
| 0–0.1 s | Increase current from 0 A to 2 A. |
| 0.1–0.2 s | Keep current at 2 A. |
| 0.2–0.3 s | Reduce current from 2 A to 0 A. |
| 0.3–0.4 s | Keep current at 0 A. |

## 2. Why does a coil need voltage?

Our coil model has two parts:

- **Resistance, R:** causes a voltage drop when current flows.
- **Inductance, L:** opposes changes in current.

The equation is:

$$v = Ri + L\frac{di}{dt}$$

In simple words: the applied voltage must cover the resistance drop and provide whatever is needed to change the current.

We start with R = 2 ohms and L = 0.1 H.

**During the hold:** current stays at 2 A, so its rate of change is zero. We need:

$$v = 2 \times 2 = 4\text{ V}$$

**During ramp-up:** current rises by 2 A in 0.1 s. That is 20 A per second. The inductance needs an extra:

$$L\frac{di}{dt} = 0.1 \times 20 = 2\text{ V}$$

At a target of 1 A, the resistance needs 2 V and the inductance needs 2 V. Total: 4 V. Just before reaching 2 A, the total approaches 6 V.

**During ramp-down:** the rate is −20 A per second. The inductive term becomes −2 V, so the base voltage is `2 × target current − 2`. It starts near +2 V and approaches −2 V.

A decreasing positive current does not require negative voltage throughout the whole ramp. Resistance already helps reduce current.

## 3. What is feedforward?

Feedforward means calculating the voltage we expect to need **before waiting for an error**.

```python
base_voltage = R_model * ref_current[i] + L * ramp_rate
```

It uses our model of the coil and the slope of the target current. During the hold, the slope is zero, so the base voltage is 4 V.

Think of feedforward as a prepared estimate: “For this target and this rate of change, I expect to need this much voltage.”

## 4. What does P control add?

First, we calculate the error:

```python
error = target_current - actual_current
```

Then we calculate a correction:

```python
correction_voltage = Kp * error
```

With Kp = 5, an error of 0.1 A adds 0.5 V. If current is too high, the error is negative and P reduces the voltage.

The total is:

```python
voltage = base_voltage + correction_voltage
```

![Matching model: target and simulated current overlap](figures/01_matching_model.svg)

**What to notice:** the curves overlap almost exactly. Our feedforward model and simulated coil use the same resistance and inductance. For this piecewise-linear target, the Euler calculation also follows each ramp closely.

This is an ideal starting check. It does not mean a real coil will follow perfectly.

Run: `python feedforward_p_control.py`

## 5. What if the resistance is different?

Now the controller still assumes 2 ohms, but the simulated coil has 2.5 ohms. This represents a model mismatch. It could represent a higher resistance due to heating, but this code does not simulate temperature changing over time.

At 2 A, the coil now needs:

$$v = 2.5 \times 2 = 5\text{ V}$$

Our base voltage still provides 4 V. We need another 1 V.

P can add voltage, but it needs an error to do so. If the error becomes zero, its correction becomes zero too. That is why P alone cannot maintain the extra 1 V at exactly 2 A in this case.

During a steady hold:

$$4 + 5(2-i) = 2.5i$$

Solving gives approximately **1.867 A**. The simulation reaches about that value near the end of the hold.

![P and PI current and tracking error with higher actual resistance](figures/02_resistance_mismatch.svg)

**What to notice:** the P curve stays below the target. PI gets much closer. The lower graph shows the difference more clearly. An error of 100 mA means the target is 0.1 A above the current.

Run: `python error_resistance.py`

## 6. Why add the integral term?

The integral term remembers error over time:

```python
integral_error += error * dt
integral_voltage = Ki * integral_error
```

If current keeps falling short, the integral correction grows. Unlike P, the integral correction can remain after the present error reaches zero.

That is how PI can keep supplying the extra voltage needed by the higher resistance.

At a settled 2 A hold in this example:

- Base voltage supplies 4 V.
- P correction approaches 0 V because the error approaches zero.
- Integral correction approaches 1 V.
- Total voltage approaches 5 V.

This describes the settled condition. During ramps and short holds, the corrections are still changing.

Run: `python feedforward_pi_control.py`

## 7. Why compare integral gains?

Ki controls how strongly the remembered error affects voltage. We compare 100 and 300 while keeping Kp = 5 and the same target timing.

![Comparison of Ki 100 and 300 for current and voltage](figures/03_gain_comparison.svg)

**What to notice:** Ki = 300 reduces tracking error faster in these simulations. Its small hold overshoot means current briefly rises above 2 A. Higher Ki is not automatically better for every coil, time step, or voltage limit.

| Measurement, original 0.4 s simulation | Ki = 100 | Ki = 300 |
| --- | --- | --- |
| Current at 0.199 s | 1.97893 A | 2.00101 A |
| Target minus current at 0.199 s | +21.071 mA | −1.014 mA |
| Largest absolute error over the cycle | 75.802 mA | 34.894 mA |
| RMS error over the cycle | 47.381 mA | 22.092 mA |
| Largest hold overshoot | 0 mA | 1.605 mA |
| Highest commanded voltage | 6.721 V | 6.868 V |

**RMS error** is one number describing the overall size of error across the sampled cycle. Smaller means closer tracking overall. It does not tell us everything about short peaks or overshoot.

Run: `python pi_gain_comparison.py`

## 8. Why did we try a longer hold?

With Ki = 100, we extended the hold until 0.5 s to see whether the current would eventually settle close to 2 A.

![Longer-hold diagnostic and tracking error](figures/04_longer_hold.svg)

**What to notice:** at 0.499 s, current is about 1.99987 A. This shows that the slower controller has time to settle when the hold is longer.

It does not solve the original timing requirement. If our application requires the short cycle, we must improve performance within that cycle. We cannot simply extend its timing to make the result look better.

Run: `python PI_check.py`

## 9. What happens when voltage is limited?

So far, the simulated driver could apply any requested voltage. Now we limit it to −6 V through +6 V.

```python
voltage = np.clip(requested_voltage, -6.0, 6.0)
```

If the controller requests 7.3 V, the driver applies only 6 V. This is called **saturation**: the output has reached its limit.

With the actual resistance of 2.5 ohms, following the ramp near 2 A requires nearly 7 V: about 5 V for resistance and 2 V to keep increasing current. A 6 V limit cannot fully support that part of the target ramp.

![Current, requested and applied voltage, and integral correction under saturation](figures/05_voltage_limit.svg)

**What to notice:** the requested voltage rises above the limit, but applied voltage stays at 6 V. Current falls behind. The integral correction keeps growing while the error is positive.

When the hold begins, the extra voltage needed to increase current disappears. The accumulated integral correction can then push current above the target. This is the windup behavior we wanted to study.

| Measurement, Ki = 300 | No voltage limit | ±6 V limit |
| --- | --- | --- |
| Largest absolute tracking error | 34.894 mA | 103.943 mA |
| RMS tracking error | 22.092 mA | 27.052 mA |
| Largest hold overshoot | 1.605 mA | 15.479 mA |
| Highest requested voltage | 6.868 V | 7.299 V |
| Highest applied voltage | 6.868 V | 6.000 V |
| Time in saturation | 0 ms | 18 ms |

The current at the end of the limited hold happens to be closer to 2 A than in the unlimited case. That single measurement does not make it the better controller: its maximum error, RMS error, and hold overshoot are all larger.

Run: `python pi_voltage_limits.py`

## 10. What will anti-windup do?

Anti-windup will stop or reduce integral accumulation when the output is limited and the error would push it farther into that limit.

It should help the controller recover after saturation. It cannot make a 6 V driver supply 7 V. Anti-windup has not been implemented in these scripts yet.

## 11. How does the computer calculate current?

We rearrange the coil equation:

$$\frac{di}{dt} = \frac{v-Ri}{L}$$

Then we take a small step forward:

```python
rate = (voltage - R_actual * actual_current) / L
next_current = actual_current + rate * dt
```

Here, dt is 0.001 s, or 1 ms. This method is called **forward Euler**. It approximates what happens between samples. The results depend on the time step; a formal time-step convergence study remains to be done.

The arrays stop at 0.399 s for the normal cycle and 0.699 s for the longer cycle. The reported end-of-hold samples are 0.199 s and 0.499 s, immediately before the next phase.

## 12. Where does energy recovery fit?

A coil stores magnetic energy:

$$E = \frac{1}{2}Li^2$$

At 2 A and 0.1 H, that is **0.2 joules**. We eventually want to return some of this energy to a DC-link capacitor during ramp-down.

The current simulations do not yet include the H-bridge, capacitor, or source behavior. Negative voltage with positive current means power is leaving the coil terminals at that instant, but these scripts do not show where it goes or how much energy is recovered. Resistance also loses energy as heat.

The ideal model also allows small negative currents around zero. The planned positive-current operating rule is not enforced yet.

## Recreate the graphs

From the repository root:

```bash
python -m pip install numpy matplotlib
python scripts/generate_graphs.py
```

This runs the simulations without opening plot windows and saves five SVG graphs and `docs/results.json`. The gain comparison script prints its own measurements when run directly.

The measurements above are simulation results for these specific settings. We have not validated them on hardware.

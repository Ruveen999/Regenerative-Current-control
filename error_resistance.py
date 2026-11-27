import numpy as np
import matplotlib.pyplot as plt

time = np.arange(0, 0.4, 0.001)
R_model = 2
R_actual = 2.5
L = 0.1
Kp = 5

ref_current = []
for t in time:
    if t < 0.1:
        current = 20 * t
    elif t < 0.2:
        current = 2
    elif t < 0.3:
        current = 2 - 20 * (t - 0.2)
    else:
        current = 0
    ref_current.append(current)
ref_current = np.array(ref_current)

Actual_Current = np.zeros(len(time))
error = np.zeros(len(time))

for i in range(len(time) - 1):
    error[i] = ref_current[i] - Actual_Current[i]
    if time[i] < 0.1:
        ramp_rate = 20.0
        base_voltage = R_model * ref_current[i] + L * ramp_rate
    elif time[i] < 0.2:
        base_voltage = 4.0
    elif time[i] < 0.3:
        ramp_rate = -20.0
        base_voltage = R_model * ref_current[i] + L * ramp_rate
    else:
        base_voltage = 0.0

    correction_voltage = Kp * error[i]
    voltage = base_voltage + correction_voltage
    dt = time[i + 1] - time[i]
    Resistance_Voltage = R_actual * Actual_Current[i]
    Inductor_Voltage = voltage - Resistance_Voltage
    Rate = Inductor_Voltage / L
    current_change = Rate * dt
    Actual_Current[i + 1] = Actual_Current[i] + current_change

error[-1] = ref_current[-1] - Actual_Current[-1]

plt.plot(time, ref_current, "--", label="Reference current")
plt.plot(time, Actual_Current, label="Simulated coil current")
plt.xlabel("Time (s)")
plt.ylabel("Current (A)")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

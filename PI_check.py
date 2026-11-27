# Longer-hold diagnostic; this does not improve tracking for the original cycle.
import numpy as np
import matplotlib.pyplot as plt

time = np.arange(0, 0.7, 0.001)
ref_current = []

R_model = 2
R_actual = 2.5
L = 0.1
Kp = 5
Ki = 100  # Trial integral gain

for i in time:
    if i >= 0 and i <= 0.1:
        current = 20 * i  # case for ramp up
    elif i > 0.1 and i < 0.5:
        current = 2  # case for hold
    elif i >= 0.5 and i < 0.6:
        current = 2 - 20 * (i - 0.5)
    else:
        current = 0
    ref_current.append(current)

ref_current = np.array(ref_current)
Initial_Current = 0
Actual_Current = np.zeros(len(time))
Actual_Current[0] = Initial_Current
error = np.zeros(len(time))
integral_error = 0.0

for i in range(len(time) - 1):
    dt = time[i + 1] - time[i]
    error[i] = ref_current[i] - Actual_Current[i]
    integral_error += error[i] * dt

    if time[i] < 0.1:
        ramp_rate = 20.0
        base_voltage = R_model * ref_current[i] + L * ramp_rate
    elif time[i] < 0.5:
        base_voltage = 4.0
    elif time[i] < 0.6:
        ramp_rate = -20.0
        base_voltage = R_model * ref_current[i] + L * ramp_rate
    else:
        base_voltage = 0.0

    correction_voltage = Kp * error[i]
    integral_voltage = Ki * integral_error
    voltage = base_voltage + correction_voltage + integral_voltage
    Resistance_Voltage = Actual_Current[i] * R_actual
    Inductor_Voltage = voltage - Resistance_Voltage
    Rate = Inductor_Voltage / L
    current_change = Rate * dt
    Actual_Current[i + 1] = Actual_Current[i] + current_change

error[-1] = ref_current[-1] - Actual_Current[-1]
hold_index = np.where(time < 0.5)[0][-1]
print("Ki used:", Ki)
print("Measurement time:", time[hold_index], "s")
print("Current at end of hold:", Actual_Current[hold_index], "A")
print("Error at end of hold:", error[hold_index], "A")
rest_start_index = np.argmin(np.abs(time - 0.6))
print("Current at start of rest:", Actual_Current[rest_start_index], "A")

plt.plot(time, ref_current, "--", label="Reference current")
plt.plot(time, Actual_Current, label="Simulated coil current")
plt.xlabel("Time (s)")
plt.ylabel("Current (A)")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

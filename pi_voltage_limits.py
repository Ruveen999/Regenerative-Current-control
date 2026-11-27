# Saturation demonstration without anti-windup.
import numpy as np
import matplotlib.pyplot as plt

time = np.arange(0, 0.4, 0.001)
ref_current = []

R_model = 2
R_actual = 2.5
L = 0.1
Kp = 5
Ki = 300  # Trial integral gain

for i in time:
    if i >= 0 and i <= 0.1:
        current = 20 * i  # case for ramp up
    elif i > 0.1 and i < 0.2:
        current = 2  # case for hold
    elif i >= 0.2 and i < 0.3:
        current = 2 - 20 * (i - 0.2)
    else:
        current = 0
    ref_current.append(current)

ref_current = np.array(ref_current)
Initial_Current = 0
Actual_Current = np.zeros(len(time))
Actual_Current[0] = Initial_Current
error = np.zeros(len(time))
integral_error = 0.0

Voltage_Limit = 6.0
Requested_Voltage = np.zeros(len(time) - 1)
Voltage_Command = np.zeros(len(time) - 1)

for i in range(len(time) - 1):
    dt = time[i + 1] - time[i]
    error[i] = ref_current[i] - Actual_Current[i]
    integral_error += error[i] * dt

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
    integral_voltage = Ki * integral_error
    requested_voltage = base_voltage + correction_voltage + integral_voltage
    voltage = np.clip(requested_voltage, -Voltage_Limit, Voltage_Limit)
    Requested_Voltage[i] = requested_voltage
    Voltage_Command[i] = voltage
    Resistance_Voltage = Actual_Current[i] * R_actual
    Inductor_Voltage = voltage - Resistance_Voltage
    Rate = Inductor_Voltage / L
    current_change = Rate * dt
    Actual_Current[i + 1] = Actual_Current[i] + current_change

error[-1] = ref_current[-1] - Actual_Current[-1]
hold_index = np.where(time < 0.2)[0][-1]
rest_start_index = np.argmin(np.abs(time - 0.3))
hold_current = Actual_Current[(time >= 0.1) & (time < 0.2)]
hold_overshoot = max(0.0, np.max(hold_current) - 2.0)
maximum_error = np.max(np.abs(error))
rms_error = np.sqrt(np.mean(error**2))
print("Kp:", Kp, "Ki:", Ki)
print("R_model:", R_model, "R_actual:", R_actual, "L:", L)
print("Time step:", time[1] - time[0], "s")
print("Hold measurement time:", time[hold_index], "s")
print("Current at end of hold:", Actual_Current[hold_index], "A")
print("Error at end of hold:", error[hold_index], "A")
print("Current at start of rest:", Actual_Current[rest_start_index], "A")
print("Current at final simulated time:", Actual_Current[-1], "A")
print("Maximum hold overshoot:", hold_overshoot, "A")
print("Maximum tracking error:", maximum_error, "A")
print("RMS tracking error:", rms_error, "A")
saturated = np.abs(Requested_Voltage) > Voltage_Limit
saturation_time = np.sum(np.diff(time)[saturated])
print("Voltage limit:", Voltage_Limit, "V")
print("Maximum requested voltage:", np.max(Requested_Voltage), "V")
print("Minimum requested voltage:", np.min(Requested_Voltage), "V")
print("Maximum applied voltage:", np.max(Voltage_Command), "V")
print("Minimum applied voltage:", np.min(Voltage_Command), "V")
print("Total time in voltage saturation:", saturation_time, "s")

plt.figure()
plt.plot(time, ref_current, "--", label="Reference current")
plt.plot(time, Actual_Current, label="Simulated coil current")
plt.xlabel("Time (s)")
plt.ylabel("Current (A)")
plt.title(f"PI Current Control: Kp = {Kp}, Ki = {Ki}")
plt.grid(True)
plt.legend()
plt.tight_layout()

plt.figure()
plt.plot(time[:-1], Requested_Voltage, "--", label="Requested voltage")
plt.plot(time[:-1], Voltage_Command, label="Applied voltage")
plt.axhline(Voltage_Limit, color="gray", linestyle=":", label="Voltage limits")
plt.axhline(-Voltage_Limit, color="gray", linestyle=":")
plt.xlabel("Time (s)")
plt.ylabel("Voltage (V)")
plt.title("Requested and Applied Voltage")
plt.grid(True)
plt.legend()
plt.tight_layout()
plt.show()

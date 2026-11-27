import contextlib
import io
import json
import runpy
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

root = Path(__file__).resolve().parents[1]
out = root / 'docs/figures'
out.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'font.size': 11, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.titleweight': 'bold', 'figure.facecolor': 'white', 'svg.fonttype': 'none', 'savefig.bbox': 'tight'})
plt.show = lambda: None

def load(name):
    with contextlib.redirect_stdout(io.StringIO()):
        d = runpy.run_path(str(root / name))
    plt.close('all')
    return d

def finish(fig, name):
    for ax in fig.axes:
        ax.grid(True, alpha=.2)
        ax.legend(loc='best', fontsize=9)
    fig.tight_layout()
    fig.savefig(out / (name + '.svg'))
    plt.close(fig)

p = load('feedforward_p_control.py')
m = load('error_resistance.py')
pi = load('feedforward_pi_control.py')
long = load('PI_check.py')
sat = load('pi_voltage_limits.py')
fig, ax = plt.subplots(figsize=(9,4))
ax.plot(p['time'], p['ref_current'], color='#151f36', lw=3, label='Target current')
ax.plot(p['time'], p['Actual_Current'], '--', color='#007e87', lw=2, label='Simulated current')
ax.set(title='1. Matching model: current follows the target', xlabel='Time (s)', ylabel='Current (A)')
finish(fig,'01_matching_model')

fig, axes = plt.subplots(2,1,figsize=(9,6),sharex=True)
axes[0].plot(m['time'],m['ref_current'],'k--',label='Target')
axes[0].plot(m['time'],m['Actual_Current'],color='#bf5b26',label='P control')
axes[0].plot(pi['time'],pi['Actual_Current'],color='#007e87',label='PI control (Ki = 300)')
axes[0].set(title='2. Actual resistance is higher: PI reduces the error',ylabel='Current (A)')
for d,label,color in [(m,'P error','#bf5b26'),(pi,'PI error','#007e87')]:
    axes[1].plot(d['time'],1000*d['error'],label=label,color=color)
axes[1].set(xlabel='Time (s)',ylabel='Target minus current (mA)')
finish(fig,'02_resistance_mismatch')

with contextlib.redirect_stdout(io.StringIO()):
    gains = runpy.run_path(str(root/'pi_gain_comparison.py'))
fig = gains['fig']
fig.axes[0].set_title('3. Same target, two integral gains')
finish(fig,'03_gain_comparison')

fig,axes=plt.subplots(2,1,figsize=(9,6),sharex=True)
axes[0].plot(long['time'],long['ref_current'],'k--',label='Target')
axes[0].plot(long['time'],long['Actual_Current'],color='#007e87',label='PI current (Ki = 100)')
axes[0].set(title='4. Longer hold: give PI time to settle',ylabel='Current (A)')
axes[1].plot(long['time'],1000*long['error'],color='#007e87',label='Tracking error')
axes[1].set(xlabel='Time (s)',ylabel='Target minus current (mA)')
finish(fig,'04_longer_hold')

fig,axes=plt.subplots(3,1,figsize=(9,8),sharex=True)
axes[0].plot(sat['time'],sat['ref_current'],'k--',label='Target')
axes[0].plot(pi['time'],pi['Actual_Current'],color='#007e87',label='No voltage limit')
axes[0].plot(sat['time'],sat['Actual_Current'],color='#bf5b26',label='With ±6 V limit')
axes[0].set(title='5. Voltage limit: requested voltage cannot always be applied',ylabel='Current (A)')
t=sat['time'][:-1]
axes[1].plot(t,sat['Requested_Voltage'],'--',color='#151f36',label='Requested voltage')
axes[1].plot(t,sat['Voltage_Command'],color='#bf5b26',label='Applied voltage')
axes[1].axhline(6,color='gray',ls=':',label='±6 V limit')
axes[1].axhline(-6,color='gray',ls=':')
axes[1].set(ylabel='Voltage (V)')
for d,label,color in [(pi,'No voltage limit','#007e87'),(sat,'With ±6 V limit','#bf5b26')]:
    iv=d['Ki']*np.cumsum(d['error'][:-1]*np.diff(d['time']))
    axes[2].plot(t,iv,label=label,color=color)
axes[2].set(xlabel='Time (s)',ylabel='Integral correction (V)')
finish(fig,'05_voltage_limit')

metrics={}
for name,d in [('matching_P',p),('mismatch_P',m),('mismatch_PI_300',pi),('longer_hold_PI_100',long),('limited_PI_300',sat)]:
    hold_end=.5 if name.startswith('longer') else .2
    k=np.flatnonzero(d['time']<hold_end)[-1]
    mask=(d['time']>=.1)&(d['time']<hold_end)
    metrics[name]={'hold_time_s':float(d['time'][k]),'hold_current_A':float(d['Actual_Current'][k]),'hold_error_A':float(d['error'][k]),'max_error_A':float(np.max(np.abs(d['error']))),'rms_error_A':float(np.sqrt(np.mean(d['error']**2))),'hold_overshoot_A':float(max(0,np.max(d['Actual_Current'][mask])-2))}
metrics['limited_PI_300'].update(max_requested_V=float(max(sat['Requested_Voltage'])),saturation_time_s=float(sat['saturation_time']))
(root / 'docs/results.json').write_text(json.dumps(metrics, indent=2) + '\n')
print('Saved five graphs and docs/results.json')

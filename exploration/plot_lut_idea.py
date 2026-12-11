import numpy as np
import matplotlib.pyplot as plt

def quadratic(v):
    return 0.04 * v ** 2 + 5 * v + 140

def lut(v, vmin, step):
    index = np.floor((v - vmin) / step)
    return quadratic(vmin + index * step)

vmin, vmax = -96, 32
v = np.linspace(vmin, vmax - 0.01, 2000)
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, step in zip(axes, [8, 2]):
    entries = int((vmax - vmin) / step)
    ax.plot(v, quadratic(v), color="tab:red", lw=1, label="0.04v$^2$+5v+140")
    ax.plot(v, lut(v, vmin, step), color="tab:purple", lw=1.2, label=f"table, {step} mV steps ({entries} entries)")
    ax.plot(v, 0.2 * v, color="0.5", ls="--", lw=1, label="u = 0.2v (RS at rest)")
    ax.axhline(0, color="k", lw=0.5)
    ax.set_xlabel("v (mV)")
    ax.set_ylim(-40, 120)
    ax.set_xlim(vmin, vmax)
    ax.legend(loc="upper left", fontsize=8)
axes[0].set_ylabel("contribution to dv/dt")
fig.tight_layout()
fig.savefig("lut_idea.png", dpi=130)

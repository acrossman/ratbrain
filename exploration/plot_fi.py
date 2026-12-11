import numpy as np
import matplotlib.pyplot as plt

data = np.loadtxt("fi.csv", delimiter=",", skiprows=1)

def base_axes():
    fig, ax = plt.subplots(figsize=(5.5, 4))
    ax.plot(data[:, 0], data[:, 1], "o-", ms=3, color="tab:red", label="Izhikevich")
    ax.plot(data[:, 0], data[:, 2], "o-", ms=3, color="tab:blue", label="RatBrain-PWL")
    ax.set_xlabel("constant input I")
    ax.set_ylabel("spikes per second")
    ax.set_title("One neuron, no noise, no network")
    ax.grid(alpha=0.3)
    return fig, ax

def finish(fig, ax, filename):
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(filename, dpi=130)

fig, ax = base_axes()
finish(fig, ax, "fi_curve.png")

fig, ax = base_axes()
shades = ["#3b0f70", "#7b3fa0", "#b07cc6", "#dcc3e8"]
for col, (step, shade) in enumerate(zip([1, 2, 4, 8], shades)):
    ax.plot(data[:, 0], data[:, 3 + col], "-", lw=1.2, color=shade, label=f"table, {step} mV" + (" (RatBrain)" if step == 2 else ""))
finish(fig, ax, "fi_curve_lut.png")

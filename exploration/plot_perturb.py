import numpy as np
import matplotlib.pyplot as plt

models = [("izhikevich", "Izhikevich (exact)", "tab:red"),
          ("pwl", "RatBrain-PWL", "tab:blue"),
          ("lut2", "table, 2 mV", "tab:purple"),
          ("ratbrain", "RatBrain (2 mV table + 1-bit AND)", "tab:green")]
seeds = [1, 2, 3, 4, 5]

def binned(path):
    data = np.loadtxt(path, delimiter=",", skiprows=1)
    return data[:, 1].reshape(-1, 10).sum(axis=1)

fig, axes = plt.subplots(1, len(models), figsize=(4 * len(models), 3.4), sharey=True)
for ax, (model, title, color) in zip(axes, models):
    for seed in seeds:
        counts = binned(f"perturb_{model}_{seed}.csv")
        ax.plot(np.arange(len(counts)) * 10 + 5, counts, color=color, lw=0.9, alpha=0.8)
    ax.axvline(200, color="k", lw=0.6, ls="--")
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("time (ms)")
    ax.set_xlim(0, 1000)
axes[0].set_ylabel("spikes that differ per 10 ms")
fig.suptitle("One extra spike at 200 ms (dashed), five seeds each", fontsize=10)
fig.tight_layout()
fig.savefig("perturb.png", dpi=130)

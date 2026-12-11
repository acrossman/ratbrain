import csv
import numpy as np
import matplotlib.pyplot as plt
from readout_tools import trial_labels, count_spikes, score, channels, neurons

jitters = [4, 8, 16]
train = 400
sources = [("input only (no network)", None, "0.5"),
           ("Izhikevich (exact)", "izhikevich", "tab:red"),
           ("RatBrain-PWL", "pwl", "tab:blue"),
           ("table 2 mV", "lut2", "tab:purple"),
           ("RatBrain (2 mV table + 1-bit AND)", "ratbrain", "tab:green")]
periods = [("during input (0-100 ms)", 0, 5), ("after input (100-200 ms)", 5, 10)]

def load_counts(model, jitter, trials):
    if model is None:
        return count_spikes(f"task_trials_j{jitter}.csv", trials, channels, "time", "channel")
    return count_spikes(f"task_spikes_j{jitter}_{model}.csv", trials, neurons, "t", "neuron")

results = {}
with open("jitter_scores.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["jitter_ms", "source", "period", "accuracy", "alpha"])
    for jitter in jitters:
        labels = trial_labels(f"task_trials_j{jitter}.csv")
        for name, model, _ in sources:
            counts = load_counts(model, jitter, len(labels))
            for period, first, last in periods:
                acc, alpha = score(counts, labels, train, first, last)
                results[(name, period, jitter)] = acc
                out.writerow([jitter, name, period, f"{acc:.3f}", alpha])
                print(f"jitter {jitter:2d}  {name:26s} {period:26s} {acc:.3f}  (alpha {alpha})")

fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, (period, _, _) in zip(axes, periods):
    for name, _, color in sources:
        ax.plot(jitters, [results[(name, period, j)] for j in jitters], "o-", color=color, label=name)
    ax.axhline(0.25, color="k", ls="--", lw=0.8)
    ax.set_xscale("log", base=2)
    ax.set_xticks(jitters)
    ax.set_xticklabels([str(j) for j in jitters])
    ax.set_xlabel("jitter (ms)")
    ax.set_title(period, fontsize=10)
    ax.set_ylim(0, 1.05)
axes[0].set_ylabel("test accuracy (200 trials)")
axes[1].legend(fontsize=7)
fig.tight_layout()
fig.savefig("jitter_scores.png", dpi=130)

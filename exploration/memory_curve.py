import csv
import numpy as np
import matplotlib.pyplot as plt
from readout_tools import trial_labels, count_spikes, score, channels, neurons, windows, window_ms

labels = trial_labels("task_trials_j4.csv")
trials = len(labels)
train = 400
sources = [("input only (no network)", "task_trials_j4.csv", channels, "time", "channel", "0.5"),
           ("Izhikevich (exact)", "task_spikes_j4_izhikevich.csv", neurons, "t", "neuron", "tab:red"),
           ("RatBrain-PWL", "task_spikes_j4_pwl.csv", neurons, "t", "neuron", "tab:blue"),
           ("table 2 mV", "task_spikes_j4_lut2.csv", neurons, "t", "neuron", "tab:purple"),
           ("RatBrain (2 mV table + 1-bit AND)", "task_spikes_j4_ratbrain.csv", neurons, "t", "neuron", "tab:green")]

fig, ax = plt.subplots(figsize=(7, 4))
centers = np.arange(windows) * window_ms + window_ms / 2
with open("memory_curve.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["source", "window_start_ms", "accuracy"])
    for name, path, units, time_key, unit_key, color in sources:
        counts = count_spikes(path, trials, units, time_key, unit_key)
        scores = []
        for w in range(windows):
            acc, _ = score(counts, labels, train, w, w + 1)
            scores.append(acc)
            out.writerow([name, w * window_ms, f"{acc:.2f}"])
        ax.plot(centers, scores, "o-", ms=4, color=color, label=name)
        print(name, " ".join(f"{s:.2f}" for s in scores))
ax.axvspan(0, 100, color="tab:orange", alpha=0.12)
ax.axhline(0.25, color="k", ls="--", lw=0.8)
ax.set_xlabel("20 ms window the readout sees (ms from input start)")
ax.set_ylabel("test accuracy (200 trials)")
ax.set_ylim(0, 1.05)
ax.set_xlim(0, 200)
ax.legend(fontsize=7)
fig.tight_layout()
fig.savefig("memory_curve.png", dpi=130)

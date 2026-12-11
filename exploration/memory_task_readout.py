import csv
import numpy as np
import matplotlib.pyplot as plt
from readout_tools import trial_labels, count_spikes, score, channels, neurons

train = 400
first_labels = trial_labels("task_trials_seq.csv")
second_labels = trial_labels("task_second_seq.csv")
trials = len(first_labels)
sources = [("input only (no network)", None, "0.5"),
           ("Izhikevich (exact)", "izhikevich", "tab:red"),
           ("RatBrain-PWL (2025 paper)", "pwl", "tab:blue"),
           ("RatBrain", "ratbrain", "tab:green")]
questions = [("name pattern B\n(the one playing now)", second_labels),
             ("name pattern A\n(the one before)", first_labels)]

def load_counts(model):
    if model is None:
        return count_spikes("task_trials_seq.csv", trials, channels, "time", "channel")
    return count_spikes(f"task_spikes_seq_{model}.csv", trials, neurons, "t", "neuron")

results = {}
with open("memory_task_scores.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["source", "question", "accuracy", "alpha"])
    for name, model, _ in sources:
        counts = load_counts(model)
        for question, labels in questions:
            acc, alpha = score(counts, labels, train, 5, 10)
            results[(name, question)] = acc
            out.writerow([name, question.replace("\n", " "), f"{acc:.3f}", alpha])
            print(f"{name:28s} {question.replace(chr(10), ' '):40s} {acc:.3f}  (alpha {alpha})")

fig, ax = plt.subplots(figsize=(7, 4))
width = 0.2
for k, (name, _, color) in enumerate(sources):
    heights = [results[(name, q)] for q, _ in questions]
    positions = np.arange(len(questions)) + (k - 1.5) * width
    ax.bar(positions, heights, width, color=color, label=name)
    for x, h in zip(positions, heights):
        ax.text(x, h + 0.01, f"{h:.2f}", ha="center", fontsize=7)
ax.axhline(0.25, color="k", ls="--", lw=0.8)
ax.set_xticks(np.arange(len(questions)))
ax.set_xticklabels([q for q, _ in questions], fontsize=9)
ax.set_ylabel("test accuracy (200 trials)")
ax.set_ylim(0, 1.1)
ax.set_title("Readout sees only 100-200 ms, while pattern B plays", fontsize=10)
ax.legend(fontsize=7, loc="upper right")
fig.tight_layout()
fig.savefig("../docs/memory_task.png", dpi=130)

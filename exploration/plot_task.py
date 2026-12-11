import csv
import matplotlib.pyplot as plt

def read_rows(path):
    return list(csv.DictReader(open(path)))

templates = read_rows("task_templates.csv")
trials = read_rows("task_trials_j4.csv")
trial_rows = [r for r in trials if r["trial"] == "0"]
trial_class = int(trial_rows[0]["class"])

fig = plt.figure(figsize=(13, 6.5))
grid = fig.add_gridspec(2, 4, height_ratios=[1, 1.4])

for label in range(4):
    ax = fig.add_subplot(grid[0, label])
    rows = [r for r in templates if int(r["class"]) == label]
    ax.plot([float(r["time"]) for r in rows], [int(r["channel"]) for r in rows], "|", color="k", ms=5)
    ax.set_title(f"template {label}", fontsize=10)
    ax.set_xlim(0, 100)
    ax.set_ylim(-1, 40)
    ax.set_xlabel("time (ms)")
    if label == 0:
        ax.set_ylabel("input channel")

ax = fig.add_subplot(grid[1, 0])
rows = [r for r in templates if int(r["class"]) == trial_class]
ax.plot([float(r["time"]) for r in rows], [int(r["channel"]) for r in rows], "|", color="0.7", ms=7, label=f"template {trial_class}")
ax.plot([int(r["time"]) for r in trial_rows], [int(r["channel"]) for r in trial_rows], "|", color="tab:orange", ms=5, label="trial 0 (jittered)")
ax.set_xlim(0, 100)
ax.set_ylim(-1, 40)
ax.set_xlabel("time (ms)")
ax.set_ylabel("input channel")
ax.legend(fontsize=7, loc="upper right")
ax.set_title("one noisy trial", fontsize=10)

for col, (model, title) in enumerate([("izhikevich", "Izhikevich (exact)"), ("ratbrain", "RatBrain")]):
    ax = fig.add_subplot(grid[1, 1 + col])
    rows = read_rows(f"anim_{model}.csv")
    ax.plot([int(r["t"]) for r in rows], [int(r["neuron"]) for r in rows], ",k")
    ax.axvspan(0, 100, color="tab:orange", alpha=0.12)
    ax.axhline(800, color="tab:red", lw=0.8)
    ax.set_xlim(0, 200)
    ax.set_ylim(0, 1000)
    ax.set_xlabel("time from input start (ms)")
    ax.set_ylabel("neuron")
    ax.set_title(f"{title}: trial 0", fontsize=10)

fig.tight_layout()
fig.savefig("task_setup.png", dpi=130)

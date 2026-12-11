import csv
import sys
import matplotlib.pyplot as plt

patterns = ["RS", "IB", "CH", "FS", "LTS", "TC", "RZ"]

def read_traces(path):
    traces = {name: [] for name in patterns}
    for row in csv.DictReader(open(path)):
        traces[row["pattern"]].append(float(row["v"]))
    return traces

def spike_times(trace):
    return [t for t, v in enumerate(trace) if v >= 30]

reference = read_traces("build/reference.csv")
hardware = read_traces("build/hardware.csv")

fig, axes = plt.subplots(len(patterns), 1, figsize=(7, 9), sharex=True)
for ax, name in zip(axes, patterns):
    ref_spikes, hw_spikes = spike_times(reference[name]), spike_times(hardware[name])
    shift = [h - r for r, h in zip(ref_spikes, hw_spikes)]
    print(f"{name:4s} C spikes {len(ref_spikes):2d}  hardware spikes {len(hw_spikes):2d}  "
          f"time shifts (ms) {shift if len(shift) <= 12 else shift[:12]}")
    ax.plot(reference[name], color="tab:purple", lw=1.6, label="C (float)")
    ax.plot(hardware[name], color="k", lw=0.8, ls="--", label="hardware (fixed point)")
    ax.set_ylabel(name, rotation=0, ha="right", va="center")
    ax.set_yticks([])
    ax.set_ylim(-95, 35)
axes[0].legend(fontsize=7, loc="upper right")
axes[-1].set_xlabel("time (ms)")
axes[0].set_title("RatBrain neuron: C reference vs Verilator simulation", fontsize=10)
fig.tight_layout()
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "build/compare.png", dpi=130)

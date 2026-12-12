import sys
import numpy as np
import matplotlib.pyplot as plt

steps = 1000

def spike_sets(path):
    data = np.loadtxt(path, delimiter=",", skiprows=1, dtype=int, ndmin=2)
    sets = [set() for _ in range(steps)]
    for t, neuron in data:
        sets[t].add(neuron)
    return data, sets

c_data, c_sets = spike_sets("build/c_spikes.csv")
hw_data, hw_sets = spike_sets("build/hw_spikes.csv")
different = np.array([len(c_sets[t] ^ hw_sets[t]) for t in range(steps)])
first = int(np.argmax(different > 0)) if different.any() else None
print(f"C spikes {len(c_data)}, hardware spikes {len(hw_data)}")
print(f"identical steps from the start: {first if first is not None else steps}")
print(f"differing spikes in first 100 ms: {different[:100].sum()}, in last 500 ms: {different[500:].sum()}")

fig, axes = plt.subplots(1, 3, figsize=(15, 4))
for ax, data, title in [(axes[0], c_data, "C (float)"), (axes[1], hw_data, "Verilator (fixed point)")]:
    ax.plot(data[:, 0], data[:, 1], ",k")
    ax.axhline(800, color="tab:red", lw=0.6)
    ax.set_xlim(0, steps)
    ax.set_ylim(0, 1000)
    ax.set_title(f"{title}: {len(data)} spikes", fontsize=10)
    ax.set_xlabel("time (ms)")
    ax.set_ylabel("neuron")
c_counts = np.bincount(c_data[:, 0], minlength=steps).reshape(-1, 10).sum(axis=1)
hw_counts = np.bincount(hw_data[:, 0], minlength=steps).reshape(-1, 10).sum(axis=1)
centers = np.arange(0, steps, 10) + 5
axes[2].plot(centers, c_counts, color="tab:purple", lw=1.4, label="C")
axes[2].plot(centers, hw_counts, color="k", lw=0.8, ls="--", label="Verilator")
axes[2].plot(centers, different.reshape(-1, 10).sum(axis=1), color="tab:orange", lw=0.8, label="spikes that differ")
axes[2].set_xlabel("time (ms)")
axes[2].set_ylabel("spikes per 10 ms")
axes[2].legend(fontsize=8)
axes[2].set_title("Activity over time", fontsize=10)
fig.tight_layout()
fig.savefig(sys.argv[1] if len(sys.argv) > 1 else "build/network_compare.png", dpi=130)

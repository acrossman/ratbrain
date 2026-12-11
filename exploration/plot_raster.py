import sys
import numpy as np
import matplotlib.pyplot as plt

def load(path):
    return np.loadtxt(path, delimiter=",", ndmin=2)

def draw(ax, spikes, title):
    ax.plot(spikes[:, 0], spikes[:, 1], ",k")
    ax.axhline(800, color="tab:red", lw=0.8)
    ax.set_title(f"{title}  ({len(spikes)} spikes)")
    ax.set_xlim(0, 1000)
    ax.set_ylim(0, 1000)
    ax.set_xlabel("time (ms)")
    ax.set_ylabel("neuron")

pairs = sys.argv[2:]
fig, axes = plt.subplots(1, len(pairs) // 2, figsize=(6 * len(pairs) // 2, 4.5), squeeze=False)
for k in range(0, len(pairs), 2):
    draw(axes[0][k // 2], load(pairs[k]), pairs[k + 1])
fig.tight_layout()
fig.savefig(sys.argv[1], dpi=130)

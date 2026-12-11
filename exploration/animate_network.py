import csv
import sys
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, PillowWriter
from matplotlib.colors import LinearSegmentedColormap

trials_path, trial, out_path = sys.argv[1], sys.argv[2], sys.argv[3]
models = [(sys.argv[k], sys.argv[k + 1]) for k in range(4, len(sys.argv), 2)]
length_ms = 200
frame_step = 2
columns = 40
fade_ms = 4.0

def read_spikes(path):
    times, neurons = [], []
    for row in csv.DictReader(open(path)):
        if row["trial"] == trial:
            times.append(int(row["t"]))
            neurons.append(int(row["neuron"]))
    return np.array(times), np.array(neurons)

def read_input():
    times, channels = [], []
    for row in csv.DictReader(open(trials_path)):
        if row["trial"] == trial:
            times.append(int(row["time"]))
            channels.append(int(row["channel"]))
    return np.array(times), np.array(channels)

def grid_position(neuron):
    if neuron < 800:
        return neuron // columns, neuron % columns
    return 21 + (neuron - 800) // columns, (neuron - 800) % columns

excite_map = LinearSegmentedColormap.from_list("excite", ["#111111", "#ff7f0e", "#fff3c4"])
inhibit_map = LinearSegmentedColormap.from_list("inhibit", ["#111111", "#1f77b4", "#d6ecff"])
inhibitory_rows = np.zeros((26, columns), dtype=bool)
inhibitory_rows[21:, :] = True

def make_panel(ax_net, ax_raster, spikes_path, title):
    times, neurons = read_spikes(spikes_path)
    blank = np.zeros((26, columns))
    panel = {"times": times, "neurons": neurons, "last": np.full((26, columns), -1000.0)}
    panel["excite"] = ax_net.imshow(np.ma.masked_where(inhibitory_rows, blank), cmap=excite_map, vmin=0, vmax=1)
    panel["inhibit"] = ax_net.imshow(np.ma.masked_where(~inhibitory_rows, blank), cmap=inhibit_map, vmin=0, vmax=1)
    ax_net.axhline(20, color="0.4", lw=0.8)
    ax_net.set_xticks([])
    ax_net.set_yticks([9.5, 23])
    ax_net.set_yticklabels(["excitatory", "inhibitory"], fontsize=7)
    ax_net.set_ylim(25.5, -0.5)
    ax_net.set_title(title, fontsize=9)
    ax_raster.axvspan(0, 100, color="tab:orange", alpha=0.10)
    ax_raster.axhline(800, color="tab:red", lw=0.6)
    panel["dots"], = ax_raster.plot([], [], ",k")
    panel["cursor"] = ax_raster.axvline(0, color="k", lw=0.8)
    ax_raster.set_xlim(0, length_ms)
    ax_raster.set_ylim(0, 1000)
    ax_raster.set_xlabel("time from input start (ms)", fontsize=7)
    ax_raster.set_ylabel("neuron", fontsize=7)
    ax_raster.tick_params(labelsize=7)
    return panel

def update_panel(panel, t):
    for tick in range(t - frame_step + 1, t + 1):
        for neuron in panel["neurons"][panel["times"] == tick]:
            row, col = grid_position(neuron)
            panel["last"][row, col] = tick
    glow = np.exp(-(t - panel["last"]) / fade_ms)
    panel["excite"].set_data(np.ma.masked_where(inhibitory_rows, glow))
    panel["inhibit"].set_data(np.ma.masked_where(~inhibitory_rows, glow))
    shown = panel["times"] <= t
    panel["dots"].set_data(panel["times"][shown], panel["neurons"][shown])
    panel["cursor"].set_xdata([t, t])

fig = plt.figure(figsize=(4.6 * len(models), 6.2))
grid = fig.add_gridspec(3, len(models), height_ratios=[0.7, 1.4, 1.2])
ax_in = fig.add_subplot(grid[0, :])
input_times, input_channels = read_input()
ax_in.plot(input_times, input_channels, "|", color="tab:orange", ms=3)
ax_in.set_xlim(0, length_ms)
ax_in.set_ylim(-1, 40)
ax_in.set_ylabel("input\nchannel", fontsize=7)
ax_in.tick_params(labelsize=7)
in_cursor = ax_in.axvline(0, color="k", lw=0.8)
panels = [make_panel(fig.add_subplot(grid[1, k]), fig.add_subplot(grid[2, k]), path, title) for k, (path, title) in enumerate(models)]
heading = fig.suptitle("", fontsize=10)

def draw_frame(t):
    for panel in panels:
        update_panel(panel, t)
    in_cursor.set_xdata([t, t])
    heading.set_text(f"t = {t:3d} ms   ({'input on' if t < 100 else 'input off'})")

fig.tight_layout()
animation = FuncAnimation(fig, draw_frame, frames=range(frame_step - 1, length_ms, frame_step))
animation.save(out_path, writer=PillowWriter(fps=15), dpi=72)
print("saved", out_path)

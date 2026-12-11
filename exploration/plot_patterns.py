import csv
import matplotlib.pyplot as plt

codes = ["RS", "IB", "CH", "FS", "LTS", "TC", "RZ"]
models = [("izhikevich", "Izhikevich", "tab:red"),
          ("pwl_paper_b", "RatBrain-PWL, b = 1/2 (paper rules)", "tab:blue"),
          ("pwl_nearest_b", "RatBrain-PWL, b = 1/4 (nearest)", "tab:green")]

traces = {}
special = {}
for row in csv.DictReader(open("patterns.csv")):
    if row["protocol"] != "step":
        key = (row["model"], row["protocol"])
        special.setdefault(key, {"t": [], "v": [], "I": [], "spikes": 0})
        for k in ("t", "v", "I"):
            special[key][k].append(float(row[k]))
        if float(row["v"]) >= 30:
            special[key]["spikes"] += 1
        continue
    key = (row["model"], row["pattern"])
    traces.setdefault(key, {"t": [], "v": [], "I": [], "spikes": 0})
    for k in ("t", "v", "I"):
        traces[key][k].append(float(row[k]))
    if float(row["v"]) >= 30:
        traces[key]["spikes"] += 1

def draw_panel(ax, tr, color):
    ax.plot(tr["t"], tr["v"], color=color, lw=0.9)
    ax.plot(tr["t"], [-90 + i for i in tr["I"]], color="0.6", lw=0.8)
    ax.text(0.98, 0.9, f'{tr["spikes"]} spikes', transform=ax.transAxes, ha="right", va="top", fontsize=7)
    ax.set_ylim(-95, 35)
    ax.set_yticks([])

def make_figure(chosen, filename):
    fig, axes = plt.subplots(len(codes), len(chosen), figsize=(3.6 * len(chosen), 9), sharex=True, squeeze=False)
    for col, (model, title, color) in enumerate(chosen):
        axes[0][col].set_title(title, fontsize=9)
        axes[-1][col].set_xlabel("time (ms)")
        for row, code in enumerate(codes):
            draw_panel(axes[row][col], traces[(model, code)], color)
            if col == 0:
                axes[row][col].set_ylabel(code, rotation=0, ha="right", va="center")
    fig.tight_layout()
    fig.savefig(filename, dpi=130)

lut_models = [("izhikevich", "Izhikevich (exact)", "tab:red"),
              ("lut1", "table, 1 mV (128)", "tab:purple"),
              ("lut2", "RatBrain: table, 2 mV (64)", "tab:purple"),
              ("lut4", "table, 4 mV (32)", "tab:purple"),
              ("lut8", "table, 8 mV (16)", "tab:purple")]

make_figure(models[:1], "patterns_izhikevich.png")
make_figure(lut_models, "patterns_lut.png")
make_figure(models, "patterns_compare.png")

protocols = [("tc_rebound", "TC: step of -30,\nthen release"),
             ("rz_gap20", "RZ: 2 pulses,\n20 ms apart"),
             ("rz_gap40", "RZ: 2 pulses,\n40 ms apart")]

def draw_special(ax, tr, color):
    ax.plot(tr["t"], tr["v"], color=color, lw=0.9)
    ax.set_ylim(-125, 35)
    ax.set_yticks([])
    ax.text(0.98, 0.9, f'{tr["spikes"]} spikes', transform=ax.transAxes, ha="right", va="top", fontsize=7)
    side = ax.twinx()
    side.plot(tr["t"], tr["I"], color="0.6", lw=0.8)
    side.set_yticks([])
    low, high = min(tr["I"]), max(tr["I"])
    span = high - low
    side.set_ylim(low - 0.1 * span, high + 4 * span)

def make_special_figure(chosen, filename):
    fig, axes = plt.subplots(len(protocols), len(chosen), figsize=(3.6 * len(chosen), 5.5), sharex=True)
    for col, (model, title, color) in enumerate(chosen):
        axes[0][col].set_title(title, fontsize=9)
        axes[-1][col].set_xlabel("time (ms)")
        for row, (protocol, label) in enumerate(protocols):
            draw_special(axes[row][col], special[(model, protocol)], color)
            if col == 0:
                axes[row][col].set_ylabel(label, rotation=0, ha="right", va="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(filename, dpi=130)

make_special_figure(models, "patterns_special.png")
make_special_figure(lut_models, "patterns_special_lut.png")


readme_models = [("izhikevich", "Izhikevich (exact)", "tab:red"),
                 ("lut2", "RatBrain (2 mV table)", "tab:green"),
                 ("pwl_paper_b", "RatBrain-PWL (2025 paper)", "tab:blue")]
make_figure(readme_models, "../docs/firing_patterns.png")

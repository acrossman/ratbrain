import math
import numpy as np
import matplotlib.pyplot as plt

clock_hz = 100e6
cycles_per_ms = clock_hz / 1000
bram_blocks = 75
words_per_bram = 512

def words_per_row(n):
    return math.ceil(n / 64)

def cycles_per_step(n, words_per_cycle):
    return n * (math.ceil(words_per_row(n) / words_per_cycle) + 2)

def weight_brams(n):
    return math.ceil(n * words_per_row(n) / words_per_bram)

def largest(fits):
    n = 64
    while fits(n + 1):
        n += 1
    return n

sizes = np.arange(100, 4001, 20)
fig, axes = plt.subplots(1, 2, figsize=(11, 4))

axes[0].plot(sizes, [weight_brams(n) for n in sizes], color="tab:green")
axes[0].axhline(bram_blocks, color="k", ls="--", lw=0.8)
axes[0].text(150, bram_blocks + 4, "XC7S50: 75 block RAMs", fontsize=8)
memory_limit = largest(lambda n: weight_brams(n) <= bram_blocks)
axes[0].axvline(memory_limit, color="tab:green", ls=":", lw=0.8)
axes[0].text(memory_limit + 40, 20, f"about {memory_limit} neurons", fontsize=8, color="tab:green")
axes[0].plot([1000], [weight_brams(1000)], "o", color="k")
axes[0].set_xlabel("neurons (all connected, 1-bit weights)")
axes[0].set_ylabel("block RAMs for the weights")
axes[0].set_ylim(0, 200)
axes[0].set_title("Memory", fontsize=10)

for words_per_cycle, shade in [(1, "tab:purple"), (4, "#b07cc6")]:
    axes[1].plot(sizes, [cycles_per_step(n, words_per_cycle) for n in sizes], color=shade, label=f"{words_per_cycle} weight word(s) per cycle")
    limit = largest(lambda n: cycles_per_step(n, words_per_cycle) <= cycles_per_ms)
    axes[1].axvline(limit, color=shade, ls=":", lw=0.8)
    axes[1].text(limit + 40, 20000 + 30000 * (words_per_cycle == 4), f"about {limit}", fontsize=8, color=shade)
axes[1].axhline(cycles_per_ms, color="k", ls="--", lw=0.8)
axes[1].text(150, cycles_per_ms + 5000, "real time at 100 MHz (1 ms per step)", fontsize=8)
axes[1].plot([1000], [18000], "o", color="k")
axes[1].text(1050, 8000, "measured: 18,000", fontsize=8)
axes[1].set_xlabel("neurons")
axes[1].set_ylabel("clock cycles per 1 ms step")
axes[1].set_ylim(0, 250000)
axes[1].legend(fontsize=8, loc="upper left")
axes[1].set_title("Time", fontsize=10)

fig.tight_layout()
fig.savefig("../exploration/scaling.png", dpi=130)
for n in [500, 1000, 1500, 2000, 3000]:
    print(f"N={n:5d}: weight words {n * words_per_row(n):7d}, block RAMs {weight_brams(n):4d}, cycles/step {cycles_per_step(n, 1):7d} (1 word/cycle), {cycles_per_step(n, 4):7d} (4 words/cycle)")
print("memory limit", memory_limit, " time limit (1 word)", largest(lambda n: cycles_per_step(n, 1) <= cycles_per_ms), " (4 words)", largest(lambda n: cycles_per_step(n, 4) <= cycles_per_ms))

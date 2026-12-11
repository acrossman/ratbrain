import numpy as np
import matplotlib.pyplot as plt

def shifted_quadratic(v):
    return 0.04 * (v - 65) ** 2 + 5 * (v - 65) + 157

def pwl(v):
    out = np.zeros_like(v)
    low = (v >= 0) & (v < 20)
    high = (v >= 20) & (v <= 95)
    out[low] = v[low]
    out[high] = 2 * v[high] - 20
    return out

v = np.linspace(0, 100, 501)
fig, ax = plt.subplots(figsize=(5, 4))
ax.plot(v, shifted_quadratic(v), color="tab:red", label="0.04(v-65)$^2$+5(v-65)+157")
ax.plot(v, pwl(v), color="tab:blue", label="A(v), RatBrain-PWL")
ax.axvline(95, color="k", lw=0.8, ls="--")
ax.text(93, 300, "threshold v = 95", ha="right")
ax.set_xlabel("v (shifted)")
ax.set_ylabel("contribution to dv/dt")
ax.set_ylim(0, 360)
ax.legend(loc="upper left")
fig.tight_layout()
fig.savefig("pwl.png", dpi=130)

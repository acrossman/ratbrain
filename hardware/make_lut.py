vmin = -96
vmax = 32
step = 2
fraction_bits = 16

def curve(v):
    return 0.04 * v * v + 5 * v + 140

def to_hex(x):
    value = int(round(x * (1 << fraction_bits))) & 0xFFFFFFFF
    return f"{value:08x}"

entries = (vmax - vmin) // step
with open("lut_2mv.mem", "w") as f:
    for index in range(entries):
        middle = vmin + (index + 0.5) * step
        f.write(to_hex(curve(middle)) + "\n")
print(entries, "entries written to lut_2mv.mem")

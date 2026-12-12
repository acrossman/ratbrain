# RatBrain network in Vivado

This folder holds everything Vivado needs to build the 1000-neuron RatBrain network for the Urbana board's Spartan-7 chip (XC7S50, package CSGA324, speed grade -1).
It is made by `../make_vivado_folder.sh`, which also zips it to `../build/ratbrain_vivado.zip`.

## Measure size and clock speed

```
vivado -mode batch -source build.tcl
```

This synthesises, places and routes the network on its own, without connecting it to any pins ("out of context").
It takes a few minutes and writes:

| File | What it shows |
|---|---|
| `reports/summary.txt` | The fastest clock the design can run at |
| `reports/utilization.txt` | LUTs, flip-flops, block RAMs and DSPs used |
| `reports/utilization_by_module.txt` | The same, split by module |
| `reports/timing.txt` | The ten slowest paths between registers |

The clock target is 10 ns (100 MHz), set in `constraints.xdc`.
A negative slack means the design misses 100 MHz; the summary turns it into the clock speed it does reach.
Running 1000 neurons in real time needs 18 MHz (18,000 cycles per 1 ms step).

## Simulate (optional)

```
vivado -mode batch -source sim.tcl
```

This runs the testbench in Vivado's simulator for 100 ms (set by `steps` in `sim.tcl`) and copies the spikes to `hw_spikes.csv`.
The background noise comes from `noise.mem`, the same noise the C program used, so the spikes can be checked against `c_spikes.csv`.
Copy `hw_spikes.csv` to `hardware/build/` and run `python3 compare_network.py` there to compare.
In Verilator, the hardware and C spikes are identical for the first 29 ms.

## Files

| File | What it is |
|---|---|
| `ratbrain_network.sv` | The network: one shared neuron update, used for each neuron in turn |
| `ratbrain_update.sv` | The neuron update with the 2 mV lookup table |
| `ratbrain_network_tb.sv` | Testbench that feeds in the noise and logs spikes |
| `lut_2mv.mem` | The 64-entry lookup table |
| `weights.mem`, `exc_mask.mem` | 1-bit weights, and which senders are excitatory |
| `a.mem` … `d.mem`, `u0.mem` | Each neuron's parameters and starting u |
| `noise.mem` | Background noise for 1000 ms (simulation only) |
| `c_spikes.csv` | The C program's spikes for the same network |

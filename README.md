# RatBrain

RatBrain is a spiking neuron model built to be cheap on an FPGA while keeping the behaviour of the Izhikevich neuron [1].
This repository holds the C simulation, the hardware (SystemVerilog) version of the neuron, and the experiments that compare the two.

## What RatBrain is, and why spiking networks belong in hardware

A **spiking neural network (SNN)** is a network of model neurons that talk to each other with short all-or-nothing pulses called **spikes**, the way real neurons do.
A neuron only does work when spikes arrive, so a network spends little energy when little is happening.
That makes SNNs a good fit for small, low-power devices that sit next to a sensor and have to react in real time, rather than for large servers [8].

The **Izhikevich model** [1] describes a neuron with two numbers: its voltage *v* and a slower recovery variable *u*.
Four parameters (*a, b, c, d*) let the same two equations produce the main firing styles seen in the cortex: regular spiking, bursting, chattering, fast spiking and others [1, 2].
Its one expensive part is the curved term 0.04*v*² + 5*v* + 140, which needs a multiplier every time step for every neuron.

**RatBrain** replaces that curve with a small **lookup table**: 64 stored values, one for every 2 mV of voltage between −96 and +32 mV.
Reading the table needs no multiplier, and the table keeps the curve's dip, which is what gives the neuron a resting voltage and a separate firing threshold.
The connections between neurons use **1-bit weights**: a connection is either off or on at full strength, and its sign comes from whether the sending neuron is excitatory or inhibitory.
A neuron's input then becomes a bitwise AND of its connection row with the list of neurons that just fired, followed by a count of the ones.

An earlier version, published in 2025 [3] and now called **RatBrain-PWL**, replaced the curve with two straight lines (a piecewise-linear function).
Those lines never dip below zero, so a RatBrain-PWL neuron has no resting voltage: it fires for any positive input and, in a network, all neurons fire together in lockstep.
The current RatBrain fixes that.

![Izhikevich and RatBrain networks receiving the same input](docs/izhikevich_vs_ratbrain.gif)

*1000 neurons (800 excitatory, 200 inhibitory) receiving the same 100 ms input pattern (top). Each square flashes when its neuron fires; below each grid is the running raster plot (one dot per spike). Left: exact Izhikevich. Right: RatBrain.*

## Results

All results are from the C simulation unless marked as hardware.

**Single neurons.**
Given the same step of input, RatBrain reproduces each of Izhikevich's seven firing types [1], though some spike counts differ (for example chattering gives 14 spikes instead of 10).
One behaviour needs a finer table: the resonator's preference for pulses at the right spacing [2] survives with a 1 mV table but not with 2 mV.
RatBrain-PWL loses several of them: intrinsic bursting turns into chattering, and the resonator and thalamo-cortical neurons lose the behaviours that define them.

![Seven firing patterns in three models](docs/firing_patterns.png)

**Networks.**
In the 1000-neuron network of [1], RatBrain with 1-bit weights gives the same picture as exact Izhikevich: scattered firing with brief group volleys, and one extra spike spreads through the network in the same way in both.
RatBrain-PWL fires about 13 times as many spikes, almost all in lockstep.

**A task that needs memory.**
Following the reservoir approach [4, 5], the network is left untrained and only a simple linear readout is trained on its spike counts.
Each trial plays one of four noisy spike patterns (pattern A) for 100 ms, then another (pattern B).
The readout sees only the second 100 ms and must name pattern A, which is no longer in the input.

![Memory task scores](docs/memory_task.png)

| Readout trained on | Name B (playing now) | Name A (the one before) |
|---|---|---|
| Input spikes only | 100% | 24.5% (chance) |
| Izhikevich | 100% | 67% |
| RatBrain | 99.5% | 69% |
| RatBrain-PWL | 73.5% | 65% |

The network holds a trace of the earlier pattern that the input alone cannot provide, and RatBrain does this as well as exact Izhikevich.
With 200 test trials, differences of a few points are within noise.
In a second test, where the spike times of each pattern were shifted at random by 4, 8 or 16 ms, RatBrain stayed within noise of Izhikevich (94–99% while the pattern plays), while RatBrain-PWL fell from 95% to 45%.

**Hardware.**
The RatBrain neuron in SystemVerilog (32-bit fixed point) gives the same spikes as the C version for all seven firing types in Verilator simulation: 91 of 91 spikes match in count, and all but one fall in the same millisecond.

![Hardware simulation against the C model](docs/hardware_vs_c.png)

Synthesised with Yosys for the Spartan-7 family (the chip on the Urbana board this project targets):

| One neuron | DSP multiplier blocks | LUTs | Flip-flops |
|---|---|---|---|
| Exact Izhikevich | 20 | 583 | 65 |
| RatBrain | 4 | 434 | 65 |

The remaining four multipliers come from the *a* and *b* parameters and are a target for the next step.
Other next steps: a network built from one shared neuron circuit, shorter fixed-point numbers, and, for networks whose connections never change, generating the 1-bit weights on the fly instead of storing them [7].

## Methodology

- **Network.** Izhikevich's 1000-neuron network [1]: 800 excitatory and 200 inhibitory neurons, all connected, random weights (0 to 0.5 excitatory, 0 to −1 inhibitory), random background input every millisecond, 1 ms time steps with the voltage updated in two half-steps.
- **Lookup table.** The curve 0.04*v*² + 5*v* + 140 is sampled at the middle of each 2 mV step from −96 to +32 mV (64 entries); voltages outside the range use the end entries. Steps of 1, 2, 4 and 8 mV were compared; 2 mV kept the seven firing types under a step input, the rebound burst and the network's behaviour, while resonance needed 1 mV, and coarser tables began to blur bursting. A lookup table for this curve has also been used on an FPGA in [6].
- **1-bit weights.** Each weight is rounded to 0 or its largest value, which keeps the average weight unchanged. 8-, 4-, 2- and 1-bit weights were compared, and the network's activity barely changed (spike counts within 3%). 1000 × 1000 1-bit weights take 1 Mbit, about a third of the Spartan-7 XC7S50's block memory.
- **Firing patterns.** The seven parameter sets of [1], each given a step of input of 10 for 200 ms, plus a negative step (rebound burst) and paired pulses (resonance) [2].
- **Readout tasks.** Four templates of 80 spikes over 40 input channels and 100 ms, each input channel feeding a random 10% of excitatory neurons. Spike counts in 20 ms windows feed a ridge-regression readout whose regularisation is chosen by 5-fold cross-validation on the training trials; 400 trials train it and 200 test it. The same readout on the input spikes alone is the baseline.
- **Hardware check.** A C program runs the same seven neurons as the SystemVerilog testbench, and the spike times are compared; Yosys `synth_xilinx -family xc7` gives the resource counts.

## How to run this yourself

You need `gcc`, Python 3 with `numpy` and `matplotlib`, and for the hardware part `verilator` (5.x) and `yosys`.

**The original terminal demo** (a scrolling raster of 100 neurons):

```bash
gcc main.c ratbrain.c -lm -o rat
./rat
```

**Simulation experiments** (run inside `exploration/`; outputs stay out of git):

```bash
cd exploration
mkdir -p bin
gcc -O2 patterns.c ../ratbrain.c -lm -o bin/patterns && bin/patterns > patterns.csv && python3 plot_patterns.py
gcc -O2 task_run.c ../ratbrain.c -lm -o bin/task_run
python3 make_task.py 4 150 _seq sequence
for m in izhikevich pwl ratbrain; do bin/task_run $m 10 0 600 task_trials_seq.csv > task_spikes_seq_$m.csv; done
python3 memory_task_readout.py
```

The memory task takes a few minutes per model.
Other scripts in `exploration/` make the remaining figures (firing rate against input, rasters, weight sizes, the extra-spike test, the jitter sweep and the animations).

**Hardware** (simulates the neuron in Verilator, compares it with C and runs Yosys):

```bash
cd hardware
./run.sh
```

## Library at a glance

| Function | What it builds |
|---|---|
| `create_brain(ne, ni)` | Exact Izhikevich network |
| `create_ratbrain(ne, ni)` | RatBrain: 2 mV table, 1-bit AND-and-count weights |
| `create_pwl_brain(ne, ni)` | RatBrain-PWL, the 2025 version [3] |
| `create_lut_brain(ne, ni, step)` | Izhikevich with a lookup table of any step size |
| `run_sim(brain, ms)` | Runs the network and records every spike |

## References

[1] E. M. Izhikevich, "Simple model of spiking neurons," *IEEE Transactions on Neural Networks*, 14(6):1569–1572, 2003. doi:10.1109/TNN.2003.820440

[2] E. M. Izhikevich, "Which model to use for cortical spiking neurons?," *IEEE Transactions on Neural Networks*, 15(5):1063–1070, 2004. doi:10.1109/TNN.2004.832719

[3] C. Crossman, "RatBrain: A modified Izhikevich neuron model with hardware prototyping in mind," in *Summer Proceedings 2025*, Teuscher Lab, Portland State University, ch. 20, pp. 371–384, 2025.

[4] W. Maass, T. Natschläger and H. Markram, "Real-time computing without stable states: A new framework for neural computation based on perturbations," *Neural Computation*, 14(11):2531–2560, 2002. doi:10.1162/089976602760407955

[5] H. Jaeger, "Short term memory in echo state networks," GMD Report 152, German National Research Center for Information Technology, 2001.

[6] A. S. Alkabaa, O. Taylan, M. T. Yilmaz, E. Nazemi and E. M. Kalmoun, "An investigation on spiking neural networks based on the Izhikevich neuronal model: Spiking processing and hardware approach," *Mathematics*, 10(4):612, 2022. doi:10.3390/math10040612

[7] J. C. Knight and T. Nowotny, "Larger GPU-accelerated brain simulations with procedural connectivity," *Nature Computational Science*, 1:136–142, 2021. doi:10.1038/s43588-020-00022-7

[8] K. Yamazaki, V.-K. Vo-Ho, D. Bulsara and N. Le, "Spiking neural networks and their applications: A review," *Brain Sciences*, 12(7):863, 2022.

The full list is in [`references.bib`](references.bib).

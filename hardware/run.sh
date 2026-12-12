#!/bin/bash
set -e
mkdir -p build
python3 make_lut.py
gcc -Wall -O2 reference.c ../ratbrain.c -lm -o build/reference
build/reference > build/reference.csv
verilator --binary --timing -Wno-fatal --top-module ratbrain_neuron_tb ratbrain_neuron_tb.sv ratbrain_neuron.sv ratbrain_update.sv -Mdir build/obj > build/verilator.log
build/obj/Vratbrain_neuron_tb | grep -v '^-' > build/hardware.csv
python3 compare.py ../docs/hardware_vs_c.png
for top in ratbrain_neuron izhikevich_exact_neuron; do
  printf "read_verilog -sv ratbrain_update.sv %s.sv\nsynth_xilinx -family xc7 -flatten -top %s\nstat\n" $top $top > build/synth_$top.ys
  yosys -q -l build/synth_$top.log build/synth_$top.ys > /dev/null
  echo "--- $top"
  sed -n '/Printing statistics/,$p' build/synth_$top.log | grep -E "DSP48E1|FDCE|FDPE|LUT[1-6] " | sort -u
done

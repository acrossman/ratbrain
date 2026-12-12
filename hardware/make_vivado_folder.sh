#!/bin/bash
set -e
cd "$(dirname "$0")"
mkdir -p build
python3 make_lut.py
gcc -Wall -O2 export_network.c ../ratbrain.c -lm -o build/export_network
build/export_network
for file in ratbrain_update.sv ratbrain_network.sv ratbrain_network_tb.sv; do
  sed 's#"build/#"#g' $file > vivado/$file
done
cp lut_2mv.mem build/a.mem build/b.mem build/c.mem build/d.mem build/u0.mem build/weights.mem build/exc_mask.mem build/noise.mem build/c_spikes.csv vivado/
rm -f build/ratbrain_vivado.zip
zip -qr build/ratbrain_vivado.zip vivado -x 'vivado/sim_proj/*' 'vivado/reports/*' 'vivado/*.jou' 'vivado/*.log'
ls -la vivado build/ratbrain_vivado.zip

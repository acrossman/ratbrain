#!/bin/bash
for j in 4 8 16; do
  for m in izhikevich pwl lut2 ratbrain; do
    echo "$j $m"
  done
done | xargs -P 8 -n 2 sh -c 'bin/task_run $1 10 0 600 task_trials_j$0.csv > task_spikes_j$0_$1.csv'

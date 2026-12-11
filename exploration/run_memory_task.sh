#!/bin/bash
for m in izhikevich pwl ratbrain; do
  echo "$m"
done | xargs -P 3 -I{} sh -c 'bin/task_run {} 10 0 600 task_trials_seq.csv > task_spikes_seq_{}.csv'

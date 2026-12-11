import csv
import sys
import numpy as np

jitter_ms = float(sys.argv[1]) if len(sys.argv) > 1 else 4
trials_per_class = int(sys.argv[2]) if len(sys.argv) > 2 else 75
suffix = sys.argv[3] if len(sys.argv) > 3 else ""
sequence = len(sys.argv) > 4 and sys.argv[4] == "sequence"

fixed = np.random.default_rng(7)
noisy = np.random.default_rng(int(1000 + 10 * jitter_ms + trials_per_class))
classes = 4
channels = 40
length_ms = 100
spikes_per_template = 80
excitatory = 800
fanout = 0.10

def make_template():
    spikes = []
    for _ in range(spikes_per_template):
        spikes.append((fixed.integers(channels), fixed.uniform(0, length_ms)))
    return spikes

def jittered(template):
    spikes = []
    for channel, time in template:
        moved = time + noisy.normal(0, jitter_ms)
        if 0 <= moved < length_ms:
            spikes.append((channel, int(moved)))
    return spikes

templates = [make_template() for _ in range(classes)]
wiring = [fixed.choice(excitatory, int(fanout * excitatory), replace=False) for _ in range(channels)]

with open("task_templates.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["class", "channel", "time"])
    for label, template in enumerate(templates):
        for channel, time in template:
            out.writerow([label, channel, f"{time:.2f}"])

with open("task_wiring.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["channel", "neuron"])
    for channel in range(channels):
        for neuron in wiring[channel]:
            out.writerow([channel, neuron])

labels = [label for label in range(classes) for _ in range(trials_per_class)]
noisy.shuffle(labels)
seconds = [noisy.integers(classes) for _ in labels]

def trial_spikes(label, second):
    spikes = jittered(templates[label])
    if sequence:
        spikes += [(channel, time + length_ms) for channel, time in jittered(templates[second])]
    return spikes

with open(f"task_trials{suffix}.csv", "w", newline="") as f:
    out = csv.writer(f)
    out.writerow(["trial", "class", "channel", "time"])
    for trial, label in enumerate(labels):
        for channel, time in trial_spikes(label, seconds[trial]):
            out.writerow([trial, label, channel, time])

if sequence:
    with open(f"task_second{suffix}.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["trial", "class", "channel", "time"])
        for trial, second in enumerate(seconds):
            out.writerow([trial, second, 0, 0])

print(f"jitter {jitter_ms} ms: {len(labels)} trials -> task_trials{suffix}.csv")

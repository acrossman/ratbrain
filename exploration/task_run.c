#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../ratbrain.h"

#define CHANNELS 40
#define NEURONS 1000
#define SETTLE 200
#define RECORD 200
#define MAX_ROWS 200000

int wired[CHANNELS][NEURONS];
int row_trial[MAX_ROWS], row_channel[MAX_ROWS], row_time[MAX_ROWS];
int rows = 0;

brain_t* build(const char* model) {
    srand(1);
    if (strcmp(model, "pwl") == 0) return create_pwl_brain(800, 200);
    if (strcmp(model, "izhikevich") == 0) return create_brain(800, 200);
    if (strcmp(model, "ratbrain") == 0) return create_ratbrain(800, 200);
    return create_lut_brain(800, 200, 2);
}

void read_wiring(const char* path) {
    FILE* f = fopen(path, "r");
    int channel, neuron;
    fscanf(f, "%*[^\n]\n");
    while (fscanf(f, "%d,%d\n", &channel, &neuron) == 2) {
        wired[channel][neuron] = 1;
    }
    fclose(f);
}

int read_trials(const char* path) {
    FILE* f = fopen(path, "r");
    int trial, label, channel, time, last = 0;
    fscanf(f, "%*[^\n]\n");
    while (fscanf(f, "%d,%d,%d,%d\n", &trial, &label, &channel, &time) == 4) {
        row_trial[rows] = trial;
        row_channel[rows] = channel;
        row_time[rows] = time;
        rows++;
        if (trial > last) last = trial;
    }
    fclose(f);
    return last + 1;
}

void fill_input(float* external, int trial, float strength) {
    for (int k = 0; k < TIME*NEURONS; k++) external[k] = 0;
    for (int r = 0; r < rows; r++) {
        if (row_trial[r] != trial) continue;
        for (int i = 0; i < NEURONS; i++) {
            if (wired[row_channel[r]][i]) {
                external[(SETTLE + row_time[r])*NEURONS + i] += strength;
            }
        }
    }
}

int main(int argc, char **argv) {
    const char* model = argv[1];
    float strength = atof(argv[2]);
    int first = atoi(argv[3]);
    int last = atoi(argv[4]);
    read_wiring("task_wiring.csv");
    int trials = read_trials(argc > 5 ? argv[5] : "task_trials.csv");
    if (last > trials) last = trials;
    float* external = (float*)malloc(TIME*NEURONS*sizeof(float));
    printf("trial,t,neuron\n");
    for (int trial = first; trial < last; trial++) {
        brain_t* brain = build(model);
        fill_input(external, trial, strength);
        brain->external = external;
        srand(1000 + trial);
        run_sim(brain, SETTLE + RECORD);
        for (int t = SETTLE; t < SETTLE + RECORD; t++) {
            for (int i = 0; i < NEURONS; i++) {
                if (brain->rastor[t*NEURONS + i] == 1) printf("%d,%d,%d\n", trial, t - SETTLE, i);
            }
        }
        free_brain(brain);
    }
    free(external);
    return 0;
}

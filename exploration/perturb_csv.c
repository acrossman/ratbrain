#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../ratbrain.h"

brain_t* build(const char* model, int seed) {
    srand(seed);
    if (strcmp(model, "pwl") == 0) return create_pwl_brain(800, 200);
    if (strcmp(model, "izhikevich") == 0) return create_brain(800, 200);
    if (strcmp(model, "ratbrain") == 0) return create_ratbrain(800, 200);
    return create_lut_brain(800, 200, 2);
}

int main(int argc, char **argv) {
    const char* model = argv[1];
    int seed = atoi(argv[2]);
    brain_t* plain = build(model, seed);
    run_sim(plain, TIME);
    brain_t* kicked = build(model, seed);
    kicked->kick_time = 200;
    kicked->kick_neuron = 0;
    run_sim(kicked, TIME);
    printf("t,different\n");
    for (int t = 0; t < TIME; t++) {
        int different = 0;
        for (int i = 0; i < plain->total_neurons; i++) {
            int k = t*plain->total_neurons + i;
            if (plain->rastor[k] != kicked->rastor[k]) different++;
        }
        printf("%d,%d\n", t, different);
    }
    free_brain(plain);
    free_brain(kicked);
    return 0;
}

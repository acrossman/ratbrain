#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "../ratbrain.h"

brain_t* pick_brain(int argc, char **argv) {
    if (argc < 3) return create_brain(800, 200);
    if (strcmp(argv[2], "pwl") == 0) return create_pwl_brain(800, 200);
    if (strcmp(argv[2], "ratbrain") == 0) return create_ratbrain(800, 200);
    return create_lut_brain(800, 200, atof(argv[2]));
}

int main(int argc, char **argv) {
    srand(1);
    brain_t* rat = pick_brain(argc, argv);
    if (argc > 3 && strcmp(argv[3], "and") == 0) {
        quantize_weights(rat, 1);
        pack_weights(rat);
    } else if (argc > 3) {
        quantize_weights(rat, atoi(argv[3]));
    }
    run_sim(rat, TIME);
    FILE* out = fopen(argv[1], "w");
    for (int t = 0; t < TIME; t++) {
        for (int i = 0; i < rat->total_neurons; i++) {
            if (rat->rastor[t*rat->total_neurons + i] == 1) {
                fprintf(out, "%d,%d\n", t, i);
            }
        }
    }
    fclose(out);
    free_brain(rat);
    return 0;
}

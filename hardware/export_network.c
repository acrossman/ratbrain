#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include "../ratbrain.h"

#define EXCITATORY 800
#define INHIBITORY 200
#define N (EXCITATORY + INHIBITORY)

unsigned int fixed(float x) {
    long scaled = lroundf(x * 65536.0f);
    return (unsigned int)scaled;
}

void write_column(const char* path, float* values) {
    FILE* f = fopen(path, "w");
    for (int i = 0; i < N; i++) fprintf(f, "%08x\n", fixed(values[i]));
    fclose(f);
}

int main(void) {
    srand(1);
    brain_t* brain = create_ratbrain(EXCITATORY, INHIBITORY);
    float* noise = (float*)malloc(TIME*N*sizeof(float));
    for (int t = 0; t < TIME; t++) {
        for (int i = 0; i < N; i++) {
            noise[t*N + i] = (i < EXCITATORY) ? 5*randnorm() : 2*randnorm();
        }
    }

    FILE* f = fopen("build/weights.mem", "w");
    for (int i = 0; i < N; i++) {
        for (int w = 0; w < brain->words; w++) fprintf(f, "%016lx\n", brain->bits[i*brain->words + w]);
    }
    fclose(f);

    f = fopen("build/exc_mask.mem", "w");
    for (int w = 0; w < brain->words; w++) fprintf(f, "%016lx\n", brain->exc_mask[w]);
    fclose(f);

    write_column("build/a.mem", brain->a);
    write_column("build/b.mem", brain->b);
    write_column("build/c.mem", brain->c);
    write_column("build/d.mem", brain->d);
    write_column("build/u0.mem", brain->u);

    f = fopen("build/noise.mem", "w");
    for (int k = 0; k < TIME*N; k++) fprintf(f, "%08x\n", fixed(noise[k]));
    fclose(f);
    free_brain(brain);

    srand(1);
    brain = create_ratbrain(EXCITATORY, INHIBITORY);
    run_sim(brain, TIME);
    int spikes = 0;
    f = fopen("build/c_spikes.csv", "w");
    fprintf(f, "t,neuron\n");
    for (int t = 0; t < TIME; t++) {
        for (int i = 0; i < N; i++) {
            if (brain->rastor[t*N + i] == 1) { fprintf(f, "%d,%d\n", t, i); spikes++; }
        }
    }
    fclose(f);

    int connections = 0;
    for (int k = 0; k < N*brain->words; k++) connections += __builtin_popcountll(brain->bits[k]);
    printf("words per row %d, connections %d of %d, C spikes %d\n", brain->words, connections, N*N, spikes);
    free_brain(brain);
    free(noise);
    return 0;
}

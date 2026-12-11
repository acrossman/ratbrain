#!/bin/bash
mkdir -p bin/original
git -C .. show cde62b5:ratbrain.c > bin/original/ratbrain.c
git -C .. show cde62b5:ratbrain.h > bin/original/ratbrain.h
cat > bin/original/raster_original.c <<'END'
#include <stdio.h>
#include <stdlib.h>
#include "ratbrain.h"

int main(int argc, char **argv) {
    brain_t* rat = create_brain(800, 200);
    run_sim(rat, TIME);
    FILE* out = fopen(argv[1], "w");
    for (int t = 0; t < TIME; t++) {
        for (int i = 0; i < rat->total_neurons; i++) {
            if (rat->rastor[t*rat->total_neurons + i] == 1) fprintf(out, "%d,%d\n", t, i);
        }
    }
    fclose(out);
    return 0;
}
END
gcc -O2 bin/original/raster_original.c bin/original/ratbrain.c -o bin/original/raster_original
bin/original/raster_original raster_original.csv
gcc -O2 raster_csv.c ../ratbrain.c -lm -o bin/raster_csv
bin/raster_csv raster_fixed.csv
python3 plot_raster.py raster_fix.png raster_original.csv "GitHub code (before fix)" raster_fixed.csv "Spike passing + noise fixed"

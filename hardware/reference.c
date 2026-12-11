#include <stdio.h>
#include "../ratbrain.h"

typedef struct {
    const char* name;
    float a, b, c, d;
} pattern_t;

float input_at(int t) {
    if (t >= 20 && t < 220) return 10;
    return 0;
}

void run(pattern_t p, float v_trace[]) {
    float v = -65, u = p.b*v;
    for (int t = 0; t < 250; t++) {
        v_trace[t] = v;
        if (v >= THRESHOLD) { v = p.c; u += p.d; }
        v += 0.5*deltav_lut(v, u, input_at(t), RATBRAIN_LUT_STEP);
        v += 0.5*deltav_lut(v, u, input_at(t), RATBRAIN_LUT_STEP);
        u += deltau(p.a, p.b, u, v);
    }
}

int main(void) {
    pattern_t patterns[] = {
        {"RS", 0.02, 0.2, -65, 8}, {"IB", 0.02, 0.2, -55, 4}, {"CH", 0.02, 0.2, -50, 2},
        {"FS", 0.1, 0.2, -65, 2}, {"LTS", 0.02, 0.25, -65, 2}, {"TC", 0.02, 0.25, -65, 0.05},
        {"RZ", 0.1, 0.26, -65, 2},
    };
    float trace[250];
    printf("pattern,t,v\n");
    for (int k = 0; k < 7; k++) {
        run(patterns[k], trace);
        for (int t = 0; t < 250; t++) printf("%s,%d,%.4f\n", patterns[k].name, t, trace[t]);
    }
    return 0;
}

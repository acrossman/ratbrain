#include <stdio.h>
#include "../ratbrain.h"

int count_izhikevich(float I) {
    float v = V, u = B*V;
    int spikes = 0;
    for (int t = 0; t < TIME; t++) {
        if (v >= THRESHOLD) { v = C; u += D; spikes++; }
        v += 0.5*deltav(v, u, I);
        v += 0.5*deltav(v, u, I);
        u += deltau(A, B, u, v);
    }
    return spikes;
}

int count_lut(float I, float step) {
    float v = V, u = B*V;
    int spikes = 0;
    for (int t = 0; t < TIME; t++) {
        if (v >= THRESHOLD) { v = C; u += D; spikes++; }
        v += 0.5*deltav_lut(v, u, I, step);
        v += 0.5*deltav_lut(v, u, I, step);
        u += deltau(A, B, u, v);
    }
    return spikes;
}

int count_pwl(float I) {
    float v = PWL_C, u = PWL_B*PWL_C;
    int spikes = 0;
    for (int t = 0; t < TIME; t++) {
        if (v >= PWL_THRESHOLD) { v = PWL_C; u += PWL_D; spikes++; }
        v += 0.5*deltav_pwl(v, u, I);
        v += 0.5*deltav_pwl(v, u, I);
        u += deltau(PWL_A, PWL_B, u, v);
    }
    return spikes;
}

int main(void) {
    printf("I,izhikevich,pwl,lut1,lut2,lut4,lut8\n");
    for (int k = 0; k <= 60; k++) {
        float I = k*0.25;
        printf("%.2f,%d,%d,%d,%d,%d,%d\n", I, count_izhikevich(I), count_pwl(I), count_lut(I, 1), count_lut(I, 2), count_lut(I, 4), count_lut(I, 8));
    }
    return 0;
}

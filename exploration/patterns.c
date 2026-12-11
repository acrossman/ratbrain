#include <stdio.h>
#include "../ratbrain.h"

typedef struct {
    const char* name;
    float a, b, c, d;
} pattern_t;

const char* protocol_names[] = {"step", "tc_rebound", "rz_gap20", "rz_gap40"};

int in_pulse(int t, int start) {
    return t >= start && t < start + 2;
}

float input_at(int protocol, int t) {
    if (protocol == 0 && t >= 20 && t < 220) return 10;
    if (protocol == 1 && t >= 50 && t < 150) return -30;
    if (protocol == 2 && (in_pulse(t, 100) || in_pulse(t, 120))) return 1.2;
    if (protocol == 3 && (in_pulse(t, 100) || in_pulse(t, 140))) return 1.2;
    return 0;
}

float izhikevich_dv(float v, float u, float I, float step) {
    if (step > 0) return deltav_lut(v, u, I, step);
    return deltav(v, u, I);
}

void run_izhikevich(const char* model, pattern_t p, int protocol, float step) {
    float v = -65, u = p.b*v;
    for (int t = -200; t < 250; t++) {
        float I = (t < 0) ? 0 : input_at(protocol, t);
        float shown = v;
        if (v >= THRESHOLD) { shown = THRESHOLD; v = p.c; u += p.d; }
        if (t >= 0) printf("%s,%s,%s,%d,%.3f,%.2f\n", protocol_names[protocol], model, p.name, t, shown, I);
        v += 0.5*izhikevich_dv(v, u, I, step);
        v += 0.5*izhikevich_dv(v, u, I, step);
        u += deltau(p.a, p.b, u, v);
    }
}

void run_pwl(const char* model, pattern_t p, int protocol) {
    float v = 0, u = p.b*v;
    for (int t = -200; t < 250; t++) {
        float I = (t < 0) ? 0 : input_at(protocol, t);
        float shown = v;
        if (v >= PWL_THRESHOLD) { shown = PWL_THRESHOLD; v = p.c; u += p.d; }
        if (t >= 0) printf("%s,%s,%s,%d,%.3f,%.2f\n", protocol_names[protocol], model, p.name, t, shown - 65, I);
        v += 0.5*deltav_pwl(v, u, I);
        v += 0.5*deltav_pwl(v, u, I);
        u += deltau(p.a, p.b, u, v);
    }
}

void run_all_models(pattern_t izh, pattern_t paper, pattern_t nearest, int protocol) {
    run_izhikevich("izhikevich", izh, protocol, 0);
    run_izhikevich("lut1", izh, protocol, 1);
    run_izhikevich("lut2", izh, protocol, 2);
    run_izhikevich("lut4", izh, protocol, 4);
    run_izhikevich("lut8", izh, protocol, 8);
    run_pwl("pwl_paper_b", paper, protocol);
    run_pwl("pwl_nearest_b", nearest, protocol);
}

int main(void) {
    pattern_t izhikevich[] = {
        {"RS", 0.02, 0.2, -65, 8},
        {"IB", 0.02, 0.2, -55, 4},
        {"CH", 0.02, 0.2, -50, 2},
        {"FS", 0.1, 0.2, -65, 2},
        {"LTS", 0.02, 0.25, -65, 2},
        {"TC", 0.02, 0.25, -65, 0.05},
        {"RZ", 0.1, 0.26, -65, 2},
    };
    pattern_t paper_rules[] = {
        {"RS", 1.0/64, 1.0/2, 0, 16},
        {"IB", 1.0/64, 1.0/2, 10, 8},
        {"CH", 1.0/64, 1.0/2, 15, 4},
        {"FS", 1.0/8, 1.0/2, 0, 4},
        {"LTS", 1.0/64, 1.0/2, 0, 4},
        {"TC", 1.0/64, 1.0/2, 0, 0.1},
        {"RZ", 1.0/8, 1.0/2, 0, 4},
    };
    pattern_t nearest_b[] = {
        {"RS", 1.0/64, 1.0/4, 0, 16},
        {"IB", 1.0/64, 1.0/4, 10, 8},
        {"CH", 1.0/64, 1.0/4, 15, 4},
        {"FS", 1.0/8, 1.0/4, 0, 4},
        {"LTS", 1.0/64, 1.0/4, 0, 4},
        {"TC", 1.0/64, 1.0/4, 0, 0.1},
        {"RZ", 1.0/8, 1.0/4, 0, 4},
    };
    printf("protocol,model,pattern,t,v,I\n");
    for (int k = 0; k < 7; k++) {
        run_all_models(izhikevich[k], paper_rules[k], nearest_b[k], 0);
    }
    run_all_models(izhikevich[5], paper_rules[5], nearest_b[5], 1);
    run_all_models(izhikevich[6], paper_rules[6], nearest_b[6], 2);
    run_all_models(izhikevich[6], paper_rules[6], nearest_b[6], 3);
    return 0;
}

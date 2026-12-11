#ifndef RATBRAIN_H
#define RATBRAIN_H

#include <stdint.h>

#define NE 80
#define NI 20
#define A 0.02
#define B 0.2
#define C -65
#define D 8
#define V -65
#define THRESHOLD 30
#define TIME 1000
#define PWL_THRESHOLD 95
#define PWL_A (1.0/64)
#define PWL_B (1.0/2)
#define PWL_C 0
#define PWL_D 16
#define W_EXC_MAX 0.5
#define W_INH_MAX 1.0
#define LUT_VMIN -96
#define RATBRAIN_LUT_STEP 2
#define LUT_VMAX 32

typedef struct {
    int ne;
    int ni;
    int total_neurons;
    int pwl;
    float lut_step;
    float Vm;
    float *r, *a, *b, *c, *d, *v, *u, *I, *S, *rastor;
    int *spike_train;
    int words;
    int kick_time, kick_neuron;
    float *external;
    uint64_t *bits, *exc_mask, *packed_spikes;
} brain_t;

/* Prototype functions */
brain_t* create_brain(int excitatory_neurons, int inhibitory_neurons);
brain_t* create_pwl_brain(int excitatory_neurons, int inhibitory_neurons);
brain_t* create_ratbrain(int excitatory_neurons, int inhibitory_neurons);
brain_t* create_lut_brain(int excitatory_neurons, int inhibitory_neurons, float step);
brain_t* run_sim(brain_t* model, int time);
void free_brain(brain_t* model);
void quantize_weights(brain_t* model, int bits);
void pack_weights(brain_t* model);
float randnorm(void);
float deltav(float v, float u, float I);
float pwl_value(float v);
float deltav_pwl(float v, float u, float I);
float lut_value(float v, float step);
float deltav_lut(float v, float u, float I, float step);
float deltau(float a, float b, float u, float v);
float resetv(float v, float c);
float resetu(float u, float d);

#endif

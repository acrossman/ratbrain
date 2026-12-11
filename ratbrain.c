/*
 * @author: Crow Crossman
 * @description: This is a basic model of the "Izhikevich Model" to be used as a basis of neuron activity in SNNs.
 *	
 * references:
 * "Simple Model of Spiking Neurons" by Eugene M. Izhikevich
 *
 * version history:
 * 1.0 (27 Jun 2025) Initial model based on referenced paper above.
 * 1.1 (28 Jun 2025) Implementation of random distribution of Ne and Ni neurons and dynamic memory allocation for larger models.
 * 1.2 (01 Jul 2025) Added CLI support to change number of neurons and time frame.
 * 1.3 (11 Jul 2025) Conversion to header file for API support.
 */

#include <stdlib.h>
#include <math.h>
#include "ratbrain.h"

#define BRAIN_VARS(X) X(r) X(a) X(b) X(c) X(d) X(v) X(u) X(I)


brain_t* create_brain(int ex, int in) {
    brain_t* new_brain = (brain_t*)malloc(sizeof(brain_t));
    new_brain->ne = ex;
    new_brain->ni = in;
    new_brain->total_neurons = ex + in;
    new_brain->pwl = 0;
    new_brain->lut_step = 0;
    new_brain->words = 0;
    new_brain->kick_time = -1;
    new_brain->external = NULL;
    new_brain->kick_neuron = 0;
    new_brain->bits = NULL;
    new_brain->exc_mask = NULL;
    new_brain->packed_spikes = NULL;
    new_brain->Vm = THRESHOLD;
    /* Memory allocation for variables in the brain. */
    #define X(var) new_brain->var = (float*)malloc((ex + in)*sizeof(float));
    BRAIN_VARS(X)
    #undef X

    /* Initiate spike train to zeroes. This is the encoded value of the input to the brain. */
    new_brain->spike_train = (int*)calloc(ex + in, sizeof(int));

    /* Memory allocation for fully connected synapse matrix as a 1D array. */
    new_brain->S = (float*)malloc(((ex + in)*(ex + in))*sizeof(float));

    new_brain->rastor = (float*)calloc((ex + in)*TIME, sizeof(float));

    for (int i = 0; i < (ex + in); i++) {
        if (i < ex) { // populate excitatory neuron values
            new_brain->r[i] = (float)rand()/RAND_MAX;
            new_brain->a[i] = A;
            new_brain->b[i] = B;
            new_brain->c[i] = C + 15*(new_brain->r[i]*new_brain->r[i]);
            new_brain->d[i] = D + (-6*(new_brain->r[i]*new_brain->r[i]));
            new_brain->v[i] = V;
            new_brain->u[i] = new_brain->b[i]*new_brain->v[i];
        } else { // populate inhibitory neuron values
            new_brain->r[i] = (float)rand()/RAND_MAX;
            new_brain->a[i] = A + 0.08*new_brain->r[i];
            new_brain->b[i] = 0.25 - 0.05*new_brain->r[i];
            new_brain->c[i] = C;
            new_brain->d[i] = 2;
            new_brain->v[i] = V;
            new_brain->u[i] = new_brain->b[i]*new_brain->v[i];
        }
    }

    for (int i = 0; i < (ex + in)*(ex + in); i++) {
        if (i % (ex + in) < ex) {
            new_brain->S[i] = (0.5)*((float)rand()/RAND_MAX);
        } else {
            new_brain->S[i] = (-1)*((float)rand()/RAND_MAX);
        }
    }

    return new_brain;
}

brain_t* create_pwl_brain(int ex, int in) {
    brain_t* rat = create_brain(ex, in);
    rat->pwl = 1;
    rat->Vm = PWL_THRESHOLD;
    for (int i = 0; i < rat->total_neurons; i++) {
        rat->a[i] = PWL_A;
        rat->b[i] = PWL_B;
        rat->c[i] = PWL_C;
        rat->d[i] = PWL_D;
        rat->v[i] = PWL_C;
        rat->u[i] = rat->b[i]*rat->v[i];
    }
    return rat;
}

brain_t* create_lut_brain(int ex, int in, float step) {
    brain_t* brain = create_brain(ex, in);
    brain->lut_step = step;
    return brain;
}

brain_t* create_ratbrain(int ex, int in) {
    brain_t* brain = create_lut_brain(ex, in, RATBRAIN_LUT_STEP);
    quantize_weights(brain, 1);
    pack_weights(brain);
    return brain;
}

float step_v(brain_t* model, int i) {
    if (model->pwl) {
        return deltav_pwl(model->v[i], model->u[i], model->I[i]);
    }
    if (model->lut_step > 0) {
        return deltav_lut(model->v[i], model->u[i], model->I[i], model->lut_step);
    }
    return deltav(model->v[i], model->u[i], model->I[i]);
}

float float_input(brain_t* model, int i) {
    float sum = 0;
    for (int j = 0; j < model->total_neurons; j++) {
        if (model->spike_train[j] == 1) {
            sum += model->S[(i*model->total_neurons)+j];
        }
    }
    return sum;
}

int count_ones(uint64_t word) {
    return __builtin_popcountll(word);
}

void pack_spikes(brain_t* model) {
    for (int w = 0; w < model->words; w++) {
        model->packed_spikes[w] = 0;
    }
    for (int j = 0; j < model->total_neurons; j++) {
        if (model->spike_train[j] == 1) {
            model->packed_spikes[j / 64] |= (uint64_t)1 << (j % 64);
        }
    }
}

float bit_input(brain_t* model, int i) {
    int excitatory = 0, inhibitory = 0;
    for (int w = 0; w < model->words; w++) {
        uint64_t hits = model->bits[i*model->words + w] & model->packed_spikes[w];
        excitatory += count_ones(hits & model->exc_mask[w]);
        inhibitory += count_ones(hits & ~model->exc_mask[w]);
    }
    return W_EXC_MAX*excitatory - W_INH_MAX*inhibitory;
}

brain_t* run_sim(brain_t* model, int time) {
    for (int t = 0; t < time; t++) {
        for (int i = 0; i < model->total_neurons; i++) {
            model->I[i] = (i < model->ne) ? 5*randnorm() : 2*randnorm();
            if (t == model->kick_time && i == model->kick_neuron) model->v[i] = model->Vm;
            if (model->external != NULL) model->I[i] += model->external[(t*model->total_neurons)+i];
            if (model->v[i] >= model->Vm) {
                model->spike_train[i] = 1;
                model->rastor[(t*model->total_neurons)+i] = 1;
                model->v[i] = model->c[i];
                model->u[i] += model->d[i];
            }
        }
        if (model->bits != NULL) pack_spikes(model);
        for (int i = 0; i < model->total_neurons; i++) {
            if (model->bits != NULL) {
                model->I[i] += bit_input(model, i);
            } else {
                model->I[i] += float_input(model, i);
            }
            model->v[i] += 0.5*step_v(model, i);
            model->v[i] += 0.5*step_v(model, i);
            model->u[i] += deltau(model->a[i], model->b[i], model->u[i], model->v[i]);
        }
        for (int i = 0; i < model->total_neurons; i++) {
            model->spike_train[i] = 0;
        }
    }

    return model;
}

void free_brain(brain_t* model) {
    #define X(var) free(model->var);
    BRAIN_VARS(X)
    #undef X
    free(model->spike_train);
    free(model->S);
    free(model->rastor);
    free(model->bits);
    free(model->exc_mask);
    free(model->packed_spikes);
    free(model);
}

/* Based on MATLAB randn() which picks a random number from a normal distribution. This is just a simple function that leverages central limit theorem. */ 
float randnorm(void) {
	float sum = 0.0;
	for (int i = 0; i < 12; i++) {
		sum = sum + (float)rand()/(float)RAND_MAX;
	}
	return sum - 6.0;
}

/* Incremental change in v returning delta v */
float deltav(float v, float u, float I) {
	v = 0.04*(v*v) + 5*v + 140 - u + I;
	return v;
};

/* Incremental change in u returning delta u */
float deltau(float a, float b, float u, float v){
	u = a*((b*v) - u);
	return u;
};

float pwl_value(float v) {
	if (v >= 0 && v < 20) return v;
	if (v >= 20 && v <= PWL_THRESHOLD) return 2*v - 20;
	return 0;
}

float deltav_pwl(float v, float u, float I) {
	return pwl_value(v) - u + I;
}

float lut_value(float v, float step) {
	int entries = (LUT_VMAX - LUT_VMIN) / step;
	int index = (int)floorf((v - LUT_VMIN) / step);
	if (index < 0) index = 0;
	if (index > entries - 1) index = entries - 1;
	float middle = LUT_VMIN + (index + 0.5) * step;
	return 0.04*(middle*middle) + 5*middle + 140;
}

float deltav_lut(float v, float u, float I, float step) {
	return lut_value(v, step) - u + I;
}

float quantize(float x, float largest, int bits) {
	int levels = (1 << bits) - 1;
	int level = (int)roundf(fabsf(x) / largest * levels);
	float size = largest * level / levels;
	return (x < 0) ? -size : size;
}

void quantize_weights(brain_t* model, int bits) {
	int n = model->total_neurons;
	for (int i = 0; i < n*n; i++) {
		float largest = (i % n < model->ne) ? W_EXC_MAX : W_INH_MAX;
		model->S[i] = quantize(model->S[i], largest, bits);
	}
}

void pack_weights(brain_t* model) {
	int n = model->total_neurons;
	model->words = (n + 63) / 64;
	model->bits = (uint64_t*)calloc(n * model->words, sizeof(uint64_t));
	model->exc_mask = (uint64_t*)calloc(model->words, sizeof(uint64_t));
	model->packed_spikes = (uint64_t*)calloc(model->words, sizeof(uint64_t));
	for (int j = 0; j < model->ne; j++) {
		model->exc_mask[j / 64] |= (uint64_t)1 << (j % 64);
	}
	for (int i = 0; i < n; i++) {
		for (int j = 0; j < n; j++) {
			if (model->S[i*n + j] != 0) {
				model->bits[i*model->words + j / 64] |= (uint64_t)1 << (j % 64);
			}
		}
	}
}

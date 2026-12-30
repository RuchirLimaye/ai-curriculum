#include <math.h>
#include <stdlib.h>

typedef struct {
    float* data;
    int shape[4];
    int strides[4];
    int ndim;
} TinyTensor;

TinyTensor* tiny_tensor_create(const int* shape, int ndim) {
    if (ndim < 1 || ndim > 4 || shape == NULL) {
        return NULL;
    }
    int total = 1;
    for (int i = 0; i < ndim; ++i) {
        if (shape[i] <= 0) {
            return NULL;
        }
        total *= shape[i];
    }

    TinyTensor* t = (TinyTensor*)malloc(sizeof(TinyTensor));
    if (t == NULL) {
        return NULL;
    }
    t->data = (float*)calloc((size_t)total, sizeof(float));
    if (t->data == NULL) {
        free(t);
        return NULL;
    }

    t->ndim = ndim;
    for (int i = 0; i < 4; ++i) {
        t->shape[i] = (i < ndim) ? shape[i] : 1;
        t->strides[i] = 0;
    }
    int stride = 1;
    for (int i = ndim - 1; i >= 0; --i) {
        t->strides[i] = stride;
        stride *= t->shape[i];
    }
    return t;
}

void tiny_tensor_free(TinyTensor* t) {
    if (t != NULL) {
        free(t->data);
        free(t);
    }
}

float tiny_dot(const float* a, const float* b, int n) {
    float acc = 0.0f;
    for (int i = 0; i < n; ++i) {
        acc += a[i] * b[i];
    }
    return acc;
}

void tiny_matmul(const float* a, const float* b, float* out, int m, int k, int n) {
    for (int i = 0; i < m; ++i) {
        for (int j = 0; j < n; ++j) {
            float acc = 0.0f;
            for (int p = 0; p < k; ++p) {
                acc += a[i * k + p] * b[p * n + j];
            }
            out[i * n + j] = acc;
        }
    }
}

void tiny_relu(float* data, int n) {
    for (int i = 0; i < n; ++i) {
        if (data[i] < 0.0f) {
            data[i] = 0.0f;
        }
    }
}

void tiny_softmax(const float* in, float* out, int n) {
    if (n <= 0) {
        return;
    }
    float max_val = in[0];
    for (int i = 1; i < n; ++i) {
        if (in[i] > max_val) {
            max_val = in[i];
        }
    }
    float sum_exp = 0.0f;
    for (int i = 0; i < n; ++i) {
        out[i] = expf(in[i] - max_val);
        sum_exp += out[i];
    }
    for (int i = 0; i < n; ++i) {
        out[i] /= sum_exp;
    }
}

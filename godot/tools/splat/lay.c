/* lay.c — the fast half of lay_paint.py: what each camera sees of a set, and a look at the painted set
 * without opening the game. Built by lay_paint.py with: cc -O3 -march=native -fopenmp -shared -fPIC */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct { float x, y, z; } V;

/* a camera is 14 floats: position, rotation by rows (camera to world), tan half width, tan half height */
static V to_cam(const float *c, const float *p) {
    float a = p[0] - c[0], b = p[1] - c[1], d = p[2] - c[2];
    V q = { a * c[3] + b * c[6] + d * c[9], a * c[4] + b * c[7] + d * c[10], -(a * c[5] + b * c[8] + d * c[11]) };
    return q;
}

/* nearest surface at every pixel: distance along the lens (1e9 = nothing) and which triangle */
void see(const float *T, int n, const float *c, int w, int h, float *Z, int *I) {
    for (int i = 0; i < w * h; i++) { Z[i] = 1e9f; I[i] = -1; }
    float fx = w / (2 * c[12]), fy = h / (2 * c[13]), near = .05f;
    int bands = 32;
    #pragma omp parallel for schedule(dynamic, 1)
    for (int b = 0; b < bands; b++) {
        int y0 = h * b / bands, y1 = h * (b + 1) / bands;
        for (int t = 0; t < n; t++) {
            V a[3], q[4]; int m = 0;
            for (int k = 0; k < 3; k++) a[k] = to_cam(c, T + 9 * (long)t + 3 * k);
            if (a[0].z < near && a[1].z < near && a[2].z < near) continue;
            for (int k = 0; k < 3; k++) {
                V p = a[k], r = a[(k + 1) % 3];
                if (p.z >= near) q[m++] = p;
                if ((p.z >= near) != (r.z >= near)) { float s = (near - p.z) / (r.z - p.z); V e = { p.x + s * (r.x - p.x), p.y + s * (r.y - p.y), near }; q[m++] = e; }
            }
            float X[4], Y[4], K[4];
            for (int k = 0; k < m; k++) { X[k] = w * .5f + q[k].x / q[k].z * fx - .5f; Y[k] = h * .5f - q[k].y / q[k].z * fy - .5f; K[k] = 1 / q[k].z; }
            for (int k = 1; k + 1 < m; k++) {
                float ax = X[0], ay = Y[0], bx = X[k], by = Y[k], cx = X[k + 1], cy = Y[k + 1];
                float lo = fminf(ay, fminf(by, cy)), hi = fmaxf(ay, fmaxf(by, cy)); if (hi < y0 || lo > y1) continue;
                float D = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay); if (fabsf(D) < 1e-9f) continue; D = 1 / D;
                int l = (int)ceilf(fmaxf(lo, y0)), u = (int)floorf(fminf(hi, y1 - 1));
                float xl = fminf(ax, fminf(bx, cx)), xh = fmaxf(ax, fmaxf(bx, cx)); if (xh < 0 || xl > w - 1) continue;
                int p0 = (int)ceilf(fmaxf(xl, 0)), p1 = (int)floorf(fminf(xh, w - 1));
                float sx = -(cy - ay) * D, ux = (by - ay) * D * 1.f;
                (void)sx; (void)ux;
                for (int y = l; y <= u; y++) for (int x = p0; x <= p1; x++) {
                    float s = ((x - ax) * (cy - ay) - (cx - ax) * (y - ay)) * D, r = ((bx - ax) * (y - ay) - (x - ax) * (by - ay)) * D;
                    if (s < -1e-5f || r < -1e-5f || s + r > 1.00001f) continue;
                    float z = 1 / (K[0] + s * (K[k] - K[0]) + r * (K[k + 1] - K[0])); long i = (long)y * w + x;
                    if (z < Z[i]) { Z[i] = z; I[i] = t; }
                }
            }
        }
    }
}

static void tap(const uint8_t *p, int w, int h, float x, float y, float *o) {
    x = fminf(fmaxf(x, 0), w - 1.001f); y = fminf(fmaxf(y, 0), h - 1.001f); int i = (int)x, j = (int)y; float a = x - i, b = y - j; const uint8_t *q = p + 3 * ((long)j * w + i), *r = q + 3 * w;
    for (int k = 0; k < 3; k++) o[k] = (q[k] * (1 - a) + q[k + 3] * a) * (1 - b) + (r[k] * (1 - a) + r[k + 3] * a) * b;
}

/* the painted set from any camera. ids: three views a triangle; mend: 3 corners x 3 views, how much lighter; fill: 3 corners x rgb,
 * or, where the first id is 254, place in the last picture (x, y in its pixels) and light. paint: views x h x w x rgb.
 * sky: a round picture (w = 2h) looked up by direction. out: rgb floats 0..255; I and Z come from see() */
void look(const float *T, const uint8_t *ids, const float *mend, const float *fill, const float *cams, const uint8_t *paint, int views, int pw, int ph,
          const uint8_t *sky, int sw, int sh, const float *c, int w, int h, const float *Z, const int *I, float *out) {
    #pragma omp parallel for schedule(dynamic, 4)
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
        long i = (long)y * w + x; float *o = out + 3 * i; float dx = ((x + .5f) / w * 2 - 1) * c[12], dy = (1 - (y + .5f) / h * 2) * c[13];
        float d[3] = { c[3] * dx + c[4] * dy - c[5], c[6] * dx + c[7] * dy - c[8], c[9] * dx + c[10] * dy - c[11] };
        if (I[i] < 0) {
            float l = sqrtf(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]), u = atan2f(d[0], -d[2]) / (2 * (float)M_PI) + .5f, v = acosf(d[1] / l) / (float)M_PI;
            if (sky) tap(sky, sw, sh, u * sw - .5f, v * sh - .5f, o); else o[0] = o[1] = o[2] = 0; continue;
        }
        const float *t = T + 9 * (long)I[i]; float P[3]; for (int k = 0; k < 3; k++) P[k] = c[k] + d[k] * Z[i];
        float e1[3], e2[3], q[3]; for (int k = 0; k < 3; k++) { e1[k] = t[3 + k] - t[k]; e2[k] = t[6 + k] - t[k]; q[k] = P[k] - t[k]; }
        float a = e1[0] * e1[0] + e1[1] * e1[1] + e1[2] * e1[2], b = e1[0] * e2[0] + e1[1] * e2[1] + e1[2] * e2[2], g = e2[0] * e2[0] + e2[1] * e2[1] + e2[2] * e2[2];
        float m = q[0] * e1[0] + q[1] * e1[1] + q[2] * e1[2], n = q[0] * e2[0] + q[1] * e2[1] + q[2] * e2[2], D = a * g - b * b; D = D > 1e-20f ? 1 / D : 0;
        float r = fminf(fmaxf((g * m - b * n) * D, 0), 1), s = fminf(fmaxf((a * n - b * m) * D, 0), 1 - r), B[3] = { 1 - r - s, r, s }; o[0] = o[1] = o[2] = 0;
        if (ids[3 * (long)I[i]] == 254) {
            const float *f = fill + 9 * (long)I[i]; float e[3]; for (int k = 0; k < 3; k++) e[k] = B[0] * f[k] + B[1] * f[3 + k] + B[2] * f[6 + k];
            tap(paint + 3L * pw * ph * (views - 1), pw, ph, e[0], e[1], o); for (int k = 0; k < 3; k++) o[k] *= e[2]; continue;
        }
        for (int j = 0; j < 3; j++) {
            int id = ids[3 * (long)I[i] + j]; float col[3];
            if (id == 255) for (int k = 0; k < 3; k++) col[k] = B[0] * fill[9 * (long)I[i] + k] + B[1] * fill[9 * (long)I[i] + 3 + k] + B[2] * fill[9 * (long)I[i] + 6 + k];
            else {
                const float *cv = cams + 14 * id; V p = to_cam(cv, P); tap(paint + 3L * pw * ph * id, pw, ph, (p.x / p.z / cv[12] + 1) * pw / 2 - .5f, (1 - p.y / p.z / cv[13]) * ph / 2 - .5f, col);
                const float *M = mend + 9 * (long)I[i]; float g = B[0] * M[j] + B[1] * M[3 + j] + B[2] * M[6 + j]; for (int k = 0; k < 3; k++) col[k] *= g;
            }
            for (int k = 0; k < 3; k++) o[k] += B[j] * fminf(fmaxf(col[k], 0), 255);
        }
    }
}

/* Ground raster (30 Nov, package D of reports/PLAYTEST_R11.md). Reads the triangles ground_tris_dump.gd wrote
 * (n x 9 float32, n x 2 int32 meta: layout row, material) and rasterizes them seen from straight above on a grid:
 * for every grid point the highest triangle over it (its height, row, material) and the second piece row whose
 * ground also lies there within DY metres of the top (two pieces' ground in the same place).
 * Measures only. Build: gcc -O2 -o ground_raster ground_raster.c -lm
 * Usage: ground_raster <tris.f32> <meta.i32> <x0> <z0> <step> <nx> <nz> <out_prefix>
 * Writes <out>_y.f32 (NaN = nothing), <out>_row.i32, <out>_mat.i32, <out>_row2.i32 (-1 = none). */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#define DY 0.30f
int main(int argc, char **argv) {
	if (argc < 9) { fprintf(stderr, "usage\n"); return 1; }
	FILE *ft = fopen(argv[1], "rb"), *fm = fopen(argv[2], "rb");
	if (!ft || !fm) { fprintf(stderr, "open\n"); return 1; }
	float x0 = atof(argv[3]), z0 = atof(argv[4]), st = atof(argv[5]);
	int nx = atoi(argv[6]), nz = atoi(argv[7]);
	size_t N = (size_t)nx * nz;
	float *Y = malloc(N * 4); int *R = malloc(N * 4), *M = malloc(N * 4), *R2 = malloc(N * 4);
	float *Y2 = malloc(N * 4);
	for (size_t i = 0; i < N; i++) { Y[i] = NAN; R[i] = -1; M[i] = -1; R2[i] = -1; Y2[i] = NAN; }
	float t[9]; int m[2]; long cnt = 0;
	while (fread(t, 4, 9, ft) == 9 && fread(m, 4, 2, fm) == 2) {
		cnt++;
		float ax = t[0], ay = t[1], az = t[2], bx = t[3], by = t[4], bz = t[5], cx = t[6], cy = t[7], cz = t[8];
		float den = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
		if (fabsf(den) < 1e-9f) continue;      /* vertical or degenerate: not a walking surface */
		float mnx = fminf(ax, fminf(bx, cx)), mxx = fmaxf(ax, fmaxf(bx, cx));
		float mnz = fminf(az, fminf(bz, cz)), mxz = fmaxf(az, fmaxf(bz, cz));
		int i0 = (int)ceilf((mnx - x0) / st), i1 = (int)floorf((mxx - x0) / st);
		int j0 = (int)ceilf((mnz - z0) / st), j1 = (int)floorf((mxz - z0) / st);
		if (i0 < 0) i0 = 0; if (j0 < 0) j0 = 0; if (i1 >= nx) i1 = nx - 1; if (j1 >= nz) j1 = nz - 1;
		for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
			float px = x0 + i * st, pz = z0 + j * st;
			float l1 = ((bz - cz) * (px - cx) + (cx - bx) * (pz - cz)) / den;
			float l2 = ((cz - az) * (px - cx) + (ax - cx) * (pz - cz)) / den;
			float l3 = 1.0f - l1 - l2;
			const float e = -1e-5f;
			if (l1 < e || l2 < e || l3 < e) continue;
			float y = l1 * ay + l2 * by + l3 * cy;
			size_t k = (size_t)j * nx + i;
			if (isnan(Y[k]) || y > Y[k]) {
				if (!isnan(Y[k]) && R[k] != m[0] && Y[k] > y - DY) { R2[k] = R[k]; Y2[k] = Y[k]; }
				else if (R2[k] >= 0 && Y2[k] < y - DY) R2[k] = -1;
				Y[k] = y; R[k] = m[0]; M[k] = m[1];
			} else if (R[k] != m[0] && y > Y[k] - DY) { R2[k] = m[0]; Y2[k] = y; }
		}
	}
	char p[1024]; FILE *o;
	sprintf(p, "%s_y.f32", argv[8]); o = fopen(p, "wb"); fwrite(Y, 4, N, o); fclose(o);
	sprintf(p, "%s_row.i32", argv[8]); o = fopen(p, "wb"); fwrite(R, 4, N, o); fclose(o);
	sprintf(p, "%s_mat.i32", argv[8]); o = fopen(p, "wb"); fwrite(M, 4, N, o); fclose(o);
	sprintf(p, "%s_row2.i32", argv[8]); o = fopen(p, "wb"); fwrite(R2, 4, N, o); fclose(o);
	printf("RASTER %ld triangles onto %d x %d\n", cnt, nx, nz);
	return 0;
}

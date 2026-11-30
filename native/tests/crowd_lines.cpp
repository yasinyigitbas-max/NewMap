// The "lines" bench (30 Nov 2026, Yasin on his S23 screenshot: "they just migrate from place to place around us, in long
// lines"): the walking crowd as the game sets it (200 people at most, density 3, the ring round the camera, people far
// off stepped less often), without the game (plain C++, a console program):
//   bash native/tests/run_crowd_lines.sh [--logic=0|1|both] [--minutes=N] [--hour=H] [--seed=S] [--pics=DIR]
// Three scenes round the city centre (the game's start, 0, -600): the player STANDS on the busiest pavement near it,
// WALKS the pavements at 1.4 m/s taking turns, or DRIVES past at 12 m/s (the camera only). Every half second it looks at
// the people the camera sees (within 50 m, inside the screen's width) and measures:
//   - FILES: walkers within 1.5 m of each other, heading the same way (within 37 degrees), both moving: the largest
//     such chain (a "line"), and how many chains of 5 or more there are;
//   - OVERLAPS: pairs closer than 0.34 m centre to centre (two bodies' shoulders are 0.42 m): at a moment, and new ones
//     a minute; split into people of one group, people turned sideways (sidling), and strangers;
//   - LINGERING: the share of people standing (a pause, a place, a kerb);
//   - STRAIGHTNESS: of everybody within 90 m who walked 20 m or more in a minute, how straight that minute's way was
//     (the straight distance over the way walked: 1 = a straight line, the migration; near 0 = round about one spot);
//   - BOTH WAYS: on each pavement with 3 or more people walking, the share going the less used way;
//   - the crowd's step: its mean and worst cost, and the ways planned a minute.
// --pics=DIR writes, for each scene and logic, a picture from straight above at 4 minutes and the last minute's trails
// (a small text file; tools/city/traffic/crowd_lines_pics.py turns them into PNGs).
// How it LOOKS is not tested here: no bodies, no drawing. The traffic's cars are not in it.
#include "../src/ped_crowd.h"
#include "../src/street_build.h"

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <string>
#include <vector>

using namespace pc;

static const float DT = 0.05f;

static bool read_file(const char *path, std::vector<uint8_t> &bytes) {
	std::FILE *f = std::fopen(path, "rb");
	if (!f) return false;
	uint8_t buf[65536]; size_t n;
	while ((n = std::fread(buf, 1, sizeof(buf), f)) > 0) bytes.insert(bytes.end(), buf, buf + n);
	std::fclose(f);
	return true;
}

// a walker of the graph for the player and the camera: along pavements, a turn at random at every corner, never back
struct Mover {
	int seg = -1, dir = 1; float u = 0.0f; uint64_t r = 0x1234567ull;
	float rnd() { r ^= r >> 12; r ^= r << 25; r ^= r >> 27; return (float)((r * 0x2545F4914F6CDD1Dull) >> 40) / 16777216.0f; }
	void step(const Crowd &c, float d, bool crossings) {
		u += d * (float)dir;
		for (int guard = 0; guard < 8; guard++) {
			const Seg &S = c.segs[seg];
			const float over = dir > 0 ? u - S.len : -u;
			if (over <= 0.0f) return;
			const int node = dir > 0 ? S.b : S.a;
			int opt[16], n = 0;
			for (int k : c.node_segs[node]) {
				const Seg &N = c.segs[k];
				if (k == seg || N.np < 2 || (N.kind == 1 && !crossings)) continue;
				if (n < 16) opt[n++] = k;
			}
			if (n == 0) { dir = -dir; u = dir > 0 ? over : S.len - over; continue; }
			const int k = opt[std::min((int)(rnd() * (float)n), n - 1)];
			const Seg &N = c.segs[k];
			seg = k; dir = N.a == node ? 1 : -1; u = dir > 0 ? over : N.len - over;
		}
	}
	void pose(const Crowd &c, float lat, float &x, float &z, float &fx, float &fz) const {
		int h = 0; float y, tx, tz;
		c.at(c.segs[seg], u, lat * (float)dir, h, x, y, z, tx, tz);
		fx = tx * (float)dir; fz = tz * (float)dir;
	}
};

struct Result {
	double snaps = 0, in_view = 0, file_max_sum = 0, files5 = 0, snaps_file8 = 0, overl_now = 0, standing = 0;
	int file_worst = 0;
	std::vector<int> file_max;
	long long new_over[3] = { 0, 0, 0 };
	double straight_sum = 0, straight_n = 0, disp_sum = 0;
	double minority_sum = 0, minority_n = 0;
	double us_sum = 0, us_worst = 0; long long ticks = 0; int plans = 0;
	int spawn_close_front = 0;
	double minutes = 0;
	double alive_sum = 0, target_sum = 0;
	double stay_n = 0, stay_kept = 0;          // people within 40 m of the camera, and of them still within 40 m 90 s later
	double queue_max_sum = 0; int queue_worst = 0;   // the longest queue at a kerb in view (people waiting within 1.1 m of each other)
	double file_on_cross = 0, file_members = 0;      // of the people in files of 4+: how many on a crossing
	double sfile_sum = 0; int sfile_worst = 0;       // files of strangers (a group walking together counts once), linked within 3 m
	int pic_worst = 0;
	Stats st;
};

static int uf_find(std::vector<int> &p, int a) { while (p[a] != a) { p[a] = p[p[a]]; a = p[a]; } return a; }

// one scene: 0 stand, 1 walk, 2 drive, 3 stand on the promenade
static std::vector<std::pair<std::string, float>> sets;   // --set=NAME=VALUE: a cfg field of the new logic for this run (gap_s, pass_dv, errand_share, through_share, roll_min, roll_max, linger_spawn, roam_min, roam_max)
static bool pics_worst = false;   // --worst: the picture at the look with the longest file (after 2 minutes), not at 4 minutes

static Result run_scene(Crowd &c, int scene, int logic, int minutes, float hour, uint64_t seed, const char *pics) {
	c.cfg = Config();
	c.cfg.max_peds = 200; c.cfg.density = 3.0f;   // (the game's: rig.gd, started by CityGame)
#ifdef CROWD_LOCAL
	c.cfg.local = logic != 0;
	for (const auto &kv : sets) {
		const std::string &k = kv.first; const float v = kv.second;
		if (k == "gap_s") c.cfg.gap_s = v; else if (k == "pass_dv") c.cfg.pass_dv = v; else if (k == "errand_share") c.cfg.errand_share = v;
		else if (k == "through_share") c.cfg.through_share = v; else if (k == "roll_min") c.cfg.roll_min = v; else if (k == "roll_max") c.cfg.roll_max = v;
		else if (k == "linger_spawn") c.cfg.linger_spawn = v; else if (k == "jobs") c.cfg.jobs = v != 0.0f; else if (k == "roam_min") c.cfg.roam_min = v; else if (k == "roam_max") c.cfg.roam_max = v;
		else { std::printf("LINES ERROR unknown --set %s\n", k.c_str()); std::exit(1); }
	}
#else
	(void)logic;
#endif
	c.cell_ok.clear(); c.cars.clear(); c.has_player = false;
	c.set_time(hour, 2, 6.5f, 19.0f); c.set_rain(0.0f);
	c.reset(seed);
	// the busiest pavement near the centre (zone 2, the longest within 120 m of 0, -600); on the promenade its longest
	int start = -1; float best = -1.0f;
	for (int k = 0; k < (int)c.segs.size(); k++) {
		const Seg &S = c.segs[k];
		if (S.np < 2 || S.kind != 0) continue;
		if (scene == 3) { if (S.zone == 3 && S.len > best) { best = S.len; start = k; } continue; }
		const float dx = S.mx - 0.0f, dz = S.mz + 600.0f;
		if (dx * dx + dz * dz > 120.0f * 120.0f) continue;
		const float score = S.len * (S.zone == 2 || S.zone == 3 ? 3.0f : 1.0f);
		if (score > best) { best = score; start = k; }
	}
	Mover m; m.seg = start; m.dir = 1; m.u = c.segs[start].len * 0.5f; m.r ^= seed * 0x9E3779B97F4A7C15ull;
	const float speed = (scene == 0 || scene == 3) ? 0.0f : (scene == 1 ? 1.4f : 12.0f);
	Result R;
	R.minutes = minutes;
	const int ticks = minutes * 60 * 20;
	// per walker id: its last minute's points, one a second
	struct Hist { int id = 0; int n = 0; float x[61], z[61]; };
	std::vector<Hist> hist(MAX_PEDS);
	std::vector<uint8_t> over_prev((size_t)MAX_PEDS * MAX_PEDS / 8 + 1, 0), over_now((size_t)MAX_PEDS * MAX_PEDS / 8 + 1, 0);
	std::vector<int> par(MAX_PEDS), comp(MAX_PEDS);
	std::vector<int> vis; vis.reserve(MAX_PEDS);
	std::vector<std::vector<int>> near_ids;   // every 10 s: the ids within 40 m of the camera
	FILE *trails = nullptr;
	static const char *const SCN[4] = { "stand", "walk", "drive", "prom" };
	double clock = 0.0;
	const int plans0 = c.st.plans;
	for (int t = 0; t < ticks; t++) {
		if (speed > 0.0f) m.step(c, speed * DT, scene == 1);
		float px, pz, fx, fz;
		m.pose(c, scene == 2 ? -2.5f : -0.45f, px, pz, fx, fz);   // (on foot near the pavement's right edge; in a car beside it, on the road)
		const float camx = px - fx * 3.0f, camz = pz - fz * 3.0f;
		c.set_view(camx, camz, fx, fz);
		if (scene != 2) c.set_player(true, px, pz, fx * speed, fz * speed); else c.set_player(false, 0, 0, 0, 0);
		const int before = c.next_id;
		c.step(DT, clock); clock += DT;
		c.events.clear();
		R.us_sum += c.st.step_us; R.us_worst = std::max(R.us_worst, c.st.step_us); R.ticks++;
		for (int i = 0; i < c.hi; i++) {   // who appeared close in front of the camera
			if (!c.alive[i] || c.id[i] < before) continue;
			const float dx = c.x[i] - camx, dz = c.z[i] - camz, dd = std::sqrt(dx * dx + dz * dz);
			if (dd < 35.0f && dx * fx + dz * fz > 0.5f * dd) R.spawn_close_front++;
		}
		if (t < 60 * 20) continue;   // (the first minute: the streets fill)
		if (t % 200 == 0) {   // every 10 s: who is near now; and of those near 90 s ago, who still is
			std::vector<int> ids;
			for (int i = 0; i < c.hi; i++) {
				if (!c.alive[i] || (c.flags[i] & F_HIDDEN)) continue;
				const float dx = c.x[i] - camx, dz = c.z[i] - camz;
				if (dx * dx + dz * dz < 40.0f * 40.0f) ids.push_back(c.id[i]);
			}
			std::sort(ids.begin(), ids.end());
			near_ids.push_back(ids);
			if (near_ids.size() > 9) {
				const std::vector<int> &old = near_ids[near_ids.size() - 10];
				for (int q : old) { R.stay_n++; if (std::binary_search(ids.begin(), ids.end(), q)) R.stay_kept++; }
			}
		}
		if (t % 20 == 0) {   // a second: the minute's points
			for (int i = 0; i < c.hi; i++) {
				Hist &H = hist[i];
				if (!c.alive[i]) { H.id = 0; H.n = 0; continue; }
				if (H.id != c.id[i]) { H.id = c.id[i]; H.n = 0; }
				if (H.n == 61) { std::memmove(H.x, H.x + 1, sizeof(float) * 60); std::memmove(H.z, H.z + 1, sizeof(float) * 60); H.n = 60; }
				H.x[H.n] = c.x[i]; H.z[H.n] = c.z[i]; H.n++;
				const float dx = c.x[i] - camx, dz = c.z[i] - camz;
				if (H.n == 61 && dx * dx + dz * dz < 90.0f * 90.0f) {
					float path = 0.0f;
					for (int q = 1; q < 61; q++) path += std::sqrt((H.x[q] - H.x[q - 1]) * (H.x[q] - H.x[q - 1]) + (H.z[q] - H.z[q - 1]) * (H.z[q] - H.z[q - 1]));
					if (path >= 20.0f) {
						const float disp = std::sqrt((H.x[60] - H.x[0]) * (H.x[60] - H.x[0]) + (H.z[60] - H.z[0]) * (H.z[60] - H.z[0]));
						R.straight_sum += disp / path; R.straight_n++; R.disp_sum += disp;
					}
				}
			}
		}
		if (t % 10 != 0) continue;
		// ---- a look, every half second, at what the camera sees
		vis.clear();
		for (int i = 0; i < c.hi; i++) {
			if (!c.alive[i] || (c.flags[i] & F_HIDDEN)) continue;
			const float dx = c.x[i] - camx, dz = c.z[i] - camz, dd = std::sqrt(dx * dx + dz * dz);
			if (dd > 50.0f || dx * fx + dz * fz < 0.5f * dd) continue;
			vis.push_back(i);
		}
		R.snaps++; R.in_view += (double)vis.size(); R.alive_sum += c.n_alive; R.target_sum += c.get_target();
		const int nv = (int)vis.size();
		for (int a = 0; a < nv; a++) par[a] = a;
		std::fill(over_now.begin(), over_now.end(), 0);
		int overl = 0, standing = 0;
		for (int a = 0; a < nv; a++) {
			const int i = vis[a];
			const bool mi = c.v[i] > 0.3f && c.mode[i] != M_STAY && c.state[i] != ST_PAUSE;
			if (!mi) standing++;
			const float hix = std::sin(c.yaw[i]), hiz = std::cos(c.yaw[i]);
			for (int b = a + 1; b < nv; b++) {
				const int j = vis[b];
				const float dx = c.x[j] - c.x[i], dz = c.z[j] - c.z[i], d2 = dx * dx + dz * dz;
				if (d2 > 1.5f * 1.5f) continue;
				if (d2 < 0.34f * 0.34f) {
					overl++;
					const int lo = std::min(c.id[i], c.id[j]) % MAX_PEDS, hi2 = std::max(c.id[i], c.id[j]) % MAX_PEDS;
					const size_t bit = (size_t)lo * MAX_PEDS + hi2;
					over_now[bit >> 3] |= (uint8_t)(1u << (bit & 7));
					if (!(over_prev[bit >> 3] & (1u << (bit & 7)))) {
						const int kind = (c.party[i] && c.party[i] == c.party[j]) ? 0 : ((c.thin[i] || c.thin[j]) ? 1 : 2);
						R.new_over[kind]++;
					}
				}
				const bool mj = c.v[j] > 0.3f && c.mode[j] != M_STAY && c.state[j] != ST_PAUSE;
				if (!mi || !mj) continue;
				const float hjx = std::sin(c.yaw[j]), hjz = std::cos(c.yaw[j]);
				if (hix * hjx + hiz * hjz < 0.8f) continue;
				const int ra = uf_find(par, a), rb = uf_find(par, b);
				if (ra != rb) par[ra] = rb;
			}
		}
		std::swap(over_prev, over_now);
		R.overl_now += overl; R.standing += nv > 0 ? (double)standing / nv : 0.0;
		std::fill(comp.begin(), comp.begin() + std::max(nv, 1), 0);
		for (int a = 0; a < nv; a++) comp[uf_find(par, a)]++;
		int fmax = 0, f5 = 0;
		for (int a = 0; a < nv; a++) { if (comp[a] > fmax) fmax = comp[a]; if (comp[a] >= 5) f5++; }
		for (int a = 0; a < nv; a++) if (comp[uf_find(par, a)] >= 4) { R.file_members++; if (c.segs[c.seg[vis[a]]].kind == 1) R.file_on_cross++; }
		{   // queues at kerbs: people waiting (ST_WAIT) within 1.1 m of each other
			for (int a = 0; a < nv; a++) par[a] = a;
			for (int a = 0; a < nv; a++) {
				const int i = vis[a];
				if (c.state[i] != ST_WAIT || c.mode[i] != M_LINE) continue;
				for (int b = a + 1; b < nv; b++) {
					const int j = vis[b];
					if (c.state[j] != ST_WAIT || c.mode[j] != M_LINE) continue;
					const float dx = c.x[j] - c.x[i], dz = c.z[j] - c.z[i];
					if (dx * dx + dz * dz < 1.1f * 1.1f) { const int ra = uf_find(par, a), rb = uf_find(par, b); if (ra != rb) par[ra] = rb; }
				}
			}
			std::fill(comp.begin(), comp.begin() + std::max(nv, 1), 0);
			int qmax = 0;
			for (int a = 0; a < nv; a++) if (c.state[vis[a]] == ST_WAIT && c.mode[vis[a]] == M_LINE) { const int r = uf_find(par, a); comp[r]++; qmax = std::max(qmax, comp[r]); }
			R.queue_max_sum += qmax; R.queue_worst = std::max(R.queue_worst, qmax);
		}
		{   // files of strangers, linked within 3 m (as a file looks from the street, in perspective): a group counts once
			for (int a = 0; a < nv; a++) par[a] = a;
			for (int a = 0; a < nv; a++) {
				const int i = vis[a];
				if (!(c.v[i] > 0.3f && c.mode[i] != M_STAY && c.state[i] != ST_PAUSE)) continue;
				const float hix = std::sin(c.yaw[i]), hiz = std::cos(c.yaw[i]);
				for (int b = a + 1; b < nv; b++) {
					const int j = vis[b];
					if (!(c.v[j] > 0.3f && c.mode[j] != M_STAY && c.state[j] != ST_PAUSE)) continue;
					const float dx = c.x[j] - c.x[i], dz = c.z[j] - c.z[i];
					if (dx * dx + dz * dz > 3.0f * 3.0f) continue;
					if (hix * std::sin(c.yaw[j]) + hiz * std::cos(c.yaw[j]) < 0.8f) continue;
					const int ra = uf_find(par, a), rb = uf_find(par, b); if (ra != rb) par[ra] = rb;
				}
			}
			std::fill(comp.begin(), comp.begin() + std::max(nv, 1), 0);
			int smax = 0;
			for (int a = 0; a < nv; a++) {
				const int i = vis[a];
				if (c.party[i] && c.leader[i] >= 0 && c.leader[i] != i) continue;   // (a group's followers: the leader counts for them)
				const int r = uf_find(par, a); comp[r]++; smax = std::max(smax, comp[r]);
			}
			R.sfile_sum += smax; R.sfile_worst = std::max(R.sfile_worst, smax);
		}
		R.file_max.push_back(fmax); R.file_max_sum += fmax; R.file_worst = std::max(R.file_worst, fmax); R.files5 += f5; if (fmax >= 8) R.snaps_file8++;
		// both ways: the pavements in view with 3 or more walking
		{
			int segs_[64], up[64], dn[64], ns = 0;
			for (int a = 0; a < nv; a++) {
				const int i = vis[a];
				if (c.mode[i] != M_LINE && c.mode[i] != M_FOLLOW) continue;
				if (c.v[i] < 0.3f || c.segs[c.seg[i]].kind != 0) continue;
				int q = 0; while (q < ns && segs_[q] != c.seg[i]) q++;
				if (q == ns) { if (ns == 64) continue; segs_[ns] = c.seg[i]; up[ns] = dn[ns] = 0; ns++; }
				(c.dir[i] > 0 ? up[q] : dn[q])++;
			}
			for (int q = 0; q < ns; q++) if (up[q] + dn[q] >= 3) { R.minority_sum += (double)std::min(up[q], dn[q]) / (up[q] + dn[q]); R.minority_n++; }
		}
		// pictures: from above at 4 minutes, and the trails of the minute before
		const bool pic_now = pics && (pics_worst ? (t >= 2 * 60 * 20 && fmax > R.pic_worst) : t == 4 * 60 * 20);
		if (pic_now) R.pic_worst = fmax;
		if (pic_now) {
			char path[512];
			std::snprintf(path, sizeof(path), "%s/%s_logic%d.txt", pics, SCN[scene], logic);
			trails = std::fopen(path, "w");
			if (trails) {
				std::fprintf(trails, "C %.2f %.2f %.3f %.3f %d %d\n", camx, camz, fx, fz, scene, logic);
				for (int k = 0; k < (int)c.segs.size(); k++) {
					const Seg &S = c.segs[k];
					if (S.np < 2) continue;
					const float dx = S.mx - camx, dz = S.mz - camz;
					if (dx * dx + dz * dz > (90.0f + S.len) * (90.0f + S.len)) continue;
					std::fprintf(trails, "S %d %.2f", S.kind, S.hw);
					for (int p = 0; p < S.np; p++) std::fprintf(trails, " %.2f %.2f", c.pts[(size_t)(S.p0 + p) * 3], c.pts[(size_t)(S.p0 + p) * 3 + 2]);
					std::fprintf(trails, "\n");
				}
				for (int i = 0; i < c.hi; i++) {
					if (!c.alive[i] || (c.flags[i] & F_HIDDEN)) continue;
					const bool mi = c.v[i] > 0.3f && c.mode[i] != M_STAY && c.state[i] != ST_PAUSE;
					std::fprintf(trails, "P %.2f %.2f %.3f %d %d %d\n", c.x[i], c.z[i], c.yaw[i], mi ? 1 : 0, c.party[i], (int)c.act[i]);
					const Hist &H = hist[i];
					if (H.id == c.id[i] && H.n > 1) {
						std::fprintf(trails, "T");
						for (int q = 0; q < H.n; q++) std::fprintf(trails, " %.2f %.2f", H.x[q], H.z[q]);
						std::fprintf(trails, "\n");
					}
				}
				std::fclose(trails); trails = nullptr;
			}
		}
	}
	R.plans = c.st.plans - plans0;
	R.st = c.st;
	return R;
}

static void print(const char *name, int logic, const Result &R) {
	std::vector<int> fm = R.file_max;
	std::sort(fm.begin(), fm.end());
	const int p95 = fm.empty() ? 0 : fm[(size_t)std::min(fm.size() - 1, (size_t)(0.95 * (double)fm.size()))];
	const double mins = std::max(R.minutes - 1.0, 1.0);
	const double sn = std::max(R.snaps, 1.0);
	std::printf("LINES %-5s logic %d: %.0f alive (target %.0f), in view %.1f people; longest file %.2f on average, p95 %d, worst %d; files of 5+ %.2f at a moment, a file of 8+ in %.1f %% of looks;"
			" overlaps %.2f at a moment, new a minute %.1f (group %.1f, sidling %.1f, strangers %.1f); standing %.0f %%; straightness %.2f (%.0f m in a minute);"
			" the less used way %.0f %%; near 90 s later %.0f %%; longest kerb queue %.2f (worst %d); of people in files of 4+ on a crossing %.0f %%; strangers' files within 3 m %.2f (worst %d); step %.3f ms mean, %.2f ms worst; ways planned a minute %.0f; appeared within 35 m in front %d\n",
			name, logic, R.alive_sum / sn, R.target_sum / sn, R.in_view / sn, R.file_max_sum / sn, p95, R.file_worst, R.files5 / sn, 100.0 * R.snaps_file8 / sn,
			R.overl_now / sn, (R.new_over[0] + R.new_over[1] + R.new_over[2]) / mins, R.new_over[0] / mins, R.new_over[1] / mins, R.new_over[2] / mins, 100.0 * R.standing / sn,
			R.straight_n > 0 ? R.straight_sum / R.straight_n : 0.0, R.straight_n > 0 ? R.disp_sum / R.straight_n : 0.0,
			R.minority_n > 0 ? 100.0 * R.minority_sum / R.minority_n : 0.0, R.stay_n > 0 ? 100.0 * R.stay_kept / R.stay_n : 0.0, R.queue_max_sum / sn, R.queue_worst,
			R.file_members > 0 ? 100.0 * R.file_on_cross / R.file_members : 0.0, R.sfile_sum / sn, R.sfile_worst, R.us_sum / std::max(R.ticks, 1LL) / 1000.0, R.us_worst / 1000.0, R.plans / R.minutes, R.spawn_close_front);
}

int main(int argc, char **argv) {
	int minutes = 8, logic_from = 0, logic_to = 0;
	float hour = 12.5f;
	uint64_t seed = 20261130ull;
	const char *pics = nullptr;
#ifdef CROWD_LOCAL
	logic_to = 1;
#endif
	for (int a = 1; a < argc; a++) {
		const std::string s = argv[a];
		if (s.rfind("--minutes=", 0) == 0) minutes = std::atoi(s.c_str() + 10);
		else if (s.rfind("--hour=", 0) == 0) hour = (float)std::atof(s.c_str() + 7);
		else if (s.rfind("--seed=", 0) == 0) seed = (uint64_t)std::atoll(s.c_str() + 7);
		else if (s.rfind("--pics=", 0) == 0) pics = argv[a] + 7;
		else if (s == "--worst") pics_worst = true;
		else if (s.rfind("--set=", 0) == 0) { const size_t eq = s.find('=', 6); if (eq != std::string::npos) sets.push_back({ s.substr(6, eq - 6), (float)std::atof(s.c_str() + eq + 1) }); }
		else if (s == "--logic=0") { logic_from = 0; logic_to = 0; }
		else if (s == "--logic=1") { logic_from = 1; logic_to = 1; }
	}
	std::vector<uint8_t> bytes, pbytes;
	if (!read_file("../map_dc/coronado/city_kit/traffic/streets.bin", bytes)) { std::printf("LINES ERROR no streets file\n"); return 1; }
	sg::StreetData d;
	if (!d.load(bytes.data(), bytes.size())) { std::printf("LINES ERROR not a streets file\n"); return 1; }
	Crowd *c = new Crowd();
	if (!c->build(d)) { std::printf("LINES ERROR no pavements\n"); return 1; }
	PlaceData pd;
	if (!read_file("../map_dc/coronado/city_kit/traffic/places.bin", pbytes) || !pd.load(pbytes.data(), pbytes.size())) { std::printf("LINES ERROR no places file\n"); return 1; }
	c->set_places(pd);
#ifdef CROWD_LOCAL
	{   // (30 Nov) the work spots of the rounds: the new logic's people with a day's round (the old logic never looks at them)
		std::vector<uint8_t> sb;
		PlaceData sd;
		if (read_file("../map_dc/coronado/city_kit/traffic/spots.bin", sb) && sd.load(sb.data(), sb.size())) c->add_spots(sd);
		else std::printf("LINES no spots.bin: the new logic runs without the rounds\n");
	}
#endif
	std::printf("LINES %d minutes a scene at %.1f h, seed %llu, 200 people at most at density 3 (the game's)\n", minutes, hour, (unsigned long long)seed);
	static const char *const SCN[4] = { "stand", "walk", "drive", "prom" };
	for (int scene = 0; scene < 4; scene++)
		for (int logic = logic_from; logic <= logic_to; logic++) {
			const Result R = run_scene(*c, scene, logic, minutes, hour, seed + (uint64_t)scene, pics);
			print(SCN[scene], logic, R);
			std::printf("LINES       choices: %d errands near, %d wanders, %d far goals, %d lingers; %d arrivals, %d went in, %d came out, %d sat, %d paused; %d passes, %d turned round; rounds %d (found %d), stops %d, shows watched %d\n",
					R.st.errands, R.st.wanders, R.st.far_goals, R.st.lingers, R.st.arrivals, R.st.went_in, R.st.came_out, R.st.sat, R.st.pauses, R.st.passes, R.st.turned, R.st.jobs, R.st.jobs_found, R.st.job_stops, R.st.watched);
		}
	return 0;
}

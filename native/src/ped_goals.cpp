// The walking crowd: going somewhere. The shortest way over the walk graph, the choice of a place by the hour and the
// weather, the last metres off the pavement, what one does there (go in, sit, lie, drink, wait for the bus), and the
// way back. See ped_crowd.h.
#include "ped_crowd.h"
#include "perf_marks.h"

#include "ped_inl.h"

#include <cstring>

namespace pc {

void Crowd::set_places(const PlaceData &p) {
	places.clear();
	place_names = p.names;   // (the shops' names: the phone's map)
	place_from_file.assign(p.places.size(), -1);
	swim_of.clear();
	for (size_t fi = 0; fi < p.places.size(); fi++) {
		const Place &q = p.places[fi];
		if (q.seg < 0 || q.seg >= (int)segs.size() || segs[q.seg].np < 2 || segs[q.seg].kind != 0 || q.kind >= PL_KINDS) continue;
		place_from_file[fi] = (int32_t)places.size();
		places.push_back(q);
	}
	swim_of.assign(places.size(), -1);
	for (int k = 0; k < (int)places.size(); k++) {   // (a spot in the sea names its place on the beach by that one's number in the file)
		const Place &q = places[k];
		if (q.kind != PL_SWIM || q.name < 0 || q.name >= (int)place_from_file.size()) continue;
		const int b = place_from_file[q.name];
		if (b >= 0 && places[b].kind == PL_BEACH) swim_of[b] = k;
	}
	occ.assign(places.size(), -1); inside.assign(places.size(), 0); place_off.assign(places.size(), 0);
	for (auto &v_ : seg_places) v_.clear();
	place_grid.assign(64 * 64, std::vector<int32_t>());
	for (int k = 0; k < PL_KINDS; k++) n_place_kind[k] = 0;
	there_places.clear();
	n_base_places = -1;   // (30 Nov) the work spots are added again after new places (add_spots)
	for (auto &v_ : spots_of) v_.clear();
	for (int k = 0; k < (int)places.size(); k++) {
		const Place &q = places[k];
		if (q.only_there) { there_places.push_back(k); continue; }   // (in no pavement's list and not in the grid goals are picked from)
		seg_places[q.seg].push_back(k);
		n_place_kind[q.kind]++;
		const int cx = std::min(std::max((int)std::floor(q.ax / 100.0f) + 32, 0), 63), cz = std::min(std::max((int)std::floor(q.az / 100.0f) + 32, 0), 63);
		place_grid[cz * 64 + cx].push_back(k);
	}
	reset(1);
}

// Opening hours by the kind of shop and the day of the week (0 = Monday): from, to (over 24 = past midnight), the day it is shut (-1 = none)
bool Crowd::shop_open(int p_place) const {
	static const float H[N_SHOP_KINDS][3] = {
		{ 16, 26, -1 },   // bar
		{ 9, 17, 6 },     // office (and shut on Saturday too, below)
		{ 9, 24, -1 },    // fast_food
		{ 8, 18, 6 },     // cleaners
		{ 11, 23, 0 },    // restaurant
		{ 9, 19, 0 },     // salon
		{ 7, 19, -1 },    // cafe
		{ 9, 20, -1 },    // store
		{ 6, 18, -1 },    // bakery
		{ 8, 21, -1 },    // pharmacy
		{ 10, 19, 6 },    // books
		{ 10, 19, 6 },    // clothes
		{ 9, 18, 6 },     // keys
		{ 10, 18, 6 },    // jewelry
		{ 9, 19, 6 },     // sport
		{ 7, 22, -1 },    // grocery
		{ 10, 19, 6 },    // shoes
		{ 11, 18, 0 },    // gallery
		{ 7, 23, -1 },    // corner_shop
		{ 11, 21, -1 },   // ice_cream
		{ 10, 19, -1 },   // souvenir
		{ 18, 25, 0 },    // venue
		{ 0, 24, -1 } };  // gas
	if (p_place < 0 || p_place >= (int)places.size() || places[p_place].kind != PL_SHOP) return true;
	const int k = std::min((int)places[p_place].sub, N_SHOP_KINDS - 1);
	const float hh = std::fmod(std::max(hour, 0.0f), 24.0f);
	if (hh + 24.0f < H[k][1]) return (int)H[k][2] != (weekday + 6) % 7 && !(k == 1 && (weekday + 6) % 7 >= 5);   // (past midnight: yesterday's evening)
	if ((int)H[k][2] == weekday || (k == 1 && weekday >= 5)) return false;
	return hh >= H[k][0] && hh < H[k][1];
}

// The shortest way over the walk graph from where walker i is to (to_seg, to_u). Sets its route and the way it walks
// on its own pavement. false = no way, or too long a one.
bool Crowd::plan(int i, int to_seg, float to_u) {
	st.plans++;
	if (to_seg < 0 || to_seg >= (int)segs.size() || segs[to_seg].np < 2) { st.plan_fails++; return false; }
	const Seg &S = segs[seg[i]];
	route_n[i] = 0; route_i[i] = 0;
	if (to_seg == seg[i]) {
		const int nd = to_u >= u[i] ? 1 : -1;
		if (nd != dir[i]) { dir[i] = (int8_t)nd; pass[i] = 0; }
		nxt[i] = -1;
		return true;
	}
	static thread_local std::vector<uint64_t> heap;
	heap.clear();
	std::fill(pl_cost.begin(), pl_cost.end(), BIG);
	std::fill(pl_from.begin(), pl_from.end(), -1);
	auto push = [&](int n, float c, int from) {
		if (c >= pl_cost[n]) return;
		pl_cost[n] = c; pl_from[n] = from;
		heap.push_back(((uint64_t)(c * 64.0f) << 20) | (uint64_t)n);
		std::push_heap(heap.begin(), heap.end(), std::greater<uint64_t>());
	};
	const float u0 = clampf(u[i], 0.0f, S.len);
	push(S.a, u0, -2); push(S.b, S.len - u0, -3);   // (-2 / -3: the start, leaving its own pavement at a / at b)
	const Seg &T = segs[to_seg];
	const float tu_ = clampf(to_u, 0.0f, T.len);
	float best = BIG; int best_n = -1;
	// (30 Nov, cfg.local) one who goes far likes some streets more than others (his own, fixed by who he is): the far
	// walkers spread over the streets beside the shortest way instead of all taking the same few
	const float noise = (cfg.local && role[i]) ? cfg.route_noise : 0.0f;
	const uint32_t nkey = hash32(look[i] ^ 0x0C0FFEE5u);
	while (!heap.empty()) {
		std::pop_heap(heap.begin(), heap.end(), std::greater<uint64_t>());
		const uint64_t top = heap.back(); heap.pop_back();
		const int n = (int)(top & 0xFFFFFu);
		const float c = pl_cost[n];
		if ((float)(top >> 20) / 64.0f > c + 0.05f) continue;   // (an older, dearer entry)
		if (c >= best) break;
		if (n == T.a && c + tu_ < best) { best = c + tu_; best_n = n; }
		if (n == T.b && c + T.len - tu_ < best) { best = c + T.len - tu_; best_n = n; }
		for (int k : node_segs[n]) {
			const Seg &E = segs[k];
			if (k == seg[i] || k == to_seg || E.np < 2) continue;
			const float el = noise > 0.0f ? E.len * (1.0f + noise * (float)(hash32(nkey ^ ((uint32_t)k * 2654435761u)) % 1024u) / 1024.0f) : E.len;
			push(E.a == n ? E.b : E.a, c + el + (E.kind == 1 ? 12.0f : 0.0f), k);   // (a crossing costs the wait at its kerb too)
		}
	}
	if (best_n < 0) { st.plan_fails++; return false; }
	// back along the way found
	int16_t back[ROUTE_N];
	int nb = 0, n = best_n, first = -2;
	while (true) {
		const int f = pl_from[n];
		if (f < 0) { first = f; break; }
		if (nb >= ROUTE_N - 1) { st.plan_fails++; return false; }
		back[nb++] = (int16_t)f;
		n = segs[f].a == n ? segs[f].b : segs[f].a;
	}
	for (int k = 0; k < nb; k++) route[i][k] = back[nb - 1 - k];
	route[i][nb] = (int16_t)to_seg;
	route_n[i] = (int8_t)(nb + 1); route_i[i] = 0;
	const int nd = first == -2 ? -1 : 1;
	if (nd != dir[i]) { dir[i] = (int8_t)nd; pass[i] = 0; }
	nxt[i] = -1;
	return true;
}

// Where to? A kind of place by the hour and the weather, then one of that kind 120-520 m off that is open and free;
// failing that a spot on some pavement that far off.
void Crowd::pick_goal(int i) {
	if (job[i] != JOB_NONE) { job_next(i); return; }   // (30 Nov: one with a round)
	if (cfg.local && !role[i] && pkind[i] != PK_JOGGER) { pick_goal_local(i); return; }   // (30 Nov, cfg.local: a local)
	if (cfg.local) st.far_goals++;
	goal[i] = -3;   // (if nothing is found: it wanders to the next corner and chooses again there)
	if (places.empty()) return;
	const bool day = hour >= sunrise && hour < sunset, wet = rain > 0.5f;
	float w[PL_KINDS] = { 0 };
	w[PL_SHOP] = wet ? 4.5f : 3.0f;
	w[PL_HOME] = hour >= 21.0f || hour < 5.0f ? 6.0f : (hour >= 17.0f ? 3.5f : 1.5f);
	w[PL_BENCH] = wet ? 0.0f : 1.2f;
	w[PL_PARK] = wet ? 0.0f : (day ? 1.0f : 0.1f);
	w[PL_BEACH] = wet ? 0.0f : (day ? 1.0f : 0.1f);
	w[PL_CAFE] = wet || hour < 7.0f || hour >= 22.0f ? 0.0f : 0.9f;
	w[PL_BUS] = 0.7f;
	w[PL_GATE] = 0.15f;
	float sum = 0.0f;
	for (int k = 0; k < PL_KINDS; k++) { if (n_place_kind[k] == 0) w[k] = 0.0f; sum += w[k]; }
	for (int t = 0; t < 8 && sum > 0.0f; t++) {
		float r = rnd_of(i) * sum;
		int kind = PL_SHOP;
		for (int k = 0; k < PL_KINDS; k++) { r -= w[k]; if (r <= 0.0f && w[k] > 0.0f) { kind = k; break; } }
		const float ang = rnd_of(i) * 6.2831853f, far_ = 120.0f + rnd_of(i) * 400.0f;
		const int cx = (int)std::floor((x[i] + std::sin(ang) * far_) / 100.0f) + 32, cz = (int)std::floor((z[i] + std::cos(ang) * far_) / 100.0f) + 32;
		if (cx < 0 || cz < 0 || cx >= 64 || cz >= 64) continue;
		const std::vector<int32_t> &lst = place_grid[cz * 64 + cx];
		if (lst.empty()) continue;
		const int n = (int)lst.size(), k0 = std::min((int)(rnd_of(i) * (float)n), n - 1);
		for (int q = 0; q < n; q++) {
			const int p = lst[(k0 + q) % n];
			const Place &P = places[p];
			if (P.kind != kind || place_off[p]) continue;
			if (seat_kind(kind) && occ[p] != -1) continue;
			if (kind == PL_SHOP && !shop_open(p)) continue;
			if (!cell_ok.empty() && (segs[P.seg].cell < 0 || !cell_ok[segs[P.seg].cell])) continue;
			const float dx = P.ax - x[i], dz = P.az - z[i], d2 = dx * dx + dz * dz;
			if (d2 < 60.0f * 60.0f || d2 > 600.0f * 600.0f) continue;
			if (!plan(i, P.seg, P.u)) break;
			goal[i] = p; goal_seg[i] = P.seg; goal_u[i] = P.u; enter_goal[i] = door_kind(kind) ? 1 : 0; stay_t[i] = 0.0f;
			if (seat_kind(kind)) occ[p] = id[i];
			return;
		}
	}
	// a spot on some pavement
	for (int t = 0; t < 6; t++) {
		const int k = std::min((int)(rnd_of(i) * (float)segs.size()), (int)segs.size() - 1);
		const Seg &S = segs[k];
		if (S.np < 2 || S.kind != 0 || S.len < 8.0f) continue;
		if (!cell_ok.empty() && (S.cell < 0 || !cell_ok[S.cell])) continue;
		const float dx = S.mx - x[i], dz = S.mz - z[i], d2 = dx * dx + dz * dz;
		if (d2 < 120.0f * 120.0f || d2 > 520.0f * 520.0f) continue;
		const float gu = 2.0f + rnd_of(i) * (S.len - 4.0f);
		if (!plan(i, k, gu)) continue;
		goal[i] = -2; goal_seg[i] = k; goal_u[i] = gu; enter_goal[i] = 0; stay_t[i] = 0.0f;
		return;
	}
}

// (30 Nov, cfg.local) A local chooses again: somewhere near (errand_share), else a block or two of wandering, a turn at
// random at each corner (pick_next draws him back toward his home ground once he is out of it).
void Crowd::pick_goal_local(int i) {
	goal[i] = -3; goal_seg[i] = -1; wander_n[i] = 0; route_n[i] = 0;
	if (rnd_of(i) < cfg.errand_share && near_errand(i)) { st.errands++; return; }
	wander_n[i] = (int8_t)(1 + std::min((int)(rnd_of(i) * 3.0f), 2));   // 1-3 pavements
	st.wanders++;
}

// (30 Nov, cfg.local) An errand near by: a kind of place by the hour and the weather among those within errand_r of him
// and within his home ground (+ 40 m), then one of that kind. false = none (he wanders instead).
bool Crowd::near_errand(int i) {
	if (places.empty()) return false;
	const bool day = hour >= sunrise && hour < sunset, wet = rain > 0.5f;
	float w[PL_KINDS] = { 0 };
	w[PL_SHOP] = wet ? 4.0f : 2.5f;
	w[PL_HOME] = hour >= 21.0f || hour < 5.0f ? 5.0f : (hour >= 17.0f ? 2.0f : 0.8f);
	w[PL_BENCH] = wet ? 0.0f : 2.0f;
	w[PL_PARK] = wet ? 0.0f : (day ? 1.2f : 0.1f);
	w[PL_BEACH] = wet ? 0.0f : (day ? 1.2f : 0.05f);
	w[PL_CAFE] = wet || hour < 7.0f || hour >= 22.0f ? 0.0f : 1.5f;
	w[PL_BUS] = 0.8f;
	static thread_local std::vector<int32_t> cp;
	cp.clear();
	int kn[PL_KINDS] = { 0 };
	const int cx0 = (int)std::floor(x[i] / 100.0f) + 32, cz0 = (int)std::floor(z[i] / 100.0f) + 32;
	const float rr = cfg.errand_r * cfg.errand_r, rh = (roam_r[i] + 40.0f) * (roam_r[i] + 40.0f);
	for (int b = -1; b <= 1; b++) for (int a = -1; a <= 1; a++) {
		const int cx = cx0 + a, cz = cz0 + b;
		if (cx < 0 || cz < 0 || cx >= 64 || cz >= 64) continue;
		for (int p : place_grid[cz * 64 + cx]) {
			const Place &P = places[p];
			if (w[P.kind] <= 0.0f || place_off[p]) continue;
			if (seat_kind(P.kind) && occ[p] != -1) continue;
			if (P.kind == PL_SHOP && !shop_open(p)) continue;
			if (!cell_ok.empty() && (segs[P.seg].cell < 0 || !cell_ok[segs[P.seg].cell])) continue;
			const float dx = P.ax - x[i], dz = P.az - z[i], d2 = dx * dx + dz * dz;
			if (d2 < 12.0f * 12.0f || d2 > rr) continue;
			const float hx_ = P.ax - home_x[i], hz_ = P.az - home_z[i];
			if (hx_ * hx_ + hz_ * hz_ > rh) continue;
			if (cp.size() < 256) { cp.push_back(p); kn[P.kind]++; }
		}
	}
	if (cp.empty()) return false;
	float sum = 0.0f;
	for (int k = 0; k < PL_KINDS; k++) if (kn[k] > 0) sum += w[k];
	if (sum <= 0.0f) return false;
	float r = rnd_of(i) * sum;
	int kind = -1;
	for (int k = 0; k < PL_KINDS; k++) { if (kn[k] <= 0) continue; kind = k; r -= w[k]; if (r <= 0.0f) break; }
	if (kind < 0) return false;
	int nth = std::min((int)(rnd_of(i) * (float)kn[kind]), kn[kind] - 1);
	int p = -1;
	for (int q : cp) if (places[q].kind == kind && nth-- == 0) { p = q; break; }
	if (p < 0) return false;
	const Place &P = places[p];
	const int d0 = dir[i];
	if (!plan(i, P.seg, P.u)) return false;
	if (psize[i] > 1 && dir[i] != d0) { dir[i] = (int8_t)d0; route_n[i] = 0; nxt[i] = -1; return false; }   // (a group's leader does not turn round through his own people for an errand)
	goal[i] = p; goal_seg[i] = P.seg; goal_u[i] = P.u; enter_goal[i] = door_kind(kind) ? 1 : 0; stay_t[i] = 0.0f;
	if (seat_kind(kind)) occ[p] = id[i];
	return true;
}

// (30 Nov) THE ROUNDS. Yasin, 30 Nov: "hobos rummaging trash bins, street performers performing in spots, then moving
// onto new ones, delivery people ... street cleaners, etc ... make sure they stay cheap and those npcs play animations of
// their actions". A round is a list of stops of one kind of spot, in its hours: he walks to the next stop, does his work
// there (A_WORK: CityCrowd::clip_of plays his round's clips), and chooses the next only when that is done. Rounds found
// at work (a lifeguard, a mechanic, a vendor ...) are set down at their spot out of view, as people found at a bench are.
// name, kind, sub_mask, act, hours (h0-h1, h2-h3), days (bit 0 Monday), rain below, next stop dmin-dmax, seconds at a
// stop, stops (-1: until his hours end), found at work, carry (1 bag, 2 box), at most round the camera
const JobDef Crowd::JOBS[JOB_N] = {
	{ "none", 0, 0, A_NONE, 0, 0, 0, 0, 0, 0.0f, 0, 0, 0, 0, 0, 0, 0, 0 },
	{ "hobo", PL_BIN, 0, A_WORK, 7, 22, 0, 0, 0x7F, 0.5f, 12, 160, 12, 37, -1, 0, 0, 2 },            // bin to bin; at night a bench (job_next)
	{ "sweeper", PL_BIN, 0, A_WORK, 5, 14, 0, 0, 0x3F, 0.8f, 8, 70, 5, 10, -1, 0, 0, 2 },            // empties the litter bins along his streets
	{ "dancer", PL_STAGE, 0, A_PERFORM, 11, 21, 0, 0, 0x7F, 0.3f, 40, 300, 240, 420, -1, 1, 0, 1 },  // a show, then the next spot
	{ "mime", PL_STAGE, 0, A_PERFORM, 10, 19, 0, 0, 0x7F, 0.3f, 40, 300, 180, 360, -1, 1, 0, 1 },
	{ "courier", PL_HOME, 0, A_DOOR, 8, 19, 0, 0, 0x3F, 1.1f, 15, 110, 2.5f, 4.5f, 5, 0, 2, 2 },     // a box to each door
	{ "postman", PL_MAIL, 0, A_WORK, 9, 14, 0, 0, 0x3F, 1.1f, 8, 250, 2, 4, 9, 0, 1, 1 },            // mailbox to mailbox
	{ "lifeguard", PL_TOWER, 0, A_WORK, 9, 18, 0, 0, 0x7F, 0.5f, 0, 400, 1200, 2400, -1, 1, 0, 2 },  // at his tower all day
	{ "gardener", PL_HOSE, 0, A_WORK, 7, 10, 17, 20, 0x7F, 0.2f, 0, 60, 60, 180, 1, 1, 0, 2 },       // waters the lawn, mornings and evenings
	{ "parent", PL_PLAY, 0, A_WORK, 9, 18, 0, 0, 0x7F, 0.3f, 0, 60, 90, 240, 2, 1, 0, 2 },           // by the swings
	{ "mechanic", PL_WORK, 1 << W_REPAIR, A_WORK, 7, 18, 0, 0, 0x1F, 1.1f, 0, 15, 90, 240, -1, 1, 0, 2 },   // his shop's bays in turn
	{ "worker", PL_WORK, 1 << W_WAREHOUSE, A_WORK, 7, 16, 0, 0, 0x1F, 1.1f, 0, 60, 6, 15, -1, 1, 0, 2 },  // door to dumpster with a box, and back
	{ "vendor", PL_WORK, 1 << W_KIOSK, A_WORK, 8, 20, 0, 0, 0x7F, 1.1f, 0, 1, 50000, 50000, 1, 1, 0, 2 },  // at his kiosk his hours long
	{ "guard", PL_WORK, (1 << W_LANDMARK) | (1 << W_WAREHOUSE), A_WORK, 8, 20, 0, 0, 0x7F, 1.1f, 0, 1, 50000, 50000, 1, 1, 0, 1 },
	{ "attendant", PL_WORK, 1 << W_GAS, A_WORK, 6, 22, 0, 0, 0x7F, 1.1f, 0, 1, 50000, 50000, 1, 1, 0, 1 },
	{ "tourist", PL_WORK, (1 << W_LANDMARK) | (1 << W_CHURCH), A_WORK, 9, 19, 0, 0, 0x7F, 0.3f, 30, 700, 20, 50, 4, 0, 0, 2 },   // landmark to landmark, photos
	{ "goer", PL_WORK, 0, A_NONE, 0, 24, 0, 0, 0x7F, 1.1f, 0, 400, 0, 0, 1, 0, 0, 6 },   // to church, school, the office, the shift (goer_now)
	{ "beggar", PL_WORK, 1 << W_BEG, A_BEG, 8, 20, 0, 0, 0x7F, 0.5f, 0, 1, 50000, 50000, 1, 1, 0, 2 },   // by a landmark's or a church's door, a hand out (Yasin: "beggars would try to stay around tourist attractions")
	// (30 Nov night) Yasin: "utility workers on electric poles ... workers opening man holes and maintaining sewage, putting
	// cones around ... governmental workers working on public lawn, some painting kerbs, nurses and doctors going in and
	// out of the hospitals and clinics ... missionaries ... racist encounters"; and mine: window cleaners, smokers at the
	// door, flyer handers, police on foot. Each one off by name: --rounds-off=lineman,sewer,...
	{ "lineman", PL_POLE, 0, A_WORK, 8, 16, 0, 0, 0x1F, 0.5f, 20, 150, 60, 150, -1, 1, 0, 2 },        // pole to pole: looks it over, works at its foot, calls up
	{ "sewer", PL_MANHOLE, 0, A_WORK, 8, 16, 0, 0, 0x1F, 0.5f, 30, 250, 180, 400, 2, 1, 0, 2 },        // cones round an open manhole, kneels at it
	{ "painter", PL_KERB, 0, A_WORK, 8, 15, 0, 0, 0x1F, 0.3f, 6, 120, 40, 90, -1, 1, 0, 1 },           // repaints the kerbs at the crossings
	{ "grounds", PL_PARK, 0, A_WORK, 7, 15, 0, 0, 0x1F, 0.3f, 10, 120, 60, 180, -1, 1, 0, 2 },         // the city's lawns: waters, plants, weeds
	{ "medic", PL_WORK, 1 << W_HOSPITAL, A_NONE, 6, 22, 0, 0, 0x7F, 1.1f, 0, 600, 0, 0, 1, 0, 0, 2 },  // a nurse or a doctor to the hospital, and in
	{ "missionary", PL_STAGE, 0, A_WORK, 10, 18, 0, 0, 0x3F, 0.5f, 40, 300, 60, 150, 4, 0, 0, 1 },     // two of them, stopping passers-by
	{ "ranter", PL_STAGE, 0, A_WORK, 11, 19, 0, 0, 0x7F, 0.5f, 60, 300, 240, 480, 2, 1, 0, 1 },        // shouts at a busy corner that he wants no immigrants here
	{ "windows", PL_SHOP, 0, A_WORK, 7, 11, 0, 0, 0x3F, 0.5f, 10, 200, 40, 90, 4, 0, 0, 1 },           // the shop fronts' windows in the morning
	{ "smoker", PL_SHOP, 0, A_WORK, 9, 23, 0, 0, 0x7F, 0.5f, 0, 1, 120, 300, 1, 1, 0, 2 },              // outside a shop's or a bar's door, then back in
	{ "flyer", PL_STAGE, 0, A_WORK, 10, 18, 0, 0, 0x3F, 0.5f, 40, 300, 600, 1200, 2, 1, 0, 1 },        // hands out flyers; most say no
	{ "patrol", PL_STAGE, 0, A_WORK, 0, 24, 0, 0, 0x7F, 1.1f, 80, 400, 10, 30, 6, 0, 0, 1 },           // two police officers on foot, spot to spot
};

// (30 Nov night) how passers-by take him: a show (they stop and watch), a question (most shake their head), a rant
int job_call(int j) {
	switch (j) {
		case JOB_DANCER: case JOB_MIME: return CALL_SHOW;
		case JOB_MISSIONARY: case JOB_FLYER: return CALL_ASK;
		case JOB_RANTER: return CALL_RANT;
		default: return CALL_NONE;
	}
}

// The goers' destinations at this hour (bits of GO_*): church on Sunday morning, school and offices on weekday
// mornings, the warehouses' shift before seven.
int Crowd::goer_now() const {
	const float hh = std::fmod(std::max(hour, 0.0f), 24.0f);
	const bool wd = weekday <= 4;
	int m = 0;
	if (weekday == 6 && hh >= 8.5f && hh < 10.5f) m |= 1 << GO_CHURCH;
	if (wd && hh >= 7.25f && hh < 8.25f) m |= 1 << GO_SCHOOL;
	if (wd && ((hh >= 7.5f && hh < 9.25f) || (hh >= 12.5f && hh < 13.0f))) m |= 1 << GO_OFFICE;
	if (wd && hh >= 6.5f && hh < 7.2f) m |= 1 << GO_SHIFT;
	return m;
}

bool Crowd::job_hours(int j) const {
	if (j <= JOB_NONE || j >= JOB_N) return false;
	if (j == JOB_GOER) return goer_now() != 0;
	const JobDef &J = JOBS[j];
	const float hh = std::fmod(std::max(hour, 0.0f), 24.0f);
	if (!((J.days >> std::min(std::max(weekday, 0), 6)) & 1u) || rain >= J.rain_max) return false;
	return (hh >= J.h0 && hh < J.h1) || (J.h3 > J.h2 && hh >= J.h2 && hh < J.h3);
}

// A work building's spot of the buildings asked for (PL_WORK); an office door (PL_SHOP, sub 1)
bool Crowd::work_spot_ok(int p, uint16_t sub_mask) const {
	const Place &P = places[p];
	if (P.kind == PL_WORK) return sub_mask == 0 || ((sub_mask >> P.sub) & 1u);
	if (P.kind == PL_SHOP) return sub_mask == 0 || P.sub == 1;   // (sub_mask 0: any shop door; the goers' offices: sub 1)
	if (P.kind == PL_PARK) return P.pose == POSE_STAND && !P.only_there;   // (the lawns' standing spots a pavement reaches)
	return true;
}

// The work spots, after the places (spots.bin): kept apart from every list the others choose from, so nothing of the
// old logic or of the locals changes; only the people with a round go there. The offices' doors of places.bin too.
void Crowd::add_spots(const PlaceData &p) {
	if (n_base_places >= 0) return;
	n_base_places = (int)places.size();
	for (auto &v_ : spots_of) v_.clear();
	for (int k = 0; k < n_base_places; k++) {   // (from places.bin: the shop and office doors, the lawns' standing spots)
		if (places[k].kind == PL_SHOP) spots_of[PL_SHOP].push_back(k);
		else if (places[k].kind == PL_PARK && places[k].pose == POSE_STAND && !places[k].only_there) spots_of[PL_PARK].push_back(k);
	}
	for (const Place &q : p.places) {
		if (q.seg < 0 || q.seg >= (int)segs.size() || segs[q.seg].np < 2 || segs[q.seg].kind != 0 || q.kind < PL_BIN || q.kind >= PL_KINDS) continue;
		spots_of[q.kind].push_back((int32_t)places.size());
		places.push_back(q);
	}
	occ.resize(places.size(), -1); inside.resize(places.size(), 0); place_off.resize(places.size(), 0); swim_of.resize(places.size(), -1);
	shop_look.resize(places.size() * SHOP_LOOKS, 0u); shop_look_n.resize(places.size(), 0);
}

// He takes round j (goer: to `goer`). The cast's bodies for it decide his sex (CityCrowd fills cfg.job_sex).
void Crowd::job_set(int i, int j, int goer) {
	const JobDef &J = JOBS[j];
	job[i] = (uint8_t)j; job_count[j]++; role[i] = 0; st.jobs++;
	home_x[i] = x[i]; home_z[i] = z[i]; roam_r[i] = 300.0f;
	job_n[i] = j == JOB_GOER ? (int8_t)goer : (int8_t)(J.stops < 0 ? 127 : J.stops);
	carry[i] = j == JOB_WORKER ? 0 : J.carry;
	const uint8_t sx = cfg.job_sex[j];
	if (sx == 1) look[i] &= ~8u; else if (sx == 2) look[i] |= 8u;   // (0 or 3: both)
	if (j == JOB_SWEEPER) v0[i] = std::min(v0[i], 0.85f);   // (he pushes his cart slowly)
	goal[i] = -1; route_n[i] = 0;
}

// A lone newcomer on a pavement may take a round that walks in (hobo, sweeper, courier, postman, tourist, goer) if it
// has room, its hours and spots.
void Crowd::job_offer(int i) {
	if (rnd() > cfg.job_chance) return;
	int can[JOB_N], n = 0;
	for (int j = 1; j < JOB_N; j++) {
		const JobDef &J = JOBS[j];
		if (J.found || ((cfg.jobs_off >> j) & 1u) || job_count[j] >= J.cap || (!job_hours(j) && j != JOB_HOBO)) continue;   // (a hobo at any hour: at night he makes for a bench)
		if (j != JOB_GOER && spots_of[J.kind].empty() && J.kind >= PL_BIN) continue;
		can[n++] = j;
	}
	if (n == 0) return;
	const int j = can[std::min((int)(rnd() * (float)n), n - 1)];
	if (j == JOB_HOBO && !gritty_at(x[i], z[i]) && rnd() > 0.2f) return;   // (a hobo is mostly one of the gritty streets' people)
	int goer = 0;
	if (j == JOB_GOER) {
		const int m = goer_now();
		int g[4], gn = 0;
		for (int b = 0; b < 4; b++) if ((m >> b) & 1) g[gn++] = b;
		goer = g[std::min((int)(rnd() * (float)gn), gn - 1)];
	}
	job_set(i, j, goer);
	if (j == JOB_TOURIST && cfg.parties && rnd() < 0.7f) make_party(i, rnd() < 0.5f ? PK_COUPLE : PK_FRIENDS);   // (tourists come in twos and threes)
	if ((j == JOB_MISSIONARY || j == JOB_PATROL) && cfg.parties) make_party(i, PK_COUPLE);   // (missionaries and police on foot go two by two)
}

// Once a second: a round that is found at work (a lifeguard, a mechanic, a vendor, a performer mid-show ...) and has room
// may be set down at a free spot of his, out of the camera's view, as if he had been there a while.
void Crowd::job_found() {
	for (int j = 1; j < JOB_N; j++) {
		const JobDef &J = JOBS[j];
		if (!J.found || ((cfg.jobs_off >> j) & 1u) || job_count[j] >= J.cap || !job_hours(j) || rnd() > cfg.job_found_rate) continue;
		const std::vector<int32_t> &L = spots_of[J.kind];
		if (L.empty()) continue;
		const int n = (int)L.size(), k0 = std::min((int)(rnd() * (float)n), n - 1);
		for (int q = 0; q < std::min(n, 96); q++) {
			const int p = L[(k0 + q) % n];
			const Place &P = places[p];
			if (occ[p] != -1 || place_off[p] || !work_spot_ok(p, J.sub_mask)) continue;
			if (P.kind == PL_STAGE && gritty_at(P.x, P.z)) continue;
			if (!cell_ok.empty() && (segs[P.seg].cell < 0 || !cell_ok[segs[P.seg].cell])) continue;
			if (!cfg.whole) {
				const float dx = P.x - cam_x, dz = P.z - cam_z, d2 = dx * dx + dz * dz;
				if (d2 > cfg.ring_out * cfg.ring_out || d2 < 15.0f * 15.0f || spawn_seen(P.x, P.z) || seen_at(P.x, P.z)) continue;
			}
			if (!free_at(-1, P.x, P.z)) continue;
			if (cfg.local && door_place(P)) {   // (package B) he stands beside the door: that spot must be free (on either side)
				float bx_, bz_, by_;
				const uint32_t keep = look[0];
				(void)keep;
				const float ox = P.ax - P.x, oz = P.az - P.z, ol = std::sqrt(ox * ox + oz * oz);
				bool any = false;
				for (int sg = -1; sg <= 1 && !any; sg += 2) {
					const float ux = ol > 0.3f ? ox / ol : std::sin(P.yaw), uz = ol > 0.3f ? oz / ol : std::cos(P.yaw);
					const float out = std::min(1.4f, std::max(ol - 0.3f, 0.6f));
					bx_ = P.x + ux * out + uz * 1.3f * (float)sg; bz_ = P.z + uz * out - ux * 1.3f * (float)sg; (void)by_;
					any = free_at(-1, bx_, bz_);
				}
				if (!any) continue;
			}
			const int i = job_put(j, p);
			if (i < 0) return;
			stay_t[i] *= 0.3f + 0.7f * rnd();
			st.jobs_found++;
			break;
		}
	}
}

int Crowd::job_put(int j, int p) {
	const Place &P = places[p];
	const int i = new_row(P.seg, P.u, 1, 0.0f, 0);
	if (i < 0) return -1;
	job_set(i, j, 0);
	bx[i] = x[i]; bz[i] = z[i];   // (the pavement point he walks back to)
	goal[i] = p; goal_seg[i] = P.seg; goal_u[i] = P.u; enter_goal[i] = 0; job_last[i] = p; only_there[i] = P.only_there ? 1 : 0;
	if (P.kind != PL_HOME && P.kind != PL_SHOP) occ[p] = id[i];
	if (job_n[i] > 0 && job_n[i] < 127) job_n[i]--;
	tx[i] = P.x; tz[i] = P.z; ty[i] = P.y; tyaw[i] = P.yaw;
	if (cfg.local && door_place(P)) {   // (package B: never in the doorway; beside it, on the side that is free)
		beside_door(i, P, 1.4f, 1.3f, tx[i], tz[i], tyaw[i]);
		if (!free_at(i, tx[i], tz[i])) { look[i] ^= 32u; beside_door(i, P, 1.4f, 1.3f, tx[i], tz[i], tyaw[i]); }
		if (!free_at(i, tx[i], tz[i])) { kill(i, 2); return -1; }
	}
	move_row(i, tx[i], tz[i]); y[i] = py[i] = P.y; yaw[i] = pyaw[i] = tyaw[i];
	if (j == JOB_WORKER) carry[i] = 2;
	arrive(i);
	return i;
}

int Crowd::job_of_name(const char *p_name) {
	for (int j = 1; j < JOB_N; j++) if (std::strcmp(JOBS[j].name, p_name) == 0) return j;
	return -1;
}

int Crowd::job_place(int p_job, float p_x, float p_z, float p_r) {
	if (p_job <= JOB_NONE || p_job >= JOB_N || p_job == JOB_GOER || n_base_places < 0) return -1;
	const JobDef &J = JOBS[p_job];
	int best = -1; float bd = p_r * p_r;
	auto look_at = [&](int p) {
		const Place &P = places[p];
		if (P.kind != J.kind || place_off[p] || (P.kind != PL_HOME && occ[p] != -1) || !work_spot_ok(p, J.sub_mask)) return;
		const float dx = P.x - p_x, dz = P.z - p_z, d2 = dx * dx + dz * dz;
		if (d2 < bd && free_at(-1, P.x, P.z)) { bd = d2; best = p; }
	};
	if (J.kind >= PL_BIN || J.kind == PL_SHOP || J.kind == PL_PARK) { for (int p : spots_of[J.kind]) look_at(p); }
	else for (int p = 0; p < n_base_places; p++) look_at(p);
	if (best < 0) return -1;
	const int i = job_put(p_job, best);
	return i >= 0 ? id[i] : -1;
}

void Crowd::job_end(int i) {
	if (job[i] == JOB_NONE) return;
	job_count[job[i]]--; job[i] = JOB_NONE;
	carry[i] = 0; role[i] = 1;   // (his round is done: he goes far, and is gone once out of the ring)
}

// A stop of `kind` (and of those buildings) dmin..dmax m from him, free, not the last one he worked at; the way there
// planned. Homes, offices and the goers' doors are shared; every other spot is one person's.
bool Crowd::job_go(int i, int kind, uint16_t sub_mask, float dmin, float dmax) {
	static thread_local std::vector<int32_t> cp;
	cp.clear();
	const bool shared = kind == PL_HOME || kind == PL_SHOP || job[i] == JOB_GOER;
	auto take = [&](int p) {
		const Place &P = places[p];
		if (P.kind != kind || p == job_last[i] || place_off[p] || (!shared && occ[p] != -1) || !work_spot_ok(p, sub_mask)) return;
		if (!cell_ok.empty() && (segs[P.seg].cell < 0 || !cell_ok[segs[P.seg].cell])) return;
		const float dx = P.ax - x[i], dz = P.az - z[i], d2 = dx * dx + dz * dz;
		if (d2 < dmin * dmin || d2 > dmax * dmax || cp.size() >= 128) return;
		if (P.kind == PL_STAGE && gritty_at(P.x, P.z)) return;   // (no show for tips in the gritty and industrial streets)
		cp.push_back(p);
	};
	if (kind >= PL_BIN || kind == PL_SHOP || kind == PL_PARK) { for (int p : spots_of[kind]) take(p); }
	else {
		const int r = std::max(1, (int)std::ceil(dmax / 100.0f));
		const int cx0 = (int)std::floor(x[i] / 100.0f) + 32, cz0 = (int)std::floor(z[i] / 100.0f) + 32;
		for (int b = -r; b <= r; b++) for (int a = -r; a <= r; a++) {
			const int cx = cx0 + a, cz = cz0 + b;
			if (cx < 0 || cz < 0 || cx >= 64 || cz >= 64) continue;
			for (int p : place_grid[cz * 64 + cx]) take(p);
		}
	}
	if (cp.empty()) return false;
	if (job[i] == JOB_HOBO) {   // (a hobo keeps to the gritty streets' bins where there are any in reach)
		int ng = 0;
		for (int q : cp) if (gritty_at(places[q].x, places[q].z)) cp[ng++] = q;
		if (ng > 0) cp.resize(ng);
	}
	const int p = cp[std::min((int)(rnd_of(i) * (float)cp.size()), (int)cp.size() - 1)];
	const Place &P = places[p];
	if (!plan(i, P.seg, P.u)) return false;
	goal[i] = p; goal_seg[i] = P.seg; goal_u[i] = P.u; enter_goal[i] = 0; stay_t[i] = 0.0f; job_last[i] = p;
	if (!shared) occ[p] = id[i];
	return true;
}

// One with a round chooses his next stop, by the hour. Nothing found: a block's wandering, then again. Out of his hours
// or his stops done: the round ends and he walks off (a hobo goes to a bench for the night instead).
void Crowd::job_next(int i) {
	goal[i] = -3; goal_seg[i] = -1; route_n[i] = 0; wander_n[i] = 1;
	const int j = job[i];
	const JobDef &J = JOBS[j];
	if (j == JOB_HOBO && !job_hours(j)) { if (!job_go(i, PL_BENCH, 0, 0.0f, 150.0f)) wander_n[i] = 2; return; }
	if (!job_hours(j) || (j != JOB_GOER && job_n[i] == 0)) {
		job_end(i);
		goal[i] = -1; wander_n[i] = 0;
		pick_goal(i);
		return;
	}
	if (j == JOB_GOER) {   // to his church, school, office or warehouse, and in (an office: a shop door of sub 1)
		static const uint8_t KIND[4] = { PL_WORK, PL_WORK, PL_SHOP, PL_WORK };
		static const uint16_t SUB[4] = { 1 << W_CHURCH, 1 << W_SCHOOL, 0, 1 << W_WAREHOUSE };
		const int g = std::min(std::max((int)job_n[i], 0), 3);
		if (job_go(i, KIND[g], g == GO_OFFICE ? 2 : SUB[g], 0.0f, J.dmax)) enter_goal[i] = 1;
		else if (rnd_of(i) < 0.3f) { job_end(i); goal[i] = -1; wander_n[i] = 0; }   // (none near: he is just a walker)
		return;
	}
	if (j == JOB_MEDIC) {   // to the hospital's door, and in
		if (job_go(i, PL_WORK, J.sub_mask, 0.0f, J.dmax)) enter_goal[i] = 1;
		else if (rnd_of(i) < 0.3f) { job_end(i); goal[i] = -1; wander_n[i] = 0; }
		return;
	}
	if (j == JOB_WORKER) {   // with a box: to a dumpster near; without: back to his warehouse's door
		if (carry[i] == 2) { if (!job_go(i, PL_BIN, 0, 5.0f, 70.0f)) carry[i] = 0; }
		else job_go(i, PL_WORK, J.sub_mask, 0.0f, 70.0f);
		return;
	}
	if (job_go(i, J.kind, J.sub_mask, J.dmin, J.dmax) && job_n[i] < 127) job_n[i]--;
}

// Once a second: people come out of the church after the service, the school at its end, the offices for lunch and at
// the day's end, the warehouses at the shift's end (come_out: never close in front of the camera).
void Crowd::doors_out() {
	const float hh = std::fmod(std::max(hour, 0.0f), 24.0f);
	const bool wd = weekday <= 4;
	uint8_t work = 0; bool office = false;
	if (weekday == 6 && hh >= 11.0f && hh < 12.0f) work |= 1 << W_CHURCH;
	if (wd && hh >= 14.75f && hh < 15.75f) work |= 1 << W_SCHOOL;
	if (wd && hh >= 15.0f && hh < 15.6f) work |= 1 << W_WAREHOUSE;
	if (wd && ((hh >= 12.0f && hh < 12.4f) || (hh >= 17.0f && hh < 18.5f))) office = true;
	const bool hospital = hh >= 6.0f && hh < 23.0f && !((cfg.jobs_off >> JOB_MEDIC) & 1u);   // (30 Nov night: patients and staff, all day, a few)
	if (!work && !office && !hospital) return;
	if (n_alive >= target + 12) return;
	int budget = 4;   // (at most four a second come out: a whole school at once jammed its pavement, console test M)
	auto out = [&](int p) {
		const Place &P = places[p];
		if (budget <= 0) return;
		const float dx = P.x - cam_x, dz = P.z - cam_z;
		if (!cfg.whole && dx * dx + dz * dz > cfg.despawn_r * cfg.despawn_r) return;
		if (rnd() > 0.06f) return;
		const int before = n_alive;
		come_out(p, false, 0.0f, 0.0f);
		if (n_alive > before) {
			st.left_work++; budget--;
			// (they spread along the pavement: each makes for his own point of it, up to 3 m either way of the door's)
			const int i = find(next_id - 1);
			if (i >= 0) {
				const Seg &S = segs[seg[i]];
				u[i] = clampf(u[i] + (rnd() - 0.5f) * 6.0f, 0.5f, std::max(S.len - 0.5f, 0.6f));
				int hh = 0; float ay, tx_, tz_;
				at(S, u[i], 0.0f, hh, bx[i], ay, bz[i], tx_, tz_);
				tx[i] = bx[i]; tz[i] = bz[i]; hint[i] = hh;
			}
		}
	};
	if (work) for (int p : spots_of[PL_WORK]) if ((work >> places[p].sub) & 1u) out(p);
	if (office) for (int p : spots_of[PL_SHOP]) if (places[p].sub == 1) out(p);
	if (hospital) for (int p : spots_of[PL_WORK]) if (places[p].sub == W_HOSPITAL && rnd() < 0.25f) out(p);
}

void Crowd::free_place(int i) {
	if (goal[i] >= 0 && goal[i] < (int)occ.size() && occ[goal[i]] == id[i]) occ[goal[i]] = -1;
}

// (30 Nov, package B) A door people go in and out of: a shop, a home, a park's gate; a church's, a school's, a warehouse's,
// a landmark's, a hospital's door (and a beggar's place by such a door).
bool Crowd::door_place(const Place &P) const {
	if (P.kind == PL_SHOP || P.kind == PL_HOME || P.kind == PL_GATE) return true;
	return P.kind == PL_WORK && (P.sub == W_CHURCH || P.sub == W_SCHOOL || P.sub == W_WAREHOUSE || P.sub == W_LANDMARK || P.sub == W_HOSPITAL || P.sub == W_BEG);
}

// (30 Nov, package B, reports/PLAYTEST_B.md rule 2: "never in a doorway") the spot beside a door: `out` m from its point
// toward the street, `side` m along the front to his own side of it (by who he is), facing the street. A beggar's, a
// guard's, a smoker's spot was the door's point itself, 5 m off the pavement: the threshold, where the room inside begins
// (Yasin: "beggar in the cinema, he shouldnt be in the building, maybe outside").
void Crowd::beside_door(int i, const Place &P, float out, float side, float &r_x, float &r_z, float &r_yaw) const {
	float ox = P.ax - P.x, oz = P.az - P.z;
	float ol = std::sqrt(ox * ox + oz * oz);
	if (ol < 0.3f) { ox = std::sin(P.yaw); oz = std::cos(P.yaw); ol = 1.0f; }   // (a spot on the pavement's line itself: its own way)
	ox /= ol; oz /= ol;
	const float sg = ((look[i] >> 5) & 1u) ? 1.0f : -1.0f;
	r_x = P.x + ox * std::min(out, std::max(ol - 0.3f, 0.6f)) + oz * side * sg;
	r_z = P.z + oz * std::min(out, std::max(ol - 0.3f, 0.6f)) - ox * side * sg;
	r_yaw = std::atan2(ox, oz);
}

// Somebody else in that door's mouth (within 0.8 m of its point) now.
bool Crowd::door_busy(int p, int i) const {
	const Place &P = places[p];
	const int gx = (int)std::floor(P.x * 0.5f), gz = (int)std::floor(P.z * 0.5f);
	for (int a = -1; a <= 1; a++) for (int b = -1; b <= 1; b++)
		for (int j = g_head[grid_ix(gx + a, gz + b)]; j >= 0; j = g_next[j]) {
			if (j == i || !alive[j] || (flags[j] & F_HIDDEN)) continue;
			const float dx = x[j] - P.x, dz = z[j] - P.z;
			if (dx * dx + dz * dz < 0.8f * 0.8f) return true;
		}
	return false;
}

// At the place where it leaves the pavement for its goal: the last metres go straight to the door, the seat, the spot.
void Crowd::leave_line(int i) {
	const Place &P = places[goal[i]];
	bx[i] = x[i]; bz[i] = z[i];
	mode[i] = M_OFF; pass[i] = 0; state[i] = ST_WALK; blocked_t[i] = 0.0f;
	tx[i] = P.x; tz[i] = P.z; ty[i] = P.y; tyaw[i] = P.yaw;
	if (cfg.local && !enter_goal[i] && door_place(P)) {   // (package B) a stop at a door he does not go through: beside it
		float sx_, sz_, syaw;
		if (job[i] == JOB_COURIER) beside_door(i, P, 1.0f, 0.8f, sx_, sz_, syaw);       // (he rings and hands the box over: at the door, not in it)
		else if (job[i] == JOB_WINDOWS) { beside_door(i, P, 0.7f, 1.8f, sx_, sz_, syaw); syaw += 3.14159265f; }   // (at the window beside the door, facing it)
		else beside_door(i, P, 1.4f, 1.3f, sx_, sz_, syaw);
		tx[i] = sx_; tz[i] = sz_; tyaw[i] = syaw;
	}
	if (P.kind == PL_BUS) {   // people stand along the kerb by the sign, not on one spot
		const Seg &S = segs[P.seg];
		int h = 0; float ax, ay, az, sx, sz;
		at(S, P.u, 0.0f, h, ax, ay, az, sx, sz);
		const float along = ((float)(look[i] % 7u) - 3.0f) * 0.55f;
		tx[i] = P.ax + (P.x - P.ax) * 0.55f + sx * along; tz[i] = P.az + (P.z - P.az) * 0.55f + sz * along; ty[i] = ay;
	}
}

// It is there.
void Crowd::arrive(int i) {
	st.arrivals++;
	event(E_ARRIVE, id[i], goal[i], 0.0f);
	if (boarding[i]) {   // at the bus's door: a hand to it (0.8 s), then in (M_OFF counts it and takes him)
		door_t[i] = 0.8f; act[i] = A_DOOR; v[i] = 0.0f;
		return;
	}
	if (goal[i] < 0) {   // a spot on the pavement: it stands a moment (or as long as the game said), then chooses again
		state[i] = ST_PAUSE; pause_t[i] = stay_t[i] > 0.0f ? stay_t[i] : 0.3f + rnd_of(i) * 2.0f;
		goal[i] = -1; route_n[i] = 0;
		return;
	}
	const Place &P = places[goal[i]];
	mode[i] = M_STAY; v[i] = 0.0f; blocked_t[i] = 0.0f;
	const bool told = (flags[i] & F_SCRIPT) && stay_t[i] > 0.0f;   // (the game said how long)
	if (enter_goal[i]) { act[i] = A_DOOR; stay_t[i] = 1.2f; return; }   // it opens the door, then it is gone
	if (P.pose != POSE_STAND && free_at(i, tx[i], tz[i])) { const float sx = tx[i], sz = tz[i]; const float kx = px[i], kz = pz[i]; move_row(i, sx, sz); px[i] = kx; pz[i] = kz; }
	y[i] = ty[i];
	const bool wet = rain > 0.5f;
	float s = 30.0f;
	switch (P.kind) {
		case PL_BENCH: act[i] = A_SIT; s = 30.0f + rnd_of(i) * 90.0f; st.sat++; if (wet) s = 0.0f; break;
		case PL_PARK: act[i] = P.pose == POSE_SIT ? A_SIT : A_NONE; /* (29 Nov: a park's seat is a picnic table's bench, not the ground: Yasin, "half their body buried") */ s = 25.0f + rnd_of(i) * 65.0f; if (P.pose == POSE_SIT) st.sat++; if (wet) s = 0.0f; break;
		case PL_BEACH: act[i] = (look[i] >> 9) & 1u ? A_LIE_FRONT : ((look[i] >> 10) & 1u ? A_GSIT : A_LIE_BACK); s = 25.0f + rnd_of(i) * 65.0f; st.lay++; if (wet) s = 0.0f; break;
		case PL_CAFE: act[i] = A_DRINK; s = 60.0f + rnd_of(i) * 140.0f; st.drank++; if (wet) s = 0.0f; break;
		case PL_BUS: act[i] = A_WAIT; s = 240.0f; st.bus_waits++; break;
		case PL_SWIM: act[i] = A_NONE; s = 25.0f + rnd_of(i) * 45.0f; break;   // (in the sea: what it looks like is the game's, by how deep the water is)
		case PL_SHOP: act[i] = A_SHELTER; s = 900.0f; break;   // (at a shop's front without going in: out of the rain)
		default: act[i] = A_NONE; s = 5.0f + rnd_of(i) * 20.0f; break;
	}
	// (in the rain nobody sits or lies down even for a moment: he comes, sees the wet seat, and turns back)
	if (wet && (act[i] == A_SIT || act[i] == A_GSIT || act[i] == A_LIE_BACK || act[i] == A_LIE_FRONT || act[i] == A_DRINK)) act[i] = A_NONE;
	if (job[i] != JOB_NONE) {   // (30 Nov) one with a round at his stop: his work (A_WORK: the clips are his round's), so long
		const JobDef &J = JOBS[job[i]];
		if (P.kind == J.kind || (job[i] == JOB_WORKER && P.kind == PL_BIN)) {
			act[i] = J.act; s = J.s0 + (J.s1 - J.s0) * rnd_of(i);
			st.job_stops++; st.job_stops_of[job[i]]++;
			if (J.act == A_PERFORM) st.performed++;
			if (job[i] == JOB_COURIER) st.delivered++;
			if (job[i] == JOB_WORKER) carry[i] = P.kind == PL_WORK ? 2 : 0;   // (picks a box up at the door, drops it at the dumpster)
		}
		if (job[i] == JOB_HOBO && P.kind == PL_BENCH) { s = 600.0f + 600.0f * rnd_of(i); st.hobo_nights++; }   // (a hobo's night on a bench)
	}
	if (!told) stay_t[i] = s;
}

// At a place.
void Crowd::stay_step(int i, float h) {
	v[i] = 0.0f; still_t[i] = 0.0f;
	if (thin[i] && free_at(-1, x[i], z[i], i)) thin[i] = 0;
	if (glance_t[i] > 0.0f) { glance_t[i] -= h; yaw[i] += clampf(wrap_pi(glance_yaw[i] - yaw[i]), -5.0f * h, 5.0f * h); }   // (package B: a look at the player, a jet)
	else yaw[i] += clampf(wrap_pi(((flags[i] & F_FACE) ? face_yaw[i] : tyaw[i]) - yaw[i]), -5.0f * h, 5.0f * h);
	const int g = goal[i];
	if (g < 0 || g >= (int)places.size()) { mode[i] = M_BACK; tx[i] = bx[i]; tz[i] = bz[i]; return; }
	const Place &P = places[g];
	if (flags[i] & F_FACE) return;   // (the game holds it: a talk)
	if (flags[i] & F_RESIDENT) {     // a beggar by day and in the dry, a night worker by night
		const bool on = P.kind == PL_BEG ? (hour >= 8.0f && hour < 20.0f && rain < 0.5f) : (hour >= 21.0f || hour < 5.0f);
		if (!on) kill(i, 5);
		return;
	}
	if (only_there[i]) {   // (29 Nov) somebody found there: he stays while seen; he cannot walk off, he goes once unseen
		const bool sits = act[i] == A_SIT || act[i] == A_GSIT || act[i] == A_LIE_BACK || act[i] == A_LIE_FRONT || act[i] == A_DRINK;
		const bool up = place_off[g] || flee_t[i] > 0.0f || (rain > 0.5f && sits) || (job[i] != JOB_NONE && !job_hours(job[i]));   // (30 Nov: a round's hours end)
		stay_t[i] -= h;
		if (stay_t[i] > 0.0f && !up) return;
		if (!seen_at(x[i], z[i])) { kill(i, 2); return; }
		if (up) { if (!rising(i, h)) act[i] = A_NONE; return; }   // (on his feet where he was)
		stay_t[i] = 10.0f + 20.0f * rnd_of(i);
		return;
	}
	stay_t[i] -= h;
	if (enter_goal[i]) {
		if (stay_t[i] > 0.0f) return;
		if (P.kind == PL_SHOP) inside[g] = (int16_t)std::min((int)inside[g] + (int)psize[i], cfg.old_spawn ? 30000 : 6);
		if (cfg.local && P.kind == PL_SHOP && g < (int)shop_look_n.size()) {   // (30 Nov, cfg.local) the shop keeps who went in: he is the one who comes out
			uint32_t *q = &shop_look[(size_t)g * SHOP_LOOKS];
			if (shop_look_n[g] == SHOP_LOOKS) { for (int k = 1; k < SHOP_LOOKS; k++) q[k - 1] = q[k]; shop_look_n[g]--; }
			q[shop_look_n[g]++] = look[i];
		}
		st.went_in++;
		if (job[i] == JOB_GOER) st.went_to_work++;
		if (leader[i] == i) for (int j = 0; j < hi; j++) if (alive[j] && j != i && leader[j] == i) {
			if (cfg.local) {   // (package B) its people go in after it, each through the door himself (they vanished where they stood, a metre short of it)
				leader[j] = -1; party[j] = 0; psize[j] = 1; pkind[j] = PK_NONE;
				goal[j] = g; goal_seg[j] = goal_seg[i]; goal_u[j] = goal_u[i]; enter_goal[j] = 1; stay_t[j] = 0.0f; route_n[j] = 0;
				mode[j] = M_OFF; state[j] = ST_WALK; act[j] = A_NONE; bx[j] = x[j]; bz[j] = z[j];
				tx[j] = P.x; tz[j] = P.z; ty[j] = P.y; tyaw[j] = P.yaw; blocked_t[j] = 0.0f;
				thin[j] = 1; thin_t[j] = 0.0f;   // (shoulder to shoulder with his people a moment ago: turned to squeeze through the door)
				continue;
			}
			leader[j] = -1; party[j] = 0; st.went_in++; kill(j, 3);   // its people go in with it
		}
		party[i] = 0; leader[i] = -1;
		kill(i, 3);
		return;
	}
	if (P.kind == PL_BUS) {   // the bus is there: to its front door and in
		for (const Bus &b : buses) {
			if (!b.on || b.place != g || b.off > 0) continue;   // (first the people on it get off)
			boarding[i] = 1; mode[i] = M_OFF; act[i] = A_NONE; tx[i] = b.dx; tz[i] = b.dz; ty[i] = y[i];
			return;
		}
	}
	if (rain > 0.5f && (act[i] == A_SIT || act[i] == A_GSIT || act[i] == A_LIE_BACK || act[i] == A_LIE_FRONT || act[i] == A_DRINK)) stay_t[i] = 0.0f;   // nobody sits in the rain
	if (act[i] == A_SHELTER && rain < 0.3f) stay_t[i] = 0.0f;
	if (job[i] != JOB_NONE && (act[i] == A_WORK || act[i] == A_PERFORM) && !job_hours(job[i])) stay_t[i] = 0.0f;   // (30 Nov) work ends at its hour (a show in the rain too)
	if (job[i] == JOB_HOBO && act[i] == A_SIT && job_hours(JOB_HOBO)) stay_t[i] = std::min(stay_t[i], 1.0f);   // (morning: up and to the bins)
	if (place_off[g] || flee_t[i] > 0.0f) stay_t[i] = 0.0f;
	if (stay_t[i] > 0.0f) return;
	if (rising(i, h)) return;   // (getting up takes a moment)
	// from the beach into the sea: half of the people there, once, by day and in the dry
	if (cfg.swim && P.kind == PL_BEACH && g < (int)swim_of.size() && swim_of[g] >= 0 && !swam[i] && ((look[i] >> 15) & 1u) && rain < 0.3f && hour >= 9.0f && hour < 19.0f && flee_t[i] <= 0.0f && !place_off[g]) {
		const int sw = swim_of[g];
		free_place(i);
		swam[i] = 1; goal[i] = sw; enter_goal[i] = 0; act[i] = A_NONE;
		mode[i] = M_OFF; tx[i] = places[sw].x; tz[i] = places[sw].z; ty[i] = places[sw].y; tyaw[i] = places[sw].yaw;
		return;
	}
	if (job[i] == JOB_SMOKER && P.kind == PL_SHOP) {   // (30 Nov night: his cigarette done, back inside)
		if (cfg.local) { enter_goal[i] = 1; mode[i] = M_OFF; act[i] = A_NONE; tx[i] = P.x; tz[i] = P.z; ty[i] = P.y; tyaw[i] = P.yaw; blocked_t[i] = 0.0f; return; }   // (package B: through the door itself, from beside it)
		act[i] = A_DOOR; enter_goal[i] = 1; stay_t[i] = 1.2f; return;
	}
	// up, and back to the pavement where it left it
	act[i] = A_NONE; mode[i] = M_BACK; tx[i] = bx[i]; tz[i] = bz[i];
	int hh = hint[i]; float ax, ay, az, sx, sz;
	at(segs[seg[i]], u[i], 0.0f, hh, ax, ay, az, sx, sz);
	ty[i] = ay;
	free_place(i);
	goal[i] = -1; route_n[i] = 0;
}

// Somebody already at a place (a park's, a beach's, a bench's) when the player comes: set down there as if he had walked
// from the place's pavement point and arrived; he stays as long as an arrival does and walks back to that point. Not in
// the rain, not at an hour the street is empty, never where the camera looks close by. true = he is there.
bool Crowd::settle(int p) {
	pm::Scope _pm(pm::CROWD_SETTLE);   // (the slow-frame marks, perf_marks.h; 29 Nov drive-cost)
	if (p < 0 || p >= (int)places.size() || occ[p] != -1 || place_off[p]) return false;
	const Place &P = places[p];
	if (P.seg < 0 || P.seg >= (int)segs.size() || rain > 0.5f) return false;
	if (P.kind == PL_BEACH && (hour < 8.0f || hour >= 19.0f)) return false;
	if (rnd() > hour_factor(segs[P.seg].zone)) return false;
	if (!cfg.whole) {
		const float dx = P.x - cam_x, dz = P.z - cam_z, dd = std::sqrt(dx * dx + dz * dz);
		if (dd > cfg.ring_out || dd < 8.0f) return false;
		const bool in_front = (cam_fx != 0.0f || cam_fz != 0.0f) && dx * cam_fx + dz * cam_fz > (cfg.local ? 0.42f : 0.5f) * dd;
		if (in_front && dd < ((tick < 6 || refill > 0) ? 40.0f : (cfg.local ? SEEN_M : cfg.view_r))) return false;   // (package B: 72 m in view)
	}
	if (!free_at(-1, P.x, P.z)) return false;
	const int i = new_row(P.seg, P.u, rnd() < 0.5f ? 1 : -1, 0.0f, 0);
	if (i < 0) return false;
	bx[i] = x[i]; bz[i] = z[i];              // (the pavement point he will walk back to)
	goal[i] = p; occ[p] = id[i]; enter_goal[i] = 0; route_n[i] = 0; only_there[i] = P.only_there ? 1 : 0;
	tx[i] = P.x; tz[i] = P.z; ty[i] = P.y; tyaw[i] = P.yaw;
	move_row(i, P.x, P.z); y[i] = py[i] = P.y;
	yaw[i] = pyaw[i] = P.yaw;
	arrive(i);
	stay_t[i] *= 0.3f + 0.7f * rnd();       // (he came some time ago)
	st.settled++;
	return true;
}

// Somebody comes out of a door (or off a bus, at its door) and walks to the pavement.
void Crowd::come_out(int place, bool from_bus, float dx_, float dz_) {
	if (place < 0 || place >= (int)places.size()) return;
	const Place &P = places[place];
	const float ox = from_bus ? dx_ : P.x, oz = from_bus ? dz_ : P.z;
	if (!cfg.whole) {   // never close in front of the camera
		const float dx = ox - cam_x, dz = oz - cam_z, dd = std::sqrt(dx * dx + dz * dz);
		if (dd > cfg.despawn_r - 10.0f) return;
		if (!from_bus && dd < 35.0f && (cam_fx != 0.0f || cam_fz != 0.0f) && dx * cam_fx + dz * cam_fz > 0.3f * dd) return;
	}
	if (!free_at(-1, ox, oz)) return;
	uint32_t who = 0;   // (30 Nov, cfg.local) out of a shop comes the first who went in (0: somebody new)
	if (cfg.local && !from_bus && P.kind == PL_SHOP && place < (int)shop_look_n.size() && shop_look_n[place] > 0) {
		uint32_t *q = &shop_look[(size_t)place * SHOP_LOOKS];
		who = q[0];
		for (int k = 1; k < shop_look_n[place]; k++) q[k - 1] = q[k];
		shop_look_n[place]--;
	}
	const int i = new_row(P.seg, P.u, rnd() < 0.5f ? 1 : -1, 0.0f, who);
	if (i < 0) return;
	bx[i] = x[i]; bz[i] = z[i]; tx[i] = x[i]; tz[i] = z[i]; ty[i] = y[i];
	move_row(i, ox, oz); y[i] = py[i] = from_bus ? y[i] : P.y;
	mode[i] = M_BACK; v[i] = 0.0f;
	yaw[i] = pyaw[i] = std::atan2(bx[i] - ox, bz[i] - oz);
	if (!from_bus) {   // out of a shop: a moment in its doorway (the door), and one in three carries what he bought
		door_t[i] = 0.9f; act[i] = A_DOOR;
		carry[i] = (places[place].kind == PL_SHOP && rnd() < 0.34f) ? 1 : 0;
	}
	if (from_bus) { st.alighted++; event(E_ALIGHT, id[i], place, 0.0f); } else st.came_out++;
}

// Once a second: shops let people out again (all of them at closing time); a bus lets people off.
void Crowd::doors_step(float h) {
	(void)h;
	if (tick % 20 != 7) return;
	int room = target - walkers_last;
	for (int p : door_cand) {
		if (room <= 0 && shop_open(p) && !cfg.old_spawn) continue;   // (at closing time they all come out)
		if (places[p].kind != PL_SHOP || inside[p] <= 0) continue;
		if (shop_open(p) && rnd() > (float)inside[p] / 90.0f) continue;
		const int before = n_alive;
		come_out(p, false, 0.0f, 0.0f);
		if (n_alive > before) { inside[p]--; room--; }
	}
	if (cfg.local && cfg.jobs && n_base_places >= 0) doors_out();   // (30 Nov) out of church, school, offices, warehouses at their hour
	for (Bus &b : buses) {
		if (!b.on || b.off <= 0) continue;
		const int before = n_alive;
		come_out(b.place, true, b.dx, b.dz);
		if (n_alive > before) b.off--;
	}
}

void Crowd::bus_at(int p_place, bool p_on, float p_door_x, float p_door_z, int p_get_off) {
	for (size_t k = 0; k < buses.size(); k++) {
		if (buses[k].place != p_place) continue;
		if (p_on) { buses[k].dx = p_door_x; buses[k].dz = p_door_z; buses[k].on = 1; }
		else { buses[k] = buses.back(); buses.pop_back(); }
		return;
	}
	if (p_on && p_place >= 0 && p_place < (int)places.size() && places[p_place].kind == PL_BUS && buses.size() < 16)
		buses.push_back(Bus{ p_place, p_door_x, p_door_z, (int16_t)std::max(p_get_off, 0), 1 });
}

void Crowd::bench_off(int p_place, bool p_off) {
	if (p_place >= 0 && p_place < (int)place_off.size()) place_off[p_place] = p_off ? 1 : 0;
}

} // namespace pc

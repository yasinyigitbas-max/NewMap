// Package B of the play test of build R11 (reports/PLAYTEST_R11.md, reports/PLAYTEST_B.md): the crowd's decisions, in
// the game's own setting (the street life cfg.local, the rounds with spots.bin, 200 people at density 3, a player who
// walks a busy pavement with the camera 3.5 m behind him). Included by crowd_test.cpp (sections N-S); alone:
//   CROWD_ONLY=B bash native/tests/run_crowd_test.sh [seed]
//   N. no full body turns round on the spot: the body follows its walker's point as city_crowd_trav.cpp makes it (sets
//      off at 0.15 m/s or 0.4 m behind, faces its smoothed motion plus the gap, turns at most a full turn a second); in any
//      5 s in which the walker moved less than 0.6 m net it must not turn a full circle (360 degrees) (Yasin: "they kept
//      turning s w n e without ever moving forward");
//   O. nobody stands in a doorway: standing within 1.2 m of a door point for more than 3 s without going through it, and
//      no knot of three or more within 2.5 m of a door for 5 s (Yasin: "5 people are waiting in front of the door");
//   P. nobody appears or vanishes in view: set down or taken away within 70 m in front of the camera (not out of or into
//      a door or a bus), and nobody going in at a door vanishes short of its point (Yasin: "people still snap in and out
//      of existance in front of us");
//   Q. a low jet: the people near its path react, walking or standing or in a group (Yasin: "crowds dont react to jet
//      sounds");
//   R. the player running at people: they make way in good time and look at him;
//   S. nobody stands with nothing to do: a group that stands talks (its people chat, face their leader); people standing
//      near the player turn to look at him (Yasin: "these didnt even turn around, no speaking either, just standing still").
#pragma once

#include <map>
#include <string>

// (built against the code before package B with -DCROWD_B_OLD, to show these checks failing there: it has no glances)
#ifndef CROWD_B_OLD
#define B_GLANCE(c, i) ((c)->glance_t[i])
#define B_SGN(c, i) ((c)->side_sgn[i])
#else
#define B_GLANCE(c, i) 0.0f
#define B_SGN(c, i) 0
#endif

namespace crowd_b {

struct Door { float x, z; int place; };
static std::vector<Door> doors_of(const Crowd &c) {
	std::vector<Door> r;
	for (int p = 0; p < (int)c.places.size(); p++) {
		const Place &P = c.places[p];
		bool door = P.kind == PL_SHOP || P.kind == PL_HOME;
		if (P.kind == PL_WORK && (P.sub == W_CHURCH || P.sub == W_SCHOOL || P.sub == W_WAREHOUSE || P.sub == W_LANDMARK || P.sub == W_HOSPITAL)) door = true;
		if (door && (P.x - P.ax) * (P.x - P.ax) + (P.z - P.az) * (P.z - P.az) < 0.5f * 0.5f) door = false;   // (a landmark's spot on the pavement's line itself: no door there)
		if (door) r.push_back(Door{ P.x, P.z, p });
	}
	return r;
}

// a busy pavement (the centre or the promenade, 40 m or more) with the most doors within 60 m
static int busy_pavement(const Crowd &c, const std::vector<Door> &doors) {
	int best = -1, bn = -1;
	for (int k = 0; k < (int)c.segs.size(); k++) {
		const Seg &S = c.segs[k];
		if (S.np < 2 || S.kind != 0 || S.len < 40.0f || (S.zone != 2 && S.zone != 3)) continue;
		int n = 0;
		for (const Door &d : doors) { const float dx = d.x - S.mx, dz = d.z - S.mz; if (dx * dx + dz * dz < 60.0f * 60.0f) n++; }
		if (n > bn) { bn = n; best = k; }
	}
	return best;
}

static float wrapd(float a) { while (a > 3.14159265f) a -= 6.2831853f; while (a < -3.14159265f) a += 6.2831853f; return a; }

struct Track { float dt[100], px[100], pz[100]; int n = 0, at = 0; int id = -1; float last_turner = -100.0f; float bx = 0, bz = 0, qx = 0, qz = 0, wvx = 0, wvz = 0, hd = 0; bool going = false, has_h = false; };

static void run(Crowd *c, const PlaceData &pd, const PlaceData &sd, bool have_spots, uint64_t seed) {
	struct Scene { float hour; int wd; const char *what; };
	static const Scene SC[2] = { { 9.2f, 0, "Monday 9:12 (the office people go in)" }, { 12.5f, 2, "Wednesday 12:30" } };
	long long turners = 0, turner_people = 0, door_stand = 0, door_knots = 0, pops_in = 0, pops_out = 0, short_in = 0, spawns_seen = 0;
	long long door_stand_s = 0;
	double worst_turn = 0.0;
	std::map<std::string, int> kinds;
	std::map<std::string, std::string> kind_id;
	int printed_t = 0, printed_d = 0, printed_p = 0;
	for (int sc = 0; sc < 2; sc++) {
		c->set_places(pd); if (have_spots) c->add_spots(sd);
		c->cfg = Config(); c->cfg.whole = false; c->cfg.max_peds = 200; c->cfg.density = 3.0f; c->cfg.local = true;
		c->cell_ok.clear(); c->cars.clear();
		c->set_time(SC[sc].hour, SC[sc].wd, 6.5f, 19.0f); c->set_rain(0.0f);
		c->reset(seed + 40 + (uint64_t)sc);
		const std::vector<Door> doors = doors_of(*c);
		const int k = busy_pavement(*c, doors);
		if (k < 0) { check(false, "N. a busy pavement to walk"); return; }
		const Seg &S = c->segs[k];
		std::printf("CROWD N-P. %s: the player walks pavement %d (%.0f m, zone %d) at (%.0f, %.0f) to and fro for 8 minutes, the camera 3.5 m behind him\n", SC[sc].what, k, S.len, S.zone, S.mx, S.mz);
		std::vector<Track> tr(MAX_PEDS);
		std::vector<float> door_t(MAX_PEDS * 2, 0.0f);   // per row: seconds standing in a doorway now; [MAX_PEDS + door idx] unused
		std::vector<float> knot_t(doors.size(), 0.0f);
		std::map<int, std::pair<float, float>> was;    // id -> where he was before this step
		std::map<int, int> was_goal;
		double clock = 0.0, us_sum = 0.0, us_worst = 0.0;
		float pu = S.len * 0.5f; int pd_ = 1;
		const int ticks = 8 * 60 * 20;
		for (int t = 0; t < ticks; t++) {
			// the player: 1.4 m/s along the pavement, turning at its ends; the camera behind him, looking his way
			pu += 1.4f * DT * (float)pd_;
			if (pu > S.len - 3.0f) pd_ = -1; else if (pu < 3.0f) pd_ = 1;
			int hh = 0; float plx, ply, plz, tx_, tz_;
			c->at(S, pu, -0.3f * (float)pd_, hh, plx, ply, plz, tx_, tz_);
			const float fx = tx_ * (float)pd_, fz = tz_ * (float)pd_;
			const float cx = plx - fx * 3.5f, cz = plz - fz * 3.5f;
			c->set_player(true, plx, plz, fx * 1.4f, fz * 1.4f);
			c->set_view(cx, cz, fx, fz);
			was.clear(); was_goal.clear();
			for (int i = 0; i < c->hi; i++) if (c->alive[i]) { was[c->id[i]] = { c->x[i], c->z[i] }; was_goal[c->id[i]] = c->enter_goal[i] ? c->goal[i] : -1; }
			const pc::Stats st0 = c->st;
			c->step(DT, clock); clock += DT;
			us_sum += c->st.step_us; us_worst = std::max(us_worst, c->st.step_us);
			auto seen = [&](float x, float z) { const float dx = x - cx, dz = z - cz, dd = std::sqrt(dx * dx + dz * dz); return dd < 70.0f && dx * fx + dz * fz > 0.42f * dd; };
			if (t > 20 * 20) for (const Event &e : c->events) {
				if (e.type == E_SPAWN) {
					const int i = c->find(e.id);
					if (i < 0) continue;
					const bool door_ = c->mode[i] == M_BACK && c->act[i] == A_DOOR;   // (out of a door: he steps out of it)
					if (seen(c->x[i], c->z[i])) { spawns_seen++; if (!door_) { pops_in++; if (printed_p++ < 6) std::printf("CROWD     appeared in view: walker %d at %.1f m, mode %d act %d job %d, %.0f s\n", e.id, std::sqrt((c->x[i] - cx) * (c->x[i] - cx) + (c->z[i] - cz) * (c->z[i] - cz)), (int)c->mode[i], (int)c->act[i], (int)c->job[i], clock); } }
				} else if (e.type == E_DESPAWN) {
					auto it = was.find(e.id);
					if (it == was.end()) continue;
					const float x = it->second.first, z = it->second.second;
					if (!seen(x, z)) continue;
					if (e.aux == 3) {   // went in at a door: he must be on its point
						const int g = was_goal[e.id];
						if (g >= 0) { const float dx = c->places[g].x - x, dz = c->places[g].z - z; if (dx * dx + dz * dz > 0.35f * 0.35f) { short_in++; if (printed_p++ < 6) std::printf("CROWD     went in %.2f m short of the door (place %d kind %d): walker %d\n", std::sqrt(dx * dx + dz * dz), g, (int)c->places[g].kind, e.id); } }
						continue;
					}
					if (e.aux == 6) continue;   // (on a bus)
					pops_out++;
					if (printed_p++ < 6) std::printf("CROWD     vanished in view: walker %d (why %d) at %.1f m, %.0f s\n", e.id, e.aux, std::sqrt((x - cx) * (x - cx) + (z - cz) * (z - cz)), clock);
				}
			}
			c->events.clear();
			(void)st0;
			if (const char *tw = std::getenv("CROWD_B_TRACE")) if (sc == 0 && clock < (std::getenv("CROWD_B_T1") ? std::atof(std::getenv("CROWD_B_T1")) : 18.0)) {   // (one walker's history: CROWD_B_TRACE=id)
				const int i = c->find(std::atoi(tw));
				if (i >= 0) std::printf("TRACE %.2f id %d x %.3f z %.3f u %.2f ls %.3f dir %d v %.2f mode %d st %d why %d side_t %.2f side_goal %.2f sgn %d held %.2f still %.1f thin %d seg %d\n", clock, c->id[i], c->x[i], c->z[i], c->u[i], c->ls[i], (int)c->dir[i], c->v[i], (int)c->mode[i], (int)c->state[i], (int)c->why[i], c->side_t[i], c->side_goal[i], (int)B_SGN(c, i), c->blocked_t[i], c->still_t[i], (int)c->thin[i], c->seg[i]);
			}
			// N: what each full body faces. The body (city_crowd_trav.cpp) follows its walker's point: it sets off when the
			// point moves faster than 0.15 m/s or is 0.4 m away, faces its smoothed motion plus 1.2 x the gap, stops when both
			// are small. That is modelled here step by step; over any 5 s in which the walker moved less than 0.6 m net, the
			// way the body faced must not turn through more than 270 degrees.
			for (int i = 0; i < c->hi; i++) {
				Track &T = tr[i];
				if (!c->alive[i] || c->mode[i] == M_BODY || c->mode[i] == M_HELD) { T.n = 0; T.id = -1; continue; }
				if (T.id != c->id[i]) { T = Track(); T.id = c->id[i]; T.bx = T.qx = c->x[i]; T.bz = T.qz = c->z[i]; }
				const float rvx = (c->x[i] - T.qx) / DT, rvz = (c->z[i] - T.qz) / DT;
				T.qx = c->x[i]; T.qz = c->z[i];
				const float al_ = (rvx * rvx + rvz * rvz) > 3.5f * 3.5f ? 0.0f : 0.58f;   // (a jump: not motion)
				T.wvx += (rvx * (al_ > 0.0f ? 1.0f : 0.0f) - T.wvx) * (al_ > 0.0f ? al_ : 1.0f); T.wvz += (rvz * (al_ > 0.0f ? 1.0f : 0.0f) - T.wvz) * (al_ > 0.0f ? al_ : 1.0f);
				const float gx = c->x[i] - T.bx, gz = c->z[i] - T.bz, gd = std::sqrt(gx * gx + gz * gz);
				if (gd > 6.0f) { T.bx = c->x[i]; T.bz = c->z[i]; }
				const float wsp = std::sqrt(T.wvx * T.wvx + T.wvz * T.wvz);
				if (!T.going && (wsp > 0.15f || gd > 0.4f)) T.going = true;
				if (T.going && wsp < 0.05f && gd < 0.12f) T.going = false;
				float dturn = 0.0f;
				if (T.going) {
					float wx = T.wvx + gx * 1.2f, wz = T.wvz + gz * 1.2f;
					const float sp = std::sqrt(wx * wx + wz * wz);
					if (sp > 2.3f) { wx *= 2.3f / sp; wz *= 2.3f / sp; }
					T.bx += wx * DT; T.bz += wz * DT;
					// (the body turns toward that at most 6 rad/s, about a full turn a second: a one-step jolt of its walker's
					// point at a bend of the pavement's line is not a turn of the body)
					if (sp > 0.02f) { const float hd = std::atan2(wx, wz); if (T.has_h) { const float tt = std::max(-0.3f, std::min(0.3f, wrapd(hd - T.hd))); dturn = std::fabs(tt); T.hd = wrapd(T.hd + tt); } else T.hd = hd; T.has_h = true; }
				}
				T.dt[T.at] = dturn; T.px[T.at] = c->x[i]; T.pz[T.at] = c->z[i];
				T.at = (T.at + 1) % 100; if (T.n < 100) T.n++;
				if (const char *tw2 = std::getenv("CROWD_B_TRACE")) if (c->id[i] == std::atoi(tw2) && sc == 0 && clock < 31.0) std::printf("MODEL %.2f going %d gd %.3f wsp %.3f dturn %.1f hd %.0f\n", clock, (int)T.going, gd, wsp, dturn * 57.3f, T.hd * 57.3f);
				if (T.n < 100 || t % 5 != 4) continue;
				const int o = T.at, nw = (T.at + 99) % 100;
				const float net = std::sqrt((T.px[nw] - T.px[o]) * (T.px[nw] - T.px[o]) + (T.pz[nw] - T.pz[o]) * (T.pz[nw] - T.pz[o]));
				if (net > 0.6f) continue;
				float turn = 0.0f;
				for (int q = 0; q < 100; q++) turn += T.dt[q];
				if (turn > 6.2832f) {
					turners++;
					{ char key[64]; std::snprintf(key, sizeof(key), "mode %d state %d why %d act %d", (int)c->mode[i], (int)c->state[i], (int)c->why[i], (int)c->act[i]); kinds[key]++; if (!kind_id.count(key)) kind_id[key] = std::to_string(c->id[i]) + (sc ? " (Wed)" : " (Mon)") + " at " + std::to_string((int)clock) + " s"; }
					if (clock - T.last_turner > 5.0) { if (T.last_turner < -50.0f) turner_people++; T.last_turner = (float)clock; }
					worst_turn = std::max(worst_turn, (double)turn);
					if (printed_t++ < 8) std::printf("CROWD     turns on the spot: walker %d at %.0f s, %.2f m net in 5 s, his body turned %.0f deg; mode %d state %d why %d act %d job %d party %d (leader row %d), held %.1f s\n",
							c->id[i], clock, net, turn * 57.3f, (int)c->mode[i], (int)c->state[i], (int)c->why[i], (int)c->act[i], (int)c->job[i], c->party[i], (int)c->leader[i], c->blocked_t[i]);
				}
			}
			// O: doorways, every second
			if (t % 20 == 19) {
				for (size_t q = 0; q < doors.size(); q++) {
					const Door &D = doors[q];
					const float ddx = D.x - cx, ddz = D.z - cz;
					if (ddx * ddx + ddz * ddz > 80.0f * 80.0f) continue;
					int near_ = 0;
					for (int i = 0; i < c->hi; i++) {
						if (!c->alive[i] || (c->flags[i] & F_HIDDEN)) continue;
						const float dx = c->x[i] - D.x, dz = c->z[i] - D.z, d2 = dx * dx + dz * dz;
						if (d2 < 2.5f * 2.5f && c->v[i] < 0.1f) near_++;
						if (d2 > 1.2f * 1.2f) continue;
						const bool through = c->act[i] == A_DOOR && (c->enter_goal[i] || c->door_t[i] > 0.0f);
						if (c->v[i] < 0.1f && !through) {
							door_t[i] += 1.0f;
							if (door_t[i] > 3.0f) { door_stand_s++; if (door_t[i] < 4.5f) { door_stand++; if (printed_d++ < 8) std::printf("CROWD     stands in a doorway (place %d kind %d sub %d): walker %d mode %d act %d job %d goal %d enter %d, %.0f s\n", D.place, (int)c->places[D.place].kind, (int)c->places[D.place].sub, c->id[i], (int)c->mode[i], (int)c->act[i], (int)c->job[i], c->goal[i], (int)c->enter_goal[i], clock); } }
						} else door_t[i] = 0.0f;
					}
					if (near_ >= 3) { knot_t[q] += 1.0f; if (knot_t[q] == 5.0f) { door_knots++; if (printed_d++ < 8) std::printf("CROWD     a knot of %d at a door (place %d kind %d sub %d), %.0f s\n", near_, D.place, (int)c->places[D.place].kind, (int)c->places[D.place].sub, clock); } }
					else knot_t[q] = 0.0f;
				}
				for (int i = 0; i < c->hi; i++) if (!c->alive[i]) door_t[i] = 0.0f;
			}
		}
		std::printf("CROWD     %d appeared, %d out of a door, %d went in, %d left; turns on the spot so far %lld (people %lld), doorway standers %lld, door knots %lld; the crowd's step %.4f ms on average (%.3f at worst)\n",
				c->st.spawned, c->st.came_out, c->st.went_in, c->st.despawned, turners, turner_people, door_stand, door_knots, us_sum / (double)ticks / 1000.0, us_worst / 1000.0);
	}
	{ std::vector<std::pair<int, std::string>> kv; for (auto &q : kinds) kv.push_back({ -q.second, q.first }); std::sort(kv.begin(), kv.end());
	  for (size_t q = 0; q < kv.size() && q < 8; q++) std::printf("CROWD     turners by what they were doing: %s: %d (the first: walker %s)\n", kv[q].second.c_str(), -kv[q].first, kind_id[kv[q].second].c_str()); }
	std::snprintf(line, sizeof(line), "N. no full body turns round on the spot (its walker moved under 0.6 m in 5 s, the body turned a full circle, 360 deg): %lld person-moments, %lld people, worst %.0f deg", turners, turner_people, worst_turn * 57.3);
	check(turners == 0, line);
	std::snprintf(line, sizeof(line), "O. nobody stands in a doorway over 3 s without going through (%lld people, %lld s), no knot of 3 at a door for 5 s (%lld)", door_stand, door_stand_s, door_knots);
	check(door_stand == 0 && door_knots == 0, line);
	std::snprintf(line, sizeof(line), "P. nobody appears (%lld) or vanishes (%lld) within 70 m in view, nobody goes in short of a door (%lld); (%lld appeared in view out of a door)", pops_in, pops_out, short_in, spawns_seen - pops_in);
	check(pops_in == 0 && pops_out == 0 && short_in == 0, line);

	// ---- Q: a low jet over the busy pavement at noon; R: the player runs along it; S: groups that stand, people near him
	{
		c->set_places(pd); if (have_spots) c->add_spots(sd);
		c->cfg = Config(); c->cfg.whole = false; c->cfg.max_peds = 200; c->cfg.density = 3.0f; c->cfg.local = true;
		c->cell_ok.clear(); c->cars.clear();
		c->set_time(12.5f, 2, 6.5f, 19.0f); c->set_rain(0.0f);
		c->reset(seed + 50);
		const std::vector<Door> doors = doors_of(*c);
		const int k = busy_pavement(*c, doors);
		const Seg &S = c->segs[k];
		double clock = 0.0;
		int hh = 0; float plx, ply, plz, tx_, tz_;
		c->at(S, S.len * 0.5f, 0.0f, hh, plx, ply, plz, tx_, tz_);
		c->set_player(true, plx + tz_ * 3.0f, plz - tx_ * 3.0f, 0.0f, 0.0f);   // (he stands off the pavement's line, out of the way)
		c->set_view(plx - tx_ * 3.5f, plz - tz_ * 3.5f, tx_, tz_);
		for (int t = 0; t < 120 * 20; t++) { c->step(DT, clock); clock += DT; c->events.clear(); }
		// Q: the jet as CitySky calls it (CityCrowd::sky_look_up: the camera's point, 60 m, its way)
		int near_n = 0, near_walk = 0, near_stand = 0;
		std::vector<int> ids; std::vector<uint8_t> act0, face0;
		for (int i = 0; i < c->hi; i++) {
			if (!c->alive[i] || (c->flags[i] & F_HIDDEN) || c->mode[i] == M_BODY) continue;
			const float dx = c->x[i] - plx, dz = c->z[i] - plz;
			if (dx * dx + dz * dz > 100.0f * 100.0f) continue;
			ids.push_back(c->id[i]); act0.push_back(c->act[i]); face0.push_back((c->flags[i] & F_FACE) ? 1 : 0);
			near_n++;
			if (c->mode[i] == M_LINE && c->state[i] == ST_WALK) near_walk++; else near_stand++;
		}
		c->look_up(plx, plz, 60.0f, tx_ * 200.0f, tz_ * 200.0f);
		int reacted = 0, r_walk = 0, r_stand = 0;
		std::vector<uint8_t> did(ids.size(), 0);
		for (int t = 0; t < 30; t++) {
			c->step(DT, clock); clock += DT; c->events.clear();
			for (size_t q = 0; q < ids.size(); q++) {
				const int i = c->find(ids[q]);
				if (i < 0 || did[q]) continue;
				const int a = c->act[i];
				const bool looks = a == A_STARE || a == A_DUCK || a == A_FILM || a == A_CALL || ((c->flags[i] & F_FACE) && !face0[q]) || B_GLANCE(c, i) > 0.0f;
				if (looks) did[q] = 1;
			}
		}
		for (size_t q = 0; q < ids.size(); q++) if (did[q]) reacted++;
		(void)r_walk; (void)r_stand;
		std::snprintf(line, sizeof(line), "Q. a low jet over the busy pavement: %d of %d people within 100 m react within 1.5 s (%d of them were walking, %d standing, sitting, at work or in a group)", reacted, near_n, near_walk, near_stand);
		check(near_n > 20 && reacted * 10 >= near_n * 7, line);
		for (int t = 0; t < 30 * 20; t++) { c->step(DT, clock); clock += DT; c->events.clear(); }
		// R: the player runs along the pavement at 5 m/s: who is ahead of him in his way makes way in good time and looks
		int met = 0, early = 0, looked = 0, close_ = 0;
		{
			std::map<int, int> state_;   // id -> 0 not yet, 1 was in his way 6 m ahead, 2 counted
			std::map<int, bool> lk, cl_, cc_;
			int pr_ = 0;
			float pu = 3.0f;
			while (pu < S.len - 3.0f) {
				pu += 5.0f * DT;
				int h2 = 0; float px_, py_, pz_, ax_, az_;
				c->at(S, pu, -0.2f, h2, px_, py_, pz_, ax_, az_);
				c->set_player(true, px_, pz_, ax_ * 5.0f, az_ * 5.0f);
				c->set_view(px_ - ax_ * 3.5f, pz_ - az_ * 3.5f, ax_, az_);
				c->step(DT, clock); clock += DT; c->events.clear();
				for (int i = 0; i < c->hi; i++) {
					if (!c->alive[i] || c->mode[i] == M_BODY || (c->flags[i] & F_HIDDEN)) continue;
					const float dx = c->x[i] - px_, dz = c->z[i] - pz_;
					const float al = dx * ax_ + dz * az_, sd = std::fabs(dx * az_ - dz * ax_);
					int &s_ = state_[c->id[i]];
					if (s_ == 0 && al > 5.0f && al < 7.0f && sd < 0.5f && c->mode[i] != M_STAY) s_ = 1;
					if (s_ == 1) {
						if ((c->flags[i] & F_FACE) || c->act[i] == A_STARE || B_GLANCE(c, i) > 0.0f) lk[c->id[i]] = true;
						if (al < 0.0f) {
							met++; s_ = 2;
							if (lk[c->id[i]]) looked++;
						}
						if (al > 0.0f && al < 1.0f && s_ == 1 && !cl_[c->id[i]]) {
							cl_[c->id[i]] = true;
							const Seg &Sw = c->segs[c->seg[i]];
							const float ew = std::max(Sw.hw - RAD, 0.10f);
							const float away = (c->x[i] - px_) * az_ - (c->z[i] - pz_) * ax_;   // (+: to his left)
							(void)away;
							if (sd > 0.45f || (c->mode[i] == M_LINE && std::fabs(c->ls[i]) >= ew - 0.02f)) early++;   // (clear of him, or as far to the side as the pavement goes)
							else if (pr_++ < 6) std::printf("CROWD     in the runner's way a metre before him: walker %d, %.2f m off his line; mode %d state %d why %d act %d, party %d (leader row %d), %.2f beside its line (half width %.2f), speed %.2f, held %.1f s\n",
									c->id[i], sd, (int)c->mode[i], (int)c->state[i], (int)c->why[i], (int)c->act[i], c->party[i], (int)c->leader[i], c->ls[i], c->segs[c->seg[i]].hw, c->v[i], c->blocked_t[i]);
						}
						if (al > -0.5f && al < 1.0f && std::sqrt(dx * dx + dz * dz) < 0.6f && !cc_[c->id[i]]) { cc_[c->id[i]] = true; close_++; }
					}
				}
			}
		}
		std::snprintf(line, sizeof(line), "R. the player runs along it: of %d people in his way 6 m ahead, %d were clear of his line (0.45 m, or at the pavement's edge) a metre before him, %d looked at him, %d came within 0.6 m", met, early, looked, close_);
		check(met >= 3 && early * 10 >= met * 8 && looked * 2 >= met, line);
		// S: for 3 minutes, groups that stand and people standing near the player (who stands still beside the pavement)
		c->set_player(true, plx + tz_ * 1.2f, plz - tx_ * 1.2f, 0.0f, 0.0f);
		long long f_idle = 0, f_stand = 0;
		int near_seen = 0, near_looked = 0;
		std::map<int, float> near_t; std::map<int, bool> near_lk;
		for (int t = 0; t < 180 * 20; t++) {
			c->step(DT, clock); clock += DT; c->events.clear();
			if (t % 10 != 0) continue;
			for (int i = 0; i < c->hi; i++) {
				if (!c->alive[i] || c->mode[i] != M_FOLLOW || c->leader[i] < 0) continue;
				const int L = c->leader[i];
				const bool stands = c->mode[L] == M_STAY || (c->mode[L] == M_LINE && c->state[L] == ST_PAUSE);
				if (!stands || c->v[i] > 0.1f || c->tier[i] != TIER_FULL) continue;
				if (c->mode[L] == M_STAY && c->act[L] != A_NONE && c->act[L] != A_WAIT && c->act[L] != A_WORK) continue;   // (sitting, drinking, lying: they keep him company quietly)
				f_stand++;
				if (c->act[i] == A_NONE) f_idle++;
			}
			const float ppx = plx + tz_ * 1.2f, ppz = plz - tx_ * 1.2f;
			for (int i = 0; i < c->hi; i++) {
				if (!c->alive[i] || c->mode[i] == M_BODY) continue;
				const float dx = ppx - c->x[i], dz = ppz - c->z[i], d2 = dx * dx + dz * dz;
				const bool stands = c->v[i] < 0.05f && (c->mode[i] == M_LINE || c->mode[i] == M_FOLLOW || (c->mode[i] == M_STAY && c->act[i] != A_SIT && c->act[i] != A_GSIT && c->act[i] != A_LIE_BACK && c->act[i] != A_LIE_FRONT && c->act[i] != A_DRINK));
				if (d2 < 3.0f * 3.0f && stands) {
					float &tt = near_t[c->id[i]];
					tt += 0.5f;
					if (tt == 2.0f) near_seen++;
					const float face = std::fabs(wrapd(std::atan2(dx, dz) - c->yaw[i]));
					if (tt >= 1.5f && face < 0.8f && !near_lk[c->id[i]]) { near_lk[c->id[i]] = true; if (tt <= 6.0f) near_looked++; }
				} else near_t[c->id[i]] = 0.0f;
			}
		}
		// ... and four people set down standing round the player (2 m off), each facing his own way: within 3 s each must
		// have turned to look at him
		{
			const float ppx = plx + tz_ * 1.2f, ppz = plz - tx_ * 1.2f;
			int ids4[4], n4 = 0;
			for (int q = 0; q < 4; q++) {
				const float a = 0.5f + 1.57f * (float)q;
				const int w = c->place_walker(ppx + std::sin(a) * 2.0f, ppz + std::cos(a) * 2.0f, 0);
				const int wr = w > 0 ? c->find(w) : -1;
				if (wr >= 0) c->flags[wr] &= (uint8_t)~F_SCRIPT;   // (an ordinary person who stopped there, not one the game holds)
				if (w > 0 && c->stay(w, 8.0f)) ids4[n4++] = w;
			}
			int turned4[4] = { 0, 0, 0, 0 };
			for (int t = 0; t < 60; t++) {
				c->step(DT, clock); clock += DT; c->events.clear();
				for (int q = 0; q < n4; q++) {
					const int i = c->find(ids4[q]);
					if (i < 0) continue;
					const float dx = ppx - c->x[i], dz = ppz - c->z[i];
					if (dx * dx + dz * dz < 3.2f * 3.2f && std::fabs(wrapd(std::atan2(dx, dz) - c->yaw[i])) < 0.6f) turned4[q] = 1;
				}
			}
			int t4 = 0; for (int q = 0; q < n4; q++) t4 += turned4[q];
			near_seen += n4; near_looked += t4;
			std::printf("CROWD     four set down standing round the player: %d of %d turned to look at him within 3 s\n", t4, n4);
		}
		std::snprintf(line, sizeof(line), "S. a group standing: its people do something (talk) %lld of %lld half-seconds idle; people standing within 3 m of the player 2 s or more: %d, %d of them turned to look at him", f_idle, f_stand, near_seen, near_looked);
		check((f_stand == 0 || f_idle * 10 <= f_stand) && (near_seen == 0 || near_looked * 2 >= near_seen), line);
	}
	c->set_places(pd);
}

} // namespace crowd_b

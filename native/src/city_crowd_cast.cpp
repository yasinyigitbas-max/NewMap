// The crowd's cast (29 Nov): which of the new bodies a walker is. Yasin, 29 Nov: "npcs should belong to some zones",
// "worn people are on the beach instead of people in bikini or tourists", "hookers should appear only at specific
// times". The roles (where each body may be seen, and when) are data: characters/meshy_far/npc_roles.json, made by
// tools/city/traffic/make_npc_roles.py from the cast list the bodies were made from. A walker is cast ONCE, the first
// time anything asks (he is drawn or given a near body), from the bodies of his sex whose role fits where he is and
// the hour; the same walker keeps that body near and far.
#include "city_crowd.h"
#include "ped_crowd.h"

#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/json.hpp>
#include <godot_cpp/variant/utility_functions.hpp>

using namespace godot;

namespace {
// the contexts (bits), as the roles file names them
const char *const CTX[] = { "quiet", "ordinary", "busy", "promenade", "main", "beach", "park", "beggar", "night_corner", "police", "medical", "navy",
	// (30 Nov) the rounds' bodies (tools/city/traffic/make_npc_roles.py)
	"job_sweeper", "job_courier", "job_lifeguard", "job_mechanic", "job_worker", "job_vendor", "job_guard", "job_tourist", "job_dancer", "job_mime",
	"job_student", "job_office", "job_elderly", "job_staff", "job_parent", "job_rough", "job_hobo", "job_beggar" };
enum { C_BEACH = 5, C_PARK = 6, C_BEG = 7, C_NIGHT = 8, C_POLICE = 9, C_MEDICAL = 10, C_NAVY = 11,
	C_SWEEPER = 12, C_COURIER = 13, C_LIFEGUARD = 14, C_MECHANIC = 15, C_WORKER = 16, C_VENDOR = 17, C_GUARD = 18, C_TOURIST = 19, C_DANCER = 20, C_MIME = 21,
	C_STUDENT = 22, C_OFFICE = 23, C_ELDERLY = 24, C_STAFF = 25, C_PARENT = 26, C_ROUGH = 27, C_HOBO = 28, C_BEGGAR = 29, C_N = 30 };
const uint32_t STREETS = 0x1Fu;
bool in_hours(float h, float from, float to) {
	if (to - from >= 24.0f) return true;
	return from <= to ? (h >= from && h < to) : (h >= from || h < to);
}
} // namespace

void CityCrowd::cast_load() {
	cast_loaded = true;
	for (int k = 0; k < 1024; k++) { cast_row_id[k] = -1; cast_row[k] = -1; }
	cast_roles.clear();
	const Variant v = JSON::parse_string(FileAccess::get_file_as_string(far_new_dir + String("npc_roles.json")));
	if (v.get_type() != Variant::DICTIONARY) { UtilityFunctions::push_warning("CityCrowd: characters/meshy_far/npc_roles.json missing: the new bodies are cast by sex only"); return; }
	const Dictionary d = v;
	const Array keys = d.keys();
	for (int k = 0; k < keys.size(); k++) {
		const Dictionary r = d[keys[k]];
		CastRole c;
		c.id = keys[k];
		c.female = (bool)r.get("female", false) ? 1 : 0;
		c.from = (float)(double)r.get("from", 0.0); c.to = (float)(double)r.get("to", 24.0);
		const Array w = r.get("where", Array());
		for (int j = 0; j < w.size(); j++) for (int b = 0; b < C_N; b++) if (String(w[j]) == String(CTX[b])) c.where |= 1u << b;
		for (size_t f = 0; f < far_new_ids.size(); f++) if (far_new_ids[f] == c.id) c.far = (int)f;
		cast_roles.push_back(c);
	}
}

// Where walker i is, as the roles name it: a uniform's service; a resident's place; a party of sailors; the beach he is
// going to or is at (nothing else); a park (and its street); else the street's zone.
uint32_t CityCrowd::cast_ctx(int i) const {
	if (!uniforms.empty()) {
		const int ut = uniform_of(crowd->id[i]);
		if (ut == 2) return 1u << C_POLICE;
		if (ut == 3) return 1u << C_MEDICAL;
	}
	const int g = crowd->goal[i];
	const int gk = g >= 0 && g < (int)crowd->places.size() ? (int)crowd->places[g].kind : -1;
	if (crowd->flags[i] & pc::F_RESIDENT) return 1u << (gk == pc::PL_NIGHT ? C_NIGHT : C_BEG);
	if (const uint32_t jc = job_ctx(i)) return jc;   // (30 Nov) one with a round (or of a tourists' group): his round's body
	if (crowd->pkind[i] == pc::PK_SAILORS) return 1u << C_NAVY;
	if (gk == pc::PL_BEACH || gk == pc::PL_SWIM) return 1u << C_BEACH;
	const int s = crowd->seg[i];
	const uint32_t zone = s >= 0 && s < (int)crowd->segs.size() ? 1u << std::min(std::max((int)crowd->segs[s].zone, 0), 4) : 1u << 1;
	if (gk == pc::PL_PARK) return zone | (1u << C_PARK);
	return zone;
}

// (30 Nov) The body of one with a round: the cast's roles for it (a sweeper's, a courier's ...); a gardener, a parent and
// churchgoers also from the street's people (the zone's bits added).
uint32_t CityCrowd::job_ctx(int i) const {
	const int L = crowd->leader[i];
	const int r = (L >= 0 && L < crowd->hi && crowd->alive[L]) ? L : i;
	const int s = crowd->seg[r];
	const uint32_t zone = s >= 0 && s < (int)crowd->segs.size() ? 1u << std::min(std::max((int)crowd->segs[s].zone, 0), 4) : 1u << 1;
	// (30 Nov, package B) a round's companion (the tourist's partner, the second missionary) is one of the street's people:
	// the rounds have one body a sex, and a tourist couple were two of the same man (Yasin: "carbon copy npcs")
	if (r != i && crowd->job[r] != pc::JOB_NONE && crowd->job[r] != pc::JOB_PATROL && crowd->job[r] != pc::JOB_GOER) return zone;
	switch (crowd->job[r]) {
		case pc::JOB_HOBO: return 1u << C_HOBO;
		case pc::JOB_BEGGAR: return 1u << C_BEGGAR;
		case pc::JOB_SWEEPER: return 1u << C_SWEEPER;
		case pc::JOB_DANCER: return 1u << C_DANCER;
		case pc::JOB_MIME: return 1u << C_MIME;
		case pc::JOB_COURIER: case pc::JOB_POSTMAN: return 1u << C_COURIER;
		case pc::JOB_LIFEGUARD: return 1u << C_LIFEGUARD;
		case pc::JOB_GARDENER: return 1u << C_ELDERLY;
		case pc::JOB_PARENT: return 1u << C_PARENT;
		case pc::JOB_MECHANIC: case pc::JOB_ATTENDANT: return 1u << C_MECHANIC;
		case pc::JOB_WORKER: return 1u << C_WORKER;
		case pc::JOB_VENDOR: return 1u << C_VENDOR;
		case pc::JOB_GUARD: return 1u << C_GUARD;
		case pc::JOB_TOURIST: return 1u << C_TOURIST;
		case pc::JOB_LINEMAN: case pc::JOB_SEWER: case pc::JOB_PAINTER: case pc::JOB_GROUNDS: return 1u << C_WORKER;
		case pc::JOB_MEDIC: return 1u << C_MEDICAL;
		case pc::JOB_PATROL: return 1u << C_POLICE;
		case pc::JOB_WINDOWS: return 1u << C_SWEEPER;
		case pc::JOB_SMOKER: return 1u << C_STAFF;
		case pc::JOB_MISSIONARY: return 1u << C_OFFICE;
		case pc::JOB_FLYER: return 1u << C_STUDENT;
		case pc::JOB_RANTER: return 1u << C_ROUGH;
		case pc::JOB_GOER: {
			static const uint32_t G[4] = { (1u << C_ELDERLY) | (1u << C_OFFICE) | (1u << C_PARENT), (1u << C_STUDENT), (1u << C_OFFICE), (1u << C_WORKER) };   // (church: the old, the office people, the parents)
			const int g = std::min(std::max((int)crowd->job_n[r], 0), 3);
			(void)zone;
			return G[g];
		}
		default: return 0;
	}
}

// (30 Nov) Which sexes the cast has for each round: a round of one sex only sets the sex of the one who takes it
// (Crowd::job_set), so that he gets a body of his round and the voice of his sex.
void CityCrowd::job_sexes() {
	if (!cast_loaded) cast_load();
	for (int j = 1; j < pc::JOB_N; j++) {
		// (the context of a round, as job_ctx gives it for one alone; a goer by his commonest destination, the office)
		static const uint32_t ZONES = 0x1Fu;
		uint32_t ctx = 0;
		switch (j) {
			case pc::JOB_HOBO: ctx = 1u << C_HOBO; break;
			case pc::JOB_BEGGAR: ctx = 1u << C_BEGGAR; break;
			case pc::JOB_GARDENER: ctx = 1u << C_ELDERLY; break;
			case pc::JOB_PARENT: ctx = 1u << C_PARENT; break;
			case pc::JOB_SMOKER: ctx = 1u << C_STAFF; break;
			case pc::JOB_MISSIONARY: ctx = 1u << C_OFFICE; break;
			case pc::JOB_FLYER: ctx = 1u << C_STUDENT; break;
			case pc::JOB_RANTER: ctx = 1u << C_ROUGH; break;
			case pc::JOB_SWEEPER: ctx = 1u << C_SWEEPER; break;
			case pc::JOB_DANCER: ctx = 1u << C_DANCER; break;
			case pc::JOB_MIME: ctx = 1u << C_MIME; break;
			case pc::JOB_COURIER: case pc::JOB_POSTMAN: ctx = 1u << C_COURIER; break;
			case pc::JOB_LIFEGUARD: ctx = 1u << C_LIFEGUARD; break;
			case pc::JOB_MECHANIC: case pc::JOB_ATTENDANT: ctx = 1u << C_MECHANIC; break;
			case pc::JOB_WORKER: ctx = 1u << C_WORKER; break;
			case pc::JOB_VENDOR: ctx = 1u << C_VENDOR; break;
			case pc::JOB_GUARD: ctx = 1u << C_GUARD; break;
			case pc::JOB_TOURIST: ctx = 1u << C_TOURIST; break;
			case pc::JOB_LINEMAN: case pc::JOB_SEWER: case pc::JOB_PAINTER: case pc::JOB_GROUNDS: ctx = 1u << C_WORKER; break;
			case pc::JOB_MEDIC: ctx = 1u << C_MEDICAL; break;
			case pc::JOB_PATROL: ctx = 1u << C_POLICE; break;
			case pc::JOB_WINDOWS: ctx = 1u << C_SWEEPER; break;
			default: ctx = ZONES; break;
		}
		uint8_t m = 0;
		for (const CastRole &c : cast_roles) if (c.where & ctx) m |= c.female ? 2 : 1;
		crowd->cfg.job_sex[j] = m == 1 || m == 2 ? m : 0;
	}
}

int CityCrowd::cast_of(int i) {
	if (!cast_loaded) cast_load();
	if (cast_roles.empty() || !crowd || i < 0 || i >= 1024) return -1;
	if (cast_row_id[i] == crowd->id[i] && !(cast_prov[i] && (crowd->goal[i] != -1 || (crowd->flags[i] & pc::F_RESIDENT)))) return cast_row[i];
	const uint32_t h = crowd->look[i];
	const int female = (h >> 3) & 1u;
	const uint32_t ctx = cast_ctx(i);
	const float hour = crowd->hour;
	// the roles that fit: his sex, where he is, the hour; failing that, where he is at any hour (a beach at night);
	// failing that, anybody of his sex who may walk a street (never a role kept for a place or a uniform)
	// (30 Nov, play test R11 package B, Yasin: "carbon copy npcs everywhere there were more of that tourist and guy in
	// different color variants all over that pavement") of the roles that fit, the one LEAST USED within 50 m of him (people
	// already cast; his own group counts a hundred), ties in the order of his own hash (with nobody near: the same role as
	// before). A round's companion (the tourist's partner, the second missionary) whose round has only that one body takes
	// a body of the street instead (pass 3).
	const float px = crowd->x[i], pz = crowd->z[i];
	const int my_party = crowd->party[i];
	auto near_use = [&](int k) {
		int n = 0;
		for (int j = 0; j < crowd->hi && j < 1024; j++) {
			if (j == i || !crowd->alive[j] || cast_row_id[j] != crowd->id[j] || cast_row[j] != k) continue;
			if (my_party != 0 && crowd->party[j] == my_party) { n += 100; continue; }
			const float dx = crowd->x[j] - px, dz = crowd->z[j] - pz;
			if (dx * dx + dz * dz < 50.0f * 50.0f) n++;
		}
		return n;
	};
	const int L = crowd->leader[i];
	const bool companion = L >= 0 && L != i && L < crowd->hi && crowd->job[L] != pc::JOB_NONE;
	const int s_ = crowd->seg[i];
	const uint32_t zone_ctx = s_ >= 0 && s_ < (int)crowd->segs.size() ? 1u << std::min(std::max((int)crowd->segs[s_].zone, 0), 4) : 1u << 1;
	int pick = -1, best = 1 << 30;
	for (int pass = 0; pass < 4; pass++) {
		if (pass < 3 && pick >= 0) continue;
		if (pass == 3 && !(companion && pick >= 0 && best / 64 >= 100)) break;
		auto fits = [&](const CastRole &c) {
			if (c.female != female) return false;
			if (pass == 3) return (c.where & zone_ctx) != 0;
			const bool f = pass < 2 ? (c.where & ctx) != 0 : (c.where & STREETS) != 0;
			return f && (pass > 0 || in_hours(clk::hour, c.from, c.to));
		};
		int n = 0;
		for (const CastRole &c : cast_roles) if (fits(c)) n++;
		if (n == 0) continue;
		const int start = (int)((h >> 4) % (uint32_t)n);
		int q = 0;
		for (int k = 0; k < (int)cast_roles.size(); k++) {
			if (!fits(cast_roles[k])) continue;
			const int score = near_use(k) * 64 + (q - start + n) % n;   // (fewest near first; then his hash's order)
			q++;
			if (score < best) { best = score; pick = k; }
		}
	}
	// (not for good before he has chosen where he goes: one who appears and then makes for the beach is a beach goer;
	// package B: kept meanwhile, so that the people cast near him see it, and cast once more when he has chosen)
	cast_row_id[i] = crowd->id[i]; cast_row[i] = (int16_t)pick;
	cast_prov[i] = (crowd->goal[i] != -1 || (crowd->flags[i] & pc::F_RESIDENT)) ? 0 : 1;
	return pick;
}

String CityCrowd::get_cast_of(int p_walker) {
	if (!crowd) return String();
	const int i = crowd->find(p_walker);
	const int r = i >= 0 ? cast_of(i) : -1;
	return r >= 0 ? cast_roles[(size_t)r].id : String();
}

// Every walker's cast and the rules it must keep: his sex; somebody going to or at the beach is cast from the beach's
// roles; the roles kept for a place (a beggar's spot, a night corner) or a uniform are nobody else's.
void CityCrowd::cast_stats(Dictionary &d) {
	if (!crowd) return;
	if (!cast_loaded) cast_load();
	Dictionary roles;
	int wrong_sex = 0, wrong_beach = 0, wrong_kept = 0, cast_n = 0;
	const uint32_t KEPT = (1u << C_BEG) | (1u << C_NIGHT) | (1u << C_POLICE) | (1u << C_MEDICAL);
	for (int i = 0; i < crowd->hi; i++) {
		if (!crowd->alive[i]) continue;
		const int r = cast_of(i);
		if (r < 0) continue;
		const CastRole &c = cast_roles[(size_t)r];
		cast_n++;
		roles[c.id] = (int)roles.get(c.id, 0) + 1;
		const uint32_t ctx = cast_ctx(i);
		if (c.female != (int)((crowd->look[i] >> 3) & 1u)) wrong_sex++;
		if ((ctx & (1u << C_BEACH)) && !(c.where & (1u << C_BEACH))) wrong_beach++;
		if ((c.where & KEPT) && !(c.where & ~KEPT & STREETS) && !(ctx & c.where)) wrong_kept++;   // (30 Nov night: a round's own tag, a hobo's, counts as his place)
	}
	d["cast_walkers"] = cast_n; d["cast_roles"] = roles;
	d["cast_wrong_sex"] = wrong_sex; d["cast_wrong_beach"] = wrong_beach; d["cast_wrong_kept"] = wrong_kept;
}

// The places for any system (world_places.h). The kept places are Crowd::set_places' rule; map_rooms, room_name and the
// player's home are CityCrowd's own (city_crowd.cpp), moved unchanged (1 Dec 2026).
#include "world_places.h"
#include "walk_graph.h"

#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/json.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/packed_byte_array.hpp>
#include <godot_cpp/variant/vector3.hpp>

using namespace godot;

namespace wplaces {

static std::vector<pc::Place> places;
static std::vector<std::string> place_names;
static bool tried = false, ok = false;

bool load(const String &p_places) {
	if (tried) return ok;
	tried = true;
	if (!walkg::load()) return false;
	const PackedByteArray pbs = FileAccess::get_file_as_bytes(p_places);
	pc::PlaceData pd;
	if (!(pbs.size() >= 12 && pd.load(pbs.ptr(), (size_t)pbs.size()))) return false;
	place_names = pd.names;
	places.clear();
	for (const pc::Place &q : pd.places) {
		if (!walkg::usable_pavement(q.seg) || q.kind >= pc::PL_KINDS) continue;   // (Crowd::set_places' rule)
		places.push_back(q);
	}
	ok = true;
	return true;
}

bool loaded() { return ok; }
const std::vector<pc::Place> &all() { return places; }
const std::vector<std::string> &names() { return place_names; }

// The player's house on the in-game map / phone map. sub = 100 so HudMap can draw a
// Home pin instead of a shop letter. Path and fields: map_dc/coronado/city_kit/player_home.json.
static const int MAP_HOME_SUB = 100;
static const char *const PLAYER_HOME_JSON = "res://map_dc/coronado/city_kit/player_home.json";

static bool player_home_xz(float &x, float &z, String &name) {
	if (!FileAccess::file_exists(PLAYER_HOME_JSON)) return false;
	const Variant v = JSON::parse_string(FileAccess::get_file_as_string(PLAYER_HOME_JSON));
	if (v.get_type() != Variant::DICTIONARY) return false;
	const Dictionary d = v;
	if (!d.has("x") || !d.has("z")) return false;
	x = (float)(double)d["x"];
	z = (float)(double)d["z"];
	name = d.get("name", "Home");
	return true;
}

PackedVector3Array map_rooms() {
	PackedVector3Array out;
	for (const pc::Place &pl : places) if (pl.kind == pc::PL_SHOP) out.push_back(Vector3(pl.x, pl.z, (float)pl.sub));
	float hx = 0.0f, hz = 0.0f; String hn;
	if (player_home_xz(hx, hz, hn)) out.push_back(Vector3(hx, hz, (float)MAP_HOME_SUB));
	return out;
}

String room_name(int p_i) {
	int k = 0;
	for (const pc::Place &pl : places) {
		if (pl.kind != pc::PL_SHOP) continue;
		if (k++ != p_i) continue;
		if (pl.name >= 0 && pl.name < (int)place_names.size()) return String::utf8(place_names[pl.name].c_str());
		return String(pl.sub < pc::N_SHOP_KINDS ? pc::SHOP_KINDS[pl.sub] : "shop").capitalize();
	}
	if (p_i == k) {
		float hx = 0.0f, hz = 0.0f; String hn;
		if (player_home_xz(hx, hz, hn)) return hn.is_empty() ? String("Home") : hn;
	}
	return String();
}

} // namespace wplaces

void WorldPlaces::_bind_methods() {
	ClassDB::bind_static_method("WorldPlaces", D_METHOD("map_rooms"), &WorldPlaces::map_rooms);
	ClassDB::bind_static_method("WorldPlaces", D_METHOD("room_name", "i"), &WorldPlaces::room_name);
}

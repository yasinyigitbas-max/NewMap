// CitySky (30 Nov 2026): what flies over the island. Yasin, 30 Nov: "we have zeppelins and fighter jets now, make sure
// they pass over the island periodically, zeppelins are for ads of establishments in the game, so they should loop
// around without making sounds, fighter jet should fly low or high, making loud sounds".
//  - ZEPPELINS: four of the story art's airships with the shops' own ads (Starducks, Burger Kong: assets/story/aircraft),
//    each on its own slow loop (about 10 m/s, 180-230 m up) over one side of the island: north, east, south, west, so
//    one is in the sky whichever way one looks (Yasin, 30 Nov). Silent.
//  - THE AIRLINER (Pelican Pacific, an invented airline): now and then high over the island (450-600 m, 70 m/s).
//    Silent for now: there is no airliner sound yet.
//    Three levels of detail by the camera's distance (the engine's visibility ranges); no shadows.
//  - THE NAVY JET: now and then (every jet_every seconds by day, far less at night) a pass in a straight line over the
//    camera's part of the island, either LOW (140-200 m, 220 m/s, a pull-up after it has passed, afterburner on) or
//    HIGH (800-1500 m, 280 m/s). Its roar (audio/amb/navy_jet_flyover_1/2.ogg) is timed so the clip's loudest moment
//    reaches the player when the jet is nearest, plus the time the sound takes to get there; louder the closer it
//    passes. On a low pass near the camera, people in the street stop and look up (the crowd's look_up). While the sky
//    flies jets, the ambience's own invisible jet flyovers are off (CityAmbience::set_sky_jets; the world gives the sky
//    the ambience, set_ambience, 1 Dec).
// Cost: two zeppelins and one jet, one draw each at any time (+1 the afterburner); a few transforms set a frame; no
// physics, no script.
#pragma once
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/audio_stream.hpp>
#include <cstdint>
#include <vector>

namespace godot {

class AudioStreamPlayer;
class GeometryInstance3D;

class CitySky : public Node3D {
	GDCLASS(CitySky, Node3D)
	struct Zep {
		Node3D *n = nullptr;
		float cx = 0, cz = 0, rx = 1000, rz = 1000, alt = 200, w = 0.01f, ph = 0, dir = 1;
	};
	std::vector<Zep> zeps;
	Node3D *jet = nullptr;
	Node3D *liner = nullptr;   // (30 Nov) the airliner
	bool liners_on = true, liner_pass = false;
	double next_liner = 150.0, liner_t = 0.0;
	Vector2 liner_every = Vector2(180.0f, 420.0f);
	Vector3 liner_p0, liner_v;
	int liners = 0;
	GeometryInstance3D *burner = nullptr;
	AudioStreamPlayer *roar = nullptr;
	Ref<AudioStream> roar_s[2];
	uint64_t crowd_id = 0, ambience_id = 0;   // (1 Dec: the city's sound given directly, set_ambience; before, found under the crowd)
	bool zeppelins_on = true, jets_on = true, built = false, told_ambience = false;
	double t = 0.0, next_jet = 75.0;
	Vector2 jet_every = Vector2(240.0f, 540.0f);   // seconds between passes by day (min, max)
	// the pass under way: from p0 along v; nearest the camera at t_near; the roar starts at t_roar
	bool pass = false, low = false, looked = false;
	double pt = 0.0, plen = 0.0, t_near = 0.0, t_roar = -1.0;
	Vector3 p0, v, pos;
	int roar_k = 0;
	float near_d = 0.0f;
	int passes = 0, low_passes = 0;
	uint32_t rng = 0x9E3779B9u;
	float rnd() { rng ^= rng << 13; rng ^= rng >> 17; rng ^= rng << 5; return (float)(rng & 0xffffff) / 16777216.0f; }
	Node3D *tiers(const String &p_near, const String &p_mid, const String &p_far, float p_mid_at, float p_far_at);
	void build();
	void start_pass(const Vector3 &p_cam);

protected:
	static void _bind_methods();

public:
	void _ready() override;
	void _process(double p_delta) override;
	void set_crowd(Object *p_crowd) { crowd_id = p_crowd ? (uint64_t)p_crowd->get_instance_id() : 0; }
	void set_ambience(Object *p_am) { ambience_id = p_am ? (uint64_t)p_am->get_instance_id() : 0; told_ambience = false; }
	void set_zeppelins(bool p_on);
	bool get_zeppelins() const { return zeppelins_on; }
	void set_jets(bool p_on);
	bool get_jets() const { return jets_on; }
	void set_jet_every(const Vector2 &p_s) { jet_every = p_s; }
	Vector2 get_jet_every() const { return jet_every; }
	void pass_jet(bool p_low);   // a pass now (tests, a scene)
	void set_liners(bool p_on) { liners_on = p_on; }
	bool get_liners() const { return liners_on; }
	void set_liner_every(const Vector2 &p_s) { liner_every = p_s; }
	Vector2 get_liner_every() const { return liner_every; }
	void pass_liner();          // the airliner now
	Dictionary get_state() const;
};

} // namespace godot

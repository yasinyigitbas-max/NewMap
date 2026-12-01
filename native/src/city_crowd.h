// CityCrowd: the people of the new map in the game, all C++. It owns the crowd's brain (pc::Crowd, ped_crowd.h: who
// walks where and what they do), steps it 20 times a second, joins it to the traffic (the walkers see the cars; the
// drivers see the walkers on a road or waiting to cross; one signal clock), and draws everybody.
//
// How it is drawn:
//  - FAR: every person is a posed figure out of ONE table (characters/rocketbox/far_poses.bin, made once by the tool
//    PeopleBake: 41 bodies x 12 poses), one batch, ONE draw for the whole crowd, with the people's own shader
//    (rb_person.gdshader: skin, hair, eyes and clothes coloured per person from who he is).
//  - NEAR: the nearest ones get a real animated body with the 50-bone skeleton (class CityPed, a pool made at the
//    start); the far figure dissolves as the body takes over. A near body that is pushed or hit balances, staggers,
//    falls and gets up by itself (ped_body.h), and its walker goes on from where it stands afterwards.
// The test app's script only makes the node and sets numbers; nothing here is called from script per frame.
#pragma once
#include <unordered_map>

#include "way_floor.h"

#include "ped_crowd.h"
#include "city_clock.h"
#include "sea_map.h"
#include "walk_graph.h"
#include "world_places.h"
#include "street_build.h"

#include <godot_cpp/classes/texture2d_array.hpp>
#include <godot_cpp/classes/shader.hpp>
#include <godot_cpp/classes/image_texture.hpp>
#include <godot_cpp/classes/material.hpp>
#include <godot_cpp/classes/mesh.hpp>
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/shader_material.hpp>
#include <godot_cpp/variant/array.hpp>
#include <godot_cpp/variant/dictionary.hpp>
#include <godot_cpp/variant/packed_float32_array.hpp>
#include <godot_cpp/variant/rid.hpp>
#include <godot_cpp/variant/string.hpp>
#include <godot_cpp/variant/vector3.hpp>

#include <vector>
#include "trav_mirror.h"

namespace godot {

class CityTraffic;
class CityPed;
class AudioStreamPlayer3D;

class CityCrowd : public Node3D {
	GDCLASS(CityCrowd, Node3D)
	friend class CityLaw;   // (the law directs the actors: city_law.cpp)
	friend class CityShops;   // (the shops' people are actors too: city_shops.cpp)

public:
	enum { ROW = 16, POSES = 17, NEAR_MAX = 18 };   // (POSES: as PeopleBake makes them; 13-16 ride a bicycle)

private:
	pc::Crowd *crowd = nullptr;
	bool ready = false, gfx = false;
	String streets_path = "res://map_dc/coronado/city_kit/traffic/streets.bin";
	String places_path = "res://map_dc/coronado/city_kit/traffic/places.bin";
	String spots_path = "res://map_dc/coronado/city_kit/traffic/spots.bin";   // (30 Nov) the work spots (bins, performers' spots): added once the street life is on
	pc::PlaceData spots_d;
	String rounds_off_s;   // (30 Nov) the rounds switched off, as last read
	// (30 Nov, Yasin: "Make sure the npcs other than who need to wear uniforms have color variations in their clothes")
	// CLOTHES OF MANY COLOURS (city_crowd_dye.cpp): everybody not in a uniform wears his body's clothes re-dyed in his own
	// colours (3 in 4 people; the 4th wears them as made), the same on every tier. The crowd meta clothes_dye or the user
	// arg --clothesdye switches it on (off: every body as made, as before).
	bool clothes_dye = false;
	struct ClothesOf { int mode = 0; float tl = 0.5f, bl = 0.5f; };   // mode 0 kept (a uniform), 1 the casual colours, 2 the suits'
	std::vector<String> clothes_ids; std::vector<ClothesOf> clothes_of;   // (characters/meshy_clothes/clothes.json)
	bool clothes_read = false;
	std::vector<int> far_dye_mode;      // per far body: its mode (0 when clothes_dye is off)
	Ref<Texture2DArray> mid_mask;
	Ref<Shader> dye_shader;      // (the full bodies' dye material's shader, made once)
	void clothes_load();
	const ClothesOf *clothes_find(const String &p_id) const;
	int dye_code(int i, int p_mode) const;      // 0: his own clothes; else top + 24 * bottoms + 384 * mode
	void dye_apply();                           // the tiers' tables, after a table is loaded or the switch is changed
	void set_clothes_dye(bool p_on) { if (clothes_dye != p_on) { clothes_dye = p_on; dye_apply(); } }
	bool get_clothes_dye() const { return clothes_dye; }
	int get_dye_code(int p_id);                 // (tests) a walker's clothes' code, his body's as drawn near ({} -1: no such walker)
	void job_sexes();   // (30 Nov) which sexes the cast has for each round (crowd->cfg.job_sex)
	Dictionary place_round(const Vector3 &p_at, const String &p_round);   // (30 Nov) one with a round at work at the spot of his nearest p_at: {id, at}; {} none (needs local_peds)
	uint32_t job_ctx(int i) const;   // (30 Nov) the cast's context of one with a round (0: none)
	String people_dir = "res://characters/rocketbox/";
	// the sea: its depth map and its surface's height
	String sea_path = "res://tools/city/look/sea_map.png";
	double sea_y = 0.0;
	// (1 Dec: the sea map itself is read by sea_map.h, for the crowd and the city's sound alike)
	// settings
	int max_people = 300;
	double density = 1.0, clock_rate = 0.0;   // clock_rate: game hours a real second the crowd moves the clock by (0 = it does not; the game moves it)
	// (1 Dec: the hour, weekday and rain are the game's one clock, city_clock.h; the properties below read and set it)
	double near_r = 24.0, near_fade = 6.0;
	int near_max = 12;
	int close_far10 = 0, close_far24 = 0, close_far10_most = 0, close_far24_most = 0;   // (29 Nov) far figures drawn near the camera: this frame, the most
	bool draw_on = true;
	// the step
	double acc = 0.0, own_clock = 0.0;
	uint64_t traffic_id = 0, player_id = 0, streamer_id = 0, car_id = 0;
	float car_hl = 2.3f, car_hw = 1.0f;     // the car the player drives: a box the people see, like the traffic's cars
	Vector3 car_last; bool has_car_last = false;
	std::vector<uint8_t> cells;
	bool cells_all = true, cells_dirty = false;
	std::vector<float> cars, dyn, bus_buf;
	float car_hit_cd = 0.0f, car_hit_v = 0.0f; int cars_hit_player = 0;   // (a car reaching the player on foot: player_fight)
	std::vector<int> bus_here;          // the stops (places) a bus stands at now
	int buses_served = 0;
	std::vector<String> place_names;   // the shops' names (places.bin)
	std::vector<pc::Event> ev_keep;   // what happened, until the game takes it (take_events)
	Vector3 last_player; bool has_last_player = false;
	// the far figures
	struct Body { String id; int layer = 0, female = 0, corners = 0; float height = 1.8f; int tag = 0; Ref<Mesh> near_mesh; };   // tag: 0 casual, 1 office, 2 police, 3 medical, 4 trade, 5 swim, 6 navy, 7 night
	std::vector<Body> bodies;
	std::vector<int> pool_casual[2], pool_tag[8];
	int tex_w = 0, tex_h = 0, corner_h = 1, block_rows = 0, corners_max = 0;
	float stride[2] = { 1.4f, 1.3f };
	float gait[2][6] = { { 1.4f, 1.3f, 2.4f, 0.9f, 3.6f, 0.7f }, { 1.3f, 1.3f, 2.2f, 0.9f, 3.3f, 0.7f } };   // per kind: metres and seconds of a round of the walk, the jog, the sprint
	Ref<ImageTexture> pose_tex;
	Ref<ShaderMaterial> mat_far, mat_near;
	Ref<Mesh> far_mesh;
	// (look uplift, 28 Nov) the far figures from the NEW bodies (tools/city/traffic/make_people_new.gd): with the new people
	// on, the far crowd is drawn from this table instead of none; each walker's body maps to a new body of his kind
	String far_new_dir = "res://characters/meshy_far/";
	bool far_new = false;
	std::vector<int> far_map;
	Ref<ImageTexture> pose_tex_new;
	Ref<Mesh> far_mesh_new;
	bool use_new_far();
	std::vector<String> far_ids;   // (29 Nov) the new far bodies' names (npc_NN), in the table's order
	int far_body_of(int i) const;  // a walker's body in the new far table (-1: none)
	// THE MIDDLE TIER (29 Nov, city_crowd_mid.cpp; Yasin: "triangle people are still there. fix it for good"): everybody
	// within mid_out m who has no full body is the same Meshy body, ~3,000 triangles, its own picture, skinned on the GPU
	// from a baked table (tools/city/traffic/make_people_mid.gd), one draw for all. The far figure only beyond mid_in m
	// (the two dissolve into each other between mid_in and mid_out). A full body takes over and hands back by a dissolve
	// at the full body's own place and in its walk phase (mid_hand_s seconds).
	String mid_dir = "res://characters/meshy_mid/";
	bool mid_on = false, mid_want = true;
	double mid_in = 24.0, mid_out = 30.0, mid_hand_s = 0.3;   // (the middle figure to the far card, dissolving)
	// the middle tier's own far level (simplified mesh), between the near level and the cards: off (no band) unless set
	double mid_split0 = 1000.0, mid_split1 = 1001.0;
	// THE FAR CARDS (29 Nov, Yasin: "make the triangle people disappear"): beyond the middle tier every person is a picture
	// card of his own body (tools/city/traffic/make_people_imp.gd, characters/meshy_imp/imp_person.gdshader), one draw
	String imp_dir = "res://characters/meshy_imp/";
	bool imp_on = false;
	Ref<ShaderMaterial> mat_imp;
	Ref<Mesh> imp_mesh;
	RID imp_mm, imp_inst;
	PackedFloat32Array imp_buf;
	int imp_shown = 0, imp_drawn = 0, imp_most = 0, imp_within_24 = 0;
	bool load_imp();
	struct MidBody { String id; int female = 0; float height = 1.75f; int nv = 0, nc = 0, nc2 = 0, nb = 0; std::vector<Vector3> feet; };
	std::vector<MidBody> mid_bodies;
	std::vector<int> mid_of_far;     // far body -> middle-tier body (by name)
	int mid_clip[7][2] = {};         // frames: walk, jog, standing loop, sitting, on the ground, lying on the back, on the front
	float mid_walk_m = 1.45f, mid_walk_s = 1.07f, mid_jog_m = 2.4f, mid_jog_s = 0.7f, mid_idle_s = 8.0f;
	Ref<ImageTexture> mid_tex;
	Ref<ShaderMaterial> mat_mid, mat_mid2;
	Ref<Mesh> mid_mesh, mid_mesh2;
	RID mid_mm, mid_inst, mid_mm2, mid_inst2;
	PackedFloat32Array mid_buf, mid_buf2;
	int mid_shown = 0, mid_shown2 = 0, n_mid2 = 0, mid2_drawn = 0, mid2_most = 0;
	enum { MID_MAX = 256 };
	struct MidRow { int id = -1; float ph = 0.0f, op = 0.0f, off_yaw = 0.0f; Vector3 off, last; bool has_last = false, full = false, drawn = false; int tier = 0; };
	std::vector<MidRow> mid_rows;    // per row of the crowd (its walker's id says whose)
	int close_far_in = 0, close_far_in_most = 0;   // far figures drawn inside mid_in (must be 0: nobody there is without a middle body)
	int mid_drawn = 0, mid_within_10 = 0, mid_within_24 = 0, full_drawn = 0, mid_most = 0, full_most = 0, mid_within_10_most = 0, hand_in = 0, hand_out = 0, hand_out_cut = 0;
	double draw_dt = 1.0 / 60.0;
	bool load_mid();
	// one instance: the body's frame, which body, the frame (fraction: towards the loop's next), the loop, how much shown
	void mid_put(float *r, const Transform3D &p_xf, int p_body, float p_frame, int p_start, int p_len, float p_op, int p_dye = 0) const;
	// which frame of the walk (or jog) a full body's feet are in now (its left foot minus its right, skeleton space)
	float mid_phase_of(int p_body, class Skeleton3D *p_sk, int p_lf, int p_rf, bool p_jog) const;
	// a walker of the middle tier: drawn into mid_buf at n_mid; p_slot the pool place whose full body is his (-1 none),
	// p_leaving: that body is handing him back
	void mid_walker(int i, const Vector3 &p_at, float p_yaw, int p_pose, int p_slot, bool p_leaving, float p_d2, int &n_mid);
	std::vector<String> far_new_ids;   // (29 Nov) the new far table's bodies by number (npc_NN)
	// (29 Nov, Yasin: "npcs should belong to some zones", "worn people are on the beach instead of people in bikini or
	// tourists", "hookers should appear only at specific times") the cast: city_crowd_cast.cpp, data
	// characters/meshy_far/npc_roles.json (tools/city/traffic/make_npc_roles.py). Every walker gets ONE body when first
	// seen, from those of his sex whose role fits where he is and the hour; his far figure and near body are that body.
	struct CastRole { String id; int female = 0; uint32_t where = 0; float from = 0.0f, to = 24.0f; int far = -1; };
	std::vector<CastRole> cast_roles;
	bool cast_loaded = false;
	int32_t cast_row_id[1024]; int16_t cast_row[1024];   // (per crowd row: the walker it was decided for, and his role; pc::MAX_PEDS)
	uint8_t cast_prov[1024] = {};   // (30 Nov, package B) 1 = cast before he chose where he goes: cast once more when he has
	void cast_load();
	uint32_t cast_ctx(int i) const;
	int cast_of(int i);             // his role (cast_roles), or -1 (no table)
	String get_cast_of(int p_walker);
	void cast_stats(Dictionary &d);   // (29 Nov) for the tests: who is cast as what, and how many are cast against the rules
	RID mm, inst;
	PackedFloat32Array buf;
	int shown = -1;
	// the near bodies
	// who is saying a line from his seat (CityTalk: a seated person keeps his act; his body shows the seated talk)
	std::unordered_map<int, double> speak_until;
public:
	void speaking_for(int p_id, double p_seconds) { speak_until[p_id] = own_clock + p_seconds; }
	// the gesture of what he says now (CityTalk::line_gesture), for that long
	void talk_gesture(int p_id, int p_kind, double p_seconds) { gest_kind[p_id] = p_kind; gest_until[p_id] = own_clock + p_seconds; }
	std::unordered_map<int, int> gest_kind;
	std::unordered_map<int, double> gest_until;
	int gesture_now(int p_id) const { const auto u = gest_until.find(p_id); if (u == gest_until.end() || u->second < own_clock) return -1; const auto k = gest_kind.find(p_id); return k == gest_kind.end() ? -1 : k->second; }
	bool speaking(int p_id) const { auto it = speak_until.find(p_id); return it != speak_until.end() && it->second > own_clock; }
private:
	struct Near { CityPed *ped = nullptr; class FootPlant *plant = nullptr; int plant_walker = -1; Vector3 last_at; bool has_last = false; int walker = -1; int female = 0; bool in_body = false; float push_cd = 0; Ref<ShaderMaterial> look; int act = -1; float act_t = 99.0f, v_s = 0.0f; int why = 0, after_kind = 0; float after_t = 0.0f, after_len = 0.0f; bool after_hit = false; bool stepping = false; float y_s = 0.0f; bool has_y = false;
		// the walk start / stop (tools/people/make_steps.gd) for the walker it shows: 1 setting off, 2 stopping
		int st_mode = 0, st_walker = -1; float st_t = 0.0f; bool st_moving = false; StringName st_clip;
		// CPR (the Animator, 21 Nov): 1 lying as the clip lies while a medic works on him, 2 getting up from his back
		int cpr = 0; float cpr_t = 0.0f; Transform3D cpr_xf;
		class MeshInstance3D *phone2 = nullptr;   // the phone of a call or a text (in the hand at his ear, or held in front of him)
		// a phone in his raised hand while he films (Yasin, 20 Nov: "put a rectangular phone like shape in npcs hands when
		// they are recording"): made the first time it is needed, shown only then
		class MeshInstance3D *phone = nullptr; Vector3 phone_base; float phone_k = 0.01f; };   // act, act_t: what it shows and for how long (the way INTO an act is played once)
	// how long the clips into and out of an act are (read from the figure once it is made)
	bool lens_ok = false;
	int fight_falls = 0;
	// who the player has shoved lately (by who the person is), so that a second shove is answered differently
	struct Shove { uint32_t look = 0; double t = -1e9; int n = 0; };
	std::vector<Shove> shoves;
	int n_shoved = 0, n_told_off = 0, n_hit_back = 0;
	double l_sit_in = 0, l_sit_out = 0, l_gsit_in = 0, l_gsit_out = 0, l_lie_in = 0, l_lie_out = 0, l_duck_in = 0, l_duck_out = 0, l_fight_in = 0, l_fight_out = 0, l_surprise = 0, l_cheer = 0;
	std::vector<Near> near_pool;
#ifdef TRAV_IN_GAME
	// the new people (city_crowd_trav.cpp): each near figure drawn as a new body on the traversal system
	struct TravNb { class CharacterBody3D *body = nullptr; class CityTravTape *tape = nullptr; bool on = false, going = false, failed = false; int walker = -1; float base_pace = 1.0f;
		// (29 Nov, the middle tier) whose body it is (npc_NN: the walker's own, as in the far and middle tiers); a hand-back
		// to the middle tier: the body stays seen for leave_t more seconds while the middle figure dissolves in over it;
		// its model's root and skeleton (where it is drawn, its feet for the walk phase)
		String model; float leave_t = 0.0f; int leave_walker = -1; class Node3D *mroot = nullptr; class Skeleton3D *msk = nullptr; int lf = -1, rf = -1;
		// sitting with the body's own take: 0 not, 1 asked (its seat is the one seat in the group "tl_seat"), 2 seated, 3 getting up
		int sit = 0; float sit_t = 0.0f; class Node3D *seat = nullptr;
		// his walker's own motion, as drawn (28 Nov night: followed by its velocity, not by stop-and-go on the gap)
		Vector3 prev_at, wv; double prev_t = 0.0; bool prev_set = false;
		TravMirror mir;
		// the far detail (28 Nov night, CityCrowd::trav_lod): his feet's and hands' fitting, off beyond LOD_OFF m from the
		// camera, on again within LOD_ON m
		class SkeletonModifier3D *lod_mods[8] = {}; int lod_n = -1; bool lod_far = false;
		// (29 Nov, reports/NPC BODY COST.md) how often his drawn pose is advanced: every tick near, every 2nd / 3rd far
		class Node *lod_chr = nullptr; int lod_every = 1;
		// (29 Nov night, perf-2x PERF_SHADOW) the body's meshes that cast a sun shadow, switched by his distance
		class GeometryInstance3D *lod_geo[6] = {}; int lod_geo_n = -1; bool lod_shadow = true;
		bool lod_step = false; int lod_probe = 1;      // (perf-2x PERF_STEP) his body is stepped once per drawn frame (TravBody::step_frames)
		// (29 Nov, reports/NPC BODY COST.md) his old figure's animation player, paused while he walks on his own (nothing
		// reads or draws it then) and advanced by the time it missed when the pose copy needs it again
		class AnimationPlayer *old_anim = nullptr; class Node *old_anim_of = nullptr; bool old_paused = false; double old_paused_t = 0.0; int old_anim_mode = 0;
		// a seat for the pose copy's sitting (28 Nov, Yasin: sitting people "either disabled looking or sinking in the
		// furniture"): looked at once per walker: is there a seat where the old figure sits, and how far off its height is
		int seat_chk = -1; bool seat_ok = true; float seat_dy = 0.0f;
		int desk_chk = -1; bool desk = false; Vector3 dside;      // (1 Dec) a chair at a table: sat on from its clear side
		bool seat_hide = false; float seat_hide_t = 0.0f;         // (1 Dec) set down for one already seated: unseen until he sits
		// (30 Nov) his clothes' dye: the body's mesh, its dye material, the code it shows (-1 none yet)
		class MeshInstance3D *dye_mi = nullptr; Ref<ShaderMaterial> dye_mat; int dye_shown = -1; };
	void trav_dye(TravNb &t, int p_walker_id);      // (city_crowd_dye.cpp)
	void trav_lod(TravNb &t, const Vector3 &cam);
	void trav_old_pause(TravNb &t, class CityPed *ped, bool p_pause, double p_frames_t);      // (city_crowd_trav.cpp)      // the pose copy (an act the new bodies have no take for): trav_mirror.h
	std::vector<TravNb> trav_pool;
	std::vector<String> trav_ids;
	std::vector<String> trav_ids_sex[2];   // (29 Nov) the new bodies of each sex, from characters/meshy_far/npc_female.json: [0] men, [1] women
	bool trav_people = false;
	// (29 Nov, reports/NPC BODY COST.md) the far people's pose at a lower rate (trav_lod); off with the user arg
	// --trav-full-pose (or the crowd meta trav_full_pose, the bench's A/B), to see or time it as it was
	bool trav_pose_rate = true;
	double trav_frames_t = 0.0;
	bool trav_due = false;      // a frame was drawn since the last trav_people_update (set in _process)
	void trav_make(int k, const String &p_model = String(), TravNb *p_into = nullptr);
	int trav_warm = 0, trav_builds_play = 0; double trav_last_build = -1e9;
	String trav_model_for(int i) const;     // the new body a walker is (his far / middle body's name), or "" (any)
	std::vector<TravNb> trav_spare;         // bodies made and not in use now (another walker of that body takes one)
	int trav_builds = 0, trav_swaps = 0; double trav_build_ms_worst = 0.0, trav_build_ms_sum = 0.0;
	bool trav_frame(TravNb &t);             // finds the model's root and skeleton once it is built
	void trav_build(TravNb &t, const String &p_model, const String &p_name);      // a new body with its parts (trav_make's)
	// the chains' clerks (set_actor_look): each his own body, dressed when its model is there
	struct StaffBody { int walker = -1; String npc, tex; TravNb t; bool dressed = false, used = false, posed = false; };
	std::vector<StaffBody> trav_staff;
	void trav_dress(StaffBody &s);
	void trav_staff_set(int p_walker, const String &p_npc, const String &p_tex);
	void trav_staff_drop(int p_walker);
	int trav_seat_busy = -1;
	// the benches near the player as seats his own sitting take can use (the lab's group "tl_seat"): the nearest four
	// (1 Dec: the player's bench seat marks are CitySeats' now, city_seats.h; the crowd only says which benches are taken)
	void trav_people_update();
	// THE GRADED REACTIONS AND THE ACTIVE RAGDOLL (30 Nov, city_crowd_react.cpp, reports/RAGDOLL STUDY.md): the crowd
	// meta active_rag (rig --activerag) or the user arg --activerag; off, nothing below runs and the old shove is used.
	// One record per new body that has been touched (by the body, not the pool's place: bodies change places).
	struct React {
		uint64_t body_id = 0; class CharacterBody3D *body = nullptr; int walker = -1;
		int mode = 0;            // 0 nothing, 1 brushed (the upper body's spring, the look), 2 the ragdoll has him, 3 getting up (his take), 4 handed back (the blend)
		int grade = 0; float cd = 0.0f, t = 0.0f;   // the last grade; no new touch for cd s; seconds in this mode
		float lf = 0, lfv = 0, ls = 0, lsv = 0, tw = 0, twv = 0;   // the brush's springs (lean forward, lean to his left, turn to his left)
		float look_t = 0.0f, look_yaw = 0.0f; Vector3 look_at;
		int rag = -1;            // which of the ragdoll pool has him
		class ReactMod *mod = nullptr, *bmod = nullptr;   // the brush (last of the skeleton's modifiers), the hand-back's blend (first)
		class ReactMove *move = nullptr;
		float blend = 0.0f;      // the hand-back blend left (s)
		bool hard = false;       // a fall (it was knocked down), not a stagger
		int why = 0;             // 1 the player, 2 a fight, 3 a car, 4 a test
		float worst_slide = 0.0f, worst_jump = 0.0f;   // (told) a planted foot's slide, a bone's jump at the take-over
		int falls = 0, staggers = 0, brushes = 0, getups = 0;
		std::vector<uint64_t> off_mods, hidden;   // the body's modifiers switched off and things in his hands hidden while the ragdoll has him
		Vector3 imp; int imp_n = 0; int imp_part = 1;   // the push, given over imp_n more ticks (a shove lasts a fifth of a second: ped_body's own test)
		bool stay = false;       // (a hard car hit) he lies until his time is up
	};
	std::vector<React> reacts;
	struct ReactBody *rag_pool[3] = { nullptr, nullptr, nullptr };   // the ragdolls (pb::Person on a new skeleton) at once: RAG_MAX
	bool react_on = false;
	int react_n[4] = { 0, 0, 0, 0 };   // touches by grade (none, brush, stagger, fall)
	int react_player_slowed = 0, react_player_staggered = 0, react_no_rag = 0, react_car_falls = 0;
	double react_us = 0.0; int react_ticks = 0, react_rag_ticks = 0;   // its own cost (wall clock), and ticks with a ragdoll running
	float react_rag_most = 0;
	double react_rag_us = 0.0; int react_rag_body_ticks = 0;   // the ragdolls' own time, and ragdoll-ticks run
	React *react_of(class CharacterBody3D *p_body, bool p_make);
	void react_physics(double p_dt);                 // every physics tick: touches, springs, ragdolls, the get-up
	bool react_has(class CharacterBody3D *p_body) const;   // the ragdoll or the get-up has this body: the crowd leaves it alone
	bool react_busy(class CharacterBody3D *p_body) const;  // any reaction under way (brush, ragdoll, get-up, hand-back): he keeps his full body
	int react_touch(TravNb &t, int p_i, const Vector3 &p_player_v, const Vector3 &p_from, int p_why, float p_J = -1.0f);
	void react_start_rag(React &r, TravNb &t, int p_i, const Vector3 &p_imp, const Vector3 &p_at, bool p_down);
	void react_end(React &r, TravNb *t, bool p_handback);
	class ReactMod *react_blend_mod(React &r, class Skeleton3D *p_sk);
	void react_player_hit(const Vector3 &p_n, float p_dv, bool p_stagger);
	TravNb *react_trav_of(int p_walker);
	// (30 Nov) the seated take of the new body for what a seated walker does (city_crowd_trav.cpp); r_phone 1 text, 2 call
	String seat_take_of(int p_i, int p_walker, int &r_phone);
	bool react_capsule(int p_walker, Vector3 &r_at, bool &r_keep);
public:
	void set_trav_people(bool p_on);
	bool get_trav_people() const { return trav_people; }
private:
#endif
	// (29 Nov night, perf-2x) the crowd meta "perf" (the rig's --perf=N), read once a frame: which of the cheaper ways
	// are on (0 = all off, as before). The camera's look along the ground and whether the frame rate is held at 35 or less.
	enum { PERF_BANDS = 1, PERF_VIEW = 2, PERF_FRAME = 4, PERF_SHADOW = 8, PERF_TAKE_SEEN = 16, PERF_MID_CULL = 32, PERF_STEP = 64, PERF_PROBES = 128 };
	int trav_perf = 0; bool trav_capped = false; Vector3 trav_cam_fwd = Vector3(0, 0, -1);
	Plane perf_fr[6]; bool perf_fr_ok = false;      // (PERF_MID_CULL) the camera's frustum this frame
	void perf_read(class Camera3D *p_cam);           // (city_crowd_mid.cpp) the above, once a frame
	// the smaller things (city_crowd_extra.cpp): capsules round the player, umbrellas, towels, the murmur
	enum { CAPSULES = 12 };
	bool extras = false;
	int cap_steps = 0;   // (tests) physics steps the capsules were placed
	RID cap_body[CAPSULES], cap_shape[CAPSULES];
	bool cap_on[CAPSULES];
	Ref<Mesh> mesh_umb, mesh_towel;
	Ref<Material> mat_prop;
	RID prop_mm[2], prop_inst[2];
	PackedFloat32Array prop_buf[2];
	int prop_shown[2] = { 0, 0 };
	// (30 Nov) the beggars' cardboard signs: one batch, a line of the atlas each (assets/people/signs/beggar_signs.png)
	RID sign_mm, sign_inst;
	Ref<Mesh> mesh_sign;
	Ref<Material> mat_sign;
	PackedFloat32Array sign_buf;
	int sign_shown = 0;
	// (30 Nov night) the traffic cones round a sewer crew's open manhole: one batch
	RID cone_mm, cone_inst;
	Ref<Mesh> mesh_cone;
	PackedFloat32Array cone_buf;
	int cone_shown = 0;
	AudioStreamPlayer3D *murmur[2] = { nullptr, nullptr };
	Vector3 lie_c;              // a lying figure's middle, in its own frame, and the way it lies (for the towel under it)
	float lie_yaw = 0.0f;
	void make_extras();
	void free_extras();
	void extras_update(double p_alpha);
	void make_near();
	void near_update(double p_delta, double p_alpha);
	void clip_of(int i, float p_t, float p_v, StringName &r_clip, double &r_speed, double &r_hold, int &r_token) const;
	void clip_lengths();
	void onlookers(int p_row, int p_most, float p_seconds, bool p_film, bool p_call = false);
	// Something people react to (B31, Yasin 20 Nov: "they were supposed to call the police or take pictures videos ...
	// and try to run away"): kind 1 the player hits someone, 2 a car hits someone, 3 a cyclist comes off, 4 a fight
	// between two of ours knocks one down. The crowd's scare at that spot (near ones duck, others run, some at a safe
	// distance stare, film or call). The same spot again within 3 s is one alarm.
	struct Alarm { Vector3 at; double t; };
	std::vector<Alarm> alarms_recent;
	int alarms[8] = { 0, 0, 0, 0, 0, 0, 0, 0 }, cars_hit_people = 0;
	void alarm(const Vector3 &p_at, float p_radius, float p_seconds, int p_kind);
	// what happened that the law (CityLaw) should hear of: kind as the alarm's (1 the player hits someone, 2 a car hits
	// someone, 3 a cyclist comes off, 4 a fight between ours, 5 a shot, 6 a mugging, 7 a car taken); by the player or
	// not; the person hurt (-1 none) and how badly (0 a blow, 1 down, 2 down and staying down: an ambulance is wanted)
	struct Incident { Vector3 at; int kind; bool by_player; int victim; int hurt; double t; };
	std::vector<Incident> incidents;
	void incident(const Vector3 &p_at, int p_kind, bool p_by_player, int p_victim, int p_hurt);

	// ---- ACTORS (city_crowd_actors.cpp): a walker the game takes off its day to do something of the game's: walk or
	// run to a point or after somebody, stand facing a way, play a clip of its own. Held (M_HELD) while it is one; let go,
	// it walks back to the pavement and on (or is taken away if the game placed it). The helpers, the paramedics, the
	// police on foot, a mugger and his victim, a driver pulled out of his car are actors.
	struct Actor {
		int walker = -1, role = 0, st = 0;
		float t = 0.0f, life = 0.0f;              // seconds in this state; in all
		Vector3 to; int to_walker = -1;           // where it goes (or after whom: to_walker >= 0 follows him; -2 the player)
		float speed = 0.0f, near = 0.6f;          // m/s (0: it stands); how near is there
		bool arrived = false, placed = false;     // placed: made by the game (taken away when let go)
		float face = 0.0f; bool facing = false;   // standing: turned this way
		StringName clip; double hold = -1.0; int token = 0;   // its own clip while it stands (empty: the crowd's own)
		int helps = -1;                           // (helpers, medics) the one he kneels by
		StringName once; float once_left = 0.0f; bool once_gone = false;   // a clip played through where he stands (out of a car, into one), then moved to where it left him; gone: taken away after it
		float ground_t = 0.0f;
		// TALKED TO (CityTalk): he stops what he does, turns to the player (not seated), and goes on after; his own clip kept
		bool talking = false; StringName s_clip; double s_hold = -1.0; int s_token = 0; float s_face = 0.0f; bool s_facing = false;
		// SEATED (a chair): his height is the floor's, never the seat's (the room's furniture collision is under him)
		bool seated = false; float floor_y = 0.0f;
		float seat_lift = 0.0f;      // (1 Dec) his seat over the sit's 0.45 m: his drawn body raised by it while he sits
		bool at_pc = false;          // (1 Dec) his seat faces a computer's screen: he types there (the desk sit's own typing)
	};
	std::vector<Actor> actors;
	std::vector<std::pair<int, int>> uniforms;   // walker -> body tag (2 police, 3 medical): the clothes of the job
	enum { R_NONE = 0, R_HELPER = 1, R_MEDIC = 2, R_COP = 3, R_MUGGER = 4, R_VICTIM = 5, R_DRIVER = 6, R_COWER = 7, R_CALLER = 8, R_STAFF = 9, R_SHOPPER = 10, R_SITTER = 11 };
	Actor *actor_of(int p_walker);
	const Actor *actor_of(int p_walker) const;
	void actor_clip(const Actor &p_a, StringName &r_clip, double &r_speed, double &r_hold, int &r_token) const;
	float ground_y(const Vector3 &p_at, float p_def) const;
	void actors_update(double p_delta);
	void stay_down(int p_walker, bool p_on);
	void driver_robbed(int p_walker);
	int drivers_robbed = 0;
	int hijacked_joined = 0;      // the people of a hijack by the new character, handed to the crowd (adopt_robbed)
	int uniform_of(int p_walker) const;
	// the hurt who stay down (a hard knock): the body lies until a medic has been (or two minutes)
	struct Down { int walker; double t; bool treated = false; int helpers = 0; bool cpr = false; };
	std::vector<Down> downs;
	void helpers_for(int p_victim, const Vector3 &p_at);
	int helpers_sent = 0, helpers_knelt = 0, steps_in = 0, n_cpr = 0;
	// counters
	WayFloor way_floor;      // a collision floor 3 cm under every pavement and crossing (the city's collision has holes)
	int riders_drawn = 0;   // the traffic's cyclists drawn as riders this frame
	// the nearest cyclists as real riders on a cruiser rig of their own (city_crowd_riders.cpp)
	static constexpr int RIDERS_NEAR = 3;
	struct NearRider { CityPed *ped = nullptr; class BikeReach *reach = nullptr; Node3D *rig = nullptr, *crank = nullptr, *pedal[2] = { nullptr, nullptr }, *wheel[2] = { nullptr, nullptr };
		Transform3D r_crank, r_pedal[2], r_wheel[2]; Ref<ShaderMaterial> look, paint; int id = -1, linger = 0; float seat = 0.0f; };   // seat: how far under the usual saddle place this person sits (shorter legs)
	std::vector<NearRider> rider_pool;
	std::vector<int> rider_ids;
	int riders_near = 0; float riders_miss = 0.0f; bool riders_miss_hand = false; String riders_limbs;
	void near_riders(const std::vector<float> &p_bikes, const Vector3 &p_cam, CityTraffic *p_trf);
	// THE PLAYER'S FIGHT (Yasin: "locking onto the nearest npc, and keep locked on until they are or we are defeated. give
	// npcs some low health that takes a few jabs"; "make npcs defend themselves attack back or try to dodge sideways once we
	// hit them, they shouldnt get into combat mode unless we hit them"). Locked on the nearest person; he goes on with his
	// day until he is hit; from the first blow he faces the player and fights: steps in, hits back, or dodges sideways.
	// Four jabs beat him, eight blows beat the player; the beaten one goes down by his balancing body (never killed).
	struct PFight {
		int walker = -1, hp = 4, php = 8, st = 0, dodge_dir = 1;   // st: 0 guard, 1 a blow, 2 a dodge, 3 stepping in
		bool angry = false, hit_done = false, player_down = false;
		float ai_t = 0.0f, st_t = 0.0f, punch_in = -1.0f, in_t = 0.0f;   // (in_t: since he went into his guard: PunchKick_Enter played through)
		int landed = 0, missed = 0, attacks = 0, hits_on_player = 0, dodges = 0, npc_beaten = 0, player_beaten = 0, locks = 0;
	} pf;
	void player_fight(double p_delta);
	bool strike_due = false; Vector3 strike_a, strike_b; uint64_t strike_by = 0;   // (a blow for the damage system, made in the physics step)
	// ROAD RAGE: the drivers who got out of hit cars (CityTraffic::take_rage). Each gets out (Sitting_Exit), yells and
	// waves his arms (Counter_Angry), then goes for whoever hit him: the player (put into combat, locked on him, the
	// moment the player is on foot and sees him: Yasin "whenever there is an aggressor in the screen, we should get into
	// the combat mode") or the other driver (the two come to blows). foe: -1 the player, a walker id, -3 nobody (the one
	// who did the hitting: he only gets out)
	// (Yasin, 20 Nov: "dont make us automatically go out, we should be able to hit and run too, just make them angry, and
	// if we get out of the car, they chase us and we fight"): while the player stays in his car the driver only yells;
	// the player driving off (60 m away) is a hit and run: he gives up and walks off; the player on foot: he runs after
	// him and the fight starts when he reaches him
	// the run: Sprint_Enter into it, Sprint_Loop, Sprint_Exit as he reaches the player (Yasin: "use enter exit run animations")
	struct Rager { int walker; float t; int foe; bool chase = false; float away_t = 0.0f, chase_t = 0.0f, arrive_t = -1.0f, dist = 0.0f; };
	std::vector<Rager> ragers;
	int rages = 0, rage_fights = 0, rage_npc_fights = 0, rage_chases = 0, rage_given_up = 0;
	void rage_update(double p_delta);
	void end_fight(bool p_release);
	Dictionary fight_stats() const;
	// cyclists who came off (CityTraffic::bikes_down_now): each is a person on the road now, given a near body at once
	// and thrown by the blow; if no body can be his within 1.5 s (far from the camera) he just walks to the pavement
	struct Thrown { int walker; Vector3 vel, imp, at; float t; };
	std::vector<Thrown> thrown;
	int riders_thrown = 0, riders_bodied = 0;
	struct Count { int frames = 0, steps = 0; double step_us = 0, step_us_worst = 0, main_us = 0, main_us_worst = 0, people = 0, near = 0, umbrellas = 0; int most = 0; } cnt;

	bool load();
	void make_look();
	void person_of(int i, float r[4], int &r_body, float &r_scale) const;
	int pose_of(int i) const;
	void step_brain(double p_delta);
	void draw(double p_alpha);
	void cell_set(const String &p_key, bool p_in);

protected:
	static void _bind_methods();

public:
	CityCrowd();
	~CityCrowd();
	// a person of a hijack (the new character's TravCar people: CityCar::trav_update), standing at p_at, becomes one of the
	// crowd: a walker there who runs on away from the player and calls (as a robbed driver), then lives as the crowd does
	int adopt_robbed(const Vector3 &p_at, double p_yaw);
	// (the Animator, 20 Nov: "we should drive over them and car should be lifted a bit off the ground") the crowd a car
	// asks what is under its wheels: the highest downed body's top within 0.25 m of p, or -1e9
	static CityCrowd *the;
	float body_under(const Vector3 &p_at) const;
	// a car as the bodies feel it: a low box for the bonnet and the boot (0.22-0.85 m over the road: a body slides under
	// its sills and is swept onto it) and one for the cabin on top; 2 boxes from box k on
	static int car_boxes(CityPed *p_ped, int k, const float *q, float p_ground_y);

	void _ready() override;
	void _exit_tree() override;
	void _process(double p_delta) override;
	void _physics_process(double p_delta) override;

	// who else there is: the traffic (cars to see and to be seen by, the signals' clock), the streamer (its cells),
	// the player on foot (any Node3D; people step aside for him and may be talked to)
	void set_traffic(Object *p_traffic);
	// the car the player drives (any Node3D that looks along its +z): people get out of its way, and are knocked over by it
	void set_player_car(Object *p_car, double p_half_length, double p_half_width);
	void attach(Object *p_streamer);
	void _on_cell_in(const String &p_key);
	void _on_cell_out(const String &p_key);
	void set_player(Object *p_player);
	// (for the talk, city_talk.cpp) the brain, the player, a shop's name, whether a walker is a woman
	pc::Crowd *brain() const { return crowd; }
	uint64_t get_player_id() const { return player_id; }
	String place_name(int p_place) const { if (!crowd || p_place < 0 || p_place >= (int)crowd->places.size()) return String(); const int n = crowd->places[p_place].kind == pc::PL_SWIM ? -1 : crowd->places[p_place].name; return n >= 0 && n < (int)place_names.size() ? place_names[n] : String(); }
	bool walker_female(int p_row) const { return crowd && ((crowd->look[p_row] >> 3) & 1u) != 0; }

	void set_max_people(int p_n) { max_people = p_n; }
	int get_max_people() const { return max_people; }
	void set_density(double p_d) { density = p_d; }
	double get_density() const { return density; }
	void set_hour(double p_h) { clk::set_hour(p_h); }
	double get_hour() const { return clk::hour; }
	void sky_look_up(float p_x, float p_z, float p_r, float p_dx, float p_dz) { if (crowd) crowd->look_up(p_x, p_z, p_r, p_dx, p_dz); }   // (30 Nov: CitySky's low jet)
	void set_clock_rate(double p_r) { clock_rate = p_r; }
	double get_clock_rate() const { return clock_rate; }
	void set_weekday(int p_d) { clk::set_weekday(p_d); }
	int get_weekday() const { return clk::weekday(); }
	void set_rain(double p_r) { clk::rain = p_r; }
	double get_rain() const { return clk::rain; }
	void set_near_max(int p_n) { near_max = p_n; }
	// (29 Nov) the middle tier: wanted (set before set_trav_people; off: the far figure everywhere but the full bodies, as
	// before), and its band (the far figure only beyond mid_in m, the two dissolving into each other up to mid_out m)
	void set_mid_tier(bool p_on) { mid_want = p_on; }
	bool get_mid_tier() const { return mid_want; }
	void set_mid_band(const Vector2 &p_b) { mid_in = p_b.x; mid_out = std::max(p_b.y, p_b.x + 0.5f); if (mat_mid.is_valid()) mat_mid->set_shader_parameter("fade_band", Vector2((float)mid_in, (float)mid_out)); if (mat_mid2.is_valid()) mat_mid2->set_shader_parameter("fade_band", Vector2((float)mid_in, (float)mid_out)); if (mat_imp.is_valid()) mat_imp->set_shader_parameter("fade_band", Vector2((float)mid_in, (float)mid_out)); if (mid_on && mat_far.is_valid()) mat_far->set_shader_parameter("fade_band", Vector2((float)mid_in, (float)mid_out)); }
	Vector2 get_mid_band() const { return Vector2((float)mid_in, (float)mid_out); }
	// the middle tier's own far level (~3,100 triangles instead of the whole ~5,100) from x m, fully from y m (off: 1000)
	void set_mid_split(const Vector2 &p_b) { mid_split0 = p_b.x; mid_split1 = std::max(p_b.y, p_b.x + 0.5f); for (Ref<ShaderMaterial> *m : { &mat_mid, &mat_mid2 }) if (m->is_valid()) (*m)->set_shader_parameter("split_band", Vector2((float)mid_split0, (float)mid_split1)); }
	Vector2 get_mid_split() const { return Vector2((float)mid_split0, (float)mid_split1); }
	// (tests, shots) how a walker was drawn last frame: 0 not at all, 1 his full body, 2 his middle figure, 3 his far figure,
	// 4 both (the band where they dissolve into each other), 5 a hand-off (full body and middle figure dissolving)
	int tier_of(int p_id) const { const int i = crowd ? crowd->find(p_id) : -1; return i >= 0 && i < (int)mid_rows.size() && mid_rows[(size_t)i].id == p_id ? mid_rows[(size_t)i].tier : 0; }
	int get_near_max() const { return near_max; }
	void set_streets_path(const String &p_path) { streets_path = p_path; }
	String get_streets_path() const { return streets_path; }
	void set_places_path(const String &p_path) { places_path = p_path; }
	String get_places_path() const { return places_path; }

	// ---- hooks for the rest of the game (ped_crowd.h says what each does)
	int place_walker(const Vector3 &p_at, int p_look);
	bool remove_walker(int p_id);
	bool set_goal(int p_id, int p_place, double p_stay_s, bool p_enter);
	bool set_goal_point(int p_id, const Vector3 &p_at, double p_stay_s);
	bool stay(int p_id, double p_seconds);
	bool set_act(int p_id, int p_act, double p_seconds);
	bool hold(int p_id, bool p_on, double p_yaw);
	bool hide(int p_id, bool p_on);
	// (the game, and tests) somebody is knocked about by something of the game's own: his walker is where the game says
	// until it lets him go (on = false: he walks back to the pavement, to his people, and on to where he was going)
	bool to_body(int p_id, bool p_on, const Vector3 &p_at) { return crowd && crowd->to_body(p_id, p_on, (float)p_at.x, (float)p_at.z); }
	void load_sea();
	int place_from_file(int p_n) const { return crowd && p_n >= 0 && p_n < (int)crowd->place_from_file.size() ? crowd->place_from_file[p_n] : -1; }
	int swim_spot_of(int p_place) const { return crowd && p_place >= 0 && p_place < (int)crowd->swim_of.size() ? crowd->swim_of[p_place] : -1; }
	float sea_depth(float p_x, float p_z) const;    // metres of water at a place (0 = land)
	void set_sea_path(const String &p_p) { sea_path = p_p; }
	String get_sea_path() const { return sea_path; }
	void set_sea_y(double p_y) { sea_y = p_y; }
	double get_sea_y() const { return sea_y; }
	Array near_bodies() const;     // (tests) every animated body: whose it is and which clip it plays
	bool fight(int p_a, int p_b) { return crowd && crowd->fight(p_a, p_b); }
	void scare(const Vector3 &p_at, double p_radius, double p_seconds);
	// (30 Nov, play test R11 package B) a sound people hear (pc::Crowd::NOISE_*: 0 horn, 1 crash, 2 shot, 3 jet, 4 a fall):
	// within p_radius they glance at it, some stop and look (reports/PLAYTEST_B.md, rules 4). Traffic's horns call this.
	void hear(const Vector3 &p_at, double p_radius, int p_kind) { if (crowd && crowd->cfg.local) crowd->hear(p_at.x, p_at.z, (float)p_radius, p_kind); }
	// ---- actors (see the private part): the game's hands on a walker
	bool actor_take(int p_walker, int p_role);
	int actor_place(const Vector3 &p_at, int p_tag, double p_yaw, int p_role);   // a new person in the clothes of tag (0 own)
	bool actor_go(int p_walker, const Vector3 &p_to, double p_speed, double p_near);
	bool actor_follow(int p_walker, int p_target, double p_speed, double p_near);   // p_target -2: the player
	bool actor_stand(int p_walker, double p_yaw, const StringName &p_clip, double p_hold, int p_token);
	// a clip played once where he stands, turned p_yaw (out of a car, into one: Mixamo's, which walk and turn as they go):
	// after it he stands where the clip left him, turned as it left him; p_gone: then he is taken away (into the car)
	bool actor_once(int p_walker, double p_yaw, const StringName &p_clip, bool p_gone);
	bool actor_arrived(int p_walker) const;
	bool is_actor(int p_walker) const;
	int actor_role(int p_walker) const;
	void actor_release(int p_walker);
	// (29 Nov, Yasin: "do all of the uniforms and put them behind the counters") a chain's clerk: this actor is drawn as
	// the new body p_npc (res://traversal/npc/<npc>.scn, the cast's shop clerks npc_09 / npc_10) of his own, not one of
	// the shared pool, wearing the picture p_tex (assets/people/uniforms/<chain>/<npc>_basecolor.jpg) over its own
	// clothes. p_female: npc_09 is a woman (her walker is made one, for her voice). Released with the actor.
	bool set_actor_look(int p_walker, const String &p_npc, const String &p_tex, bool p_female);
	int staff_bodies() const;      // (tests) how many clerks' own bodies stand dressed now
	int staff_posed() const;       // (tests) how many of them move with the shop's clips now (Counter_*, Interact: the pose copy)
	// let go as one of the crowd's own (even one the game placed): he walks back to the pavement and on with his day
	void actor_free(int p_walker);
	// seated on a chair: the floor's height kept (p_floor_y), a sitting clip
	bool actor_seat(int p_walker, double p_floor_y, double p_yaw, const StringName &p_clip);
	// TALKING (Yasin: "all of them should be interactible like normal npcs"): the shop's people may be talked to as anybody;
	// CityTalk holds and lets go through this (an actor pauses and goes on; anybody else is held as before)
	bool talkable_actor(int p_walker) const;
	bool talk_hold(int p_walker, bool p_on, double p_yaw);
	Vector3 walker_at(int p_walker) const;
	bool walker_alive(int p_walker) const;
	// the hurt who lie until a medic comes: is he one; the medic has been (he gets up)
	bool is_down(int p_walker) const;
	void set_cpr(int p_walker, bool p_on);
	// carrying something (Yasin, 21 Nov: "some people carrying boxes or bags or brief cases"): his shopping, and one walker
	// in eight always; what: 0 a bag, 1 a box, 2 a briefcase (by his look)
	bool carries(int i) const;
	int carry_kind(int i) const;   // (the medics: one gives CPR, the one down lies flat and takes it)
	void treat(int p_walker);
	Array downs_list() const;   // [{walker, at, t, treated}]
	// what happened since the last call (CityLaw): [{at, kind, by_player, victim, hurt}]
	Array take_incidents();
	std::vector<Incident> &incidents_raw() { return incidents; }
	// GUNS (none yet; Yasin, 20 Nov: "they dont exist yet but they will be"): what the weapons will tell the people. Aimed
	// at: whoever stands in the line within 25 m puts his hands up or cowers while it lasts, then runs. A shot: everybody
	// near ducks or runs, farther ones film or call, and the traffic round it is told (CityTraffic::panic).
	void gun_aimed(const Vector3 &p_from, const Vector3 &p_dir, double p_seconds);
	void gunshot(const Vector3 &p_at, bool p_by_player);
	// (tests, scenes) a walker near the camera knocked down hard: he lies until a medic has been; false if he has no body near
	bool knock_down_walker(int p_walker);
	int cowering = 0, shots_heard = 0;
	void bus_at(int p_place, bool p_on, const Vector3 &p_door, int p_get_off);
	void bench_off(int p_place, bool p_off);
	// the place of a kind nearest a point (-1 = none within the radius); kinds: ped_places.h PL_*
	int place_near(const Vector3 &p_at, int p_kind, double p_radius) const;
	Dictionary place_info(int p_place) const;
	// (1 Dec) whether somebody of the crowd is at place p_place (its number in the places, world_places.h): CitySeats asks it
	bool place_taken(int p_place) const { return crowd && p_place >= 0 && p_place < (int)crowd->occ.size() && crowd->occ[(size_t)p_place] >= 0; }
	// The nearest point of the pavement to p_at (within p_max_d): {ok, at (on the pavement, its height), yaw (along it),
	// edge (the kerb's side: a unit vector to the road), half_width}. Pavements are outdoors: never in or on a building.
	Dictionary pavement_near(const Vector3 &p_at, double p_max_d) const;
	// (audits) every pavement and crossing as points p_step metres apart, at their height
	PackedVector3Array walk_points(double p_step) const;
	PackedVector2Array map_lines(int p_kind) const;   // the phone's map: pavements (0) or crossings (1) as (x, z) pairs
	// the phone's map: every enterable room's door (x, z, the shop's kind); its name
	PackedVector3Array map_rooms() const;
	String room_name(int p_i) const;
	// (audits) the same over the WHOLE width people may use: on each pavement and crossing a row of points across it
	// (from -half width + p_margin to +half width - p_margin, p_across apart) every p_step metres along it.
	// {points: PackedVector3Array, kinds: PackedByteArray (0 pavement, 1 crossing)}
	Dictionary walk_points_across(double p_step, double p_across, double p_margin) const;
	// the people round a point: id, at, yaw, speed, mode, act, state, party
	Array people_near(const Vector3 &p_at, double p_radius) const;
	// what happened since the last call: [type, id, aux, f] each (ped_crowd.h E_*); also sent as the signal "crowd_event"
	Array take_events();
	Dictionary stats() const;
	// (30 Nov, tests: tests/people/test_ragdoll.gd) the graded reactions: a touch as if the player came at p_vel from
	// p_from (the same grading and effects as a real one, the player's too); the reaction of a walker now; the counts and
	// the cost; the new body a walker is drawn as (or null)
	int react_poke(int p_walker, const Vector3 &p_vel, const Vector3 &p_from);
	int react_hit(int p_walker, const Vector3 &p_impulse, bool p_down);
	Dictionary react_state(int p_walker);
	Dictionary react_stats() const;
	Object *trav_body_of(int p_walker);
	// one line for the test app's log: how many, what it cost, since the last call
	String report();
	pc::Crowd *brain() { return crowd; }
};


#ifdef TRAV_IN_GAME
// what a new body is told each tick (TravBody reads its tape's sample()): filled by CityCrowd::trav_people_update
class CityTravTape : public Node {
	GDCLASS(CityTravTape, Node)
protected:
	static void _bind_methods();
public:
	Dictionary s;
	Dictionary sample() const { return s; }
};
#endif

} // namespace godot

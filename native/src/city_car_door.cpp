// Getting into and out of a car (Yasin, 20 Nov: "WE NEED A GET INTO CAR, GET OUT OF CAR ANIMATION TOO. CARS DOORS SHOULD
// OPEN, SEATING IN, DOOR CLOSE, THEN WE CAN DRIVE OFF"). As the bicycle's rider: a figure of the car's own (the driver),
// in the player's body and clothes, plays it while the player is hidden; it stays at the wheel while he drives.
//  IN:  he walks to the door (round the front if he is on the far side), faces it, reaches and the door opens; turns his
//       back to the seat and sits in (Sitting_Enter, his root moved so his hips end on the seat), swings round to face
//       forward, the door closes: the wheel is his.
//  OUT: the door opens, he swings round to face out, stands up out of it (Sitting_Exit) by the door: he is the player
//       again (free to walk) while the door closes behind him.
// The door is drawn by car_paint.gdshader (set_door); the places come from the model (door_spot, seat_hips).
#include "city_car.h"
#include "car_models.h"
#include "city_ped.h"
#include "city_bike.h"
#include "city_player.h"
#include "city_crowd.h"

#include <godot_cpp/classes/object.hpp>
#include <godot_cpp/classes/character_body3d.hpp>
#include <godot_cpp/classes/class_db_singleton.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/shader.hpp>
#include <godot_cpp/classes/shader_material.hpp>
#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/camera3d.hpp>
#include <godot_cpp/classes/viewport.hpp>
#include <godot_cpp/variant/utility_functions.hpp>
#include "el_sfx.h"

#include <algorithm>
#include <cmath>

namespace godot {

namespace {
inline float ssf(float a, float b, float x) { const float k = std::min(std::max((x - a) / (b - a), 0.0f), 1.0f); return k * k * (3.0f - 2.0f * k); }
inline float wrapa(float a) { a = std::fmod(a + 3.14159265f, 6.2831853f); if (a < 0.0f) a += 6.2831853f; return a - 3.14159265f; }
const StringName &C_WALK() { static const StringName s("ual/Walk_Loop"); return s; }
const StringName &C_IDLE() { static const StringName s("ual/Idle_Loop"); return s; }
const StringName &C_REACH() { static const StringName s("ual/Interact"); return s; }
const StringName &C_SIT_IN() { static const StringName s("ual/Sitting_Enter"); return s; }
const StringName &C_SIT() { static const StringName s("ual/Sitting_Idle_Loop"); return s; }
const StringName &C_SIT_OUT() { static const StringName s("ual/Sitting_Exit"); return s; }
const StringName &C_DRIVE() { static const StringName s("ual/Driving_Loop"); return s; }
const StringName &C_MX_IN() { static const StringName s("mx/Entering_Car"); return s; }
const StringName &C_MX_OUT() { static const StringName s("mx/Exiting_Car"); return s; }
}

Vector3 CityCar::get_driver_hips() const { return driver && driver->is_visible() ? driver->bone_world("Bip01_Pelvis") : Vector3(); }

CityPlayer *CityCar::door_player() const {
	return dr_player ? Object::cast_to<CityPlayer>(ObjectDB::get_instance(ObjectID(dr_player))) : nullptr;
}

bool CityCar::enter(CityPlayer *p_pl) {
	if (!made || !p_pl || dr_state != DR_NONE) return false;
	if (Node *tc = p_pl->get_trav_car()) {      // the new character: his own body plays it (TravCar)
		if (!has_meta("car_marks")) return false;
		String how;
		if (has_meta("parked_take")) how = locked && !window_out[0] ? "break+hotwire" : "hotwire";      // (a parked car: no key)
		else if (locked && !window_out[0]) how = "break";
		// the nearer front door (29 Nov, Yasin's list: "no way to get in on the passenger side"): on the car's right half he
		// gets in by the passenger's door and shuffles across to the wheel (TravCar "shuffle")
		int side = 0;
		{
			const Dictionary mk = get_meta("car_marks");
			const Vector3 l = get_global_transform().affine_inverse().xform(p_pl->get_global_position());
			if ((double)l.x < -0.25 * (double)mk.get("half_w", 0.9)) side = 1;
		}
		if (side == 1) {
			if (has_meta("parked_take")) how = locked && !window_out[1] ? "break+hotwire" : "hotwire";
			else how = locked && !window_out[1] ? "break" : "";
			how += "+shuffle";
		}
		if (!(bool)tc->call("enter", this, side, how)) return false;
		dr_player = p_pl->get_instance_id();
		dr_state = DR_TRAV_IN; dr_t = 0.0f;
		return true;
	}
	if (!driver) {
		driver = memnew(CityPed);
		// (Yasin, 21 Nov: "old ones look terrible ... just use mixamos": the driver plays the takes too)
		driver->set_body_id("M1");
		add_child(driver);
		driver->set_as_top_level(true);
	}
	if (CityPed *pf = p_pl->figure()) {   // he looks as the player does
		const Ref<Mesh> m = pf->get_body_mesh(); const Ref<ShaderMaterial> lk = pf->get_look();
		if (m.is_valid()) driver->become(pf->get_body(), m, lk.is_valid() ? Ref<ShaderMaterial>(lk->duplicate()) : Ref<ShaderMaterial>(), false);
	}
	dr_player = p_pl->get_instance_id();
	dr_at = p_pl->get_global_position(); dr_at.y -= 0.05f;
	dr_yaw = p_pl->get_yaw();
	p_pl->set_riding(true);
	p_pl->set_ride_figure(driver);   // (the traversal character is drawn in this figure's pose: city_player.h)
	p_pl->view_vehicle(this);   // (his camera follows his body to the seat, then frames the car: the one camera)
	driver->set_visible(true);
	// the way to the door: straight, or round the front when he stands on the car's far side
	dr_path.clear();
	const Transform3D t = get_global_transform();
	const Vector3 l = t.affine_inverse().xform(dr_at);
	const cm::CarModel &m = cm::MODELS[std::min(std::max(model, 0), cm::N_MODELS - 1)];
	if (l.x < m.half_w * 0.5f) {
		const float zf = l.z > 0.0f ? m.half_len + 0.7f : -(m.half_len + 0.7f);
		dr_path.push_back(Vector3(-(m.half_w + 0.6f), 0.0f, zf));
		dr_path.push_back(Vector3(m.half_w + 0.6f, 0.0f, zf));
	}
	{   // Mixamo's way in: the walk ends where its first frame stands (worked back from its seated end)
		float ry = 0.0f;
		if (mx_car_root(true, ry)) {
			const StringName c = C_MX_IN();
			const Transform3D r = door_root(c, driver->clip_len(c), seat_hips(), ry);
			Vector3 st = t.affine_inverse().xform(r.origin); st.y = 0.0f;
			dr_path.push_back(st); dr_mx_yaw = ry;
		} else { dr_path.push_back(door_spot()); dr_mx_yaw = 1e9f; }
	}
	dr_state = DR_WALK; dr_t = 0.0f; dr_k = 0;
	return true;
}

bool CityCar::leave() {
	if (dr_state == DR_TRAV_SEATED) {      // the new character: calmly, in a hurry (still rolling), or diving out (moving)
		Node *tc = trav_car();
		if (!tc) return false;
		const float v = get_linear_velocity().length();
		const String how = v > 2.5f ? "dive" : (v > 0.8f ? "hurry" : "calm");      // (the speeds are mine)
		if (!(bool)tc->call("exit", how)) return false;
		take_wheel(false);
		if (how == "dive") set_controls(0.0, 0.0, 0.0, 0.0, false);      // (nobody at the wheel: it rolls on)
		dr_state = DR_TRAV_OUT; dr_t = 0.0f;
		return true;
	}
	if (dr_state != DR_SEATED || get_linear_velocity().length() > 2.5f) return false;
	take_wheel(false);
	float ry = 0.0f;
	if (mx_car_root(false, ry)) { dr_state = DR_MX_OUT; dr_t = 0.0f; dr_mx_yaw = ry; driver->set_next_blend(0.0); return true; }   // (Mixamo's way out: a cut from the seated pose, his hips on the seat in both)
	dr_state = DR_OPEN_OUT; dr_t = 0.0f;
	return true;
}

bool CityCar::mx_car_root(bool p_in, float &r_yaw) const {
	if (!driver) return false;
	const StringName c = p_in ? C_MX_IN() : C_MX_OUT();
	const double L = driver->clip_len(c);
	if (L <= 0.0) return false;
	// the clip's own turn (meta yaw): the way in ends facing forward (0 in the car's frame), the way out starts so
	const float y = (float)driver->clip_curve(c, "yaw", p_in ? L : 0.0, 0.0);
	r_yaw = -y;
	return true;
}

// the root that puts a clip's hips at a place (node frame of the car), the figure turned by yaw (car frame)
Transform3D CityCar::door_root(const StringName &p_clip, double p_t, const Vector3 &p_hips, float p_yaw) const {
	const Transform3D t = get_global_transform();
	const Basis b = t.basis.orthonormalized() * Basis(Vector3(0, 1, 0), p_yaw);
	const Vector3 hips_w = t.xform(p_hips);
	return Transform3D(b, hips_w - b.xform(driver->clip_hips_at(p_clip, p_t)));
}

// seated: his feet on the pedals in the footwell, his hands on the wheel (else the seated clip's legs went down through the
// floor and his feet showed under the sill: tests/game/test_car_entry.gd); p_w 0..1 as he swings in or out
void CityCar::door_reach(float p_w) {
	p_w = 0.0f;   // (no reach to the wheel and pedals (Yasin, 21 Nov: "you still add things to them like jumps, remove all your modifications", "they are breaking every animation": the clips play as Mixamo made them))
	if (!driver || !driver->skeleton()) return;
	if (!dr_reach) { dr_reach = memnew(BikeReach); driver->skeleton()->add_child(dr_reach); }
	dr_reach->set_active(p_w > 0.001f); dr_reach->set_influence(p_w);
	if (p_w <= 0.001f) return;
	const Vector3 h = seat_hips();
	for (int s = 0; s < 2; s++) {
		const float sx = s == 0 ? 0.11f : -0.11f;
		dr_reach->foot_l[s] = Vector3(h.x + sx, door_lo.y + 0.12f, h.z + 0.80f);
		dr_reach->hand_l[s] = Vector3(h.x + (s == 0 ? 0.19f : -0.19f), h.y + 0.42f, h.z + 0.48f);
	}
	dr_reach->frame_id = get_instance_id();
	dr_reach->lean = 0.0f; dr_reach->hand_turn = 0.0f;
}

Node *CityCar::trav_car() const {
	CityPlayer *pl = door_player();
	return pl ? pl->get_trav_car() : nullptr;
}

// An NPC in this car for a hijack: a new body on the traversal system, as the crowd makes one (city_crowd_trav.cpp:
// TravBody, its NPC character, lite, no layer), with a TravCar of its own; seated at once. Its body is one of the
// new people (res://traversal/npc), picked by p_pick.
CharacterBody3D *CityCar::make_occupant(int p_side, int p_pick) {
	ClassDBSingleton *db = ClassDBSingleton::get_singleton();
	if (!db->class_exists("TravBody") || !db->class_exists("TravNpcCharacter") || !db->class_exists("TravCar") || !get_parent()) return nullptr;
	static std::vector<String> *ids_p = new std::vector<String>();      // (never destroyed: see city_car.cpp's marks cache)
	std::vector<String> &ids = *ids_p;
	if (ids.empty()) {
		ResourceLoader *rl = ResourceLoader::get_singleton();
		for (int n = 1; n <= 60; n++) {
			const String id = String("npc_") + String::num_int64(n).pad_zeros(2);
			if (rl->exists(String("res://traversal/npc/") + id + String(".scn"))) ids.push_back(id);
		}
	}
	if (ids.empty()) return nullptr;
	CharacterBody3D *b = Object::cast_to<CharacterBody3D>((Object *)db->instantiate("TravBody"));
	if (!b) return nullptr;
	b->set_name(String("CarPerson") + String::num_int64(p_side));
	b->set_collision_layer(0);
	b->set_collision_mask(1);
	get_parent()->add_child(b);
	b->set_global_position(t_seat_world(p_side));
	const char *parts[3][2] = { { "TravNpcCharacter", "Character" }, { "TravCar", "Car" }, { "TravHold", "Hold" } };
	for (int j = 0; j < 3; j++) {
		Node *n = Object::cast_to<Node>((Object *)db->instantiate(parts[j][0]));
		if (!n) continue;
		n->set_name(parts[j][1]);
		n->set("body", b);
		if (j == 0) n->set("model_path", String("res://traversal/npc/") + ids[(size_t)(p_pick % (int)ids.size())] + String(".scn"));
		b->add_child(n);
	}
	if (b->has_method("show_capsule")) b->call("show_capsule", false);
	b->set("lite", true);
	if (Node *tc = b->get_node_or_null(NodePath("Car"))) tc->call("sit_in", this, p_side);
	return b;
}

Vector3 CityCar::t_seat_world(int p_side) const {
	Vector3 h = seat_hips();
	if (has_meta("car_marks")) {
		const Array a = Dictionary(get_meta("car_marks")).get(p_side == 0 ? "seat_hips" : "seat_hips_p", Array());
		if (a.size() == 3) h = Vector3((real_t)(double)a[0], (real_t)(double)a[1], (real_t)(double)a[2]);
	}
	return get_global_transform().xform(h);
}

bool CityCar::hijack(CityPlayer *p_pl, const String &p_how, bool p_fight, bool p_passenger) {
	Node *tc = p_pl ? p_pl->get_trav_car() : nullptr;
	if (!made || !tc || dr_state != DR_NONE || !has_meta("car_marks")) return false;
	const int pick = (int)(get_instance_id() % 97u);
	for (int s = 0; s < 2; s++) {
		if (occ[s]) { occ[s]->queue_free(); occ[s] = nullptr; }
		if (s == 1 && !p_passenger) continue;
		occ[s] = make_occupant(s, pick + s * 13);
		occ_gone[s] = 0.0;
	}
	Node *v = occ[0] ? occ[0]->get_node_or_null(NodePath("Car")) : nullptr;
	Node *p = occ[1] ? occ[1]->get_node_or_null(NodePath("Car")) : nullptr;
	if (v) v->call("fight_back", p_fight);
	if (!(bool)tc->call("hijack", this, p_how, v, p)) return false;
	dr_player = p_pl->get_instance_id();
	dr_state = DR_TRAV_IN; dr_t = 0.0f;
	return true;
}

void CityCar::break_window(int p_side) {
	if (p_side < 0 || p_side > 1 || window_out[p_side]) return;
	window_out[p_side] = true;
	locked = false;
	// the glass goes: drawn as a hole with a jagged fringe of shards (the door's own material onto the paint shader's
	// GLASS_OUT variant, made once from its code; the window's box from the marks: glass_l / glass_r), and its sound (the
	// crash sounds' own glass)
	if (p_side < 2 && door_vis[p_side] && mat_door[p_side].is_valid() && has_meta("car_marks")) {
		const Dictionary g = Dictionary(get_meta("car_marks")).get(p_side == 0 ? "glass_l" : "glass_r", Dictionary());
		const Ref<Shader> base = mat_door[p_side]->get_shader();
		if (g.has("lo") && base.is_valid()) {
			static Ref<Shader> *out_sh = new Ref<Shader>();      // (never destroyed: see city_car.cpp's marks cache)
			if (out_sh->is_null()) {
				String code = base->get_code();
				const int nl = code.find("\n");
				code = nl >= 0 ? code.substr(0, nl + 1) + String("#define GLASS_OUT\n") + code.substr(nl + 1) : String("#define GLASS_OUT\n") + code;
				out_sh->instantiate();
				(*out_sh)->set_code(code);
			}
			const Array lo = g["lo"], hi = g["hi"];
			mat_door[p_side]->set_shader(*out_sh);
			mat_door[p_side]->set_shader_parameter("glass_lo", Vector3((real_t)(double)lo[0], (real_t)(double)lo[1], (real_t)(double)lo[2]));
			mat_door[p_side]->set_shader_parameter("glass_hi", Vector3((real_t)(double)hi[0], (real_t)(double)hi[1], (real_t)(double)hi[2]));
		}
	}
	elsfx::play(this, "res://audio/sfx/car/glass_shatter_", -2.0f, 0.03f, Vector3(p_side == 0 ? 0.9f : -0.9f, 1.0f, 0.2f), 30.0f);
}

// the new character in or at the car (DR_TRAV_*): every physics step
void CityCar::trav_update(double p_delta) {
	// the people of a hijack, once out and running (29 Nov, Yasin's list: "People in a hijacked car run off and disappear
	// instead of joining the crowd"): handed to the crowd (CityCrowd::adopt_robbed: a walker where he is, who runs on
	// away from the player, calls, then lives as the crowd does) and this body put away. The crowd draws him with its own
	// body, so the change is made where it cannot be seen: out of the camera's view or past 22 m (the crowd's near band),
	// or 6 s after he got out at the latest. Until then, his run over, he walks on away from the car. With no crowd (a
	// test) he is put away 8 s after he stopped, as before. All numbers mine.
	for (int s = 0; s < 2; s++) {
		if (!occ[s]) continue;
		Node *oc = occ[s]->get_node_or_null(NodePath("Car"));
		const String oph = oc ? (String)oc->get("phase") : String();
		const bool moving = (bool)occ[s]->call("in_move");
		const bool out = !oc || (!(bool)oc->get("in_car") && (oph == "flee" || oph == String()));
		const Vector3 at = occ[s]->get_global_position();
		if (CityCrowd::the) {
			occ_gone[s] = out ? occ_gone[s] + p_delta : 0.0;
			if (!out) continue;
			if (oph == String() && !moving && !(bool)occ[s]->get("auto_on")) {      // his run is over: on, away from the car
				Vector3 away = at - get_global_position(); away.y = 0.0f;
				if (away.length() < 0.1f) away = get_global_transform().basis.get_column(0);
				occ[s]->set("auto_to", at + away.normalized() * 30.0f);
				occ[s]->set("auto_on", true);
			}
			bool unseen = true;
			if (Viewport *vp = get_viewport()) if (Camera3D *cam = vp->get_camera_3d()) {
				const Vector3 head = at + Vector3(0.0f, 1.0f, 0.0f);
				unseen = !cam->is_position_in_frustum(head) || cam->get_global_position().distance_to(head) > 22.0f;
			}
			if ((unseen && occ_gone[s] > 0.5) || occ_gone[s] > 6.0) {
				const Vector3 f = -occ[s]->get_global_transform().basis.get_column(2);
				if (CityCrowd::the->adopt_robbed(at, std::atan2((double)f.x, (double)f.z)) >= 0) occ_joined++;
				occ[s]->queue_free(); occ[s] = nullptr;
			}
			continue;
		}
		const bool idle = !oc || (oph == String() && !moving);
		occ_gone[s] = idle ? occ_gone[s] + p_delta : 0.0;
		if (occ_gone[s] > 8.0) { occ[s]->queue_free(); occ[s] = nullptr; }      // (8 s: mine)
	}
	if (dr_state < DR_TRAV_IN) return;
	CityPlayer *pl = door_player();
	Node *tc = trav_car();
	if (!pl || !tc) { dr_state = DR_NONE; dr_player = 0; return; }
	Object *bd = pl->get_traversal_body();
	const String ph = tc->get("phase");
	const bool moving = bd && (bool)bd->call("in_move");
	switch (dr_state) {
		case DR_TRAV_IN:
			// on foot to the door (or at the window with a gun) he is the player; from the take's start he rides
			if (!dr_riding && (ph == "align" || ph == "in" || ph == "elbow" || ph == "pull")) { pl->set_car_riding(true); pl->view_vehicle(this); dr_riding = true; }
			if ((bool)tc->get("in_car") && (bool)tc->get("engine_on")) { dr_state = DR_TRAV_SEATED; take_wheel(true); }
			else if (ph == String() && !moving) {      // he walked away from it (the stick) or it could not be done
				if (dr_riding) { pl->set_car_riding(false); pl->take_view(); }
				dr_riding = false; dr_state = DR_NONE; dr_player = 0;
			}
			break;
		case DR_TRAV_SEATED:
			tc->set("steer", (double)-c_steer);      // (the car: + = left; TravCar: + = right)
			tc->set("reversing", dir == -1 && car.speed < -0.3f);
			break;
		case DR_TRAV_OUT:
			if (ph == String() && !moving) {
				pl->set_car_riding(false); pl->take_view();
				dr_riding = false; dr_state = DR_NONE; dr_t = 0.0f; dr_player = 0; lock_sound();
			}
			break;
		default: break;
	}
}

void CityCar::door_update(double p_delta) {
	trav_update(p_delta);
	if (dr_state == DR_NONE || !driver || dr_state >= DR_TRAV_IN) return;
	const float dt = (float)p_delta;
	dr_t += dt;
	const Transform3D t = get_global_transform();
	const Vector3 fw = t.basis.get_column(2), sd = t.basis.get_column(0);
	const float car_yaw = std::atan2(fw.x, fw.z);
	// in the car's frame the figure faces: out of the door (+x) = yaw +pi/2, forward = 0, at the door (-x) = -pi/2
	const float Y_OUT = 1.5707963f, Y_IN = -1.5707963f, Y_FWD = 0.0f;
	const Vector3 spot = door_spot(), hips = seat_hips();
	CityPlayer *pl = door_player();
	switch (dr_state) {
		case DR_WALK: {
			Vector3 target = t.xform(dr_path[std::min(dr_k, (int)dr_path.size() - 1)]);
			Vector3 d = target - dr_at; d.y = 0.0f;
			const float dist = d.length(), v = 1.3f;
			if (dist < 0.06f) {
				if (++dr_k >= (int)dr_path.size()) { dr_state = DR_FACE; dr_t = 0.0f; }
				break;
			}
			const Vector3 step = d / dist * std::min(dist, v * dt);
			dr_at += step;
			dr_at.y = t.origin.y + (t.basis.get_column(1).normalized() * 0.0f).y;   // (on the ground the car stands on)
			const float want = std::atan2(d.x, d.z);
			dr_yaw += std::min(std::max(wrapa(want - dr_yaw), -8.0f * dt), 8.0f * dt);
			driver->drive(Transform3D(Basis(Vector3(0, 1, 0), dr_yaw), dr_at), C_WALK(), v / 0.91, -1.0);
		} break;
		case DR_FACE: {   // face the door (Mixamo's way in: the way its first frame faces)
			const float want = dr_mx_yaw < 1e8f ? car_yaw + dr_mx_yaw : car_yaw + Y_IN;
			dr_yaw += std::min(std::max(wrapa(want - dr_yaw), -6.0f * dt), 6.0f * dt);
			driver->drive(Transform3D(Basis(Vector3(0, 1, 0), dr_yaw), dr_at), C_IDLE(), 1.0, -1.0);
			if (std::fabs(wrapa(want - dr_yaw)) < 0.05f || dr_t > 0.6f) { dr_state = dr_mx_yaw < 1e8f ? DR_MX_IN : DR_OPEN_IN; dr_t = 0.0f; if (dr_mx_yaw < 1e8f) driver->set_next_blend(0.5); }
		} break;
		case DR_OPEN_IN: {   // he reaches for the handle and pulls it open (the door swings out round him: he steps back a little)
			const float T = 0.75f;
			set_door(ssf(0.2f, T, dr_t));
			const Vector3 back = dr_at + sd * (0.12f * ssf(0.2f, T, dr_t));
			driver->drive(Transform3D(Basis(Vector3(0, 1, 0), dr_yaw), back), C_REACH(), 1.0, -2.0);
			if (dr_t >= T) { dr_state = DR_SIT_IN; dr_t = 0.0f; dr_at = back; dr_from = driver->get_global_transform(); }
		} break;
		case DR_SIT_IN: {   // back to the seat, down into it: the root carried so the hips end on the seat
			const float L = (float)std::max(driver->clip_len(C_SIT_IN()), 0.8);
			const float u = std::min(dr_t / L, 1.0f);
			const Transform3D end = door_root(C_SIT_IN(), L, hips, Y_OUT);
			const Transform3D start(Basis(Vector3(0, 1, 0), car_yaw + Y_OUT), dr_from.origin);
			const float k = ssf(0.0f, 1.0f, u), kr = ssf(0.0f, 0.35f, u);
			const Basis b = Basis(Quaternion(dr_from.basis.orthonormalized()).slerp(Quaternion(end.basis), kr));
			driver->drive(Transform3D(b, start.origin.lerp(end.origin, k)), C_SIT_IN(), 1.0, -2.0);
			if (dr_t >= L) { dr_state = DR_TURN_IN; dr_t = 0.0f; }
		} break;
		case DR_TURN_IN: {   // seated, he swings his legs in and faces forward
			const float T = 0.7f, k = ssf(0.0f, T, dr_t);
			driver->drive(door_root(C_SIT(), 0.0, hips, Y_OUT + (Y_FWD - Y_OUT) * k), C_SIT(), 1.0, -1.0);
			door_reach(ssf(0.4f, 1.0f, k));
			if (dr_t >= T) { dr_state = DR_CLOSE_IN; dr_t = 0.0f; }
		} break;
		case DR_CLOSE_IN: {
			const float T = 0.5f;
			set_door(1.0f - ssf(0.0f, T, dr_t));
			driver->drive(door_root(C_DRIVE(), 0.0, hips, Y_FWD), C_DRIVE(), 1.0, -1.0);
			door_reach(1.0f);
			if (dr_t >= T) { dr_state = DR_SEATED; dr_t = 0.0f; take_wheel(true); }
		} break;
		case DR_SEATED:
			driver->drive(door_root(C_DRIVE(), 0.0, hips, Y_FWD), C_DRIVE(), 1.0, -1.0);
			door_reach(1.0f);
			break;
		case DR_OPEN_OUT: {
			const float T = 0.6f;
			set_door(ssf(0.0f, T, dr_t));
			driver->drive(door_root(C_SIT(), 0.0, hips, Y_FWD), C_SIT(), 1.0, -1.0);
			door_reach(1.0f);
			if (dr_t >= T) { dr_state = DR_TURN_OUT; dr_t = 0.0f; }
		} break;
		case DR_TURN_OUT: {
			const float T = 0.6f, k = ssf(0.0f, T, dr_t);
			driver->drive(door_root(C_SIT(), 0.0, hips, Y_FWD + (Y_OUT - Y_FWD) * k), C_SIT(), 1.0, -1.0);
			door_reach(1.0f - ssf(0.0f, 0.6f, k));
			if (dr_t >= T) { dr_state = DR_STAND_OUT; dr_t = 0.0f; door_reach(0.0f); }
		} break;
		case DR_STAND_OUT: {   // up and out: from the seat to standing by the door
			const float L = (float)std::max(driver->clip_len(C_SIT_OUT()), 0.8);
			const float u = std::min(dr_t / L, 1.0f);
			const Transform3D start = door_root(C_SIT_OUT(), 0.0, hips, Y_OUT);
			const Vector3 end_at = t.xform(spot + Vector3(0.1f, 0.0f, 0.0f));
			const Transform3D last = door_root(C_SIT_OUT(), L, hips, Y_OUT);   // (where the clip alone would leave him)
			const float k = ssf(0.0f, 1.0f, u);
			const Vector3 at = start.origin + (Vector3(end_at.x, start.origin.y, end_at.z) - Vector3(last.origin.x, start.origin.y, last.origin.z)) * k;
			Vector3 at2 = at; at2.y = start.origin.y + (end_at.y - start.origin.y) * k;
			driver->drive(Transform3D(start.basis, at2), C_SIT_OUT(), 1.0, -2.0);
			if (dr_t >= L) {
				const Transform3D now = driver->get_global_transform();
				const Vector3 f = now.basis.get_column(2);
				Vector3 stand = now.origin + now.basis.xform(driver->clip_hips_at(C_SIT_OUT(), L)) - now.basis.xform(driver->clip_hips_at(C_IDLE(), 0.0));
				stand.y = t.origin.y;
				driver->set_visible(false);
				if (pl) { pl->set_riding(false); pl->stand_at(stand + Vector3(0, 0.05f, 0), std::atan2(f.x, f.z)); pl->take_view(); }
				dr_state = DR_CLOSE_OUT; dr_t = 0.0f;
			}
		} break;
		case DR_MX_IN: {   // Mixamo's Entering_Car: the door as his hand opens it, in and down, the door shut as he settles
			const StringName c = C_MX_IN();
			const float L = (float)std::max(driver->clip_len(c), 0.5);
			const float u = std::min(dr_t / L, 1.0f);
			Transform3D rin = door_root(c, L, hips, dr_mx_yaw); rin.origin.y = t.origin.y;   // (its root on the ground he stands on: the seat placing it put it 22 cm off)
			driver->drive(rin, c, 1.0, -2.0);
			set_door(ssf(0.14f, 0.32f, u) * (1.0f - ssf(0.84f, 0.98f, u)));
			door_reach(ssf(0.9f, 1.0f, u));
			if (dr_t >= L) { dr_state = DR_SEATED; dr_t = 0.0f; set_door(0.0f); take_wheel(true); driver->set_next_blend(0.0); }   // (into the driving pose as a cut: both have his hips on the seat; a blend swung them out through the car)
		} break;
		case DR_MX_OUT: {   // Mixamo's Exiting_Car: the door as he pushes out, out and up, the door swung shut behind him
			const StringName c = C_MX_OUT();
			const float L = (float)std::max(driver->clip_len(c), 0.5);
			const float u = std::min(dr_t / L, 1.0f);
			Transform3D r = door_root(c, 0.0, hips, dr_mx_yaw); r.origin.y = t.origin.y;   // (its root on the ground)
			driver->drive(r, c, 1.0, -2.0);
			set_door(ssf(0.03f, 0.18f, u) * (1.0f - ssf(0.72f, 0.92f, u)));
			door_reach(1.0f - ssf(0.0f, 0.12f, u));
			if (dr_t >= L) {
				Vector3 end = r.xform(driver->clip_hips_at(c, L)); end.y = t.origin.y;
				const float yaw_end = std::atan2(r.basis.get_column(2).x, r.basis.get_column(2).z) + (float)driver->clip_curve(c, "yaw", L, 0.0);
				driver->set_visible(false); door_reach(0.0f); set_door(0.0f);
				if (pl) { pl->set_riding(false); pl->stand_at(end + Vector3(0, 0.05f, 0), yaw_end); pl->take_view(); }
				dr_state = DR_NONE; dr_t = 0.0f; dr_player = 0; lock_sound();
			}
		} break;
		case DR_CLOSE_OUT: {
			const float T = 0.5f;
			set_door(1.0f - ssf(0.15f, T, dr_t));
			if (dr_t >= T) { dr_state = DR_NONE; dr_t = 0.0f; dr_player = 0; lock_sound(); }
		} break;
		default: break;
	}
}

} // namespace godot

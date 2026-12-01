// PeoplePlaces: the tool that finds the places people go (see ped_places.h), all C++. It reads what the map already
// holds: the layout (which piece stands where), every piece's own props (benches, bus stop signs, picnic tables, beach
// umbrellas, cafe tables) and buildings (houses, flats), the interiors' shop list (every shop door with its kind and
// name) and the walk graph of streets.bin, and ties each place to the pavement one leaves for it.
// Run by tools/city/traffic/make_places.gd after the streets tool. Nothing here runs in the game.
#include "people_places.h"

#include "walk_graph.h"   // (1 Dec: the walk graph, walkg::Graph; before, the crowd's own, pc::Crowd)
#include "street_build.h"

#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/image.hpp>
#include <godot_cpp/classes/json.hpp>
#include <godot_cpp/classes/mesh.hpp>
#include <godot_cpp/classes/mesh_instance3d.hpp>
#include <godot_cpp/classes/multi_mesh.hpp>
#include <godot_cpp/classes/multi_mesh_instance3d.hpp>
#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/packed_scene.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/core/class_db.hpp>
#include <godot_cpp/variant/packed_vector3_array.hpp>
#include <godot_cpp/variant/utility_functions.hpp>

#include <algorithm>
#include <cmath>
#include <map>
#include <string>
#include <vector>

namespace godot {

namespace {

enum { R_BENCH = 0, R_BUS_SIGN = 1, R_PICNIC = 2, R_PATIO = 3, R_BEACH = 4, R_PLAY = 5, R_HOME = 6, R_BBQ = 7, R_BOX = 8, R_BIN = 9, R_MAIL = 10, R_TOWER = 11, R_HOSE = 12, R_PLAYS = 13, R_WORK = 14, R_POLE = 15, R_MANHOLE = 16 };

struct Rec {   // one thing of a piece, in the piece's own frame
	int type = 0;
	Transform3D xf;
	Vector3 front = Vector3(0, 0, 1), along = Vector3(1, 0, 0);   // (benches, tables: in the prop's own frame)
	float half = 0.8f;
	int people = 1;
	AABB box;   // R_BOX: a building's meshes, in its own frame (29 Nov: yard spots inside a building are refused)
};

// (29 Nov) the box round every mesh under a building, in the building's own frame
void box_of(Node *n, const Transform3D &to_bld, AABB &r_box, bool &r_any) {
	MeshInstance3D *mi = Object::cast_to<MeshInstance3D>(n);
	if (mi && mi->get_mesh().is_valid()) {
		const AABB b = to_bld.xform(mi->get_aabb());
		if (r_any) r_box = r_box.merge(b); else { r_box = b; r_any = true; }
	}
	for (int c = 0; c < n->get_child_count(); c++) {
		Node *ch = n->get_child(c);
		Node3D *c3 = Object::cast_to<Node3D>(ch);
		box_of(ch, c3 ? to_bld * c3->get_transform() : to_bld, r_box, r_any);
	}
}

// A bench's or table's shape: its long way, and which side its back is on (the points of its upper part lie there).
void shape_of(const Ref<Mesh> &mesh, Vector3 &r_front, Vector3 &r_along, float &r_half) {
	r_front = Vector3(0, 0, 1); r_along = Vector3(1, 0, 0); r_half = 0.8f;
	if (mesh.is_null() || mesh->get_surface_count() < 1) return;
	const Array arr = mesh->surface_get_arrays(0);
	if (arr.size() <= Mesh::ARRAY_VERTEX) return;
	const PackedVector3Array v = arr[Mesh::ARRAY_VERTEX];
	if (v.size() < 3) return;
	Vector3 lo = v[0], hi = v[0];
	for (int i = 1; i < v.size(); i++) { lo = lo.min(v[i]); hi = hi.max(v[i]); }
	const Vector3 c = (lo + hi) * 0.5f, e = hi - lo;
	const bool long_x = e.x >= e.z;
	r_along = long_x ? Vector3(1, 0, 0) : Vector3(0, 0, 1);
	r_half = 0.5f * (long_x ? e.x : e.z);
	double back = 0.0; int n = 0;
	for (int i = 0; i < v.size(); i++) {
		if (v[i].y < lo.y + 0.62f * e.y) continue;
		back += long_x ? (v[i].z - c.z) : (v[i].x - c.x); n++;
	}
	const float s = (n > 0 && back / n > 0.0) ? -1.0f : 1.0f;   // the front is away from the back
	r_front = long_x ? Vector3(0, 0, s) : Vector3(s, 0, 0);
}

int type_of(const String &kit) {
	if (kit.begins_with("park_bench") || kit.begins_with("bench_bus_stop")) return R_BENCH;
	if (kit.begins_with("bus_stop_sign")) return R_BUS_SIGN;
	if (kit.begins_with("picnic_table")) return R_PICNIC;
	if (kit.begins_with("patio_set")) return R_PATIO;
	if (kit.begins_with("bbq_")) return R_BBQ;
	if (kit.begins_with("beach_umbrella") || kit.begins_with("lifeguard_tower")) return R_BEACH;
	if (kit.begins_with("play_structure") || kit.begins_with("bandstand")) return R_PLAY;
	return -1;
}

// (30 Nov) a prop that is a work spot of somebody's round (spots.bin); -1 none. Apart from type_of: a lifeguard tower is
// a beach place and a lifeguard's spot.
int spot_of(const String &kit) {
	if (kit.begins_with("trash_receptacle") || kit.begins_with("trash_cart") || kit.begins_with("dumpster")) return R_BIN;
	if (kit.begins_with("mailbox")) return R_MAIL;
	if (kit.begins_with("lifeguard_tower")) return R_TOWER;
	if (kit.begins_with("hose_reel")) return R_HOSE;
	if (kit.begins_with("play_structure") || kit.begins_with("swing_set")) return R_PLAYS;
	if (kit.begins_with("utility_pole")) return R_POLE;
	if (kit.begins_with("manhole_cover")) return R_MANHOLE;
	return -1;
}

// (30 Nov) a building where somebody works or goes at an hour (pc::W_*); -1 none
int work_of(const String &kit) {
	if (kit.contains("church") || kit.contains("chapel")) return pc::W_CHURCH;
	if (kit.contains("school") || kit.contains("university")) return pc::W_SCHOOL;
	if (kit.contains("ind_repair") || kit.contains("svc_carwash")) return pc::W_REPAIR;
	if (kit.contains("ind_warehouse") || kit.contains("ind_factory")) return pc::W_WAREHOUSE;
	if (kit.contains("com_kiosk")) return pc::W_KIOSK;
	if (kit.contains("com_gas_station")) return pc::W_GAS;
	if (kit.contains("hospital") || kit.contains("clinic")) return pc::W_HOSPITAL;
	if (kit.contains("lmk_") || kit.contains("city_hall") || kit.contains("museum") || kit.contains("pub_stadium") || kit.contains("civ_library")) return pc::W_LANDMARK;
	return -1;
}

int people_of(const String &kit) {   // how many live behind a building's door; 0 = not a home
	if (kit.begins_with("houses/")) return 1;
	if (kit.begins_with("apartments/")) return 4;
	if (kit.begins_with("ck/ck_apt")) return 6;
	if (kit.begins_with("urban/twr_condo") || kit.begins_with("urban/twr_hotel")) return 12;
	if (kit.contains("motel") || kit.contains("mod_apt_row")) return 4;
	return 0;
}

uint32_t hash2(float x, float z) {
	uint32_t h = (uint32_t)(int32_t)std::lround(x * 10.0f) * 73856093u ^ (uint32_t)(int32_t)std::lround(z * 10.0f) * 19349663u;
	h ^= h >> 15; h *= 2246822519u; h ^= h >> 13;
	return h;
}

} // namespace

PackedStringArray PeoplePlaces::build(const String &p_streets, const String &p_layout, const String &p_pieces_dir, const String &p_rooms) {
	PackedStringArray rep;
	data = pc::PlaceData();
	spots = pc::PlaceData();
	const PackedByteArray bytes = FileAccess::get_file_as_bytes(p_streets);
	sg::StreetData d;
	if (bytes.size() < 16 || !d.load(bytes.ptr(), (size_t)bytes.size())) { rep.push_back("PLACES ERROR no streets file: run make_streets.gd first"); return rep; }
	walkg::Graph *cw = new walkg::Graph();
	if (!cw->build(d)) { rep.push_back("PLACES ERROR the streets file has no pavements"); delete cw; return rep; }

	int n_kind[pc::PL_KINDS] = { 0 }, no_walk[pc::PL_KINDS] = { 0 }, n_there[pc::PL_KINDS] = { 0 };
	// (29 Nov) a park's, a beach's or a bench's place with no pavement within max_d is kept as one nobody walks to
	// (pc::Place::only_there: people are only ever already there), tied to the nearest pavement within this far for its
	// zone and its streamed cell. Yasin, 29 Nov: "the world looks empty because the npcs are programmed to populate
	// only the side walks ... can we populate those spaces too?"
	const float THERE_REACH = 800.0f;   // (only its zone and streamed cell come from that pavement: far beaches lie 250-800 m from one)
	// one place, tied to the pavement nearest to (wx, wz) within max_d; (tx, tz) = where the person ends up;
	// there: -1 never a place nobody walks to, 0 one only when no pavement is within max_d, 1 always one
	auto add = [&](int kind, float wx, float wz, float max_d, float tx, float ty, float tz, float yaw, int pose, int sub, int name, int there = -1) -> int {
		float u = 0, dist = 0, ax = 0, az = 0, ay = 0;
		int seg = there == 1 ? -1 : cw->nearest(wx, wz, max_d, u, dist, ax, az, ay);
		bool only = false;
		if (seg < 0 && there >= 0 && ty > -900.0f) { seg = cw->nearest(wx, wz, THERE_REACH, u, dist, ax, az, ay); only = seg >= 0; }
		if (seg < 0) { no_walk[kind]++; return -1; }
		pc::Place p;
		p.only_there = only ? 1 : 0;
		if (only) n_there[kind]++;
		p.kind = (uint8_t)kind; p.sub = (uint8_t)std::min(std::max(sub, 0), 255); p.zone = (uint8_t)cw->segs[seg].zone; p.pose = (uint8_t)pose;
		p.x = tx; p.y = ty; p.z = tz; p.yaw = yaw; p.seg = seg; p.u = u; p.ax = ax; p.az = az; p.name = name;
		if (ty < -900.0f) p.y = ay;
		data.places.push_back(p);
		n_kind[kind]++;
		return (int)data.places.size() - 1;
	};

	// (30 Nov) a work spot (spots.bin): tied to the pavement nearest (wx, wz) within max_d, never a place nobody walks to
	int spot_left_out = 0;
	// mode 0: at (tx, tz) facing tyaw; 1: `dist` m from the object toward the pavement (less than 0: away from it), facing
	// the object (face_out: away from it); 2: a door, a few steps in from the pavement toward the building (as a home's);
	// 3: on the pavement's line, facing the object. A spot more than 40 m from any pavement is one nobody walks to.
	auto add_spot = [&](int kind, int sub, float wx, float wz, float wy, float max_d, int mode, float dist, bool face_out, float tx, float tz, float tyaw) -> int {
		float u = 0, dl0 = 0, ax = 0, az = 0, ay = 0;
		const int seg = cw->nearest(wx, wz, max_d, u, dl0, ax, az, ay);
		if (seg < 0) { spot_left_out++; return -1; }
		pc::Place p;
		p.kind = (uint8_t)kind; p.sub = (uint8_t)std::max(sub, 0); p.zone = (uint8_t)cw->segs[seg].zone; p.pose = pc::POSE_STAND;
		p.x = tx; p.y = wy; p.z = tz; p.yaw = tyaw; p.seg = seg; p.u = u; p.ax = ax; p.az = az;
		const float dx = ax - wx, dz = az - wz, dl = std::max(std::sqrt(dx * dx + dz * dz), 0.01f), ux = dx / dl, uz = dz / dl;
		if (mode == 1) {
			const float d = dist >= 0.0f ? std::min(dist, std::max(dl - 0.3f, 0.0f)) : dist;
			p.x = wx + ux * d; p.z = wz + uz * d;
		} else if (mode == 2) {
			const float in_ = std::min(std::max(dl - 2.0f, 0.6f), 5.0f);
			p.x = ax - ux * in_; p.z = az - uz * in_; p.y = ay;
		} else if (mode == 3) { p.x = ax; p.z = az; p.y = ay; }
		if (mode != 0) { p.yaw = std::atan2(wx - p.x, wz - p.z); if (face_out) p.yaw = std::atan2(p.x - wx, p.z - wz); }
		if (mode == 1 && dist < 0.0f) p.yaw = std::atan2(p.x - wx, p.z - wz);   // (beside a tower: looking out, away from the town)
		p.only_there = dl > 40.0f ? 1 : 0;
		spots.places.push_back(p);
		return (int)spots.places.size() - 1;
	};

	// ---- the pieces: their props and buildings, each piece read once
	const Variant lv = JSON::parse_string(FileAccess::get_file_as_string(p_layout));
	if (lv.get_type() != Variant::DICTIONARY) { rep.push_back("PLACES ERROR no layout (" + p_layout + ")"); delete cw; return rep; }
	const Array inst = ((Dictionary)lv).get("instances", Array());
	std::map<std::string, std::vector<Rec>> pieces;
	ResourceLoader *rl = ResourceLoader::get_singleton();
	std::vector<Vector3> patios;   // cafe tables are tied to a shop afterwards
	std::vector<Transform3D> patio_xf, bbqs;   // (29 Nov) a patio set's whole frame (a yard's seats face its table); the grills in yards
	std::vector<std::pair<Transform3D, AABB>> boxes;   // (29 Nov) every building's box in the world
	int n_inst = 0, n_missing = 0, benches_back_to_street = 0, benches = 0;
	for (int ii = 0; ii < inst.size(); ii++) {
		const Dictionary in = inst[ii];
		const String piece = in.get("piece", "");
		const std::string key = piece.utf8().get_data();
		auto it = pieces.find(key);
		if (it == pieces.end()) {
			std::vector<Rec> recs;
			const String path = p_pieces_dir + piece + String(".scn");
			if (rl->exists(path)) {
				Ref<PackedScene> ps = rl->load(path);
				Node *root = ps.is_valid() ? ps->instantiate() : nullptr;
				if (root) {
					Node3D *props = Object::cast_to<Node3D>(root->get_node_or_null(NodePath("Props")));
					if (props) {
						for (int c = 0; c < props->get_child_count(); c++) {
							Node3D *ch = Object::cast_to<Node3D>(props->get_child(c));
							if (!ch) continue;
							String nm = ch->get_name();
							if (!nm.ends_with("_near") || !nm.begins_with("prop_")) continue;
							nm = nm.substr(5, nm.length() - 10);
							const int ty0 = type_of(nm), sp0 = spot_of(nm);   // (30 Nov: and as a work spot)
							for (int pass_ = 0; pass_ < 2; pass_++) {
							const int ty = pass_ ? sp0 : ty0;
							if (ty < 0) continue;
							const Transform3D base = props->get_transform() * ch->get_transform();
							Rec r; r.type = ty;
							MultiMeshInstance3D *mmi = Object::cast_to<MultiMeshInstance3D>(ch);
							MeshInstance3D *mi = Object::cast_to<MeshInstance3D>(ch);
							if (mmi && mmi->get_multimesh().is_valid()) {
								Ref<MultiMesh> mm = mmi->get_multimesh();
								if (ty == R_BENCH || ty == R_PICNIC) shape_of(mm->get_mesh(), r.front, r.along, r.half);
								// (29 Nov) the transforms from the multimesh's own buffer: get_instance_transform asks the renderer, and
								// without one (headless) every instance came back at the piece's origin. The buffer is the file's.
								const PackedFloat32Array mb = mm->get_buffer();
								const int stride = 12 + (mm->is_using_colors() ? 4 : 0) + (mm->is_using_custom_data() ? 4 : 0);
								for (int k = 0; k < mm->get_instance_count(); k++) {
									Transform3D ik = mm->get_instance_transform(k);
									if (mm->get_transform_format() == MultiMesh::TRANSFORM_3D && mb.size() >= (int64_t)(k + 1) * stride) {
										const float *q = mb.ptr() + (size_t)k * stride;
										ik = Transform3D(Basis(q[0], q[1], q[2], q[4], q[5], q[6], q[8], q[9], q[10]), Vector3(q[3], q[7], q[11]));
									}
									r.xf = base * ik; recs.push_back(r);
								}
							} else if (mi) {
								if (ty == R_BENCH || ty == R_PICNIC) shape_of(mi->get_mesh(), r.front, r.along, r.half);
								r.xf = base; recs.push_back(r);
							}
							}
						}
					}
					Node3D *bld = Object::cast_to<Node3D>(root->get_node_or_null(NodePath("Buildings")));
					if (bld) {
						for (int c = 0; c < bld->get_child_count(); c++) {
							Node3D *ch = Object::cast_to<Node3D>(bld->get_child(c));
							if (!ch || !ch->has_meta("kit")) continue;
							{   // (29 Nov) its box, for the yard spots
								Rec bx; bx.type = R_BOX; bx.xf = bld->get_transform() * ch->get_transform();
								bool any = false;
								box_of(ch, Transform3D(), bx.box, any);
								if (any) recs.push_back(bx);
							}
							{   // (30 Nov) a work building (spots.bin)
								const int wk = work_of(String(ch->get_meta("kit")));
								if (wk >= 0) { Rec r; r.type = R_WORK; r.people = wk; r.xf = bld->get_transform() * ch->get_transform(); recs.push_back(r); }
							}
							const int ppl = people_of(String(ch->get_meta("kit")));
							if (ppl <= 0) continue;
							Rec r; r.type = R_HOME; r.people = ppl; r.xf = bld->get_transform() * ch->get_transform();
							recs.push_back(r);
						}
					}
					memdelete(root);
				}
			} else n_missing++;
			it = pieces.emplace(key, recs).first;
		}
		n_inst++;
		const Array pp = in.get("pos", Array());
		if (pp.size() < 3) continue;
		const Transform3D T(Basis(Vector3(0, 1, 0), Math::deg_to_rad((float)(double)in.get("yaw", 0.0))), Vector3((float)(double)pp[0], (float)(double)pp[1], (float)(double)pp[2]));
		for (const Rec &r : it->second) {
			const Transform3D w = T * r.xf;
			const Vector3 o = w.origin;
			const Vector3 front = w.basis.xform(r.front).normalized(), along = w.basis.xform(r.along).normalized();
			switch (r.type) {
				case R_BENCH: {   // one or two seats, facing the bench's front
					const int seats = r.half >= 0.7f ? 2 : 1;
					for (int k = 0; k < seats; k++) {
						const Vector3 s = o + along * (seats == 2 ? (k ? 0.42f : -0.42f) : 0.0f) + front * 0.08f;
						const int pi = add(pc::PL_BENCH, o.x, o.z, 45.0f, s.x, o.y, s.z, std::atan2(front.x, front.z), pc::POSE_SIT, 0, -1, 0);
						if (pi >= 0 && k == 0 && !data.places[pi].only_there) {   // (for the report: does it look at the pavement it is reached from, or away?)
							benches++;
							const pc::Place &p = data.places[pi];
							if ((p.ax - o.x) * front.x + (p.az - o.z) * front.z < 0.0f) benches_back_to_street++;
						}
					}
				} break;
				case R_BUS_SIGN: {
					const int pi = add(pc::PL_BUS, o.x, o.z, 12.0f, o.x, o.y, o.z, 0.0f, pc::POSE_STAND, 0, -1);
					if (pi >= 0) {   // the lane the bus stands in: the nearest lane point within 14 m
						pc::Place &p = data.places[pi];
						float best = 14.0f * 14.0f;
						for (int L = 0; L < d.lanes(); L++) {
							float acc = 0.0f;
							for (int q = d.lane_off[L]; q < d.lane_off[L + 1]; q++) {
								const float *a = &d.lane_pts[(size_t)q * 3];
								if (q > d.lane_off[L]) { const float *b = a - 3; acc += std::sqrt((a[0] - b[0]) * (a[0] - b[0]) + (a[2] - b[2]) * (a[2] - b[2])); }
								const float e2 = (a[0] - o.x) * (a[0] - o.x) + (a[2] - o.z) * (a[2] - o.z);
								if (e2 < best) { best = e2; p.lane = L; p.lane_s = acc; p.yaw = std::atan2(a[0] - p.ax, a[2] - p.az); }
							}
						}
					}
				} break;
				case R_PICNIC: {   // a seat on either side, facing the table
					for (int k = 0; k < 2; k++) {
						const Vector3 f = front * (k ? 1.0f : -1.0f);
						const Vector3 s = o + f * 0.75f;
						add(pc::PL_PARK, o.x, o.z, 60.0f, s.x, o.y, s.z, std::atan2(-f.x, -f.z), pc::POSE_SIT, 0, -1, 0);
					}
				} break;
				case R_PATIO: patios.push_back(o); patio_xf.push_back(w); break;
				// (30 Nov: spots.bin) the work spots of the rounds
				case R_BIN: add_spot(pc::PL_BIN, 0, o.x, o.z, o.y, 10.0f, 1, 0.6f, false, 0, 0, 0); break;
				case R_MAIL: add_spot(pc::PL_MAIL, 0, o.x, o.z, o.y, 10.0f, 1, 0.55f, false, 0, 0, 0); break;
				case R_TOWER: add_spot(pc::PL_TOWER, 0, o.x, o.z, o.y, 400.0f, 1, -1.8f, false, 0, 0, 0); break;
				case R_HOSE: add_spot(pc::PL_HOSE, 0, o.x, o.z, o.y, 40.0f, 1, 1.6f, true, 0, 0, 0); break;
				case R_PLAYS: add_spot(pc::PL_PLAY, 0, o.x, o.z, o.y, 80.0f, 1, 3.5f, false, 0, 0, 0); break;
				case R_POLE: add_spot(pc::PL_POLE, 0, o.x, o.z, o.y, 15.0f, 1, 0.75f, false, 0, 0, 0); break;
				// (a manhole in the street within 7 m of a pavement: the crew kneels on its pavement side, facing it; the cones
				// round it are a box the traffic stops at: CityCrowd step)
				case R_MANHOLE: add_spot(pc::PL_MANHOLE, 0, o.x, o.z, o.y, 7.0f, 1, 0.55f, false, 0, 0, 0); break;
				case R_WORK: {
					const int wk = r.people;
					if (wk == pc::W_LANDMARK || wk == pc::W_CHURCH) add_spot(pc::PL_WORK, pc::W_BEG, o.x, o.z, o.y, 80.0f, 2, 0, true, 0, 0, 0);   // (30 Nov: a beggar's place by its door, facing the street)
					if (wk == pc::W_LANDMARK) { add_spot(pc::PL_WORK, wk, o.x, o.z, o.y, 80.0f, 3, 0, false, 0, 0, 0); break; }   // (tourists: on the pavement, looking at it)
					const bool out = wk == pc::W_KIOSK || wk == pc::W_GAS;   // (a vendor, an attendant: facing the street)
					const int pi = add_spot(pc::PL_WORK, wk, o.x, o.z, o.y, 60.0f, 2, 0, out, 0, 0, 0);
					if (pi >= 0 && (wk == pc::W_REPAIR || wk == pc::W_WAREHOUSE)) {   // (two more bays along the front, 3.5 m either side)
						const pc::Place base_ = spots.places[pi];
						const float fx = std::sin(base_.yaw), fz = std::cos(base_.yaw);
						for (int sd = -1; sd <= 1; sd += 2) { pc::Place q = base_; q.x += fz * 3.5f * sd; q.z -= fx * 3.5f * sd; spots.places.push_back(q); }
					}
				} break;
				case R_BBQ: bbqs.push_back(w); break;
				case R_BOX: boxes.emplace_back(w, r.box); break;
				case R_BEACH: {   // two places on the sand beside it
					for (int k = 0; k < 2; k++) {
						const Vector3 s = o + w.basis.get_column(0).normalized() * (k ? 1.4f : -1.4f);
						add(pc::PL_BEACH, o.x, o.z, 70.0f, s.x, o.y, s.z, std::atan2(w.basis.get_column(2).x, w.basis.get_column(2).z), pc::POSE_LIE, 0, -1, 0);
					}
				} break;
				case R_PLAY: {   // somebody stands and watches
					for (int k = 0; k < 2; k++) {
						const Vector3 s = o + w.basis.get_column(2).normalized() * 4.5f + w.basis.get_column(0).normalized() * (k ? 1.2f : -1.2f);
						add(pc::PL_PARK, o.x, o.z, 60.0f, s.x, o.y, s.z, std::atan2(o.x - s.x, o.z - s.z), pc::POSE_STAND, 1, -1, 0);
					}
				} break;
				case R_HOME: {   // the door: a few steps off the pavement toward the house
					float u = 0, dist = 0, ax = 0, az = 0, ay = 0;
					if (cw->nearest(o.x, o.z, 40.0f, u, dist, ax, az, ay) < 0) { no_walk[pc::PL_HOME]++; break; }
					const float dx = o.x - ax, dz = o.z - az, dl = std::max(std::sqrt(dx * dx + dz * dz), 0.01f);
					const float in_ = std::min(std::max(dl - 2.0f, 0.6f), 5.0f);
					add(pc::PL_HOME, o.x, o.z, 40.0f, ax + dx / dl * in_, -999.0f, az + dz / dl * in_, std::atan2(dx, dz), pc::POSE_STAND, r.people, -1);
				} break;
			}
		}
	}

	// ---- the shops: every door of the interiors' list, with its kind and name
	int n_rooms = 0;
	std::vector<int> food;   // places that serve (their tables get people with a drink)
	const Variant rv = JSON::parse_string(FileAccess::get_file_as_string(p_rooms));
	if (rv.get_type() == Variant::DICTIONARY) {
		const Array rooms = ((Dictionary)rv).get("rooms", Array());
		for (int i = 0; i < rooms.size(); i++) {
			const Dictionary r = rooms[i];
			const Array pp = r.get("pos", Array());
			if (pp.size() < 3) continue;
			n_rooms++;
			const float wx = (float)(double)pp[0], wz = (float)(double)pp[2];
			const String kind = r.get("kind", "");
			int ki = 7;   // (unknown: a store)
			for (int k = 0; k < pc::N_SHOP_KINDS; k++) if (kind == String(pc::SHOP_KINDS[k])) ki = k;
			float u = 0, dist = 0, ax = 0, az = 0, ay = 0;
			// (30 Nov, the hand-made places; Yasin: "new shops arent on the minimap or extended map") a place's position is its
			// building's middle: a civic building's (the university, city hall, the hospital) is further than 35 m from any
			// pavement, and a place left out here is neither walked to nor on the map. Then within 80 m; still none: named
			float shop_r = 35.0f;
			int seg = cw->nearest(wx, wz, shop_r, u, dist, ax, az, ay);
			if (seg < 0) { shop_r = 80.0f; seg = cw->nearest(wx, wz, shop_r, u, dist, ax, az, ay); }
			if (seg < 0) { no_walk[pc::PL_SHOP]++; UtilityFunctions::print("PLACES shop with no pavement within 80 m: ", r.get("id", ""), " ", r.get("name", "")); continue; }
			const float dx = wx - ax, dz = wz - az, dl = std::max(std::sqrt(dx * dx + dz * dz), 0.01f);
			const float in_ = std::min(std::max(dl - 0.5f, 0.6f), 3.5f);
			data.names.push_back(std::string(String(r.get("name", "")).utf8().get_data()));
			const int name = (int)data.names.size() - 1;
			const int pi = add(pc::PL_SHOP, wx, wz, shop_r, ax + dx / dl * in_, -999.0f, az + dz / dl * in_, std::atan2(dx, dz), pc::POSE_STAND, ki, name);
			if (pi < 0) continue;
			if (kind == "bar" || kind == "restaurant" || kind == "cafe" || kind == "bakery" || kind == "ice_cream" || kind == "fast_food") food.push_back(pi);
			// a beggar beside about every fifth door of a busy street, on the building's side of the pavement, facing the people
			const walkg::Seg &S = cw->segs[seg];
			if ((S.zone == 2 || S.zone == 4) && hash2(wx, wz) % 5u == 0u) {
				const float off = std::max(S.hw - 0.15f, 0.3f);
				add(pc::PL_BEG, ax, az, 3.0f, ax + dx / dl * off + dz / dl * 1.6f, -999.0f, az + dz / dl * off - dx / dl * 1.6f, std::atan2(-dx, -dz), pc::POSE_SIT, 0, -1);
			}
		}
	}
	// cafe tables within 18 m of a place that serves: two seats each, facing each other
	int yard_sets = 0, yard_bbq = 0, yard_refused = 0, bbq_by_wall = 0;
	auto in_building = [&](const Vector3 &p) -> bool {   // (a spot within 0.35 m of a building's box, at body height)
		for (const auto &b : boxes) {
			const Vector3 q = b.first.affine_inverse().xform(p + Vector3(0, 0.9f, 0));
			const AABB g = b.second.grow(0.35f);
			if (g.has_point(q)) return true;
		}
		return false;
	};
	for (size_t pi_ = 0; pi_ < patios.size(); pi_++) {
		const Vector3 &o = patios[pi_];
		int best = -1; float bd = 18.0f * 18.0f;
		for (int pi : food) { const pc::Place &p = data.places[pi]; const float e2 = (p.x - o.x) * (p.x - o.x) + (p.z - o.z) * (p.z - o.z); if (e2 < bd) { bd = e2; best = pi; } }
		if (best < 0) {   // (29 Nov) no cafe near: a house's patio set, two people sit at it; nobody walks into a yard to it
			// (the set's own frame: a chair each side of the table along its x, facing the table)
			const Transform3D &w = patio_xf[pi_];
			const Vector3 ax_ = Vector3(w.basis.get_column(0).x, 0.0f, w.basis.get_column(0).z).normalized();
			bool made = false;
			for (int k = 0; k < 2; k++) {
				const Vector3 s = o + ax_ * (k ? 0.7f : -0.7f);
				if (in_building(s)) { yard_refused++; continue; }
				const Vector3 f = (o - s).normalized();
				if (add(pc::PL_BENCH, o.x, o.z, 0.0f, s.x, o.y, s.z, std::atan2(f.x, f.z), pc::POSE_SIT, 2, -1, 1) >= 0) made = true;
			}
			if (made) yard_sets++;
			continue;
		}
		for (int k = 0; k < 2; k++) {
			const float sx = o.x + (k ? 0.7f : -0.7f);
			add(pc::PL_CAFE, o.x, o.z, 30.0f, sx, o.y, o.z, k ? -1.5708f : 1.5708f, pc::POSE_SIT, data.places[best].sub, data.places[best].name);
		}
	}
	// (29 Nov) a grill in a yard: two people stand at it and talk, on two sides of it, 1.1 m out, facing it; a side
	// within reach of a building is refused (a grill stands against a house's back wall)
	for (const Transform3D &w : bbqs) {
		const Vector3 o = w.origin;
		const Vector3 bx_ = Vector3(w.basis.get_column(0).x, 0.0f, w.basis.get_column(0).z).normalized(), bz_ = Vector3(w.basis.get_column(2).x, 0.0f, w.basis.get_column(2).z).normalized();
		const Vector3 side[4] = { bz_, bx_, -bx_, -bz_ };
		int made = 0;
		{ bool nb = false; for (const auto &b : boxes) if (b.second.grow(2.0f).has_point(b.first.affine_inverse().xform(o + Vector3(0, 0.9f, 0)))) { nb = true; break; } if (nb) bbq_by_wall++; }
		for (int k = 0; k < 4 && made < 2; k++) {
			const Vector3 s = o + side[k] * 1.1f;
			if (in_building(s)) { yard_refused++; continue; }
			if (add(pc::PL_PARK, o.x, o.z, 0.0f, s.x, o.y, s.z, std::atan2(o.x - s.x, o.z - s.z), pc::POSE_STAND, 1, -1, 1) >= 0) made++;
		}
		if (made) yard_bbq++;
	}
	// ---- the gates (where a pavement ends: the bridge, the map's edge) and the night's corners
	for (int n = 0; n < (int)cw->node_segs.size(); n++) {
		const std::vector<int32_t> &ns = cw->node_segs[n];
		const float nx = cw->node_xz[(size_t)n * 2], nz = cw->node_xz[(size_t)n * 2 + 1];
		if (ns.size() == 1 && cw->segs[ns[0]].kind == 0) add(pc::PL_GATE, nx, nz, 3.0f, nx, -999.0f, nz, 0.0f, pc::POSE_STAND, 0, -1);
		bool lit = false, busy = false;
		for (int k : ns) { const walkg::Seg &S = cw->segs[k]; if (S.kind == 1 && S.phase >= 0) lit = true; if (S.kind == 0 && (S.zone == 2 || S.zone == 4)) busy = true; }
		if (lit && busy && hash2(nx, nz) % 4u == 0u) add(pc::PL_NIGHT, nx, nz, 3.0f, nx, -999.0f, nz, 0.0f, pc::POSE_STAND, 0, -1);
	}

	// (30 Nov) the street performers' spots: on wide (half width 0.9 m or more) pavements of busy streets and the
	// promenade, one every 70 m, on the side farther from the road's lanes (the building's or the sea wall's), facing
	// across the pavement
	{
		int n_stage = 0;
		for (int k = 0; k < (int)cw->segs.size(); k++) {
			const walkg::Seg &S = cw->segs[k];
			if (S.np < 2 || S.kind != 0 || (S.zone != 2 && S.zone != 3) || S.hw < 0.9f || S.len < 24.0f) continue;
			for (float su = 12.0f; su < S.len - 12.0f; su += 70.0f) {
				const float lat = S.hw - 0.45f;
				float bx[2], bz[2], by = 0, tx_ = 0, tz_ = 0, cx = 0, cz = 0;
				int h = 0;
				cw->at(S, su, lat, h, bx[0], by, bz[0], tx_, tz_);
				cw->at(S, su, -lat, h, bx[1], by, bz[1], tx_, tz_);
				cw->at(S, su, 0.0f, h, cx, by, cz, tx_, tz_);
				float road[2] = { 1.0e9f, 1.0e9f };
				for (int q = 0; q < (int)d.lane_pts.size() / 3; q++) {
					const float lx = d.lane_pts[(size_t)q * 3], lz = d.lane_pts[(size_t)q * 3 + 2];
					if (std::fabs(lx - cx) > 30.0f || std::fabs(lz - cz) > 30.0f) continue;
					for (int sd = 0; sd < 2; sd++) road[sd] = std::min(road[sd], (lx - bx[sd]) * (lx - bx[sd]) + (lz - bz[sd]) * (lz - bz[sd]));
				}
				const int sd = road[0] >= road[1] ? 0 : 1;
				if (add_spot(pc::PL_STAGE, 0, cx, cz, by, 3.0f, 0, 0, false, bx[sd], bz[sd], std::atan2(cx - bx[sd], cz - bz[sd])) >= 0) n_stage++;
			}
		}
		// (30 Nov night) the kerbs: at each end of every crossing, a step back from the kerb, facing the road
		for (int k = 0; k < (int)cw->segs.size(); k++) {
			const walkg::Seg &S = cw->segs[k];
			if (S.np < 2 || S.kind != 1) continue;
			for (int e = 0; e < 2; e++) {
				const float u_ = e ? S.len - S.kb + 0.25f : S.ka - 0.25f;
				float kx, ky, kz, tx_, tz_; int h = 0;
				cw->at(S, u_, S.hw + 0.45f, h, kx, ky, kz, tx_, tz_);   // (on the kerb just beside the stripes, out of the way of those crossing)
				const float yaw = e ? std::atan2(-tx_, -tz_) : std::atan2(tx_, tz_);
				add_spot(pc::PL_KERB, 0, kx, kz, ky, 4.0f, 0, 0, false, kx, kz, yaw);
			}
		}
		int nk[pc::PL_KINDS] = { 0 }, nw[pc::W_N] = { 0 };
		for (const pc::Place &p : spots.places) { if (p.kind < pc::PL_KINDS) nk[p.kind]++; if (p.kind == pc::PL_WORK && p.sub < pc::W_N) nw[p.sub]++; }
		rep.push_back(vformat("PLACES work spots (spots.bin): %d at litter bins, carts and dumpsters, %d street performers' spots, %d mailboxes, %d lifeguard towers, %d hose reels, %d playgrounds, %d electric poles, %d manholes within 7 m of a pavement, %d kerbs; %d left out (no pavement near)",
				nk[pc::PL_BIN], n_stage, nk[pc::PL_MAIL], nk[pc::PL_TOWER], nk[pc::PL_HOSE], nk[pc::PL_PLAY], nk[pc::PL_POLE], nk[pc::PL_MANHOLE], nk[pc::PL_KERB], spot_left_out));
		rep.push_back(vformat("PLACES work buildings (spots.bin): %d church doors, %d school doors, %d repair shop bays, %d warehouse doors and bays, %d kiosks, %d landmark views, %d gas stations, %d beggars' places by landmarks and churches, %d hospital and clinic doors",
				nw[pc::W_CHURCH], nw[pc::W_SCHOOL], nw[pc::W_REPAIR], nw[pc::W_WAREHOUSE], nw[pc::W_KIOSK], nw[pc::W_LANDMARK], nw[pc::W_GAS], nw[pc::W_BEG], nw[pc::W_HOSPITAL]));
	}
	rep.push_back(vformat("PLACES read %d pieces placed (%d different, %d not found), %d shop doors", n_inst, (int)pieces.size(), n_missing, n_rooms));
	static const char *const KN[pc::PL_KINDS] = { "home doors", "shop doors", "beach places", "park places", "gates", "bus stops", "bench seats", "cafe seats", "beggars' spots", "night corners", "spots to swim at", "bins", "performers' spots", "mailboxes", "towers", "hose reels", "playgrounds", "work spots", "poles", "manholes", "kerbs" };
	String line = "PLACES found:";
	int total = 0;
	for (int k = 0; k < pc::PL_KINDS; k++) { line += vformat(" %d %s,", n_kind[k], KN[k]); total += n_kind[k]; }
	rep.push_back(line + vformat(" %d in all", total));
	line = "PLACES left out (no pavement near enough):";
	for (int k = 0; k < pc::PL_KINDS; k++) if (no_walk[k]) line += vformat(" %d %s,", no_walk[k], KN[k]);
	rep.push_back(line);
	line = vformat("PLACES nobody walks to (29 Nov: people are only ever already there; no pavement near, or a house's patio set; within %.0f m of one for its zone):", THERE_REACH);
	for (int k = 0; k < pc::PL_KINDS; k++) if (n_there[k]) line += vformat(" %d %s,", n_there[k], KN[k]);
	rep.push_back(line + vformat(" (in yards: %d patio sets, %d grills (%d of them within 2 m of a building); %d spots refused for a building within 0.35 m)", yard_sets, yard_bbq, bbq_by_wall, yard_refused));
	int bus_no_lane = 0;
	for (const pc::Place &p : data.places) if (p.kind == pc::PL_BUS && p.lane < 0) bus_no_lane++;
	rep.push_back(vformat("PLACES bus stops with no lane within 14 m: %d", bus_no_lane));
	rep.push_back(vformat("PLACES benches: %d, of which %d turn their back to the pavement they are reached from", benches, benches_back_to_street));
	delete cw;
	return rep;
}

// The sea: for every place on the beach, the nearest spot where the water is 1.6 m deep or more, within 90 m of it and
// with water all the second half of the way: there the people of that place swim. The sea's surface is at 0 m; the
// depth map is the test app's own (8 m a texel: red = depth / deep, green = there is water).
PackedVector3Array PeoplePlaces::walk_points(const String &p_streets, float p_step) const {
	PackedVector3Array out;
	const PackedByteArray bytes = FileAccess::get_file_as_bytes(p_streets);
	sg::StreetData d;
	if (bytes.size() < 16 || !d.load(bytes.ptr(), (size_t)bytes.size())) return out;
	walkg::Graph *cw = new walkg::Graph();
	if (cw->build(d)) {
		const float step = std::max(p_step, 0.5f);
		for (const walkg::Seg &S : cw->segs) {
			if (S.np < 2 || S.kind != 0) continue;
			float next = 0.0f;
			for (int q = 0; q < S.np; q++) {
				const float s = cw->pts_s[(size_t)(S.p0 + q)];
				if (s < next && q != S.np - 1) continue;
				const float *P = &cw->pts[(size_t)(S.p0 + q) * 3];
				out.push_back(Vector3(P[0], P[1], P[2]));
				next = s + step;
			}
		}
	}
	delete cw;
	return out;
}

PackedStringArray PeoplePlaces::add_swim(const String &p_places, const String &p_sea_png, const String &p_sea_json) {
	PackedStringArray rep;
	if (!p_places.is_empty()) {
		const PackedByteArray b = FileAccess::get_file_as_bytes(p_places);
		pc::PlaceData pd;
		if (b.size() < 12 || !pd.load(b.ptr(), (size_t)b.size())) { rep.push_back("PLACES swim: cannot read " + p_places); return rep; }
		data = pd;
	}
	const Variant mv = JSON::parse_string(FileAccess::get_file_as_string(p_sea_json));
	Ref<Image> img = Image::load_from_file(p_sea_png);
	if (mv.get_type() != Variant::DICTIONARY || img.is_null() || img->is_empty()) { rep.push_back("PLACES swim: no sea map (" + p_sea_png + ")"); return rep; }
	if (img->is_compressed()) img->decompress();
	const Dictionary meta = mv;
	const float x0 = meta.get("x0", 0.0), z0 = meta.get("z0", 0.0), step = meta.get("step", 8.0), deep = meta.get("deep", 20.0);
	const int W = img->get_width(), H = img->get_height();
	auto depth = [&](float x, float z) -> float {
		const float fx = (x - x0) / step, fz = (z - z0) / step;
		const int ix = (int)std::floor(fx), iz = (int)std::floor(fz);
		if (ix < 0 || iz < 0 || ix >= W - 1 || iz >= H - 1) return 0.0f;
		const float ax = fx - (float)ix, az = fz - (float)iz;
		float d = 0.0f;
		for (int k = 0; k < 4; k++) {
			const Color c = img->get_pixel(ix + (k & 1), iz + (k >> 1));
			d += (c.g > 0.5f ? c.r * deep : 0.0f) * ((k & 1) ? ax : 1.0f - ax) * ((k >> 1) ? az : 1.0f - az);
		}
		return d;
	};
	std::vector<pc::Place> keep;
	for (const pc::Place &q : data.places) if (q.kind != pc::PL_SWIM) keep.push_back(q);
	data.places = keep;
	const int n0 = (int)data.places.size();
	int beach = 0, made = 0; float far_ = 0.0f;
	for (int b = 0; b < n0; b++) {
		if (data.places[b].kind != pc::PL_BEACH) continue;
		beach++;
		const pc::Place B = data.places[b];
		bool done = false;
		for (float r = 9.0f; r <= 90.0f && !done; r += 3.0f) {
			float best_d = 0.0f, bx = 0, bz = 0;
			for (int a = 0; a < 24; a++) {
				const float an = (float)a * 0.2617994f, sx = B.x + std::sin(an) * r, sz = B.z + std::cos(an) * r;
				const float d = depth(sx, sz);
				if (d < 1.6f || d <= best_d) continue;
				bool wet = true;   // (not across a spit of land: water all the second half of the way)
				for (int q = 5; q <= 9; q++) if (depth(B.x + (sx - B.x) * (float)q * 0.1f, B.z + (sz - B.z) * (float)q * 0.1f) < 0.1f) wet = false;
				if (wet) { best_d = d; bx = sx; bz = sz; }
			}
			if (best_d <= 0.0f) continue;
			pc::Place s = B;
			s.kind = pc::PL_SWIM; s.pose = pc::POSE_STAND; s.sub = 0; s.x = bx; s.z = bz; s.y = -0.38f; s.yaw = std::atan2(bx - B.x, bz - B.z); s.name = b; s.lane = -1; s.lane_s = 0.0f;
			data.places.push_back(s);
			made++; far_ = std::max(far_, r); done = true;
		}
	}
	rep.push_back(vformat("PLACES swim: %d places on the beach, a spot to swim at for %d of them (the farthest %.0f m out)", beach, made, far_));
	return rep;
}

bool PeoplePlaces::save_spots(const String &p_path) {
	std::vector<uint8_t> o;
	spots.save(o);
	Ref<FileAccess> f = FileAccess::open(p_path, FileAccess::WRITE);
	if (f.is_null()) return false;
	PackedByteArray b; b.resize((int64_t)o.size());
	std::memcpy(b.ptrw(), o.data(), o.size());
	f->store_buffer(b);
	return true;
}

bool PeoplePlaces::save(const String &p_path) {
	std::vector<uint8_t> o;
	data.save(o);
	Ref<FileAccess> f = FileAccess::open(p_path, FileAccess::WRITE);
	if (f.is_null()) return false;
	PackedByteArray b; b.resize((int64_t)o.size());
	std::memcpy(b.ptrw(), o.data(), o.size());
	f->store_buffer(b);
	return true;
}

int PeoplePlaces::count() const { return (int)data.places.size(); }

void PeoplePlaces::_bind_methods() {
	ClassDB::bind_method(D_METHOD("build", "streets_bin", "layout_json", "pieces_dir", "rooms_json"), &PeoplePlaces::build);
	ClassDB::bind_method(D_METHOD("save", "path"), &PeoplePlaces::save);
	ClassDB::bind_method(D_METHOD("save_spots", "path"), &PeoplePlaces::save_spots);
	ClassDB::bind_method(D_METHOD("add_swim", "places", "sea_png", "sea_json"), &PeoplePlaces::add_swim);
	ClassDB::bind_method(D_METHOD("count"), &PeoplePlaces::count);
	ClassDB::bind_method(D_METHOD("walk_points", "streets_bin", "step"), &PeoplePlaces::walk_points);
}

} // namespace godot

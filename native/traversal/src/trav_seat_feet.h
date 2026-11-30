// A seated person's feet on the floor when his seat is higher than the sit was made for (Yasin, 1 Dec: "Go ahead. Add
// them to our player too. We may need it for the cutscenes in the future"). The sit was made on a 0.45 m seat; a shop's
// seats are 0.50 to 0.56 m (measured, CityShops::fit_seats), and the crowd raises the drawn body (the "Character" node,
// not the moving body) by the difference so that he sits on the seat instead of in it; his feet then hung 1 to 8 cm
// over the floor. The study: "Body proportions differ from the capture, so without this the hands will miss" - the
// same for a seat of another height and the feet: each tick, at modifier time (the finished pose), each leg is solved
// exactly as two bones (hip and knee, the knee kept in its own plane, toward where it bends now) so that the ankle comes
// down by the raise, straight below where the take puts it; the foot keeps its own turn in the world (flat on the floor
// as the take has it).
// The raise is read off the character node: its height over its body (0 for anyone not raised: no change at all).
// Every body has one, the player's too (trav_character.cpp, after the legs' own IK): a cutscene that raises the
// player's drawn body on a higher seat gets his feet on the floor the same way.
#pragma once

#include <godot_cpp/classes/node3d.hpp>
#include <godot_cpp/classes/skeleton3d.hpp>
#include <godot_cpp/classes/skeleton_modifier3d.hpp>

namespace godot {

class TravSeatFeet : public SkeletonModifier3D {
	GDCLASS(TravSeatFeet, SkeletonModifier3D)
public:
	static constexpr double LEAST = 0.002;     // a raise under 2 mm: nothing done (m; mine)
	Node3D *character = nullptr;               // the drawn body's node, child of the moving body: its height is the raise
	double lowered[2] = { 0.0, 0.0 };          // how far each ankle came down this tick (tests)
	void _process_modification_with_delta(double p_delta) override;
protected:
	static void _bind_methods() {}
	bool _get(const StringName &p_name, Variant &r_ret) const;
	int _b[6] = { -1, -1, -1, -1, -1, -1 };    // upleg L/R, leg L/R, foot L/R
};

}

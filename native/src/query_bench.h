#pragma once
// What one question to the physics engine costs, on this device, at this place (2 Dec 2026, the movement-cost rethink;
// Yasin: "i researched and most videogames appear to be paying 0.05 to .35 ms only to plaer traversal"). A measure only:
// nothing in the game calls it. The rig's --querybench calls run() once, in a physics step, at the player's body.
#include <godot_cpp/classes/ref_counted.hpp>
#include <godot_cpp/classes/node.hpp>
#include <godot_cpp/variant/dictionary.hpp>

using namespace godot;

class QueryBench : public RefCounted {
	GDCLASS(QueryBench, RefCounted)

protected:
	static void _bind_methods();

public:
	// p_n of each kind of question around p_body (within 0.3 m), each kind twice (the second count is kept):
	// microseconds a question, by kind
	Dictionary run(Node *p_body, int p_n);
};

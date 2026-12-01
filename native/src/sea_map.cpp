// The sea map for any system (sea_map.h). The reading is the crowd's own of before (CityCrowd::load_sea, sea_depth), moved
// here unchanged.
#include "sea_map.h"

#include <godot_cpp/classes/file_access.hpp>
#include <godot_cpp/classes/image.hpp>
#include <godot_cpp/classes/json.hpp>
#include <godot_cpp/classes/resource_loader.hpp>
#include <godot_cpp/classes/texture2d.hpp>
#include <godot_cpp/variant/color.hpp>
#include <godot_cpp/variant/dictionary.hpp>

#include <cmath>
#include <vector>

using namespace godot;

namespace seamap {

static std::vector<float> d;
static int w = 0, h = 0;
static float x0 = 0.0f, z0 = 0.0f, step = 8.0f;
static bool tried = false;

void load(const String &p_png) {
	if (tried) return;
	tried = true;
	const String meta_path = p_png.get_basename() + String(".json");
	if (p_png.is_empty() || !FileAccess::file_exists(meta_path)) return;
	const Variant mv = JSON::parse_string(FileAccess::get_file_as_string(meta_path));
	if (mv.get_type() != Variant::DICTIONARY) return;
	Ref<Image> img;
	if (ResourceLoader::get_singleton()->exists(p_png)) { Ref<Texture2D> t = ResourceLoader::get_singleton()->load(p_png); if (t.is_valid()) img = t->get_image(); }
	if (img.is_null() && FileAccess::file_exists(p_png)) img = Image::load_from_file(p_png);
	if (img.is_null() || img->is_empty()) return;
	if (img->is_compressed()) img->decompress();
	const Dictionary meta = mv;
	x0 = (float)(double)meta.get("x0", 0.0); z0 = (float)(double)meta.get("z0", 0.0); step = (float)(double)meta.get("step", 8.0);
	const float deep = (float)(double)meta.get("deep", 20.0);
	w = img->get_width(); h = img->get_height();
	d.resize((size_t)w * h);
	for (int z = 0; z < h; z++) for (int x = 0; x < w; x++) {
		const Color c = img->get_pixel(x, z);
		d[(size_t)z * w + x] = c.g > 0.5f ? c.r * deep : 0.0f;
	}
}

bool loaded() { return !d.empty(); }

float depth(float p_x, float p_z) {
	if (d.empty()) return 0.0f;
	const float fx = (p_x - x0) / step, fz = (p_z - z0) / step;
	const int ix = (int)std::floor(fx), iz = (int)std::floor(fz);
	if (ix < 0 || iz < 0 || ix >= w - 1 || iz >= h - 1) return 0.0f;
	const float ax = fx - (float)ix, az = fz - (float)iz;
	const float *q = &d[(size_t)iz * w + ix];
	return (q[0] * (1.0f - ax) + q[1] * ax) * (1.0f - az) + (q[w] * (1.0f - ax) + q[w + 1] * ax) * az;
}

} // namespace seamap

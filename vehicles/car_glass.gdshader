shader_type spatial;
// (29 Nov, Yasin: "completely visible indoors" - the see-through windows on the car the player drives, not the traffic):
// the car material's own code (car_paint.gdshaderinc) on a car's glass surface only (tools/vehicles_doors/install_car.py
// splits the windows out of the cut body and the doors), alpha-blended
render_mode diffuse_lambert, blend_mix, depth_draw_opaque, cull_back;
#define CAR_GLASS
#include "res://vehicles/car_paint.gdshaderinc"

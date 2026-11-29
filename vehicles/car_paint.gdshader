shader_type spatial;
render_mode diffuse_lambert;   // cloud-perf-lighting: Lambert diffuse (cheaper than Burley per light per pixel; A/B shots show no visible change), GGX specular kept
#include "res://vehicles/car_paint.gdshaderinc"

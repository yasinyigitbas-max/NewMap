"""the sign catalog: the street's lively things (RESEARCH.md §3), each with the reason it is there.
python3 tools/assetgen/catalog_signs.py -> tools/assetgen/specs/signs/*.json; build with ag_run.py like the buildings."""
import json, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'specs', 'signs')
SPECS = [
    dict(name='sg_billboard_bulletin_a', type='billboard', size='bulletin', ads=['AD_brew'], back='AD_law',
         about='a back-to-back 14x48 bulletin on a monopole by the freeway / arterial: beer one way, the injury lawyer the other'),
    dict(name='sg_billboard_bulletin_v', type='billboard', size='bulletin', v=18, ads=['AD_motel', 'AD_fiber'],
         about='a V-type bulletin at a bend, each face read by one direction of traffic'),
    dict(name='sg_billboard_poster_a', type='billboard', size='poster', height=5.2, ads=['AD_taco'],
         about='a 12x24 poster on a side street, galvanised back: the taco shop round the corner'),
    dict(name='sg_billboard_poster_b', type='billboard', size='poster', height=5.5, ads=['AD_vote'], back='AD_taco',
         about='a poster near a polling place: the ballot measure, the taco shop on its back'),
    dict(name='sg_pylon_a', type='pylon', panels=['PY_market', 'PY_lav', 'PY_nails', 'PY_pho'], top='PY_plaza',
         about='the strip mall’s pylon at the driveway: the plaza on top, a tenant panel each'),
    dict(name='sg_pylon_b', type='pylon', panels=['PY_pho', 'PY_nails', 'PY_market'], top='PY_plaza', col='S_white', cap='S_red',
         about='a smaller pylon, white with a red cap, three tenants'),
    dict(name='sg_monument_a', type='monument', face='MO_park',
         about='a low monument sign at an office park / civic entry: granite base, lit cabinet'),
    dict(name='sg_blade_hotel', type='blade', face='BL_hotel', z=3.4,
         about='the old hotel’s vertical blade sign, off the wall over the pavement (the SRO, the downtown hotel)'),
    dict(name='sg_blade_bar', type='blade', face='BL_bar', z=3.0, col='S_black',
         about='a corner bar’s blade sign'),
    dict(name='sg_neon_open', type='neon', words=['NE_open'], z=0.0,
         about='an OPEN neon for a shop window (hung behind the glass: z from the window’s sill)'),
    dict(name='sg_neon_tacos_liquor', type='neon', words=['NE_tacos', 'NE_liquor'], z=0.0,
         about='skeleton neon on raceways over a corner store'),
    dict(name='sg_neon_cocktails', type='neon', words=['NE_palm', 'NE_cocktails'], cabinet=True, z=0.25,
         about='a lounge’s neon on its black cabinet: the palm over Cocktails'),
    dict(name='sg_neon_diner', type='neon', words=['NE_star', 'NE_diner'], z=0.0,
         about='a diner’s rooftop neon, the star over DINER'),
    dict(name='sg_motel_a', type='motel', height=5.8,
         about='the roadside motel’s 1950s sign: the trapezoid cabinet, the arrow with chaser bulbs, the star, VACANCY'),
    dict(name='sg_donut_a', type='donut',
         about='the rooftop giant donut of the donut shop, its neon under it'),
    dict(name='sg_statue_a', type='statue', scale=1.0,
         about='a founder in bronze on a granite plinth in a civic plaza, an arm raised to the bay'),
    dict(name='sg_statue_b', type='statue', scale=1.35,
         about='the larger one for the park’s centre'),
]
if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for s in SPECS:
        s['kind'] = 'sign'; json.dump(s, open(os.path.join(OUT, s['name'] + '.json'), 'w'), indent=1)
    print(len(SPECS), 'specs ->', OUT)

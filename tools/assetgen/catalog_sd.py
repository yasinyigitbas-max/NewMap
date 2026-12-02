"""The San Diego catalog (Yasin, 2 Dec 2026: "Generate 2 alternatives for every asset you mentioned when I asked you about
San Diego buildings then, except for hero buildings" ... "Don't forget about the quartered budgets").
Writes tools/assetgen/specs/sd/<nn>_<type>_<a|b>.json - two different designs of every building type on the 2 Dec gap
list, each with its kit class (the runner quarters the class's near budget). python3 tools/assetgen/catalog_sd.py

Left out, with the reason (see SKIPPED): the hero buildings, and the items that are not buildings or need shapes the
generator does not make yet (open canopies, cylinders, curved roofs, yards, road and rail structures, signs)."""
import json, os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'specs', 'sd')
SPECS = []
SKIPPED = {
    'hero': ['16 convention centre', '30 airport terminal and control tower', '33 historic train depot', '47 cruise ship terminal',
             '55 downtown ballpark', '56 arena', '57 museum and park complex', '58 aquarium', '59 amphitheatre', '61 zoo entrance'],
    'not a building, or a shape the generator does not make yet': [
        '31 trolley stations (open platform canopies)', '42 power substation (an equipment yard)', '51 tank farms (cylinders)',
        '52 Quonset huts (curved roofs)', '63 freeway overpasses', '64 elevated trolley track', '65 harbour bridges',
        '67 billboards and pole signs (props)', '34 (the mosque and temple variants: domes)'],
}


def add(num, typ, alt, spec):
    spec['name'] = 'sd%02d_%s_%s' % (num, typ, alt); SPECS.append(spec)


def row(side, a0, a1, n, kind='window', storey=0, block=0, **kw):
    """n openings evenly along a stretch of wall [a0, a1] (x on front/back, y on left/right)"""
    return [dict(side=side, at=round(a0 + (a1 - a0) * (i + 0.5) / n, 3), kind=kind, storey=storey, block=block, **kw) for i in range(n)]


def house(about, cls, blocks, openings, style, atlas='bld', tints=None, **kw):
    s = dict(about=about, atlas=atlas, style=style, blocks=blocks, openings=openings, tints=tints or {})
    if cls: s['class'] = cls
    s.update(kw); return s


def tower(about, cls, tiers, podium=None, crown=None, roof=None, tints=None, floor_h=3.6, **kw):
    s = dict(kind='tower', about=about, atlas='city', floor_h=floor_h, tiers=tiers, crown=crown or {'type': 'parapet'},
             roof=roof or {'ac': 2}, tints=tints or {})
    if podium: s['podium'] = podium
    if cls: s['class'] = cls
    s.update(kw); return s


G = lambda rise, ridge='x', o=0.45, rake=0.3, **k: dict(type='gable', ridge=ridge, rise=rise, overhang=o, rake=rake, **k)
HIP = lambda rise, o=0.45: dict(type='hip', rise=rise, overhang=o)
FLAT = lambda p=0.6: dict(type='flat', parapet=p)
SHED = lambda rise, o=0.35: dict(type='shed', rise=rise, overhang=o)
PITCHED_NEEDS = ['sill', 'gutter', 'downspout']
SPANISH = dict(wall='W_stucco', roof='R_clay', trim='S_dark', soffit='S_dark', window='O_win_casement', door='O_door_spanish', small='O_small_dark', garage='O_garage_wood', eave_tails=True)
TRACT = dict(wall='W_stucco', roof='R_clay', trim='S_white', soffit='S_soffit', window='O_win_dh_white', door='O_door_white', small='O_small_white', garage='O_garage_panel', eave_tails=False)
SIDING = dict(wall='W_siding', roof='R_comp', trim='S_white', soffit='S_soffit', window='O_win_dh_white', door='O_door_craftsman', small='O_small_white', garage='O_garage_panel', corner_boards=True, eave_tails=False)
MODERN = dict(wall='W_stucco', roof='R_flat', trim='S_dark', soffit='S_soffit', window='O_win_modern', door='O_door_modern', small='O_small_dark', surround=True, eave_tails=False, parapet_cap='S_concrete')
CITYH = dict(wall='W_stucco', roof='R_clay', trim='S_white', soffit='S_soffit', window='O_win_casement', door='O_apt_door', small='O_small_white', garage='O_rollup', eave_tails=False)
SHED_IND = dict(wall='W_siding', roof='R_metal', trim='S_metal', soffit='S_metal', window='O_win_modern', door='O_apt_door', small='O_louver', garage='O_rollup', eave_tails=False)

# ============================================================== housing
add(1, 'mixed_use', 'a', tower('5-storey podium block (Little Italy style): shops along the street, four floors of flats with balconies over them, brick upper floors.',
    'apartment_large', [dict(x0=-21, y0=-10, x1=21, y1=10, floors=1, floor_h=4.8, facade='shop', wall='W_concrete', bay=4.2, pier_w=0.6, awning='AW_navy', sign='SG_cafe', doors=[['back', 0, 'O_apt_door']], blank=['left', 'right']),
                        dict(x0=-21, y0=-10, x1=21, y1=10, floors=4, floor_h=3.2, facade='punched', wall='W_brick', window='O_apt_slider', balconies=True, bay=4.2, pier_w=0.6)],
    crown={'type': 'parapet'}, roof={'ac': 3}, tints={'W_brick': '#b9806a', 'S_wconcrete': '#d8d2c6'}))
add(1, 'mixed_use', 'b', tower('7-storey mixed-use block (East Village style): a two-height retail base, stucco flats in a stepped mass, a top-floor setback.',
    'apartment_large', [dict(x0=-18, y0=-12, x1=18, y1=12, floors=1, floor_h=5.2, facade='shop', wall='W_concrete', bay=4.5, pier_w=0.8, awning='AW_black', sign='SG_market', shop_sides=['front', 'left'], awning_sides=['front', 'left'], doors=[['back', 6, 'O_rollup']]),
                        dict(x0=-18, y0=-12, x1=18, y1=12, floors=5, floor_h=3.1, facade='punched', wall='W_stucco', window='O_apt_slider', bay=3.0, pier_w=0.6),
                        dict(x0=-15, y0=-9, x1=15, y1=9, floors=1, floor_h=3.4, facade='curtain', bay=3.0)],
    tints={'W_stucco': '#e7d9c4', 'S_glass': '#6e8796'}))
add(2, 'midrise_condo', 'a', tower('10-storey condo slab: stucco with punched windows and balconies on the long faces, a retail podium.',
    'tower', [dict(x0=-20, y0=-9, x1=20, y1=9, floors=10, floor_h=3.1, facade='punched', wall='W_stucco', window='O_apt_slider', balconies=True, bay=3.6, pier_w=0.6)],
    podium=dict(h=5.0, wall='W_concrete', storefronts=True, entrance=dict(side='front', at=0, w=2.0)), crown={'type': 'penthouse', 'h': 3.5}, tints={'W_stucco': '#efe6d6'}))
add(2, 'midrise_condo', 'b', tower('14-storey condo: a concrete grid frame with glass, a lobby podium, a crown of fins.',
    'tower', [dict(x0=-14, y0=-12, x1=14, y1=12, floors=14, floor_h=3.1, facade='grid', wall='W_concrete', bay=3.5, pier_w=0.7, glass='S_glass')],
    podium=dict(h=5.5, wall='W_concrete', storefronts=True, entrance=dict(side='front', at=0, w=2.4)), crown={'type': 'fins', 'h': 4.0}, tints={'S_wconcrete': '#cfc9bd', 'S_glass': '#5f7d8e'}))
add(3, 'res_tower', 'a', tower('32-storey residential tower: a glass curtain wall with fins on a 6-storey parking podium.',
    'tower', [dict(x0=-22, y0=-18, x1=22, y1=18, floors=5, floor_h=3.0, facade='grid', wall='W_concrete', glass='S_dark', bay=6.0, pier_w=0.6),
              dict(x0=-13, y0=-11, x1=13, y1=11, floors=27, floor_h=3.1, facade='curtain', bay=3.0)],
    podium=dict(h=5.0, x0=-22, y0=-18, x1=22, y1=18, wall='W_concrete', storefronts=True, entrance=dict(side='front', at=-6, w=2.0)), crown={'type': 'mast', 'h': 12}, tints={'S_glass': '#6a8fa3'}))
add(3, 'res_tower', 'b', tower('38-storey residential tower: stucco with punched windows and balconies, two setbacks, a water tank on the roof.',
    'tower', [dict(x0=-17, y0=-11, x1=17, y1=11, floors=22, floor_h=3.1, facade='punched', wall='W_stucco', window='O_apt_slider', balconies=True, bay=3.4, pier_w=0.6),
              dict(x0=-13, y0=-9, x1=13, y1=9, floors=12, floor_h=3.1, facade='punched', wall='W_stucco', window='O_apt_slider', bay=3.2, pier_w=0.6),
              dict(x0=-9, y0=-7, x1=9, y1=7, floors=4, floor_h=3.1, facade='curtain', bay=3.0)],
    podium=dict(h=5.5, wall='W_concrete', storefronts=True, entrance=dict(side='front', at=0, w=2.4)), crown={'type': 'penthouse', 'h': 4}, roof={'ac': 2, 'tank': True}, tints={'W_stucco': '#eadfcd'}))

# 4 tract houses (1980s-2000s, two storeys, tile roof, three-car garage) - large house class
for alt, roof_main, roof_g, tint, win, about in (
        ('a', G(2.0), G(1.3, extend={'start': 2.5}), '#e9dcc3', 'O_win_dh_div', 'Two-storey stucco tract house (Mira Mesa / Rancho Bernardo, 1985-2005): tile roof, three-car garage wing to the street.'),
        ('b', HIP(2.0), HIP(1.3), '#d9c7a8', 'O_win_dh_white', 'Two-storey stucco tract house under a hipped tile roof: three-car garage beside the entry, a covered entry porch.')):
    add(4, 'tract_house', alt, house(about, 'house_large',
        [dict(x0=-6, y0=-5, x1=6, y1=5, floor=0.3, plate=6.3, storeys=2, roof=roof_main),
         dict(x0=6, y0=-5, x1=15.4, y1=1.5, floor=0.0, plate=3.0, roof=roof_g)],
        row('front', -5.4, -0.6, 2) + [dict(side='front', at=1.4, kind='door')] + row('front', 2.6, 5.4, 1) + row('front', -5.4, 5.4, 3, storey=1)
        + row('back', -5.4, 5.4, 3) + row('back', -5.4, 5.4, 3, storey=1) + row('left', -4.4, 4.4, 2) + row('left', -4.4, 4.4, 2, storey=1) + row('right', 1.8, 4.4, 1)
        + [dict(block=1, side='front', at=x, kind='garage') for x in (7.6, 10.7, 13.8)] + [dict(block=1, side='right', at=-1.8, kind='door')],
        dict(TRACT, window=win), tints={'W_stucco': tint, 'S_white': '#f1ece2'},
        porch=dict(side='front', span=[0.2, 2.6], depth=1.5, floor=0.3, posts=[0.35, 2.45], steps_at=[0.8, 2.0]),
        extras=dict(meter=['left', 2.5], ac=['back', -2.0], gable_vents=True), require=PITCHED_NEEDS + ['base']))

add(5, 'hillside_house', 'a', house('Canyon-rim house on a tall concrete foundation (the downhill side): a long stair to the door, a deck-like porch, a low gable.',
    'house', [dict(x0=-6, y0=-4, x1=6, y1=4, floor=2.6, plate=5.6, roof=G(1.6, o=0.6))],
    row('front', -5.4, -0.4, 2, shutters=True) + [dict(side='front', at=1.6, kind='door')] + row('front', 3.0, 5.4, 1) + row('back', -5.4, 5.4, 3) + row('left', -3.4, 3.4, 2) + row('right', -3.4, 3.4, 2),
    dict(SIDING, wall='W_bb', window='O_win_modern', door='O_door_modern'), tints={'W_bb': '#8e9a8a'}, chimney=dict(x0=3.2, y0=0.8, x1=3.9, y1=1.5, top=8.4),
    extras=dict(gable_vents=True), require=PITCHED_NEEDS + ['rail']))
add(5, 'hillside_house', 'b', house('Mid-century hillside house: flat roof, a garage at street level below, the house on top, a stair up the side.',
    'house', [dict(x0=-6.5, y0=-4.5, x1=6.5, y1=4.5, floor=3.2, plate=6.2, roof=FLAT(0.4))],
    [dict(side='front', at=-3.0, kind='garage')] + row('front', 0.5, 6.0, 2, sill=0.6, w=1.8) + row('back', -6.0, 6.0, 3) + row('left', -4.0, 4.0, 2) + [dict(side='right', at=0.0, kind='door')],
    dict(MODERN, wall='W_stucco', surround=False, shutters=False), tints={'W_stucco': '#e8e1d2'}, extras=dict(), require=['sill', 'base', 'rail', 'roof_feature']))

add(6, 'adu', 'a', house('Backyard granny flat (ADU): 5 x 6 m, stucco, a low gable, one door and three windows.', 'adu',
    [dict(x0=-3, y0=-2.5, x1=3, y1=2.5, floor=0.15, plate=2.9, roof=G(1.2, o=0.3, rake=0.2))],
    [dict(side='front', at=-1.2, kind='door'), dict(side='front', at=1.3, kind='window'), dict(side='left', at=0, kind='window'), dict(side='back', at=0.5, kind='window')],
    dict(TRACT, roof='R_comp', eave_tails=False), tints={'W_stucco': '#e2d6c0'}, extras=dict(gable_vents=False, lamp_by_door=False, number=False), require=[]))
add(6, 'adu', 'b', house('Modern ADU: 4.5 x 7 m, board-and-batten under a shed roof, a glass slider.', 'adu',
    [dict(x0=-3.5, y0=-2.25, x1=3.5, y1=2.25, floor=0.15, plate=2.8, roof=SHED(0.8, o=0.3))],
    [dict(side='front', at=-1.3, kind='slider'), dict(side='front', at=1.9, kind='window'), dict(side='right', at=0, kind='window')],
    dict(SIDING, wall='W_bb', roof='R_metal', window='O_win_modern', corner_boards=False), tints={'W_bb': '#5f6b70'}, extras=dict(gable_vents=False, lamp_by_door=False, number=False), require=[]))

add(7, 'mobile_home', 'a', house('Single-wide mobile home: 20 x 4.3 m, siding, a low roof, skirting, a little porch with steps.', 'house',
    [dict(x0=-10, y0=-2.15, x1=10, y1=2.15, floor=0.7, plate=3.4, roof=G(0.5, o=0.15, rake=0.1))],
    row('front', -9.4, -2.0, 3) + [dict(side='front', at=-0.6, kind='door')] + row('front', 1.0, 9.4, 3) + row('back', -9.4, 9.4, 5) + [dict(side='left', at=0, kind='window'), dict(side='right', at=0, kind='small')],
    dict(SIDING, corner_boards=False, eave_tails=False), tints={'W_siding': '#dfe2da'},
    porch=dict(side='front', span=[-1.8, 0.6], depth=1.4, floor=0.7, posts=[-1.65, 0.45], steps_at=[-1.3, -0.1]), extras=dict(ac=['back', 6.0], gable_vents=False), require=['sill', 'base', 'rail']))
add(7, 'mobile_home', 'b', house('Double-wide manufactured home: 18 x 8 m, a pitched comp roof, an attached carport-side porch.', 'house',
    [dict(x0=-9, y0=-4, x1=9, y1=4, floor=0.6, plate=3.5, roof=G(1.3, o=0.3))],
    row('front', -8.4, -1.0, 3) + [dict(side='front', at=0.6, kind='door')] + row('front', 2.4, 8.4, 2, shutters=True) + row('back', -8.4, 8.4, 4) + row('left', -3.4, 3.4, 2) + row('right', -3.4, 3.4, 1),
    dict(SIDING, wall='W_siding', corner_boards=True), tints={'W_siding': '#c9d3d6'},
    porch=dict(side='front', span=[-0.8, 2.0], depth=1.6, floor=0.6, posts=[-0.65, 1.85], steps_at=[0.1, 1.1]), extras=dict(meter=['right', 1.0], gable_vents=True), require=['sill', 'base', 'rail', 'gutter']))

add(8, 'sro_hotel', 'a', tower('Old downtown SRO hotel: 5 storeys of brick, tall punched windows, shops at the street, a painted sign.', 'apartment',
    [dict(x0=-12, y0=-8, x1=12, y1=8, floors=1, floor_h=4.6, facade='shop', wall='W_brick', bay=4.0, pier_w=0.8, sign='SG_hotel', awning='AW_red', blank=['left', 'right'], doors=[['back', 0, 'O_apt_door']]),
     dict(x0=-12, y0=-8, x1=12, y1=8, floors=4, floor_h=3.2, facade='punched', wall='W_brick', window='O_civic_win', sill=0.5, bay=2.4, pier_w=0.8, blank=['left', 'right'])],
    roof={'ac': 1, 'tank': True}, tints={'W_brick': '#a7684f'}))
add(8, 'sro_hotel', 'b', tower('SRO hotel, 1920s stucco: 4 storeys, a central entry, ribbon-like window pairs, a cornice.', 'apartment',
    [dict(x0=-11, y0=-9, x1=11, y1=9, floors=1, floor_h=4.2, facade='shop', wall='W_stucco', bay=3.6, pier_w=0.7, sign='SG_motel', storefront='O_civic_win', blank=['left', 'right'], doors=[['back', 3, 'O_apt_door']]),
     dict(x0=-11, y0=-9, x1=11, y1=9, floors=3, floor_h=3.2, facade='punched', wall='W_stucco', window='O_win_dh_div', bay=1.8, pier_w=0.7, blank=['left', 'right'])],
    roof={'ac': 2}, tints={'W_stucco': '#d9c09a'}))

add(9, 'student_housing', 'a', tower('Student housing block: 6 storeys, two-tone stucco, a study-lounge glass corner on the ground floor.', 'apartment_large',
    [dict(x0=-25, y0=-9, x1=25, y1=9, floors=1, floor_h=4.2, facade='shop', wall='W_concrete', storefront='O_storefront', bay=5.0, pier_w=0.6, shop_sides=['front', 'right']),
     dict(x0=-25, y0=-9, x1=25, y1=9, floors=5, floor_h=3.0, facade='punched', wall='W_stucco', window='O_apt_slider', bay=3.1, pier_w=0.6)],
    tints={'W_stucco': '#e6dccb'}))
add(9, 'student_housing', 'b', tower('Student housing: 5 storeys of brick and board-and-batten, ribbon windows, a bike-room ground floor.', 'apartment_large',
    [dict(x0=-22, y0=-10, x1=22, y1=10, floors=1, floor_h=3.8, facade='punched', wall='W_brick', window='O_ribbon', bay=4.4, pier_w=0.6, doors=[['front', 0, 'O_shopdoor'], ['back', 0, 'O_apt_door']]),
     dict(x0=-22, y0=-10, x1=22, y1=10, floors=4, floor_h=3.0, facade='ribbon', wall='W_bb', bay=4.4, pier_w=0.6)],
    tints={'W_brick': '#9f6a56', 'W_bb': '#6d757a'}))

add(10, 'senior_living', 'a', house('Senior living building: three storeys under a hipped tile roof, a covered drop-off porch, Spanish detailing.', 'apartment_large',
    [dict(x0=-18, y0=-7, x1=18, y1=7, floor=0.2, plate=9.2, storeys=3, roof=HIP(2.6, o=0.6))],
    row('front', -17.4, -2.0, 5) + [dict(side='front', at=0, kind='door', style='O_civic_door', w=1.8, h=2.4)] + row('front', 2.0, 17.4, 5) + row('front', -17.4, 17.4, 11, storey=1) + row('front', -17.4, 17.4, 11, storey=2)
    + row('back', -17.4, 17.4, 11) + row('back', -17.4, 17.4, 11, storey=1) + row('back', -17.4, 17.4, 11, storey=2) + row('left', -6.4, 6.4, 4) + row('right', -6.4, 6.4, 4),
    dict(CITYH, door='O_apt_door'), atlas='city', tints={'W_stucco': '#eadcc5'}, porch=dict(side='front', span=[-3, 3], depth=3.5, floor=0.2, posts=[-2.8, 2.8], steps_at=[-1.5, 1.5]),
    require=['gutter', 'downspout', 'sill']))
add(10, 'senior_living', 'b', tower('Senior living: a 4-storey flat-roofed block with balconies on the garden side, a lobby with a canopy.', 'apartment_large',
    [dict(x0=-20, y0=-9, x1=20, y1=9, floors=4, floor_h=3.1, facade='punched', wall='W_stucco', window='O_apt_slider', balconies=True, bay=4.0, pier_w=0.6)],
    podium=None, tints={'W_stucco': '#e9e1d3'}))

add(11, 'gated_condo', 'a', house('Gated condo building: two storeys, eight flats, stucco and tile, stairs and porches at the ends.', 'apartment',
    [dict(x0=-14, y0=-6, x1=14, y1=6, floor=0.2, plate=6.2, storeys=2, roof=G(2.0))],
    row('front', -13.4, -1.0, 4) + [dict(side='front', at=0, kind='door')] + row('front', 1.0, 13.4, 4) + row('front', -13.4, 13.4, 8, storey=1) + row('back', -13.4, 13.4, 8) + row('back', -13.4, 13.4, 8, storey=1)
    + row('left', -5.4, 5.4, 2) + row('left', -5.4, 5.4, 2, storey=1) + row('right', -5.4, 5.4, 2) + row('right', -5.4, 5.4, 2, storey=1),
    CITYH, atlas='city', tints={'W_stucco': '#e3cfb2'}, extras=dict(gable_vents=True), require=['gutter', 'downspout', 'sill']))
add(11, 'gated_condo', 'b', house('Gated condo clubhouse building: a single storey with a hipped tile roof, French doors to the pool, a deep porch.', 'apartment',
    [dict(x0=-10, y0=-6, x1=10, y1=6, floor=0.2, plate=4.0, roof=HIP(2.2, o=0.6))],
    row('front', -9.4, -3.0, 2) + [dict(side='front', at=0, kind='door')] + row('front', 3.0, 9.4, 2) + [dict(side='back', at=x, kind='slider', w=1.6, style='O_patio') for x in (-6, -2, 2, 6)] + row('left', -5.4, 5.4, 2) + row('right', -5.4, 5.4, 2),
    CITYH, atlas='city', tints={'W_stucco': '#efe3cd'}, porch=dict(side='front', span=[-3.5, 3.5], depth=2.4, floor=0.2, posts=[-3.3, 3.3], steps_at=[-1.2, 1.2]), require=['gutter', 'downspout', 'sill']))

# ============================================================== commercial and office
add(12, 'office_tower', 'a', tower('24-storey office tower: a concrete grid on a stone podium, a curtain-glass top, a mast.', 'tower',
    [dict(x0=-16, y0=-14, x1=16, y1=14, floors=18, floor_h=3.8, facade='grid', wall='W_concrete', bay=3.2, pier_w=0.8), dict(x0=-12, y0=-10, x1=12, y1=10, floors=6, floor_h=3.8, facade='curtain', bay=3.0)],
    podium=dict(h=7.0, x0=-20, y0=-17, x1=20, y1=17, wall='W_concrete', storefronts=True, entrance=dict(side='front', at=0, w=2.4)), crown={'type': 'mast', 'h': 18}, tints={'S_wconcrete': '#d4cfc4', 'S_glass': '#55788b'}))
add(12, 'office_tower', 'b', tower('34-storey office tower: all curtain glass with fins, two setbacks, a crown of fins.', 'tower',
    [dict(x0=-17, y0=-15, x1=17, y1=15, floors=20, floor_h=3.9, facade='curtain', bay=3.0, fin=0.5), dict(x0=-14, y0=-12, x1=14, y1=12, floors=10, floor_h=3.9, facade='curtain', bay=3.0), dict(x0=-10, y0=-9, x1=10, y1=9, floors=4, floor_h=3.9, facade='curtain', bay=2.5)],
    podium=dict(h=8.0, wall='W_concrete', storefronts=True, entrance=dict(side='front', at=0, w=2.4)), crown={'type': 'fins', 'h': 10}, tints={'S_glass': '#3f6478', 'S_metal': '#c7ccd1'}))
add(13, 'hotel_tower', 'a', tower('32-storey hotel tower: a slab of punched rooms, a porte-cochere podium, a hotel sign, a penthouse crown.', 'tower',
    [dict(x0=-24, y0=-9, x1=24, y1=9, floors=31, floor_h=3.1, facade='punched', wall='W_stucco', window='O_apt_slider', bay=3.8, pier_w=0.6)],
    podium=dict(h=6.0, x0=-26, y0=-14, x1=26, y1=12, wall='W_concrete', storefronts=True, entrance=dict(side='front', at=0, w=2.4)), crown={'type': 'penthouse', 'h': 5}, tints={'W_stucco': '#efe9df'}))
add(13, 'hotel_tower', 'b', tower('36-storey hotel tower: curved-reading curtain glass stepped twice, ribbon-window lower floors, a spire.', 'tower',
    [dict(x0=-18, y0=-13, x1=18, y1=13, floors=6, floor_h=3.6, facade='ribbon', wall='W_concrete', bay=4.0, pier_w=0.8), dict(x0=-15, y0=-11, x1=15, y1=11, floors=22, floor_h=3.2, facade='curtain', bay=3.0), dict(x0=-11, y0=-8, x1=11, y1=8, floors=8, floor_h=3.2, facade='curtain', bay=2.8)],
    podium=dict(h=6.5, x0=-22, y0=-16, x1=22, y1=16, wall='W_concrete', storefronts=True, entrance=dict(side='front', at=0, w=2.4)), crown={'type': 'spire', 'h': 16}, tints={'S_glass': '#5e8197'}))
add(14, 'office_park', 'a', tower('Suburban office building, 3 storeys: tinted glass bands between concrete spandrels, a glass entry.', 'apartment_large',
    [dict(x0=-30, y0=-14, x1=30, y1=14, floors=3, floor_h=4.0, facade='ribbon', wall='W_concrete', window='O_ribbon', bay=6.0, pier_w=0.8, doors=[['front', 0, 'O_civic_door'], ['back', 0, 'O_apt_door']])],
    tints={'S_wconcrete': '#d7d2c8'}))
add(14, 'office_park', 'b', tower('Suburban office building, 4 storeys: dark curtain glass all round with fins, a stucco stair core.', 'apartment_large',
    [dict(x0=-24, y0=-15, x1=24, y1=15, floors=4, floor_h=4.0, facade='curtain', bay=4.0, fin=0.35)],
    tints={'S_glass': '#2f4654'}))
add(15, 'biotech', 'a', tower('Biotech lab building (Sorrento Valley): 3 tall lab floors of grid and glass, a mechanical penthouse with louvres.', 'apartment_large',
    [dict(x0=-28, y0=-16, x1=28, y1=16, floors=3, floor_h=4.6, facade='grid', wall='W_concrete', bay=4.0, pier_w=0.6)],
    crown={'type': 'penthouse', 'h': 5.5}, roof={'ac': 4}, tints={'S_wconcrete': '#e2ddd3', 'S_glass': '#4f7488'}))
add(15, 'biotech', 'b', tower('Tech campus building (UTC): 4 storeys of glass and white panels, a fin crown hiding the plant.', 'apartment_large',
    [dict(x0=-26, y0=-14, x1=26, y1=14, floors=4, floor_h=4.2, facade='curtain', bay=3.5, fin=0.6, fin_region='S_white')],
    crown={'type': 'fins', 'h': 3.0}, roof={'ac': 3}, tints={'S_glass': '#486d80'}))
add(17, 'mall_anchor', 'a', tower('Regional mall anchor store: a tall blank box with an entrance bay, a big sign, a canopy (Mission Valley).', 'civic',
    [dict(x0=-35, y0=-25, x1=35, y1=25, floors=2, floor_h=6.0, facade='punched', wall='W_stucco', window='O_louver', bay=10.0, pier_w=1.0, blank=['left', 'right', 'back'], doors=[['back', -20, 'O_rollup'], ['back', -12, 'O_rollup']])],
    podium=dict(h=7.0, wall='W_stucco', storefronts=False, entrance=dict(side='front', at=0, w=2.4)), tints={'W_stucco': '#e1d2b9'}))
add(17, 'mall_anchor', 'b', tower('Mall anchor store, 1970s: brick-clad box, a glass entry pavilion, a deep entrance canopy.', 'civic',
    [dict(x0=-32, y0=-24, x1=32, y1=24, floors=1, floor_h=11.0, facade='shop', wall='W_brick', storefront='O_storefront', bay=8.0, pier_w=2.0, sign='SG_market', blank=['left', 'right'], doors=[['back', 0, 'O_rollup'], ['back', 10, 'O_rollup']])],
    tints={'W_brick': '#a8775f'}))
add(18, 'mini_mall', 'a', tower('Two-storey corner mini-mall: shops with awnings below, offices above, a stair at the end.', 'shop_bays',
    [dict(x0=-18, y0=-7, x1=18, y1=7, floors=1, floor_h=4.2, facade='shop', wall='W_stucco', bay=4.5, pier_w=0.5, awning='AW_green', sign='SG_realty', shop_sides=['front', 'right'], awning_sides=['front', 'right'], doors=[['back', 0, 'O_apt_door']]),
     dict(x0=-18, y0=-7, x1=18, y1=7, floors=1, floor_h=3.4, facade='punched', wall='W_stucco', window='O_ribbon', bay=4.5, pier_w=0.5)],
    frontage_m=36, tints={'W_stucco': '#e5d6bd'}))
add(18, 'mini_mall', 'b', tower('Corner mini-mall, 1980s: brick base, stucco upper floor, red awnings.', 'shop_bays',
    [dict(x0=-15, y0=-8, x1=15, y1=8, floors=1, floor_h=4.2, facade='shop', wall='W_brick', bay=3.75, pier_w=0.5, awning='AW_red', sign='SG_bistro', doors=[['back', 0, 'O_apt_door']], blank=['left']),
     dict(x0=-15, y0=-8, x1=15, y1=8, floors=1, floor_h=3.4, facade='punched', wall='W_stucco', window='O_apt_slider', bay=3.75, pier_w=0.5)],
    frontage_m=30, tints={'W_brick': '#b4806a', 'W_stucco': '#eee5d6'}))

def shop(num, typ, alt, about, w, d, h, wall, sign, awning=None, cls='corner_shop', roof=None, bay=4.0, storefront='O_storefront', doors=None, tint=None, frontage=None, crown=None, shop_sides=None):
    t = dict(x0=-w / 2, y0=-d / 2, x1=w / 2, y1=d / 2, floors=1, floor_h=h, facade='shop', wall=wall, bay=bay, pier_w=0.5, sign=sign, storefront=storefront,
             doors=doors or [['back', 0, 'O_apt_door']])
    if awning: t['awning'] = awning
    if shop_sides: t['shop_sides'] = shop_sides; t['awning_sides'] = shop_sides
    s = tower(about, cls, [t], crown=crown or {'type': 'parapet'}, roof=roof or {'ac': 2}, tints={wall: tint} if tint else {})
    if frontage: s['frontage_m'] = frontage
    add(num, typ, alt, s)

shop(19, 'drive_thru', 'a', 'Drive-thru burger restaurant: stucco box, a glass front and side, a sign, a drive-up window at the back.', 14, 10, 4.6, 'W_stucco', 'SG_cafe', 'AW_red', shop_sides=['front', 'left'], doors=[['back', 3, 'O_apt_door'], ['right', 0, 'O_apt_slider']], tint='#efe2c8')
shop(19, 'drive_thru', 'b', 'Drive-thru coffee kiosk building: board-and-batten, a tall parapet, the pickup window on the side.', 10, 7, 4.2, 'W_bb', 'SG_cafe', 'AW_black', doors=[['right', 0, 'O_apt_slider'], ['back', 2, 'O_apt_door']], tint='#4f5a5e')
shop(20, 'car_dealer', 'a', 'Car dealership: a tall glass showroom across the front, service bays with roll-up doors behind.', 36, 22, 6.5, 'W_concrete', 'SG_fuel', cls='shop_bays', bay=6.0, frontage=36, shop_sides=['front', 'left'], doors=[['right', -6, 'O_rollup'], ['right', 0, 'O_rollup'], ['right', 6, 'O_rollup'], ['back', 0, 'O_apt_door']])
shop(20, 'car_dealer', 'b', 'Car dealership, 1960s: a long low showroom with a deep canopy front, a service wing of roll-ups.', 40, 18, 5.5, 'W_stucco', 'SG_fuel', 'AW_navy', cls='shop_bays', bay=5.0, frontage=40, doors=[['back', -12, 'O_rollup'], ['back', -6, 'O_rollup'], ['back', 0, 'O_rollup'], ['back', 6, 'O_rollup']], tint='#e8e3d8')
shop(21, 'taco_shop', 'a', 'Taco shop: a small stucco box, a painted sign, a walk-up window, red awning.', 10, 8, 4.0, 'W_stucco', 'SG_cafe', 'AW_red', bay=3.0, tint='#f0c987')
shop(21, 'taco_shop', 'b', 'Mercado: a brick-fronted neighbourhood market with a green awning and a roll-up delivery door.', 16, 14, 4.4, 'W_brick', 'SG_market', 'AW_green', bay=4.0, doors=[['back', 3, 'O_rollup']], tint='#b07a5e')
shop(22, 'liquor_store', 'a', 'Corner liquor store: barred-reading glass front on two sides, a big sign band, stucco.', 14, 12, 4.4, 'W_stucco', 'SG_market', shop_sides=['front', 'right'], tint='#e2d8c6')
shop(22, 'liquor_store', 'b', 'Corner market: brick, a navy awning along two streets, the door on the corner bay.', 13, 13, 4.2, 'W_brick', 'SG_market', 'AW_navy', bay=3.25, shop_sides=['front', 'left'], tint='#a66a52')
add(23, 'brewery', 'a', house('Brewery taproom in a converted warehouse: a metal gable, two roll-up doors opened to the patio, clerestory windows.', 'warehouse',
    [dict(x0=-15, y0=-10, x1=15, y1=10, floor=0.0, plate=6.0, roof=G(2.5, ridge='y', o=0.3, rake=0.2))],
    [dict(side='front', at=-6, kind='garage', w=4.0, h=3.8), dict(side='front', at=6, kind='garage', w=4.0, h=3.8), dict(side='front', at=0, kind='door', style='O_shopdoor', h=3.0, w=1.6)] + row('left', -9.4, 9.4, 4, kind='small', sill=4.3) + row('right', -9.4, 9.4, 4, kind='small', sill=4.3) + [dict(side='back', at=0, kind='door')],
    dict(SHED_IND, wall='W_brick', small='O_ribbon'), atlas='city', tints={'W_brick': '#a5694f'}, require=['gutter', 'downspout']))
add(23, 'brewery', 'b', house('Brewery in a sawtooth-era warehouse: siding walls, a low hip, a row of roll-ups at the loading side.', 'warehouse',
    [dict(x0=-18, y0=-12, x1=18, y1=12, floor=0.0, plate=6.5, roof=HIP(2.2, o=0.3))],
    [dict(side='front', at=x, kind='garage', w=4.0, h=4.0) for x in (-11, -5, 8)] + [dict(side='front', at=2, kind='door', style='O_shopdoor', h=3.0, w=1.6)] + row('left', -11, 11, 5, kind='small', sill=4.5) + row('back', -17, 17, 6, kind='small', sill=4.5),
    dict(SHED_IND, small='O_ribbon'), atlas='city', tints={'W_siding': '#9aa7a6'}, require=['gutter', 'downspout']))
shop(24, 'gym', 'a', 'Gym box: a tall blank stucco box with a glass corner, a big sign band.', 30, 25, 7.0, 'W_stucco', 'SG_rec', bay=6.0, shop_sides=['front'], doors=[['back', 0, 'O_apt_door'], ['left', 5, 'O_apt_door']], tint='#d9d4cb')
shop(24, 'gym', 'b', 'Gym in a former supermarket: brick, a long glass front, black awnings.', 36, 28, 6.0, 'W_brick', 'SG_rec', 'AW_black', bay=6.0, doors=[['back', 8, 'O_rollup']], tint='#8c6553')
add(25, 'cinema', 'a', tower('Standalone multiplex: a tall blank auditorium box, a glass lobby front with a sign band.', 'civic',
    [dict(x0=-30, y0=-25, x1=30, y1=25, floors=1, floor_h=13.0, facade='shop', wall='W_stucco', storefront='O_storefront', bay=6.0, pier_w=1.0, sign='SG_theatre', blank=['left', 'right'], doors=[['back', -10, 'O_apt_door'], ['back', 10, 'O_apt_door']])],
    tints={'W_stucco': '#cdbda3'}))
add(25, 'cinema', 'b', tower('Multiplex in a lifestyle centre: a two-floor glass lobby, a brick auditorium mass behind, a marquee.', 'civic',
    [dict(x0=-28, y0=-24, x1=28, y1=24, floors=1, floor_h=6.0, facade='shop', wall='W_brick', bay=5.6, pier_w=0.7, sign='SG_theatre', awning='AW_red', blank=['left', 'right'], doors=[['back', 0, 'O_apt_door']]),
     dict(x0=-28, y0=-24, x1=28, y1=24, floors=1, floor_h=7.0, facade='punched', wall='W_brick', window='O_louver', bay=14.0, pier_w=1.0, blank=['left', 'right', 'back'])],
    tints={'W_brick': '#93594a'}))
shop(26, 'nightclub', 'a', 'Nightclub: a black-painted box, a single door, a marquee sign, no windows.', 20, 26, 7.0, 'W_concrete', 'SG_bar', 'AW_black', bay=20.0, storefront='O_louver', tint='#3b3b40')
shop(26, 'nightclub', 'b', 'Music venue in an old brick theatre front: arched-reading windows, a marquee.', 18, 30, 8.0, 'W_brick', 'SG_theatre', bay=4.5, storefront='O_civic_win', tint='#8b4d3e')
shop(27, 'donut_shop', 'a', 'Donut shop pad building in a parking lot: glass on three sides, a pink sign band.', 11, 9, 4.0, 'W_stucco', 'SG_bakery', bay=3.7, shop_sides=['front', 'left', 'right'], tint='#f2d4d6')
shop(27, 'donut_shop', 'b', 'Donut and coffee pad building: brick wainscot-reading base, a teal awning.', 12, 9, 4.2, 'W_brick', 'SG_bakery', 'AW_green', bay=4.0, tint='#b98a72')
shop(28, 'auto_repair', 'a', 'Auto repair shop: three roll-up bays, a small office with a glass front.', 22, 14, 5.0, 'W_concrete', 'SG_fuel', bay=22.0, doors=[['front', -6, 'O_rollup'], ['front', -1.5, 'O_rollup'], ['front', 3.0, 'O_rollup'], ['back', 0, 'O_apt_door']], cls='warehouse')
shop(28, 'auto_repair', 'b', 'Tyre and smog-check shop: two bays, a tyre-sign band, a navy awning over the office.', 18, 12, 4.8, 'W_stucco', 'SG_fuel', bay=18.0, doors=[['front', -5, 'O_rollup'], ['front', 0, 'O_rollup'], ['back', 0, 'O_apt_door']], cls='warehouse', tint='#e9e3d6')
shop(29, 'boardwalk_strip', 'a', 'Boardwalk shop strip: five little shops with awnings and signs (surf, cafe, bar).', 30, 9, 4.2, 'W_siding', 'SG_surf', 'AW_navy', cls='shop_bays', bay=6.0, frontage=30, tint='#cfe0e4')
shop(29, 'boardwalk_strip', 'b', 'Harbour-village shop strip: board-and-batten, shingle-reading roofline, green awnings.', 24, 8, 4.2, 'W_bb', 'SG_boutique', 'AW_green', cls='shop_bays', bay=4.8, frontage=24, tint='#a8b8a2')

# ============================================================== civic, public and transport
add(32, 'transit_centre', 'a', tower('Transit centre building: a glass waiting hall with a long canopy front, a stucco office end.', 'civic',
    [dict(x0=-20, y0=-8, x1=20, y1=8, floors=1, floor_h=6.0, facade='shop', wall='W_concrete', bay=5.0, pier_w=0.6, sign='SG_emergency', awning='AW_navy', shop_sides=['front', 'back'], awning_sides=['front', 'back'])],
    tints={'S_wconcrete': '#d3d0c8'}))
add(32, 'transit_centre', 'b', tower('Bus depot office and drivers building: two floors of ribbon windows over a brick base.', 'civic',
    [dict(x0=-16, y0=-9, x1=16, y1=9, floors=1, floor_h=4.0, facade='punched', wall='W_brick', window='O_ribbon', bay=4.0, pier_w=0.6, doors=[['front', 0, 'O_civic_door']]), dict(x0=-16, y0=-9, x1=16, y1=9, floors=1, floor_h=3.6, facade='ribbon', wall='W_concrete', bay=4.0)],
    tints={'W_brick': '#a77560'}))
add(34, 'church', 'a', house('Mission-revival church: a front-gabled nave of white stucco, tall lancet windows, a bell tower with a tiled cap.', 'civic',
    [dict(x0=-7, y0=-14, x1=7, y1=14, floor=0.3, plate=8.0, roof=G(4.5, ridge='y', o=0.4, rake=0.3))],
    [dict(side='front', at=0, kind='door', style='O_civic_door', w=1.8, h=2.8)] + [dict(side='front', at=x, kind='window', style='O_lancet', w=1.0, h=3.0, sill=1.5) for x in (-4, 4)]
    + row('left', -13, 13, 6, style='O_lancet', w=1.0, h=3.0, sill=2.0) + row('right', -13, 13, 6, style='O_lancet', w=1.0, h=3.0, sill=2.0) + [dict(side='back', at=0, kind='door')],
    CITYH, atlas='city', tints={'W_stucco': '#f2ece0'}, chimney=dict(x0=7.05, y0=-14, x1=10.0, y1=-11.05, top=16.0, through='side', region='W_stucco', cap='pyramid', cap_h=3.0, belfry='O_louver'),
    extras=dict(gable_vents=False), require=['gutter', 'downspout', 'chimney']))
add(34, 'church', 'b', house('Suburban megachurch: a wide hipped auditorium, a glass entry, a stucco bell tower.', 'civic',
    [dict(x0=-22, y0=-16, x1=22, y1=16, floor=0.2, plate=8.0, roof=HIP(4.0, o=0.6))],
    [dict(side='front', at=x, kind='door', style='O_civic_door', w=1.8, h=2.8) for x in (-4, 0, 4)] + row('front', -21, -7, 3, style='O_civic_win', w=1.3, h=2.8, sill=1.2) + row('front', 7, 21, 3, style='O_civic_win', w=1.3, h=2.8, sill=1.2)
    + row('left', -15, 15, 5, style='O_civic_win', w=1.3, h=2.8, sill=1.2) + row('right', -15, 15, 5, style='O_civic_win', w=1.3, h=2.8, sill=1.2) + [dict(side='back', at=x, kind='door') for x in (-10, 10)],
    CITYH, atlas='city', tints={'W_stucco': '#e4d9c6'}, chimney=dict(x0=22.05, y0=-16, x1=25.0, y1=-13.05, top=18.0, through='side', region='W_stucco', cap='pyramid', cap_h=4.0, cap_region='S_metal', belfry='O_louver'),
    require=['gutter', 'downspout', 'chimney']))
add(35, 'high_school', 'a', house('High school gym: a tall brick box under a low metal gable, clerestory windows, double doors.', 'civic',
    [dict(x0=-20, y0=-15, x1=20, y1=15, floor=0.0, plate=9.0, roof=G(2.5, ridge='x', o=0.4))],
    [dict(side='front', at=x, kind='door', style='O_civic_door', w=1.8, h=2.8) for x in (-3, 3)] + row('front', -19, -5, 3, kind='small', style='O_ribbon', w=2.4, h=1.0, sill=6.5) + row('front', 5, 19, 3, kind='small', style='O_ribbon', w=2.4, h=1.0, sill=6.5) + row('back', -19, 19, 8, kind='small', style='O_ribbon', w=2.4, h=1.0, sill=6.5) + [dict(side='left', at=0, kind='door'), dict(side='right', at=0, kind='door')],
    dict(SHED_IND, wall='W_brick'), atlas='city', tints={'W_brick': '#a66a52'}, require=['gutter', 'downspout']))
add(35, 'high_school', 'b', tower('High school classroom building: 2 storeys of ribbon windows, a covered walkway along the front.', 'civic',
    [dict(x0=-30, y0=-9, x1=30, y1=9, floors=2, floor_h=3.8, facade='ribbon', wall='W_stucco', bay=5.0, pier_w=0.6, doors=[['front', -15, 'O_apt_door'], ['front', 15, 'O_apt_door'], ['back', 0, 'O_apt_door']])],
    tints={'W_stucco': '#e2d7c2'}))
add(36, 'elementary', 'a', house('Elementary classroom wing: a single storey of classrooms, a long covered walkway, a low gable.', 'civic',
    [dict(x0=-24, y0=-6, x1=24, y1=6, floor=0.15, plate=3.6, roof=G(1.6, o=1.2))],
    sum([[dict(side='front', at=x - 2.2, kind='door', style='O_apt_door'), dict(side='front', at=x + 0.6, kind='window', w=2.4, style='O_ribbon', h=1.0, sill=1.0)] for x in (-18, -6, 6, 18)], []) + row('back', -23, 23, 8, w=2.4, style='O_ribbon', h=1.0, sill=1.0),
    CITYH, atlas='city', tints={'W_stucco': '#e9d9b8'}, porch=dict(side='front', span=[-23.5, 23.5], depth=2.2, floor=0.15, posts=[-23.3, -11.65, 0.0001, 11.65, 23.3], steps_at=[-1, 1]), require=['gutter', 'downspout']))
add(36, 'elementary', 'b', house('Portable classroom: a 10 x 7 m siding box on blocks, a ramp-side stair with a rail, a shed roof.', 'house',
    [dict(x0=-5, y0=-3.5, x1=5, y1=3.5, floor=0.6, plate=3.4, roof=SHED(0.3, o=0.25))],
    [dict(side='front', at=-2.8, kind='door', style='O_apt_door')] + row('front', -1.6, 4.4, 2) + row('back', -4.4, 4.4, 3) + [dict(side='right', at=0, kind='small')],
    dict(SIDING, corner_boards=True, door='O_apt_door'), atlas='city', tints={'W_siding': '#d7cba8'}, extras=dict(ac=['left', 0.0], gable_vents=False), require=['rail', 'base']))
add(37, 'community_college', 'a', tower('Community college classroom building: 3 storeys of concrete grid and glass, a stair tower of brick.', 'civic',
    [dict(x0=-26, y0=-12, x1=26, y1=12, floors=3, floor_h=4.0, facade='grid', wall='W_concrete', bay=4.0, pier_w=0.7)],
    podium=None, crown={'type': 'penthouse', 'h': 3.5}, tints={'S_wconcrete': '#d9d4c9'}))
add(37, 'community_college', 'b', tower('Community college library and learning centre: brick base, a glass reading-room floor above.', 'civic',
    [dict(x0=-22, y0=-14, x1=22, y1=14, floors=1, floor_h=4.5, facade='punched', wall='W_brick', window='O_civic_win', bay=3.0, pier_w=0.7, doors=[['front', 0, 'O_civic_door']]), dict(x0=-22, y0=-14, x1=22, y1=14, floors=2, floor_h=4.0, facade='curtain', bay=3.0)],
    tints={'W_brick': '#9c6450', 'S_glass': '#587b8e'}))
add(38, 'county_admin', 'a', tower('County administration building: 7 storeys, a Spanish-revival-reading stucco grid, a tiled-reading penthouse.', 'tower',
    [dict(x0=-24, y0=-14, x1=24, y1=14, floors=7, floor_h=3.8, facade='grid', wall='W_stucco', bay=3.0, pier_w=0.9)],
    podium=dict(h=5.0, wall='W_stucco', storefronts=False, entrance=dict(side='front', at=0, w=2.4)), crown={'type': 'penthouse', 'h': 4.5}, tints={'W_stucco': '#efe4cf', 'S_stucco': '#efe4cf'}))
add(38, 'county_admin', 'b', tower('County operations building: 5 storeys of precast ribbon windows, a glass entry pavilion.', 'tower',
    [dict(x0=-28, y0=-15, x1=28, y1=15, floors=5, floor_h=3.8, facade='ribbon', wall='W_concrete', bay=4.0, pier_w=0.8)],
    podium=dict(h=5.0, wall='W_concrete', storefronts=True, entrance=dict(side='front', at=0, w=2.4)), tints={'S_wconcrete': '#c9c5bb'}))
add(39, 'jail', 'a', tower('Detention centre: an 8-storey concrete slab, narrow slit windows, a blank secure base.', 'tower',
    [dict(x0=-24, y0=-14, x1=24, y1=14, floors=8, floor_h=3.4, facade='punched', wall='W_concrete', window='O_louver', sill=1.4, bay=3.4, pier_w=0.8)],
    podium=dict(h=6.0, wall='W_concrete', storefronts=False, entrance=dict(side='front', at=0, w=1.8)), tints={'W_concrete': '#bdb7ad'}))
add(39, 'jail', 'b', tower('County jail, low-rise: 3 storeys, a sally-port of roll-up doors, a few narrow windows.', 'civic',
    [dict(x0=-30, y0=-20, x1=30, y1=20, floors=3, floor_h=3.6, facade='punched', wall='W_concrete', window='O_louver', sill=1.6, bay=4.0, pier_w=1.0, doors=[['back', -6, 'O_rollup'], ['back', 0, 'O_rollup'], ['front', 0, 'O_civic_door']])],
    tints={'W_concrete': '#c4bfb4'}))
add(40, 'dmv', 'a', tower('DMV office: a single-storey stucco block, a glass entry, a sign band, a deep canopy.', 'civic',
    [dict(x0=-24, y0=-15, x1=24, y1=15, floors=1, floor_h=5.0, facade='shop', wall='W_stucco', storefront='O_civic_win', bay=4.0, pier_w=0.7, sign='SG_post', awning='AW_navy', doors=[['back', 0, 'O_apt_door']])],
    tints={'W_stucco': '#e1d7c4'}))
add(40, 'dmv', 'b', tower('Government service office: brick, ribbon windows, two storeys, an entry canopy.', 'civic',
    [dict(x0=-20, y0=-12, x1=20, y1=12, floors=2, floor_h=4.0, facade='ribbon', wall='W_brick', bay=4.0, pier_w=0.7, doors=[['front', 0, 'O_civic_door'], ['back', 0, 'O_apt_door']])],
    tints={'W_brick': '#a37563'}))
add(41, 'clinic', 'a', tower('Medical office building: 3 storeys of white panels and glass bands, a covered drop-off.', 'apartment',
    [dict(x0=-15, y0=-10, x1=15, y1=10, floors=3, floor_h=4.0, facade='ribbon', wall='W_stucco', bay=3.75, pier_w=0.6, doors=[['front', 0, 'O_civic_door'], ['back', 0, 'O_apt_door']])],
    tints={'W_stucco': '#f2efe8'}))
add(41, 'clinic', 'b', tower('Neighbourhood clinic: a single storey, stucco, punched windows, a hospital-blue awning and sign.', 'apartment',
    [dict(x0=-14, y0=-9, x1=14, y1=9, floors=1, floor_h=4.4, facade='shop', wall='W_stucco', storefront='O_civic_win', bay=3.5, pier_w=0.6, sign='SG_hospital', awning='AW_navy', doors=[['back', 0, 'O_apt_door']])],
    tints={'W_stucco': '#e6eef0'}))
add(43, 'treatment_plant', 'a', house('Water treatment operations building: a concrete box under a low metal gable, roll-up doors to the pump hall.', 'warehouse',
    [dict(x0=-15, y0=-9, x1=15, y1=9, floor=0.0, plate=7.0, roof=G(1.8, o=0.3))],
    [dict(side='front', at=-6, kind='garage', w=4.0, h=4.0), dict(side='front', at=6, kind='garage', w=4.0, h=4.0), dict(side='front', at=0, kind='door')] + row('left', -8, 8, 3, kind='small', sill=4.5) + row('back', -14, 14, 5, kind='small', sill=4.5),
    dict(SHED_IND, wall='W_concrete'), atlas='city', tints={'W_concrete': '#bcb8ae'}, require=['gutter', 'downspout']))
add(43, 'treatment_plant', 'b', tower('Treatment plant control and lab building: 2 storeys, ribbon windows, a louvred plant penthouse.', 'warehouse',
    [dict(x0=-14, y0=-8, x1=14, y1=8, floors=2, floor_h=3.8, facade='ribbon', wall='W_concrete', bay=4.0, pier_w=0.6, doors=[['front', 0, 'O_apt_door'], ['back', 4, 'O_rollup']])],
    crown={'type': 'penthouse', 'h': 3.0}, tints={'S_wconcrete': '#c8c3b8'}))
add(44, 'cemetery', 'a', house('Cemetery chapel: a small front-gabled stucco chapel with lancet windows and a bell cote tower.', 'civic',
    [dict(x0=-4, y0=-7, x1=4, y1=7, floor=0.3, plate=5.0, roof=G(3.0, ridge='y', o=0.3, rake=0.2))],
    [dict(side='front', at=0, kind='door', style='O_civic_door', w=1.8, h=2.8)] + row('left', -6, 6, 3, style='O_lancet', w=1.0, h=3.0, sill=0.8) + row('right', -6, 6, 3, style='O_lancet', w=1.0, h=3.0, sill=0.8),
    CITYH, atlas='city', tints={'W_stucco': '#efe9dd'}, chimney=dict(x0=-1.0, y0=-7.9, x1=1.0, y1=-7.05, top=10.0, through='side', region='W_stucco', cap='pyramid', cap_h=1.8, belfry='O_louver'),
    extras=dict(gable_vents=False, number=False), require=['gutter', 'chimney']))
add(44, 'cemetery', 'b', tower('Mausoleum: a low stone-coloured block with a bronze door, blank walls, a heavy cornice.', 'civic',
    [dict(x0=-9, y0=-6, x1=9, y1=6, floors=1, floor_h=5.0, facade='punched', wall='W_concrete', window='O_lancet', sill=1.0, bay=4.0, pier_w=1.0, blank=['front', 'back'], doors=[['front', 0, 'O_civic_door']], parapet=1.2)],
    roof={'ac': 0}, tints={'W_concrete': '#d8d0bf'}))

# ============================================================== industrial, port and military
def shed(num, typ, alt, about, w, d, h, roof, wall='W_metal_rib', rollups=(), doors=(), clere=True, tint=None, ridge='x', door_w=4.2, door_h=None):
    dh = door_h or round(min(h - 2.6, 5.0), 2)   # (a truck door sized to the shed, under its clerestory)
    ops = [dict(side=s, at=x, kind='garage', w=door_w, h=dh) for s, x in rollups] + [dict(side=s, at=x, kind='door') for s, x in doors]
    if clere:
        ops += row('left', -d / 2 + 1.0, d / 2 - 1.0, max(1, int(d // 6)), kind='small', sill=h - 2.2) + row('right', -d / 2 + 1.0, d / 2 - 1.0, max(1, int(d // 6)), kind='small', sill=h - 2.2)
    add(num, typ, alt, house(about, 'warehouse', [dict(x0=-w / 2, y0=-d / 2, x1=w / 2, y1=d / 2, floor=0.0, plate=h, roof=roof)], ops,
        dict(SHED_IND, wall=wall, small='O_ribbon'), atlas='city', tints={wall: tint} if tint else {}, require=['gutter', 'downspout'] if roof['type'] != 'flat' else ['roof_feature']))

shed(45, 'shipyard_hall', 'a', 'Shipyard fabrication hall: a tall metal-clad shed with two big doors to the yard, clerestory windows.', 60, 30, 16.0, G(4.0, o=0.3), rollups=[('front', -15), ('front', 15)], doors=[('front', 0), ('back', 0)], tint='#7f8f99')
shed(45, 'shipyard_hall', 'b', 'Shipyard plate shop: a long concrete-and-metal hall under a low hip, a row of roll-ups.', 70, 24, 12.0, HIP(3.0, o=0.3), wall='W_concrete', rollups=[('front', x) for x in (-24, -12, 12, 24)], doors=[('front', 0)], tint='#b8b2a6')
shed(46, 'transit_shed', 'a', 'Cargo transit shed: a long low warehouse on the wharf, roll-up doors all along the apron side.', 80, 30, 9.0, G(2.0, o=0.4), rollups=[('front', x) for x in (-30, -18, -6, 6, 18, 30)], doors=[('back', 0)], clere=False, tint='#9aa8a4')
shed(46, 'transit_shed', 'b', 'Cargo transit shed, concrete: flat roof, roll-ups on both long sides.', 70, 28, 8.0, FLAT(0.8), wall='W_concrete', rollups=[('front', x) for x in (-24, -8, 8, 24)] + [('back', x) for x in (-16, 0, 16)], clere=False, tint='#c2bdb2')
add(48, 'naval_barracks', 'a', tower('Navy barracks: a 3-storey stucco slab with punched windows, stair ends, a flat roof.', 'warehouse',
    [dict(x0=-30, y0=-8, x1=30, y1=8, floors=3, floor_h=3.2, facade='punched', wall='W_stucco', window='O_win_dh_white', bay=3.0, pier_w=0.6, doors=[['front', -15, 'O_apt_door'], ['front', 15, 'O_apt_door']])],
    tints={'W_stucco': '#dcd3bf'}))
shed(48, 'naval_hangar', 'b', 'Navy aircraft hangar: a huge door across the front, a low gable of metal, side offices reading as clerestories.', 60, 50, 14.0, G(4.0, o=0.3), rollups=[('front', x) for x in (-20, -10, 0, 10, 20)], doors=[('back', 0)], tint='#8d969b', door_w=9.0, door_h=10.0)
shed(49, 'fish_market', 'a', 'Fish market: a waterfront shed of siding under a metal gable, roll-ups to the dock, a big door to the street.', 30, 16, 7.0, G(2.2, o=0.5), rollups=[('back', -8), ('back', 0), ('back', 8)], doors=[('front', 0)], tint='#c9dbe0')
shed(49, 'fish_market', 'b', 'Cannery-style building: brick, a long low gable, a row of roll-ups and clerestory windows.', 40, 18, 8.0, G(2.4, o=0.3), wall='W_brick', rollups=[('front', x) for x in (-12, 0, 12)], doors=[('back', 0)], tint='#a4644e')
shed(50, 'cold_storage', 'a', 'Cold storage warehouse: a tall blank insulated-panel box, a row of dock doors.', 50, 35, 12.0, FLAT(1.0), wall='W_concrete', rollups=[('front', x) for x in (-18, -9, 0, 9, 18)], clere=False, tint='#e6e6e2')
shed(50, 'cold_storage', 'b', 'Cold storage, older: concrete, a low parapet, three docks and a man door.', 40, 30, 10.0, FLAT(0.8), wall='W_concrete', rollups=[('front', x) for x in (-10, 0, 10)], doors=[('back', 0)], clere=False, tint='#cfcac0')
shed(53, 'data_centre', 'a', 'Data centre: a long windowless box, louvred plant along the roof, two service doors.', 60, 40, 9.0, FLAT(1.5), wall='W_concrete', rollups=[('back', 0)], doors=[('front', -10), ('front', 10)], clere=False, tint='#c9cdd0')
shed(53, 'data_centre', 'b', 'Data centre, dark-panel: board-and-batten-reading walls, a single loading door.', 50, 36, 10.0, FLAT(1.2), wall='W_bb', rollups=[('right', 0)], doors=[('front', 0)], clere=False, tint='#4d565c')
shed(54, 'recycling_shed', 'a', 'Recycling sorting shed: an open-fronted-reading metal shed with three wide roll-ups.', 40, 25, 10.0, G(2.5, o=0.4), rollups=[('front', x) for x in (-12, 0, 12)], doors=[('back', 0)], tint='#8f9a90')
shed(54, 'recycling_shed', 'b', 'Scrap yard office and shed: a low concrete shed with two roll-ups and a hip roof.', 24, 14, 6.0, HIP(1.6, o=0.3), wall='W_concrete', rollups=[('front', -6), ('front', 6)], doors=[('front', 0)], tint='#b2ada3')

# ============================================================== leisure
add(60, 'golf_clubhouse', 'a', house('Golf clubhouse: a long Spanish-style single storey under a hipped tile roof, French doors onto a terrace, a tower.', 'civic',
    [dict(x0=-16, y0=-8, x1=16, y1=8, floor=0.3, plate=4.4, roof=HIP(2.6, o=0.7))],
    row('front', -15, -3, 3) + [dict(side='front', at=0, kind='door', style='O_civic_door', w=1.8, h=2.8)] + row('front', 3, 15, 3) + [dict(side='back', at=x, kind='slider', style='O_patio', w=1.8) for x in (-12, -6, 0, 6, 12)] + row('left', -7, 7, 2) + row('right', -7, 7, 2),
    CITYH, atlas='city', tints={'W_stucco': '#efe0c4'}, chimney=dict(x0=-19.0, y0=-2, x1=-16.05, y1=1, top=9.0, through='side', region='W_stucco', cap='pyramid', cap_h=2.5),
    require=['gutter', 'downspout', 'sill']))
add(60, 'golf_clubhouse', 'b', house('Golf clubhouse, modern: a flat roof, deep window surrounds, a glass pro-shop front.', 'civic',
    [dict(x0=-18, y0=-9, x1=18, y1=9, floor=0.2, plate=4.6, roof=FLAT(0.5))],
    row('front', -17, -3, 4, w=1.6) + [dict(side='front', at=0, kind='door', style='O_door_modern')] + row('front', 3, 17, 4, w=1.6) + row('back', -17, 17, 8, w=1.6) + row('left', -8, 8, 3) + row('right', -8, 8, 3),
    dict(MODERN), atlas='bld', tints={'W_stucco': '#f0ece4'}, require=['sill', 'surround', 'roof_feature']))
add(62, 'lifeguard_hq', 'a', tower('Lifeguard headquarters: two storeys of stucco, a glass observation floor on top, roll-ups for the vehicles.', 'corner_shop',
    [dict(x0=-10, y0=-7, x1=10, y1=7, floors=1, floor_h=4.2, facade='punched', wall='W_stucco', window='O_apt_slider', bay=5.0, pier_w=0.6, doors=[['front', -5, 'O_rollup'], ['front', 5, 'O_rollup'], ['back', 0, 'O_apt_door']], blank=['front']),
     dict(x0=-6, y0=-5, x1=6, y1=5, floors=1, floor_h=3.4, facade='curtain', bay=2.4)],
    roof={'ac': 1}, tints={'W_stucco': '#f2f0ea', 'S_glass': '#5f8ea6'}))
add(62, 'lifeguard_hq', 'b', house('Lifeguard station: a raised single storey on a concrete base, a wrap-round porch with rails, a hip roof.', 'corner_shop',
    [dict(x0=-6, y0=-5, x1=6, y1=5, floor=1.6, plate=4.6, roof=HIP(1.6, o=0.6))],
    row('front', -5.4, -1.0, 2, w=1.6) + [dict(side='front', at=1.5, kind='door', style='O_apt_door')] + row('front', 3.0, 5.4, 1, w=1.6) + row('left', -4.4, 4.4, 3, w=1.6) + row('right', -4.4, 4.4, 3, w=1.6) + row('back', -5.4, 5.4, 3),
    dict(CITYH, wall='W_siding'), atlas='city', tints={'W_siding': '#f0efe9'}, porch=dict(side='front', span=[-5.8, 5.8], depth=2.2, floor=1.6, posts=[-5.6, 0.0001, 5.6], steps_at=[0.6, 2.4]),
    require=['rail', 'gutter', 'downspout']))
add(66, 'parking_garage', 'a', tower('Parking structure: 5 open decks, concrete spandrels, a stair-and-lift tower.', 'warehouse',
    [dict(x0=-30, y0=-20, x1=30, y1=20, floors=5, floor_h=3.0, facade='grid', wall='W_concrete', glass='S_dark', bay=8.0, pier_w=0.8, recess=0.6)],
    crown={'type': 'penthouse', 'h': 3.0}, roof={'ac': 0}, tints={'S_wconcrete': '#cbc6bb'}))
add(66, 'parking_garage', 'b', tower('Parking structure with ground-floor shops: retail along the street, 4 decks above.', 'warehouse',
    [dict(x0=-25, y0=-18, x1=25, y1=18, floors=1, floor_h=4.5, facade='shop', wall='W_concrete', bay=6.25, pier_w=0.8, sign='SG_parking', blank=['left', 'right'], doors=[['back', 0, 'O_rollup']]),
     dict(x0=-25, y0=-18, x1=25, y1=18, floors=4, floor_h=3.0, facade='grid', wall='W_concrete', glass='S_dark', bay=8.3, pier_w=0.8, recess=0.6)],
    roof={'ac': 0}, tints={'S_wconcrete': '#d2cdc2'}))

# ============================================================== the dressing (RESEARCH.md §2: what is on these buildings)
# name -> {tN: keys merged into tier N, roof: merged, dress: merged (houses), style: merged, wall_all: every tier's wall,
#          tints: merged, set: top-level keys}. See ag_dress.py for every key.
SB = {'h': 0.9}; CORN = {'h': 0.5, 'out': 0.35}; RTU = {'ac': 'auto', 'hatch': True, 'vents': 2}
SHED_D = {'hoods': True, 'wallpacks': True, 'ridge_vent': True, 'wainscot': {'h': 1.1, 'region': 'S_accent'}}
DRESS = {
    # -- housing: a cornice and sills on the punched masonry; bump-outs in accent panel on the long flats (5-over-1)
    'sd01_mixed_use_a': {'t0': {'sign_band': SB, 'pilasters': 1}, 't1': {'cornice': CORN, 'belts': True, 'sills': True, 'pilasters': 2}, 'roof': dict(RTU, screen=True)},
    'sd01_mixed_use_b': {'t0': {'sign_band': SB, 'wallpacks': True, 'hoods': True},
                         't1': {'bays': [['front', -12, 4.0, 0.8, 'W_panel'], ['front', 3, 4.0, 0.8, 'W_panel'], ['left', 0, 4.0, 0.8, 'W_panel']], 'sills': True, 'wall': 'W_sand'},
                         'roof': RTU, 'tints': {'W_panel': '#3f6f86', 'W_sand': '#e7d9c4'}},
    'sd02_midrise_condo_a': {'t0': {'cornice': CORN, 'sills': True, 'wall': 'W_sand'}, 'tints': {'W_sand': '#efe6d6'}},
    'sd02_midrise_condo_b': {'t0': {'spandrel': 'W_precast'}, 'tints': {'W_precast': '#cfc9bd'}},
    'sd03_res_tower_a': {'t0': {'glass': 'S_dark', 'spandrel': 'W_precast', 'screens': [['front', -12, 10, 6, 19], ['front', 12, 10, 6, 19]]}, 'tints': {'W_precast': '#d2cdc2', 'W_curtain': '#8fb3c7'}},
    'sd03_res_tower_b': {'t0': {'cornice': CORN, 'wall': 'W_sand'}, 't1': {'wall': 'W_sand'}, 'tints': {'W_sand': '#eadfcd'}},
    'sd08_sro_hotel_a': {'t0': {'sign_band': {'h': 0.8, 'region': 'S_brick'}}, 't1': {'cornice': {'h': 0.7, 'out': 0.45}, 'belts': True, 'sills': True, 'pilasters': 3,
                         'fire_escape': {'side': 'front', 'at': 7.5}, 'ghost': ['left', 0, 13.5]}, 'roof': {'ac': 2, 'tank': True}, 'tints': {'O_ghost': '#a7684f'}},
    'sd08_sro_hotel_b': {'t0': {'sign_band': SB}, 't1': {'cornice': CORN, 'belts': True, 'sills': True, 'wall': 'W_sand'}, 'tints': {'W_sand': '#d9c09a'}},
    'sd09_student_housing_a': {'t0': {'sign_band': SB}, 't1': {'wall': 'W_sand', 'sills': True, 'bays': [['front', -16, 4.5, 0.8, 'W_panel'], ['front', 0, 4.5, 0.8, 'W_panel'], ['front', 16, 4.5, 0.8, 'W_panel'], ['back', -8, 4.5, 0.8, 'W_panel'], ['back', 8, 4.5, 0.8, 'W_panel']]},
                               'roof': RTU, 'tints': {'W_sand': '#e6dccb', 'W_panel': '#c8643c'}},
    'sd09_student_housing_b': {'t0': {'wallpacks': True, 'hoods': True}, 't1': {'wall': 'W_panel', 'cornice': {'h': 0.3, 'out': 0.2}}, 'roof': RTU, 'tints': {'W_panel': '#6d757a'}},
    'sd10_senior_living_b': {'t0': {'wall': 'W_sand', 'sills': True, 'cornice': CORN, 'bays': [['front', -10, 4.0, 0.6, 'W_panel'], ['front', 10, 4.0, 0.6, 'W_panel']], 'portal': {'side': 'front', 'at': 0, 'w': 7, 'h': 4.2, 'd': 4.0, 'region': 'S_accent'}},
                             'roof': RTU, 'tints': {'W_sand': '#e9e1d3', 'W_panel': '#8aa37b', 'S_accent': '#f3efe6'}},
    # -- offices and hotels: precast spandrels, reflective ribbon, entry portals, screened plant
    'sd12_office_tower_a': {'t0': {'spandrel': 'W_precast'}, 'tints': {'W_precast': '#d4cfc4'}},
    'sd13_hotel_tower_a': {'t0': {'sills': True, 'wall': 'W_sand', 'cornice': CORN}, 'tints': {'W_sand': '#efe9df'}},
    'sd13_hotel_tower_b': {'t0': {'wall': 'W_precast'}, 'tints': {'W_precast': '#d8d3c8'}},
    'sd14_office_park_a': {'t0': {'wall': 'W_precast', 'portal': {'side': 'front', 'at': 0, 'w': 8, 'h': 9.5, 'd': 3.5, 'region': 'S_acm'}, 'wallpacks': True, 'downspouts': False},
                           'roof': dict(RTU, screen=True), 'tints': {'W_precast': '#d7d2c8', 'W_ribbon_glass': '#9a8c78'}},
    'sd14_office_park_b': {'t0': {'portal': {'side': 'front', 'at': 0, 'w': 8, 'h': 12, 'd': 3.0, 'region': 'S_wconcrete'}}, 'roof': dict(RTU, screen=True), 'tints': {'W_curtain': '#5c7484'}},
    'sd15_biotech_a': {'t0': {'spandrel': 'W_precast', 'louvres': [['left', 0, 6.0], ['right', 0, 6.0]]}, 'roof': dict(RTU, screen=True), 'tints': {'W_precast': '#e2ddd3'}},
    'sd15_biotech_b': {'t0': {'portal': {'side': 'front', 'at': 0, 'w': 9, 'h': 8.4, 'd': 3.0, 'region': 'S_accent'}}, 'roof': RTU},
    # -- retail: sign bands with channel letters, EIFS cornices, tower elements, canopies; the corner-store vernacular
    'sd17_mall_anchor_a': {'t0': {'wall': 'W_sand', 'cornice': CORN, 'tower_el': {'side': 'front', 'at': 0, 'w': 12, 'd': 6, 'h': 5, 'cap': 'pyramid', 'sign': 'SG_market'},
                           'docks': [['back', -6], ['back', 0], ['back', 6]], 'wallpacks': True, 'bands': [[10.5, 0.4, 'S_accent']]}, 'roof': dict(RTU, skylights=True), 'tints': {'W_sand': '#e1d2b9', 'S_accent': '#b5835a'}},
    'sd17_mall_anchor_b': {'t0': {'cornice': CORN, 'pilasters': 2, 'sign_band': {'z': 7.5, 'h': 1.6}, 'docks': [['back', -6], ['back', 6]], 'wallpacks': True}, 'roof': dict(RTU, skylights=True)},
    'sd18_mini_mall_a': {'t0': {'wall': 'W_sand', 'sign_band': SB, 'tower_el': {'side': 'front', 'at': 15.5, 'w': 5, 'd': 5, 'h': 3.5, 'cap': 'pyramid'}}, 't1': {'wall': 'W_sand', 'cornice': CORN, 'sills': True},
                         'roof': RTU, 'tints': {'W_sand': '#e5d6bd'}},
    'sd18_mini_mall_b': {'t0': {'sign_band': SB, 'pilasters': 1}, 't1': {'wall': 'W_sand', 'cornice': CORN, 'sills': True}, 'roof': RTU, 'tints': {'W_sand': '#eee5d6'}},
    'sd19_drive_thru_a': {'t0': {'wall': 'W_sand', 'sign_band': SB, 'parapet_steps': [['front', 0, 5, 1.4]], 'cornice': {'h': 0.35, 'out': 0.3}, 'wallpacks': True, 'hoods': True}, 'roof': RTU, 'tints': {'W_sand': '#efe2c8'}},
    'sd19_drive_thru_b': {'t0': {'sign_band': SB, 'canopy': {'depth': 1.8, 'z': 3.1}, 'canopy_sides': ['right'], 'wallpacks': True}, 'roof': RTU},
    'sd20_car_dealer_a': {'t0': {'storefront': 'O_store_t', 'portal': {'side': 'front', 'at': 0, 'w': 9, 'h': 8.5, 'd': 2.5, 'region': 'S_acm'}, 'hoods': True, 'wallpacks': True, 'sign_band': {'z': 5.0, 'h': 1.0}},
                          'roof': RTU, 'tints': {'S_acm': '#2b5fa8'}},
    'sd20_car_dealer_b': {'t0': {'storefront': 'O_store_t', 'canopy': {'depth': 3.5, 'z': 3.8}, 'hoods': True, 'wallpacks': True}, 'roof': RTU},
    'sd21_taco_shop_a': {'t0': {'wall': 'W_sand', 'storefront': 'O_store_bars', 'sign_band': SB, 'mural': ['left', 0], 'wallpacks': True}, 'roof': RTU, 'tints': {'W_sand': '#f0c987'}},
    'sd21_taco_shop_b': {'t0': {'storefront': 'O_store_bars', 'mural': ['left', 0], 'hoods': True, 'cornice': {'h': 0.4, 'out': 0.25}}, 'roof': RTU},
    'sd22_liquor_store_a': {'t0': {'wall': 'W_cmu', 'storefront': 'O_store_bars', 'sign_band': SB, 'mural': ['left', 0], 'wallpacks': True}, 'roof': RTU, 'tints': {'W_cmu': '#d8cfbf'}},
    'sd22_liquor_store_b': {'t0': {'storefront': 'O_grille', 'cornice': {'h': 0.45, 'out': 0.3}, 'pilasters': 1, 'wallpacks': True}, 'roof': RTU},
    'sd24_gym_a': {'t0': {'wall': 'W_tiltup', 'bands': [[5.2, 0.5, 'S_accent']], 'parapet_steps': [['front', 0, 10, 1.6]], 'portal': {'side': 'front', 'at': 0, 'w': 8, 'h': 6.0, 'd': 2.5, 'region': 'S_acm'},
                   'wallpacks': True, 'hoods': True}, 'roof': dict(RTU, skylights=True), 'tints': {'W_tiltup': '#d9d4cb', 'S_accent': '#c0392b'}},
    'sd24_gym_b': {'t0': {'sign_band': SB, 'cornice': CORN, 'hoods': True, 'wallpacks': True}, 'roof': dict(RTU, skylights=True)},
    'sd25_cinema_a': {'t0': {'wall': 'W_sand', 'tower_el': {'side': 'front', 'at': -18, 'w': 6, 'd': 6, 'h': 4, 'cap': 'flat', 'sign': 'SG_theatre'}, 'bands': [[9.0, 0.6, 'S_accent'], [11.0, 0.3, 'S_accent']],
                      'cornice': CORN, 'wallpacks': True, 'hoods': True}, 'roof': RTU, 'tints': {'W_sand': '#cdbda3', 'S_accent': '#7b2d26'}},
    'sd25_cinema_b': {'t0': {'sign_band': SB, 'wallpacks': True}, 't1': {'cornice': CORN, 'pilasters': 1}, 'roof': RTU},
    'sd26_nightclub_a': {'t0': {'parapet_steps': [['front', 0, 8, 2.0]], 'wallpacks': True, 'mural': ['left', 0]}, 'roof': RTU},
    'sd26_nightclub_b': {'t0': {'cornice': {'h': 0.8, 'out': 0.5}, 'pilasters': 1, 'sign_band': {'z': 4.0, 'h': 1.2}}, 'roof': RTU},
    'sd27_donut_shop_a': {'t0': {'wall': 'W_sand', 'sign_band': SB, 'parapet_steps': [['front', 0, 4, 1.8]], 'canopy': {'depth': 1.6, 'z': 3.0}}, 'roof': RTU, 'tints': {'W_sand': '#f2d4d6'}},
    'sd27_donut_shop_b': {'t0': {'sign_band': SB, 'cornice': {'h': 0.35, 'out': 0.25}, 'wallpacks': True}, 'roof': RTU},
    'sd28_auto_repair_a': {'t0': {'wall': 'W_cmu', 'hoods': True, 'wallpacks': True, 'sign_band': {'z': 3.6, 'h': 0.9}, 'meter': ['left', 0]}, 'roof': RTU, 'tints': {'W_cmu': '#cfc7b8'}},
    'sd28_auto_repair_b': {'t0': {'wall': 'W_sand', 'hoods': True, 'wallpacks': True, 'meter': ['left', 0]}, 'roof': RTU},
    'sd29_boardwalk_strip_a': {'t0': {'cornice': {'h': 0.3, 'out': 0.2}, 'pilasters': 1}, 'roof': RTU},
    'sd29_boardwalk_strip_b': {'t0': {'cornice': {'h': 0.3, 'out': 0.2}, 'pilasters': 1}, 'roof': RTU},
    # -- civic: covered walkways, entry portals, Mission detailing
    'sd32_transit_centre_a': {'t0': {'canopy': {'depth': 3.0, 'z': 3.6}, 'canopy_sides': ['back'], 'wallpacks': True}, 'roof': RTU},
    'sd32_transit_centre_b': {'t0': {'portal': {'side': 'front', 'at': 0, 'w': 6, 'h': 4.2, 'd': 2.5, 'region': 'S_acm'}}, 't1': {'cornice': {'h': 0.3, 'out': 0.2}}, 'roof': RTU},
    'sd34_church_a': {'dress': {'buttresses': {'sides': ['left', 'right'], 'n': 4, 'between': True}, 'quatrefoil': ['front', 6.6]}},
    'sd34_church_b': {'dress': {'quatrefoil': ['front', 6.8], 'hoods': True}},
    'sd35_high_school_a': {'dress': {'hoods': True, 'wallpacks': True, 'wainscot': {'h': 1.2, 'region': 'S_concrete'}}},
    'sd35_high_school_b': {'t0': {'canopy': {'depth': 3.0, 'z': 3.3}, 'canopy_sides': ['front'], 'wall': 'W_sand', 'wallpacks': True}, 'roof': RTU, 'tints': {'W_sand': '#e2d7c2'}},
    'sd37_community_college_a': {'t0': {'spandrel': 'W_precast', 'stair_tower': {'side': 'left', 'at': 0, 'w': 5, 'd': 5}}, 'roof': dict(RTU, screen=True)},
    'sd37_community_college_b': {'t0': {'cornice': {'h': 0.4, 'out': 0.3}, 'sills': True}, 'roof': RTU},
    'sd38_county_admin_a': {'t0': {'cornice': {'h': 0.9, 'out': 0.6}, 'wall': 'W_sand'}, 'tints': {'W_sand': '#efe4cf'}},
    'sd38_county_admin_b': {'t0': {'wall': 'W_precast'}, 'roof': dict(RTU, screen=True), 'tints': {'W_precast': '#c9c5bb'}},
    'sd39_jail_a': {'t0': {'wall': 'W_precast'}, 'tints': {'W_precast': '#bdb7ad'}},
    'sd39_jail_b': {'t0': {'wall': 'W_cmu', 'hoods': True, 'wallpacks': True, 'bands': [[3.4, 0.25, 'S_accent']]}, 'roof': RTU, 'tints': {'W_cmu': '#c4bfb4', 'S_accent': '#8a8378'}},
    'sd40_dmv_a': {'t0': {'wall': 'W_sand', 'sign_band': SB, 'cornice': CORN, 'wallpacks': True}, 'roof': RTU, 'tints': {'W_sand': '#e1d7c4'}},
    'sd40_dmv_b': {'t0': {'portal': {'side': 'front', 'at': 0, 'w': 6, 'h': 4.0, 'd': 2.5, 'region': 'S_acm'}, 'cornice': {'h': 0.4, 'out': 0.3}}, 'roof': RTU},
    'sd41_clinic_a': {'t0': {'wall': 'W_sand', 'portal': {'side': 'front', 'at': 0, 'w': 8, 'h': 4.2, 'd': 4.5, 'region': 'S_accent'}}, 'roof': dict(RTU, screen=True), 'tints': {'W_sand': '#f2efe8'}},
    'sd41_clinic_b': {'t0': {'wall': 'W_sand', 'sign_band': SB, 'wallpacks': True}, 'roof': RTU, 'tints': {'W_sand': '#e6eef0'}},
    'sd43_treatment_plant_a': {'dress': dict(SHED_D, louvres=[['left', 0, 5.0]]), 'style': {'wall': 'W_precast'}, 'tints': {'W_precast': '#bcb8ae'}},
    'sd43_treatment_plant_b': {'t0': {'wall': 'W_precast', 'louvres': [['left', 0, 5.6], ['right', 0, 5.6]], 'hoods': True, 'wallpacks': True}, 'roof': dict(RTU, screen=True)},
    'sd44_cemetery_a': {'dress': {'buttresses': {'sides': ['left', 'right'], 'n': 3, 'between': True}, 'quatrefoil': ['front', 4.2]}},
    'sd44_cemetery_b': {'t0': {'wall': 'W_precast', 'cornice': {'h': 0.8, 'out': 0.5}, 'pilasters': 1, 'bands': [[0.0, 0.8, 'S_concrete']]}, 'tints': {'W_precast': '#d8d0bf'}},
    # -- industrial, port, military: ribbed panel with wainscot, hoods, ridge vents, docks, hangar doors
    'sd45_shipyard_hall_a': {'dress': SHED_D}, 'sd45_shipyard_hall_b': {'dress': dict(SHED_D, ridge_vent=False), 'style': {'wall': 'W_precast'}},
    'sd46_transit_shed_a': {'dress': SHED_D}, 'sd46_transit_shed_b': {'dress': {'hoods': True, 'wallpacks': True, 'bands': [[6.6, 0.4, 'S_accent']]}, 'style': {'wall': 'W_tiltup'}, 'tints': {'S_accent': '#2e5c8a'}},
    'sd48_naval_barracks_a': {'t0': {'sills': True, 'cornice': {'h': 0.4, 'out': 0.3}, 'wall': 'W_sand', 'wallpacks': True}, 'roof': RTU, 'tints': {'W_sand': '#dcd3bf'}},
    'sd48_naval_hangar_b': {'dress': {'hangar': {'side': 'front', 'h': 11.0, 'leaves': 6}, 'wainscot': {'h': 1.2, 'region': 'S_accent'}, 'wallpacks': True, 'hoods': True}, 'drop_openings': ['front:garage']},
    'sd49_fish_market_a': {'dress': SHED_D}, 'sd49_fish_market_b': {'dress': dict(SHED_D, wainscot=None)},
    'sd50_cold_storage_a': {'dress': {'docks': [['front', x] for x in (-18, -9, 0, 9, 18)], 'rtu': 4, 'wallpacks': True, 'bands': [[11.0, 0.5, 'S_accent']]}, 'style': {'wall': 'W_imp'}, 'drop_openings': ['front:garage'], 'tints': {'S_accent': '#1f6fb2'}},
    'sd50_cold_storage_b': {'dress': {'docks': [['front', x] for x in (-10, 0, 10)], 'rtu': 3, 'wallpacks': True}, 'style': {'wall': 'W_tiltup'}, 'drop_openings': ['front:garage']},
    'sd53_data_centre_a': {'dress': {'louvres': [['left', x, 6.0] for x in (-14, -7, 0, 7, 14)] + [['right', x, 6.0] for x in (-14, -7, 0, 7, 14)], 'rtu': 8, 'wallpacks': True, 'hoods': True, 'bands': [[7.6, 0.4, 'S_accent']]},
                           'style': {'wall': 'W_tiltup'}, 'tints': {'W_tiltup': '#c9cdd0', 'S_accent': '#53606b'}},
    'sd53_data_centre_b': {'dress': {'louvres': [['front', x, 5.0] for x in (-15, -9, 9, 15)], 'rtu': 6, 'wallpacks': True, 'hoods': True}, 'style': {'wall': 'W_panel'}, 'tints': {'W_panel': '#4d565c'}},
    'sd54_recycling_shed_a': {'dress': SHED_D}, 'sd54_recycling_shed_b': {'dress': dict(SHED_D, ridge_vent=False), 'style': {'wall': 'W_cmu'}},
    'sd23_brewery_a': {'dress': {'hoods': True, 'wallpacks': True, 'ridge_vent': True, 'mural': ['left', 0]}},
    'sd23_brewery_b': {'dress': SHED_D, 'style': {'wall': 'W_metal_rib'}, 'tints': {'W_metal_rib': '#9aa7a6'}},
    # -- leisure
    'sd60_golf_clubhouse_b': {'dress': {'rtu': 3}},
    'sd62_lifeguard_hq_a': {'t0': {'wall': 'W_sand', 'hoods': True, 'wallpacks': True}, 'roof': RTU, 'tints': {'W_sand': '#f2f0ea'}},
    'sd66_parking_garage_a': {'t0': {'spandrel': 'W_precast', 'stair_tower': {'side': 'front', 'at': -24, 'w': 5, 'd': 5}, 'screens': [['front', 0, 16, 3.5, 14.0], ['left', 0, 12, 3.5, 14.0]]},
                              'roof': {'ac': 0, 'hatch': False, 'vents': 0}, 'tints': {'W_precast': '#cbc6bb'}},
    'sd66_parking_garage_b': {'t0': {'sign_band': SB}, 't1': {'spandrel': 'W_precast', 'stair_tower': {'side': 'front', 'at': 20, 'w': 5, 'd': 5}, 'screens': [['front', -6, 14, 6.0, 15.5]]},
                              'roof': {'ac': 0, 'hatch': False, 'vents': 0}, 'tints': {'W_precast': '#d2cdc2'}},
}


def dress(spec):
    """merge the dressing into a spec (and drop openings the dressing replaces: docks, hangar doors)"""
    D = DRESS.get(spec['name'])
    if not D: return spec
    for k, v in D.items():
        if k[0] == 't' and k[1:].isdigit():
            spec['tiers'][int(k[1:])].update(v)
        elif k in ('roof', 'dress', 'style', 'tints'):
            spec.setdefault(k, {}).update(v)
        elif k == 'drop_openings':
            for d_ in v:
                side, kind = d_.split(':'); spec['openings'] = [o for o in spec['openings'] if not (o['side'] == side and o['kind'] == kind)]
    for k, v in list(spec.get('dress', {}).items()):
        if v is None: del spec['dress'][k]
    return spec


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith('.json'): os.remove(os.path.join(OUT, f))
    for s in SPECS:
        dress(s)
        json.dump(s, open(os.path.join(OUT, s['name'] + '.json'), 'w'), indent=1)
    json.dump(SKIPPED, open(os.path.join(OUT, 'SKIPPED.json'), 'w'), indent=1)
    print(len(SPECS), 'specs ->', OUT)

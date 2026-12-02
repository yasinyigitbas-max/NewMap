"""assetgen: the NEW kit's colour sheets, painted fresh by the tool (3 Dec 2026, Yasin: "nothing should come here from
that inefficient mess" - no pixel is taken from the old kit's textures, no tint from an old model).
    python tools/assetgen/ag_sheets.py [district] [signs]      (no argument: both)
Writes into assets/coronado_kit/textures_q/newkit/ - the new kit's ONLY texture folder:
    oldquarter_color.png + oldquarter_layout.json   the district sheet, 2048 x 2048, RGBA, ONE material for the district
    signs_a1_color.png   + signs_a1_layout.json     the sign sheet, 1024 x 1024, RGBA, its own material
One colour read a pixel: all relief is painted into the colour. The ALPHA is the night light: 0 = no glow, up to 1 = a
lit window pane or a neon tube (kit_one.gdshader adds glow x alpha at night from the same read).

The district sheet, top to bottom (sizes come from budgets.json: a bay is the 3 m module, a storey 3.3 m):
  F_*   facade storeys: a strip is ONE storey tall and EIGHT bays wide (24 m), every bay painted differently (blinds,
        curtains, lit or dark at night, stains); u wraps, so a whole storey of any front is one quad and a building
        chooses which bays it shows (its u offset). Windows above the ground floor live here, not in geometry.
  P_*   plain walls (party walls that rise above a neighbour, backs): a storey tall, 48 m wide.
  C_*   bands (u wraps): cornices, the sign band, the stall riser, awning canvas, coping, iron.
  G_*   cards for the ground floor, which is geometry: shop windows, door leaves, pier faces, the counter hatch, a lamp.
  S_*   flat swatches.
Each region in the layout json: kind tile | stretch | card | swatch, uv (v from the top), u_period_m, tile_m / h_m, and
for a facade strip the place of its painted windows in a bay (the builder hangs sills and hoods there)."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import ag_budget, ag_fonts
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, 'assets', 'coronado_kit', 'textures_q', 'newkit')


# =================================================================== the district sheet's layout
def district_layout(name='oldquarter'):
    """where every region sits, from the table's module and storey. Pure arithmetic: no painting."""
    S = ag_budget.tex('district_sheet_px'); mod = ag_budget.front('module_m'); st = ag_budget.front('storey_m')
    bay_px = S // 8; ppm = bay_px / mod                    # 8 bays across the sheet: 85.3 texels a metre at 2048
    R = {}; y = 0; G = 4                                    # G: gutter rows above and below every strip
    def strip(key, h_m, kind='stretch', period_bays=8, v_scale=1.0, **meta):
        nonlocal y
        h = int(round(h_m * ppm * v_scale)); y += G
        R[key] = dict(kind=kind, px=[0, y, S, y + h], uv=[0.0, y / S, 1.0, (y + h) / S], u_period_m=period_bays * mod, h_m=h_m, **meta)
        if kind == 'tile': R[key]['tile_m'] = h_m
        y += h + G
    win = dict(cx=mod / 2, w=1.15, z0=0.95, z1=2.70)
    strip('F_brick', st, 'tile', windows=[dict(win, head='flat')], about='red brick, sash windows, stone lintels and sills')
    strip('F_stucco', st, 'tile', windows=[dict(win, w=1.05, z1=2.80, head='arch')], about='cream stucco, arched windows with moulded surrounds')
    strip('F_green', st, 'tile', windows=[dict(win, cx=mod / 2 - 0.62, w=0.85, head='flat'), dict(win, cx=mod / 2 + 0.62, w=0.85, head='flat')], about='sage painted brick, paired windows, cream trim')
    strip('F_ochre', st, 'tile', windows=[dict(win, w=1.30, z0=0.85, z1=2.75, head='flat')], about='ochre render with painted pilaster strips, wide windows, shutters')
    strip('P_brick', st, 'tile', period_bays=16, v_scale=0.5, about='plain common brick: party walls and backs')
    strip('P_stucco', st, 'tile', period_bays=16, v_scale=0.5, about='plain patched render with a few small back windows')
    strip('C_cornice', 0.70, about='the top cornice: brackets, dentils, a shadowed soffit')
    strip('C_string', 0.35, about='a string course / the shopfront cornice')
    strip('C_fascia', 0.60, about='the sign band: a painted board with a frame (the words are on the sign sheet)')
    strip('C_riser', 0.50, about='the stall riser under a shop window: panelled wood')
    strip('C_awning', 0.75, period_bays=4, about='awning canvas: stripes run down the slope')
    strip('C_coping', 0.22, about='stone coping, sills, lintels')
    strip('C_iron', 0.22, about='painted cast iron: columns, brackets, rails')
    # the card rows
    x = 0; y0 = y + G; row_h = 0
    def card(key, w_m, h_m, **meta):
        nonlocal x, y0, row_h
        w, h = int(round(w_m * ppm)), int(round(h_m * ppm))
        if x + w + 2 * G > S: x = 0; y0 += row_h + 2 * G; row_h = 0
        R[key] = dict(kind='card', px=[x + G, y0, x + G + w, y0 + h], uv=[(x + G) / S, y0 / S, (x + G + w) / S, (y0 + h) / S], w_m=w_m, h_m=h_m, **meta)
        x += w + 2 * G; row_h = max(row_h, h)
    for k in 'abc': card('G_shop_' + k, 2.40, 2.00, about='a shop window: display, reflections; lit at night')
    for k in 'abc': card('G_door_' + k, ag_budget.size('door_clear_w_m'), ag_budget.size('door_clear_h_m'), about='a door leaf')
    for k in 'ab': card('G_pier_' + k, 0.50, 2.65, about='a pier face with its base and capital')
    card('G_hatch', 1.60, 1.25, about='a counter hatch: the serving window of a bakery or kiosk')
    for k in 'ab': card('G_gwin_' + k, 1.20, 1.60, about='a ground-floor house window with bars or a box')
    bx0 = x                                                 # (the small cards, with the swatches in a block under them)
    card('G_transom', 1.00, 0.40, about='the glass over a door')
    card('G_lamp', 0.30, 0.50, about='a wall lantern')
    card('G_plate', 0.40, 0.30, about='a blank plate: house number, bell')
    bx1 = x; by = y0 + int(round(0.50 * ppm)) + 2 * G
    card('R_roof', 3.0, 2.2, about='flat roofing: felt and gravel (stretched over a roof: it is not seen from the street)')
    sw = ['S_trim', 'S_dark', 'S_iron', 'S_stone', 'S_wood', 'S_lobby', 'S_soffit', 'S_canvas', 'S_brick', 'S_stucco', 'S_green', 'S_ochre', 'S_metal', 'S_pave', 'S_glass', 'S_red']
    w = 28; sx = bx0
    for k in sw:
        if sx + w + 2 * G > bx1: sx = bx0; by += w + 2 * G
        R[k] = dict(kind='swatch', px=[sx + G, by, sx + G + w, by + w], uv_center=[(sx + G + w / 2) / S, (by + w / 2) / S])
        sx += w + 2 * G; row_h = max(row_h, by + w - y0)
    used = y0 + row_h
    assert used <= S, 'the district sheet is full: %d rows of %d' % (used, S)
    return dict(name=name, image=name + '_color.png', size=[S, S], texels_per_m=ppm, bay_px=bay_px, module_m=mod, storey_m=st, rows_used=used,
                alpha='night light: 0 none .. 1 a lit pane or tube', regions=R)


def write_layout(L):
    os.makedirs(OUT, exist_ok=True)
    json.dump(L, open(os.path.join(OUT, L['name'] + '_layout.json'), 'w'), indent=1)


def flat_sheet(L):
    """a first, flat sheet: every region one colour (step 3: the builder needs places, the painting comes after)"""
    S = L['size'][0]; im = Image.new('RGBA', (S, S), (90, 90, 90, 0)); d = ImageDraw.Draw(im)
    cols = {'F_brick': (150, 80, 62), 'F_stucco': (226, 212, 180), 'F_green': (146, 166, 140), 'F_ochre': (204, 160, 86), 'P_brick': (128, 82, 66), 'P_stucco': (190, 182, 164)}
    for k, r in L['regions'].items():
        c = cols.get(k, (200, 196, 184) if k[0] in 'CS' else (70, 86, 96))
        d.rectangle([r['px'][0], r['px'][1], r['px'][2] - 1, r['px'][3] - 1], fill=c + (0,))
    return im


if __name__ == '__main__':
    L = district_layout(); write_layout(L)
    flat_sheet(L).save(os.path.join(OUT, L['image']))
    print('district sheet %s: %d regions, %d of %d rows used, %.1f texels a metre' % (L['name'], len(L['regions']), L['rows_used'], L['size'][1], L['texels_per_m']))

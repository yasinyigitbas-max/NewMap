"""The map of every walk-in place (29 Nov 2026, Yasin: "give me the map of every walk in location").
Every building of the city (interiors/city_buildings.json, tools/city/rooms/list_city_buildings.gd) drawn as its
footprint (the kit model's contract) in the grid frame (city_grid_layout.json: x = u to the right, z = v down, north
roughly up); the hand-made places (interiors/assignment_chains.json) numbered and coloured by kind; the ones still
being built (PLANNED) as rings.
  python3 -I tools/city/rooms/walkin_map.py  ->  map_dc/coronado/city_kit/review/walkin_map.png
"""
import glob, json, math, os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
CK = os.path.join(ROOT, "map_dc", "coronado", "city_kit")
I = os.path.join(CK, "interiors")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
# (room id, piece, building label, name, what) - the places being built now (Yasin 29 Nov: hotel rooms, the hospital ward and main
# lobby, the hero locations' insides); a planned place leaves this list when assignment_chains.json has it
PLANNED = [
    ("hb_hs_b4", "n_hs_b4_amber", "hotel_bel", "Hotel Bel", "hero hotel: lobby + guest room"),
    ("m5_room", "m_gr_ad3se", "harbor_view_motel", "Motel 5½ room", "a motel guest room"),
    ("hm_hp_main", "n_hp_main", "hospital", "Island Hospital", "main lobby + ward"),
    ("vt_b_ne", "b_ne", "lmk_village_theatre", "Village Theatre", "foyer + auditorium"),
    ("rc_hs_b2", "n_hs_b2_amber", "church", "Red Spire Church", "the nave"),
    ("fl_ferry", "n_ferry_landing", "terminal", "Ferry Landing", "ticket hall"),
    ("mm_ferry", "n_ferry_landing", "museum", "Maritime Museum", "galleries"),
    ("ch_v_ne", "v_ne", "city_hall", "City Hall", "front desk + council"),
    ("ct_cc_b1", "n_cc_b1_court", "courthouse", "Courthouse", "a courtroom"),
    ("fh_un_ne", "n_un_ne", "uni_hall", "Founders Hall", "lecture hall"),
    ("am_un_nw", "n_un_nw", "uni_museum", "Art Museum", "galleries"),
    # (the stadium: the kit model is an open bowl with no door - nothing to walk into; not built)
]
KIND_COL = {"chain": (210, 40, 40), "learning": (30, 100, 200), "service": (30, 140, 70), "hero": (130, 50, 170)}
LEARN = {"school", "library", "community", "driving_school"}
SERV = {"police", "clinic", "pawn", "tattoo", "bar", "hotel", "motel_office", "home"}
ZONES = [("City Centre", "n_cc_"), ("High Street", "n_hs_"), ("Apartments", "n_apt_"), ("Commercial Strip", "m_"),
         ("Gritty Edge", "g_"), ("Industrial", "i_"), ("Hospital", "n_hp_"), ("Waterfront", "n_wf_"), ("University", "n_un_"),
         ("Crown Hill", "n_fw_"), ("Civic Square", "v_"), ("Ferry Landing", "n_ferry"), ("Downtown", "b_"), ("Stadium", "st_")]


def contracts():
    ms = {}
    for f in glob.glob(os.path.join(I, "room_contracts*.json")):
        d = json.load(open(f)); ms.update(d.get("models", d))
    return ms


def main():
    lay = {}
    for i in json.load(open(os.path.join(CK, "city_grid_layout.json")))["instances"]:
        lay.setdefault(i["piece"], i)
    cs = contracts()
    blds = json.load(open(os.path.join(I, "city_buildings.json")))

    def world(piece, x, z, yaw=0.0):
        p = lay.get(piece)
        if p is None:
            return None
        a = math.radians(p["yaw"])
        return (p["pos"][0] + x * math.cos(a) + z * math.sin(a), p["pos"][2] - x * math.sin(a) + z * math.cos(a), p["yaw"] + yaw)

    pts = []
    for b in blds:
        w = world(b["piece"], b["pos"][0], b["pos"][2], b.get("yaw", 0.0))
        if w:
            fw = (cs.get(b["kit"], {}).get("footprint_wd") or [10, 10])
            pts.append((w, fw, b))
    U0, U1, V0, V1 = -1080, 1160, -1800, 420
    S = 1.0
    PAD_R = 760
    W = int((U1 - U0) * S); H = int((V1 - V0) * S)
    im = Image.new("RGB", (W + PAD_R, H), (236, 233, 224)); d = ImageDraw.Draw(im)
    px = lambda u, v: ((u - U0) * S, (v - V0) * S)
    for (u, v, yaw), fw, b in pts:
        a = math.radians(yaw); hw, hd = fw[0] / 2, fw[1] / 2
        cor = [(-hw, -hd), (hw, -hd), (hw, hd), (-hw, hd)]
        poly = [px(u + x * math.cos(a) + z * math.sin(a), v - x * math.sin(a) + z * math.cos(a)) for x, z in cor]
        d.polygon(poly, fill=(178, 172, 160), outline=(150, 144, 132))
    # zones
    fz = ImageFont.truetype(FONT, 30)
    for nm, pre in ZONES:
        zs = [(u, v) for (u, v, _), _, b in pts if b["piece"].startswith(pre)]
        if len(zs) < 3:
            continue
        cu = sum(z[0] for z in zs) / len(zs); cv = sum(z[1] for z in zs) / len(zs)
        x, y = px(cu, cv)
        d.text((x, y - 60), nm.upper(), font=fz, fill=(95, 90, 80), anchor="mm", stroke_width=4, stroke_fill=(236, 233, 224))
    # places
    rooms = json.load(open(os.path.join(I, "assignment_chains.json")))["rooms"]
    have = {(r["piece"], r.get("label")) for r in rooms}
    marks = []
    for r in rooms:
        w = (r["pos"][0], r["pos"][2], r.get("yaw", 0.0))      # (an assignment's pos is already in the city's frame)
        k = r.get("kind", "")
        cat = "hero" if r.get("hero") else "learning" if k in LEARN else "service" if k in SERV else "chain"
        old = r.get("why", "")
        marks.append((w, r["name"], cat, False, r["id"]))
    have_ids = {r["id"] for r in rooms}
    for rid0, piece, label, name, what in PLANNED:
        if rid0 in have_ids:
            continue
        bb = [b for b in blds if b["piece"] == piece and b["label"] == label]
        if not bb:
            continue
        w = world(piece, bb[0]["pos"][0], bb[0]["pos"][2])
        marks.append((w, name + " (" + what + ")", "hero", True, ""))
    marks.sort(key=lambda m: (m[0][1], m[0][0]))
    fn = ImageFont.truetype(FONT, 15); fl = ImageFont.truetype(FONT_R, 17); fh = ImageFont.truetype(FONT, 26)
    # spread markers that sit on top of each other
    placed = []
    for n, ((u, v, _), name, cat, planned, rid) in enumerate(marks, 1):
        x, y = px(u, v)
        for (qx, qy) in placed:
            if abs(qx - x) < 22 and abs(qy - y) < 22:
                x += 24
        placed.append((x, y))
        col = KIND_COL[cat]
        if planned:
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 255, 255), outline=col, width=4)
            d.text((x, y), str(n), font=fn, fill=col, anchor="mm")
        else:
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=col, outline=(255, 255, 255), width=2)
            d.text((x, y), str(n), font=fn, fill=(255, 255, 255), anchor="mm")
    # the legend
    x0 = W + 20; y = 20
    d.text((x0, y), "WALK-IN PLACES", font=fh, fill=(30, 30, 30)); y += 40
    for cat, t in (("chain", "chain stores"), ("learning", "learning places"), ("service", "services, bars, hotel"), ("hero", "hero places, hospital, hotel rooms")):
        d.ellipse([x0, y, x0 + 18, y + 18], fill=KIND_COL[cat]); d.text((x0 + 26, y - 1), t, font=fl, fill=(30, 30, 30)); y += 24
    d.ellipse([x0, y, x0 + 18, y + 18], fill=(255, 255, 255), outline=KIND_COL["hero"], width=3); d.text((x0 + 26, y - 1), "ring: being built now", font=fl, fill=(30, 30, 30)); y += 34
    for n, ((u, v, _), name, cat, planned, rid) in enumerate(marks, 1):
        d.text((x0, y), "%2d  %s" % (n, name), font=fl, fill=KIND_COL[cat] if not planned else (90, 60, 120)); y += 21
    d.text((x0, H - 60), "%d built, %d being built" % (sum(1 for m in marks if not m[3]), sum(1 for m in marks if m[3])), font=fh, fill=(30, 30, 30))
    d.text((x0, H - 28), "north is up (grid frame: u right, v down)", font=fl, fill=(90, 90, 90))
    out = os.path.join(CK, "review", "walkin_map.png")
    im.save(out)
    print("MAP", out, im.size, len(marks), "places")


if __name__ == "__main__":
    main()

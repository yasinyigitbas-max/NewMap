"""The closed shops' extras: which fake room, which sign (29 Nov 2026, Yasin: "I want these cheap extras too when the time
comes to roll out to the city"; "go for all other than the bake and build").
Every shop of the assignments that is not one of the kept places (assignment_chains.json) closes at the roll-out; its
windows get a fake room in depth (interiors/fake_rooms, the set by the shop's kind), and some get a sign: FOR LEASE /
FOR RENT on an empty room, OPENING SOON, or SORRY WE'RE CLOSED on the door. Civic places (churches, halls, lobbies,
lecture rooms) keep the kit's painted windows. The choice is by the room's id (the same every run).
  python3 -I tools/city/rooms/closed_plan.py  ->  map_dc/coronado/city_kit/interiors/closed_extras.json
Read by interiors/rooms/closed_extras.gd (the bake's step, later: not wired in yet).
"""
import glob, hashlib, json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
I = os.path.join(ROOT, "map_dc", "coronado", "city_kit", "interiors")
SETS = {
    "cafe": "cafe restaurant fast_food bar bakery ice_cream coffee panaderia taproom canteen fish_counter diner",
    "clothes": "clothes shoes souvenir jewelry thrift dive sport uniform botanica boutique",
    "office": "office bank law clinic realty sales_office bail tax permits broker freight_office dentist physio cash rental "
              "wash_office car_sales print",
    "shop": "corner_shop books store cleaners keys laundromat dry_cleaner laundry discount liquor phones pharmacy parts tyres "
            "tyre parts_counter recycling florist nails salon bait workshop boatworks bikes grocery",
}
KIND_SET = {k: s for s, ks in SETS.items() for k in ks.split()}


def h(s, salt):
    return int(hashlib.md5((salt + s).encode()).hexdigest()[:8], 16)


def main():
    kept = json.load(open(os.path.join(I, "assignment_chains.json")))["rooms"]
    used = {(round(r["pos"][0]), round(r["pos"][2])) for r in kept}
    rooms, seen, skipped = {}, set(), {}
    for f in sorted(glob.glob(os.path.join(I, "assignment_*.json"))):
        if "chains" in f:
            continue
        d = json.load(open(f))
        rs = d.get("rooms") if isinstance(d, dict) else d
        if not isinstance(rs, list):
            continue
        for r in rs:
            if not isinstance(r, dict) or "model" not in r or "pos" not in r:
                continue
            key = (round(r["pos"][0]), round(r["pos"][2]), r.get("door_along"))
            if key in seen or key[:2] in used:
                continue
            seen.add(key)
            st = KIND_SET.get(r.get("kind", ""))
            if st is None:
                skipped[r.get("kind", "?")] = skipped.get(r.get("kind", "?"), 0) + 1
                continue
            n = h(r["id"], "closed") % 100
            sign = ""
            if n < 12:
                st, sign = "empty", ("for_lease" if h(r["id"], "sign") % 3 else "for_rent")      # (the realtor's poster mostly)
            elif n < 17:
                st, sign = "empty", "opening_soon"
            elif n < 30:
                sign = "closed"
            rooms[r["id"]] = {"piece": r["piece"], "label": r.get("label", ""), "model": r["model"], "pos": r["pos"], "yaw": r.get("yaw", 0.0),
                              "door_along": r.get("door_along"), "bay": r.get("bay"), "name": r.get("name", ""), "kind": r.get("kind", ""),
                              "set": st, "sign": sign, "dim": round(0.7 + 0.3 * (h(r["id"], "dim") % 100) / 100.0, 2),
                              "shift": round(((h(r["id"], "shift") % 100) / 100.0 - 0.5), 2)}
    out = {"_doc": "The closed shops' extras (29 Nov, tools/city/rooms/closed_plan.py): per closed shop the fake room set seen in "
                   "its windows (interiors/fake_rooms) and its sign (brands/closed). Read by interiors/rooms/closed_extras.gd.",
           "rooms": rooms}
    json.dump(out, open(os.path.join(I, "closed_extras.json"), "w"), indent=1, ensure_ascii=False)
    cnt = {}
    for v in rooms.values():
        cnt[v["set"] + ("+" + v["sign"] if v["sign"] else "")] = cnt.get(v["set"] + ("+" + v["sign"] if v["sign"] else ""), 0) + 1
    print("CLOSED", len(rooms), "shops:", dict(sorted(cnt.items())), "| civic, painted windows kept:", sum(skipped.values()), skipped)


if __name__ == "__main__":
    main()

"""Where and when each new NPC body may be seen: characters/meshy_far/npc_roles.json.

Yasin, 29 Nov: "Hookers should appear only at specific times, npcs should belong to some zones"; "worn people are on
the beach instead of people in bikini or tourists". CityCrowd::cast_of gives every walker ONE body, the first time he
is seen, from the bodies of his sex whose role fits where he is (the street's zone, or the place he is going to: the
beach, a park, a beggar's spot, a night corner; police and medics; sailors) and the hour. His far figure and his near
body are that same body.

The roles are read from the cast list the bodies were made from (assets/people/meshy/cast.json, by role name); a role
this table does not know stops the tool. Contexts:
  quiet, ordinary, busy, promenade, main   the pavement's zone (ped_crowd.h Seg::zone 0-4)
  beach, park                              going to or at such a place (beach: nothing else is cast there)
  beggar, night_corner                     the residents of those places (only these roles are cast there)
  police, medical, navy                    actors in uniform; a party of sailors
Hours: from, to (to < from: past midnight).
    python -I tools/city/traffic/make_npc_roles.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CAST = os.path.join(ROOT, 'assets', 'people', 'meshy', 'cast.json')
SEX = os.path.join(ROOT, 'characters', 'meshy_far', 'npc_female.json')
OUT = os.path.join(ROOT, 'characters', 'meshy_far', 'npc_roles.json')

STREET = ['quiet', 'ordinary', 'busy', 'promenade', 'main']
# role: (where, from, to)
ROLES = {
    'young_black_man': (STREET + ['park'], 0, 24),
    'black_woman_office': (['busy', 'main', 'ordinary'], 7, 20),
    'police_officer_man': (['police'], 0, 24),
    'police_officer_woman': (['police'], 0, 24),
    'shop_clerk_woman': (['busy', 'ordinary'], 7, 22),
    'shop_clerk_man': (['busy', 'ordinary'], 7, 22),
    'beach_goer_man': (['beach', 'promenade'], 8, 20),
    'beach_goer_woman': (['beach', 'promenade'], 8, 20),
    'elderly_man': (['quiet', 'ordinary', 'park', 'promenade'], 7, 20),
    'elderly_woman': (['quiet', 'ordinary', 'park', 'promenade', 'busy'], 7, 20),
    'construction_worker': (['main', 'ordinary', 'quiet'], 6, 18),
    'businessman': (['busy', 'main'], 7, 21),
    'elderly_woman_slim': (['quiet', 'ordinary', 'park', 'promenade'], 7, 20),
    'street_sex_worker': (['night_corner'], 0, 24),
    'femme_fatale': (['busy', 'promenade', 'night_corner'], 18, 4),
    'beggar': (['beggar'], 0, 24),
    'hobo': (['beggar'], 0, 24),
    'graffiti_artist': (['ordinary', 'main', 'busy', 'quiet'], 0, 24),
    'street_musician': (['busy', 'promenade'], 10, 23),
    'mime': (['promenade', 'busy'], 10, 19),
    'street_painter': (['promenade', 'park', 'busy'], 9, 19),
    'street_dancer': (['promenade', 'busy'], 11, 23),
    'skater': (['promenade', 'ordinary', 'park', 'quiet'], 8, 22),
    'jogger_woman': (['promenade', 'beach', 'park', 'quiet'], 6, 21),
    'bodybuilder': (['beach', 'promenade', 'busy'], 8, 21),
    'nurse': (['medical', 'ordinary', 'busy', 'quiet', 'park'], 0, 24),
    'paramedic': (['medical'], 0, 24),
    'firefighter': ([], 0, 24),            # (no fire service in the game yet: never cast)
    'taxi_driver': (['busy', 'main'], 0, 24),
    'courier': (['busy', 'main'], 7, 21),
    'cook': (['busy'], 8, 23),
    'waitress': (['busy', 'promenade'], 8, 24),
    'bartender': (['busy'], 16, 3),
    'mechanic': (['main', 'ordinary'], 7, 19),
    'street_sweeper': (['busy', 'main', 'promenade'], 5, 14),
    'security_guard': (['busy', 'main'], 0, 24),
    'gang_member_man': (['ordinary', 'main'], 0, 24),
    'gang_member_woman': (['ordinary', 'main'], 0, 24),
    'dealer': (['ordinary', 'main'], 18, 5),
    'biker': (['main', 'ordinary', 'busy', 'quiet'], 0, 24),
    'punk': (['busy', 'ordinary', 'quiet', 'promenade', 'park'], 0, 24),
    'hipster': (['busy', 'ordinary', 'promenade', 'park'], 0, 24),
    'tourist': (['promenade', 'beach', 'busy', 'park'], 8, 21),
    'student_hijab': (['ordinary', 'busy', 'quiet', 'park'], 7, 22),
    'businesswoman': (['busy', 'main'], 7, 21),
    'lifeguard': (['beach'], 9, 18),
    'navy_sailor': (['navy', 'promenade', 'busy'], 0, 24),
}
# (30 Nov) the rounds' bodies (Crowd::JOBS, native/src/ped_goals.cpp; CityCrowd::job_ctx): a round casts only these roles
JOBTAGS = {
    'street_sweeper': ['job_sweeper'], 'courier': ['job_courier'], 'lifeguard': ['job_lifeguard'], 'mechanic': ['job_mechanic'],
    'construction_worker': ['job_worker'], 'shop_clerk_woman': ['job_vendor'], 'shop_clerk_man': ['job_vendor'],
    'security_guard': ['job_guard'], 'tourist': ['job_tourist'], 'street_dancer': ['job_dancer'], 'mime': ['job_mime'],
    'student_hijab': ['job_student'], 'skater': ['job_student'], 'hipster': ['job_student'],
    'businessman': ['job_office'], 'businesswoman': ['job_office'], 'black_woman_office': ['job_office'],
    'elderly_man': ['job_elderly'], 'elderly_woman': ['job_elderly', 'job_parent'], 'elderly_woman_slim': ['job_elderly'],
    # (30 Nov night, Yasin: "match the correct routines with the correct looks") the rounds that took anybody of the street
    'hobo': ['job_hobo'], 'beggar': ['job_beggar'],
    'cook': ['job_staff'], 'waitress': ['job_staff'], 'bartender': ['job_staff'],
    'young_black_man': ['job_parent'],
    'biker': ['job_rough'], 'gang_member_man': ['job_rough'],
}
# (roles in two lists: their tags added up)
JOBTAGS['shop_clerk_woman'] = JOBTAGS['shop_clerk_woman'] + ['job_staff']
JOBTAGS['shop_clerk_man'] = JOBTAGS['shop_clerk_man'] + ['job_staff']
JOBTAGS['black_woman_office'] = JOBTAGS['black_woman_office'] + ['job_parent']
JOBTAGS['hipster'] = JOBTAGS['hipster'] + ['job_parent']
for _r, _t in JOBTAGS.items():
    _w, _h0, _h1 = ROLES[_r]
    ROLES[_r] = (_w + _t, _h0, _h1)   # (its hours as before; out of them the cast takes it anyway for its round: CityCrowd::cast_of's second pass)
KNOWN = set(STREET + ['beach', 'park', 'beggar', 'night_corner', 'police', 'medical', 'navy'] + [t for v in JOBTAGS.values() for t in v])


def main():
    cast = json.load(open(CAST, encoding='utf-8'))
    sex = json.load(open(SEX, encoding='utf-8'))
    out, bad = {}, []
    for c in cast:
        nid, role = str(c[0]), str(c[2])
        if role not in ROLES: bad.append('%s: role %s is not in this table' % (nid, role)); continue
        where, h0, h1 = ROLES[role]
        for w in where:
            if w not in KNOWN: bad.append('%s: unknown context %s' % (role, w))
        if nid not in sex: bad.append('%s: not in npc_female.json (run make_npc_gender.py)' % nid); continue
        out[nid] = {'role': role, 'female': bool(sex[nid]), 'where': where, 'from': h0, 'to': h1}
    if bad:
        print('NPC_ROLES STOP:\n  ' + '\n  '.join(bad))
        sys.exit(1)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(sorted(out.items())), f, indent=1)
        f.write('\n')
    print('NPC_ROLES %d bodies -> %s' % (len(out), os.path.relpath(OUT, ROOT)))


if __name__ == '__main__':
    main()

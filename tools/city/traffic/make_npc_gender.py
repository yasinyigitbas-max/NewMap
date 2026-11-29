"""Which of the new NPC bodies (traversal/npc/npc_NN.scn) is a woman: characters/meshy_far/npc_female.json.

The game gives a walker a near body of his own sex, so his voice (CityTalk, audio/npc/<f|m>) and his far figure match
the body he is drawn with (Yasin, 29 Nov: "match npc sounds with genders"). Read from the cast list the bodies were made
from (assets/people/meshy/cast.json), by the same rule as make_people_new.gd: the description's first sentence says
"woman", "girl", "lady" or "she". The cast's role name ("..._woman", "..._man") must agree, or the tool stops.
    python -I tools/city/traffic/make_npc_gender.py
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CAST = os.path.join(ROOT, 'assets', 'people', 'meshy', 'cast.json')
OUT = os.path.join(ROOT, 'characters', 'meshy_far', 'npc_female.json')


def main():
    cast = json.load(open(CAST, encoding='utf-8'))
    out, bad = {}, []
    for c in cast:
        first = str(c[3]).lower().split('.')[0] + ' '
        fem = any(w in first for w in (' woman', ' girl', ' lady', ' she '))
        role = str(c[2]).lower()
        role_fem = role.endswith('woman') or 'girl' in role or 'lady' in role or role.endswith('_wife')
        role_man = role.endswith('_man') or role == 'man' or 'boy' in role or role.endswith('guy')
        if (role_fem and not fem) or (role_man and fem): bad.append('%s (%s): the description says %s' % (c[0], c[2], 'a woman' if fem else 'a man'))
        out[str(c[0])] = fem
    if bad:
        print('NPC_GENDER STOP: the role and the description disagree:\n  ' + '\n  '.join(bad))
        sys.exit(1)
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        json.dump(dict(sorted(out.items())), f, indent=1)
        f.write('\n')
    print('NPC_GENDER %d bodies: %d women, %d men -> %s' % (len(out), sum(out.values()), len(out) - sum(out.values()), os.path.relpath(OUT, ROOT)))


if __name__ == '__main__':
    main()

"""assetgen budgets: reads budgets.json, THE one table (Yasin, 2 Dec 2026: "make sure they keep our budgets in mind";
every number is a starting number a phone test may change). Nothing else in the new kit's code holds a budget or a size:
change the table, run the tool again, and every model is re-made and re-checked against the new numbers."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
_T = None


def table(path=None):
    global _T
    if _T is None or path:
        _T = json.load(open(path or os.environ.get('AG_BUDGETS') or os.path.join(HERE, 'budgets.json')))
    return _T


def asset(cls): return table()['assets'][cls]
def size(k): return table()['sizes'][k]
def front(k): return table()['street_front'][k]
def tex(k): return table()['textures'][k]
def damaged(k): return table()['damaged_forms'][k]


def front_class(front_m, corner=False):
    """the class a street front falls in: usual up to a 12 m front; a corner or a longer front is 'large'"""
    return 'building_large' if corner or front_m > asset('building_usual')['front_m_max'] + 1e-6 else 'building_usual'


def front_budget(front_m, corner=False, cls=None):
    """(triangles, collision boxes, class) for a street front of front_m metres of street face"""
    cls = cls or front_class(front_m, corner); a = asset(cls)
    return min(a['tris'], int(round(front('tris_per_metre') * front_m))), a['collision'], cls


def band(h):
    """the move for a top h metres above where the player stands"""
    for b in table()['heights']['bands']:
        if b['min'] <= h < b['max'] or (b['max'] >= 1000 and h >= b['min']): return b['move']
    return 'not climbable'


def height_ok(h):
    """is h a height the kit may use for a top a player can stand on or grab? -> (ok, the name of its place)"""
    H = table()['heights']; tol = H['tolerance_m']
    if h >= H['not_climbable_from'] - tol: return True, 'not climbable'
    for a in H['allowed']:
        if a['min'] - tol <= h <= a['max'] + tol: return True, a['name']
    return False, None

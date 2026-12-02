"""assetgen regression check: do the 105 models of commit e8f51772b still build to the same numbers?
    python tools/assetgen/ag_regress.py [--out <dir>] [--write]
Builds every spec listed in regress/baseline_e8f51772b.json and compares each new report.json with the baseline: triangles,
vertices, triangles by part, collision boxes, what was dropped to fit, and every check's result and text.
--write makes the baseline from this run (only ever done once, with the unchanged tool of e8f51772b).
What it cannot see: the look, and anything a report does not hold (uv, colour, normals: ag_compare.py does those)."""
import json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
BASE = os.path.join(HERE, 'regress', 'baseline_e8f51772b.json')
KEYS = ('tris', 'verts', 'by_part', 'col_boxes', 'dropped', 'checks')


def brief(rep):
    r = json.loads(json.dumps({k: rep.get(k) for k in KEYS}))
    r['checks'] = [[c['check'], c['ok'], c['msg']] for c in rep['checks']]
    return r


def main(argv):
    import ag_run
    out = argv[argv.index('--out') + 1] if '--out' in argv else tempfile.mkdtemp(prefix='ag_regress_')
    if '--write' in argv:
        base = {'_about': 'assetgen at commit e8f51772b, run unchanged; see regress/README.md', 'models': {}}
        specs = sorted(os.path.join(HERE, 'specs', f) for f in os.listdir(os.path.join(HERE, 'specs')) if f.endswith('.json'))
        specs += sorted(os.path.join(HERE, 'specs', 'sd', f) for f in os.listdir(os.path.join(HERE, 'specs', 'sd')) if f.endswith('.json') and f != 'SKIPPED.json')
    else:
        base = json.load(open(BASE)); specs = [os.path.join(HERE, m['spec']) for m in base['models'].values()]
    bad = 0
    for s in specs:
        sub = 'assetgen_sd' if os.path.basename(os.path.dirname(s)) == 'sd' else 'assetgen'
        ag_run.run(s, os.path.join(out, sub), quiet=True) if 'quiet' in ag_run.run.__code__.co_varnames else ag_run.run(s, os.path.join(out, sub))
        name = json.load(open(s))['name']; rep = brief(json.load(open(os.path.join(out, sub, name, 'report.json'))))
        key = sub + '/' + name
        if '--write' in argv:
            base['models'][key] = dict(rep, spec=os.path.relpath(s, HERE).replace(os.sep, '/')); continue
        old = base['models'][key]
        for k in KEYS:
            if old[k] != rep[k]:
                bad += 1; print('DIFF %-40s %-9s was %s now %s' % (key, k, str(old[k])[:60], str(rep[k])[:60]))
    if '--write' in argv:
        json.dump(base, open(BASE, 'w'), indent=0, sort_keys=True); print('baseline written:', len(base['models']), 'models'); return 0
    n = len(specs); tris = sum(m['tris'] for m in base['models'].values())
    print('REGRESS %d models, %d triangles in the baseline, %d differences: %s' % (n, tris, bad, 'PASS' if not bad else 'FAIL'))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

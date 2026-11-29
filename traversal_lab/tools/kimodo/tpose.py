# Make Kimodo's target character from one of his own Mixamo files: every rotation (keys and Lcl Rotation) set to zero,
# so the file stands in his T-pose (the lesson of 27 Nov: Kimodo takes the rest pose from the file it is given; a
# take as it was gave every result its arms spread). The hips' position keys are held at their first value.
# usage: python3 -I tpose.py <his clip.fbx> <out.fbx>
import sys
sys.path.insert(0, '.')
import fbxrw


def main(src, dst):
    d = fbxrw.read(src)
    obj = [n for n in d['top'] if n[0] == b'Objects'][0]
    con = [n for n in d['top'] if n[0] == b'Connections'][0]
    kind = {}      # curve node id -> b'R' / b'T' / b'S'
    for k in obj[2]:
        if k[0] == b'AnimationCurveNode':
            kind[k[1][0][1]] = k[1][1][1][:1]
    parent = {}
    for c in con[2]:
        p = c[1]
        if len(p) >= 3:
            parent[p[1][1]] = p[2][1]
    n_r = n_t = n_m = 0
    for k in obj[2]:
        if k[0] == b'AnimationCurve':
            cn = kind.get(parent.get(k[1][0][1]))
            for f in k[2]:
                if f[0] == b'KeyValueFloat':
                    t, v = f[1][0]
                    if cn == b'R':
                        f[1][0] = (t, [0.0] * len(v)); n_r += 1
                    elif cn == b'T':
                        f[1][0] = (t, [v[0]] * len(v)); n_t += 1
        elif k[0] == b'Model':
            for p70 in k[2]:
                if p70[0] != b'Properties70':
                    continue
                for p in p70[2]:
                    if p[1] and p[1][0][1] == b'Lcl Rotation':
                        p[1][4:7] = [('D', 0.0), ('D', 0.0), ('D', 0.0)]; n_m += 1
    fbxrw.write(d, dst)
    print('rotation curves zeroed %d, position curves held %d, models %d' % (n_r, n_t, n_m))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

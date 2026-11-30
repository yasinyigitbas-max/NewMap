# The premade female hero on Meshy, made to the player's (player_v4's) standard, not the NPC one.
# Yasin, 30 Nov: "make a female model up to the standards of the male. make her [brunette] with tattoos, voluptuous
# but thin, hourglass figure. it is imperative that player animations play just as good on her as on the male".
# No key is in this file: the cloud proxy puts it on requests to api.meshy.ai.
# usage:
#   python3 -I tools/traversal/make_hero.py concept <try-name>      (6 credits: one redraw of his concept as her)
#   python3 -I tools/traversal/make_hero.py body <try-name>         (30 credits: image to 3D at his triangle count)
#   python3 -I tools/traversal/make_hero.py rig                     (5 credits: Meshy rig on the mixamo skeleton)
import sys, json, base64, time, os, subprocess
REPO = '/home/user/NewMap'
NAME = 'player_f1'
HEIGHT = 1.69                      # mine, from the brief: "about 1.68 to 1.70 m"
POLY = 15500                       # his standard: player_v4 is 15,587 triangles (an NPC is 5,000)
out = f'{REPO}/assets/people/meshy/{NAME}'
os.makedirs(out, exist_ok=True)
API = 'https://api.meshy.ai/openapi/v1/'
WHO = ("The new person is a WOMAN, about 1.69 m tall, a game hero, athletic and slim with a natural hourglass figure: "
  "a clearly narrow waist, a full bust and curvy hips, slim arms and slim legs, tasteful and not sexualised. "
  "Dark brown brunette hair tied back tightly in a high bun, so no hair falls on the neck, the shoulders or the arms. "
  "A calm confident face, no make-up beyond natural. "
  "Tattoos like his: a full sleeve of dark ink tattoos on each forearm and upper arm, and a small tattoo on the right collarbone. "
  "Her clothes are her own, NOT his (Yasin, 30 Nov: \"dont order the same clothes\"): a fitted olive-green ribbed tank top with wide straps, "
  "tucked into high-waisted slim faded blue jeans with a thin dark brown belt, and flat thin-soled white low-top canvas trainers. "
  "Nothing loose or hanging: no jacket, no scarf, no bag.")
def call(path, body=None):
    cmd = ['curl', '-s', '-m', '180', '-H', 'Authorization: Bearer dummy']
    if body is not None:
        rq = f'{out}/_req_{os.getpid()}.json'
        open(rq, 'w').write(json.dumps(body))
        cmd += ['-H', 'Content-Type: application/json', '-d', f'@{rq}']
    r = subprocess.run(cmd + [API + path], capture_output=True, text=True).stdout
    if body is not None: os.remove(rq)
    return json.loads(r)
def wait(path, tid):
    while True:
        time.sleep(8)
        try:
            d = call(f'{path}/{tid}')
        except Exception:
            continue
        if d.get('status') in ('SUCCEEDED', 'FAILED', 'CANCELED'):
            print(NAME, path, d['status'], d.get('task_error'), d.get('consumed_credits'), flush=True)
            if d['status'] != 'SUCCEEDED': sys.exit(1)
            return d
def get(url, to):
    subprocess.run(['curl', '-s', '-m', '300', '-o', to, url], check=True)
def tasks():
    p = f'{out}/tasks.json'
    return json.load(open(p)) if os.path.exists(p) else {}
def save(t):
    json.dump(t, open(f'{out}/tasks.json', 'w'), indent=1)
step = sys.argv[1]
if step == 'concept':
    tryname = sys.argv[2]
    img = base64.b64encode(open(f'{REPO}/assets/people/meshy/player_v4/concept.png', 'rb').read()).decode()
    prompt = ("Redraw this picture as a full-body character reference of a DIFFERENT person, front view, on the same plain grey background. "
      "Keep exactly the same pose, the same framing and the same lighting, the head at the same place at the top of the frame and the feet at the same place at the bottom. "
      + WHO +
      " The person stands upright in a T-pose, the arms raised higher than in the picture: fully horizontal at shoulder height, so that both arms form one straight horizontal line from hand to hand, with a wide clear gap of background visible between each arm and the body and under each armpit, palms down, fingers apart, feet shoulder-width apart, legs straight and apart so that the legs do not touch, whole body from head to feet in frame.")
    t = call('image-to-image', {"ai_model": "nano-banana-2", "prompt": prompt, "reference_image_urls": ["data:image/png;base64," + img]})['result']
    d = wait('image-to-image', t)
    get(d['image_urls'][0], f'{out}/concept_{tryname}.png')
    print('concept', tryname, t, flush=True)
    open(f'{out}/concept_{tryname}.task', 'w').write(json.dumps({k: d.get(k) for k in ['id', 'type', 'status', 'created_at', 'consumed_credits', 'ai_model', 'prompt']}))
elif step == 'reclothe':
    # her clothes changed on a concept that already has the arms straight out (3 of 7 redraws of HIS picture came
    # back with the arms held low: tries_arms_low/); the reference is that concept, the rest of her is kept
    tryname, base = sys.argv[2], sys.argv[3]
    img = base64.b64encode(open(f'{out}/{base}', 'rb').read()).decode()
    prompt = ("Edit this picture: change ONLY the clothes. Keep exactly the same woman, the same face, the same dark brown hair in a high bun, "
      "the same tattoo sleeves on both arms and the small tattoo on the collarbone, the same body and figure, the same T-pose with the arms straight out "
      "horizontal at shoulder height and a clear gap of background under each arm, the same legs apart with a clear gap between them, "
      "the same framing, lighting and plain grey background. "
      "New clothes, her own: a fitted olive-green ribbed tank top with wide straps, tucked into high-waisted slim faded blue jeans with a thin dark brown belt, "
      "and flat thin-soled white low-top canvas trainers. Nothing loose or hanging: no jacket, no scarf, no bag.")
    t = call('image-to-image', {"ai_model": "nano-banana-2", "prompt": prompt, "reference_image_urls": ["data:image/png;base64," + img]})['result']
    d = wait('image-to-image', t)
    get(d['image_urls'][0], f'{out}/concept_{tryname}.png')
    print('concept', tryname, t, flush=True)
    open(f'{out}/concept_{tryname}.task', 'w').write(json.dumps(dict({k: d.get(k) for k in ['id', 'type', 'status', 'created_at', 'consumed_credits', 'ai_model', 'prompt']}, reference=f'assets/people/meshy/player_f1/{base}')))
elif step == 'restyle':
    # Yasin, 30 Nov: "she doesnt look very voluptous to me"; "also change the clothes again. give her some cleavage,
    # make her more atttractive in general." The reference is a concept with the arms already straight out.
    tryname, base = sys.argv[2], sys.argv[3]
    img = base64.b64encode(open(f'{out}/{base}', 'rb').read()).decode()
    prompt = ("Edit this picture of a game hero character. Keep exactly the same T-pose with the arms straight out horizontal at shoulder height "
      "and a clear gap of background under each arm, the same legs apart with a clear gap between them, the same framing, lighting and plain grey background, "
      "the same dark brown hair tied back in a high bun with no hair on the shoulders, and the same tattoo sleeves on both arms. "
      "Keep exactly the same face, unchanged (Yasin, 30 Nov: \"face is fine, just the body and clothes need work\"). "
      "Make her figure clearly voluptuous but still slim: a noticeably fuller bust, a narrow cinched waist, wide curvy hips and fuller thighs, toned slim arms, a pronounced hourglass silhouette. "
      "New clothes: a fitted deep burgundy tank top with a low scoop neckline that shows some cleavage, tucked into high-waisted black skinny jeans "
      "with a thin black belt, and flat thin-soled black low-top trainers with white soles. Nothing loose or hanging: no jacket, no scarf, no bag. "
      "Stylish video game heroine, full body, front view.")
    t = call('image-to-image', {"ai_model": "nano-banana-2", "prompt": prompt, "reference_image_urls": ["data:image/png;base64," + img]})['result']
    d = wait('image-to-image', t)
    get(d['image_urls'][0], f'{out}/concept_{tryname}.png')
    print('concept', tryname, t, flush=True)
    open(f'{out}/concept_{tryname}.task', 'w').write(json.dumps(dict({k: d.get(k) for k in ['id', 'type', 'status', 'created_at', 'consumed_credits', 'ai_model', 'prompt']}, reference=f'assets/people/meshy/player_f1/{base}')))
elif step == 'body':
    tryname = sys.argv[2]
    c = json.load(open(f'{out}/concept_{tryname}.task'))
    T = tasks(); T['i2i.json'] = c; T['i2i.json'].setdefault('reference', 'assets/people/meshy/player_v4/concept.png'); T['i2i.json']['picked'] = f'concept_{tryname}.png'
    req3 = {"ai_model": "latest", "pose_mode": "t-pose", "should_remesh": True, "topology": "triangle", "target_polycount": POLY, "should_texture": True, "target_formats": ["glb"]}
    t3 = call('image-to-3d', dict(req3, input_task_id=c['id']))['result']
    d = wait('image-to-3d', t3)
    get(d['model_urls']['glb'], f'{out}/image3d.glb'); get(d['thumbnail_url'], f'{out}/thumb.png')
    T['image3d.json'] = {k: d.get(k) for k in ['id', 'type', 'status', 'created_at', 'consumed_credits']}; T['image3d.json']['request'] = req3
    save(T)
elif step == 'rig':
    T = tasks()
    reqr = {"height_meters": HEIGHT, "skeleton_template": "mixamo", "include_fingers": True}
    tr = call('rigging', dict(reqr, input_task_id=T['image3d.json']['id']))['result']
    d = wait('rigging', tr)
    get(d['result']['rigged_character_glb_url'], f'{out}/rigged_meshy_mixamo.glb')
    T['rig.json'] = {k: d.get(k) for k in ['id', 'type', 'status', 'created_at', 'consumed_credits']}; T['rig.json']['request'] = reqr
    save(T)
    open(f'{out}/.gdignore', 'w').close()
print(NAME, step, 'done', flush=True)

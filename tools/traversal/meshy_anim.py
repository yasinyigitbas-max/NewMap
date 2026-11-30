# Clips from Meshy's animation library put on a body Meshy rigged (3 credits a clip). No key here: the cloud proxy
# puts it on requests to api.meshy.ai. The clips land in traversal_lab/assets_src/<folder>/ (raw: not in git); the
# task ids are kept in assets/people/meshy/<body>/anim_tasks.json.
# usage: python3 -I tools/traversal/meshy_anim.py <body> <folder> <action_id>=<Name> [...]
#   e.g. player_f1 swim 568=Swim_Idle 569=Swim_Forward 570=Swimming_To_Edge
import sys, json, os, time, subprocess
REPO = '/home/user/NewMap'
body, folder = sys.argv[1], sys.argv[2]
API = 'https://api.meshy.ai/openapi/v1/'
def call(path, data=None):
    cmd = ['curl', '-s', '-m', '120', '-H', 'Authorization: Bearer dummy']
    if data is not None:
        cmd += ['-H', 'Content-Type: application/json', '-d', json.dumps(data)]
    return json.loads(subprocess.run(cmd + [API + path], capture_output=True, text=True).stdout)
T = json.load(open(f'{REPO}/assets/people/meshy/{body}/tasks.json'))
rig = (T.get('rig.json') or T.get('v4/rig.json'))['id']
out = f'{REPO}/traversal_lab/assets_src/{folder}'
os.makedirs(out, exist_ok=True)
log_p = f'{REPO}/assets/people/meshy/{body}/anim_tasks.json'
log = json.load(open(log_p)) if os.path.exists(log_p) else {}
for arg in sys.argv[3:]:
    aid, name = arg.split('=')
    tid = call('animations', {'rig_task_id': rig, 'action_id': int(aid)})['result']
    while True:
        time.sleep(6)
        d = call(f'animations/{tid}')
        if d.get('status') in ('SUCCEEDED', 'FAILED', 'CANCELED'):
            break
    print(body, name, d['status'], d.get('consumed_credits'), flush=True)
    if d['status'] != 'SUCCEEDED':
        continue
    subprocess.run(['curl', '-s', '-m', '300', '-o', f'{out}/{body}_{name}.glb', d['result']['animation_glb_url']], check=True)
    log[name] = {'id': tid, 'action_id': int(aid), 'rig_task_id': rig, 'credits': d.get('consumed_credits'), 'created_at': d.get('created_at')}
    json.dump(log, open(log_p, 'w'), indent=1)

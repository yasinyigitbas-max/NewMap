# Rig player_f1 on Mixamo and download her clips (run on the PC)

Made 30 Nov 2026 for the premade female hero, `player_f1`, the same way as for him (`Mixamo rig and re-download.md`,
25 Nov). Mixamo is reachable only on Yasin's PC, so this is written for a Claude Code session there (or for Yasin).

Why: today she plays HIS clips through the NPC fit (`body_fit`: hips at the height her legs need, her own stride, and
her own arm opening, 14 degrees against his 9). That already plays well on most clips (see the report). Mixamo fits
its own 65-joint skeleton to HER mesh and fits every clip to HER proportions, so feet land where her legs reach and
hands where her arms reach. That is the route to "just as good as him".

What could not be checked here: Mixamo needs a login, so the screens below follow the 25 Nov note, not the live site.
`mixamo_download_player_f1.js` is his script with her name; his was also written without a login.

## What you need (in this repo, branch `claude/female-hero`)

- `assets/people/meshy/player_f1/player_f1_for_mixamo.zip`: her unrigged body as OBJ with its texture. 16,118
  triangles, T-pose, 169 units tall, feet on the ground at the origin, facing forward. Upload the zip as it is.
- `reports/mixamo_download_player_f1.js`: the batch download, his clip list (369 clips, 4 batches), for her.

## Step 1. Upload and rig her

1. mixamo.com, sign in, **Upload Character**, pick `player_f1_for_mixamo.zip`.
2. She should stand upright facing you. If not, use the rotate arrows.
3. Markers: chin, both wrists, both elbows, both knees, groin. **Use Symmetry** on. Take care with:
   - **Groin:** at the top of the gap between her legs. Her thighs are full and touch near the top: put it where the
     gap starts, not lower.
   - **Wrists:** where the hand meets the forearm (her tattoo sleeves end just above the wrist).
   - **Elbows:** in the middle of the elbow, not at the edge of the tattoo.
   - **Knees:** on the middle of each knee.
4. **Skeleton LOD: Standard Skeleton (65)**, full fingers.
5. Finish and watch the test animation: fingers bend one by one, feet stay flat, nothing stretches. Look at her hips
   and chest: the hands must swing past the hips and the forearms must not sink into the chest. If they do, go back
   and move the markers.

## Step 2. Download her character

Once: **FBX Binary, T-pose, With Skin**. Name it `player_f1_mixamo.fbx`.

## Step 3. Download her clips

With her as the active character, the same settings as his: **FBX Binary, Without Skin, 30 fps, keyframe reduction
none, In Place off**, one clip at a time, the SAME file names as his.

1. Run `reports/mixamo_download_player_f1.js` (how: its first lines; it is his script with her name, and it keeps its
   own progress, so his run is not touched). It saves the 369 clips of his list.
2. Then every other file in the Drive folder `player_v4` that the script did not make (the fight takes, the rifle
   and pistol takes, the phone take, the briefcase turns, the car-life sources: see `reports/CAR CLIP CREDITS.md`).
   For each, find the same Mixamo clip (open the file's name in Mixamo's search; check length and look) and download
   it for her under the same name. The game library uses these 22 of them today: `180 Turn W_ Briefcase`, the
   `Cover To Stand` high version, the 15 fight takes (`Fight_*` in the library), `Gun Reload While Walking`,
   `Talking On A Cell Phone` (male), `Reloading Rifle While Standing`, `Rifle Standing Idle`,
   `Right Turn W_ Briefcase`, `Walking While Aiming Rifle`. If one cannot be found, list it.

## Step 4. Send them back

Upload `player_f1_mixamo.fbx` and the folder `player_f1` (all clips) to the shared Drive folder "mixamo". Raw Mixamo
files stay out of git.

## Step 5. The Kimodo takes (KM_*) onto her: cloud session, after step 4

The library's `KM_*` takes (40 baked files) were made by Kimodo (Replicate, `sprited/kimodo`) on HIS body. Kimodo takes its rest
pose from the character file it is given (`custom_fbx`), so for her:

1. Her Mixamo body WITH skin in its T-pose (`player_f1_mixamo.fbx`, every bone rotation zero) is uploaded to
   Replicate (`traversal_lab/tools/kimodo/tpose.py` checks the T-pose; a 37-byte or broken upload makes Kimodo
   crash; the upload lasts a day).
2. Each KM take is made again with the same prompt and seed as his (prompts and seeds: the comments at each name in
   `traversal_lab/tools/build_clips.gd`, and `reports/TRAVERSAL HANDOVER.md` section 6), with
   `traversal_lab/tools/kimodo/batch.py` (`CH` = her upload).
3. Each is cleaned and foot-fixed (`post.py`) and measured; one that fails the audit is re-ordered, as for him.
4. The cuts and trims are read off HER takes again (`build_clips.gd -- --table`): the times in `CUTS` and `TRIMS`
   are for his takes and need not match hers.

## Step 6. Her own library (cloud session, after steps 4 and 5; asks Yasin first)

- Bake: a copy of `traversal_lab/tools/build_clips.gd` pointed at her clips (`assets_src/clips_f1/`) and at her
  scene, writing `traversal/character/clips_f1/`, then her own `library_f1.res`. No existing clip is baked again; his
  library stays key for key the same.
- Use: today the character loads ONE library (`LIBRARY` in `character.gd` / `trav_character.cpp`), a file the player
  uses. Letting a body name its own library is a change in that file: show it to Yasin and ask before making it.
- Once she has her own clips, her body fit should come off (her clips already fit her): `body_fit`, the leg ratio and
  pace, the 14-degree arm opening. Check every test and the audit on her again, and look at her in frames.

## Which clips already look as good on her as on him (30 Nov, frames; through the fit, not her own clips)

See the report `reports/FEMALE HERO player_f1.md`, "How she plays his clips". In short: idle, walk, run, starts,
stops, turns, stairs, slopes, crouch, sitting, the car, the door, the fight and carrying already look right through the
fit; the hand places on ledges (vault, climb, hang), the phone grip, the rifle aim and her walking pace need her own
clips. Her own clips do not change her shape: keep her body clearance on after the Mixamo pass (it keeps her forearms
out of her waist and hips; Mixamo fits bone lengths, not body volume).

## The swim clips

The three swim takes (SW_Tread, SW_Breast, SW_To_Edge) came from Meshy's animation library, not Mixamo. If Mixamo's
library has a front crawl or treading take ("Swimming", "Treading Water" were not confirmed: mixamo.com could not be
read from the cloud), download them for both bodies too and put them in the Drive folder; they can replace or join
the Meshy ones.

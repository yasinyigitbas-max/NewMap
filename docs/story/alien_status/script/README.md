# ALIEN STATUS: the script

Yasin, 30 Nov: "write the first chapter beat by beat. we will use eleven labs to record the sounds which can give
emotions to voices but to do that it requires emotions in square paranthesis written in the line."

| File | What |
|---|---|
| `P_PROLOGUE.md` | P1 to P5: the ink, the run through the docks, the camp, the file, the taxi |
| `CLIPS_P_CH1.md` | every clip the two need: Batch 4 to bake, Mixamo to download, Kimodo takes to order |
| `CH1.md` | Chapter 1, *Make Yourself at Home*: 1.1 to 1.6 and W1 |

The mission files (`../MISSIONS_*.md`) say what happens. These files say it beat by beat, with every line that is
spoken, who says it, and how.

## The screenplay (30 Nov)
Each beat has: a slug line (**INT. / EXT. PLACE. TIME.** with its room or piece id), what we see (light, colours, what
moves, what we hear, the bird in the frame), **Camera.** (the shots of a cut), **Animation.** (a table: who, does,
clip, and **From**: HAVE / B4 / MIX / KIM / CODE / ART / PROP, see `CLIPS_P_CH1.md`), **Play.** (what the player
does, in a PLAY beat), then the lines, with the action between them in italics and its clip in round brackets.
The camp yard, the interrogation room and the inside of the ship are written out as build specs.

## How to read a beat

```
### P2.04  PLAY  The lane                                 <- beat id, CUT or PLAY, name
What happens, what the camera does, which clip.           <- direction (never recorded)

P2-012  GUARD   [shouting] Stop! Don't move!              <- line id, speaker, the line as sent to ElevenLabs
```

- **Line ids** (`P2-012`) are the file names of the takes: `P2-012_GUARD.mp3`. For a line with two versions, the
  hero's or the housemate's, the takes are `P2-012_ALAN.mp3` and `P2-012_ELLEN.mp3`.
- **The square brackets are ElevenLabs audio tags** (Eleven v3). They go in the text sent to ElevenLabs as
  written. They are cut out of the caption: the player reads only the words.
- One to three tags a line, at the start, or inside it where the feeling changes:
  `[cheerfully] Welcome home! [whispers] Don't go in there.`
- Tags used: emotions (`[excited]`, `[nervous]`, `[tired]`, `[angry]`, `[sarcastic]`, `[warmly]`, `[scared]`,
  `[confused]`, `[proud]`, `[annoyed]`, `[curious]`, `[deadpan]`, `[hesitant]`), delivery (`[whispers]`,
  `[shouting]`, `[slowly]`, `[fast]`, `[mumbling]`, `[out of breath]`), sounds (`[laughs]`, `[chuckles]`,
  `[sighs]`, `[gasps]`, `[panting]`, `[yawns]`, `[clears throat]`, `[groans]`), and timing (`[short pause]`,
  `[long pause]`).
- **Round brackets are never sent.** `(old)`, `(Alan)`, `(a low beam: slide)` and *(translations)* after a line
  are notes for us; cut them before the text goes to ElevenLabs. ` / ` separates the versions of a line (one take
  each).
- `(old)` after a line: the words are the old game's, word for word (the tags are not words). Do not change them.
- **PLAY lines spoken by YOU** are said by the player into the microphone. The hero's take plays only when the
  player tapped or typed the line instead, so the scene still has a voice. In a CUT the hero's take always plays.
- `{NAME}`: Alan or Ellen. `{H}`: Emma or Jack, by *who catches your eye* (default Emma with Alan, Jack with Ellen). `{F}`: Mia (with Alan) or Leo (with
  Ellen). The three love interests (`../ROMANCE.md`) are {H}, `HALE` (Kate or Nate) and `GINA / GINO`; Hale and
  Marlow follow *who catches your eye* and are recorded in both versions, so does {H}. {F} and
  `DANI / DANNY` are friends, not love interests, also recorded in both versions. Every line with a name in it is
  recorded once for each.
- **The heroes' ages:** Alan is 28, Ellen is 26 (both over 21: the old under-21 beer joke becomes the ALIEN ID
  joke in 1.4).
- **SFX** lines are sounds, not voices. **WALLA** is crowd talk under a scene (recorded once, used everywhere).

## The cast and their voices

The first sentence of each row is the ElevenLabs Voice Design prompt. Two voices in one scene are never alike.

| Speaker | Voice | Plays it like |
|---|---|---|
| **ALAN** (the hero) | A man of 28 with a warm, low voice and a light foreign accent from nowhere in particular, speaking English carefully. | Few words. Dry. Brave before he is sure. |
| **ELLEN** (the hero) | A woman of 26 with a low, slightly husky voice and a light foreign accent from nowhere in particular, speaking English carefully. | Few words. Quick to laugh, quicker to run. |
| **NARRATOR** | The hero's own voice (Alan or Ellen), years later, quiet and close to the mic. | Remembers. Never sad for long. |
| **GUARD** | An American man of 45, a drill voice, loud and clipped, used to being obeyed. | Not cruel. Bored of shouting, does it anyway. |
| **GRACE** | An American woman of 55, warm and very clear, a teacher who speaks a little slower than everyone else. | Kind, firm, proud of her people. |
| **OMAR** | A man of 40 with a soft Arabic accent and a gentle voice. | Shares everything. |
| **LINA** | A woman of 30 with a light Latin American accent, bright and fast. | Practical. Laughs at danger. |
| **YUSUF** | A man of 70 with a slow, deep voice and a Turkish accent. | Has seen everything twice. |
| **MEI** | A woman of 25 with a light Chinese accent, sleepy and soft. | Always tired, always working. |
| **IVAN** | A huge Russian man of 40, a booming bass with a heavy Russian accent. | A bear. Angry, then your best friend. |
| **OFFICER** (the file) | An American man of 55, flat, worn-out, a voice that has asked the same question all day. | Not unkind. Just done. |
| **REYES** | A Mexican-American man of 45, calm and low, a little gravel. | Means every word. |
| **SAL** | An Italian-American man of 50 from New York, very fast, very warm, loud. | Talks with his whole body. Drives like he talks. |
| **EMMA** ({H} with Alan) | An American woman of 27, quick and bubbly, Californian. | Too friendly, too quick, hiding something. A love interest: warm first, then caught, then (if forgiven) brave. |
| **JACK** ({H} with Ellen) | An American man of 28, quick and cheerful, Californian. | The same. |
| **MIA** ({F} with Alan) | An American woman of 25, relaxed, a surfer's easy voice. | Wants nothing from you. A friend, never a flirt. |
| **LEO** ({F} with Ellen) | An American man of 26, relaxed, a surfer's easy voice. | The same. |
| **MR. DUNN** | An American man of 60, gruff, short sentences, a manager's voice. | Writes everything down. |
| **SAM** | An American person of 22, friendly and nervous, a little high. | Glad you came. |
| **FINCH** | An American man of 65, a dry, cracked voice, says everything twice, the second time slower. | Paranoid, gentle, right. |
| **ORLA** | A very tall alien woman: a deep, slow, tired female voice, every word too precise. (Post: a soft chorus a fifth down.) | Polite, bored, dangerous. Never shouts. |
| **ZIB** | No words. Small sounds only: chirps, clicks, a happy squeak, a clap. | Delighted by everything. |
| **SAILOR 1** | An American man of 23, loud, drunk, fast. | |
| **SAILOR 2, 3** | Two American men of 25, loud, laughing. | |
| **BARTENDER** | An American man of 50, slow, deep, seen it all. | |
| **BARISTA** | An American woman of 24, fast and bright. | |
| **COURIER** | An American man of 19, polite, out of breath. | |
| **THIEF** (1.1) | An American man of 30, a sneer. | |
| **SHOPLIFTER** (1.5) | An American man of 35, rough and scared. | |
| **DRIVER** (P5) | An American man of 45, red-faced, shouting. | |
| **CUP MAN** (P5) | An American man of 60, hoarse and friendly. | |
| **STRANGER** (1.2) | An American woman of 50, flustered. | |
| **PHONE** (1.1, the order) | An American man of 30, bored, on a headset. | |
| **DANI** | A Latina woman of 27, a quick, raspy, laughing voice, cocky and warm. | Teases like a rival, not a flirt. A friend. (Chapter 1: 1.4.) |
| **DANNY** | A Latino man of 28, a quick, raspy, laughing voice, cocky and warm. | The same. |
| **KATE HALE** | An American woman of 30, a clear, dry, controlled officer's voice that almost smiles. | Rules first. Then you. A love interest; not in chapter 1 (first lines in 2.6). |
| **NATE HALE** | An American man of 31, a clear, dry, controlled officer's voice that almost smiles. | The same. |
| **GINA** | An American woman of 26 from New Jersey, low, quick and sarcastic, scared underneath. | Bites first. A love interest; not in chapter 1 (first lines in 3.3). |
| **GINO** | An American man of 27 from New Jersey, low, quick and sarcastic, scared underneath. | The same. |
| **GOO** | A tiny, wet, bubbly, cheerful creature voice, high and gurgling. | One word in chapter 1: *"Blub."* |
| Small parts, doubled by the actors above when they are not in the same scene | BUS DRIVER (the bartender, lighter), OWNER and MAN IN QUEUE (the courier, older), POLICE and WORKER (the guard), CYCLIST (Sam) | |

Both heroes have tattoos (his sleeves are on the `player_v4` concept); she has more. Neither is described by
anyone in the script except the officer in P4.

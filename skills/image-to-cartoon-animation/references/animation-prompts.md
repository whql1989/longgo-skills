# Animation Routing & Recipes

Stage 2 has two routes. The submitted `方式=` from `templates/panel-animation.html` is authoritative.

| Route | Trigger | Cost / time | Execution |
|---|---|---|---|
| **本地轻动效** | no character action, no scene, no FX; camera only | **0 video credits**, seconds | `scripts/make_motion.py` on the approved image; silent 5 s MP4 |
| **AI 角色表演** | 1 character action OR any scene/FX | ~50–100 credits / 5 s, 1–3 min | VideoGen once, then bake the selected camera with `scripts/make_motion.py` |

Append the mandatory child-safety guardrail from `references/child-safety.md` to every VideoGen prompt.

## Selection limits (enforced by the card)

| Group | Mode | Limit | Preselected |
|---|---|---|---|
| Character action | single | 0 or 1 | none |
| Scene | multi | max 2 | none |
| FX | multi | max 2 | none |
| Camera | single | exactly 1 | 推近 |

Selecting a scene or FX switches the route to AI even when no action is selected. Selecting a second action replaces the first. A third scene/FX is rejected with an inline notice.

## AI motion recipes (single main action)

| Action | Motion phrase (English) |
|---|---|
| 挥手 | the character waves hello |
| 眨眼 | the character blinks |
| 跳跃 | the character jumps up and down playfully |
| 奔跑 | the character runs forward energetically |
| 跳舞 | the character dances rhythmically |
| 转身 | the character turns around playfully |
| 点头 | the character nods cheerfully |
| 大笑 | the character laughs happily |
| 打招呼 | the character greets with a big smile |
| 伸懒腰 | the character stretches lazily |
| 唱歌 | the character sings happily |
| 打滚 | the character rolls around playfully |
| 翻跟头 | the character does a playful somersault |
| 挥动翅膀 | the character flaps its wings |
| 摇尾巴 | the character wags its tail |
| 吃东西 | the character happily eats something |
| 睡觉 | the character falls asleep peacefully |
| 起床 | the character wakes up and stretches |
| 做鬼脸 | the character makes a silly face |
| 拍手 | the character claps hands happily |

Scene and FX fragments are in SKILL.md's embedded chip library. Use at most two of each, exactly as submitted.

## AI prompt template (no camera instruction)

```
Animate image 1 with [ONE ACTION fragment]. [UP TO 2 SCENE fragments]. [UP TO 2 FX fragments]. Make the single main action clear and expressive; supporting elements move naturally without adding any new action. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. [USER FREE TEXT — top priority; do not override the camera, which is baked locally] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

Do not write camera phrases such as push-in, pan, rotate or orbit into the VideoGen prompt. Camera is applied after generation by `scripts/make_motion.py`.

Example — 伸懒腰 + 花草摇 + 魔法粒子 + 镜头旋转:

```
Animate image 1 with the character stretching lazily. Flowers and grass sway gently. Magical sparkles swirl around. Make the single main action clear and expressive; supporting elements move naturally without adding any new action. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

Then run `make_motion.py --camera rotate` on the returned clip.

## Local camera table

| Card chip | Script code | Deterministic effect |
|---|---|---|
| 推近 | `push_in` | smooth 12% push-in |
| 拉远 | `pull_out` | smooth 12% pull-out |
| 平移 | `pan_left` | horizontal pan within overscan |
| 旋转 | `rotate` | gentle −3° to +3° roll |
| 轻晃 | `shake` | subtle deterministic handheld sway |
| 不运镜 | `none` | no camera movement |

These are 2D transforms, not true 3D camera moves. 环绕, 俯冲 and 定格 are intentionally removed from the card because they cannot be guaranteed by the local renderer.

## Parameter notes — AI route

| Parameter | Rule |
|---|---|
| `first_frame` | REQUIRED — approved cartoon image, **≤5 MB**; compress locally to ≤1200 px JPEG if needed. Cannot be combined with `reference_*`. |
| `prompt` | One action + up to 2 scenes + up to 2 FX + child-safety guardrail. No camera phrase. Refer to the frame as "image 1". |
| `duration` | 5 s by default. |
| `aspect_ratio` | OMIT with first frame. |
| `generate_audio` | OMIT by default; default model rejects explicit audio control. |
| `resolution` | Omit unless requested. |
| `model` | Omit unless the user names one. |

## Parameter notes — local route

- Input: approved cartoon image; output: 24 fps H.264 MP4, max 1280 px long side, aspect preserved, no audio.
- 5 s default. No VideoGen call and no first-frame 5 MB limit.
- If Pillow/FFmpeg is missing, report the failure. Do not silently fall back to paid VideoGen.

## Cost reminder

- Local camera-only clip: **0 video credits**, usually seconds.
- AI character performance: **~50–100 credits per 5 s**, 1–3 minutes; camera baking afterwards is local and free.
- Never auto-retry Stage 1 ImageGen or a paid VideoGen call.

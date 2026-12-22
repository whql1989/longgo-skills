# Animation Routing & Recipes

Stage 2 has two routes. The submitted `方式=` from `templates/panel-animation.html` is authoritative.

| Route | Trigger | Cost / time | Execution |
|---|---|---|---|
| **本地轻动效** | no primary action, no expression action, no scene, no FX; camera only | **0 video credits**, seconds | `scripts/make_motion.py` on the approved image; silent 5 s MP4 |
| **AI 角色表演** | 1 primary action OR any expression action OR any scene/FX | ~50–100 credits / 5 s, 1–3 min | VideoGen once, then bake the selected camera with `scripts/make_motion.py` |

Append the mandatory child-safety guardrail from `references/child-safety.md` to every VideoGen prompt.

## Selection limits (enforced by the card)

| Group | Mode | Limit | Preselected | Contents |
|---|---|---|---|---|
| 主要动作 Primary action | single | 0 or 1 | none | whole-body: 跳跃、奔跑、跳舞、转身、伸懒腰、打滚、翻跟头、吃东西、睡觉、起床 |
| 表情动作 Expression / part action | multi | max 2 | none | can stack on the primary action: 挥手、打招呼、拍手、眨眼、点头、大笑、唱歌、做鬼脸、挥动翅膀、摇尾巴 |
| 场景 Scene | multi | max 2 | none | 15 environment animations |
| 特效 FX | multi | max 2 | none | 8 particle/light effects |
| 镜头 Camera | single | exactly 1 | 推近 | 推近 / 拉远 / 平移 / 旋转 / 轻晃 / 不运镜 |

- Selecting an expression action, scene or FX switches the route to AI even with no primary action.
- Selecting a second primary action replaces the first. A third expression action, scene or FX is rejected with an inline notice.
- **Conflict table (card-enforced, symmetric, checked across groups):**
  - 睡觉 ✗ all 10 expression/part actions
  - 吃东西 ✗ 唱歌、大笑、做鬼脸
  - 打滚 ✗ 挥手、打招呼、拍手 · 翻跟头 ✗ 挥手、打招呼、拍手
  - 挥手 ✗ 打招呼 ✗ 拍手 (mutually exclusive hand actions)
  - 唱歌 ✗ 大笑
  - 下雪 ✗ 下雨 · 太阳微笑 ✗ 下雨、下雪、月亮升起
  - 烟雾 ✗ 烟雾缭绕
- The later conflicting pick is rejected, the state does not change, and the card shows 「X」和已选的「Y」冲突，不能同时选，请先取消一个。

## AI motion recipes

### 主要动作 — primary action (whole-body, 0 or 1)

| Action | Motion phrase (English) |
|---|---|
| 跳跃 | the character jumps up and down playfully |
| 奔跑 | the character runs forward energetically |
| 跳舞 | the character dances rhythmically |
| 转身 | the character turns around playfully |
| 伸懒腰 | the character stretches lazily |
| 打滚 | the character rolls around playfully |
| 翻跟头 | the character does a playful somersault |
| 吃东西 | the character happily eats something |
| 睡觉 | the character falls asleep peacefully |
| 起床 | the character wakes up and stretches |

### 表情动作（含局部动作）— expression accents (max 2, secondary)

| Action | Motion phrase (English) |
|---|---|
| 挥手 | the character waves hello |
| 打招呼 | the character greets with a big smile |
| 拍手 | the character claps hands happily |
| 眨眼 | the character blinks |
| 点头 | the character nods cheerfully |
| 大笑 | the character laughs happily |
| 唱歌 | the character sings happily |
| 做鬼脸 | the character makes a silly face |
| 挥动翅膀 | the character flaps its wings |
| 摇尾巴 | the character wags its tail |

Scene and FX fragments are in SKILL.md's embedded chip library. Use at most two of each, exactly as submitted.

When both groups are used, keep the hierarchy explicit: one dominant whole-body action, the expression actions phrased as small accents ("... while blinking and waving one hand"), never as competing main actions.

## AI prompt template (locked-off camera instruction only)

```
Animate image 1 with [ONE PRIMARY ACTION fragment]. [UP TO 2 EXPRESSION/PART fragments, worded as secondary accents: "while ..."]. [UP TO 2 SCENE fragments]. [UP TO 2 FX fragments]. Make the single main action clear and expressive; expression/part actions are small secondary accents that must never replace or dilute the main action; supporting elements move naturally without adding any new action. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. Static locked-off camera — no camera movement, no zoom, no pan, no rotation; the camera move is baked locally after generation. [USER FREE TEXT — top priority; do not override the camera, which is baked locally] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

Do not write the selected camera move (push-in, pull-out, pan, rotate, shake, none) into the VideoGen prompt. Do include the static locked-off camera line so the model does not add its own move. Camera is applied after generation by `scripts/make_motion.py`. Baking keeps the AI clip's original resolution instead of fake-upscaling it.

Example — 主要动作 伸懒腰 + 表情 眨眼 + 花草摇 + 魔法粒子 + 镜头旋转:

```
Animate image 1 with the character stretching lazily while blinking. Flowers and grass sway gently. Magical sparkles swirl around. Make the single main action clear and expressive; expression/part actions are small secondary accents that must never replace or dilute the main action; supporting elements move naturally without adding any new action. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. Static locked-off camera — no camera movement, no zoom, no pan, no rotation; the camera move is baked locally after generation. Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

Then run `make_motion.py --camera rotate` on the returned clip.

Example — expression only (no primary action): 眨眼 + 挥手 → "Animate image 1 with the character standing in place and blinking, then waving hello. ..." — the expression actions become the visible motion because no whole-body action competes with them.

## Local camera table

| Card chip | Script code | Deterministic effect |
|---|---|---|
| 推近 | `push_in` | 1.00x → 1.12x push-in; starts at the full original framing |
| 拉远 | `pull_out` | 1.12x → 1.00x pull-out; ends at the full original framing |
| 平移 | `pan_left` | 1.15x framing, 15% width travel, subject stays visible at both ends |
| 旋转 | `rotate` | 1.12x framing, −3° → +3° roll, no exposed black corners |
| 轻晃 | `shake` | 1.04x framing, ±1% handheld sway, no drift |
| 不运镜 | `none` | no camera movement and **no crop / no enlargement** — the output framing equals the approved image |


All cameras share one zoom model: **zoom 1.0 = the full source framing**. Only moving cameras use a 1.35x overscan canvas, and their crop width is `canvas_width / zoom`. Never crop a fixed output-size window out of the overscan canvas — that silently enlarged the picture by 1.35x and cut off the edges (v1.10.0 bug).

These are 2D transforms, not true 3D camera moves. 环绕, 俯冲 and 定格 are intentionally removed from the card because they cannot be guaranteed by the local renderer.

## Parameter notes — AI route

| Parameter | Rule |
|---|---|
| `first_frame` | REQUIRED — **ALWAYS** the locally compressed 1200 px JPEG of the approved image, never the raw PNG. Compress unconditionally before every call — a 4.25 MB PNG caused `Maximum call stack size exceeded`; its 1200 px / 140 KB JPEG version worked. Cannot be combined with `reference_*`. |
| `prompt` | Up to 1 primary action + up to 2 expression actions + up to 2 scenes + up to 2 FX + mandatory static-camera line + child-safety guardrail. Do NOT describe the selected camera move. Refer to the frame as "image 1". |
| `duration` | 5 s by default. |
| `aspect_ratio` | OMIT with first frame. |
| `generate_audio` | OMIT by default; default model rejects explicit audio control. |
| `resolution` | Omit unless requested. |
| `model` | Omit unless the user names one. |

## Parameter notes — local route

- Input: approved cartoon image; output: 24 fps H.264 MP4, max 1280 px long side, aspect preserved, no audio.
- 5 s default. No VideoGen call and no first-frame compression needed.
- If Pillow/FFmpeg is missing, report the failure. Do not silently fall back to paid VideoGen.

## Cost reminder

- Local camera-only clip: **0 video credits**, usually seconds.
- AI character performance: **~50–100 credits per 5 s**, 1–3 minutes; camera baking afterwards is local and free.
- Never auto-retry Stage 1 ImageGen or a paid VideoGen call.

# Animation Recipes

Motion prompts and parameter notes for Stage 2 (VideoGen first-frame animation). Pick a motion recipe or use the user's custom chat description directly. Custom text has top priority and overrides conflicting preset motion.

Append the mandatory child-safety guardrail from `references/child-safety.md` to every prompt generated from this file.

**Aim for lively, expressive, multi-element motion** — not a dull up-and-down bob. Combine character action + scene motion + light camera movement.

## Motion recipes

| Key (trigger words) | 中文 | Motion phrase (English) | Typical use |
|---|---|---|---|
| `lively` / 生动 / 活泼 / 默认 | 生动活泼 | The character comes alive with joyful, expressive movements — waving, bouncing, turning and smiling; background elements sway and drift, small sparkles float; a gentle camera push-in | **Default** — full lively motion |
| `wave` / 挥手 / 眨眼 / 打招呼 | 挥手眨眼 | The character waves hello, blinks, and smiles brightly, with a gentle bouncy idle motion; the scene subtly shimmers | Characters, greetings |
| `jump` / 跳跃 / 蹦跳 | 跳跃 | The character jumps up and down with playful elastic energy, arms swinging; surrounding elements bounce along | Playful, cute characters |
| `run` / 奔跑 / 跑 | 奔跑 | The character runs forward energetically, legs moving, scenery scrolling past, a breezy camera follow | Action, journeys |
| `dance` / 跳舞 / 摇摆 | 跳舞 | The character dances and sways rhythmically, with a bouncy groove; sparkles and musical notes drift around | Celebrations, fun |
| `magic` / 魔法 / 星星 / 闪光 | 魔法闪光 | Magical sparkles and glowing particles swirl around the subject, soft twinkling light, elements gently glowing | Dreamy, delightful reveals |
| `scene` / 场景动 / 环境 | 场景动态 | Multiple elements come alive — clouds drift, grass sways, birds fly, rainbow glows; gentle wind and light rays, slow camera pan | Landscapes, rich scenes |
| `float` / 飘起来 / 漂浮 | 轻轻飘浮 | The subject floats gently upward like a balloon, with a light dreamy drift and soft particles | Whimsical, gentle scenes |
| `gentle` / 轻微飘动 / 自然 | 自然微动 | Subtle natural motion — hair and clothing sway gently, slight breathing, slow ambient movement, camera slowly pushes in | Calm, natural motion |
| `portrait` / 人物动 / 眨眼 | 人物动态 | Character blinks, slight head turn, gentle smile, hair flutters, subtle parallax, slow camera dolly-in | Portraits, characters |
| `wind` / 风吹 / 发丝 | 风吹效果 | Wind blows through hair and clothes, leaves/camera drift, lively but smooth motion, gentle camera pan | Outdoor scenes |
| `zoom` / 推镜 / 镜头拉近 | 推拉镜头 | Slow cinematic push-in, depth parallax, subtle camera shake for realism, subject stays centered | Dramatic reveals |
| `orbit` / 环绕 / 旋转 | 环绕镜头 | Smooth orbital camera around the subject, gentle rotation, parallax depth, stable and fluid | Showcasing objects/products |
| `water` / 水面 / 波光 | 水面波纹 | Gentle water ripples, reflections shimmering, light caustics, slow floating motion | Landscapes, scenes with water |
| `particles` / 粒子 / 梦幻 | 梦幻粒子 | Floating glowing particles, soft bokeh, magical sparkles, gentle drift, dreamy atmosphere | Fantasy, dreamy scenes |
| `action` / 动感 / 激烈 | 动感镜头 | Energetic motion, dynamic camera movement, quick-but-smooth transitions, sense of speed | Action, energetic clips |

## Prompt template (Stage 2)

```
Animate image 1 with [MOTION PHRASE]. Make the motion lively, expressive and rich — multiple elements moving naturally, not a simple bob. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. [EXTRA USER DETAIL — top priority; override conflicting preset motion] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

Examples:

- User says "让毛毛虫挥手，彩虹发光":
  ```
  Animate image 1 with the character waving hello, bouncing and smiling brightly; the rainbow glows softly and small sparkles float around; clouds drift gently and the camera slowly pushes in. Make the motion lively, expressive and rich — multiple elements moving naturally, not a simple bob. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
  ```
- User gives no description (default lively):
  ```
  Animate image 1 with the character comes alive with joyful, expressive movements — waving, bouncing, turning and smiling; background elements sway and drift, small sparkles float; a gentle camera push-in. Make the motion lively, expressive and rich — multiple elements moving naturally, not a simple bob. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
  ```

## Parameter notes

| Parameter | Rule |
|---|---|
| `first_frame` | REQUIRED — the **approved cartoon image** from Stage 1 (or the user's image only if they explicitly asked to keep it as-is). **MUST be ≤5 MB** — ImageGen PNGs are often 6–10 MB; if oversized, compress locally to a ≤1200 px-wide JPEG (ffmpeg `-vf "scale=1200:-1" -q:v 3`) and use the compressed file. Cannot be combined with `reference_images` / `reference_videos` / `reference_audios`. |
| `prompt` | Describe character action + scene motion + camera + mood. Refer to the frame as "image 1". Do not describe a new subject — the frame defines it. |
| `duration` | Default 5 s. Only set when the user asks. Longer = more credits. |
| `aspect_ratio` | OMIT with a first frame — video inherits the approved frame's ratio (normally 16:9 from Stage 1). Only set if the user explicitly requests a different ratio. |
| `generate_audio` | **OMIT by default** — the default model (`minimax-h3`) produces native audio automatically and rejects explicit audio control. Only set it with a supporting model (`custom-model-happywan` / `custom-model-happywan-prime`) when the user explicitly asks for sound or silence. This is audio control, NOT spoken narration — the platform has no TTS tool. |
| `resolution` | Omit unless requested. Default is model default. |
| `model` | Omit unless the user names one. |

## Cost & timing reminder

VideoGen costs ~50–100 credits per 5 s and takes 1–3 minutes to generate. Always disclose before invoking and tell the user it's running. Generation is one video per call.

**Do not run Stage 2 before Stage 1 is confirmed** (see SKILL.md Step 1.5) — animating a cartoon the user hasn't approved wastes credits.

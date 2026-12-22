---
name: image-to-cartoon-animation
display_name: 神笔
display_name_en: MagicBrush
description: "MagicBrush (by LongGo) — Turn any user-provided image — a child's drawing, a black-and-white sketch, a color illustration, a photo or a screenshot — into a colorful cartoon image first, then into a lively animation. This skill should be used when the user uploads/provides an image and asks to convert it to a cartoon/anime/illustration/chibi style, to colorize a black-and-white drawing, or to make an image move/animate/into a video. It orchestrates ImageGen (image-to-image cartoonization) and uses deterministic local camera motion for zero-video-credit clips; VideoGen is called only when a character action, scene motion or FX is selected. Anyone may use it — children and adults alike."
description_zh: "神笔（龍行出品）——把用户提供的任意图片——小朋友自己画的画、黑白线稿、彩色插画、照片、截图都可以——先转成卡通图（黑白画自动上色，彩色图保留原色并美化），确认满意后再做成会动的动画。适用于『转卡通/动漫/插画/漫画/黏土/手绘风』『给黑白画上色』『把彩色照片/插画转成动漫并动起来』『让图片动起来/生成动画』等场景。技能编排 ImageGen（图生图卡通化+美化）；简单镜头由本地脚本确定性生成、0 视频积分，角色动作/场景/特效才调用 VideoGen。两阶段确认：先出卡通图，用户满意后再选择动画方式。不严格区分用户，小朋友和成人都能用。"
description_en: "MagicBrush by LongGo — Convert any user-provided image (a child's drawing, black-and-white sketch, color illustration, photo or screenshot) into a colorful cartoon image, confirm it with the user, then animate it. Simple camera motion is rendered locally at zero video credits; VideoGen is used only for character/scene/FX performance. Two-stage gated pipeline: colorize black-and-white sources, preserve colors of color sources, and beautify every image. For kids and adults alike."
version: 1.13.3
author: wanghaoqinglong
examples_zh: ["上传一张图片，转成卡通图，我确认满意后再做成动画", "上传孩子的画或照片，转成彩色卡通、动漫或绘本风", "上传宠物或风景照，做成 Q 版卡通并生成带特效的动画"]
examples_en: ["Upload an image, turn it into a cartoon, then animate it after I confirm", "Upload a child's drawing or photo and turn it into a colorful cartoon, anime or storybook style", "Upload a pet or landscape photo, restyle it as chibi, then animate with special effects"]
agent_created: true
---

# Image to Cartoon & Animation

## Overview

Turn **any** static image — a **child's own drawing**, a black-and-white sketch, a color illustration, a photo or even a screenshot — into a colorful cartoon, then into a lively animation. **No restriction to black-and-white art: full-color images are welcome too.** The skill does **not** generate media itself — it orchestrates two built-in platform tools:

- **Stage 1 — Cartoonize + beautify**: `ImageGen` (image-to-image) restyles the image into a chosen cartoon style, **adds color if the source is black-and-white or line art**, **keeps the original colors if the source is already color**, and beautifies it (background, lighting, detail).
- **Stage 2 — Animate (hybrid)**: deterministic local camera motion via `scripts/make_motion.py` costs **0 video credits** and finishes in seconds; `VideoGen` is called **only** when the user selects a character action, expression/part action, scene motion or FX (about 50–100 credits, 1–3 minutes). Camera motion is always applied locally, never left to the video model.

Both tools are **deferred tools**: load their schema with `ToolSearch`, then invoke with `DeferExecuteTool`. Never call them by name directly.

### Clickable cards — never dump a numbered wall of text (MANDATORY)

Children who cannot type use tappable cards and must not be forced to type. Users who can type may describe their own style or motion directly in chat; custom text takes priority over presets. **Every preset choice point is a tappable card, not a typed list.** Four ready-made card templates ship with this skill (in `templates/`, HTML fragments, self-contained CSS + JS):

| Choice point | Template | What it renders |
|---|---|---|
| Two-option gate (after the cartoon image) | `templates/gate-options.html` | Two big buttons: **不满意，重做** / **满意，做动画** |
| IMAGE panel (Stage 1) | `templates/panel-image.html` | 37 clickable chips (12 styles · 15 moods · 10 backgrounds), defaults pre-selected |
| ANIMATION panel (Stage 2) | `templates/panel-animation.html` | 49 clickable chips + conflict table (10 primary actions single · 10 expression/part actions max 2 · 15 scenes max 2 · 8 FX max 2 · 6 camera single); camera defaults to 推近; no action is preselected |
| Post-delivery gate (after the video) | `templates/gate-video.html` | Six buttons: **不满意重做 / 满意完成 / 转 GIF / 压缩视频 / 竖版 9:16 / 截封面**; exports are local, 0 video credits |

Each template's buttons call `sendPrompt(...)`, which sends the user's pick back to you as a normal user message. When you receive a message that starts with 「选好了…」/「选项 1」/「选项 2」, that IS the user's answer — act on it directly, never ask them to confirm again.

**The two chip cards keep their selection state in JS as the SINGLE SOURCE OF TRUTH, show a live 「已选：…」 summary, and send ONLY the chips actually selected.** Every tap updates the state, then repaints that group's chips from the state using the button's `parentElement` — no global `document` or `getRootNode()` queries, which cannot see the widget's sandboxed DOM. The ANIMATION card enforces hard limits in JS: **one primary whole-body action (or none), at most 2 expression/part actions that may stack on it, at most 2 scenes, at most 2 FX, one camera**. Over-limit picks and conflicting pairs (a built-in conflict table: 睡觉 blocks every expression action, 吃东西 blocks 唱歌/大笑/做鬼脸, 打滚 and 翻跟头 block 挥手/打招呼/拍手, 挥手/打招呼/拍手 are mutually exclusive, 唱歌 vs 大笑, 下雪 ✗ 下雨；太阳微笑 ✗ 下雨、下雪、月亮升起, 烟雾 vs 烟雾缭绕) are blocked with an inline notice; single-select groups replace the previous choice. The submitted 「选好了…」 text includes the resolved route (`方式=本地轻动效…` or `方式=AI 角色表演…`) and ends with "只使用上面列出的…不要添加未列出的默认…": **honor it literally.** Never add back default chips that are absent from the message, never reinterpret them ("convert 挥手 into window blinking"), and never silently substitute your own recommended set.

**Rendering priority — follow in order, stop at the first one that exists in your toolset:**

1. **Interactive HTML/card widget tool** (e.g. `show_widget`, `render_widget`, any tool that renders interactive HTML in chat). **Read the matching template file and pass its content verbatim as the widget HTML — do not retype, shorten or restyle it. Exception: gate cards (`gate-options.html`, `gate-video.html`) require replacing the `__MEDIA_SRC__` placeholder with the delivered file path; that is the only permitted edit.** This is the normal path for all three choice points. If the tool exists, you MUST use it; outputting a text list instead is a rule violation.
2. **Option-picker tool** (e.g. `AskUserQuestion`): use it for the two-option gate only (不满意，重做 / 满意，做动画) when no HTML widget exists.
3. **Minimal text fallback — ONLY when neither tool exists.** Never a 1…50 numbered list, never a full chip dump:
   - Gate: exactly two lines — `不满意，重做 ｜ 满意，做动画` + a hint 「回复 1 或 2 就行，不用打字」.
   - IMAGE panel: exactly two choices — `用默认风格直接生成 ｜ 我要换风格`。Only if the user says 换风格, show a compact grouped list (3 short lines, defaults marked).
   - ANIMATION panel: exactly two choices — `用推荐动画效果直接生成 ｜ 我要改效果`，同上。

**The embedded chip library at the end of this file is for building English prompts only — NEVER print it into chat.** A reply listing "1 童趣绘本 2 日系动漫 … 12 低多边形" is a rule violation.

### Two-stage gate (the most important rule)

**Never skip the confirmation gate.** The pipeline is strictly staged:

1. Upload image → **generate the cartoon image**.
2. **Stop, show the cartoon image, and render the two-button gate card** (`templates/gate-options.html`, or the equivalent card):
   - **选项 1：不满意，重做** → render the IMAGE chip card again; regenerate after the user picks.
   - **选项 2：满意，做动画** → render the ANIMATION chip card in the same reply; generate the video after the user picks.
3. Never generate the video before the user picks option 2 and selects animation chips.

Skipping the gate wastes credits and produces results the user does not want.

### Audio reality check

The platform has **no text-to-speech tool**. `VideoGen.generate_audio` is an audio-control switch, **not** spoken narration — and the default model (`minimax-h3`) does **not** support it (`supportsAudioControl: false`): passing `generate_audio: true` makes the call fail.

**Therefore: by default, OMIT `generate_audio`.** The default model still produces a video with its own native audio track. Only touch the parameter when the user explicitly asks for sound or silence — and then only with a model that supports it (`custom-model-happywan` / `custom-model-happywan-prime`). Never hard-code `generate_audio: true`.

## When to use

- User provides an image of **any kind** — a child's drawing, black-and-white line art, a doodle, a color illustration, a photo, a screenshot — and asks to convert it to 卡通 / 动漫 / 插画 / 漫画 / 黏土 / 手绘 style. Color images are fully supported.
- A user uploads a black-and-white drawing / line art / doodle and wants it **colorized and beautified**.
- User asks to make any image (black-and-white **or** color) 动起来 / 生成动画 / 转成视频.

Do NOT use for:
- Pure text-to-image (no source image) — call `ImageGen` directly without `images`.
- Pixel operations (crop / resize / format convert) — those are file operations, not generation.

## Hard rules (never skip)

1. **Disclose only the CURRENT stage's credit cost BEFORE generating, and get the user's go-ahead.** Stage 1 costs ~5–10 credits/image; never mention animation or video costs in Stage 1. At Stage 2 disclose BOTH routes before generation: **本地轻动效 = 0 视频积分，通常几秒完成**；**AI 角色表演 = 约 50–100 积分 / 5 秒，1–3 分钟**. Never generate on silence.
2. **CHILD SAFETY IS NON-NEGOTIABLE.** Append the mandatory guardrail from `references/child-safety.md` to EVERY ImageGen and VideoGen prompt, for every user. Refuse unsafe requests with a friendly message.
3. **ALWAYS cartoonize and beautify first (Stage 1) — any image, black-and-white or color.** The default is the full two-stage pipeline. Do NOT animate the raw upload directly. Black-and-white / line-art / doodle sources MUST be colorized and never returned uncolored; already-color sources keep their own colors — never desaturate or force-recolor them. Exception: only when the user explicitly says "don't change it, just animate my original".
4. **STAGE 1 MUST BE CONFIRMED BEFORE STAGE 2 — TWO-BUTTON CARD BY DEFAULT, CUSTOM TEXT ALLOWED.** After generating the cartoon image, stop, show it, and render `templates/gate-options.html` (two big tappable buttons): **不满意，重做**（→ IMAGE chip card, regenerate after the pick）/ **满意，做动画**（→ ANIMATION chip card in the same reply, generate after the pick）. Tapping is the default path; users may also type a custom request instead of tapping.
5. **Never guess a model id.** Omit `model` unless the user names one.
6. **One image per ImageGen call; one video per VideoGen call.** Independent images = parallel calls.
7. **Audio: omit `generate_audio` on AI VideoGen calls by default.** The default model produces native audio automatically and rejects explicit audio control. Only set it (with a supporting model) when the user explicitly asks for sound or silence. Local light-motion clips are silent.
8. **Tool-call order: file, wait, then card.** FIRST call `present_files` to deliver the media (cartoon image at Stage 1, video at Stage 2) and WAIT for it to return. THEN call the interactive widget tool to render the gate card (Stage 1: `gate-options.html`; Stage 2: `gate-video.html`). Two separate calls, never the card first, no text between them. Replace the card's `__MEDIA_SRC__` placeholder with the delivered file path so the finished result appears inside the card. Never end a stage at "done" without its gate card.
9. **ALWAYS compress the first frame before ANY VideoGen call — regardless of file size.** Do this unconditionally on the AI route: locally (no credits) re-encode the approved cartoon image to a ≤1200 px-wide JPEG (long side ≤1200, quality 3) and use THAT file as `first_frame`. Never pass the raw ImageGen PNG. Reason: VideoGen's tool layer throws `Maximum call stack size exceeded` on large PNGs well below the 5 MB limit (confirmed: a 4.25 MB PNG crashed repeatedly while its 1200 px / 140 KB JPEG version succeeded). The ≤5 MB rule is necessary but not sufficient — the real trigger is pixel data size, not byte size. The local light-motion path does not use VideoGen and skips this step.
10. **EVERY PRESET CHOICE IS A TAPPABLE CARD — NEVER A NUMBERED TEXT LIST.** Use the card templates in `templates/` via the interactive widget tool: the first reply after receiving an image renders `templates/panel-image.html` (same message as the Stage 1 credit disclosure); the gate renders `templates/gate-options.html`; after option 2 the same reply renders `templates/panel-animation.html`; after the video is delivered the same reply renders `templates/gate-video.html`. Follow the rendering priority in "Clickable cards" (widget → option-picker → minimal two-choice text fallback). **Printing the embedded chip library or a 1…50 numbered list into chat is a rule violation.** A 「选好了…」/「选项 1」…「选项 6」 message from the card is the user's answer — act on it directly. The ANIMATION card's limits are authoritative: one primary action, max 2 expression actions, max 2 scenes, max 2 FX, one camera. Route by `方式=`: **本地轻动效** → local script only, never VideoGen; **AI 角色表演** → VideoGen once with only the selected action/scene/FX, then bake the camera locally. Map selected chips to English fragments before calling the tool. Post-delivery options 3–6 are local FFmpeg exports via `scripts/export_video.py` (0 video credits).
11. **NO PASSTHROUGH — Stage 1 MUST visibly restyle the image.** The output must be a new, polished digital illustration in the chosen style: re-rendered lines and colors, paper/photo texture removed, background + lighting + details added. Keeping the source's white paper background, marker strokes or exact original look is a failure — report it honestly and let the user tap 不满意，重做; do not auto-regenerate. **Use the target output ratio, default 16:9; recompose the scene without cutting off the subject or important content.**
12. **SELF-CHECK STAGE 1 RESULT — NEVER AUTO-RETRY.** After ImageGen returns, inspect whether it is still just the original cleaned up (paper/photo background, marker strokes, unchanged medium) or whether the subject/important content is obviously cut off. A ratio difference from the source is not a failure. **Do NOT call ImageGen again automatically under any circumstance.** Deliver the returned image with an honest one-line note if it has a visible problem, then let the user tap **不满意，重做** to spend credits on a regeneration. No silent retry, no extra credit spend. **User-facing note: at most one short sentence; never list passed checks or self-check details.**
13. **CUSTOM TEXT IN CHAT IS ALWAYS ALLOWED AND HAS TOP PRIORITY.** At both Stage 1 and Stage 2, if the user types a description instead of tapping chips, use that description directly. Selected chips may supplement it only when they do not conflict. If the user's text conflicts with defaults or selected chips, the user's text wins. Never force the user back into the card or require them to select chips after giving a custom description.
14. **THE SUBMITTED CHIP LIST AND ROUTE ARE AUTHORITATIVE — NEVER RESTORE DEFAULTS.** When a 「选好了…」 message arrives, use ONLY the words and `方式=` listed in it. Do not add a character action, scene, FX or camera that is absent. If `方式=本地轻动效（0 视频积分）`, run only `scripts/make_motion.py`; never call VideoGen. If `方式=AI 角色表演`, call VideoGen once with the single listed action and listed scene/FX only, and apply the listed camera via the local script. Empty groups listed as `=无` stay empty. The card already enforces single-select and max-2 limits — respect them.
15. **USER-FACING TEXT — MINIMAL, NEVER INTERNAL CHATTER.** Outside the cards, output at most one short friendly line per turn. NEVER print to the user: self-check reports ("quality passed: style, mood, background…"), process narration ("deliver the file, then show the card"), "waiting for your choice" side notes, tool names, file paths, or any rule/explanation text. The cards carry all choices and hints — keep chat text to a single sentence.

## Intents & branching

| User intent | Stages to run | Notes |
|---|---|---|
| 转卡通 / 上色 / 美化 (any image — B&W or color, default first step) | Stage 1 → **confirm gate** | Always stop and show the result |
| 转卡通再做成动画 / full pipeline (default) | Stage 1 → **confirm gate** → Stage 2 | The normal path |
| 只做动画 / animate this image (explicit only) | Stage 2 only | Only when the user explicitly says to keep the image as-is |

If intent is ambiguous, start with Stage 1 only and ask once: "先帮你转成卡通图，好吗？" Do not mention animation or later stages in this question.

## Workflow

### Step 0 — Intake & confirm (Stage 1 only)

1. Obtain the source image (local path / `http(s)` URL / data URL). If none, ask the user to upload one.
2. **Render the IMAGE chip card in this reply** — pass `templates/panel-image.html` verbatim to the interactive widget tool (defaults pre-selected), same message as the Stage 1 credit disclosure. The user can tap chips and tap 「用这组提示词生成卡通图 ↗」, or ignore the presets and type a custom description in chat. Record selected chips if any; custom text has top priority. Never replace the card with a numbered text list.
3. **Detect the source type.** Black-and-white / line art / doodle → the prompt MUST include the colorization clause; already-color image / photo / illustration → include the color-preserve clause (keep the original palette, do not desaturate) AND the full re-render clause. Both get beautified. Any image is eligible — never decline a source just because it is already in color.
4. **Use the target ratio.** Default to 16:9 so the cartoon frame is ready for the later animation stage. If the user explicitly asks for 9:16, another ratio, or the original ratio, use that instead. Do not ask about animation in this stage.
5. **Disclose only Stage 1 credits and confirm — in the same reply as the chip panel**: "这是[彩色画/黑白线稿/照片]，将转换成[所选风格]，保留[主体与关键元素]并美化。本次只生成卡通图，约 5–10 积分；不会自动重试，不满意可以由你点重做。" Fill the brackets from the actual source and user's style choice. Wait for a yes or a card submission. Never mention animation, video credits or later steps here.

### Step 1 — Cartoonize + beautify (ImageGen)

1. Load schema: `ToolSearch({ tool_names: ["ImageGen"] })`.
2. Invoke via `DeferExecuteTool`:
   - `prompt`: style prompt built from the **selected IMAGE chips** (English fragments from the embedded chip library, assembled with the template in "Embedded chip library") + any custom chat description + the **full re-render / no-passthrough clause** (new polished digital illustration, remove paper & photo texture, add background + lighting + detail, recompose for the target ratio without cutting off the subject) + colorization clause (mandatory for B&W) or color-preserve clause (for color sources) + child-safety guardrail. Custom text overrides conflicting preset fragments. Style groups are exclusive; mood/background chips stack.
   - `images`: `[source_image_path]`
   - `name`: short file name (≤7 CJK chars / 5 words)
   - `output_dir`: `<workspace>/generated-images`
   - `aspect_ratio`: **`16:9` by default**; use `9:16` or another value only when the user explicitly requests it. This intentional reshaping prevents a square default and avoids ratio-mismatch retries.
   - Do NOT set `model`.
3. **Self-check the result (mandatory, hard rule 12):** inspect it, but **never auto-retry**. A ratio difference is expected; if it is still a passthrough/cleanup copy or obviously cut off, deliver it with a brief honest note and let the user choose **不满意，重做**.
4. Capture the returned image path → the cartoon image.
5. **Deliver with `present_files` and wait for it to return, then render the gate (Step 1.5).** Do not call VideoGen.

### Step 1.5 — Confirmation gate (mandatory — a two-button card)

Render `templates/gate-options.html` **after** `present_files` returns (replace `__MEDIA_SRC__` with the delivered image path) — two big buttons, nothing else:

- **不满意，重做** → the card sends 「选项 1：不满意，重做…」 → render `templates/panel-image.html` again (defaults pre-selected); after the user picks, return to Step 1 and regenerate.
- **满意，做动画** → the card sends 「选项 2：满意，做动画…」 → in the **same reply** render `templates/panel-animation.html` (camera 推近 preselected; no character action preselected); after the user picks, follow the `方式=` route in Step 2.

A reply with only "满意吗？" or a typed question when a card tool exists is a rule violation. If no widget tool exists, fall back to exactly two short lines plus「回复 1 或 2 就行」. If the user types a custom change request instead of tapping, treat it as **选项 1：不满意，重做** and apply that request directly. Wait for an explicit answer; never enter Stage 2 on silence.

### Step 2 — Animate (local light motion OR VideoGen)

Run only after the user picks **选项 2：满意，做动画**. In the **same reply** as acknowledging that choice, render `templates/panel-animation.html` via the interactive widget tool. Only the ANIMATION card is shown here — never the IMAGE card.

1. **Disclose both routes in the same reply as the ANIMATION card**: "只选镜头＝本地轻动效，**0 视频积分**，通常几秒完成；选了动作、表情、场景或特效＝AI 角色表演，约 **50–100 积分 / 5 秒**，需要 1–3 分钟。" The card enforces: primary action single (or none), expression/part actions max 2 (stackable), scene max 2, FX max 2, camera single, plus a conflict table that blocks contradictory pairs. It sends `选好了动画效果：方式=…；主要动作=…；表情动作=…；场景=…；特效=…；镜头=…` back. If the user types a custom motion description, honor it with top priority and route by whether it requires character/scene performance (AI) or only camera motion (local); never force them back into the card.

2. **Route strictly by the submitted `方式=`** — never override it:
   - `本地轻动效（0 视频积分）` → go to **2L**. Do NOT load or call VideoGen.
   - `AI 角色表演（约 50–100 积分 / 5 秒）` → go to **2A**.

3. **Camera codes for `scripts/make_motion.py`** (deterministic 2D transforms, not true 3D): `推近`→`push_in`, `拉远`→`pull_out`, `平移`→`pan_left`, `旋转`→`rotate`, `轻晃`→`shake`, `不运镜`→`none`. Supported cards were deliberately limited to these six; 环绕/俯冲/定格 are not offered because they cannot be guaranteed locally.

#### 2L — Local light motion (no VideoGen, 0 video credits)

1. Input is the approved cartoon image. Use the submitted camera code. Run the bundled script from the skill directory:
   ```bash
   python scripts/make_motion.py --input "<approved_cartoon_image>" --output "<workspace>/generated-videos/<name>.mp4" --camera "<camera_code>" --duration 5
   ```
   The script uses Pillow + FFmpeg (`imageio_ffmpeg` fallback), outputs a 24 fps H.264 MP4, preserves aspect ratio at up to 1280 px long side, and is **silent** (no audio track).
2. This path does **only** camera motion: push-in, pull-out, pan, subtle rotation, light shake or none. It does **not** make characters wave, jump, turn or speak. Never describe it as character animation.
3. If the script fails because Pillow/FFmpeg is unavailable, report the error. **Do NOT silently fall back to VideoGen** — that would spend credits the user did not approve.
4. Deliver the MP4 with `present_files`. Local processing normally takes seconds.

#### 2A — AI character performance (VideoGen once, then local camera bake)

1. **ALWAYS compress the first frame — unconditionally, no matter the file size.** Locally (no credits) re-encode the approved cartoon image to a ≤1200 px-wide JPEG:
   ```bash
   FFMPEG=$(python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")
   "$FFMPEG" -y -i "<cartoon_image_path>" -vf "scale=1200:-1" -q:v 3 "<cartoon_image_compressed>.jpg"
   ```
   Use the compressed `.jpg` as `first_frame`. **Never pass the raw ImageGen PNG**, even if it is under 5 MB — a 4.25 MB PNG was confirmed to crash VideoGen with `Maximum call stack size exceeded`, while its 1200 px / 140 KB JPEG version generated successfully. Do not skip this step based on file size.
2. Load schema: `ToolSearch({ tool_names: ["VideoGen"] })`.
3. Invoke via `DeferExecuteTool` **once**:
   - `prompt`: built ONLY from the selected primary action (0 or 1), the up-to-2 expression/part actions, the up-to-2 scenes and the up-to-2 FX (English fragments from the embedded chip library) + any custom non-camera description + the animation prompt template + child-safety guardrail. Keep the hierarchy explicit: one dominant whole-body action, expression/part actions as clearly secondary accents. **Do NOT put the selected camera move or any unselected default in the VideoGen prompt. DO include the mandatory `Static locked-off camera — no camera movement, no zoom, no pan, no rotation` line from the template** — without it the video model often adds its own push-in, which cancels the locally baked pull-out and makes the chosen camera look ineffective. Camera is baked locally in step 5.
   - `first_frame`: the ALWAYS-compressed 1200 px JPEG from step 1 (never the raw PNG).
   - `duration`: `5` by default.
   - `aspect_ratio`: OMIT — inherits frame ratio.
   - `generate_audio`: **OMIT by default** (default model produces native audio and rejects explicit audio control).
   - `name`: short file name.
   - `output_dir`: `<workspace>/generated-videos`.
   - Do NOT set `model`. Do NOT combine `reference_*` with `first_frame`.
4. Capture the returned video path. Generation takes 1–3 minutes — tell the user. **Do not auto-retry a failed paid VideoGen call without the user's confirmation.**
5. **Bake the selected camera locally**: if camera is not `不运镜`/`none`, run the same script with the generated MP4 as input (it preserves the video's audio):
   ```bash
   python scripts/make_motion.py --input "<generated_video>" --output "<workspace>/generated-videos/<name>_camera.mp4" --camera "<camera_code>" --duration 5
   ```
   Deliver the camera-baked MP4. If this local step fails, deliver the original video and say plainly that the camera effect was not applied. Do not claim the camera worked if it was not baked.

### Step 3 — Deliver + post-delivery gate

FIRST call `present_files` with the finished video and WAIT for it to return. THEN render `templates/gate-video.html` via the interactive widget tool (replace `__MEDIA_SRC__` with the video path) — two separate calls, card never before the file, never end the flow at "done". No narration between them. The card offers six options and sends back 「选项 N：…」. Route strictly by the returned option; do not fall back to a plain text list.

1. **不满意，重新选效果** → in the same reply, render `templates/panel-animation.html` again. The user re-picks (or taps generate with defaults) and the animation is regenerated. **Credit rule:** if the previous clip was the 本地轻动效 route, redoing stays 0 video credits; if it was the AI 角色表演 route, redoing calls VideoGen again and costs ~50–100 credits — the card already states this, so a tap counts as consent. Never redo a paid AI clip on silence.
2. **就这样，完成** → end the flow. No extra tool call.
3. **转成 GIF** → run the local export script (0 video credits):
   ```bash
   python scripts/export_video.py --input "<video>" --output "<workspace>/generated-videos/<name>.gif" --mode gif --width 480
   ```
   Deliver the GIF with `present_files`.
4. **压缩视频** → same script, `--mode compress --width 720`; deliver the smaller MP4.
5. **改成竖版 9:16** → same script, `--mode vertical`; produces a 720×1280 MP4 with a blurred background fill (whole frame kept, no cropping of the subject). Deliver it.
6. **截一张封面图** → same script, `--mode cover`; delivers a PNG still from the middle of the clip.

All four export modes are local FFmpeg — 0 video credits, usually seconds. If `export_video.py` fails (missing Pillow/FFmpeg or encoding error), report the error honestly; do NOT quietly call VideoGen to "make up for it". Do not claim an export succeeded unless the output file exists.

**After any post-delivery option is handled, deliver the export file with `present_files`, wait, then render `templates/gate-video.html` again** (replace `__MEDIA_SRC__`) so the user can pick another action or finish — except 【就这样，完成】, which ends the flow.

## Defaults (user can override)

| Parameter | Default | Override when user says |
|---|---|---|
| Cartoonize | **ON — cartoonize + beautify (B&W colorized, color sources keep their colors)** | "don't change it, just animate" |
| Cartoon style | 童趣彩色卡通 / playful color cartoon | names a style or gives a custom description |
| Stage 1 output ratio | **16:9** (animation-ready) | asks for 9:16 / another ratio / original ratio |
| Stage 1 gate | **ON — stop and show exactly 2 options (不满意重做 / 满意做动画)** | never skipped |
| Stage 1 self-check | **INSPECT ONLY — NO auto-retry; 0 extra credits** | user clicks 不满意，重做 |
| Animation route | **本地轻动效 = 0 视频积分** when no action / expression / scene / FX is selected; **AI 角色表演 = 50–100 积分 / 5 秒** only when one is selected | user's card choice / custom description |
| Primary action (whole-body) | none; max 1, single-select, when AI route is used | names one action |
| Expression / part action | none; max 2, stacks on the primary action | names one or two (眨眼、挥手、点头…) |
| Scene / FX | none; max 2 each, AI route only | names up to 2 scenes / 2 FX |
| Camera | 推近 (single choice; baked locally, guaranteed for the six listed moves) | 拉远 / 平移 / 旋转 / 轻晃 / 不运镜 |
| Video duration | 5 s | gives a duration |
| Video ratio | inherit from the approved frame (normally 16:9) | asks for 9:16 / 16:9 |
| Audio | local clips silent; AI calls **omit `generate_audio`** — model produces native audio | explicitly asks for 声音/配乐 or 安静 |
| First frame size | **AI route only: ALWAYS compress to ≤1200 px-wide JPEG** before every VideoGen call, regardless of file size | never skipped before VideoGen; never skip based on file size |
| Prompt chips | **ON — show panel before every generation**; Image defaults pre-selected, Animation camera only | never skipped |
| Model | first compatible | names a model |

## Handling errors

- **Tool not found / schema load fails**: re-run `ToolSearch` with the exact tool name; do not guess parameters.
- **Unsupported value rejected**: adjust and retry; never drop the user's reference image.
- **`generate_audio` rejected**: drop the parameter and retry (the video still gets native audio).
- **`Maximum call stack size exceeded` from VideoGen**: the raw/large PNG is the cause. Compress the frame to a 1200 px JPEG (step 1) and retry with the compressed path — this exact error was confirmed fixed that way. If it persists after compression, report honestly and do not auto-retry further.
- **First frame over 5 MB rejected**: you skipped compression — compress to a 1200 px JPEG and retry with the compressed path.
- **Local motion script fails (missing Pillow/FFmpeg or encoding error)**: report the error honestly. Do NOT silently switch to VideoGen — ask before spending credits.
- **VideoGen generation fails**: report the error honestly, do not fabricate a path, and do not auto-retry a paid call without confirmation.
- **Post-delivery export fails (gif/compress/vertical/cover)**: report the error honestly, do NOT fabricate a file or silently call VideoGen. Keep the delivered video intact.
- **Stage 1 output looks identical to the source or obviously cuts off the subject**: follow hard rule 12 — do NOT auto-retry. Deliver it with a brief honest note and let the user tap **不满意，重做**.
- **User declines the credit cost**: stop. Do not generate. Offer local light motion (0 video credits) or Stage 1 only.
- **Unsafe request**: refuse with the friendly wording in `references/child-safety.md`.

## References

- `references/child-safety.md` — mandatory guardrail + refusal wording (必读 before any generation).
- `references/cartoon-styles.md` — style library, colorization/beautification rules, prompt templates (必读 before Stage 1).
- `references/animation-prompts.md` — AI-path motion recipes, selection limits, camera table and parameter notes (必读 before Stage 2).
- `scripts/make_motion.py` — deterministic local camera motion for images (local path) and camera baking for generated videos (AI path); 0 video credits.
- `scripts/export_video.py` — local zero-credit post-processing of a finished video: `gif` / `compress` / `vertical` (9:16) / `cover` (still PNG)，via FFmpeg.
- `references/prompt-chips.md` — duplicate backup of the chip library (the full library is embedded at the end of this file — use the embedded one; never print it into chat).
- `templates/gate-options.html` — two-button gate card (不满意，重做 / 满意，做动画) with an inline preview of the generated cartoon (`__MEDIA_SRC__`). Render via the interactive widget tool, replacing `__MEDIA_SRC__` with the delivered image path.
- `templates/panel-image.html` — IMAGE chip card (37 chips, image defaults pre-selected)。Render verbatim.
- `templates/panel-animation.html` — ANIMATION chip card (49 chips + conflict table; primary action single, expression/part actions max 2, scene/FX max 2, camera single; only camera 推近 preselected)。Render verbatim.
- `templates/gate-video.html` — post-delivery six-button gate (不满意重做 / 满意完成 / 转 GIF / 压缩视频 / 竖版 9:16 / 截封面) with an inline video preview (`__MEDIA_SRC__`). Render after the delivered video, replacing `__MEDIA_SRC__` with the video path.
- All four templates call `sendPrompt(...)` on tap — the returned 「选好了…」/「选项 1」…「选项 6」 message is the user's answer.
- The two chip cards hold selection state in JS as the single source of truth, repaint their chips from that state via `btn.parentElement`, show a live 「已选：…」 summary, enforce selection limits, and send only the actual picks. **Render them verbatim — do not rewrite their `<script>` blocks**; a rewritten/omitted script, or any global-scope DOM query, is what caused picks to be lost.

---

## Embedded chip library（内嵌词库 — 只用来拼英文 prompt）

> **⚠️ 这段词库只供你拼 ImageGen / VideoGen 的英文 prompt，绝对禁止把它整段输出到聊天。** 给用户的选择永远用 `templates/` 里的卡片模板渲染（见 "Clickable cards"）。

### Stage 1 — IMAGE panel

Show before every ImageGen call. **默认选中：`童趣绘本` + `明亮` + `蓝天白云`。**

**风格（单选，默认 童趣绘本）**
- 童趣绘本（默认） = Playful children's storybook cartoon style, soft rounded shapes, gentle shading
- 日系动漫 = Japanese anime style, clean cel shading, vibrant colors, expressive eyes
- Q版卡通 = Chibi kawaii style, oversized head, small body, rounded shapes
- 美式卡通 = Western animation cartoon style, bold outlines, smooth shapes, warm palette
- 皮克斯3D = 3D animated film style, Pixar-like, soft subsurface shading, friendly rounded forms
- 黏土定格 = Claymation stop-motion style, handcrafted clay texture, soft lighting
- 水彩手绘 = Watercolor illustration style, soft washed colors, visible paper texture
- 漫画风 = Comic book style, bold ink outlines, halftone shading, saturated colors
- 像素风 = Pixel art style, retro 8-bit game look, crisp blocks
- 油画风 = Oil painting style, rich expressive brushwork, warm tones
- 中国水墨 = Chinese ink wash painting style, elegant brush strokes, soft gradients
- 低多边形 = Low-poly geometric style, flat polygonal facets, modern look

**氛围（多选，默认 明亮）**
- 唯美 = beautiful and aesthetic
- 梦幻 = dreamy and ethereal
- 可爱 = kawaii and cute
- 暖心 = warm and cozy
- 清新 = fresh and clean
- 节日喜庆 = festive and cheerful
- 酷炫 = cool and dynamic
- 神秘 = mysterious and magical
- 明亮（默认） = bright and vibrant
- 柔和 = soft and gentle
- 童话 = fairy-tale storybook feel
- 温馨 = heartwarming and tender
- 活泼 = lively and playful
- 安静 = calm and serene
- 复古 = vintage and nostalgic

**背景（多选，默认 蓝天白云）**
- 蓝天白云（默认） = blue sky with white clouds
- 星空 = starry night sky
- 糖果世界 = candy-colored fantasy world
- 森林 = lush green forest
- 海边 = seaside with waves
- 花园 = blooming flower garden
- 太空 = outer space with planets
- 雪山 = snowy mountains
- 城市 = cheerful little town
- 彩虹 = rainbow in the background

**IMAGE 拼装模板**
```
Restyle image 1 into [STYLE fragment]. [MOOD fragments joined by ", "]. [BACKGROUND fragments joined by ", "]. Keep the subject, identity and key visual elements of image 1, but recompose the scene for the target [ASPECT RATIO] output without cutting off the subject or important content. Remove the paper texture, photo background and hand-drawn marker strokes — a brand-new polished digital illustration, not a cleanup copy of the original. [COLORIZE CLAUSE if source is B&W/line art/doodle; COLOR-PRESERVE CLAUSE if source is already color] Add a tasteful background, soft lighting and beautifying details. Only the art style changes — the subject stays the same. [USER FREE TEXT — top priority; override conflicting preset fragments] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```
- 黑白来源的 COLORIZE CLAUSE：`Colorize the black-and-white line art into rich, vibrant, cheerful colors. Fill in natural colors for every element (sky, grass, characters, objects). Add a soft colorful background, gentle lighting and shading, and tasteful decorative details. Do not leave any area uncolored or grayscale.`
- 彩色来源的 COLOR-PRESERVE CLAUSE：`Keep the original color family and palette of image 1 — do not convert it to black and white or grayscale — but fully re-render it as a new polished digital illustration in the target style. Remove the white paper background, photo background, shadows and hand-drawn marker strokes of the original. Enhance the colors to be vivid and harmonious, and add a tasteful background, soft lighting, shading and decorative details. Recompose for the target aspect ratio without cutting off the subject or important content.`

### Stage 2 — ANIMATION panel

Show after the user picks 【2 满意，做动画】. **No action, scene or FX is preselected; only camera `推近` is preselected.** Leaving the defaults means `方式=本地轻动效（0 视频积分）`. Selecting any action, expression, scene or FX switches the route to `方式=AI 角色表演`.

**主要动作（全身大动作，单选，最多 1 个；不选＝不做角色表演）**
- 跳跃 = the character jumps up and down playfully
- 奔跑 = the character runs forward energetically
- 跳舞 = the character dances rhythmically
- 转身 = the character turns around playfully
- 伸懒腰 = the character stretches lazily
- 打滚 = the character rolls around playfully
- 翻跟头 = the character does a playful somersault
- 吃东西 = the character happily eats something
- 睡觉 = the character falls asleep peacefully
- 起床 = the character wakes up and stretches

**表情动作（含局部动作，多选，最多 2 个，可叠加在主要动作上；AI 路线）**
- 挥手 = the character waves hello
- 打招呼 = the character greets with a big smile
- 拍手 = the character claps hands happily
- 眨眼 = the character blinks
- 点头 = the character nods cheerfully
- 大笑 = the character laughs happily
- 唱歌 = the character sings happily
- 做鬼脸 = the character makes a silly face
- 挥动翅膀 = the character flaps its wings
- 摇尾巴 = the character wags its tail

**场景（多选，最多 2 个；AI 路线）**
- 彩虹发光 = the rainbow glows softly
- 云朵飘 = white clouds drift slowly
- 星星闪 = stars twinkle
- 泡泡飞 = colorful bubbles float around
- 花瓣飘 = flower petals flutter down
- 花草摇 = flowers and grass sway gently
- 太阳微笑 = the sun smiles brightly
- 月亮升起 = the moon rises slowly
- 下雪 = gentle snow falls
- 下雨 = soft rain falls
- 落叶飘 = autumn leaves drift down
- 萤火虫 = fireflies glow and float
- 海浪拍岸 = gentle waves roll in
- 烟雾缭绕 = soft mist drifts around
- 极光 = northern lights shimmer

**特效（多选，最多 2 个；AI 路线）**
- 魔法粒子 = magical sparkles swirl around
- 光斑 = soft bokeh lights float
- 闪光 = twinkling highlights appear
- 烟雾 = gentle mist drifts
- 爱心飘 = little hearts float up
- 星光轨迹 = sparkling star trails
- 彩色纸屑 = colorful confetti falls
- 光环 = a soft glowing halo appears

**镜头（单选，最多 1 个；本地脚本确定性执行，不写进 VideoGen prompt）**
- 推近 → `push_in`
- 拉远 → `pull_out`
- 平移 → `pan_left`
- 旋转 → `rotate`
- 轻晃 → `shake`
- 不运镜 → `none`（AI 路线跳过镜头烘焙；本地路线输出静止画面）

> 环绕、俯冲、定格已从卡片移除：它们不能由本地 2D 脚本保证，也不再让模型假装修正。

**冲突表（卡片内置，后选的冲突词会被直接拦下并提示；此处并列仅供写提示词时判断主次）**
- 睡觉 ✗ 全部表情动作（挥手、打招呼、拍手、眨眼、点头、大笑、唱歌、做鬼脸、挥动翅膀、摇尾巴）
- 吃东西 ✗ 唱歌、大笑、做鬼脸
- 打滚 ✗ 挥手、打招呼、拍手；翻跟头 ✗ 挥手、打招呼、拍手
- 挥手 ✗ 打招呼 ✗ 拍手（手部动作互斥）
- 唱歌 ✗ 大笑
- 下雪 ✗ 下雨；太阳微笑 ✗ 下雨、下雪、月亮升起
- 烟雾 ✗ 烟雾缭绕

**AI 路线 ANIMATION 拼装模板（仅角色表演；不含镜头）**
```
Animate image 1 with [ONE PRIMARY ACTION fragment]. [UP TO 2 EXPRESSION/PART fragments, worded as secondary accents: "while ..."]. [UP TO 2 SCENE fragments]. [UP TO 2 FX fragments]. Make the single main action clear and expressive; expression/part actions are small secondary accents that must never replace or dilute the main action; supporting elements move naturally without adding any new action. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. Static locked-off camera — no camera movement, no zoom, no pan, no rotation; the camera move is baked locally after generation. [USER FREE TEXT — top priority; do not override the camera, which is baked locally] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

### 极简文本兜底（仅当环境既无交互卡片组件、也无选项弹窗工具时）

**禁止输出编号长表。** 只给两个短选项，让用户回复 1 或 2：

两个选项门（图出完后）：
```
这张卡通图满意吗？
1 不满意，重做   ｜   2 满意，做动画
回复 1 或 2 就行，不用打字。
```

IMAGE 面板（首轮）：
```
想用什么风格？
1 用默认风格直接生成（童趣绘本 + 明亮 + 蓝天白云）
2 我要换风格
回复 1 或 2 就行，不用打字。
```
只有用户回复 2 / 换风格 时，才给紧凑分组词表（3 行、默认标（默认））：
```
风格（选一个）：童趣绘本（默认） 日系动漫 Q版卡通 美式卡通 皮克斯3D 黏土定格 水彩手绘 漫画风 像素风 油画风 中国水墨 低多边形
氛围（可多选）：明亮（默认） 唯美 梦幻 可爱 暖心 清新 节日喜庆 酷炫 神秘 柔和 童话 温馨 活泼 安静 复古
背景（可多选）：蓝天白云（默认） 星空 糖果世界 森林 海边 花园 太空 雪山 城市 彩虹
```

ANIMATION 面板（点【满意，做动画】后）：
```
想让它怎么动？
1 本地轻动效：镜头推近，0 视频积分，几秒完成
2 AI 角色表演：主要动作 1 个（可不选）＋表情动作最多 2 个＋场景/特效各最多 2 个＋1 个镜头，约 50–100 积分 / 5 秒
回复 1 或 2 就行，不用打字。
```
用户回复 2 时，才给紧凑分组词表（主要动作单选 / 表情动作最多 2 / 场景最多 2 / 特效最多 2 / 镜头单选，不标默认动作；镜头为推近、拉远、平移、旋转、轻晃、不运镜；互斥组合直接拦下）。

> 正常路径不是这段文字 — 正常路径永远是用 `templates/` 里的卡片模板渲染可点击卡片。这段只在完全没有交互能力时兜底，且同样不许出现 1…50 的编号长列表。

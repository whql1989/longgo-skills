---
name: image-to-cartoon-animation
display_name: 神笔
display_name_en: MagicBrush
description: "MagicBrush (by LongGo) — Turn any user-provided image — a child's drawing, a black-and-white sketch, a color illustration, a photo or a screenshot — into a colorful cartoon image first, then into a lively animation. This skill should be used when the user uploads/provides an image and asks to convert it to a cartoon/anime/illustration/chibi style, to colorize a black-and-white drawing, or to make an image move/animate/into a video. It orchestrates the ImageGen tool (image-to-image cartoonization: colorizes black-and-white sources, keeps the colors of color sources, and beautifies every image) and the VideoGen tool (first-frame animation). The pipeline is two-stage and gated: generate the cartoon image, show it to the user for confirmation, then animate only after the user approves and describes the motion. Anyone may use it — children and adults alike."
description_zh: "神笔（龍行出品）——把用户提供的任意图片——小朋友自己画的画、黑白线稿、彩色插画、照片、截图都可以——先转成卡通图（黑白画自动上色，彩色图保留原色并美化），确认满意后再做成会动的动画。适用于『转卡通/动漫/插画/漫画/黏土/手绘风』『给黑白画上色』『把彩色照片/插画转成动漫并动起来』『让图片动起来/生成动画』等场景。技能编排 ImageGen（图生图卡通化+美化）与 VideoGen（首帧生成动画），采用两阶段确认流程：先出卡通图给用户确认，用户满意并给出动画描述后才生成视频。不严格区分用户，小朋友和成人都能用。"
description_en: "MagicBrush by LongGo — Convert any user-provided image (a child's drawing, black-and-white sketch, color illustration, photo or screenshot) into a colorful cartoon image, confirm it with the user, then animate it into a short video via ImageGen and VideoGen. Two-stage gated pipeline: colorize black-and-white sources, preserve colors of color sources, and beautify every image. For kids and adults alike."
version: 1.8.2
author: wanghaoqinglong
examples_zh: ["上传孩子的黑白画，转成彩色卡通图，我确认后再做成动画", "把这张彩色照片转成动漫风格，再做成会动的视频", "上传宠物照片，转成 Q 版卡通再做成带粒子特效的动画"]
examples_en: ["Upload a child's black-and-white drawing, turn it into a colorful cartoon, then animate it after I confirm", "Turn this color photo into anime style, then make it move as a short video", "Upload a pet photo, restyle to chibi, then animate with floating particles"]
agent_created: true
---

# Image to Cartoon & Animation

## Overview

Turn **any** static image — a **child's own drawing**, a black-and-white sketch, a color illustration, a photo or even a screenshot — into a colorful cartoon, then into a lively animation. **No restriction to black-and-white art: full-color images are welcome too.** The skill does **not** generate media itself — it orchestrates two built-in platform tools:

- **Stage 1 — Cartoonize + beautify**: `ImageGen` (image-to-image) restyles the image into a chosen cartoon style, **adds color if the source is black-and-white or line art**, **keeps the original colors if the source is already color**, and beautifies it (background, lighting, detail).
- **Stage 2 — Animate**: `VideoGen` (first-frame animation) turns the approved cartoon image into a short moving clip with rich motion and cheerful audio.

Both tools are **deferred tools**: load their schema with `ToolSearch`, then invoke with `DeferExecuteTool`. Never call them by name directly.

### Clickable cards — never dump a numbered wall of text (MANDATORY)

Children who cannot type use tappable cards and must not be forced to type. Users who can type may describe their own style or motion directly in chat; custom text takes priority over presets. **Every preset choice point is a tappable card, not a typed list.** Three ready-made card templates ship with this skill (in `templates/`, HTML fragments, self-contained CSS + JS):

| Choice point | Template | What it renders |
|---|---|---|
| Two-option gate (after the cartoon image) | `templates/gate-options.html` | Two big buttons: **不满意，重做** / **满意，做动画** |
| IMAGE panel (Stage 1) | `templates/panel-image.html` | 37 clickable chips (12 styles · 15 moods · 10 backgrounds), defaults pre-selected |
| ANIMATION panel (Stage 2) | `templates/panel-animation.html` | 51 clickable chips (20 actions · 15 scenes · 8 FX · 8 camera), defaults pre-selected |

Each template's buttons call `sendPrompt(...)`, which sends the user's pick back to you as a normal user message. When you receive a message that starts with 「选好了…」/「选项 1」/「选项 2」, that IS the user's answer — act on it directly, never ask them to confirm again.

**The two chip cards keep their selection state in JS as the SINGLE SOURCE OF TRUTH, show a live 「已选：…」 summary, and send ONLY the chips actually selected.** Every tap updates the state, then repaints that group's chips from the state using the button's `parentElement` — no global `document` or `getRootNode()` queries, which cannot see the widget's sandboxed DOM. Tapping a custom (non-default) chip automatically clears that group's pre-selected defaults, so a submitted list never mixes recommended defaults with the user's own picks. The submitted 「选好了…」 text ends with "只使用上面列出的…不要添加未列出的默认…": **honor it literally.** Never add back default chips that are absent from the message, never reinterpret them ("convert 挥手 into window blinking"), and never silently substitute your own recommended set.

**Rendering priority — follow in order, stop at the first one that exists in your toolset:**

1. **Interactive HTML/card widget tool** (e.g. `show_widget`, `render_widget`, any tool that renders interactive HTML in chat). **Read the matching template file and pass its content verbatim as the widget HTML — do not retype, shorten or restyle it.** This is the normal path for all three choice points. If the tool exists, you MUST use it; outputting a text list instead is a rule violation.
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

1. **Disclose only the CURRENT stage's credit cost BEFORE generating, and get the user's go-ahead.** Stage 1 costs ~5–10 credits/image; disclose Stage 2 cost only when the user chooses to animate. Never mention animation, video credits or later steps in the Stage 1 intake/reply. Never generate on silence.
2. **CHILD SAFETY IS NON-NEGOTIABLE.** Append the mandatory guardrail from `references/child-safety.md` to EVERY ImageGen and VideoGen prompt, for every user. Refuse unsafe requests with a friendly message.
3. **ALWAYS cartoonize and beautify first (Stage 1) — any image, black-and-white or color.** The default is the full two-stage pipeline. Do NOT animate the raw upload directly. Black-and-white / line-art / doodle sources MUST be colorized and never returned uncolored; already-color sources keep their own colors — never desaturate or force-recolor them. Exception: only when the user explicitly says "don't change it, just animate my original".
4. **STAGE 1 MUST BE CONFIRMED BEFORE STAGE 2 — TWO-BUTTON CARD BY DEFAULT, CUSTOM TEXT ALLOWED.** After generating the cartoon image, stop, show it, and render `templates/gate-options.html` (two big tappable buttons): **不满意，重做**（→ IMAGE chip card, regenerate after the pick）/ **满意，做动画**（→ ANIMATION chip card in the same reply, generate after the pick）. Tapping is the default path; users may also type a custom request instead of tapping.
5. **Never guess a model id.** Omit `model` unless the user names one.
6. **One image per ImageGen call; one video per VideoGen call.** Independent images = parallel calls.
7. **Audio: omit `generate_audio` by default.** The default model produces native audio automatically and rejects explicit audio control. Only set it (with a supporting model) when the user explicitly asks for sound or silence.
8. **Deliver with `present_files`** — the cartoon image at Stage 1, the video at Stage 2.
9. **The Stage 1 first frame MUST be ≤5 MB.** ImageGen PNGs are often 6–10 MB, but VideoGen rejects any `first_frame` larger than 5 MB. Before calling VideoGen, check the size; if over 5 MB, compress locally (no credits) to a ≤1200 px-wide JPEG and use that file. Never send an oversized frame.
10. **EVERY PRESET CHOICE IS A TAPPABLE CARD — NEVER A NUMBERED TEXT LIST.** Use the card templates in `templates/` via the interactive widget tool: the first reply after receiving an image renders `templates/panel-image.html` (same message as the Stage 1 credit disclosure); the gate renders `templates/gate-options.html`; after option 2 the same reply renders `templates/panel-animation.html`. Follow the rendering priority in "Clickable cards" (widget → option-picker → minimal two-choice text fallback). **Printing the embedded chip library or a 1…50 numbered list into chat is a rule violation.** A 「选好了…」/「选项 1」/「选项 2」 message from the card is the user's answer — act on it directly. Defaults are pre-selected; select-and-generate is valid. Map selected chips to English fragments before calling the tool.
11. **NO PASSTHROUGH — Stage 1 MUST visibly restyle the image.** The output must be a new, polished digital illustration in the chosen style: re-rendered lines and colors, paper/photo texture removed, background + lighting + details added. Keeping the source's white paper background, marker strokes or exact original look is a failure — regenerate with stronger wording instead of delivering a cleaned copy. **Use the target output ratio, default 16:9; recompose the scene without cutting off the subject or important content.**
12. **SELF-CHECK STAGE 1 RESULT — AUTO-RETRY AT MOST ONCE, ONLY FOR REAL FAILURES.** After ImageGen returns, check (a) whether it is still just the original cleaned up (paper/photo background, marker strokes, unchanged medium), or (b) whether the subject/important content is obviously cut off. Do NOT retry merely because the output ratio differs from the source: the default 16:9 output is intentional. Regenerate ONCE with stronger re-render/recomposition wording. Disclose upfront that a failed self-check may trigger 1 auto-retry (~5–10 extra credits). Never auto-retry more than once; if the retry still fails, deliver the better image and say so honestly.
13. **CUSTOM TEXT IN CHAT IS ALWAYS ALLOWED AND HAS TOP PRIORITY.** At both Stage 1 and Stage 2, if the user types a description instead of tapping chips, use that description directly. Selected chips may supplement it only when they do not conflict. If the user's text conflicts with defaults or selected chips, the user's text wins. Never force the user back into the card or require them to select chips after giving a custom description.
14. **THE SUBMITTED CHIP LIST IS AUTHORITATIVE — NEVER RESTORE DEFAULTS.** When a 「选好了…」 message arrives, build the prompt using ONLY the words listed in it. Do not add the card's default chips back, do not "adapt" an unsuitable default action to another subject, and do not replace a short list with your own recommendation. If the list says 「未指定，用推荐效果」, then and only then use the recommended defaults. The card already clears a group's defaults when the user taps a custom chip — respect that.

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
5. **Disclose only Stage 1 credits and confirm — in the same reply as the chip panel**: "这是[彩色画/黑白线稿/照片]，将转换成[所选风格]，保留[主体与关键元素]并美化。本次只生成卡通图，约 5–10 积分；如果结果只是原图清理版或主体被截断，会自动重试 1 次，最多多 5–10 积分。" Fill the brackets from the actual source and user's style choice. Wait for a yes or a card submission. Never mention animation, video credits or later steps here.

### Step 1 — Cartoonize + beautify (ImageGen)

1. Load schema: `ToolSearch({ tool_names: ["ImageGen"] })`.
2. Invoke via `DeferExecuteTool`:
   - `prompt`: style prompt built from the **selected IMAGE chips** (English fragments from the embedded chip library, assembled with the template in "Embedded chip library") + any custom chat description + the **full re-render / no-passthrough clause** (new polished digital illustration, remove paper & photo texture, add background + lighting + detail, recompose for the target ratio without cutting off the subject) + colorization clause (mandatory for B&W) or color-preserve clause (for color sources) + child-safety guardrail. Custom text overrides conflicting preset fragments. Style groups are exclusive; mood/background chips stack.
   - `images`: `[source_image_path]`
   - `name`: short file name (≤7 CJK chars / 5 words)
   - `output_dir`: `<workspace>/generated-images`
   - `aspect_ratio`: **`16:9` by default**; use `9:16` or another value only when the user explicitly requests it. This intentional reshaping prevents a square default and avoids ratio-mismatch retries.
   - Do NOT set `model`.
3. **Self-check the result (mandatory, hard rule 12):** retry ONCE only if it is still a passthrough/cleanup copy or the subject/important content is obviously cut off. A ratio difference from the source is expected and is NOT a failure. Never more than one retry.
4. Capture the returned image path → the cartoon image.
5. **Deliver it immediately with `present_files` and STOP** — show the two-option gate (Step 1.5). Do not call VideoGen.

### Step 1.5 — Confirmation gate (mandatory — a two-button card)

Show the cartoon image and render `templates/gate-options.html` — two big buttons, nothing else:

- **不满意，重做** → the card sends 「选项 1：不满意，重做…」 → render `templates/panel-image.html` again (defaults pre-selected); after the user picks, return to Step 1 and regenerate.
- **满意，做动画** → the card sends 「选项 2：满意，做动画…」 → in the **same reply** render `templates/panel-animation.html` (defaults pre-selected); after the user picks (or taps generate with defaults), go to Step 2 and generate the video.

A reply with only "满意吗？" or a typed question when a card tool exists is a rule violation. If no widget tool exists, fall back to exactly two short lines plus「回复 1 或 2 就行」. If the user types a custom change request instead of tapping, treat it as **选项 1：不满意，重做** and apply that request directly. Wait for an explicit answer; never enter Stage 2 on silence.

### Step 2 — Animate (VideoGen)

Run only after the user picks **选项 2：满意，做动画**. In the **same reply** as acknowledging that choice, render `templates/panel-animation.html` via the interactive widget tool.

1. **Disclose the Stage 2 cost in the same reply as the ANIMATION card**: "5 秒动画约 50–100 积分，生成需要 1–3 分钟。" Then render `templates/panel-animation.html` (actions / scenes / FX / camera, defaults pre-selected). The user taps chips and taps 「用这些效果生成动画 ↗」; the card sends 「选好了动画效果：…」 back. If the user typed a custom motion description instead, use it directly; selected chips are optional and only supplement non-conflicting details. Record any selected chips and English fragments. Only the ANIMATION card is shown here — never the IMAGE card.
2. **Ensure the first frame is ≤5 MB.** Check the approved cartoon image's file size. If it exceeds 5 MB, compress it locally — this costs no credits:
   ```bash
   FFMPEG=$(python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")
   "$FFMPEG" -y -i "<cartoon_image_path>" -vf "scale=1200:-1" -q:v 3 "<cartoon_image_compressed>.jpg"
   ```
   A 6.5 MB PNG typically drops to ~180 KB. Use the compressed `.jpg` as `first_frame`. If `imageio_ffmpeg` is not installed, use any available ffmpeg binary with the same arguments. Never send an oversized frame — VideoGen rejects it.
3. Load schema: `ToolSearch({ tool_names: ["VideoGen"] })`.
4. Invoke via `DeferExecuteTool`:
   - `prompt`: motion built from the **selected ANIMATION chips** (English fragments from the embedded chip library, assembled with the animation template there) + any custom chat description + child-safety guardrail. Custom text overrides conflicting preset motion. Refer to the frame as "image 1". Aim for lively, expressive, multi-element motion — not a simple bob.
   - `first_frame`: the **approved cartoon image** from Step 1, **compressed to ≤5 MB per step 2** if needed
   - `duration`: `5` by default
   - `aspect_ratio`: OMIT — inherits frame ratio
   - `generate_audio`: **OMIT by default** (default model produces native audio and rejects explicit control)
   - `name`: short file name
   - `output_dir`: `<workspace>/generated-videos`
   - Do NOT set `model`. Do NOT combine `reference_*` with `first_frame`.
5. Capture the returned video path. Generation takes 1–3 minutes — tell the user.

### Step 3 — Deliver

Call `present_files` with the video. Keep the reply short and upbeat.

## Defaults (user can override)

| Parameter | Default | Override when user says |
|---|---|---|
| Cartoonize | **ON — cartoonize + beautify (B&W colorized, color sources keep their colors)** | "don't change it, just animate" |
| Cartoon style | 童趣彩色卡通 / playful color cartoon | names a style or gives a custom description |
| Stage 1 output ratio | **16:9** (animation-ready) | asks for 9:16 / another ratio / original ratio |
| Stage 1 gate | **ON — stop and show exactly 2 options (不满意重做 / 满意做动画)** | never skipped |
| Stage 1 self-check | **ON — auto-retry once only for passthrough or obvious subject cropping** (~5–10 extra credits) | never skipped |
| Custom description | **top priority over preset chips** | always honored at Stage 1 and Stage 2 |
| Motion | lively combo | describes a motion or names a recipe |
| Video duration | 5 s | gives a duration |
| Video ratio | inherit from the approved frame (normally 16:9) | asks for 9:16 / 16:9 |
| Audio | **omit `generate_audio`** — model produces native audio | explicitly asks for 声音/配乐 or 安静 |
| First frame size | **auto-compress to ≤5 MB** (JPEG ≤1200 px) if over limit | never skipped |
| Prompt chips | **ON — show panel before every generation** (defaults pre-selected) | never skipped |
| Model | first compatible | names a model |

## Handling errors

- **Tool not found / schema load fails**: re-run `ToolSearch` with the exact tool name; do not guess parameters.
- **Unsupported value rejected**: adjust and retry; never drop the user's reference image.
- **`generate_audio` rejected**: drop the parameter and retry (the video still gets native audio).
- **First frame over 5 MB rejected**: compress to a ≤1200 px-wide JPEG and retry with the compressed path.
- **Generation fails**: report the error honestly, do not fabricate a file path.
- **Stage 1 output looks identical to the source or obviously cuts off the subject**: follow hard rule 12 — auto-retry ONCE with stronger wording: "fully re-render as a new polished digital illustration, remove white paper background and marker strokes, add background and lighting, recompose for the target aspect ratio without cutting off the subject". Max one retry; if it still fails, deliver the better image and say so honestly. Do not retry merely because the ratio differs from the source.
- **User declines the credit cost**: stop. Do not generate. Offer to do just Stage 1.
- **Unsafe request**: refuse with the friendly wording in `references/child-safety.md`.

## References

- `references/child-safety.md` — mandatory guardrail + refusal wording (必读 before any generation).
- `references/cartoon-styles.md` — style library, colorization/beautification rules, prompt templates (必读 before Stage 1).
- `references/animation-prompts.md` — lively motion recipes + parameter notes (必读 before Stage 2).
- `references/prompt-chips.md` — duplicate backup of the chip library (the full library is embedded at the end of this file — use the embedded one; never print it into chat).
- `templates/gate-options.html` — two-button gate card (不满意，重做 / 满意，做动画)。Render verbatim via the interactive widget tool.
- `templates/panel-image.html` — IMAGE chip card (37 chips, defaults pre-selected)。Render verbatim.
- `templates/panel-animation.html` — ANIMATION chip card (51 chips, defaults pre-selected)。Render verbatim.
- All three templates call `sendPrompt(...)` on tap — the returned 「选好了…」/「选项 1」/「选项 2」 message is the user's answer.
- The two chip cards hold selection state in JS as the single source of truth, repaint their chips from that state via `btn.parentElement`, show a live 「已选：…」 summary, clear a group's defaults when a custom chip is tapped, and send only the actual picks. **Render them verbatim — do not rewrite their `<script>` blocks**; a rewritten/omitted script, or any global-scope DOM query, is what caused picks to be lost.

---

## Embedded chip library（内嵌词库 — 只用来拼英文 prompt）

> **⚠️ 这段词库只供你拼 ImageGen / VideoGen 的英文 prompt，绝对禁止把它整段输出到聊天。** 给用户的选择永远用 `templates/` 里的卡片模板渲染（见 "Clickable cards"）。**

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

Show after the user picks 【2 满意，做动画】. **默认选中：`挥手` + `眨眼` + `彩虹发光` + `魔法粒子`。**

**动作（多选，默认 挥手、眨眼）**
- 挥手（默认） = the character waves hello
- 眨眼（默认） = the character blinks
- 跳跃 = the character jumps up and down playfully
- 奔跑 = the character runs forward energetically
- 跳舞 = the character dances rhythmically
- 转身 = the character turns around playfully
- 点头 = the character nods cheerfully
- 大笑 = the character laughs happily
- 打招呼 = the character greets with a big smile
- 伸懒腰 = the character stretches lazily
- 唱歌 = the character sings happily
- 打滚 = the character rolls around playfully
- 翻跟头 = the character does a playful somersault
- 挥动翅膀 = the character flaps its wings
- 摇尾巴 = the character wags its tail
- 吃东西 = the character happily eats something
- 睡觉 = the character falls asleep peacefully
- 起床 = the character wakes up and stretches
- 做鬼脸 = the character makes a silly face
- 拍手 = the character claps hands happily

**场景（多选，默认 彩虹发光）**
- 彩虹发光（默认） = the rainbow glows softly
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

**特效（多选，默认 魔法粒子）**
- 魔法粒子（默认） = magical sparkles swirl around
- 光斑 = soft bokeh lights float
- 闪光 = twinkling highlights appear
- 烟雾 = gentle mist drifts
- 爱心飘 = little hearts float up
- 星光轨迹 = sparkling star trails
- 彩色纸屑 = colorful confetti falls
- 光环 = a soft glowing halo appears

**镜头（多选，默认不选）**
- 推近 = camera slowly pushes in
- 拉远 = camera slowly pulls back
- 环绕 = camera orbits around the subject
- 平移 = camera pans slowly sideways
- 轻晃 = subtle handheld sway
- 俯冲 = gentle camera dive
- 旋转 = slow camera rotation
- 定格 = a gentle freeze-frame beat

**ANIMATION 拼装模板**
```
Animate image 1 with [ACTION fragments], [SCENE fragments], [FX fragments], [CAMERA fragments]. Make the motion lively, expressive and rich — multiple elements moving naturally, not a simple bob. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. [USER FREE TEXT — top priority; override conflicting preset motion] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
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
1 用推荐效果直接生成（挥手 + 眨眼 + 彩虹发光 + 魔法粒子）
2 我要改效果
回复 1 或 2 就行，不用打字。
```
用户回复 2 时，才给紧凑分组词表（动作 / 场景 / 特效 / 镜头 4 行，默认标（默认））。

> 正常路径不是这段文字 — 正常路径永远是用 `templates/` 里的卡片模板渲染可点击卡片。这段只在完全没有交互能力时兜底，且同样不许出现 1…50 的编号长列表。

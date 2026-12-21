---
name: image-to-cartoon-animation
display_name: 神笔
display_name_en: MagicBrush
description: "MagicBrush (by LongGo) — Turn any user-provided image — a child's drawing, a black-and-white sketch, a color illustration, a photo or a screenshot — into a colorful cartoon image first, then into a lively animation. This skill should be used when the user uploads/provides an image and asks to convert it to a cartoon/anime/illustration/chibi style, to colorize a black-and-white drawing, or to make an image move/animate/into a video. It orchestrates the ImageGen tool (image-to-image cartoonization: colorizes black-and-white sources, keeps the colors of color sources, and beautifies every image) and the VideoGen tool (first-frame animation). The pipeline is two-stage and gated: generate the cartoon image, show it to the user for confirmation, then animate only after the user approves and describes the motion. Anyone may use it — children and adults alike."
description_zh: "神笔（龍行出品）——把用户提供的任意图片——小朋友自己画的画、黑白线稿、彩色插画、照片、截图都可以——先转成卡通图（黑白画自动上色，彩色图保留原色并美化），确认满意后再做成会动的动画。适用于『转卡通/动漫/插画/漫画/黏土/手绘风』『给黑白画上色』『把彩色照片/插画转成动漫并动起来』『让图片动起来/生成动画』等场景。技能编排 ImageGen（图生图卡通化+美化）与 VideoGen（首帧生成动画），采用两阶段确认流程：先出卡通图给用户确认，用户满意并给出动画描述后才生成视频。不严格区分用户，小朋友和成人都能用。"
description_en: "MagicBrush by LongGo — Convert any user-provided image (a child's drawing, black-and-white sketch, color illustration, photo or screenshot) into a colorful cartoon image, confirm it with the user, then animate it into a short video via ImageGen and VideoGen. Two-stage gated pipeline: colorize black-and-white sources, preserve colors of color sources, and beautify every image. For kids and adults alike."
version: 1.5.1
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

### Clickable prompt chips (mandatory — never skip)

Children often cannot type style/motion descriptions. So **before every generation**, show a chip panel and let the user tap words instead of typing. The chip library and mapping tables live in `references/prompt-chips.md`.

- **Before Stage 1** → show the **IMAGE panel** (styles / moods / backgrounds) only.
- **Before Stage 2** → show the **ANIMATION panel** (actions / scenes / FX / camera) only.
- Never show both panels at once — the pipeline is staged, one panel per stage. No tabs.
- Panels come with defaults pre-selected. The user can accept with one tap or change anything.
- Map each selected chip to its English fragment from `references/prompt-chips.md`, append the child-safety guardrail, then call the tool. Free-text descriptions still work — match them to chips and use the same fragments.

**The FIRST reply after receiving an image MUST contain the IMAGE panel — in the same message as the credit disclosure.** A reply that only says "确认开始第 1 步吗？" with no style/mood/background choices is a rule violation. If a clickable UI component is unavailable, output the panel as a plain chat list with this template (list every chip of each group from `references/prompt-chips.md`, mark defaults):

```
先选风格 / 氛围 / 背景（点选或回复编号，带（默认）的不用改）：
【风格 · 单选】1 童趣绘本（默认） 2 日系动漫 3 Q版卡通 4 美式卡通 5 皮克斯3D 6 黏土定格 7 水彩手绘 8 漫画风 9 像素风 10 油画风 11 中国水墨 12 低多边形
【氛围 · 多选】<列出 prompt-chips.md 氛围组全部词，默认项标（默认）>
【背景 · 多选】<列出 prompt-chips.md 背景组全部词，默认项标（默认）>
回复「默认」或「生成」= 用预选项开始。
```

### Two-stage gate (the most important rule)

**Never skip the confirmation gate.** The pipeline is strictly staged:

1. Upload image → **generate the colorful cartoon image**.
2. **Stop and show the cartoon image to the user.** Ask whether they are happy with it, want a different style, or want it regenerated.
3. Only after the user approves **and** provides an animation description, generate the video.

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

1. **Disclose credit cost BEFORE generating, and get the user's go-ahead.** ImageGen ~5–10 credits/image; VideoGen ~50–100 credits/5 s, 1–3 min. State which stages will run and the cost, then wait for confirmation. Never generate on silence.
2. **CHILD SAFETY IS NON-NEGOTIABLE.** Append the mandatory guardrail from `references/child-safety.md` to EVERY ImageGen and VideoGen prompt, for every user. Refuse unsafe requests with a friendly message.
3. **ALWAYS cartoonize and beautify first (Stage 1) — any image, black-and-white or color.** The default is the full two-stage pipeline. Do NOT animate the raw upload directly. Black-and-white / line-art / doodle sources MUST be colorized and never returned uncolored; already-color sources keep their own colors — never desaturate or force-recolor them. Exception: only when the user explicitly says "don't change it, just animate my original".
4. **STAGE 1 MUST BE CONFIRMED BEFORE STAGE 2.** After generating the cartoon image, stop and show it to the user. Never jump straight to video. Present three choices: 满意，继续做动画 / 换一个风格重新生成 / 再生成一张. Only proceed after the user approves and gives an animation description.
5. **Never guess a model id.** Omit `model` unless the user names one.
6. **One image per ImageGen call; one video per VideoGen call.** Independent images = parallel calls.
7. **Audio: omit `generate_audio` by default.** The default model produces native audio automatically and rejects explicit audio control. Only set it (with a supporting model) when the user explicitly asks for sound or silence.
8. **Deliver with `present_files`** — the cartoon image at Stage 1, the video at Stage 2.
9. **The Stage 1 first frame MUST be ≤5 MB.** ImageGen PNGs are often 6–10 MB, but VideoGen rejects any `first_frame` larger than 5 MB. Before calling VideoGen, check the size; if over 5 MB, compress locally (no credits) to a ≤1200 px-wide JPEG and use that file. Never send an oversized frame.
10. **THE FIRST REPLY MUST INCLUDE THE IMAGE CHIP PANEL, IN THE SAME MESSAGE AS THE CREDIT DISCLOSURE.** Before Stage 1 show the IMAGE panel; before Stage 2 show the ANIMATION panel (see `references/prompt-chips.md`). Never show both at once, never use tabs, never skip the panel just because the user did not type. If a clickable UI is unavailable, fall back to the numbered chat list template in "Clickable prompt chips" — still never skip. Defaults are pre-selected; accept-and-generate with one tap is valid. Map selected chips to English fragments before calling the tool.
11. **NO PASSTHROUGH — Stage 1 MUST visibly restyle the image.** The output must be a new, polished digital illustration in the chosen style: re-rendered lines and colors, paper/photo texture removed, background + lighting + details added. Keeping the source's white paper background, marker strokes or exact original look is a failure — regenerate with stronger wording instead of delivering a cleaned copy. **Preserve the original aspect ratio and full framing; never crop.**

## Intents & branching

| User intent | Stages to run | Notes |
|---|---|---|
| 转卡通 / 上色 / 美化 (any image — B&W or color, default first step) | Stage 1 → **confirm gate** | Always stop and show the result |
| 转卡通再做成动画 / full pipeline (default) | Stage 1 → **confirm gate** → Stage 2 | The normal path |
| 只做动画 / animate this image (explicit only) | Stage 2 only | Only when the user explicitly says to keep the image as-is |

If intent is ambiguous, default to the full gated pipeline and ask once: "先帮你转成卡通图，你满意的话再做动画，好吗？"

## Workflow

### Step 0 — Intake & confirm

1. Obtain the source image (local path / `http(s)` URL / data URL). If none, ask the user to upload one.
2. **Show the IMAGE chip panel in this reply** (styles / moods / backgrounds) from `references/prompt-chips.md`, with defaults pre-selected — see the mandatory template in "Clickable prompt chips". It must appear in the reply text, never only in your plan. Let the user tap or reply a number to choose. If the user just typed a description, match it to chips. Record the selected chips and their English fragments.
3. **Detect the source type.** Black-and-white / line art / doodle → the prompt MUST include the colorization clause; already-color image / photo / illustration → include the color-preserve clause (keep the original palette, do not desaturate) AND the full re-render clause. Both get beautified. Any image is eligible — never decline a source just because it is already in color.
4. Obtain the animation description (Stage 2). If none, wait until after the cartoon image is approved.
5. **Disclose credits and confirm — in the same reply as the chip panel**: "先转成卡通图（约 5–10 积分），你满意后再做 5 秒动画（约 50–100 积分）。先出卡通图看看？" Wait for a yes.

### Step 1 — Cartoonize + beautify (ImageGen)

1. Load schema: `ToolSearch({ tool_names: ["ImageGen"] })`.
2. Invoke via `DeferExecuteTool`:
   - `prompt`: style prompt built from the **selected IMAGE chips** (English fragments from `references/prompt-chips.md`, assembled with the template there) + any free-text detail + the **full re-render / no-passthrough clause** (new polished digital illustration, remove paper & photo texture, add background + lighting + detail, keep aspect ratio, never crop) + colorization clause (mandatory for B&W) or color-preserve clause (for color sources) + child-safety guardrail. Style groups are exclusive; mood/background chips stack.
   - `images`: `[source_image_path]`
   - `name`: short file name (≤7 CJK chars / 5 words)
   - `output_dir`: `<workspace>/generated-images`
   - Do NOT set `aspect_ratio` or `model`.
3. Capture the returned image path → the cartoon image.
4. **Deliver it immediately with `present_files` and STOP.** Do not call VideoGen.

### Step 1.5 — Confirmation gate (mandatory)

Show the cartoon image and ask the user to choose:

- **满意，继续做动画** → go to Step 2
- **换一个风格** → return to Step 1 with a different style
- **重新生成一张** → return to Step 1 with adjusted details

Wait for an explicit answer. Never enter Step 2 on silence or on "maybe".

### Step 2 — Animate (VideoGen)

Run only after the user approves the cartoon image and provides an animation description.

1. **Render the ANIMATION chip panel** (actions / scenes / FX / camera) from `references/prompt-chips.md`, with defaults pre-selected. Let the user tap to pick motions. If the user already typed a description, match it to chips. Record the selected chips and English fragments. Only the ANIMATION panel is shown here — never the IMAGE panel.
2. **Ensure the first frame is ≤5 MB.** Check the approved cartoon image's file size. If it exceeds 5 MB, compress it locally — this costs no credits:
   ```bash
   FFMPEG=$(python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())")
   "$FFMPEG" -y -i "<cartoon_image_path>" -vf "scale=1200:-1" -q:v 3 "<cartoon_image_compressed>.jpg"
   ```
   A 6.5 MB PNG typically drops to ~180 KB. Use the compressed `.jpg` as `first_frame`. If `imageio_ffmpeg` is not installed, use any available ffmpeg binary with the same arguments. Never send an oversized frame — VideoGen rejects it.
3. Load schema: `ToolSearch({ tool_names: ["VideoGen"] })`.
4. Invoke via `DeferExecuteTool`:
   - `prompt`: motion built from the **selected ANIMATION chips** (English fragments from `references/prompt-chips.md`, assembled with the template there) + any free-text detail + child-safety guardrail. Refer to the frame as "image 1". Aim for lively, expressive, multi-element motion — not a simple bob.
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
| Cartoon style | 童趣彩色卡通 / playful color cartoon | names a style |
| Stage 1 gate | **ON — always stop and confirm** | never skipped |
| Motion | lively combo | describes a motion or names a recipe |
| Video duration | 5 s | gives a duration |
| Video ratio | inherit from frame | asks for 9:16 / 16:9 |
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
- **Stage 1 output looks identical to the source (passthrough)**: do NOT deliver a cleaned copy. Regenerate with stronger wording: "fully re-render as a new polished digital illustration, remove white paper background and marker strokes, add background and lighting, keep aspect ratio, do not crop".
- **User declines the credit cost**: stop. Do not generate. Offer to do just Stage 1.
- **Unsafe request**: refuse with the friendly wording in `references/child-safety.md`.

## References

- `references/child-safety.md` — mandatory guardrail + refusal wording (必读 before any generation).
- `references/cartoon-styles.md` — style library, colorization/beautification rules, prompt templates (必读 before Stage 1).
- `references/animation-prompts.md` — lively motion recipes + parameter notes (必读 before Stage 2).
- `references/prompt-chips.md` — clickable chip library, Chinese→English mapping, default selections, panel rules (必读 before rendering any chip panel).

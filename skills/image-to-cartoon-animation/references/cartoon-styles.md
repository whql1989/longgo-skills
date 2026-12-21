# Cartoon Style Library

Preset styles for Stage 1 (ImageGen image-to-image cartoonization). Pick a style by the user's Chinese/English keyword, then fill it into the prompt template below. If the user freely describes a style not in the table, build the prompt from their description directly, keeping the same constraints.

**Stage 1 is mandatory, visibly re-renders, and beautifies every image — black-and-white and full-color alike.** Black-and-white, line-art and doodle sources MUST be colorized — never return them uncolored. Already-color sources (photos, color illustrations, screenshots) are fully supported: keep their original colors and palette, and beautify. Never desaturate a color source and never output a B&W source still in black and white unless the user explicitly asks to keep it monochrome.

**No passthrough.** The output must be a **new polished digital illustration** in the target style — not a cleaned-up copy of the source. Remove the source's paper texture, photo background, shadows and hand-drawn marker strokes; re-render the linework and colors in the style; add background, lighting, shading and decorative details. Use the target output ratio (**16:9 by default**, or the ratio explicitly requested by the user) and recompose the scene without cutting off the subject or important content. A ratio difference from the source is intentional, not a failure. If the result still looks like the original drawing (white paper background, unchanged marker medium), regenerate with stronger transformation wording instead of delivering it.

Append the mandatory child-safety guardrail from `references/child-safety.md` to every prompt generated from this file.

## Style catalog

| Key (trigger words) | 中文 | Prompt style phrase (English) | Best for |
|---|---|---|---|
| `kid` / 童趣 / 彩色卡通 / 默认 | 童趣彩色卡通 | Playful children's storybook cartoon style, bright cheerful colors, soft rounded shapes, gentle shading, clean outlines, colorful background | **Default** — children's drawings, general images |
| `anime` / 日漫 / 二次元 | 日系动漫 | Japanese anime style, clean cel shading, vibrant colors, expressive eyes, soft linework | Portraits, characters, general photos |
| `chibi` / Q版 / 卡通 | Q版卡通 | Chibi kawaii cartoon style, oversized head, small body, rounded shapes, bright pastel colors | Cute character versions, avatars |
| `western` / 美式卡通 / 迪士尼 | 美式卡通 | Western animation cartoon style, bold outlines, smooth shapes, exaggerated features, warm palette | Family-friendly, playful scenes |
| `clay` / 黏土 / 定格 | 黏土定格 | Claymation stop-motion style, handcrafted clay texture, soft lighting, tactile surface | Cute 3D-ish look, products, characters |
| `watercolor` / 水彩 / 手绘 | 水彩手绘 | Watercolor illustration style, soft washed colors, visible paper texture, loose brush strokes | Artistic, gentle, scenic |
| `lineart` / 线稿 / 黑白 | 线稿插画 | Black and white line art illustration, clean ink strokes, minimal shading, high contrast | ONLY when the user explicitly asks for monochrome line art — otherwise colorize |
| `comic` / 漫画 / 美漫 | 美漫风格 | Comic book style, bold ink outlines, halftone shading, dramatic contrast, saturated colors | Dynamic, heroic, action portraits |
| `pixar` / 皮克斯 / 3D卡通 | 3D卡通 | 3D animated film style, Pixar-like, soft subsurface shading, friendly rounded forms, cinematic lighting | Characters, storybook scenes |

## Source-type handling (any image is accepted)

The skill accepts **any image** — black-and-white and full-color alike. Pick the clause by the source type; both types get the beautification clause.

### Black-and-white / line art / doodle — colorize (mandatory)

When the source is black-and-white, line art, a pencil sketch or a child's doodle, the Stage 1 prompt MUST include:

```
Colorize the black-and-white line art into rich, vibrant, cheerful colors. Fill in natural colors for every element (sky, grass, characters, objects). Add a soft colorful background, gentle lighting and shading, and tasteful decorative details. Do not leave any area uncolored or grayscale.
```

### Already-color image / photo / illustration — keep color family, fully re-render (mandatory)

When the source is already in color (photo, color illustration, screenshot, colored drawing), the Stage 1 prompt MUST include:

```
Keep the original color family and palette of image 1 — do not convert it to black and white or grayscale — but fully re-render it as a new polished digital illustration in the target style. Remove the white paper background, photo background, shadows and hand-drawn marker strokes of the original. Enhance the colors to be vivid and harmonious, and add a tasteful background, soft lighting, shading and decorative details. Recompose for the target aspect ratio without cutting off the subject or important content.
```

Never apply the colorize clause to a color source (it can overwrite correct local colors), and never skip colorization on a B&W source. "Keep colors" means keep the hue family of the subject — it does NOT mean leave the original drawing untouched. Never turn down a request just because the image is already in color.

## Prompt template (Stage 1)

Use this exact structure. Replace `[STYLE PHRASE]` with the catalog phrase (or the user's free description), and append any user-specific detail. Include the colorization clause for B&W sources and the color-preserve clause for already-color sources. The user's custom description has top priority and overrides conflicting preset fragments.

```
Restyle image 1 into [STYLE PHRASE] — a brand-new polished digital illustration, not a cleanup copy of the original. Keep the subject, identity and key visual elements of image 1, but recompose the scene for the target [ASPECT RATIO] output without cutting off the subject or important content. Remove the paper texture, photo background and hand-drawn marker strokes. [COLORIZE CLAUSE if source is B&W/line art/doodle; COLOR-PRESERVE CLAUSE if source is already color] Add a tasteful background, soft lighting and beautifying details. Only the art style changes — the subject stays the same. [EXTRA USER DETAIL — top priority] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

Examples:

- User uploads a black-and-white child's drawing and says "转成彩色卡通":
  ```
  Restyle image 1 into Playful children's storybook cartoon style, bright cheerful colors, soft rounded shapes, gentle shading, clean outlines, colorful background — a brand-new polished digital illustration, not a cleanup copy of the original. Keep the subject, identity and key visual elements of image 1, but recompose the scene for a 16:9 output without cutting off the subject or important content. Remove the paper texture, photo background and hand-drawn marker strokes. Colorize the black-and-white line art into rich, vibrant, cheerful colors. Fill in natural colors for every element (sky, grass, characters, objects). Add a soft colorful background, gentle lighting and shading, and tasteful decorative details. Do not leave any area uncolored or grayscale. Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
  ```
- User uploads a color photo and says "转成日漫风":
  ```
  Restyle image 1 into Japanese anime style, clean cel shading, vibrant colors, expressive eyes, soft linework — a brand-new polished digital illustration, not a cleanup copy of the original. Keep the subject, identity and key visual elements of image 1, but recompose the scene for a 16:9 output without cutting off the subject or important content. Remove the paper texture, photo background and hand-drawn marker strokes. Keep the original color family and palette of image 1 — do not convert it to black and white or grayscale — but fully re-render it as a new polished digital illustration in the target style. Enhance the colors to be vivid and harmonious, and add a tasteful background, soft lighting, shading and decorative details. Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
  ```

## Rules

- Always pass the source image via `images: [path]` — presence of `images` switches ImageGen to edit mode. Without it, the tool does text-to-image and ignores the source.
- Set `aspect_ratio` to **`16:9` by default** so the frame is animation-ready; use `9:16` or another value only when the user explicitly requests it. Recompose rather than blindly cropping.
- Do NOT set `model` unless the user names one.
- Do NOT set `background: transparent` unless the user explicitly wants a cut-out/sticker with alpha.
- **Always visibly re-render and beautify** — a cleaned-up copy of the source is a failure. Colorize B&W sources; keep the color family but fully re-render color sources; never desaturate a color source.
- **Never cut off the subject or important content.** A different output ratio from the source is expected and must not trigger a retry by itself.
- **Allow custom descriptions in chat.** If the user types a style/content request, use it directly and let it override conflicting preset chips.
- If the source image is a real person, keep the identity recognizable — state "keep the same person, same face" in the prompt.
- One ImageGen call produces one image. If the user wants multiple styles, issue parallel calls.
- **Stop after Stage 1 and show the result to the user for confirmation** (see SKILL.md Step 1.5). Never jump straight to animation.

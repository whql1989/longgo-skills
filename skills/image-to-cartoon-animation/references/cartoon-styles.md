# Cartoon Style Library

Preset styles for Stage 1 (ImageGen image-to-image cartoonization). Pick a style by the user's Chinese/English keyword, then fill it into the prompt template below. If the user freely describes a style not in the table, build the prompt from their description directly, keeping the same constraints.

**Stage 1 is mandatory and beautifies every image — black-and-white and full-color alike.** Black-and-white, line-art and doodle sources MUST be colorized — never return them uncolored. Already-color sources (photos, color illustrations, screenshots) are fully supported: keep their original colors and palette, and beautify. Never desaturate a color source and never output a B&W source still in black and white unless the user explicitly asks to keep it monochrome.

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

### Already-color image / photo / illustration — keep colors (mandatory)

When the source is already in color (photo, color illustration, screenshot, colored cartoon), the Stage 1 prompt MUST include:

```
Keep the original colors and palette of image 1 — do not convert it to black and white or grayscale. Enhance the colors to be vivid and harmonious, and add a tasteful background, soft lighting and beautifying details.
```

Never apply the colorize clause to a color source (it can overwrite correct local colors), and never skip colorization on a B&W source. Never turn down a request just because the image is already in color.

## Prompt template (Stage 1)

Use this exact structure. Replace `[STYLE PHRASE]` with the catalog phrase (or the user's free description), and append any user-specific detail. Include the colorization clause for B&W sources and the color-preserve clause for already-color sources.

```
Restyle image 1 into [STYLE PHRASE]. Keep the subject, pose, composition and identity of image 1. [COLORIZE CLAUSE if source is B&W/line art/doodle; COLOR-PRESERVE CLAUSE if source is already color] Add a tasteful background, soft lighting and beautifying details. Only the art style changes — the subject stays the same. [EXTRA USER DETAIL] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

Examples:

- User uploads a black-and-white child's drawing and says "转成彩色卡通":
  ```
  Restyle image 1 into Playful children's storybook cartoon style, bright cheerful colors, soft rounded shapes, gentle shading, clean outlines, colorful background. Keep the subject, pose, composition and identity of image 1. Colorize the black-and-white line art into rich, vibrant, cheerful colors. Fill in natural colors for every element (sky, grass, characters, objects). Add a soft colorful background, gentle lighting and shading, and tasteful decorative details. Do not leave any area uncolored or grayscale. Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
  ```
- User uploads a color photo and says "转成日漫风":
  ```
  Restyle image 1 into Japanese anime style, clean cel shading, vibrant colors, expressive eyes, soft linework. Keep the subject, pose, composition and identity of image 1. Keep the original colors and palette of image 1 — do not convert it to black and white or grayscale. Enhance the colors to be vivid and harmonious, and add a tasteful background, soft lighting and beautifying details. Only the art style changes — the subject stays the same. Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
  ```

## Rules

- Always pass the source image via `images: [path]` — presence of `images` switches ImageGen to edit mode. Without it, the tool does text-to-image and ignores the source.
- Do NOT set `aspect_ratio` when a source image is given — preserve the original framing.
- Do NOT set `model` unless the user names one.
- Do NOT set `background: transparent` unless the user explicitly wants a cut-out/sticker with alpha.
- **Always beautify; colorize B&W sources, keep colors of color sources** — never return a black-and-white source uncolored, and never desaturate a color source.
- If the source image is a real person, keep the identity recognizable — state "keep the same person, same face" in the prompt.
- One ImageGen call produces one image. If the user wants multiple styles, issue parallel calls.
- **Stop after Stage 1 and show the result to the user for confirmation** (see SKILL.md Step 1.5). Never jump straight to animation.

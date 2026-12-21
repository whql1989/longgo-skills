# Prompt chips — clickable style & motion picker

This file defines the **clickable prompt chips** shown to the user before each generation stage. The goal: a child who cannot type can still pick styles and motions by tapping words. The assistant renders a chip panel, the user taps, and the selected Chinese labels are mapped to English prompt fragments below.

## Hard rules for chip panels

1. **Render the correct panel at the correct stage — never both at once.**
   - Before Stage 1 (generate / regenerate / modify the cartoon image) → render the **IMAGE panel** only.
   - Before Stage 2 (generate / regenerate / modify the animation) → render the **ANIMATION panel** only.
   - No tabbed interface. The pipeline is already staged; each stage shows its own panel.
2. **Pre-check the defaults.** The panel must come with default chips already selected (see each section). The user can tap to change them or just accept and tap Generate.
3. **Conflict rule:** chips in an `exclusive` group are mutually exclusive — tapping a new one replaces the old. All other groups are multi-select and stack.
4. **Map to English when building the prompt.** For each selected chip, take its English fragment from the table and append it to the stage prompt. Never send bare Chinese labels to the image/video tool.
5. **Free text is first-class and has top priority.** If the user types a description instead of tapping, use it directly. Selected chips may supplement only non-conflicting details; the user's text overrides defaults and selected chips. Never force the user back into the card.
6. **Always append the mandatory child-safety guardrail** from `references/child-safety.md` after the chip fragments.
7. **Keep the chip panel friendly; never skip the preset choice when a card tool exists.** Large tap targets, plain words, no jargon. If no card tool exists, use the minimal two-choice fallback from SKILL.md — never a numbered wall of text. **The card MUST appear in the first reply after receiving the image, together with the Stage 1 credit disclosure only.** Do not mention animation or Stage 2 cost in that reply.

### Minimal fallback (when no clickable component exists)

```
想用什么风格？
1 用默认风格直接生成（童趣绘本 + 明亮 + 蓝天白云）
2 我要换风格
```
Only after the user asks to change style, show the compact three-line grouped list from SKILL.md. The ANIMATION panel uses the same two-choice pattern with its own groups. At either stage, the user may ignore the fallback and type a custom description in chat.

## Stage 1 — IMAGE panel

Render before every ImageGen call (first generation, style change, regenerate, modify).

### Style group — `exclusive`, default: `童趣绘本`

| 中文 chip | English fragment |
|---|---|
| 童趣绘本 (默认) | Playful children's storybook cartoon style, soft rounded shapes, gentle shading |
| 日系动漫 | Japanese anime style, clean cel shading, vibrant colors, expressive eyes |
| Q版卡通 | Chibi kawaii style, oversized head, small body, rounded shapes |
| 美式卡通 | Western animation cartoon style, bold outlines, smooth shapes, warm palette |
| 皮克斯3D | 3D animated film style, Pixar-like, soft subsurface shading, friendly rounded forms |
| 黏土定格 | Claymation stop-motion style, handcrafted clay texture, soft lighting |
| 水彩手绘 | Watercolor illustration style, soft washed colors, visible paper texture |
| 漫画风 | Comic book style, bold ink outlines, halftone shading, saturated colors |
| 像素风 | Pixel art style, retro 8-bit game look, crisp blocks |
| 油画风 | Oil painting style, rich expressive brushwork, warm tones |
| 中国水墨 | Chinese ink wash painting style, elegant brush strokes, soft gradients |
| 低多边形 | Low-poly geometric style, flat polygonal facets, modern look |

### Mood group — multi-select

| 中文 chip | English fragment |
|---|---|
| 唯美 | beautiful and aesthetic |
| 梦幻 | dreamy and ethereal |
| 可爱 | kawaii and cute |
| 暖心 | warm and cozy |
| 清新 | fresh and clean |
| 节日喜庆 | festive and cheerful |
| 酷炫 | cool and dynamic |
| 神秘 | mysterious and magical |
| 明亮 | bright and vibrant |
| 柔和 | soft and gentle |
| 童话 | fairy-tale storybook feel |
| 温馨 | heartwarming and tender |
| 活泼 | lively and playful |
| 安静 | calm and serene |
| 复古 | vintage and nostalgic |

### Background group — multi-select

| 中文 chip | English fragment |
|---|---|
| 蓝天白云 | blue sky with white clouds |
| 星空 | starry night sky |
| 糖果世界 | candy-colored fantasy world |
| 森林 | lush green forest |
| 海边 | seaside with waves |
| 花园 | blooming flower garden |
| 太空 | outer space with planets |
| 雪山 | snowy mountains |
| 城市 | cheerful little town |
| 彩虹 | rainbow in the background |

**Image panel default selection:** `童趣绘本` (style) + `明亮` (mood) + `蓝天白云` (background).

### Image panel prompt assembly

```
Restyle image 1 into [STYLE fragment]. [MOOD fragments joined by ", "]. [BACKGROUND fragments joined by ", "]. Keep the subject, identity and key visual elements of image 1, but recompose the scene for the target [ASPECT RATIO] output without cutting off the subject or important content. Remove the paper texture, photo background and hand-drawn marker strokes — a brand-new polished digital illustration, not a cleanup copy of the original. [COLORIZE CLAUSE if source is B&W/line art/doodle; COLOR-PRESERVE CLAUSE if source is already color] Add a tasteful background, soft lighting and beautifying details. Only the art style changes — the subject stays the same. [USER FREE TEXT — top priority; override conflicting preset fragments] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

**Any image works — black-and-white or full color.** For B&W / line art / doodle sources use the colorization clause from `references/cartoon-styles.md`; for already-color photos, illustrations, screenshots or colored drawings use the color-preserve + full re-render clause (keep the original color family, remove paper/photo texture, do not desaturate, recompose for the target ratio) instead.

**No passthrough:** never deliver a result that is merely a cleaned copy of the source. If the generated image still looks like the original drawing, regenerate with stronger transformation wording. The default target ratio is 16:9; a ratio difference from the source is intentional and is not a failure.

## Stage 2 — ANIMATION panel

Render before every VideoGen call (first animation, different motion, regenerate, modify).

### Action group — multi-select, default: `挥手` + `眨眼`

| 中文 chip | English fragment |
|---|---|
| 挥手 (默认) | the character waves hello |
| 眨眼 (默认) | the character blinks |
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

### Scene group — multi-select

| 中文 chip | English fragment |
|---|---|
| 彩虹发光 | the rainbow glows softly |
| 云朵飘 | white clouds drift slowly |
| 星星闪 | stars twinkle |
| 泡泡飞 | colorful bubbles float around |
| 花瓣飘 | flower petals flutter down |
| 花草摇 | flowers and grass sway gently |
| 太阳微笑 | the sun smiles brightly |
| 月亮升起 | the moon rises slowly |
| 下雪 | gentle snow falls |
| 下雨 | soft rain falls |
| 落叶飘 | autumn leaves drift down |
| 萤火虫 | fireflies glow and float |
| 海浪拍岸 | gentle waves roll in |
| 烟雾缭绕 | soft mist drifts around |
| 极光 | northern lights shimmer |

### FX group — multi-select

| 中文 chip | English fragment |
|---|---|
| 魔法粒子 | magical sparkles swirl around |
| 光斑 | soft bokeh lights float |
| 闪光 | twinkling highlights appear |
| 烟雾 | gentle mist drifts |
| 爱心飘 | little hearts float up |
| 星光轨迹 | sparkling star trails |
| 彩色纸屑 | colorful confetti falls |
| 光环 | a soft glowing halo appears |

### Camera group — multi-select

| 中文 chip | English fragment |
|---|---|
| 推近 | camera slowly pushes in |
| 拉远 | camera slowly pulls back |
| 环绕 | camera orbits around the subject |
| 平移 | camera pans slowly sideways |
| 轻晃 | subtle handheld sway |
| 俯冲 | gentle camera dive |
| 旋转 | slow camera rotation |
| 定格 | a gentle freeze-frame beat |

**Animation panel default selection:** `挥手` + `眨眼` (action) + `彩虹发光` (scene) + `魔法粒子` (FX).

### Animation panel prompt assembly

```
Animate image 1 with [ACTION fragments], [SCENE fragments], [FX fragments], [CAMERA fragments]. Make the motion lively, expressive and rich — multiple elements moving naturally, not a simple bob. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. [USER FREE TEXT — top priority; override conflicting preset motion] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

## Chip counts

- Image panel: 12 styles + 15 moods + 10 backgrounds = 37 chips (default 3 selected)
- Animation panel: 20 actions + 15 scenes + 8 FX + 8 camera = 51 chips (default 4 selected)

## Fallback rendering

If interactive chip rendering is unavailable, use the minimal two-choice fallback from SKILL.md. Never output a 1…50 numbered list. The user can always type a custom description in chat; that description takes priority over the fallback and preset chips.

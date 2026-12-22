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

**No passthrough:** never deliver a result that is merely a cleaned copy of the source. If the generated image still looks like the original drawing, report it honestly and let the user tap 不满意，重做; never auto-regenerate. The default target ratio is 16:9; a ratio difference from the source is intentional and is not a failure.

## Stage 2 — ANIMATION panel

Render before every Stage 2 animation call (local light motion, AI performance, modify, regenerate). The full canonical chip definitions and routing rules are embedded in SKILL.md and `references/animation-prompts.md`; this file is a backup.

- **Primary action (whole-body): single-select, 0 or 1, no default.** Leaving it empty with no expression/scene/FX keeps the local camera-only route.
- **Expression / part action: multi-select, max 2, no default.** Stacks on top of the primary action: 挥手、打招呼、拍手、眨眼、点头、大笑、唱歌、做鬼脸、挥动翅膀、摇尾巴.
- **Conflict table (enforced in the card):** 睡觉 blocks every expression/part action; 吃东西 blocks 唱歌/大笑/做鬼脸; 打滚 and 翻跟头 block 挥手/打招呼/拍手; 挥手/打招呼/拍手 are mutually exclusive; 唱歌 vs 大笑; 下雪 ✗ 下雨; 太阳微笑 ✗ 下雨/下雪/月亮升起; 烟雾 vs 烟雾缭绕. The later conflicting pick is rejected with an inline notice.
- **Scene: multi-select, max 2, no default.**
- **FX: multi-select, max 2, no default.**
- **Camera: single-select, 1 required; default `推近`.** Options: 推近 `push_in`, 拉远 `pull_out`, 平移 `pan_left`, 旋转 `rotate`, 轻晃 `shake`, 不运镜 `none`.
- 环绕, 俯冲 and 定格 were removed: local 2D motion cannot guarantee them.
- Selecting any action, scene or FX switches `方式=` to **AI 角色表演**; camera remains locally baked and is not written into the VideoGen prompt.

### AI animation prompt assembly

```
Animate image 1 with [ONE PRIMARY ACTION fragment]. [UP TO 2 EXPRESSION/PART fragments, worded as secondary accents: "while ..."]. [UP TO 2 SCENE fragments]. [UP TO 2 FX fragments]. Make the single main action clear and expressive; expression/part actions are small secondary accents that must never replace or dilute the main action; supporting elements move naturally without adding any new action. Keep the same character, colors and cartoon style of image 1 consistent throughout. Smooth, stable motion. Cheerful, playful mood. Static locked-off camera — no camera movement, no zoom, no pan, no rotation; the camera move is baked locally after generation. [USER FREE TEXT — top priority; do not override the camera, which is baked locally] Child-friendly, cheerful and safe. No violence, no scary or disturbing imagery, no adult content, no dangerous actions, no realistic likeness of real children.
```

## Chip counts

- Image panel: 12 styles + 15 moods + 10 backgrounds = 37 chips (default 3 selected)
- Animation panel: 10 primary actions + 10 expression/part actions + 15 scenes + 8 FX + 6 camera = 49 chips (only camera 推近 selected by default), plus the conflict table

## Fallback rendering

If interactive chip rendering is unavailable, use the minimal two-choice fallback from SKILL.md. Never output a 1…50 numbered list. The user can always type a custom description in chat; that description takes priority over the fallback and preset chips.

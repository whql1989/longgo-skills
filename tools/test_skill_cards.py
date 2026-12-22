#!/usr/bin/env python3
"""Regression tests for the real chip-card HTML and inline JavaScript.

The DOM fixture is parsed from each template's actual HTML. In particular,
data-group stays on the parent row exactly as shipped; it is never copied onto
buttons. This guards against the v1.8.2 bug where clicks updated `undefined`
and submit silently fell back to defaults.
"""
from __future__ import annotations

import json
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "skills" / "image-to-cartoon-animation" / "templates"


class Node:
    def __init__(self, tag: str, attrs: list[tuple[str, str | None]], parent=None):
        self.tag = tag
        self.attrs = dict(attrs)
        self.parent = parent
        self.children: list[Node] = []
        self.text = ""

    def to_json(self):
        return {
            "tag": self.tag,
            "attrs": self.attrs,
            "text": self.text,
            "children": [child.to_json() for child in self.children],
        }


class FragmentParser(HTMLParser):
    VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", [])
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in self.VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, attrs, self.stack[-1]))

    def handle_endtag(self, tag):
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data):
        self.stack[-1].text += data


NODE_RUNNER = r"""
const assert = require('assert');
const vm = require('vm');
const input = JSON.parse(require('fs').readFileSync(0, 'utf8'));

function camel(name) {
  return name.replace(/^data-/, '').replace(/-([a-z])/g, (_, c) => c.toUpperCase());
}
class El {
  constructor(raw, parent = null) {
    this.raw = raw;
    this.parentElement = parent;
    this.dataset = {};
    for (const [key, value] of Object.entries(raw.attrs || {})) {
      if (key.startsWith('data-')) this.dataset[camel(key)] = value === null ? '' : value;
    }
    this.classes = new Set((raw.attrs.class || '').split(/\s+/).filter(Boolean));
    this.classList = {
      add: (...names) => names.forEach(name => this.classes.add(name)),
      remove: (...names) => names.forEach(name => this.classes.delete(name)),
      contains: name => this.classes.has(name)
    };
    this.children = (raw.children || []).map(child => new El(child, this));
    this._text = raw.text || '';
  }
  get textContent() {
    return this._text + this.children.map(child => child.textContent).join('');
  }
  set textContent(value) {
    this._text = String(value);
    this.children = [];
  }
  descendants() {
    return this.children.flatMap(child => [child, ...child.descendants()]);
  }
  querySelectorAll(selector) {
    const attr = selector.match(/^\[([^=\]]+)=["']?([^"'\]]+)["']?\]$/);
    if (attr) {
      return this.descendants().filter(el => Object.prototype.hasOwnProperty.call(el.raw.attrs, attr[1]) && el.raw.attrs[attr[1]] === attr[2]);
    }
    if (selector.startsWith('.')) {
      return this.descendants().filter(el => el.classList.contains(selector.slice(1)));
    }
    if (selector.startsWith('#')) {
      return this.descendants().filter(el => el.dataset.id === selector.slice(1) || el.raw.attrs.id === selector.slice(1));
    }
    return this.descendants().filter(el => el.raw.tag === selector);
  }
  querySelector(selector) {
    return this.querySelectorAll(selector)[0] || null;
  }
}

function loadCard(file) {
  const root = new El(input[file].tree);
  const script = input[file].scripts.join('\n');
  assert(script.trim(), `${file}: inline script missing`);
  const sent = [];
  const context = { sendPrompt: text => sent.push(text) };
  vm.createContext(context);
  vm.runInContext(script, context, { filename: file });
  return { root, context, sent };
}
function button(card, group, value) {
  const row = card.root.querySelector(`[data-group="${group}"]`);
  assert(row, `missing row ${group}`);
  const btn = row.querySelectorAll('button').find(el => el.dataset.val === value);
  assert(btn, `missing button ${group}=${value}`);
  assert.strictEqual(btn.dataset.group, undefined, 'test fixture must preserve real HTML: group belongs to parent row');
  return btn;
}
function click(card, group, value) {
  const btn = button(card, group, value);
  const handler = btn.raw.attrs.onclick;
  assert(handler && /^\w+\(this\)$/.test(handler), `unexpected onclick: ${handler}`);
  const name = handler.slice(0, handler.indexOf('('));
  card.context[name](btn);
  return btn;
}
function submit(card, prefix) {
  const btn = card.root.querySelectorAll('button').find(el => (el.raw.attrs.class || '').includes(prefix));
  assert(btn, `missing submit button ${prefix}`);
  const handler = btn.raw.attrs.onclick;
  const name = handler.slice(0, handler.indexOf('('));
  card.context[name](btn);
  assert.strictEqual(card.sent.length, 1, 'submit must send exactly one prompt');
  return card.sent[0];
}

const image = loadCard('panel-image.html');
assert.strictEqual(image.root.querySelector('#sb-selected').textContent, '已选：风格：童趣绘本 ｜ 氛围：明亮 ｜ 背景：蓝天白云');
assert.strictEqual(submit(image, 'sb-go'), '选好了图片提示词：风格=童趣绘本；氛围=明亮；背景=蓝天白云。只使用上面列出的提示词，不要添加未列出的默认词。请用这组提示词生成卡通图。');

const imagePicked = loadCard('panel-image.html');
const q = click(imagePicked, 'style', 'Q版卡通');
const fairy = click(imagePicked, 'mood', '童话');
const sea = click(imagePicked, 'background', '海边');
assert(q.classList.contains('on') && fairy.classList.contains('on') && sea.classList.contains('on'));
assert(!button(imagePicked, 'style', '童趣绘本').classList.contains('on'));
assert(!button(imagePicked, 'mood', '明亮').classList.contains('on'));
assert(!button(imagePicked, 'background', '蓝天白云').classList.contains('on'));
assert.strictEqual(imagePicked.root.querySelector('#sb-selected').textContent, '已选：风格：Q版卡通 ｜ 氛围：童话 ｜ 背景：海边');
assert.strictEqual(submit(imagePicked, 'sb-go'), '选好了图片提示词：风格=Q版卡通；氛围=童话；背景=海边。只使用上面列出的提示词，不要添加未列出的默认词。请用这组提示词生成卡通图。');

const imageSwitch = loadCard('panel-image.html');
click(imageSwitch, 'style', 'Q版卡通');
click(imageSwitch, 'style', '美式卡通');
assert.strictEqual(imageSwitch.root.querySelector('#sb-selected').textContent, '已选：风格：美式卡通 ｜ 氛围：明亮 ｜ 背景：蓝天白云');
assert.strictEqual(imageSwitch.context.sbState.style.length, 1);

const DEFAULT_SUMMARY = '已选：方式：本地轻动效（0 视频积分） ｜ 镜头：推近';
const DEFAULT_SENT = '选好了动画效果：方式=本地轻动效（0 视频积分）；主要动作=无；表情动作=无；场景=无；特效=无；镜头=推近。只使用上面列出的效果，不要添加未列出的默认效果。请按「本地轻动效」方式生成动画。';

const animation = loadCard('panel-animation.html');
assert.strictEqual(animation.root.querySelector('#an-selected').textContent, DEFAULT_SUMMARY);
assert.strictEqual(submit(animation, 'an-go'), DEFAULT_SENT);
assert.strictEqual(animation.root.querySelector('#an-selected').textContent, DEFAULT_SUMMARY);

// Primary action stays single-select; emote group stacks on top of it.
const stack = loadCard('panel-animation.html');
click(stack, 'action', '跳跃');
click(stack, 'emote', '挥手');
click(stack, 'emote', '眨眼');
assert(stack.context.anState.action.length === 1 && stack.context.anState.emote.length === 2);
assert(button(stack, 'action', '跳跃').classList.contains('on'));
assert(button(stack, 'emote', '挥手').classList.contains('on'));
assert(button(stack, 'emote', '眨眼').classList.contains('on'));
assert.strictEqual(stack.root.querySelector('#an-selected').textContent, '已选：方式：AI 角色表演（约 50–100 积分 / 5 秒） ｜ 主要动作：跳跃 ｜ 表情动作：挥手、眨眼 ｜ 镜头：推近');
assert.strictEqual(submit(stack, 'an-go'), '选好了动画效果：方式=AI 角色表演（约 50–100 积分 / 5 秒）；主要动作=跳跃；表情动作=挥手、眨眼；场景=无；特效=无；镜头=推近。只使用上面列出的效果，不要添加未列出的默认效果。请按「AI 角色表演」方式生成动画。');

// Switching the primary action replaces the previous one.
const actionSingle = loadCard('panel-animation.html');
click(actionSingle, 'action', '跳跃');
click(actionSingle, 'action', '奔跑');
assert.deepStrictEqual(Array.from(actionSingle.context.anState.action), ['奔跑']);
assert(!button(actionSingle, 'action', '跳跃').classList.contains('on'));
click(actionSingle, 'action', '奔跑');
assert.deepStrictEqual(Array.from(actionSingle.context.anState.action), []);
assert.strictEqual(actionSingle.root.querySelector('#an-selected').textContent, DEFAULT_SUMMARY);

// Emote group allows two, blocks the third.
const emoteLimit = loadCard('panel-animation.html');
assert.strictEqual(button(emoteLimit, 'emote', '眨眼').parentElement.dataset.max, '2');
click(emoteLimit, 'emote', '挥手');
click(emoteLimit, 'emote', '眨眼');
const thirdEmote = click(emoteLimit, 'emote', '点头');
assert(!thirdEmote.classList.contains('on'));
assert.strictEqual(emoteLimit.context.anState.emote.length, 2);
assert.strictEqual(emoteLimit.root.querySelector('#an-msg').textContent, '表情动作最多选 2 个，请先取消一个再选。');
click(emoteLimit, 'emote', '眨眼');
assert.strictEqual(emoteLimit.root.querySelector('#an-msg').textContent, '');
click(emoteLimit, 'emote', '点头');
assert.deepStrictEqual(Array.from(emoteLimit.context.anState.emote), ['挥手', '点头']);

// Conflict table: cross-group (睡觉 vs 大笑), same-group (挥手 vs 打招呼), scene (下雪 vs 下雨).
const conflict = loadCard('panel-animation.html');
click(conflict, 'action', '睡觉');
const laugh = click(conflict, 'emote', '大笑');
assert(!laugh.classList.contains('on'));
assert.deepStrictEqual(Array.from(conflict.context.anState.emote), []);
assert.strictEqual(conflict.root.querySelector('#an-msg').textContent, '「大笑」和已选的「睡觉」冲突，不能同时选，请先取消一个。');
assert.strictEqual(conflict.root.querySelector('#an-selected').textContent, '已选：方式：AI 角色表演（约 50–100 积分 / 5 秒） ｜ 主要动作：睡觉 ｜ 镜头：推近');
click(conflict, 'action', '睡觉');
assert.deepStrictEqual(Array.from(conflict.context.anState.action), []);
assert.strictEqual(conflict.root.querySelector('#an-msg').textContent, '');
click(conflict, 'emote', '大笑');
assert.deepStrictEqual(Array.from(conflict.context.anState.emote), ['大笑']);

const handConflict = loadCard('panel-animation.html');
click(handConflict, 'emote', '挥手');
const hello = click(handConflict, 'emote', '打招呼');
assert(!hello.classList.contains('on'));
assert.strictEqual(handConflict.root.querySelector('#an-selected').textContent, '已选：方式：AI 角色表演（约 50–100 积分 / 5 秒） ｜ 表情动作：挥手 ｜ 镜头：推近');
assert.strictEqual(handConflict.root.querySelector('#an-msg').textContent, '「打招呼」和已选的「挥手」冲突，不能同时选，请先取消一个。');

const weatherConflict = loadCard('panel-animation.html');
click(weatherConflict, 'scene', '下雪');
const rain = click(weatherConflict, 'scene', '下雨');
assert(!rain.classList.contains('on'));
assert.deepStrictEqual(Array.from(weatherConflict.context.anState.scene), ['下雪']);
assert.strictEqual(weatherConflict.root.querySelector('#an-msg').textContent, '「下雨」和已选的「下雪」冲突，不能同时选，请先取消一个。');

// Same conflict in the reverse order: picking the primary action after an emote.
const reverseConflict = loadCard('panel-animation.html');
click(reverseConflict, 'emote', '挥手');
const sleep = click(reverseConflict, 'action', '睡觉');
assert(!sleep.classList.contains('on'));
assert.deepStrictEqual(Array.from(reverseConflict.context.anState.action), []);
assert.strictEqual(reverseConflict.root.querySelector('#an-msg').textContent, '「睡觉」和已选的「挥手」冲突，不能同时选，请先取消一个。');

// Conflict does not fire inside the replaced single-select group.
const singleSwap = loadCard('panel-animation.html');
click(singleSwap, 'action', '吃东西');
click(singleSwap, 'action', '睡觉');
assert.deepStrictEqual(Array.from(singleSwap.context.anState.action), ['睡觉']);
assert.strictEqual(singleSwap.root.querySelector('#an-msg').textContent, '');

const sceneLimit = loadCard('panel-animation.html');
assert.strictEqual(button(sceneLimit, 'scene', '云朵飘').parentElement.dataset.max, '2');
click(sceneLimit, 'scene', '彩虹发光');
click(sceneLimit, 'scene', '云朵飘');
assert.deepStrictEqual(Array.from(sceneLimit.context.anState.scene), ['彩虹发光', '云朵飘']);
const thirdScene = click(sceneLimit, 'scene', '星星闪');
assert(!thirdScene.classList.contains('on'));
assert.strictEqual(sceneLimit.context.anState.scene.length, 2);
assert.strictEqual(sceneLimit.root.querySelector('#an-msg').textContent, '场景最多选 2 个，请先取消一个再选。');
click(sceneLimit, 'scene', '云朵飘');
assert.strictEqual(sceneLimit.root.querySelector('#an-msg').textContent, '');
click(sceneLimit, 'scene', '星星闪');
assert.deepStrictEqual(Array.from(sceneLimit.context.anState.scene), ['彩虹发光', '星星闪']);

const fxLimit = loadCard('panel-animation.html');
assert.strictEqual(button(fxLimit, 'fx', '光斑').parentElement.dataset.max, '2');
click(fxLimit, 'fx', '光斑');
click(fxLimit, 'fx', '闪光');
const thirdFx = click(fxLimit, 'fx', '光环');
assert(!thirdFx.classList.contains('on'));
assert.strictEqual(fxLimit.context.anState.fx.length, 2);
assert.strictEqual(fxLimit.root.querySelector('#an-msg').textContent, '特效最多选 2 个，请先取消一个再选。');

const cameraSingle = loadCard('panel-animation.html');
click(cameraSingle, 'camera', '旋转');
assert(!button(cameraSingle, 'camera', '推近').classList.contains('on'));
assert.strictEqual(cameraSingle.context.anState.camera.length, 1);
assert.deepStrictEqual(Array.from(cameraSingle.context.anState.camera), ['旋转']);
click(cameraSingle, 'camera', '不运镜');
assert.deepStrictEqual(Array.from(cameraSingle.context.anState.camera), ['不运镜']);
assert(!button(cameraSingle, 'camera', '旋转').classList.contains('on'));

const animationPicked = loadCard('panel-animation.html');
const stretch = click(animationPicked, 'action', '伸懒腰');
const grass = click(animationPicked, 'scene', '花草摇');
const clouds = click(animationPicked, 'scene', '云朵飘');
const magic = click(animationPicked, 'fx', '魔法粒子');
const rotate = click(animationPicked, 'camera', '旋转');
assert(stretch.classList.contains('on') && grass.classList.contains('on') && clouds.classList.contains('on') && magic.classList.contains('on') && rotate.classList.contains('on'));
assert.strictEqual(animationPicked.root.querySelector('#an-selected').textContent, '已选：方式：AI 角色表演（约 50–100 积分 / 5 秒） ｜ 主要动作：伸懒腰 ｜ 场景：花草摇、云朵飘 ｜ 特效：魔法粒子 ｜ 镜头：旋转');
assert.strictEqual(submit(animationPicked, 'an-go'), '选好了动画效果：方式=AI 角色表演（约 50–100 积分 / 5 秒）；主要动作=伸懒腰；表情动作=无；场景=花草摇、云朵飘；特效=魔法粒子；镜头=旋转。只使用上面列出的效果，不要添加未列出的默认效果。请按「AI 角色表演」方式生成动画。');

const sceneOnly = loadCard('panel-animation.html');
click(sceneOnly, 'scene', '星星闪');
assert.strictEqual(sceneOnly.root.querySelector('#an-selected').textContent, '已选：方式：AI 角色表演（约 50–100 积分 / 5 秒） ｜ 场景：星星闪 ｜ 镜头：推近');

const emoteOnly = loadCard('panel-animation.html');
click(emoteOnly, 'emote', '眨眼');
assert.strictEqual(emoteOnly.root.querySelector('#an-selected').textContent, '已选：方式：AI 角色表演（约 50–100 积分 / 5 秒） ｜ 表情动作：眨眼 ｜ 镜头：推近');

// ---- Post-delivery gate card (gate-video.html) ----
function clickByText(card, label) {
  const btn = card.root.querySelectorAll('button').find(el => el.textContent.indexOf(label) >= 0);
  assert(btn, `missing gate button: ${label}`);
  const handler = btn.raw.attrs.onclick;
  assert(handler && /^\w+\(this\)$/.test(handler), `unexpected onclick: ${handler}`);
  card.context[handler.slice(0, handler.indexOf('('))](btn);
  return btn;
}
const gateBtnCount = loadCard('gate-video.html').root.querySelectorAll('button').length;
assert.strictEqual(gateBtnCount, 6, 'gate-video must have exactly 6 buttons');

const gateRedo = loadCard('gate-video.html');
clickByText(gateRedo, '不满意，重新选效果');
assert.strictEqual(gateRedo.sent[0], '选项 1：不满意，重新选效果。请弹出动画提示词面板重新选择；本地重做 0 积分，AI 角色表演重做会再花约 50–100 积分。');
assert.strictEqual(gateRedo.root.querySelector('#gv-selected').textContent, '已选：不满意，重新选效果');

const gateDone = loadCard('gate-video.html');
clickByText(gateDone, '就这样，完成');
assert.strictEqual(gateDone.sent[0], '选项 2：满意，完成。动画已交付，流程结束。');

const gateGif = loadCard('gate-video.html');
clickByText(gateGif, '转成 GIF');
assert.strictEqual(gateGif.sent[0], '选项 3：转成 GIF。请用本地脚本把刚才的动画导出成 GIF，0 视频积分。');

const gateCompress = loadCard('gate-video.html');
clickByText(gateCompress, '压缩视频');
assert.strictEqual(gateCompress.sent[0], '选项 4：压缩视频。请用本地脚本压缩刚才的动画，0 视频积分。');

const gateVertical = loadCard('gate-video.html');
clickByText(gateVertical, '改成竖版 9:16');
assert.strictEqual(gateVertical.sent[0], '选项 5：改成竖版 9:16。请用本地脚本把刚才的动画转成竖版，0 视频积分。');

const gateCover = loadCard('gate-video.html');
clickByText(gateCover, '截一张封面图');
assert.strictEqual(gateCover.sent[0], '选项 6：截一张封面图。请用本地脚本从刚才的动画截一帧封面图，0 视频积分。');

console.log(JSON.stringify({
  image_default: 'PASS',
  image_custom: 'PASS (Q版卡通 + 童话 + 海边)',
  image_single_switch: 'PASS',
  animation_local_default: 'PASS',
  animation_action_single: 'PASS',
  animation_emote_stack_max2: 'PASS (跳跃 + 挥手/眨眼)',
  animation_emote_max2_blocked: 'PASS',
  animation_conflicts: 'PASS (睡觉x大笑 / 挥手x打招呼 / 下雪x下雨)',
  animation_conflict_single_swap: 'PASS',
  animation_scene_max2: 'PASS',
  animation_fx_max2: 'PASS',
  animation_camera_single: 'PASS',
  animation_ai_custom: 'PASS (伸懒腰 + 花草摇/云朵飘 + 魔法粒子 + 旋转)',
  gate_video_6_buttons: 'PASS',
  gate_video_all_options: 'PASS (1-6 exact prompts)'
}));
"""


def parse_template(path: Path):
    parser = FragmentParser()
    parser.feed(path.read_text(encoding="utf-8"))
    scripts = [node.text for node in parser.root.children if node.tag == "script"]
    return {"tree": parser.root.to_json(), "scripts": scripts}


def main():
    fixtures = {name: parse_template(TEMPLATES / name) for name in ("panel-image.html", "panel-animation.html", "gate-video.html")}
    result = subprocess.run(
        ["node", "-e", NODE_RUNNER],
        input=json.dumps(fixtures, ensure_ascii=False),
        text=True,
        encoding="utf-8",
        capture_output=True,
    )
    if result.returncode != 0:
        print(result.stdout, file=sys.stderr)
        print(result.stderr, file=sys.stderr)
        return result.returncode
    print(result.stdout.strip())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

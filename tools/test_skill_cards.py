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

const animation = loadCard('panel-animation.html');
assert.strictEqual(animation.root.querySelector('#an-selected').textContent, '已选：动作：挥手、眨眼 ｜ 场景：彩虹发光 ｜ 特效：魔法粒子');
assert.strictEqual(submit(animation, 'an-go'), '选好了动画效果：动作=挥手、眨眼；场景=彩虹发光；特效=魔法粒子。只使用上面列出的效果，不要添加未列出的默认效果。请用这些效果生成动画。');

const animationPicked = loadCard('panel-animation.html');
const stretch = click(animationPicked, 'action', '伸懒腰');
const grass = click(animationPicked, 'scene', '花草摇');
assert(stretch.classList.contains('on') && grass.classList.contains('on'));
assert(!button(animationPicked, 'action', '挥手').classList.contains('on'));
assert(!button(animationPicked, 'action', '眨眼').classList.contains('on'));
assert(!button(animationPicked, 'scene', '彩虹发光').classList.contains('on'));
assert.strictEqual(animationPicked.root.querySelector('#an-selected').textContent, '已选：动作：伸懒腰 ｜ 场景：花草摇 ｜ 特效：魔法粒子');
assert.strictEqual(submit(animationPicked, 'an-go'), '选好了动画效果：动作=伸懒腰；场景=花草摇；特效=魔法粒子。只使用上面列出的效果，不要添加未列出的默认效果。请用这些效果生成动画。');

console.log(JSON.stringify({
  image_default: 'PASS',
  image_custom: 'PASS (Q版卡通 + 童话 + 海边)',
  image_single_switch: 'PASS',
  animation_default: 'PASS',
  animation_custom: 'PASS (伸懒腰 + 花草摇)'
}));
"""


def parse_template(path: Path):
    parser = FragmentParser()
    parser.feed(path.read_text(encoding="utf-8"))
    scripts = [node.text for node in parser.root.children if node.tag == "script"]
    return {"tree": parser.root.to_json(), "scripts": scripts}


def main():
    fixtures = {name: parse_template(TEMPLATES / name) for name in ("panel-image.html", "panel-animation.html")}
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

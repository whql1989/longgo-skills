#!/usr/bin/env python3
"""按 WorkBuddy 开放平台技能上架规范检查 zip（规则来自 open.workbuddy.cn/docs/skill + 安全扫描清单）。"""
import sys, zipfile, re, os

ZIP = sys.argv[1]
REQUIRED = ["name", "display_name", "display_name_en", "description",
            "description_zh", "description_en", "version", "author"]
OPTIONAL = ["allowed-tools", "examples_zh", "examples_en", "agent_created"]

def parse_fm(text):
    text = text.replace('\r\n', '\n')
    m = re.match(r'^---\n(.*?)\n---', text, re.DOTALL)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        mm = re.match(r'^([\w-]+):\s*(.*)$', line)
        if mm:
            fm[mm.group(1)] = mm.group(2).strip()
    return fm

def main():
    issues, oks = [], []
    with zipfile.ZipFile(ZIP) as z:
        names = z.namelist()
        root = names[0].split('/')[0] + '/'
        md_path = root + 'SKILL.md'
        if md_path not in names:
            print("FAIL: SKILL.md 缺失"); return
        text = z.read(md_path).decode('utf-8')
        fm = parse_fm(text)

        # 1. frontmatter 必填字段
        for k in REQUIRED:
            if not fm or k not in fm or not fm[k]:
                issues.append(f"[必填缺失] frontmatter 缺少或为空: {k}")
            else:
                oks.append(f"必填字段 {k}: {fm[k][:60]}")
        # 2. 字段齐全性（可选）
        if fm:
            for k in OPTIONAL:
                if k in fm:
                    oks.append(f"可选字段 {k}: 存在")
        # 3. name 命名规范
        name = fm.get('name', '') if fm else ''
        if name and not re.match(r'^[a-z0-9]+(-[a-z0-9]+)*$', name):
            issues.append(f"[命名] name 必须为 hyphen-case: {name}")
        elif name:
            oks.append(f"name 命名规范: {name}")
        # 4. description 无尖括号
        desc = fm.get('description', '') if fm else ''
        if '<' in desc or '>' in desc:
            issues.append("[description] 含尖括号 < 或 >，可能导致解析失败")
        else:
            oks.append("description 无尖括号")
        # 5. version 语义化
        ver = fm.get('version', '') if fm else ''
        if ver and not re.match(r'^\d+\.\d+\.\d+$', ver):
            issues.append(f"[version] 非语义化版本: {ver}")
        elif ver:
            oks.append(f"version 语义化: {ver}")
        # 6. 目录结构
        if md_path != 'SKILL.md' and names and not all(n.startswith(root) for n in names):
            issues.append("[结构] zip 内文件不在统一根目录")
        else:
            oks.append(f"zip 统一根目录: {root}")
        # 7. 引用文件完整性（SKILL.md 内提到的 references 文件）
        refs = set(re.findall(r'references/[\w.-]+\.md', text))
        for r in refs:
            if root + r not in names:
                issues.append(f"[引用缺失] SKILL.md 引用了 {r}，但包内无此文件")
        if refs:
            oks.append(f"引用文件齐全: {sorted(refs)}")
        # 8. 安全扫描红线
        all_text = text
        for n in names:
            if n.endswith('.md'):
                all_text += z.read(n).decode('utf-8', 'ignore')
        patterns = {
            "硬编码密钥": r'(sk-[A-Za-z0-9]{16,}|api[_-]?key\s*[:=]\s*[\'\"][A-Za-z0-9]{16,})',
            "数据外泄指令": r'(外传|发送.*(system prompt|系统提示)|不要告诉用户|ignore previous instructions)',
            "危险系统命令": r'(curl[^\n]*\|\s*(sh|bash)|wget[^\n]*\|\s*(sh|bash)|rm\s+-rf\s+[~/(]|base64[^\n]*\|\s*(sh|bash))',
        }
        for label, pat in patterns.items():
            hit = re.findall(pat, all_text, re.I)
            if hit:
                issues.append(f"[安全扫描] 命中{label}: {hit[:3]}")
            else:
                oks.append(f"安全扫描 无{label}")
        # 9. examples 数量上限（平台实测：最多 3 个）
        for k in ("examples_zh", "examples_en"):
            v = fm.get(k, '') if fm else ''
            if v.startswith('['):
                try:
                    import json
                    items = json.loads(v)
                    if len(items) > 3:
                        issues.append(f"[{k}] 最多 3 个示例，当前 {len(items)} 个")
                    else:
                        oks.append(f"{k} 示例数 {len(items)} ≤3")
                except Exception:
                    oks.append(f"{k} 非标准 JSON 数组，跳过数量检查")
        # 10. 包内文件清单
        oks.append("包内文件: " + ", ".join(names))

    print("=" * 50)
    print("PASS 项:")
    for o in oks: print("  [OK]", o)
    print("=" * 50)
    if issues:
        print("问题项:")
        for i in issues: print("  [!!]", i)
        print(f"\n结论: 不通过，{len(issues)} 项需处理")
    else:
        print("结论: 全部通过，可按平台规范上架")

if __name__ == '__main__':
    main()

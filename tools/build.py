#!/usr/bin/env python3
"""
龍行技能库一键构建脚本。

从 skills/ 源码构建出 dist/ 交付三件套（zip + 图标 + README），并做平台规范校验。
纯 Python 标准库，跨平台（Windows / macOS / Linux），无需额外依赖。

用法：
    python tools/build.py                    # 构建全部技能
    python tools/build.py image-to-cartoon-animation   # 只构建指定技能
    python tools/build.py --check-only       # 只校验 dist 中已有的 zip，不重新打包

设计原则：
    - 仓库只存源码，zip 是可重建产物，入 dist/（已 gitignore），不入库。
    - zip 内只放技能包该有的内容：SKILL.md + references/ + scripts/ + templates/。
      README.md 和 assets/（图标源）不进 zip —— 官方 frontmatter 无 icon 字段。
    - 图标从 assets/ 复制到 dist/，命名为 <技术名>.png，供上架后配置市场头像。
"""

import sys
import shutil
import zipfile
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"
DIST_DIR = ROOT / "dist"
CHECKER = ROOT / "tools" / "check_skill_upload.py"

# zip 内允许打包的顶层项（白名单）。README 与 assets 不进包。
INCLUDE_DIRS = ("references", "scripts", "templates")
INCLUDE_FILES = ("SKILL.md",)


def build_one(skill_dir: Path) -> Path:
    """构建单个技能，返回生成的 zip 路径。"""
    name = skill_dir.name
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        raise RuntimeError(f"{name}: 缺少 SKILL.md，跳过构建")

    out_dir = DIST_DIR / name
    out_dir.mkdir(parents=True, exist_ok=True)
    zip_path = out_dir / f"{name}.zip"

    # 1) 打包 zip（白名单，根目录为技能名）
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
        # 先写 SKILL.md，确保 zip 内第一个条目是 技能名/SKILL.md
        z.write(skill_md, f"{name}/SKILL.md")
        for d in INCLUDE_DIRS:
            sub = skill_dir / d
            if sub.is_dir():
                for f in sorted(sub.rglob("*")):
                    if f.is_file() and f.name != "__pycache__" and f.suffix != ".pyc":
                        z.write(f, f"{name}/{d}/{f.relative_to(sub).as_posix()}")
        # 根目录其他白名单文件（如 LICENSE 等，排除 README/assets）
        for f in sorted(skill_dir.iterdir()):
            if f.is_file() and f.name in INCLUDE_FILES and f.name != "SKILL.md":
                z.write(f, f"{name}/{f.name}")

    # 2) 复制图标到 dist，命名为 <技术名>.png / .jpg
    assets = skill_dir / "assets"
    if assets.is_dir():
        for icon in assets.iterdir():
            if icon.is_file() and icon.suffix.lower() in (".png", ".jpg", ".jpeg"):
                shutil.copy2(icon, out_dir / f"{name}{icon.suffix.lower()}")
                break  # 只取第一个图标
    else:
        print(f"  [提示] {name}: 无 assets/ 图标，dist 中不会生成头像文件")

    # 3) 复制 README
    readme = skill_dir / "README.md"
    if readme.is_file():
        shutil.copy2(readme, out_dir / "README.md")
    else:
        print(f"  [提示] {name}: 无 README.md")

    # 4) 平台规范校验
    print(f"  [校验] {name}")
    if CHECKER.is_file():
        result = subprocess.run(
            [sys.executable, str(CHECKER), str(zip_path)],
            capture_output=True, text=True, encoding="utf-8", errors="replace",
        )
        tail = [l for l in result.stdout.splitlines() if "结论" in l or "[!!]" in l]
        for line in tail:
            print("   ", line.strip())
        if "不通过" in result.stdout:
            raise RuntimeError(f"{name}: 平台规范校验未通过")
    else:
        print(f"  [提示] 未找到校验脚本 {CHECKER}，跳过校验")

    print(f"  [完成] {out_dir}")
    return zip_path


def check_only() -> None:
    """只校验 dist 中已有的 zip。"""
    names = [d.name for d in DIST_DIR.iterdir() if d.is_dir()] if DIST_DIR.is_dir() else []
    if not names:
        print("dist/ 为空，请先运行构建。")
        return
    for name in names:
        zip_path = DIST_DIR / name / f"{name}.zip"
        if zip_path.is_file():
            print(f"[校验] {name}")
            result = subprocess.run(
                [sys.executable, str(CHECKER), str(zip_path)],
                capture_output=True, text=True, encoding="utf-8", errors="replace",
            )
            for line in result.stdout.splitlines():
                if "结论" in line or "[!!]" in line:
                    print("   ", line.strip())


def main() -> None:
    args = sys.argv[1:]
    if "--check-only" in args:
        check_only()
        return

    targets = [a for a in args if not a.startswith("--")]
    if targets:
        skill_dirs = [SKILLS_DIR / t for t in targets]
        for d in skill_dirs:
            if not d.is_dir():
                print(f"错误：找不到技能 {d.name}")
                sys.exit(1)
    else:
        skill_dirs = sorted(d for d in SKILLS_DIR.iterdir() if d.is_dir())

    print(f"构建 {len(skill_dirs)} 个技能 → {DIST_DIR}\n")
    built = []
    for d in skill_dirs:
        print(f"[{d.name}]")
        try:
            built.append(build_one(d))
        except Exception as e:
            print(f"  [失败] {e}")
            sys.exit(1)
        print()

    print("=" * 50)
    print(f"全部构建成功，共 {len(built)} 个：")
    for z in built:
        print(f"  - {z}")
    print("\n产物在 dist/（已 gitignore，不入库），可直接用于上架。源码改动提交后，其他电脑 clone 再 build 即可重建同样产物。")


if __name__ == "__main__":
    main()

# 协作规范（Contributing）

多人、多电脑协作开发龍行技能库的规则。目标是：任何人 clone 后都能接上进度，改动可追溯、可重建、可上架。

## 一、黄金法则

1. **只提交源码，不提交产物。** `dist/` 里的 zip 和图标是构建产物，一律不入库。改了源码重新构建即可。
2. **每次提交前必须构建 + 校验通过。** `python tools/build.py` 全绿才提交。
3. **先 pull 再改。** 动手前 `git pull`，避免覆盖别人的改动。
4. **小步提交。** 一个改动一个 commit，别攒一堆。

## 二、分支策略

| 分支 | 用途 | 说明 |
|---|---|---|
| `main` | 稳定版 | 只接受来自 `develop` 的合并，随时可构建上架 |
| `develop` | 开发主干 | 日常集成，各功能分支合并到这里 |
| `feature/<技能名>-<简述>` | 新技能 / 新功能 | 如 `feature/image-to-cartoon-芯片面板` |
| `fix/<技能名>-<简述>` | 修复 | 如 `fix/api-to-testcases-examples上限` |
| `brand/<简述>` | 品牌规范调整 | 如 `brand/图标规格` |

流程：从 `develop` 开分支 → 开发 → 构建校验 → 提 PR/MR 合回 `develop` → 测试通过后合并到 `main`。

> 如果只有你一个人开发，可简化为直接在 `main` 上提交，但仍遵守"构建校验通过才提交"。

## 三、Commit 规范

格式：`<类型>(<范围>): <简述>`

类型：
- `feat` — 新功能 / 新技能
- `fix` — 修复
- `docs` — 文档（品牌规范、README 等）
- `build` — 构建脚本 / 校验规则
- `chore` — 杂项

范围：技能技术名或 `brand` / `tools` / `repo`。

示例：
```
feat(image-to-cartoon-animation): 新增可点选提示词芯片面板
fix(api-to-testcases): examples 数量降到平台上限 3 个
docs(brand): 图标定 A 方案并写入规格
build(tools): build.py 增加 --check-only
```

## 四、日常开发流程

```bash
# 1. 同步最新
git pull

# 2. 开分支（多人协作时）
git checkout -b feature/<技能名>-<简述> develop

# 3. 改源码：skills/<技能名>/ 下的 SKILL.md / references / scripts / assets

# 4. 构建 + 校验（必须通过）
python tools/build.py <技能名>

# 5. 提交
git add skills/<技能名> brand/ tools/
git status                      # 确认没有误加 dist/ 或临时文件
git commit -m "feat(<技能名>): 做了什么"

# 6. 推送
git push origin <分支名>
```

## 五、技能开发检查清单

每个技能提交前逐条确认：

- [ ] `SKILL.md` frontmatter 必填字段齐全：name / display_name / display_name_en / description / description_zh / description_en / version / author
- [ ] `name` 是 hyphen-case；`examples_zh` / `examples_en` **各不超过 3 个**（平台上限，实测）
- [ ] `description` 含触发词、无尖括号；`version` 语义化
- [ ] 显示名符合 `brand/龍行品牌规范.md`：儿童向生活化词，成人向能力/专业感，品牌做背书不进技能名
- [ ] description 带品牌前缀：中文「XX（龍行出品）」、英文「XX (by LongGo)」
- [ ] 图标 512×512、≤500 KB、PNG/JPG，放 `assets/<技术名>.png`
- [ ] `python tools/build.py` 构建 + 平台校验全过
- [ ] README 更新（功能、文件清单、技术信息、上架步骤）
- [ ] 品牌规范映射表 + 本仓库 README「当前技能」表同步

## 六、新电脑接手

```bash
git clone <仓库地址> longgo-skills
cd longgo-skills
python tools/build.py     # 一键重建所有 zip，自动校验
```

改完代码重复构建即可。详见 [README.md](README.md) 的"新电脑起步"。

## 七、平台校验踩坑记录

校验脚本 `tools/check_skill_upload.py` 已覆盖：必填字段、命名规范、description 尖括号、version 语义化、目录结构、引用完整性、安全扫描、examples 数量上限。

已知平台规则（实测，已写进校验脚本）：
- `examples_zh` / `examples_en` 最多 3 个，超了上传直接报解析失败。
- 技能市场头像要求 512×512、≤500 KB、JPG/PNG。

遇到平台新报错，把新规则补进 `check_skill_upload.py`，让下次能在本地提前拦住。

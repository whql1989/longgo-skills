# 龍行技能库（LongGo Skills）

> 龍行 / LongGo 品牌下所有技能与专家的源码仓库。一处开发，多端同步，一键构建上架包。

## 这个仓库是什么

- **存源码**：每个技能的 `SKILL.md`、`references/`、`scripts/`、图标源、README。
- **不存构建产物**：`dist/` 里的 zip 由构建脚本从源码生成，已 `.gitignore`，不入库。zip 是可重建产物，入库只会制造 diff 噪音。
- **跨平台**：Windows / macOS / Linux 都能构建，只依赖 Python 标准库。
- **带校验**：构建时自动按开放平台规范校验，避免"本地全过、上传被拒"。

## 目录结构

```
longgo-skills/
├── README.md                  # 本文件：仓库说明 + 新电脑起步
├── CONTRIBUTING.md            # 协作规范：提交流程、分支、commit、开发清单
├── .gitignore                 # 忽略构建产物与临时文件
├── brand/
│   └── 龍行品牌规范.md         # 品牌规范（命名、话术、图标、交付结构）
├── skills/                    # 技能源码（一个技能一个目录）
│   ├── image-to-cartoon-animation/   # 神笔 / MagicBrush（儿童趣味）
│   │   ├── SKILL.md
│   │   ├── README.md
│   │   ├── references/        # child-safety / cartoon-styles / animation-prompts / prompt-chips
│   │   └── assets/            # 图标源（512×512）
│   └── api-to-testcases/             # 接口用例 / API Cases（成人生产力）
│       ├── SKILL.md
│       ├── README.md
│       ├── references/        # case-rules
│       ├── scripts/           # parse_openapi.py / export_xlsx.py
│       └── assets/            # 图标源（512×512）
├── tools/
│   ├── build.py               # 一键构建脚本
│   └── check_skill_upload.py  # 平台规范校验脚本
├── experts/                   # 专家包（预留，按专家规范存放）
└── dist/                      # 构建产物（gitignore，不入库）
    └── <技能名>/
        ├── <技能名>.zip       # 技能包，用于上架
        ├── <技能名>.png       # 技能图标，上架后配市场头像
        └── README.md          # 技能说明
```

## 当前技能

| 技术 name | 显示名 | 品类 | 版本 |
|---|---|---|---|
| `image-to-cartoon-animation` | 神笔 / MagicBrush | 儿童趣味 | 1.13.3 |
| `api-to-testcases` | 接口用例 / API Cases | 成人生产力 | 1.1.1 |

## 新电脑起步（接上进度）

1. **装 Git 和 Python 3**（构建脚本只用标准库，无需 pip 安装依赖）。
2. **clone 仓库**：
   ```bash
   git clone <仓库地址> longgo-skills
   cd longgo-skills
   ```
3. **一键构建**，生成所有可上架的 zip：
   ```bash
   python tools/build.py
   ```
   构建脚本会自动按平台规范校验，全过才会成功。产物在 `dist/`。
4. **改代码** → 重新 `python tools/build.py` → 拿 `dist/` 里的 zip 去上架。

## 常用命令

```bash
# 构建全部技能
python tools/build.py

# 只构建某个技能
python tools/build.py image-to-cartoon-animation

# 只校验 dist 里已有的 zip（不重新打包）
python tools/build.py --check-only

# 校验单个 zip
python tools/check_skill_upload.py dist/<技能名>/<技能名>.zip
```

## 新增一个技能

1. 在 `skills/` 下建目录，目录名 = 技术 name（hyphen-case）。
2. 放入 `SKILL.md`、`references/`（及需要的 `scripts/`）、`assets/<技术名>.png`（512×512 图标）、`README.md`。
3. 按 `brand/龍行品牌规范.md` 起显示名、写 description 品牌前缀。
4. 跑 `python tools/build.py <技能名>` 确认校验通过。
5. 更新本文件"当前技能"表和品牌规范映射表。
6. 按 `CONTRIBUTING.md` 提交。

## 协作

提交流程、分支策略、commit 规范、开发检查清单见 [CONTRIBUTING.md](CONTRIBUTING.md)。品牌规则见 [brand/龍行品牌规范.md](brand/龍行品牌规范.md)。

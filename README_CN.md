# visual-choice-gallery（通用可视化图片选择画廊）

[English](README.md) | **简体中文** | [更新日志](CHANGELOG.md)

一个轻量、零服务端、开箱即用的**通用可视化图片选择画廊工具 & AI Agent Skill**——让终端用户在挑选视频风格、配色主题、配图方案、封面构图、网页皮肤或样片候选时，**直接看到「真实渲染图 + 一行简洁说明」**，支持按主题智能推荐最优 Top-N、按大类一键筛选分页及点击放大细看，无需手动翻找外部 PNG 文件，也彻底告别纯文字盲选与假色块敷衍。

---

## 为什么做这个工具？

在和 AI 协作完成视觉相关任务时，有三个反复出现的高频痛点：

1. **视觉选择不能只给纯文字**：只用文字描述“暗桌叠纸风 / 瑞士网格 / Riso 版画”，终端用户根本想象不出最终长什么样。
2. **聊天内嵌沙箱会拦截本地图片**：在 AI 对话内嵌 HTML 卡片（如 `<agent-embed>` 或隔离 iframe）里直接写相对路径 `<img src="01.png">`，会被沙箱拦截，最终只能掉回丑陋的纯色块占位。
3. **英文字母编号（`A–Z`）和几十张大图全铺开都不具备扩展性**：一旦样板库扩充到 30、40 甚至上百套，`A–Z` 会直接撞上限，一次把全部图片甩出来也会让用户看花眼。

**`visual-choice-gallery`** 用极简架构一次解决这三个问题：
- **可扩展纯数字编号（`01..99, 100+`）+ 视觉赛道分组**：彻底摆脱 26 字母上限，扩到上百套依然顺序整齐，口头点选“选 `05`”零门槛；
- **按主题智能推最优 Top-N（`--topic "..." --top 6`）+ 全库分类筛选/分页（`--include-all`）**：首屏只推最契合本次主题的几套（带同组上限防撞车），想看全库点一下顶栏即可按分类筛选、翻页细看；
- **自包含 Base64 真图内嵌**：自动将本地图片压缩编码为 `data:image/jpeg;base64,...` 写进单个 HTML 文件（6 张 720px 高清图仅 ~200–260 KB），**零外链、不怕沙箱拦截、100% 离线可用**；
- **一键持续扩容入库（`scripts/add_option.py`）**：支持直接传入远程图片链接或本地图片，自动按目标画幅居中裁切、分配下一个递增数字编号并写入 `manifest.json`，告别重复生成样板图。

---

## 实际效果预览

### 标准网格总览态（`01–06` 纯数字编号 + 一行简洁概览）
![网格总览效果图](docs/preview_grid.png)

### 智能推荐 + 全库分类筛选态（`--topic --top --include-all`）
![全库分类筛选效果图](docs/preview_library.png)

### 点击放大细看态（高清预览 + 详细参数与标签）
![点击放大效果图](docs/preview_zoom.png)

---

## 可自由扩展的应用场景

本工具不绑死任何单一领域，只需替换 `manifest.json` 与图片，即可无缝扩展到一切“需要让用户看图选方案”的场景：

| 适用场景 | 推荐 `aspect_ratio` | 每张卡片展示内容 |
| :--- | :---: | :--- |
| **视频 / 动效视觉风格定调** | `16/9` 或 `9/16` | 真实渲染样片帧 + 一句大白话观感 + 专业技术做法 |
| **网站 / App 主题与配色比选** | `16/9` 或 `4/3` | 真实页面效果图（告别只给十六进制色号） |
| **封面 / 配图 / 海报构图挑选** | `16/9`、`3/4`、`1/1` | 多套候选构图并排对比 + 适用场景一句话说明 |
| **AI 生图 / 样片候选筛选** | 任意比例 | 把批量生成的样图放进网格，让用户看图拍板再放大投入 |

---

## 快速开始

### 1. 安装依赖

仅需 Python 3.9+ 与 `Pillow`：

```bash
pip install -r requirements.txt
```

### 2. 编写或持续扩充 `manifest.json`

支持纯数字编号（`01`、`02`…`40`、`100`）、自定义大类分组（`group`）、分页大小（`page_size`）、任意画幅比例（`16/9`、`9/16`、`4/3`、`1/1`）及全中文按钮文案：

```json
{
  "title": "请选择视觉主题方案",
  "subtitle": "点击任意卡片可放大查看细节",
  "back_label": "← 返回网格",
  "prev_label": "上一套",
  "next_label": "下一套",
  "all_group_label": "全部",
  "columns": 3,
  "page_size": 8,
  "aspect_ratio": "16/9",
  "items": [
    {
      "id": "01",
      "label": "暖黑剪辑桌叠纸风",
      "group": "纪录片",
      "image": "presets/01_dark_desk_collage.png",
      "summary": "暗炭色剪辑桌层叠实体纸卡，像商业纪录片一样有代入感。",
      "details": "配色：#171512 / #F3ECE1 / #E9C46A ｜ 适用：商业复盘、案例叙事",
      "tags": ["纪录片", "叠纸", "商业", "叙事"]
    }
  ]
}
```

随时用 `scripts/add_option.py` 从**远程图片 URL** 或**本地图片**一键追加新样板（自动按画幅裁切并顺延分配下一个纯数字编号）：

```bash
python scripts/add_option.py \
  --manifest examples/manifest.example.json \
  --image https://example.com/new_style.png \
  --label "工程蓝图测绘风" \
  --group "商业与数据" \
  --summary "精密蓝图线条与尺寸标注，适合硬核科技与产品拆解。" \
  --details "配色：#0F2A4A / #F4F7FA ｜ 适用：硬件发布、架构讲解" \
  --tags "蓝图,科技,硬件"
```

### 3. 一键生成自包含 HTML 画廊

**独立全览模式**（任意浏览器双击直接看，100% 离线可用）：
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --out dist/gallery.html \
  --width 720 --quality 80
```

**按主题智能推 Top-N + 一键切看全库分类模式**（样板库超过 10 套、40 套甚至上百套时的最佳用法）：
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --topic "data analytics workflow tutorial" \
  --top 4 \
  --include-all \
  --out dist/gallery_smart.html \
  --width 720 --quality 80
```

**原位注入模式**（适合 AI Agent 先用原生文件工具建好 Artifact HTML 壳以保留元数据，再自动注入真图）：
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --topic "商业复盘纪录片" \
  --top 6 \
  --include-all \
  --target path/to/agent_artifact_gallery.html \
  --width 680 --quality 78
```

**按数字编号手动筛选子集**：
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --out dist/gallery_subset.html \
  --ids 01,03,04,05
```

---

## 作为 AI Agent Skill 使用

仓库内置标准 [`SKILL.md`](SKILL.md)，可接入支持 Skill 的各类 AI 编程代理（Antigravity、Claude Code、Codex、Cursor 等）：

1. 将本项目目录放入你的 Agent 技能目录（例如 `~/.agents/skills/visual-choice-gallery`）。
2. 当需要让终端用户挑选视觉主题、配色、配图或样片风格时：
   - 调用 `build_gallery.py --topic "<本期主题>" --top 6 --include-all` 生成自包含真图 HTML，并通过内嵌标签（如 `<agent-embed>`）直接展示在聊天流里，**用户无需打开外部 PNG**；
   - 紧接在画廊下方附带原生单选/多选按钮（列出推荐的纯数字编号 `01 / 02 / 03 / ...`），用户看完上面的图、在下面一点即完成回传。

---

## 目录结构

```text
visual-choice-gallery/
├── README.md                    # 英文主文档
├── README_CN.md                 # 简体中文文档
├── CHANGELOG.md                 # 版本更新日志
├── SKILL.md                     # AI Agent 技能说明文件
├── LICENSE                      # MIT 开源协议
├── requirements.txt             # 极简 Python 依赖（仅 Pillow）
├── templates/
│   └── gallery_shell.html       # 响应式、离线零依赖模板（支持 Top-N、分类筛选、分页与点击放大）
├── scripts/
│   ├── build_gallery.py         # 清单转 Base64 自包含 HTML 构建脚本（支持 --topic 智能推荐）
│   └── add_option.py            # 一键追加 URL/本地样板脚本（纯数字 01..99, 100+ 自动顺延）
├── examples/
│   ├── manifest.example.json    # 6 套纯数字示例清单（01–06）
│   └── presets/                 # 6 张通用脱敏示例样板图（01–06）
└── docs/
    ├── preview_grid.png         # 标准网格模式实拍效果图
    ├── preview_library.png      # 智能推荐 + 全库分类筛选实拍效果图
    └── preview_zoom.png         # 点击放大模式实拍效果图
```

---

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。

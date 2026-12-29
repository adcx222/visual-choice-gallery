# visual-choice-gallery（通用可视化图片选择画廊）

[English](README.md) | **简体中文**

一个轻量、零服务端、开箱即用的**通用可视化图片选择画廊工具 & AI Agent Skill**——让终端用户在挑选视频风格、配色主题、配图方案、封面构图、网页皮肤或样片候选时，**直接看到「真实渲染图 + 一行简洁说明」**，支持点击放大细看，无需手动翻找外部 PNG 文件，也彻底告别纯文字盲选与假色块敷衍。

---

## 为什么做这个工具？

在和 AI 协作完成视觉相关任务时，有两个反复出现的高频痛点：

1. **视觉选择不能只给纯文字**：只用文字描述“新闻纸风 / 暖黑叠纸 / Riso 版画”，终端用户根本想象不出最终长什么样。
2. **聊天内嵌沙箱会拦截本地图片**：在 AI 对话内嵌 HTML 卡片（如 `<agent-embed>` 或隔离 iframe）里直接写相对路径 `<img src="a.png">`，会被沙箱拦截，最终只能掉回丑陋的纯色块占位。

**`visual-choice-gallery`** 用极简方案彻底解决这两个问题：
- **可复用样板清单**：用一份通用 `manifest.json` 管理常用视觉样板，跨项目直接亮图复用，不再每次重头生成样板图；
- **自包含 Base64 真图内嵌**：自动将本地图片压缩编码为 `data:image/jpeg;base64,...` 写进单个 HTML 文件（6 张 720px 高清图总计仅 ~200–250 KB），**零外链、不怕沙箱拦截、完全离线可用**；
- **「图片 + 一行概览」+ 点击放大**：网格页清爽展示每张图与一句话大白话概览，点任意卡片可当场高清放大查看详细做法与标签，并支持「上一套 / 下一套」切换对比。

---

## 实际效果预览

### 网格总览态（真实渲染图 + 一行简洁概览）
![网格总览效果图](docs/preview_grid.png)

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

### 2. 准备你的 `manifest.json`

支持自定义标题、列数（`2` 或 `3` 列）、任意画幅比例（`16/9`、`9/16`、`4/3`、`1/1` 等）以及按钮文案（可全中文）：

```json
{
  "title": "请选择视觉主题方案",
  "subtitle": "点击任意卡片可放大查看细节",
  "back_label": "← 返回网格",
  "prev_label": "上一套",
  "next_label": "下一套",
  "columns": 3,
  "aspect_ratio": "16/9",
  "items": [
    {
      "id": "A",
      "label": "新闻纸编辑部风",
      "image": "presets/A_editorial_newsprint.png",
      "summary": "暖米纸肌理搭配衬线标题与朱砂强调，克制耐看、像财经杂志动起来。",
      "details": "配色：#F3EBE0 / #1B1917 / #B8332A ｜ 适用：科普解说、专题封面、长文配图",
      "tags": ["纸媒质感", "克制", "暖色调"]
    }
  ]
}
```

### 3. 一键生成自包含 HTML 画廊

**独立文件模式**（任意浏览器双击直接看，100% 离线可用）：
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --out dist/gallery.html \
  --width 720 --quality 80
```

**原位注入模式**（适合 AI Agent 先用原生文件工具建好 Artifact HTML 壳以保留元数据，再用脚本自动把真图注入）：
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --target path/to/agent_artifact_gallery.html \
  --width 720 --quality 80
```

**按编号筛选子集**（比如只展示 `A,B,C,D` 四套）：
```bash
python scripts/build_gallery.py \
  --manifest examples/manifest.example.json \
  --out dist/gallery_abcd.html \
  --ids A,B,C,D
```

---

## 作为 AI Agent Skill 使用

仓库内置标准 [`SKILL.md`](SKILL.md)，可接入支持 Skill 的各类 AI 编程代理（Antigravity、Claude Code、Codex、Cursor 等）：

1. 将本项目目录放入你的 Agent 技能目录（例如 `~/.agents/skills/visual-choice-gallery`）。
2. 当需要让终端用户挑选视觉主题、配色、配图或样片风格时：
   - 先用本工具生成自包含真图 HTML，并通过内嵌标签（如 `<agent-embed>`）直接展示在聊天流里，**用户无需打开外部 PNG**；
   - 紧接在画廊下方附带原生单选/多选按钮（列出对应编号 `A / B / C / ...`），用户看完上面的图、在下面一点即完成回传。

---

## 目录结构

```text
visual-choice-gallery/
├── README.md                    # 英文主文档
├── README_CN.md                 # 简体中文文档
├── SKILL.md                     # AI Agent 技能说明文件
├── LICENSE                      # MIT 开源协议
├── requirements.txt             # 极简 Python 依赖（仅 Pillow）
├── templates/
│   └── gallery_shell.html       # 响应式、支持离线兜底的 HTML/JS 画廊模板
├── scripts/
│   └── build_gallery.py         # 清单转 Base64 自包含 HTML 构建脚本
├── examples/
│   ├── manifest.example.json    # 6 套通用示例清单
│   └── presets/                 # 6 张通用脱敏示例样板图
└── docs/
    ├── preview_grid.png         # 网格模式实拍效果图
    └── preview_zoom.png         # 点击放大模式实拍效果图
```

---

## 开源协议

本项目基于 [MIT License](LICENSE) 开源。

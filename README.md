# DailyReport

一个低成本的开发者周报生成工具（可选日报/月报）。它既可以作为 `skill` 被 Codex 等工具发现，也可以在支持插件命令的 AI 工具中显示为菜单命令。主路径是：对着 Git diff，由 AI 写面向人的周报。

## 功能特性

- 📊 **周报主路径** - 对目标周跑 Git diff，由 AI 写成任务周报
- 🔍 **多仓库支持** - 扫描工作区，自动发现和管理多个 Git 仓库
- 🧭 **动态仓库发现兜底** - 当配置中的 `repositories` 为空时，分析脚本会基于 `workspace_roots` 自动发现仓库
- 📝 **Obsidian 兼容** - 输出标准 Markdown，支持 YAML frontmatter 和标签
- 🤖 **AI 写周报** - 以 Git diff 为证据，生成面向人的任务周报
- 🔒 **只读安全** - 所有 Git 操作均为只读，不会修改仓库
- 🚀 **分析性能优化** - 多仓库分析使用线程池并发执行，降低周报等待时间

## 安装

### 要求

- Python 3.11+
- Git
- AI 工具: Codex、Claude Code、Cursor、Qoder、Antigravity 中的任意一种

## 支持矩阵

| 平台 | 安装方式 | Slash 命令菜单 | 自然语言触发 |
|------|----------|----------------|--------------|
| Claude Code | `claude plugin install` | ✅ | ✅ |
| Cursor | symlink 到 `~/.cursor/skills/` | ✅ | ✅ |
| Qoder | symlink 到 `~/.agents/skills/` | ✅ | ✅ |
| Codex | symlink 到 `~/.agents/skills/` | ❌ | ✅ |
| Antigravity | symlink 到 `~/.gemini/config/skills/` | ❌ | ✅ |

## 安装

### Claude Code

```bash
# 1. 添加 marketplace
claude plugin marketplace add nedhuohuo/DailyReport

# 2. 安装插件
claude plugin install daily-report
```

安装后即可在 `/` 菜单中使用：

```text
/daily-report:dr_init
/daily-report:dr_daily
/daily-report:dr_weekly
/daily-report:dr_monthly
/daily-report:dr_status
```

### Cursor

```bash
git clone https://github.com/nedhuohuo/DailyReport.git ~/.cursor/skills/daily-report
```

重启 Cursor，即可在 `/` 菜单中使用同名命令。

### Qoder

```bash
git clone https://github.com/nedhuohuo/DailyReport.git ~/.agents/daily-report
mkdir -p ~/.agents/skills
ln -s ~/.agents/daily-report/skills/daily-report ~/.agents/skills/daily-report
```

重启 Qoder，即可在 `/` 菜单中使用同名命令。

### Codex

```bash
git clone https://github.com/nedhuohuo/DailyReport.git ~/.codex/daily-report
mkdir -p ~/.agents/skills
ln -s ~/.codex/daily-report/skills/daily-report ~/.agents/skills/daily-report
```

重启 Codex，通过自然语言触发（不支持菜单命令）：

```text
生成今天的日报 / 生成本周周报 / 初始化 DailyReport
```

### Antigravity

```bash
mkdir -p ~/.gemini/config/skills
ln -s /path/to/DailyReport/skills/daily-report ~/.gemini/config/skills/daily-report
```

通过自然语言触发（如「整理本周周报」「生成本周周报」）。

## 使用方法

### 初始化配置

首次使用前需要初始化配置:

```text
/daily-report:dr_init
```

初始化过程会:
1. 询问一个或多个工作区根目录（存放 Git 仓库的位置）
2. 询问 Obsidian 仓库目录（报告输出位置）
3. 校验 Obsidian 路径是否存在，不存在时先确认是否创建
4. 扫描并发现 Git 仓库
5. 保存配置到 `~/.config/dailyreport/config.json`

### 生成周报（主路径）

```text
/daily-report:dr_weekly
```

或说: "根据 Git diff 生成本周周报"

始终对目标周跑 `dr_analyze.py --diff`，再由 AI 按 diff 写正文。不会读取日报来代替分析。

参数:
- `--week=YYYY-Www` - 指定 ISO 周（默认: 当前周）
- `--date=YYYY-MM-DD` - 指定该日期所在周
- `--level=brief|standard|detailed` - 详细程度（默认: brief）
- `--reporter=` - 周报标题中的汇报人

### 可选：日报 / 月报

日报是独立的 Git 活动记录，**不作为周报输入**。月报只汇总已有周报；没有周报时先生成周报。

```text
/daily-report:dr_daily
/daily-report:dr_monthly
/daily-report:dr_status
```

### 详细程度说明

| 级别 | 日报（可选） | 周报 |
|------|------|------|
| **brief** | 每个仓库: 提交数 + 一行总结 | 少量任务主题 + 状态表 |
| **standard** | 提交列表 + 关键文件变更 | 任务主题展开到子项 |
| **detailed** | 逐提交分析 + 完整 diff | 更细的事实与验证说明 |

## 项目结构

```
DailyReport/
├── .claude-plugin/       # Claude Code 插件清单
├── .cursor-plugin/       # Cursor 插件清单
├── .codex/               # Codex 安装说明
├── commands/             # 插件级菜单命令入口
├── skills/
│   └── daily-report/
│       ├── SKILL.md
│       ├── commands/     # 兼容旧布局的命令说明
│       ├── references/
│       ├── scripts/
│       └── templates/    # 日报/周报/月报 Markdown 模板，以及锁定的周报 HTML 样式
└── README.md
```

## 配置说明

配置文件位置: `~/.config/dailyreport/config.json`

```json
{
  "version": 1,
  "workspace_root": "/path/to/android/artigence",
  "workspace_roots": [
    "/path/to/android/artigence",
    "/path/to/ios/artigence"
  ],
  "output": {
    "vault_dir": "/path/to/obsidian/vault",
    "base_folder": "DailyReport",
    "daily_folder": "daily",
    "weekly_folder": "weekly",
    "monthly_folder": "monthly"
  },
  "defaults": {
    "level": "standard",
    "language": "zh-CN"
  },
  "repositories": [],
  "scan_settings": {
    "max_depth": 5,
    "skip_dirs": ["node_modules", "vendor", "__pycache__", ".venv", "venv", "dist", "build", ".build", "Pods", ".gradle"],
    "skip_diff_patterns": ["*.lock", "*-lock.json", "*.min.js", "*.min.css", "*.map", "*.pbxproj", "*.podspec.json", "*.xcworkspacedata", "*.xcscheme", "Pods/*", "*/Pods/*", "dist/*", "build/*", ".next/*", "coverage/*", "__snapshots__/*"]
  }
}
```

说明：
- 报告输出以 `skills/daily-report/templates/daily.md`、`weekly.md`、`monthly.md` 为模板
- 周报默认同时输出 Markdown 与锁定样式 HTML，可通过 `dr_render.py --type weekly --html-output` 基于 `skills/daily-report/templates/weekly.html` 自动生成（原样保留 `<style>`）
- 周报始终基于 `dr_analyze.py --diff`，由 AI 写任务正文；`dr_render.py` 负责填充 frontmatter、标题与锁定 HTML 模板，正文必须由 AI 传入
- 日报是可选独立产物，不参与周报生成
- 月报只汇总已有周报
- `repositories` 为空时，`dr_analyze.py` 会回退到基于 `workspace_roots` 的动态发现模式
- 推荐仍然通过 `/daily-report:dr_init` 注册仓库，这样可以保留每个仓库的绑定用户和注册时间

## 输出示例

报告将保存到 Obsidian 仓库的以下位置:

- 日报: `<vault>/DailyReport/daily/2026-04-08.md`
- 周报: `<vault>/DailyReport/weekly/2026-W14.md`（HTML 同目录 `2026-W14.html`，样式固定为 `templates/weekly.html`）
- 月报: `<vault>/DailyReport/monthly/2026-04.md`

日报/周报/月报的 frontmatter 会包含结构化统计字段，便于在 Obsidian Dataview 中查询：

```yaml
---
title: "日报 2026-04-08"
date: 2026-04-08
type: daily-report
level: standard
repos_scanned: 12
repos_active: 3
commits_total: 9
authors: [nedhuo]
groups: [DailyReport, goodstudy]
tags:
  - daily-report
  - 2026-04
generated: 2026-04-08T08:00:00
---
```

`standard` 和 `detailed` 日报还应将无活动仓库分为三类展示：
- 近 7 天内活跃：显示仓库名和最后提交日期
- 90 天以上沉默：单独列出，方便识别废弃仓库
- 其他无活动仓库：只显示数量

## 版本历史

参见 [CHANGELOG.md](./CHANGELOG.md)

## 许可证

MIT

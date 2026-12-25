# DailyReport 命令参考

## 命令总览

| 命令 | 功能 | 默认行为 | 参数 |
|------|------|---------|------|
| `/daily-report:dr_weekly` | **核心。** 从 Git diff 由 AI 写周报 | 始终 `--diff` 分析 + AI 正文 | `--week=`、`--date=`、`--level=`、`--reporter=` |
| `/daily-report:dr_init` | 交互式初始化 | 配置工作区、扫描注册仓库 | — |
| `/daily-report:dr_status` | 查看状态 | 展示配置和仓库信息 | — |
| `/daily-report:dr_daily` | 可选日报 | 与周报无关，不作为周报输入 | `--level=`、`--date=` |
| `/daily-report:dr_monthly` | 可选月报 | 只汇总已有周报 | `--level=` |

---

## /daily-report:dr_init

交互式初始化配置。首次使用时创建配置文件，后续使用时可新增仓库。

### 执行流程

1. **检查配置文件是否存在** `~/.config/dailyreport/config.json`
   - 不存在 → 首次初始化模式（收集全部配置）
   - 已存在 → 追加模式（仅扫描新增仓库）

2. **首次初始化时，交互式收集**：
   - 一个或多个工作区根目录路径（必填，可同时包含 Android 与 iOS 工程目录）
   - Obsidian vault 目录路径（必填）
   - 默认详细度（可选，默认 standard）
   - 在写入配置前必须校验 vault 路径存在；若不存在，先询问是否创建

3. **扫描仓库**：
   ```bash
   SKILL_DIR="<skill 安装路径>"
   python3 "$SKILL_DIR/scripts/dr_scan.py" --workspace "<工作区路径>"
   python3 "$SKILL_DIR/scripts/dr_scan.py" --workspace "<Android 工作区>" --workspace "<iOS 工作区>"
   ```
   追加模式使用 `--config ~/.config/dailyreport/config.json --detect-new`，会扫描配置中的全部 `workspace_roots`。

4. **展示扫描结果**：以表格展示发现的仓库及绑定的 Git 用户信息。用户确认后写入配置。

5. **创建输出目录**：
   ```
   <vault_dir>/<base_folder>/daily/
   <vault_dir>/<base_folder>/weekly/
   <vault_dir>/<base_folder>/monthly/
   ```

### 注意事项

- Git 用户信息为只读展示，修改需在仓库中执行 `git config` 后重新扫描
- 追加模式不会删除已注册的仓库，仅添加新发现的
- 如需删除已注册仓库，手动编辑 `config.json`

---

## /daily-report:dr_daily

可选的独立日报。不作为周报输入。

### 参数

| 参数 | 格式 | 默认值 | 说明 |
|------|------|--------|------|
| `--date` | YYYY-MM-DD | 今天 | 指定生成哪天的日报 |
| `--level` | brief/standard/detailed | standard | 详细度等级 |

### 执行流程

1. **加载配置**：读取 `config.json`，不存在则提示执行 `/daily-report:dr_init`
   - 若 `repositories` 为空，则回退到基于 `workspace_roots` 的动态仓库发现
2. **调用分析脚本**（日报默认开启 diff）：
   ```bash
   python3 "$SKILL_DIR/scripts/dr_analyze.py" \
     --config ~/.config/dailyreport/config.json \
     --from <date> --to <date+1> --diff
   ```
3. **接收 JSON 分析数据**
4. **按模板渲染报告**：调用 `dr_render.py --type daily`，使用 `templates/daily.md` 填充 frontmatter、概览、仓库详情、提交记录、关键变更和新发现仓库。
5. **写入文件**：`<vault>/DailyReport/daily/<YYYY-MM-DD>.md`
6. **展示结果**：输出文件路径和内容摘要

### 结果字段说明

日报 frontmatter 应包含以下结构化字段，便于 Dataview 统计：
- `repos_scanned`
- `repos_active`
- `commits_total`
- `authors`
- `groups`（存在分组信息时）

在 `standard` 和 `detailed` 模式下，无活动仓库应分为：
- 近 7 天活跃：显示仓库名和最后提交日期
- 90 天以上沉默：单独列出
- 其余无活动仓库：仅展示数量

### 输出示例路径

```
~/ObsidianVault/DailyReport/daily/2026-04-07.md
```

---

## /daily-report:dr_weekly

从 Git diff 生成周报。这是唯一主路径：始终跑 `dr_analyze.py --diff`，由 AI 写正文。禁止用日报汇总替代。

### 参数

| 参数 | 格式 | 默认值 | 说明 |
|------|------|--------|------|
| `--week` | YYYY-Www | 当前 ISO 周 | 指定周 |
| `--date` | YYYY-MM-DD | — | 指定该日期所在 ISO 周 |
| `--level` | brief/standard/detailed | brief | 详细度等级 |
| `--reporter` | 字符串 | config / 作者名 | 周报标题中的汇报人 |

没有 `--diff` 开关。周报分析始终带 `--diff`。

### 执行流程

1. **加载配置**
2. **计算周范围**：ISO 周一 ~ 周日（可用 `--week` / `--date`）
3. **始终调用分析脚本**（自动按本地零点时区边界，仅扫描 `--branches --remotes`，排除 checkpoint 与 stash）：
   ```bash
   python3 "$SKILL_DIR/scripts/dr_analyze.py" \
     --config ~/.config/dailyreport/config.json \
     --from <monday> --to <sunday+1> --diff
   ```
   若单仓库 `diff_content` 触发 50KB 截断上限，须补查被省略提交的 `--stat` 和关键文件，不能只凭 commit 标题补写。
4. **AI 根据 diff 写正文**（事实提取 → 合并为任务主题，以最终净交付为准）。不要把 `dr_render.py` 从 commit 推测出的占位正文当作成品。
5. **默认同时写入 Markdown 与锁定样式 HTML**：`<vault>/DailyReport/weekly/<YYYY>-W<WW>.md`（frontmatter `source: diff-analysis`）与同目录 `<YYYY>-W<WW>.html`（通过 `dr_render.py --html-output` 套用 `templates/weekly.html`，禁止改写锁定 `<style>`）。

### 周报内容质量要求

- 周报正文固定三节：`一、本周总结`、`二、本周任务完成情况`、`三、下周工作计划`。
- 本周总结写几块工作及其结果，一段 3 到 5 句。结果句里点明本周是新增、优化还是修复。不要把任务表逐行缩写进总结，不要把表格里的分项、阈值、格式和边界情况再写一遍。禁止短句连排。
- 标题格式：`{汇报人}汇报周期: YYYY年M月D日 — YYYY年M月D日`（明确本周起止日期）。
- 任务完成情况使用表格罗列事项与状态：`<font color="blue">进行中</font>`、`✅ 已完成`（不用绿色）、`<font color="red">存在风险</font>`；代码完整默认标完成，明确半成品标进行中并先向用户确认阻碍原因与预计完成时间（禁止 AI 编造 ETA）。
- 任务表每一行正文以 `新增`、`优化` 或 `修复` 起句，这些词直接写入正文，不加冒号。新增能力用新增，改进已有行为用优化，纠正缺陷用修复。
- 周报正文以任务/功能为核心，不以仓库为核心；Android 与 iOS 同周同一业务能力合并为一个任务。
- 周内多轮修改或「先增后删」以最终净交付为准；已回退或仅存于 checkpoint 的提交不得按已完成写入。
- 新发现仓库必须纳入本周期提交分析；`new_repos_detected` 只作为元信息保留。
- 正文不得输出 commit hash、文件变更数、代码增删行、仓库活跃/沉默统计，也不直接暴露内部类名、文件路径或接口 URL。
- 无法确认需求名称时，任务标题留空，只在状态表中排列具体事项。
- 多个相关 commit 必须聚合成少量功能主题，避免逐 commit 罗列；每个任务表不超过 5 行。
- 宿主 App 的依赖版本调整不单独建任务；仅在有独立支撑工作（文档、图标替换等）时才建 `任务N：其他`。
- 面向用户的页面/模块不能被泛化合并掉；例如面试管理页面相关工作应独立归为 `面试管理页面建设与优化`。
- 宿主产品名称使用固定映射：`zhb-AppShell` 为“挚护办”，`zhy-AppShell`、`zhy-ModuleMain` 与 `zhyi` 为“挚护易”；禁止将 `zhy` 解释为“挚护医”。
- 下周工作计划保持为 2 到 4 条轻量保守草稿（供用户后续手动补充/改写），仅源自本周收尾或验收，禁止编造未确认排期或带入已排除/回退项。

### 周报生成复利流程

周报必须先从代码差异中提取足够多的事实，再合并成少量业务周报事项：

1. 从 diff 路径和代码语义提取页面、接口、ViewModel、Repository、Model、Layout、Dialog、Adapter、资源等事实。
2. 先保留详细任务点，不急于压缩。
3. 再按业务需求/页面/能力合并同类项，输出为 `任务一/二/三`。
4. 独立支撑工作（文档、图标替换等）进入 `任务N：其他`；纯附属依赖版本调整不建「其他」。
5. 大业务块必须展开关键子任务（编号子节或表格行），并为每项填写状态。

### 数据来源标注

周报 frontmatter 的 `source` 固定为 `diff-analysis`。

---

## /daily-report:dr_monthly

可选。只汇总本月已有周报。不要用日报或全月 Git 分析代替缺失的周报；缺周先跑 `/daily-report:dr_weekly`。

### 参数

| 参数 | 格式 | 默认值 | 说明 |
|------|------|--------|------|
| `--level` | brief/standard/detailed | brief | 详细度等级 |

### 执行流程

1. **加载配置**
2. **计算本月范围**
3. **读取** `<vault>/DailyReport/weekly/` 中覆盖本月的周报
4. **无周报时停止**，提示先生成周报
5. AI 汇总周报后写入 `<vault>/DailyReport/monthly/<YYYY>-<MM>.md`，`source: weekly-summary`

---

## /daily-report:dr_status

查看当前配置状态和已注册仓库信息。

### 执行流程

1. **读取配置文件**
2. **格式化展示**：
   - 全部工作区根目录
   - Obsidian vault 输出目录
   - 默认详细度
   - 已注册仓库列表（表格：名称、路径、Git 用户、注册时间）
   - 最近生成的报告文件（最近 5 个）
3. **配置不存在时**：提示用户执行 `/daily-report:dr_init`

---

## 脚本调用约定

所有 Python 脚本位于 Skill 目录下的 `scripts/` 子目录。

### 路径定位

```bash
SKILL_DIR="$(dirname "$(readlink -f ~/.agents/skills/daily-report/SKILL.md 2>/dev/null || readlink -f ~/.gemini/config/skills/daily-report/SKILL.md)")"
```

### 脚本接口

| 脚本 | 输入 | 输出 | 用途 |
|------|------|------|------|
| `dr_scan.py` | `--workspace`（可重复）或 `--config` | JSON (stdout) | 仓库扫描 |
| `dr_analyze.py` | `--config --from --to [--diff]` | JSON (stdout) | Git 分析 |
| `dr_render.py` | `--type --input [--output] [--html-output]` | Markdown / HTML | 模板渲染 |

- 所有脚本通过命令行参数接收输入
- `dr_scan.py` 和 `dr_analyze.py` 正常输出为 JSON 格式到 stdout
- `dr_render.py` 正常输出为 Markdown；指定 `--output` 时直接写入报告文件
- 错误信息输出到 stderr
- 非零退出码表示执行失败

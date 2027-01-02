# Chan's Skills

为 Codex 整理的个人技能库，覆盖需求澄清、多代理协作、Token 用量复盘、代码学习、调研、前端设计和科研组会汇报。

[提问与协作](#提问与协作) · [代码库理解](#代码库理解) · [调研与前端设计](#调研与前端设计) · [科研汇报](#科研汇报) · [学术写作与科研](#学术写作与科研) · [安装与使用](#安装与使用)

## 提问与协作

- **[clarify-queation](.agents/skills/clarify-queation/SKILL.md)**<br>
  把模糊的需求整理成可以直接交给 AI 的问题。适合希望通过一轮简短补问找准重点时使用。
- **[grill-me](.agents/skills/grill-me/SKILL.md)**<br>
  在动手前逐轮审视方案。问题编号，每题附推荐答案，只有依赖已明确的决定才放进当前一轮。
- **[context-human-alignment](.agents/skills/context-human-alignment/SKILL.md)**<br>
  忘了当初为什么这样选、担心 AI 理解偏了，或想把问题问得更完整时使用。[查看三种用法与示例](#上下文与人类意图对齐)
- **[multi-agent-collaboration](.agents/skills/multi-agent-collaboration/SKILL.md)**<br>
  在长会话中启用一次，主控就能按需分派后续任务、复核成果，遇到关键取舍再与你商量。[查看分工与长任务示例](#多代理协作)
- **[token-usage](.agents/skills/token-usage/SKILL.md)**<br>
  在侧边会话输入 `$token-usage`，查看主会话最近一次多代理或长任务中每个代理的用量。[查看统计范围与依赖](#token-用量复盘)
- **[skill-sync](.agents/skills/skill-sync/SKILL.md)**<br>
  手动同步个人技能。先建或复用 GitHub Issue，发布后补充排查过程、选择理由、验证结果和提交链接。

### 上下文与人类意图对齐

手动输入 `$context-human-alignment`，接着用自己的话说你想弄清什么。三种用法可以组合。默认只读讨论，确认“理解正确”后仍由你决定何时开始执行。

**上下文恢复 · 隔了几天，想找回之前的思路**

> `$context-human-alignment` 我记得上次定了先做离线版，但忘了为什么。帮我回顾当时的取舍、已经验证的结果和还没解决的问题。

在临时会话里，如果看不到原聊天，附上原会话链接或相关片段。讨论完可以接着说“把这次确认的修正、仍有效的约束和待定项整理成一段，我带回原会话”。

**意图对齐 · 想在开工前检查双方理解是否一致**

> `$context-human-alignment` 我想让异地同事协助整理录音，但之前约定过音频只能留在本机。先复述你理解的目标，指出什么情况下会越过这个边界。

**提问增强 · 只有一个想法，担心遗漏重要条件**

> `$context-human-alignment` 我想做一个能上传论文并问答的知识库。帮我检查这句话还缺什么，优先问最影响结果的问题，再给我一版可复制的完整提问。

比如 AI 问“1. 单篇精读还是跨论文比较？2. 论文能否发给外部服务？”，并建议答案附出处和页码。你可以回复“1. 跨论文比较。2. 仅本地处理。其余按推荐，帮我合成最终提问”。

### 多代理协作

适合在同一聊天里持续推进多个模块的开发、调试或实验。主控沿用你选的聊天模型，按问题自动切换讨论、调查和执行。子代理负责批量处理和完整检查，主控根据摘要抽查关键案例与异常，减少原始材料占用的上下文。

**开场时调用一次**，说清长期目标、分工偏好和当前边界。下面以持续优化一个原型为例。

```text
$multi-agent-collaboration
本会话要以已有原型为基线，逐个验证各模块的改进方案。
你负责统筹和验收，按需分派批量审阅和调试。每项长任务由同一人负责启动、监督和收尾。
子代理使用 GPT-6.2 Sol，推理强度至少 High。
重要计划和验证结果沿用项目文档目录。
现在只确认你理解的目标和协作约定，等我给出第一个任务。
```

模型和推理档是这个例子的偏好。省略这一行时，主控按任务需要和可用模型选择。

**后续直接说任务**，同一聊天里无需重复输入 Skill 名。比如先调查，再授权一次小范围验证。

> 先查清这四个案例为什么失败，结合代码和日志给我解释。这轮只读。

> 按刚才讨论的方案改输入校验，用四个案例复测，再跑原有回归测试。把验证结果记到计划里。

说“这次由你独立处理”可以临时调整分工，说“暂停多代理协作”或“退出多代理协作”可以结束持续调度。独立新聊天默认使用普通模式。

**下载或批量作业**可以直接交代完成条件。

> 继续上次的批量生成，先查在途任务，只补缺失项。让脚本等待，结束后核对清单，报成功数、失败数和首个异常。

主控把[执行规范](.agents/skills/multi-agent-collaboration/references/worker-rules.md)传给独立子代理。负责人优先使用已有完成通知，也可用 [Python 等待脚本](.agents/skills/multi-agent-collaboration/scripts/wait_for_job.py)监督前台命令、退出码文件或自定义状态。等待超时后先核实现场。工具可能要求续等，脚本无法唤醒已结束的聊天。

遇到特殊队列或多进程作业，执行者可以在授权范围内编写并验证适配脚本。默认把脱敏源码和验证说明存到本机 `~/.local/share/multi-agent-collaboration/supervisors/`，按日期和类别分目录。用 `python3 scripts/supervisors.py summary` 在技能目录查看分类统计。候选样本经用户确认后再纳入技能。[查看长任务与归档指南](.agents/skills/multi-agent-collaboration/references/long-jobs.md)

### Token 用量复盘

主任务完成后，从该聊天打开侧边会话，输入一行即可。无需预先启用多代理协作。

```text
$token-usage
```

默认分析来源主会话最近一次已完成、包含派工或持续至少 5 分钟的请求。没有符合条件的请求时，取最近一次已完成请求。直接在普通聊天中调用会分析当前聊天。也可以说“`$token-usage` 只看最后一轮”，或附上同一台主机上的目标会话链接。

报告按主控、各级子代理和合计分列缓存输入、未缓存输入、输出和模型调用次数，附耗时与排查建议。输出已含推理。等待超时和长回显是排查线索，不能直接换算成可节省的 Token。

**本机依赖**。在有 Codex 日志的主机上运行。脚本已用 Python 3.12 测试。安装 [ccusage](https://github.com/ccusage/ccusage) 后可离线交叉核对同日会话总量，例如用 npm 安装已验证版本 `npm install -g ccusage@20.1.7`。读取 `.jsonl.zst` 历史日志还需 `zstd` 命令。

[复盘脚本](.agents/skills/token-usage/scripts/review.py)按本地请求记录去重并归属到指定轮次。缺少 ccusage 时会说明核对限制。缺少可用的逐请求记录时无法可靠拆分单轮。调用时运行一次，不启动后台监控。

## 代码库理解

- **[how](.agents/skills/how/SKILL.md)**<br>
  解释某个模块或流程如何工作。适合快速追踪一条请求、一次状态变化或一个功能入口。
- **[codebase-explainer](.agents/skills/codebase-explainer/SKILL.md)**<br>
  从 Python、JS/TS 或 Go 的导入关系生成依赖图，找到入口文件、核心模块与调用边界。
- **[source-reading](.agents/skills/source-reading/SKILL.md)**<br>
  分章精读大型仓库，产出带源码定位的指南、课程或 HTML 书稿。
- **[fireworks-open-eli5](.agents/skills/fireworks-open-eli5/SKILL.md)**<br>
  把概念、模块或事故过程做成交互式离线 HTML，方便讲清一个关键机制。

先用 `codebase-explainer` 找入口，再用 `how` 查一条路径，或用 `source-reading` 深入精读。遇到反射、依赖注入或跨服务调用时，用代码和测试复核静态依赖图。

## 调研与前端设计

- **[paper-brief-zh](.agents/skills/paper-brief-zh/SKILL.md)**<br>
  按 A 快速了解、B 方法精读、C 深度研究整理中文图文简报。三档都完整翻译摘要，结合引言讲清任务和研究动机。可指定论文，也可先按研究方向选文。
- **[gemini-deep-research](.agents/skills/gemini-deep-research/SKILL.md)**<br>
  将复杂调研拆成独立方向，核对一手来源，再汇总为带引用的报告。
- **[gemini-frontend-design](.agents/skills/gemini-frontend-design/SKILL.md)**<br>
  按页面用途设计首屏、排版、配色和动效，并检查桌面与手机上的实际效果。

## 科研汇报

- **[research-meeting-slides](.agents/skills/research-meeting-slides/SKILL.md)**<br>
  制作、重排或审阅中英文科研组会 PPT。参考[组会样页与空白模板](.agents/skills/research-meeting-slides/references/visual-style.md)，每页突出一组证据。复杂方法图单独维护，组会稿插入整图，定量消融使用原生三线表。

## 学术写作与科研

[Supervisor-Skills 索引与安装](docs/supervisor-skills.md) 收录 12 个学术技能。技术论文从 `tech-paper-template` 开始，也可直接查 `paper-writer`、`paper-polish` 和投稿前审阅。仓库通过 Git 子模块固定上游版本，可整套拉取或按需安装。

## 安装与使用

**在仓库中使用。** 目录位于 [`.agents/skills/`](.agents/skills/)，可随仓库版本管理。

**在其他项目中使用。** 把所需 Skill 的整个目录复制到个人 Codex 技能目录 `~/.codex/skills/`。维护用的 Windows 本机路径为 `C:/Users/Administrator/.codex/skills/`。更新时先核对上游变更和许可证，再同步常用副本。

- `$grill-me` 帮我审视把现有命令行工具改成 Web 应用的方案。
- `$multi-agent-collaboration` 本会话持续优化当前项目，你按需分工。先梳理启动入口和测试方法。
- `$skill-sync multi-agent-collaboration` 同步指定技能并归档。只输入 `$skill-sync` 可处理本轮明确改动的技能。默认目标为 `Chanshang/Chans-Skills`，维护其他副本时请指定仓库。

<details>
<summary>调用细节与迁移</summary>

- **clarify-queation** 是仓库原创 Skill，显示名保留 `clarify queation`。可用 `$clarify-queation`，也可以说“请帮我澄清问题”。每轮通常问 2～4 个，最多 5 个，可回答“不知道”。普通的模糊问题、讨论 Skill 本身或明确要求跳过澄清时，保持普通对话。更多场景见[问答样例](.agents/skills/clarify-queation/references/examples.md)。
- **grill-me** 的 Codex 版将上游 `grilling` 的完整访谈规则放入单个 Skill，可直接手动调用。
- **multi-agent-collaboration** 由原协作 Skill 更名而来。迁移时更新目录和个人 `AGENTS.md` 中的调用名，并保留 [手动启用配置](.agents/skills/multi-agent-collaboration/agents/openai.yaml)。

如需在同一聊天中接续协作约定，可以把下面这段放入个人 `~/.codex/AGENTS.md`，替换旧版按单次任务启用的规则。

> 用户手动调用 `$multi-agent-collaboration` 或明确同意启用后，按 `~/.codex/skills/multi-agent-collaboration/SKILL.md` 在当前聊天持续协作。后续任务按需自主派发子代理，沿用最新分工及模型约定，直到用户暂停或退出。接续时若当前聊天记录或摘要表明已启用，按需重读该文件。独立新聊天默认普通模式。未启用时，若独立分工明显有益，可简短建议一次，由用户选择。

</details>

## 来源与许可证

<details>
<summary>查看上游版本与许可证</summary>

- `grill-me` · [mattpocock/skills @ de544d8](https://github.com/mattpocock/skills/tree/de544d8daf3a6da0c6e55fee8b0c136bef0b1b8e/skills/productivity) · [MIT](.agents/skills/grill-me/LICENSE)
- `source-reading` · [UnknownObject777/chenhao-skills @ 0bd22fe](https://github.com/UnknownObject777/chenhao-skills/tree/0bd22fe4fcb427e5da85204dc5db9daf96548828/source-reading) · [MIT](.agents/skills/source-reading/LICENSE)
- `fireworks-open-eli5` · [UnknownObject777/chenhao-skills @ 0bd22fe](https://github.com/UnknownObject777/chenhao-skills/tree/0bd22fe4fcb427e5da85204dc5db9daf96548828/fireworks-open-eli5) · [Apache-2.0](.agents/skills/fireworks-open-eli5/LICENSE)
- `codebase-explainer` · [milad-ahmd/agent-skills @ 81d4841](https://github.com/milad-ahmd/agent-skills/tree/81d48414f0c413a32c97524b60386c463c85e6a7/skills/codebase-explainer) · MIT
- `how` · [poteto/how @ b1ef429](https://github.com/poteto/how/tree/b1ef42969ea7a2bb50aa26c2480274828a0385e7/skills/how) · MIT
- `gemini-deep-research` · [Google Gemini DemoLab @ 482f4ef](https://github.com/google-gemini/demolab/tree/482f4ef68d6faf4daca4443aca7a63d073f8f21d/skills/deep-research) · [Apache-2.0](.agents/skills/gemini-deep-research/LICENSE)。在本仓库更名以便与已有的 `deep-research` 区分。
- `gemini-frontend-design` · [Google Gemini DemoLab @ 482f4ef](https://github.com/google-gemini/demolab/tree/482f4ef68d6faf4daca4443aca7a63d073f8f21d/skills/gemini-frontend-design) · [Apache-2.0](.agents/skills/gemini-frontend-design/LICENSE)

[show-me](https://github.com/UnknownObject777/chenhao-skills/tree/main/show-me) 可按问题选择调用树、文件树、Mermaid 或 HTML 来解释代码。其源目录未发现独立许可证，目前仅保留来源链接。

</details>

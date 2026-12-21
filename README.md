# Chan's Skills

为 Codex 整理的个人技能库，覆盖需求澄清、多代理协作、代码学习、调研、前端设计和科研组会汇报。

[提问与协作](#提问与协作) · [代码库理解](#代码库理解) · [调研与前端设计](#调研与前端设计) · [科研汇报](#科研汇报) · [安装与使用](#安装与使用)

## 提问与协作

- **[clarify-queation](.agents/skills/clarify-queation/SKILL.md)**<br>
  把模糊的需求整理成可以直接交给 AI 的问题。适合希望通过一轮简短补问找准重点时使用。
- **[grill-me](.agents/skills/grill-me/SKILL.md)**<br>
  在动手前逐轮审视方案。问题编号，每题附推荐答案，只有依赖已明确的决定才放进当前一轮。
- **[context-human-alignment](.agents/skills/context-human-alignment/SKILL.md)**<br>
  忘了当初为什么这样选、担心 AI 理解偏了，或想把问题问得更完整时使用。[查看三种用法与示例](#上下文与人类意图对齐)
- **[multi-agent-collaboration](.agents/skills/multi-agent-collaboration/SKILL.md)**<br>
  由当前聊天模型调查、制定计划和验收，自行决定是否并行取证。计划存到项目的惯用文档目录，通用任务默认用 `~/docs/plans/`，批准后进入执行。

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
  制作、重排或审阅中文科研组会 PPT，按实验结果组织页面，用可编辑三线表呈现方法对比、定量消融和统计数据。

## 安装与使用

**在仓库中使用。** 目录位于 [`.agents/skills/`](.agents/skills/)，可随仓库版本管理。

**在其他项目中使用。** 把所需 Skill 的整个目录复制到个人 Codex 技能目录 `~/.codex/skills/`。维护用的 Windows 本机路径为 `C:/Users/Administrator/.codex/skills/`。更新时先核对上游变更和许可证，再同步常用副本。

- `$grill-me` 帮我审视把现有命令行工具改成 Web 应用的方案。
- `$multi-agent-collaboration` 梳理当前项目的启动入口和测试方法。

<details>
<summary>调用细节与迁移</summary>

- **clarify-queation** 是仓库原创 Skill，显示名保留 `clarify queation`。可用 `$clarify-queation`，也可以说“请帮我澄清问题”。每轮通常问 2～4 个，最多 5 个，可回答“不知道”。普通的模糊问题、讨论 Skill 本身或明确要求跳过澄清时，保持普通对话。更多场景见[问答样例](.agents/skills/clarify-queation/references/examples.md)。
- **grill-me** 的 Codex 版将上游 `grilling` 的完整访谈规则放入单个 Skill，可直接手动调用。
- **multi-agent-collaboration** 由原协作 Skill 更名而来。迁移时更新目录和个人 `AGENTS.md` 中的调用名，并保留 [手动启用配置](.agents/skills/multi-agent-collaboration/agents/openai.yaml)。

希望在适合分工时收到提醒，可以把这段加到个人 `~/.codex/AGENTS.md`。

> 用户未调用 `$multi-agent-collaboration` 时，如果任务明显受益于独立分工和主控验收，可以提醒一次并说明收益，由用户选择启用或继续普通工作流。明确同意后读取 `~/.codex/skills/multi-agent-collaboration/SKILL.md` 并执行。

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

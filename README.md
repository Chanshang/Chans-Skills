# Chan's Skills

个人长期维护的 Agent Skills 集合。Skill 按 Codex 规范放在 .agents/skills/，可随仓库版本管理，并在此仓库中使用。

## 提问澄清

[clarify queation](.agents/skills/clarify-queation/SKILL.md) 帮助用户完善模糊、覆盖不足或没有直击核心的问题。通过一轮简短补问，整理成可直接复制给 AI 的完整提问。通常一次提出 2～4 个问题，最多 5 个；允许回答“不知道”，用户要求继续深入时才追加问题。

主动调用示例：

```text
请帮我澄清问题：我想探索一个不熟悉的研究方向，但还说不清具体需求。
```

也可以使用 `$clarify-queation`。普通问题即使模糊也不会因此主动启动流程。引用调用短语、讨论技能设计或明确要求不要澄清时，同样不启动流程。

完整交互示例见[问答样例](.agents/skills/clarify-queation/references/examples.md)。该技能为本仓库原创内容，显示名称保留 `clarify queation`，目录和技能标识为 `clarify-queation`。本次已同步到服务器的 `/root/.codex/skills/clarify-queation/`。其他机器使用时，将该目录复制到对应的 Codex 技能目录，并确认技能已被发现。中文调用的实际识别效果需要在目标环境试用确认。

[grill-me](.agents/skills/grill-me/SKILL.md) 适合在动手前深入审视一项方案。它按轮次编号提问，每题附推荐答案。依赖上一轮决定的问题留到下一轮，项目事实由代理查证。

```text
$grill-me 帮我审视把现有命令行工具改成 Web 应用的方案，逐轮问我需要做哪些关键决定。
```

Codex 版将上游 `grilling` 的完整访谈规则放入 `grill-me`，可直接手动调用。来源为 [Matt Pocock Skills @ de544d8](https://github.com/mattpocock/skills/tree/de544d8daf3a6da0c6e55fee8b0c136bef0b1b8e/skills/productivity)，[MIT 许可证](.agents/skills/grill-me/LICENSE) 随目录保留。

## 代码库理解与源码学习

| Skill | 用途 | 来源版本 | 许可证 |
|---|---|---|---|
| source-reading | 把大型仓库精读成带源码引用的章节、课程或 HTML 书 | UnknownObject777/chenhao-skills @ 0bd22fe | MIT，原始许可证随文件保存 |
| fireworks-open-eli5 | 将单个概念、模块、工程权衡或事故做成证据标注的离线 HTML 讲解 | UnknownObject777/chenhao-skills @ 0bd22fe | Apache-2.0 |
| codebase-explainer | 解析 Python、JS/TS、Go 导入关系，生成架构说明和交互式 HTML 依赖图 | milad-ahmd/agent-skills @ 81d4841 | MIT，原始许可证随文件保存 |
| how | 对指定模块、功能或流程做结构化架构讲解；复杂问题可分角度探索并综合 | poteto/how @ b1ef429 | MIT，原始许可证随文件保存 |

完整来源路径：
- https://github.com/UnknownObject777/chenhao-skills/tree/0bd22fe4fcb427e5da85204dc5db9daf96548828/source-reading
- https://github.com/UnknownObject777/chenhao-skills/tree/0bd22fe4fcb427e5da85204dc5db9daf96548828/fireworks-open-eli5
- https://github.com/milad-ahmd/agent-skills/tree/81d48414f0c413a32c97524b60386c463c85e6a7/skills/codebase-explainer
- https://github.com/poteto/how/tree/b1ef42969ea7a2bb50aa26c2480274828a0385e7/skills/how

## 调研与前端设计

| Skill | 用途 | 来源版本 | 许可证 |
|---|---|---|---|
| [gemini-deep-research](.agents/skills/gemini-deep-research/SKILL.md) | 将复杂调研拆成并行检索方向，核验一手来源并汇总为带引用的报告 | [Google Gemini DemoLab @ 482f4ef](https://github.com/google-gemini/demolab/tree/482f4ef68d6faf4daca4443aca7a63d073f8f21d/skills/deep-research) | Apache-2.0 |
| [gemini-frontend-design](.agents/skills/gemini-frontend-design/SKILL.md) | 按页面用途设计首屏、排版、配色和动效，并检查桌面端和移动端效果 | [Google Gemini DemoLab @ 482f4ef](https://github.com/google-gemini/demolab/tree/482f4ef68d6faf4daca4443aca7a63d073f8f21d/skills/gemini-frontend-design) | Apache-2.0 |

Google 的研究 Skill 在本仓库使用 `gemini-deep-research` 标识，方便与已有的 `deep-research` 区分。

## 多代理协作

[multi-agent-collaboration](.agents/skills/multi-agent-collaboration/SKILL.md) 沿用当前聊天选择的模型与推理档。主控自主决定如何收集证据、是否并行做只读调查，以及怎样分工。计划先保存到项目惯用文档目录，通用任务默认使用 `~/docs/plans/`。主控展示计划与验收方法，等用户批准后执行和验收。

将整个 `.agents/skills/multi-agent-collaboration/` 目录复制到个人 Codex 技能目录，保留 `agents/openai.yaml` 中的手动启用设置。已有用户可将原目录与个人 `AGENTS.md` 中的旧调用名一并迁移。

```text
$multi-agent-collaboration 梳理当前项目的启动入口和测试方法，将计划保存到项目文档目录，最终交付带来源路径的中文说明。
```

如希望在合适的任务上收到提醒，将下面这段加入个人 `~/.codex/AGENTS.md`。同意后仅对当前任务启用。

> 用户未调用 `$multi-agent-collaboration` 时，如果任务明显受益于独立分工和主控验收，可以提醒一次并说明收益，由用户选择启用或继续普通工作流。明确同意后读取 `~/.codex/skills/multi-agent-collaboration/SKILL.md` 并执行。

## 安装说明

这些 Skill 同时保存在仓库的 .agents/skills/，并安装到本机 Codex 全局技能目录：
C:/Users/Administrator/.codex/skills/

仓库内版本用于追踪、复查和更新；全局副本用于在其他项目中调用。更新时先检查上游变更和许可证，再同步两处副本。

## 未复制的候选

[show-me](https://github.com/UnknownObject777/chenhao-skills/tree/main/show-me) 可按问题选择调用树、文件树、Mermaid 或 HTML 等视觉表达方式。不过源目录未发现独立许可证，本仓库只保留来源链接，不再分发其原始文件。

## 使用建议

先用 codebase-explainer 看模块和导入关系，再用 source-reading 选择一个真实问题逐章精读；对关键调用链用 fireworks-open-eli5 做可视化。需要快速解释单个模块或请求流程时，可直接使用 how。

代码图只表达静态分析能看到的关系。反射、依赖注入、运行时插件、HTTP/队列跨服务调用等内容仍需回到源码和测试核对。

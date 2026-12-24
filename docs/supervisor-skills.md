# Supervisor-Skills

上游为 [HKUSTDial/Supervisor-Skills](https://github.com/HKUSTDial/Supervisor-Skills)，由 Yuyu Luo 和贡献者维护。Chans-Skills 通过 `upstream/supervisor-skills` 子模块固定到 [`30759eb`](https://github.com/HKUSTDial/Supervisor-Skills/commit/30759eb2fb907f7263cbae40e2d9720f5294a526)。子模块保留上游目录与许可证。仓库主许可证为 [CC BY-NC-SA 4.0](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/LICENSE)，扩展 `drawio-reconstruction` 使用单独的 [MIT 许可证](https://github.com/HKUSTDial/Supervisor-Skills/blob/30759eb2fb907f7263cbae40e2d9720f5294a526/others/drawio-reconstruction/LICENSE)。

## 快速拉取整套

新检出时连同子模块拉取。

```bash
git clone --recurse-submodules https://github.com/Chanshang/Chans-Skills.git
```

已有 Chans-Skills 检出时，在仓库根目录同步。

```bash
git pull --ff-only
git submodule update --init -- upstream/supervisor-skills
```

源码位于 `upstream/supervisor-skills/skills/` 和 `upstream/supervisor-skills/others/`。安装可把所需技能的完整目录复制到个人 Codex 技能目录，默认是 `~/.codex/skills/`。已有同名技能时，先核对版本和本地改动。

## 按需安装到 Codex

只想安装几个技能时，可以直接把下面这段交给 Codex，无需先克隆 Chans-Skills。

> 用 `skill-installer` 从 `HKUSTDial/Supervisor-Skills` 的提交 `30759eb2fb907f7263cbae40e2d9720f5294a526` 安装 `skills/tech-paper-template`、`skills/paper-writer` 和 `skills/paper-polish`。已存在的同名技能保留。

## 技能索引

| Skill | 用途 | 上游目录 |
| --- | --- | --- |
| [tech-paper-template](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/tech-paper-template) | 梳理技术论文的问题、方法与验证逻辑 | `skills/` |
| [paper-writer](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-writer) | 按研究材料组织有证据支撑的论文段落 | `skills/` |
| [paper-polish](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/paper-polish) | 润色学术表达和中英稿件 | `skills/` |
| [intro-drafter](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/intro-drafter) | 梳理论文引言的动机和结构 | `skills/` |
| [idea-evaluator](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/idea-evaluator) | 评估研究点子的价值与可行性 | `skills/` |
| [pre-submission-reviewer](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/pre-submission-reviewer) | 从审稿人视角检查投稿前草稿 | `skills/` |
| [benchmark-paper-template](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/benchmark-paper-template) | 组织基准与评测论文 | `skills/` |
| [deep-research](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/deep-research) | 开展文献深度调研与引用核查 | `skills/` |
| [figure-designer](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/figure-designer) | 设计动机图、架构图和实验图 | `skills/` |
| [vibe-research-workflow](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/skills/vibe-research-workflow) | 组织 AI 辅助科研流程 | `skills/` |
| [drawio-reconstruction](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/others/drawio-reconstruction) | 将参考图重建成可编辑的 Draw.io 图 | `others/` |
| [rebuttal-guidance](https://github.com/HKUSTDial/Supervisor-Skills/tree/30759eb2fb907f7263cbae40e2d9720f5294a526/others/rebuttal-guidance) | 分析审稿意见并组织回复 | `others/` |

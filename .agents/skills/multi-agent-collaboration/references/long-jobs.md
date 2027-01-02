# 长任务操作指南

## 先确定信号和负责人

一人负责启动、监督、有限恢复和验收。核实作业 ID、在途进程、设备和已完成项。**先定义什么能证明本批完成**，优先用项目或调度器已有的阻塞等待、完成通知或可靠监督器。提交命令、下载启动器、后台父进程退出都可能早于真实任务结束。仅有进程消失、日志静默、文件已创建或数量达标时，继续核实退出结果和产物。

## 选择最小可用工具

下文 `S="$HOME/.codex/skills/multi-agent-collaboration/scripts"`。使用仓库副本时，将示例中的脚本目录换成当前技能的 `scripts/` 绝对路径。使用 Python 3 标准库。运行日志和状态放在获准的任务目录，样本库只存脱敏的监督代码和说明。

- **新前台作业**。命令会一直运行到真实作业退出且无交互时，可用以下形式。换成授权的原命令及全新目录，父目录应已存在。保持原工作目录和环境。只启动一次，已有任务别再用 run。

```bash
python3 "$S/wait_for_job.py" run --dir "$JOB" -- python3 generate.py --config "$CONFIG"
```

`run` 阻塞等退出，合并标准输出与错误到 `$JOB/process.log`，写 `child.pid` 和原子发布的 `exit.code`。目录已存在则拒绝启动。需独立于会话存活时用项目原有后台机制。需要停滞检测或有监督时限时，对在途任务用 watch。

- **已有作业**。择一调用。退出码文件必须属于本次运行，结束时原子写入一个整数。PID 模式仅在 Linux 上观察原进程的存活，PID 消失或复用返回未知，不能证明成功。

```bash
python3 "$S/wait_for_job.py" watch --exit-file "$JOB/exit.code" --timeout 14400
python3 "$S/wait_for_job.py" watch --pid "$PID" --timeout 7200
```

- **其他信号**。队列、服务、多卡批次、多个下载等，可编写下述单次探针，由 watch 循环调用。提交 ID、运行目录等从参数取得。每次只读一次状态，仅输出 `running`、`ready`（约定阶段可用）、`succeeded` 或 `failed`，退出码为 0。未知、访问失败、格式变化等应非零退出。仅执行已核查的本地代码，禁止用探针提交作业或重试下载。探针自身的 I/O 和子命令都要有超时。

```bash
python3 "$S/wait_for_job.py" watch --probe "$CASE/probe.py" --timeout 7200 -- "$JOB_ID"
```

watch 时间参数均为秒，按实际任务和预算设置。默认每 15 秒在本机检查，可用 `--interval` 调整，远程查询遵循限流。探针间隔和单次耗时应明显小于总时限。`--probe-timeout` 默认 30。仅在有可靠进度文件时加 `--progress "$FILE" --stall-after 1800`，监测文件标识、大小或修改时间变化。长时间正常静默的推理不适合用日志判断停滞。

## 让等待留在工具内

有独立工作就先做，保留原任务句柄。空闲时用可提前结束的长等待。Codex 支持 functions.exec 和会话句柄时，以下为**同一次工具调用**的示例。替换命令，变量须在该 shell 已定义。只用于安静、最终输出一行的监督器。

```js
// @exec: {"yield_time_ms": 600000}
const cmd = 'set -u && python3 "$HOME/.codex/skills/multi-agent-collaboration/scripts/wait_for_job.py" watch --exit-file "$JOB/exit.code" --timeout 14400'
let r = await tools.exec_command({cmd, yield_time_ms: 30000, max_output_tokens: 300})
while (r.session_id != null) {
  r = await tools.write_stdin({session_id: r.session_id, chars: "", yield_time_ms: 300000, max_output_tokens: 300})
}
text([r.exit_code, r.output])
```

外层如返回 cell ID，用 functions.wait 续等同一 cell，按预计剩余时间与工具上限给足时长。已有终端 session 时从 write_stdin 续等。无变化时延长间隔，不另起 sleep、tail 或重复启动监督器。无此工具时选等价阻塞调用。脚本结束靠工具返回结果，不能主动唤醒已结束的聊天。等待代理交付的主控使用可被消息唤醒的长等待。

## 通用工具不适配时

在授权范围内自主编写最小探针。若必须维护状态、组合多个信号或执行有限恢复，写独立的 `watch.py` 或 `watch.sh`，内部等待、退避、限时，终态只回简报。不要退回模型定时轮询。确实没有可靠信号或权限时说明缺口，继续独立工作。

新编监督脚本一例一目录，使用下列工具创建并登记，保存在当前用户的 `~/.local/share/multi-agent-collaboration/supervisors/日期/类别-随机串/`，日期为 UTC。默认长期保留，不自动清理。下例命令分阶段执行。

```bash
CASE=$(python3 "$S/supervisors.py" new queue --project demo --reason '提交进程提前结束，须按队列 ID 查终态') || exit 1
printf '%s\n' "$CASE"
# 在这个目录写 probe.py 或独立监督脚本。测试数据、作业日志另放。
# 完成验证和试用后，按实际情况填写，只有建议复用时才加 --candidate。
python3 "$S/supervisors.py" finish "$CASE" verified --note '模拟运行中、成功、失败及未知返回，已核实队列终态' --candidate
python3 "$S/supervisors.py" list --candidates --limit 5
python3 "$S/supervisors.py" summary
```

- 已知会话 ID 可在 new 时加 `--thread ID`。用脱敏别名，同类优先沿用 download、gpu-batch、queue、service 等名称，方便用 summary 按类别查看样本分布。可先用 `list --kind queue --limit 3` 找先例。复用前检查来源、参数及副作用。新变体另存，避免覆盖历史。
- 只存参数化源码与 `record.json`。不要写入凭据、私有 URL、真实样本、完整命令日志或环境快照。用户限制写入位置、只读或不留存时优先遵守，不额外复制。隔离测试或指定存储目录时，在每条样本命令的子命令前传同一 `--root 绝对路径`。跨工具调用用上一步返回的绝对路径。
- 先用模拟信号覆盖运行中、成功、失败、缺失或无法判定，验证不会误报、重启或改变任务。finish 记录监督逻辑的验证结论，取 verified、failed、inconclusive。任务失败也可能被正确识别。回传路径、适用条件与局限，候选仅供用户审阅，未经同意不改全局技能。

## 返回后

退出码 0 表示命令成功或约定阶段就绪，核验状态字段、清单、文件完整性、失败项和覆盖率。1 表示作业报告失败。其他码、工具断开、超时、停滞、探针异常均需核实，不能据此判定作业失败。watch 不会终止作业。收到中断先查原任务及资源，按用户意图处理。

只对授权内的临时网络错误、可断点续传等安全场景设有限次数、退避和总时限，记录原始失败。遇到 OOM、磁盘或权限异常、重复失败时先诊断。不得自行改变关键参数、跳过验收、抢占设备或终止他人进程。

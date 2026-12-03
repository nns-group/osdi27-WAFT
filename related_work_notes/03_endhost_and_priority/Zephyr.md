# Zephyr (IEEE/ACM IWQoS 2026)

## 1. 基本信息
- **论文标题**：Zephyr: Switch-Aided Weighted Congestion Control for Differentiated Inference Workloads
- **作者**：Zijia Xu, Tian Pan, Junkai Huang, Wenxuan Zhao, Chenlin Ge, Hao Ouyang, Guohao Ruan, Tao Huang (北京邮电大学网络与交换技术全国重点实验室、紫金山实验室)
- **会议/年份**：IEEE/ACM IWQoS 2026（pp. 1–6，DOI: `10.1109/IWQoS70441.2026.11661239`）
- **核验来源**：Semantic Scholar（Corpus ID `291373787`）与 OpenAlex（`W7204250748`）拉取的**IEEE 官方完整摘要与元数据**（⚠️ **说明**：该论文在 IEEE Xplore 上为闭源订阅 PDF，无公开开放获取副本；命令行请求 IEEE Xplore 返回 `418` 且当前 Chrome 远程调试未开启，未能自动下载全文 PDF；下文所有机制均严格依据官方完整摘要核实，不臆测未见正文的实现细节）

## 2. 核心问题与目标
面向分布式与 Prefill-Decode（PD）分离式大语言模型（LLM）推理架构：性能关键的集合通信、PD KV-Cache 传输与后台流量拥有截然不同的 QoS 需求，但商用交换机仅提供有限数量的硬件优先级队列，迫使这几类异构流量**共享同一条物理 FIFO 队列**。在此约束下，纯端侧加权拥塞控制虽能提供差异化带宽分配，但**端侧自身缺乏对瓶颈队列状态的直接可见性，在突发推理流量下恢复收敛较慢**。Zephyr 旨在通过轻量级交换机辅助加快加权拥塞控制的收敛速度。

## 3. 核心机制拆解（严格依据 IEEE 官方完整摘要）
1. **单队列上的端侧加权 AIMD 拥塞控制**：
   - 在共享同一物理 FIFO 队列的不同流量类别之间，使用端主机侧的加权拥塞控制（AIMD 控制器）执行细粒度带宽区分，且**不替换底层传输状态机**。
2. **交换机侧轻量级队列状态提示（Switch-Side Queue-State Hints）**：
   - 为弥补纯端侧恢复缺少瓶颈队列直接可见性的短板，交换机在数据面生成轻量级的**队列状态提示（queue-state hints）**，用于指导发送端加速速率恢复。
3. **接收端 ACK 反射 + 调制 AIMD 加性增步长（Additive-Increase Step Modulation）**：
   - 交换机写入的队列状态提示由接收端通过 **ACK 反馈反射回发送端**；
   - 发送端据此动态**调制其 AIMD 控制器的加性增（additive-increase）步长**，从而在突发推理流量冲击后显著加快收敛，同时保留原有传输状态机结构（NS-3 400 Gbps Fat-Tree 仿真报告：All-to-All 平均/P99 FCT 分别降低 45.21%/12.22%；混合负载下整体 P99 FCT 降低 61.76% 且延迟敏感的 PD KV 流量几乎不受影响）。

## 4. 机制级局限与边界
- **仍依赖交换机侧写入队列状态提示**：虽然比完整带内遥测轻量，但仍要求网络交换机参与生成队列状态提示，并由接收端经 ACK 反射给发送端，不能部署在完全零改动的标准商用交换机上。
- **基于 AIMD 步长调制而非纯发送端超龄积压闭环**：需要依靠交换机提示加速突发后的 AIMD 恢复；且摘要未展示其在多路径逐包喷洒、多核心重叠瓶颈下的加权比例公平理论收敛性。
- **⚠️ 待核实项（若需写到具体字节/字段级细节）**：由于尚未拿到 6 页 IEEE 全文 PDF，目前未知其 `queue-state hints` 具体采用多少 bit、编码的是队列长度分档还是排空状态，以及其端侧基础加权 AIMD 源自哪个协议。

## 5. 与 WAFT 的精确差异（含草稿纠偏！）
- **上一版草稿重大纠偏**：上一版草稿曾将 Zephyr 与 Söze 并列写为 *"Söze and Zephyr compute endpoint shares from switch queueing telemetry (e.g., max-hop queue depth)"* —— **不准确！** 经官方完整摘要核实，**Söze** 是让交换机 INT 写入精确的最大单跳队列深度 `maxQD` 并以线性惩罚函数直接计算窗口；而 **Zephyr** 是在端侧加权 AIMD 控制器之上，由交换机提供轻量级 **queue-state hints**（经接收端 ACK 反射）去**调制 AIMD 的加性增（AI）步长**以加速突发推理下的恢复。
- **与 WAFT 的精确差异**：Zephyr 仍需要**交换机侧生成队列状态提示**以及接收端 ACK 反射来弥补端侧 AIMD 恢复慢的问题；而 **WAFT 无需任何交换机侧队列提示或遥测支持**（既不需要 Söze 的 `maxQD`，也不需要 Zephyr 的交换机 `queue-state hints`），仅靠发送端本地超龄积压积分即可在未改造单 FIFO 队列交换机与多路径逐包喷洒下实现亚毫秒级收敛与连续流权重分配。

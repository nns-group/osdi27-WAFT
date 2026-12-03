# FairCloud (ACM SIGCOMM 2012)

## 1. 基本信息
- **论文标题**：FairCloud: Sharing the Network in Cloud Computing
- **作者**：Lucian Popa, Gautam Kumar, Mosharaf Chowdhury, Arvind Krishnamurthy, Sylvia Ratnasamy, Ion Stoica (UC Berkeley, UW, HP Labs)
- **会议/年份**：ACM SIGCOMM 2012
- **核验来源**：官方论文记录与技术架构核验

## 2. 核心问题与目标
FairCloud 是一篇偏**理论与分配模型框架**的奠基工作：系统分析了多租户云网络共享中三个理想目标——**最小带宽保障（Min-Guarantees）**、**高利用率/工作保持（High Utilization）**、**按付费比例共享（Network Proportionality）**——之间存在根本性的不可能三角权衡，不能同时全部满足。

## 3. 核心机制拆解（三种分配策略）
FairCloud 提出并对比了处于不同权衡点上的三种分配模型：
1. **PS-L（Proportional Sharing at Link-level）**：
   - 在每条链路上独立地按活跃 VM 的权重（通过链路级 WFQ）按比例分配带宽。
   - 优点：完全工作保持、高利用率；缺点：缺乏端到端最小带宽保障，且不具备防策略操纵（Strategy-proofness）——租户可通过多开跨链路通信放大全网总份额。
2. **PS-N（Proportional Sharing at Network-level）**：
   - 在全网范围按租户总权重/付费比例协调拥塞资源分配。
   - 优点：满足全网级付费比例公平；缺点：在多跳拓扑下为了维系全局比例会牺牲工作保持性（部分链路带宽被迫闲置）。
3. **PS-P（Proportional Sharing on Proximate Links）**：
   - 针对树形拓扑，按某条链路所界定的子树内该租户的 VM 数量/权重决定其在该链路上的份额。
   - 优点：能够提供可预测的最小带宽保障；缺点：牺牲了严格的全网付费比例性。

## 4. 机制级局限与边界
- FairCloud 主要聚焦于**分配策略定义与不可能权衡分析**（其原型讨论依赖交换机 WFQ 或分层机制），并未提供无交换机支持、面向细粒度多路径逐包喷洒的分布式端侧执行协议。

## 5. 与 WAFT 的精确差异
- FairCloud 刻画了云网络共享中最小保障、工作保持与按权共享之间的语义权衡；
- WAFT 选择**工作保持 + 多路径加权比例公平（WPF）**语义，并给出完全在发送端执行、无需交换机 WFQ 的分布式实现机制（在多路径重叠瓶颈上直接按逻辑流聚合积压兑现权重）。

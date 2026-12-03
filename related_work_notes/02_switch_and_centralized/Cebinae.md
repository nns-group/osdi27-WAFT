# Cebinae (ACM SIGCOMM 2022)

## 1. 基本信息
- **论文标题**：Cebinae: Scalable In-Network Fairness Augmentation
- **作者**：Liangcheng Yu, John Sonchack, Vincent Liu (University of Pennsylvania)
- **会议/年份**：ACM SIGCOMM 2022
- **核验来源**：官方 ACM SIGCOMM 2022 论文记录核验

## 2. 核心问题与目标
在公有云与互联网环境中，不同端主机运行着异构拥塞控制协议（如 CUBIC、BBR、Reno）或经历不同 RTT，导致严重的不公平竞争（激进流或短 RTT 流挤垮其他流）。Cebinae 旨在**不依赖端主机合作**的前提下，仅在商用可编程交换机（如 Intel Tofino）数据面内实现可扩展的**最大最小公平增强（Max-Min Fairness Augmentation）**。

## 3. 核心机制拆解
Cebinae 完全运行于可编程交换机数据面，分三步运作：
1. **瓶颈饱和检测（Bottleneck Detection）**：
   - 监测交换机出端口利用率与队列积压，仅在链路饱和时触发公平性增强逻辑。
2. **基于 Sketch 识别超额流（Hog Identification）**：
   - 不维护精确逐流状态，而是用片上概率数据结构（Sketch）近似追踪活跃流速率，筛出消费超过链路最大最小公平份额阈值的“抢占流（hogs）”。
3. **惩罚箱限速（Penalty Box Throttling）**：
   - 将被识别为超额的流映射至交换机已有的低优先级“惩罚队列（Penalty Box）”，并对其施加定向丢包或 ECN/延迟税，迫使端侧任意 CCA 退让，从而将带宽释放给弱势流。

## 4. 机制级局限与边界
- **目标为等权最大最小公平（对抗异构 CCA），并非应用驱动的任意权重分配**：它主要用于纠偏非合作 CCA 间的公平性，而非给应用提供动态连续权重接口。
- **需可编程交换机数据面（Tofino/P4 Sketch）+ 单端口局部判定**：每端口局部追踪和惩罚超额流，在多路径喷洒下无法识别流的跨路径总速率。

## 5. 与 WAFT 的精确差异（含草稿纠偏）
- **上一版草稿纠偏**：上一版把 Cebinae 和 PIFO/AFQ/NUMFabric 混在“加权流级分配”段中，容易让读者误以为 Cebinae 是加权分配器——**需明确指出 Cebinae 的核心目标是在可编程交换机内用 Sketch + Penalty Box 纠偏异构 CCA 的等权最大最小公平**（不需端侧配合）。
- **精确差异**：Cebinae 在**可编程交换机侧被动纠偏非合作端侧的等权公平**；WAFT 则面向可控数据中心传输栈，在**发送端主动执行应用指定的连续多路径加权份额**，零交换机改动。

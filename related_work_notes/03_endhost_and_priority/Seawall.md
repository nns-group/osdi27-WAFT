# Seawall (USENIX NSDI 2011)

## 1. 基本信息
- **论文标题**：Sharing the Data Center Network
- **作者**：Alan Shieh, Srikanth Kandula, Albert Greenberg, Changhoon Kim, Bikas Saha (Microsoft Research, Cornell, Windows Azure, Bing)
- **会议/年份**：USENIX NSDI 2011
- **核验来源**：**本地原文 PDF**（`/home/ljr/acmart-primary-sectioned/literature/cache/seawall.pdf`）+ 本地差异账本核验

## 2. 核心问题与目标
在多租户共享数据中心里，直接依赖 TCP 逐流公平会导致“多开连接或发非友好 UDP 流即可抢占更多带宽”的拒绝服务与性能干扰。Seawall 的目标是在**不改动核心交换机**的前提下，按管理员指定的**实体权重（Entity Weights，如租户/VM/应用）**实现网络带宽的**加权最大最小公平（Weighted Max-Min Fairness）**，且分配结果不受应用打开的连接数、传输协议（TCP/UDP）或目的主机数影响。

## 3. 核心机制拆解
1. **端到端边缘隧道（Point-to-Multipoint Edge-to-Edge Tunnels）**：
   - 在端主机 Hypervisor / 虚拟化层插入垫片（Shim Layer），强制每个实体的所有出站流量（无论 TCP/UDP 或多少条流）都经由受拥塞控制的边缘隧道转发。
2. **多目的端拥塞反馈聚合（Multi-Destination Feedback Aggregation）**：
   - 隧道接收端持续监测丢包（或可选 ECN）并向源端反馈拥塞信号；
   - 为防止源端通过同时向多个目的端发流来放大总份额，每个实体在源端运行一个**聚合带宽分配器**，汇总该实体**所有活跃目的隧道**的拥塞反馈。
3. **基于实体权重的类 AIMD 速率调节**：
   - 分配器依据实体权重 $w$ 缩放速率增减步长，使竞争同一瓶颈链路的各实体按 $w_i$ 比例分享该链路（核心交换机零改造）。

## 4. 机制级局限与边界
- **依赖丢包或 ECN 反馈比例作为拥塞信号**：ECN/丢包是二值稀疏信号，在现代高速数据中心无损/浅缓冲与大权重跨度下精度有限、收敛较慢（如我们 §5.2 评估中 Seawall 在百倍权重跨度与动态改权下误差大、过载排队可达数百微秒）。
- **单路径隧道模型**：针对固定源—宿隧道设计，难以在细粒度逐包喷洒下直接对应逻辑流的聚合队列积压；且按实体聚合粒度与单流级动态调权（如共流分支/关键张量）定位不同。

## 5. 与 WAFT 的精确差异
- Seawall 通过**主机 Hypervisor 边缘隧道 + 丢包/ECN 反馈聚合**实现实体级加权共享（端侧加权的重要先驱，不能说端侧加权是空白）；
- WAFT 面向传输层**逻辑流级**连续动态权重，用**本地超龄在途字节的精确时间积分**替代二值 ECN/丢包探测，并结合有界增益窗口更新在细粒度逐包喷洒下实现亚毫秒级、高精度（含百倍权重跨度）的多路径聚合加权分配。

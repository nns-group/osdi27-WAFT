# SecondNet (ACM CoNEXT 2010)

## 1. 基本信息
- **论文标题**：SecondNet: A Data Center Network Virtualization Architecture with Bandwidth Guarantees
- **作者**：Chuanxiong Guo, Guohan Lu, Helen J. Wang, Shuang Yang, Chao Kong, Peng Sun, Wenfei Wu, Yongguang Zhang (Microsoft Research Asia)
- **会议/年份**：ACM CoNEXT 2010
- **核验来源**：官方论文记录与技术架构核验

## 2. 核心问题与目标
多租户云数据中心中，租户不仅需要计算/存储虚拟化，还需要**可预测的网络带宽保障**。SecondNet 提出 **VDC（Virtual Data Center）** 抽象，让租户在任意物理拓扑（树形、Fat-Tree、BCube、DCell，包括过订阅拓扑）上申请带显式带宽保障的虚拟网络。

## 3. 核心机制拆解
SecondNet 将所有状态压到服务器 Hypervisor 与集中式管理器，保持交换机完全无状态：
1. **集中式 VDC 管理器（控制面准入与嵌入）**：
   - 接收租户的带宽矩阵 / VDC 请求，执行准入控制与资源映射（Embedding），把租户 VM 放到物理服务器并计算出满足带宽预留的显式路径。
2. **Hypervisor 侧限速器（Rate Limiter）**：
   - 带宽保障状态不下发到交换机，而是由源主机 Hypervisor 按集中式管理器算出的配额对 VM 流量做严格限速/整形，避免单租户超发挤占其他租户预留。
3. **基于端口交换的源路由（PSSR, Port-Switching Based Source Routing）**：
   - 源端 Hypervisor 将完整路径编码为一串交换机出端口号（Port List）写入报文首部；
   - 沿途商用交换机无需维护虚拟网络路由表或预留状态，仅读取首部最前端端口号、弹出（shift/pop）并从指定端口转发。

## 4. 机制级局限与边界
- **静态/粗粒度预留**：面向租户 VDC 创建时的准入与 VM 对预留，需集中式求解拓扑嵌入，并非面向亚毫秒动态流更替的流级分配。
- **非工作保持（默认硬预留为主）**：严格硬预留虽隔离性强，但在空闲时段无法自动让活跃流无缝吃满全网空闲带宽。
- **数据面首部开销与源路由依赖**：需在 Hypervisor 改写报文携带 PSSR 源路由首部，且交换机需支持按端口标签转发。

## 5. 与 WAFT 的精确差异（含草稿纠偏）
- **上一版草稿纠偏**：SecondNet **并不假定网络核心无拥塞**——它恰恰通过集中式 VDC 嵌入 + PSSR 显式选路 + Hypervisor 限速来支持任意（含过订阅）拓扑，但代价是集中式准入规划与源路由封装。
- **本质差异**：SecondNet 提供的是**租户级静态带宽预留与准入隔离**（WAFT 不替代准入控制与硬 SLA 预留）；WAFT 则运行在标准无源路由改动的商用网络上，面向核心存在动态竞争的多路径流提供**工作保持、亚毫秒级连续加权共享**。

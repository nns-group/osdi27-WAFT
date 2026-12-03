# NUMFabric (ACM SIGCOMM 2016)

## 1. 基本信息
- **论文标题**：NUMFabric: Fast and Flexible Bandwidth Allocation in Datacenters
- **作者**：Kanthi Nagaraj, Dinesh Bharadia, Hongzi Mao, Sandeep Chinchali, Mohammad Alizadeh, Sachin Katti (Stanford, MIT)
- **会议/年份**：ACM SIGCOMM 2016
- **核验来源**：官方 ACM SIGCOMM 2016 论文记录与 Söze (OSDI '25) 原文核验

## 2. 核心问题与目标
数据中心不同应用需要不同的带宽分配目标（公平共享、加权共享、最小化 FCT、一般凹效用函数等）。NUMFabric 通过**网络效用最大化（NUM）**统一表达灵活的分配目标，并结合**交换机硬件加权公平队列（WFQ）与分布式定价**实现比纯端侧算法快得多的收敛速度。

## 3. 核心机制拆解
NUMFabric 创新性地**将“控制环”与“带宽执行”解耦**，但其完整实现同时依赖交换机定价、定制包头与交换机 WFQ：
1. **效用函数建模**：为每条流设定凹效用函数 $U_i(x_i)$，目标是最大化 $\sum_i U_i(x_i)$，最优性满足 KKT 条件 $U_i'(x_i) = \sum_{\ell \in p_i} p_\ell$。
2. **交换机显式拥塞定价 + 定制首部字段（如 xWI）**：
   - 每条链路维护拥塞价格 $p_\ell$；
   - 报文首部携带自定义字段（如 `pathPrice`、`pathLen`、`normalizedResidual`、`virtualPacketLen`）；
   - 沿途交换机更新累加路径价格 `pathPrice` 并经接收端回传发送端。
3. **端侧算权重 + 交换机 WFQ 执行（关键细节！）**：
   - 发送端并非直接靠开环调速满足效用最优，而是根据反馈的路径价格和效用导数计算出流的**动态调度权重**（编码进包头 `virtualPacketLen`）；
   - **交换机侧运行硬件 WFQ 调度器**，依据包头携带的权重直接在线速下执行加权最大最小公平分配。

## 4. 机制级局限与边界
- **强依赖交换机侧三重支持**：需交换机支持（1）硬件 WFQ 包调度器、（2）链路价格计算与累加逻辑、（3）定制传输首部字段解析与改写（如 `pathPrice` / `virtualPacketLen`）。
- **单端口 WFQ 在多路径重叠瓶颈下重复计权 + 多跳价格迭代时延**：如我们 §5.2–§5.3 评估所示，单端口 WFQ 在非对称重叠路径上会重复计算多路径流份额，且多跳价格迭代使 8K 流集群收敛需 1.1–1.7 ms。

## 5. 与 WAFT 的精确差异（含草稿纠偏）
- **上一版草稿纠偏**：我上一版草稿只写了“NUMFabric stamps switch-computed congestion prices onto packets for endpoint utility maximization”，**漏掉了最核心的一半机制——NUMFabric 同时依赖交换机运行 WFQ（按端侧写入 `virtualPacketLen` 的权重调度）**！必须同时写清“交换机定价 + 交换机 WFQ”才准确。
- **精确差异**：NUMFabric 靠**交换机显式价格 + 定制首部 + 交换机 WFQ**求解通用 NUM；WAFT 完全去掉交换机定价、定制首部与交换机 WFQ，仅在商用 FIFO 交换机上靠发送端聚合积压控制即可实现多路径 WPF，且天然避免单端口重复计权。

# ElasticSwitch (ACM SIGCOMM 2013)

## 1. 基本信息
- **论文标题**：ElasticSwitch: Practical Work-Conserving Bandwidth Guarantees for Cloud Computing
- **作者**：Lucian Popa, Praveen Yalagandula, Sujata Banerjee, Jeffrey C. Mogul, Yoshio Turner, Jose Renato Santos (HP Labs, Google)
- **会议/年份**：ACM SIGCOMM 2013
- **核验来源**：**本地原文 PDF**（`/home/ljr/acmart-primary-sectioned/literature/cache/elastic.pdf`，已核对 §3–§6 与 Table 1）

## 2. 核心问题与目标
在**不需要任何交换机改造**、且**不要求网络无过订阅/无核心拥塞**的商用数据中心上，纯靠分布式主机 Hypervisor（Linux `tc` + Open vSwitch）实现 **hose 模型的最小带宽保障**，同时保持**工作保持（Work-Conserving）**以充分利用空闲或未预留带宽。

## 3. 核心机制拆解
ElasticSwitch 在端主机 Hypervisor 中设计了两层分布式架构（通过目的端到源端 Hypervisor 的 UDP 控制报文协同）：
1. **GP 层（Guarantee Partitioning，保障拆分）**：
   - 将租户声明的聚合 hose 模型保障（每台 VM 总发/收保障带宽）动态拆分为通信 VM 对 $(X, Y)$ 之间的逐对最小保障 $B_{X \to Y}$；
   - 源、宿 Hypervisor 各自按本地策略拆分后，由目的端 Hypervisor $H(Y)$ 通过 UDP 控制报文将 $B_{X \to Y}^Y$ 通告给源端 $H(X)$，双方取较小值 $B_{X \to Y} = \min(B_{X \to Y}^X, B_{X \to Y}^Y)$，保证物理链路不超额承诺。
2. **RA 层（Rate Allocation，工作保持速率分配）**：
   - 坐落在 GP 层之上，在源端 Hypervisor 为每个 VM 对配置 Linux `tc` 限速器（控制周期为 **数十毫秒级**，远大于 RTT 以避免与主机内 TCP 震荡耦合），在保证不低于 $B_{X \to Y}$ 的前提下按保障比例（max-min）争夺空闲带宽；
   - **拥塞检测**：默认无需交换机支持——修改 OVS 在 IPv4 Identification 字段写入逐目的端序号，目的端 Hypervisor 检测序号空洞即判定丢包并每 0.5 ms 聚合发回 UDP 拥塞反馈（若交换机支持 ECN 也可作为可选增强替代序号检测）；
   - **改良版加权速率自适应（基于 Seawall 改良）**：原文 §5 明确指出直接沿用 Seawall 等加权 TCP 算法会在满预留链路上因过度试探而侵占他人保障，因此引入三项关键改良：
     - **Headroom**：每条链路保留严格正余量（实现中为 10%），不把 100% 容量全部对外承诺；
     - **Hold-Increase**：每次拥塞降速后，强制维持当前速率一段与保障带宽成反比的冷却时间 $T_{X \to Y} \propto 1/B_{X \to Y}$ 再尝试提速，从而在不侵占保障的同时维持按保障比例收敛；
     - **Rate-Caution**：当当前速率 $R_{X \to Y}$ 超过保障 $B_{X \to Y}$ 越多时，按 $V' = V \cdot \max\big(1 - C\frac{R_{X \to Y} - B_{X \to Y}}{B_{X \to Y}}, C_{\min}\big)$ 衰减提速步长，避免抢占空闲带宽的流过于激进。

## 4. 机制级局限与边界
- **控制粒度粗且收敛时间在数十毫秒级**：RA 面向 VM 对维护 `tc` 限速器，且有意将控制周期设在 **10s of ms**（远大于数据中心 RTT）以隔离主机内 TCP，同时依赖丢包试探与 Hold-Increase 冷却期，无法做到亚毫秒级单流权重收敛。
- **依赖双端 Hypervisor 协同与 IPv4 ID 序号检测**：需在源、宿 Hypervisor 间交换 GP 配额与丢包反馈控制报文；IPv4 ID 序号空洞在多路径逐包喷洒乱序场景下易误判丢包，难以直接服务细粒度多路径传输。

## 5. 与 WAFT 的精确差异（含草稿纠偏）
- **上一版草稿纠偏**：我上一版草稿误把 ElasticSwitch 和 EyeQ 一起归为“假定核心无拥塞（assuming an uncongested core）”——**这是错的**！ElasticSwitch 原文 Table 1 与摘要明确强调其核心卖点之一就是**无需交换机支持、且不要求无拥塞核心（Topology Requirements: None）**，通过 GP 拆分 + 改良版丢包驱动 RA 在任意过订阅网络上工作。
- **精确差异**：ElasticSwitch 提供的是 **Hypervisor 级 VM 对最小带宽保障（GP）+ 数十毫秒级丢包试探 RA 限速**；WAFT 面向传输层单条逻辑流，无需双端 Hypervisor 保障拆分或包序号丢包检测，而是以发送端本地超龄积压积分直接驱动窗口，在支持逐包喷洒与核心多瓶颈的前提下实现亚毫秒级连续流权重分配。

# Varys (ACM SIGCOMM 2014)

## 1. 基本信息
- **论文标题**：Efficient Coflow Scheduling with Varys
- **作者**：Mosharaf Chowdhury, Yuan Zhong, Ion Stoica (UC Berkeley, Columbia University)
- **会议/年份**：ACM SIGCOMM 2014
- **核验来源**：**本地原文 PDF**（`/home/ljr/FPCC-experiments/waft-general-evaluation-plan-20261101/papers/varys_sigcomm14.pdf`）

## 2. 核心问题与目标
数据并行计算框架（MapReduce、Spark 等）的一个通信阶段由多条并行流共同组成一个 **Coflow**，阶段完成时间取决于最后一条流何时结束（即 Coflow Completion Time, **CCT**）。传统的逐流公平共享或逐流短流优先（如 pFabric/PDQ）不感知 Coflow 语义，反而会因交错调度拉长平均 CCT。Varys 将多 Coflow 调度建模为 **耦合资源并发开放车间调度问题（COSS-CR）**（证明为 NP-hard），旨在实现两个目标：（1）最小化平均 CCT；（2）为有截止期需求的 Coflow 提供可预测的完成时间保障，同时维持高网络利用率并避免永久饥饿。

## 3. 核心机制拆解
Varys 在**非阻塞大交换机（non-blocking Big Switch）**网络抽象下（将整个 fabric 视为仅包含主机上行 `P_in` 与下行 `P_out` 端口的大交换机），采用**集中式 Master + 主机客户端限速**架构：
1. **先验信息注册（Clairvoyant API）**：
   - 应用框架通过 Varys 客户端库向中心 Master 注册每个 Coflow 的所有组成流、端点以及**先验已知的各流数据量**（或截止期 $D_C$）。
2. **SEBF 排序（Smallest-Effective-Bottleneck-First）**：
   - 对每个 Coflow 计算其在当前剩余端口带宽下的有效瓶颈完成时间 $\Gamma = \max(\max_i \frac{\sum_j d_{ij}}{\mathrm{Rem}(P^{\mathrm{in}}_i)},\; \max_j \frac{\sum_i d_{ij}}{\mathrm{Rem}(P^{\mathrm{out}}_j)})$；
   - 按 $\Gamma$ 从小到大贪心排列 Coflow 的调度优先级（优于仅看最长流 SCF、仅看宽度 NCF 或总字节 TCF）。
3. **MADD 最小速率分配（Minimum-Allocation-for-Desired-Duration）**：
   - 按 SEBF 次序依次为每个 Coflow 分配**恰好使其所有流在瓶颈时间 $\Gamma$ 同步完成**所需的最小速率（而非把非瓶颈流跑得过快白白浪费带宽），将省出的端口带宽留给后续 Coflow；
   - 若为截止期模式，则先做准入控制（判断是否满足 $\Gamma_C \le D_C$），再通过 MADD 恰好在截止期完成。
4. **在线补齐与防饥饿（Work Conservation & Starvation Freedom）**：
   - 离线 MADD 可能导致部分端口闲置，因此增加 Work-Conserving 回填步骤，将剩余带宽按当前速率比例分给活跃 Coflow；
   - 为防止 SEBF 抢占导致大 Coflow 永久饥饿，在长达 $T$ 的正常周期后插入长度 $\delta$（$T \gg \delta$）的保障窗口，专门用 MADD 服务上一周期零进展的 Coflow 集合。
5. **集中算速、主机执行**：
   - Master 全局计算每条流的目标发送速率 $r_{ij}$，下发至各主机 Varys 客户端库进行软件限速（EC2 部署实现平均 CCT 最高 3.16× 加速、P95 最高 3.84× 加速）。

## 4. 机制级局限与边界
- **强依赖全局先验流大小与中心 Master**：要求提前知道 Coflow 内每条流的字节大小，且需要集中式协调器实时汇聚状态并逐流计算显式发送速率，在大规模高频短流或动态负载下面临显著的控制面协调延迟与扩展瓶颈。
- **基于非阻塞大交换机（Big Switch）建模**：其速率分配模型仅约束主机接入端口（`P_in`/`P_out`），并未对超收敛核心交换机链路与多路径喷洒产生的网络内部叠加瓶颈进行建模与控制。

## 5. 与 WAFT 的精确差异
- Varys 属于**上层集中式 Coflow 策略与显式算速系统**，决定不同 Coflow 的相对优先级与理论目标速率，其执行依赖中心 Master 计算每流速率并假设核心无拥塞；
- WAFT 属于**去中心化的网络层加权带宽执行引擎**，无需中心协调器逐流算速，也能在超收敛多路径核心下以亚毫秒级速度落实任意连续流权重；二者正交互补——例如在 WAFT 论文评估（§5.5.4）中，可直接将 SEBF 风格的 Coflow 调度策略映射为流权重交由 WAFT 执行，而无需中心显式速率计算。

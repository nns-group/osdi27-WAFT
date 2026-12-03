# WAFT Related Work 文献机制核验与中文笔记总览

本目录收录了 WAFT 论文 §6 Related Work 计划重点讨论的 **32 篇代表性相关工作**的中文机制拆解笔记，按技术路线划分为 4 个子目录，便于在定稿重写 `sections/related-work.tex` 前逐篇核查事实与机制准确性。

> **状态说明**：目前尚未修改 `sections/related-work.tex`，待你审阅确认这些笔记与纠偏项后再按 OSDI '26 机制差异账本风格统一改写正文。

---

## 一、上一版 Related Work 草稿机制纠偏与待核实清单

逐篇核查本地原文 PDF 与官方论文记录后，发现我上一版 Related Work 草稿存在 **7 处机制级不准确或过度笼统的归类**，现集中列出以便审查（每处也在对应 `.md` 文件的「与 WAFT 的精确差异（含草稿纠偏）」小节中做了展开）：

1. **SecondNet & ElasticSwitch（错归为“假设核心无拥塞”）**
   - **原草稿错误**：将 SecondNet、ElasticSwitch 与 EyeQ 并列，笼统称它们“依赖核心无拥塞假设（assuming an uncongested core）”。
   - **真实机制**：三者中**只有 EyeQ** 明确依赖高对分/无拥塞核心假设（端到端边缘检测 ECN 拥塞）；**SecondNet** 通过集中式 VDC 拓扑嵌入 + 源路由（PSSR/MPLS）+ Hypervisor 限速专门支持任意过订阅拓扑；**ElasticSwitch**（已核对本地原文 PDF Table 1 与 §5）明确主打**无需交换机改造、不要求无拥塞核心**，用 GP 层双端配额拆分 + 丢包驱动（IPv4 ID 序号检测）的改良 RA 层在过订阅网络上提供工作保持保障。
2. **PicNIC（错置于“网络 fabric 带宽分配”同列）**
   - **真实机制**（已核对本地原文 PDF）：PicNIC 解决的是**端主机虚拟化软件 NIC 与 vSwitch 的 CPU 算力与主机内路径隔离**（接收端 CPU 公平 WFQ + 接收端背压 + 发送端整形），而非数据中心交换机网络核心的多瓶颈链路带宽分配。
3. **NUMFabric（漏掉了交换机侧硬件 WFQ 执行要求）**
   - **原草稿遗漏**：只提了“交换机需计算拥塞价格并写回包头”。
   - **真实机制**：NUMFabric 不仅要求交换机回传价格信号，还要求**交换机数据面执行硬件 WFQ 调度**（依据端主机计算并写入包头的 `virtualPacketLen` 逐包权重）。
4. **Cebinae（错归为“加权带宽分配”）**
   - **真实机制**：Cebinae 面向的是**异构、不合作拥塞控制算法（如 BBR vs Cubic）共存时的等权最大最小公平（equal max-min fairness）**，而非可配置连续流权重分配；其通过可编程交换机 P4 Sketch 识别超发流并关入 Penalty Box 强制节流实现。
5. **Zephyr (IEEE/ACM IWQoS 2026)（已拉取官方完整摘要核验，全文 PDF 闭源未下载）**
   - **原草稿错误**：上一版草稿把 Zephyr 与 Söze 并列归为使用 `max-hop queue depth` 遥测。
   - **已核实机制（Semantic Scholar / OpenAlex 拉取 IEEE 官方完整摘要，DOI `10.1109/IWQoS70441.2026.11661239`）**：Zephyr 面向共享同一物理 FIFO 队列的分布式/PD 分离式 LLM 推理流量，使用端侧加权 AIMD 拥塞控制，并借助**交换机侧轻量级队列状态提示（queue-state hints）**经接收端 ACK 反射回发送端，**调制 AIMD 控制器的加性增（AI）步长**以加速突发后的恢复（而非 Söze 的 `maxQD` 线性惩罚迭代）。注：全文 6 页 PDF 在 IEEE Xplore 闭源（无 OA 副本），待你如有校园网下载的 PDF 可进一步补充比特编码细节。
6. **D2TCP、PDQ、D3（错与 pFabric/PIAS/Homa 混为一谈）**
   - **原草稿错误**：将 D2TCP、PDQ、D3 与 pFabric、PIAS、Homa 笼统归为“需要严格交换机优先级队列 / 接收端授权 / 显式交换机预留”。
   - **真实机制区分**：
     - **D2TCP**：运行在**普通商用 ECN 交换机**上，**零交换机改造、不用优先级队列**，仅在端主机用截止期紧迫度 $d$ 对 DCTCP 拥塞比例 $\alpha$ 做 $\gamma$-校正（$\alpha^d$）调节退避幅度；
     - **PDQ**：使用**标准 FIFO 队列（不用多优先级队列）**，靠自定义包头与交换机侧流状态比对直接“暂停（pause）”低优流来模拟抢占式 SJF/EDF；
     - **D3**：采用**自定义交换机显式速率分配（FCFS 按到达顺序满足截止期速率需求）**，同样不是多优先级队列；
     - 真正依赖交换机多优先级队列的是 **pFabric**（定制交换机多优先队列+优先丢包）、**PIAS**（商用 8 队列严格优先 + 端主机 MLFQ 降级）与 **Homa**（接收端 GRANT + 可控过量授权 + 商用交换机优先级队列）。
7. **Sincronia（错与 Varys 混归为“集中式逐流算速”）**
   - **真实机制**：**Varys** 确实由中心 Master 逐流计算显式速率并假设非阻塞大交换机；而 **Sincronia** 恰恰为了**彻底消除集中式逐流速率计算**而提出——通过 4-近似定理将协调器简化为只用 BSSI 计算**全局 Coflow 排序**，再由端主机打优先级标记（如 DSCP）交由底层优先级队列/传输协议分布式执行（其限制在于商用交换机有限的硬件队列档位与严格优先饥饿风险）。

---

## 二、32 篇论文分目录索引

### 1. 租户级 / 边缘主机带宽隔离（`01_tenant_edge/`，6 篇）

| 论文 | 会议/年份 | 一句话核心机制 | 核验来源 | 纠偏标记 |
| :--- | :--- | :--- | :--- | :---: |
| [SecondNet](./01_tenant_edge/SecondNet.md) | ACM CoNEXT 2010 | 集中式 VDC 拓扑嵌入 + PSSR/MPLS 源路由 + Hypervisor 静态限速（非工作保持） | 官方记录 | ✅ 已纠偏 |
| [Oktopus](./01_tenant_edge/Oktopus.md) | ACM SIGCOMM 2011 | 虚拟集群（VC）/ 虚拟过订阅集群（VOC）抽象 + 集中式放置 + 主机静态限速 | 官方记录 | — |
| [FairCloud](./01_tenant_edge/FairCloud.md) | ACM SIGCOMM 2012 | 分析“最小保障/高利用率/比例共享”三难权衡，提出 PS-L / PS-N / PS-P 策略模型 | 官方记录 | — |
| [EyeQ](./01_tenant_edge/EyeQ.md) | USENIX NSDI 2013 | 假定核心无拥塞（高对分），由收端边缘检测 ECN 拥塞并驱动发送端按权重限速 | **本地原文 PDF** | — |
| [ElasticSwitch](./01_tenant_edge/ElasticSwitch.md) | ACM SIGCOMM 2013 | 无需交换机改造、不假定无拥塞核心；Hypervisor GP 拆分 + 丢包驱动改良 RA 限速 | **本地原文 PDF** | ✅ 已纠偏 |
| [PicNIC](./01_tenant_edge/PicNIC.md) | ACM SIGCOMM 2019 | 端主机软件虚拟 NIC/vSwitch 隔离：接收端 CPU 公平 WFQ + 背压 + 发送端整形 | **本地原文 PDF** | ✅ 已纠偏 |

### 2. 交换机数据面调度与集中式控制（`02_switch_and_centralized/`，10 篇）

| 论文 | 会议/年份 | 一句话核心机制 | 核验来源 | 纠偏标记 |
| :--- | :--- | :--- | :--- | :---: |
| [PIFO](./02_switch_and_centralized/PIFO.md) | ACM SIGCOMM 2016 | 交换机硬件可编程通用排程队列原语（Push-In First-Out），支持任意排序调度 | 官方记录 | — |
| [AFQ](./02_switch_and_centralized/AFQ.md) | USENIX NSDI 2018 | 用多级循环 FIFO 队列 + 轮次（round）计数与流速率估算在可编程交换机近似公平排队 | 官方记录 | — |
| [Gearbox](./02_switch_and_centralized/Gearbox.md) | USENIX NSDI 2022 | 多层级分档 FIFO（类似分层时间轮）在可编程交换机上以少量队列近似大规模 WFQ | 官方记录 | — |
| [AIFO](./02_switch_and_centralized/AIFO.md) | ACM SIGCOMM 2021 | 仅凭单个 FIFO 队列 + 入队前滑动窗口分位数准入控制（drop-on-arrival）近似 PIFO | 官方记录 | — |
| [HCSFQ](./02_switch_and_centralized/HCSFQ.md) | USENIX NSDI 2021 | 无核心每流状态的分层核心无状态公平排队：边缘打速率标签，核心按公平率概率丢包 | 官方记录 | — |
| [Cebinae](./02_switch_and_centralized/Cebinae.md) | ACM SIGCOMM 2022 | P4 交换机 Sketch 识别异构 CCA 超发流，通过 Penalty Box 强制节流实现等权公平 | 官方记录 | ✅ 已纠偏 |
| [NUMFabric](./02_switch_and_centralized/NUMFabric.md) | ACM SIGCOMM 2016 | 端主机依据交换机拥塞价格算逐包权重写入包头，由交换机数据面执行硬件 WFQ | 官方记录 + Söze 核验 | ✅ 已纠偏 |
| [Fastpass](./02_switch_and_centralized/Fastpass.md) | ACM SIGCOMM 2014 | 集中式零排队仲裁器（Arbiter），逐包决定发送时隙与路径选择 | 官方记录 | — |
| [Flowtune](./02_switch_and_centralized/Flowtune.md) | USENIX NSDI 2017 | 集中式 NUM 分配器，在流到达/完成时全局求解效用最优速率并下发主机执行 | 官方记录 | — |
| [BwE](./02_switch_and_centralized/BwE.md) | ACM SIGCOMM 2015 | Google 广域网分层集中式带宽强制器，按多级带宽函数每秒/秒级迭代求解公平份额 | 官方记录 | — |

### 3. 端主机加权拥塞控制与优先级/截止期传输（`03_endhost_and_priority/`，10 篇）

| 论文 | 会议/年份 | 一句话核心机制 | 核验来源 | 纠偏标记 |
| :--- | :--- | :--- | :--- | :---: |
| [Seawall](./03_endhost_and_priority/Seawall.md) | USENIX NSDI 2011 | 端主机隧道加权拥塞控制：基于路径丢包反馈做与权重成正比的速率爬升与统一乘性降速 | **本地原文 PDF** | — |
| [WVCC](./03_endhost_and_priority/WVCC.md) | ACM SIGCOMM P&D 2017 | 加权 TCP Vegas：按权重等比例缩放每条流的单路排队积压目标 $\alpha_i \propto w_i$ | 官方记录 | — |
| [Söze](./03_endhost_and_priority/Soze.md) | USENIX OSDI 2025 | 带内遥测回传路径最大单跳队列深度（`maxQD`），端主机以线性惩罚函数按权重迭代调窗 | **本地原文 PDF** | — |
| [Zephyr](./03_endhost_and_priority/Zephyr.md) | IEEE/ACM IWQoS 2026 | 单物理 FIFO 队列上的端侧加权 AIMD + 交换机轻量级队列状态提示（ACK 反射调制 AI 步长） | IEEE 官方完整摘要 ⚠️无全文PDF | ✅ 已纠偏 |
| [pFabric](./03_endhost_and_priority/pFabric.md) | ACM SIGCOMM 2013 | 将流调度与速率控制彻底解耦：极简交换机按剩余字节严格优先出队+丢包，端主机近线速发送 | 官方记录 | — |
| [PIAS](./03_endhost_and_priority/PIAS.md) | USENIX NSDI 2015 | 无需先验流大小：端主机按已发字节 MLFQ 降级打 DSCP，复用商用交换机多级严格优先队列 | 官方记录 | — |
| [Homa](./03_endhost_and_priority/Homa.md) | ACM SIGCOMM 2018 | 接收端驱动 RPC 传输：首 RTT 未调度包 + SRPT GRANT 授权 + 可控过量授权 + 交换机优先队列 | **本地原文 PDF** | — |
| [D3](./03_endhost_and_priority/D3.md) | ACM SIGCOMM 2011 | 截止期感知自定义交换机：按 FCFS 显式为请求流分配满足截止期所需的精确速率 | 官方记录 | ✅ 已纠偏 |
| [PDQ](./03_endhost_and_priority/PDQ.md) | ACM SIGCOMM 2012 | 交换机标准 FIFO 队列 + 自定义包头流状态对比，直接暂停（pause）低优流以逼近 SJF/EDF | 官方记录 | ✅ 已纠偏 |
| [D2TCP](./03_endhost_and_priority/D2TCP.md) | ACM SIGCOMM 2012 | 零交换机改造：复用商用 ECN 交换机，端主机用截止期紧迫度对 DCTCP $\alpha$ 做 $\gamma$-校正退避 | 官方记录 | ✅ 已纠偏 |

### 4. 应用层分布式训练通信调度与 Coflow 调度（`04_app_and_coflow/`，6 篇）

| 论文 | 会议/年份 | 一句话核心机制 | 核验来源 | 纠偏标记 |
| :--- | :--- | :--- | :--- | :---: |
| [ByteScheduler](./04_app_and_coflow/ByteScheduler.md) | ACM SOSP 2019 | 框架无关训练通信调度：依赖代理 + 张量切分 + 关键路径优先 + 信用流控 + 贝叶斯调参 | 官方记录 | — |
| [TicTac](./04_app_and_coflow/TicTac.md) | MLSys 2019 | 计算图依赖感知的 PS 通信排序（静态 TIC / 动态计时 TAC），对齐消费次序降低步长方差 | 官方记录 | — |
| [P3](./04_app_and_coflow/P3.md) | MLSys 2019 | 参数切片 + 按下轮前向传播消费顺序优先推进 Push/Pull，消除巨型层对浅层的阻塞 | 官方记录 | — |
| [Varys](./04_app_and_coflow/Varys.md) | ACM SIGCOMM 2014 | 非阻塞大交换机抽象 + 中心 Master 先验 SEBF 排序与 MADD 最小速率计算，主机限速执行 | **本地原文 PDF** | — |
| [Aalo](./04_app_and_coflow/Aalo.md) | ACM SIGCOMM 2015 | 无需先验流大小：D-CLAS 按集群累计已发字节将 Coflow 降级至多级离散队列，队内 FIFO | 官方记录 | — |
| [Sincronia](./04_app_and_coflow/Sincronia.md) | ACM SIGCOMM 2018 | 4-近似解耦定理放弃集中算速：协调器仅用 BSSI 算全局 Coflow 次序，端主机打优先标记执行 | 官方记录 | ✅ 已纠偏 |

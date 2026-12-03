# PIFO (ACM SIGCOMM 2016)

## 1. 基本信息
- **论文标题**：Programmable Packet Scheduling at Line Rate
- **作者**：Anirudh Sivaraman, Suvinay Subramanian, Mohammad Alizadeh, Sharad Chole, Shang-Tse Chuang, Anurag Agrawal, Hari Balakrishnan, Tom Edsall, Sachin Katti, Nick McKeown (MIT, Stanford, Cisco)
- **会议/年份**：ACM SIGCOMM 2016
- **核验来源**：官方论文记录与架构细节核验

## 2. 核心问题与目标
可编程交换机（如 RMT / P4）实现了包解析与匹配—动作转发的可编程性，但出口队列调度器仍固化在芯片硬件中。PIFO 提出一种统一的**线速可编程包调度硬件原语**，让网络运维者可在不重做芯片的前提下灵活编程实现 WFQ、SRPT、流量整形（Shaping）及分层调度等算法。

## 3. 核心机制拆解
1. **核心洞察（入队定序）**：绝大多数调度算法（排序类与整形类）在包到达入队时刻即可确定相对发送顺序或目标发送时间，无需拖到出队时动态重算。
2. **PIFO（Push-In First-Out）硬件抽象**：
   - 一种按可编程标量 **rank** 自动排序的优先队列；
   - **Push-In**：包入队时根据可编程逻辑算出的 `rank` 插入队列中的任意对应位置（例如 SRPT 用剩余流大小作 rank，WFQ 用虚拟完成时间作 rank，整形器用令牌桶目标发送时间作 rank）；
   - **First-Out**：出队时永远只从队头弹出 `rank` 最小（优先级最高）的包。
3. **分层组合（Hierarchical Scheduling）**：
   - 一个 PIFO 队列中的表项既可以指向数据包，也可以指向子 PIFO 队列，从而递归组合实现多级分层调度（如 HPFQ）。
4. **硬件开销**：论文给出共享内存交换机的 16 nm 标准单元硬件微架构设计，芯片面积开销 < 4%。

## 4. 机制级局限与边界
- **需新交换机硬件微架构**：标准商用交换机 ASIC（甚至早期 P4 交换机如 Tofino）并未内置大容量线速硬件排序队列（PIFO 树）。
- **单端口局部视图**：PIFO 属于交换机出口单端口调度原语；在多路径网络中，流跨多条并行路径喷洒时，单个端口只看到经过本端口的子流量，无法跨并行路径协调单条逻辑流的聚合带宽份额（且若每跳都需要流权重，还需全网控制面同步流权重或包头携带 rank）。

## 5. 与 WAFT 的精确差异
- PIFO 通过**定制可编程硬件排序队列**在交换机单端口实现通用包调度；
- WAFT 不依赖可编程调度硬件或包头 rank 字段，仅在商用 FIFO 交换机之上由发送端调控单一聚合超龄积压窗口，直接以逻辑流总速率为对象兑现多路径加权份额。

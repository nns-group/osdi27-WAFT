# Gearbox (USENIX NSDI 2022)

## 1. 基本信息
- **论文标题**：Gearbox: A Hierarchical Packet Scheduler for Approximate Weighted Fair Queuing
- **作者**：Peixuan Gao, Anthony Dalleggio, Yang Xu, H. Jonathan Chao (NYU, Fudan University)
- **会议/年份**：USENIX NSDI 2022
- **核验来源**：官方 USENIX NSDI 2022 论文记录核验

## 2. 核心问题与目标
实现加权公平队列（WFQ）通常需要按虚拟完成时间排序（时间复杂度 $O(\log N)$ 或 $O(N)$），或维护大量精细日历队列导致片上内存爆炸。Gearbox 目标是在 100GbE 及更高速率下，以 **$O(1)$ 入队/出队时间复杂度**和极少片上硬件队列近似实现 WFQ。

## 3. 核心机制拆解
1. **多层级逻辑队列结构（Multi-Level Hierarchy）**：
   - 将未来不同的虚拟离开时间偏移划分为多个不同时间粒度的层级（越近的层级时间桶越细，越远的层级时间桶越粗），类似多级时间轮/变速箱（Gearbox）。
2. **少量普通 FIFO 组成的日历队列（FIFO Calendar Queues）**：
   - 每一层级内部仅使用少量标准 FIFO 队列作为时间桶；数据包入队时按其离散化的虚拟离开时间直接映射到对应层级的 FIFO 桶，彻底免去排序与搜索。
3. **$O(1)$ 硬件流水线实现与有界偏差**：
   - 入队与出队均为严格 $O(1)$ 查表/指针操作；
   - 理论证明其归一化离开时间偏差（departure discrepancy）有紧上界，对带宽分配与 FCT 影响极小；
   - FPGA 原型（Xilinx Alveo U250, 350 MHz）达到 100GbE 线速，逻辑资源占用 < 1%、BRAM 占用 < 4%。

## 4. 机制级局限与边界
- **需定制交换机/FPGA/SmartNIC 硬件调度器**：面向下一代可编程芯片或 FPGA 实现，不能直接部署在存量固定功能商用交换机上。
- **单端口局部调度**：与所有单端口 WFQ 近似方案一样，缺乏跨并行路径的全局竞争视图，无法在多路径重叠拓扑上自动保证跨路径聚合 WPF 份额。

## 5. 与 WAFT 的精确差异
- Gearbox 用**多级 FIFO 日历队列硬件架构**在单端口以 $O(1)$ 复杂度近似 WFQ；
- WAFT 无需改动交换机调度器硬件，在发送端以 $O(1)$ 每流状态通过跨路径聚合超龄积压直接实现多路径加权分配。

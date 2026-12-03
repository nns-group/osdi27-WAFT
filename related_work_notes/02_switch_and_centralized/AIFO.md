# AIFO (ACM SIGCOMM 2021)

## 1. 基本信息
- **论文标题**：Programmable Packet Scheduling with a Single Queue
- **作者**：Zhuolong Yu, Chuheng Hu, Jingfeng Wu, Xiao Sun, Vladimir Braverman, Mosharaf Chowdhury, Zhenhua Liu, Xin Jin (Johns Hopkins, PKU, UMich, Stony Brook)
- **会议/年份**：ACM SIGCOMM 2021
- **核验来源**：官方 ACM SIGCOMM 2021 论文记录核验

## 2. 核心问题与目标
PIFO 需专用排序队列硬件，AFQ/SP-PIFO 等需多个严格优先级队列。AIFO 观察到现代数据中心普遍采用**浅缓冲交换机 + 快速收敛拥塞控制**，在此背景下决定流完成时间与公平性的关键其实是**“准入/丢弃哪些包”**，而非队列内部精确重排。因此 AIFO 目标是仅用**单个普通 FIFO 队列**在现有可编程交换机（如 Tofino）上近似 PIFO 调度。

## 3. 核心机制拆解
1. **单 FIFO 队列 + 准入控制（Admission-In First-Out）**：
   - 出队完全退化为最简单的单队列 FIFO，彻底省去多队列与出队重排硬件。
2. **滑动窗口分位数准入判定（Quantile-Based Admission Control）**：
   - 在可编程交换机数据面寄存器中维护一个**滑动窗口**，记录近期到达数据包的 `rank` 样本；
   - 新包到达时，比较其 `rank` 与滑动窗口内样本，估算出该包在当前流量中的**相对分位数（quantile）**；
   - 结合当前单 FIFO 队列剩余空闲缓冲比例决定准入阈值：缓冲越紧张，只准许 rank 越靠前（优先级越高）的包入队，其余包直接丢弃。
3. **理论与实现**：证明了相对理想 PIFO 的有界近似误差，可在单队列 P4 交换机上线速运行。

## 4. 机制级局限与边界
- **依赖可编程交换机（P4 寄存器维护滑动窗口与分位数比较）与报文携带 rank**：无法部署在普通固定功能商用交换机，且依赖**丢包**执行准入控制（与无损 RDMA / PFC 环境存在张力）。
- **单端口局部执行**：仅依据本端口队列占用与局部 rank 分布做准入丢包，无法感知多路径流在并行路径上的聚合份额。

## 5. 与 WAFT 的精确差异
- AIFO 在**可编程交换机单 FIFO 队列入口通过分位数丢包准入**近似局部调度；
- WAFT 同样兼容单一 FIFO 队列，但**完全不修改交换机、不依赖丢包准入或包头 rank**，而是让发送端通过本地超龄在途字节积分调控窗口，天然兼容无损网络与细粒度多路径喷洒。

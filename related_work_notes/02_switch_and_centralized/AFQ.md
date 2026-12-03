# AFQ (USENIX NSDI 2018)

## 1. 基本信息
- **论文标题**：Approximating Fair Queueing on Reconfigurable Switches
- **作者**：Naveen Kr. Sharma, Ming Liu, Kishore Atreya, Arvind Krishnamurthy (University of Washington)
- **会议/年份**：USENIX NSDI 2018
- **核验来源**：官方 USENIX NSDI 2018 论文记录核验

## 2. 核心问题与目标
理想公平队列（FQ / STFQ）需要逐流状态跟踪与按虚拟完成时间排序（如 PIFO），无法直接部署在现有可重构商用 P4 交换机上。AFQ 目标是在**现有可重构交换机（仅支持少量硬件 FIFO 队列与读写寄存器）**上以线速近似公平队列（Fair Queueing）。

## 3. 核心机制拆解
AFQ 用两项硬件友好的近似机制替代逐流精确状态与硬件排序队列：
1. **用 Count-Min Sketch 近似逐流虚拟轮次状态**：
   - 理想 STFQ 需为每条活跃流记录上一个包的虚拟完成轮次（finish round）；
   - AFQ 使用交换机片上寄存器实现的 Count-Min Sketch 变体哈希记录各流轮次，大幅压缩逐流 SRAM 占用（哈希碰撞仅偶尔导致轮次略偏高）。
2. **用轮转 FIFO 队列 + RSP（Rotating Strict Priority）替代排序队列**：
   - 将连续的虚拟时间离散化为若干“轮次（round）”，每个轮次对应交换机端口上已有的一个普通硬件 **FIFO 队列**；
   - 出队采用 **RSP（轮转严格优先级）**：当前最早轮次对应的 FIFO 队列享有最高严格优先级；一旦该队列彻底排空，全局当前轮次加 1，并将这个空出来的物理 FIFO 队列轮转复用为未来最晚的新轮次队列（最低优先级）。

## 4. 机制级局限与边界
- **依赖可重构交换机与队列资源**：需要支持 P4 寄存器（Count-Min Sketch）与多轮转严格优先级队列的交换机；且时间离散化精度与可支持权重跨度受物理队列数限制。
- **单端口局部调度**：在多路径逐包喷洒场景下，交换机端口只按本端口的轮次独立调度，无法感知同一逻辑流在并行路径上的份额，导致重叠瓶颈处对多路径流重复计权。

## 5. 与 WAFT 的精确差异
- AFQ 通过**交换机内 Count-Min Sketch + 轮转 FIFO 队列（RSP）**近似单端口公平队列；
- WAFT 无需交换机侧 Sketch、队列轮转或可重构流水线，纯发送端控制单一跨路径聚合窗口，天然规避单端口重复计权问题。

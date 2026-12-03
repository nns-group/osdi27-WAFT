# ByteScheduler (ACM SOSP 2019)

## 1. 基本信息
- **论文标题**：A Generic Communication Scheduler for Distributed DNN Training Acceleration
- **作者**：Yanghua Peng, Yibo Zhu, Yangrui Chen, Yixin Bao, Bairen Yi, Chang Lan, Chuan Wu, Chuanxiong Guo (HKU, ByteDance)
- **会议/年份**：ACM SOSP 2019
- **核验来源**：论文官方记录（ACM SOSP '19 / `refs.bib`）与机制核验

## 2. 核心问题与目标
解决分布式深度神经网络（DNN）训练中的**计算与通信重叠不足**问题。在 TensorFlow、PyTorch、MXNet 等主流框架中，反向传播产生的梯度张量默认按到达顺序（FIFO）通过 Parameter Server 或 AllReduce 发出，体积庞大的深层梯度张量（如全连接层）会阻塞后续前向传播最先需要的浅层梯度，造成严重的队头阻塞与 GPU 空等。ByteScheduler 旨在提供一个**框架无关的通用通信调度层**，在无需修改模型或通信原语的前提下加速分布式训练。

## 3. 核心机制拆解
ByteScheduler 在深度学习框架引擎与底层通信引擎（PS / AllReduce）之间插入统一调度层，由五项核心机制构成：
1. **统一通信抽象与依赖代理（Dependency Proxy）**：
   - 将不同框架、不同同步模式（PS 的 Push/Pull 与 Ring/Tree AllReduce）统一封装为 `CommTask`；
   - 通过 Dependency Proxy 拦截并托管框架执行图中的张量依赖，使调度器可以安全地重排通信顺序而不破坏训练正确性。
2. **张量切分（Tensor Partitioning）**：
   - 将大体积梯度张量切分为粒度均匀的 `SubCommTask`，使高优先级的浅层梯度分片能够抢占正在传输的大张量，避免大张量独占链路造成长阻塞。
3. **关键路径优先级调度（Priority Queue）**：
   - 按下一轮前向传播的消费顺序（浅层优先）为 `SubCommTask` 赋予优先级，优先调度关键路径上的张量传输，最大化前向计算与反向通信的重叠度。
4. **基于信用的流量控制（Credit-Based Flow Control）**：
   - 维护一个滑动窗口式的在途信用额度（credit size），限制同时下发到底层通信引擎的字节数，防止底层 FIFO 队列积压过多低优先级分片而抵消抢占效果。
5. **贝叶斯优化自动调参（Bayesian Optimization）**：
   - 切分粒度过小会增加通信协议开销、过大又削弱抢占能力；信用窗口过小会压低链路利用率、过大又引入队头阻塞；
   - ByteScheduler 利用在线贝叶斯优化自动搜索最优的 `(partition size, credit size)` 组合。

## 4. 机制级局限与边界
- **作用于单作业应用层/主机运行时，不解决跨流跨作业网络争抢**：ByteScheduler 仅负责在作业内部对通信任务进行切分与下发排队，无法在多个并发训练作业或混部租户共享交换机瓶颈链路时，于网络层按权重比例隔离带宽。
- **不控制底层拥塞与多路径均衡**：底层数据传输仍完全依赖 TCP/RDMA 或现有集合通信库，对网络内部多路径上的加权份额没有控制力。

## 5. 与 WAFT 的精确差异
- ByteScheduler 属于**应用与框架运行时层的通信任务调度器**，通过张量切分与关键路径排序决定“同一作业内哪些张量先发”；
- WAFT 属于**网络传输层的加权带宽执行引擎**，在共享网络底层对并发流执行连续、亚毫秒级的多路径加权比例公平分配。二者处于不同层次且天然互补：上层可按训练关键路径或作业 SLA 设定流权重，由 WAFT 在共享数据中心 fabric 中精确落实。

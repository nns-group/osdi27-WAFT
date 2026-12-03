# Homa (ACM SIGCOMM 2018)

## 1. 基本信息
- **论文标题**：Homa: A Receiver-Driven Low-Latency Transport Protocol Using Network Priorities
- **作者**：Behnam Montazeri, Yilong Li, Mohammad Alizadeh, John Ousterhout (Stanford, MIT)
- **会议/年份**：ACM SIGCOMM 2018
- **核验来源**：**本地原文 PDF**（`/home/ljr/FPCC-experiments/waft-general-evaluation-plan-20261101/papers/homa_sigcomm18.pdf`）+ 机制复核

## 2. 核心问题与目标
针对数据中心 RPC 负载（极大量短消息与少量长消息共存），设计一种面向消息（而非字节流）的**接收端驱动低延迟传输协议**，在商用交换机上为短消息实现接近物理下界的尾延迟（P99 < 15 µs），同时保持高链路利用率。

## 3. 核心机制拆解
Homa 认为数据中心拥塞主要发生在**接收端下行链路**，因此把调度权交给接收端，并融合四项机制：
1. **首 RTT 未调度包（Unscheduled Packets）**：
   - 每个消息的前 $1$ RTT 字节（RTTbytes）无需等待许可，发送端直接盲发，使大多数短 RPC 在 1 RTT 内零握手完成。
2. **接收端 GRANT 授权拉取（Receiver-Driven Grants）**：
   - 超过未调度阈值的剩余消息字节必须等待接收端显式发回 **GRANT 报文**才能发送；
   - 接收端按 **SRPT** 策略优先向剩余字节最少的消息发 GRANT，从源头消除接收端下行队头阻塞。
3. **可控过量授权（Controlled Overcommitment）**：
   - 若接收端每次只授权一条消息，一旦该发送端受限于自身上行或慢响应，接收端下行就会闲置；
   - 因此接收端同时向多条消息（最多 `max_overcommit`，如 8 条）并发下发 GRANT 以保满利用率。
4. **商用交换机网络优先级队列**：
   - 接收端将有限的商用交换机硬件优先级队列划分为未调度与已调度两段，动态通告优先级切分阈值；
   - 高优短消息立刻抢占低优过量授权的后台包，从而在过量授权保持满吞吐的同时仍锁住极低排队延迟。

## 4. 机制级局限与边界
- **需替换整套传输栈为接收端 GRANT 协议 + 依赖多优先级队列**：Homa 是替代 TCP/RDMA 的全新 RPC 传输层，其调度权集中在单台接收主机，主要针对**接收端下行（ToR 下联）瓶颈**的 SRPT 优化，难以仲裁发生在**网络核心内部多路径重叠链路**上的跨接收端加权带宽分配。
- **目标为 SRPT 最小化消息延迟，而非连续加权共享**：优先级切分受限于商用交换机队列档位，不支持任意连续流权重比。

## 5. 与 WAFT 的精确差异
- Homa 通过**接收端 GRANT 拉取 + 可控过量授权 + 商用交换机多优先队列**解决 RPC 接收端瓶颈的 SRPT 低延迟传输；
- WAFT 保留现有发送端窗口型多路径传输框架（无需接收端 GRANT 协议或修改交换机优先级配置），针对包括**核心重叠多瓶颈**在内的任意拓扑提供发送端驱动的连续加权带宽分配。

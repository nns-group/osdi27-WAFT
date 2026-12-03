# EyeQ (USENIX NSDI 2013)

## 1. 基本信息
- **论文标题**：EyeQ: Practical Network Performance Isolation at the Edge
- **作者**：Vimalkumar Jeyakumar, Mohammad Alizadeh, David Mazières, Balaji Prabhakar, Changhoon Kim, Albert Greenberg (Stanford, Insieme, Windows Azure)
- **会议/年份**：USENIX NSDI 2013
- **核验来源**：**本地原文 PDF**（`/home/ljr/acmart-primary-sectioned/literature/cache/eyeq.pdf`）+ 机制复核

## 2. 核心问题与目标
在不修改交换机硬件、不信任租户传输协议（即便租户使用激进的 UDP 突发流而非友好 TCP）的前提下，在多租户云数据中心网络边缘为每个 VM/租户提供“如同接入独立专有交换机”的**工作保持最小带宽保障与性能隔离**。

## 3. 核心机制拆解
EyeQ 依托现代数据中心**高对分带宽（High Bisection Bandwidth）**的特性，先通过边缘准入控制将拥塞推到网络边缘（主机接入链路），再在端主机软件层用**接收端检测 + 发送端限速**形成闭环：
1. **核心前提（高对分带宽 + 无拥塞核心）**：
   - 假设数据中心核心无严重拥塞，竞争主要发生在主机的接入（ingress/egress）边缘链路。
2. **接收端拥塞检测器（Receiver-Side Congestion Detector）**：
   - 接收主机的软件层为每个 VM 运行类似 **RX-WRR（加权轮询）** 的调度/速率核算；
   - 按包到达驱动，监测各源发来的实际到达速率是否超出该 VM/流的公平份额；一旦超额，立即向源端反馈拥塞信号（类似 RCP 显式速率或单 bit ECN 风格反馈）。
3. **发送端逐目的限速器（Per-Destination Sender Rate Limiters）**：
   - 发送主机维护类似交换机 VOQ 的逐目的限速器（避免去往拥塞目的端的流量队头阻塞发往空闲目的端的流量）；
   - 根据接收端反馈运行类 AIMD/RCP 控制环动态调速（空闲时允许超发以实现工作保持；反馈失联时每 100 ms 减半以防黑洞拥塞）。

## 4. 机制级局限与边界
- **强依赖高对分带宽/无拥塞核心假设**：EyeQ 明确将带宽竞争“推到主机边缘”，无法感知或仲裁发生在交换机核心内部的重叠多瓶颈竞争。
- **粒度与状态**：面向 VM/租户级主机边缘隔离，发送端需维护逐目的限速器与收发双向显式反馈环。

## 5. 与 WAFT 的精确差异
- EyeQ 依靠**高对分带宽假设 + 接收端边缘检测 + 发送端逐目的限速**解决主机边缘的租户性能隔离（抗非合作 UDP 攻击，提供租户最小保障）；
- WAFT 不依赖核心无拥塞假设，也不需接收端特殊检测器或逐目的限速器——即便拥塞发生在交换机核心内部且存在重叠多路径瓶颈，发送端仅凭本地发包/ACK 时间戳的超龄积压积分即可直接兑现逻辑流级加权比例公平。

# WVCC (ACM SIGCOMM Posters & Demos 2017)

## 1. 基本信息
- **论文标题**：WVCC: Weighted Virtual Congestion Control for Datacenter Networks
- **作者**：Jiaqing Dong, Yi Wang, Chen Tian, Bo Jin, Hao Yin, Gong Zhang (Tsinghua, Nanjing Univ., Huawei)
- **会议/年份**：ACM SIGCOMM 2017 (Posters and Demos，3 页短文)
- **核验来源**：官方 ACM SIGCOMM 2017 论文记录核验

## 2. 核心问题与目标
公有云中不同租户 VM 运行异构的客户机 TCP 协议栈（有的不支持 ECN、有的窗口行为激进）。先前的虚拟拥塞控制（VCC，如 vCC、AC/DC TCP）在宿主机 vSwitch 层劫持/翻译客户机拥塞控制以统一策略，但只能做到等权公平或定性区分。WVCC 旨在在**虚拟化层（vSwitch）**实现**定量、按权重比例分配带宽**的虚拟拥塞控制。

## 3. 核心机制拆解
1. **虚拟化层（vSwitch）流量中介**：
   - 运行于宿主机虚拟交换机，无需修改客户机 VM 内部 TCP 协议栈，为每条虚拟流绑定管理员指定的权重。
2. **统一底层拥塞信号（ECN/丢包）并按权缩放虚拟拥塞窗口**：
   - 截获并屏蔽底层物理网络的 ECN 标记或丢包反馈，不直接交由异构客户机 TCP 各自乱调，而是在 vSwitch 层的虚拟拥塞控制环中依据流的权重按比例调节/缩放虚拟发送窗口（`cwnd`）或步调速率，实现逐流按权比例共享。

## 4. 机制级局限与边界
- **本质仍基于单路径 ECN/丢包窗口缩放**（类似单路径 MulTCP / 加权 DCTCP 思路）：依赖交换机 ECN 或丢包信号，缺乏对细粒度多路径逐包喷洒中并行路径队列不均与重叠多瓶颈耦合的理论保证与实证。
- **短文原型定位**：属 SIGCOMM 3 页 Poster/Demo 概念验证，未给出多路径聚合稳定控制器与大规模硬件/应用端到端验证。

## 5. 与 WAFT 的精确差异
- WVCC 在 **vSwitch 层通过截获 ECN/丢包并按权重缩放虚拟 TCP 窗口**实现单路径租户流加权；
- WAFT 提出**超龄在途字节积分（精确观测跨路径总积压）+ 有界增益聚合窗口控制器**，不依赖 ECN 标记或单路径窗口假设，直接在细粒度多路径逐包喷洒网络上保证多瓶颈 WPF 与全工况局部稳定性。

# D2TCP (ACM SIGCOMM 2012)

## 1. 基本信息
- **论文标题**：Deadline-Aware Datacenter TCP (D2TCP)
- **作者**：Balajee Vamanan, Jahangir Hasan, T. N. Vijaykumar (Purdue University, Google)
- **会议/年份**：ACM SIGCOMM 2012
- **核验来源**：官方 ACM SIGCOMM 2012 论文记录核验

## 2. 核心问题与目标
D3 和 PDQ 虽能感知截止期，但均要求改造交换机硬件且 D3 在高扇入突发下易出现优先级反转。D2TCP 旨在**完全不修改商用交换机**（仅复用 DCTCP 已有的标准 ECN 标记），通过纯端侧分散式拥塞控制实现**截止期感知传输**，并与常规 TCP/DCTCP 共存。

## 3. 核心机制拆解
1. **复用 DCTCP 的 ECN 拥塞程度估计 $\alpha$**：
   - 交换机只需普通的单阈值 ECN 标记；发送端统计每个 RTT 内带 ECN 标记的包比例 $\alpha \in [0, 1]$。
2. **基于截止期紧迫度的 $\gamma$-校正退避调制（Gamma-Correction）**：
   - 发送端依据剩余时间 $T_{\mathrm{rem}}$ 与理想完成时间计算截止期紧迫度因子 $d$（越临近截止期 $d$ 越大）；
   - 将 DCTCP 的退避比例 $\alpha$ 调制为 $p = \alpha^d$（由于 $0 \le \alpha \le 1$，当流临近截止期 $d > 1$ 时 $\alpha^d$ 更小，从而**退避幅度更小**、保持更大拥塞窗口抢占带宽；当流时间充裕 $d < 1$ 时 $\alpha^d$ 更大，**主动更大幅度退避**让出带宽）；
   - 窗口按 $W \leftarrow W(1 - p/2)$ 缩减，实现了去中心化、无优先级反转的截止期调节。

## 4. 机制级局限与边界
- **依赖 ECN 标记比例 $\alpha$ 做启发式退避调制，不能保证精确的任意连续带宽比例**：$\alpha^d$ 仅用于定性拉大紧急流与宽松流的退避差距，无法像 WPF 那样精确兑现应用指定的任意连续权重比（如 $1{:}2{:}3{:}4$ 或 $100\times$ 权重跨度），且在多路径逐包喷洒下，跨不均路径的 ECN 标记比例与 RTT 混杂会进一步放大分配偏差。
- **专用机制绑定截止期**：设计耦合于截止期退避公式，未提供通用策略接口（如算通重叠、共流对齐、多租户预算切分）。

## 5. 与 WAFT 的精确差异（含草稿纠偏！）
- **上一版草稿重大纠偏**：我上一版把 D2TCP 和 pFabric/PIAS/Homa/D3/PDQ 一起写成了 *"via strict switch priorities, receiver grants, or explicit switch reservations"* —— **这是明显错误！** D2TCP **完全不改交换机，既不用严格优先级也不用交换机预留**，它是纯端侧基于 ECN 的 $\gamma$-校正退避调制协议！
- **精确差异**：D2TCP 是在**商用 ECN 交换机上靠端侧启发式退避指数调制 $\alpha^d$** 实现专用截止期感知（非精确权重、单路径 ECN 耦合）；WAFT 则提供通用的、精确的**多路径流级连续加权分配原语**（不依赖 ECN），不仅能用本地反松弛度权重轻松表达截止期策略（§5.5.3），更能统一承载算通重叠、共流、多租户等广泛场景。

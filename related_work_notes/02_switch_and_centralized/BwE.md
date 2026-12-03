# BwE (ACM SIGCOMM 2015)

## 1. 基本信息
- **论文标题**：BwE: Flexible, Hierarchical Bandwidth Allocation for WAN Distributed Computing
- **作者**：Alok Kumar, Sushant Jain, Uday Naik, Anand Raghuraman, Nikhil Kasinadhuni, Enrique Cauich Zermeno, C. Stephen Gunn, Jing Ai, Björn Carlin, Mihai Amarandei-Stavila, Mathieu Robin, Aspi Siganporia, Stephen Stuart, Amin Vahdat (Google)
- **会议/年份**：ACM SIGCOMM 2015
- **核验来源**：官方 ACM SIGCOMM 2015 论文记录核验

## 2. 核心问题与目标
针对 Google 跨数据中心广域网（WAN，如 B4）带宽昂贵且难以过量配置的特点，BwE（Bandwidth Enforcer）解决大规模多业务/多组织共享广域网时的**分层策略委派、边际收益递减表达与多路径流量工程协同**问题。

## 3. 核心机制拆解
1. **带优先级的带宽效用函数（Prioritized Bandwidth Functions）**：
   - 业务不再只声明单一静态优先级，而是提交“带宽—价值”曲线（带宽函数），精确表达“前 10 Gbps 极关键、超出部分边际价值递减”的弹性需求。
2. **分层委派策略树（Hierarchical Delegation）**：
   - 按组织、部门、业务群组构建分层树；上级节点拿到带宽池后可独立向下级委派子策略，无需局部策略变动都惊动全网协调。
3. **集中式多路径分层最大最小分配引擎（Centralized Bandwidth Broker）**：
   - 集中式代理周期性收集全网容量、多路径转发状态与链路故障信息，自顶向下递归执行**分层最大最小公平（Hierarchical Max-Min Fairness）**计算，并将限速/分配规则下发到底层主机/边缘网关（同时保留运维人工接管接口）。

## 4. 机制级局限与边界
- **面向广域网（WAN）秒级/多秒级集中式周期调度**：BwE 的集中式收集—求解—下发周期针对广域网大业务群组设计，时间尺度（秒级）与粒度（业务聚合流组）均远粗于数据中心内部亚毫秒、微秒级 RTT 的单流动态竞争。

## 5. 与 WAFT 的精确差异
- BwE 通过**集中式分层代理与带宽函数**管理跨数据中心 WAN 的粗粒度业务聚合带宽；
- WAFT 面向数据中心内部微秒级 RTT 环境，完全在发送端以 $O(1)$ 状态实现亚毫秒、流级的多路径加权分配，无需集中代理或全局多路径转发视图（而在策略层面，§4.4 中“数据中心为租户分配总权重预算、租户内部分配”则吸收了类似的层级委派思想）。

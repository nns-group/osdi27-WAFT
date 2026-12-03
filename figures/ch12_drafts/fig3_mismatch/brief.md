# Figure Brief: Aggregate-Share Mismatch on Overlapping Multipath Routes (§2.3a)

1. **What it is**: Double-column 2-panel worked-example comparison (`504 × 166 pt`) illustrating the exact 3-flow, 2-path (`10 Gbps` each) example in §2.3(a): Flow A (`w=1`, Path 1), Flow B (`w=2`, Paths 1 & 2), Flow C (`w=1`, Path 2), with target aggregate ratio `1 : 2 : 1`.
2. **What differs per panel**:
   - **(a) Per-Link Independent Weighting (e.g., Per-Port WFQ / DWRR)**: Each link locally weights its competitors `1:2` → Path 1 gives `A: 3.3G, B: 6.7G`, Path 2 gives `B: 6.7G, C: 3.3G` → Aggregate rates become `(3.3, 13.3, 3.3)` Gbps (`1 : 4 : 1`), inflating Flow B by `2×` across paths.
   - **(b) Aggregate Weighted Allocation (Target / WAFT)**: Both links split `5.0G / 5.0G` → Aggregate rates become `(5.0, 10.0, 5.0)` Gbps (`1 : 2 : 1`), matching the target ratio exactly at 100% link utilization.
3. **One point argued**: Local per-link weighting double-counts multi-path flows across the congested paths they span, motivating aggregate-level bandwidth control.
4. **Layout & style**: Identical 3-column template in both panels (`Flows -> Parallel 10G Paths (bars to scale) -> Aggregate Rates (bars to scale)`), crimson outline solely on the inflated `13.3G` bar and Panel (a)'s verdict pill, green verdict pill on Panel (b).
5. **Caption draft**: Worked example from \S\ref{sec:background-challenges}(a): three persistent logical flows ($A{:}B{:}C = 1{:}2{:}1$) share two $10$~Gbps parallel paths, where $B$ spans both paths. (a)~Independent per-link weighting grants $B$ $20/3$~Gbps on each path, skewing aggregate rates to $1{:}4{:}1$; (b)~aggregate weighted allocation achieves the exact $(5, 10, 5)$~Gbps ($1{:}2{:}1$) shares at $100\%$ link utilization.

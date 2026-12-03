# Figure Brief: Multipath Pooling vs. Flow-Level Allocation (Motivation)

1. **What it is**: Double-column 3-panel mechanism comparison figure (`504 × 148 pt`) for §1 Introduction (or §2.1), contrasting three ways of running two competing flows (`F1` critical `w=3`, `F2` background `w=1`) across two parallel `100 Gbps` paths.
2. **Components**: Shared template across three aligned panels: two sender flows (`F1` blue, `F2` amber), two `100G` parallel path capacity bars drawn to scale, and aggregate throughput readouts (`F1`, `F2`), closed by a verdict pill.
3. **What differs per panel**:
   - **(a) Single-Path ECMP + WBA**: Hash collision pins both flows to Path 1 (`75G / 25G`), leaving Path 2 dashed-empty (`Idle 0G`) → `100G` total (`3:1`), 50% capacity stranded.
   - **(b) Packet Spraying + Equal CC**: Spraying pools both paths (`50G + 50G` per path), giving `200G` total (`1:1`) → ignores critical flow weight.
   - **(c) Packet Spraying + WAFT**: Spraying pools both paths (`75G + 25G` per path), yielding `150G / 50G` (`3:1`) → full `200G` pool + exact `3:1` shares.
4. **One point argued**: Neither single-path WBA alone nor equal-share multipath alone suffices; combining fine-grained multipath with flow-level bandwidth allocation lets critical flows draw on the fabric's full pooled capacity.
5. **Layout & style**: `panels-row`, `frame_template: identical`, palette matching WAFT paper (`#dae8fc`/`#1e4d7b` blue for critical/WAFT, `#ffe6cc`/`#9a4b00` amber for background, `#c00000` red only for failure verdicts, `#1b7a3d` green for WAFT verdict, dashed stroke solely for idle capacity).
6. **Caption draft**: Combining multipath transport with flow-level bandwidth allocation across two $100$~Gbps parallel paths ($w_1{:}w_2 = 3{:}1$). (a)~ECMP collision strands Path~2 even with WBA; (b)~packet spraying pools both links but equal-share congestion control divides capacity $1{:}1$; (c)~WAFT pairs packet spraying with sender-side backlog control to achieve full $200$~Gbps utilization at the intended $3{:}1$ shares.

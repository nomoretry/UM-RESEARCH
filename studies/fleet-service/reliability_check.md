# 事后探索 · 零失败周能支持的可靠性说法

前 k 个日历周全部可行的设施构成该窗口的集合。只在其后有登记任务的周计算失败设施周占比。完整车日为零的周肯定没有登记；其余各周，零接口设施已证实不可行，因此至少有一个登记车日。

两条 95% 上界均假定各周独立同分布。固定设施的零失败上界为 1 − 0.05^(1/k)，在 35 套中选择的同时上界为 1 − (0.05/35)^(1/k)。连续周来自同一承运人，任务随日期变化，而且窗口相互嵌套。这里核查这两条说法；独立同分布前提在本研究不成立，汇总频率也不是某套设施未来失败概率的估计。

在 21 个“子车队 × 窗口”中，观测频率高于固定设施上界的有 1 个，不高于的有 20 个；高于全菜单联合界的有 0 个，不高于的有 21 个。

| 队列 | 前缀周数 | 前缀全可行设施 | 后续至少失败一次 | 后续有任务周 | 失败设施周 / 设施周 | 频率 | 固定设施上界 | 联合上界 |
|---|---|---|---|---|---|---|---|---|
| 1-5 | 4 | 30 | 22 | 14 | 34 / 420 | 8.10% | 52.71% | 80.56% |
| 1-5 | 6 | 30 | 22 | 12 | 34 / 360 | 9.44% | 39.30% | 66.44% |
| 1-5 | 8 | 30 | 22 | 10 | 34 / 300 | 11.33% | 31.23% | 55.91% |
| 1-5 | 10 | 24 | 16 | 8 | 20 / 192 | 10.42% | 25.89% | 48.06% |
| 1-5 | 12 | 24 | 16 | 6 | 20 / 144 | 13.89% | 22.09% | 42.07% |
| 1-5 | 14 | 24 | 16 | 5 | 20 / 120 | 16.67% | 19.26% | 37.37% |
| 1-5 | 16 | 24 | 16 | 3 | 20 / 72 | 27.78% | 17.07% | 33.60% |
| 6-10 | 4 | 22 | 13 | 14 | 17 / 308 | 5.52% | 52.71% | 80.56% |
| 6-10 | 6 | 22 | 13 | 12 | 17 / 264 | 6.44% | 39.30% | 66.44% |
| 6-10 | 8 | 22 | 13 | 10 | 17 / 220 | 7.73% | 31.23% | 55.91% |
| 6-10 | 10 | 22 | 13 | 8 | 17 / 176 | 9.66% | 25.89% | 48.06% |
| 6-10 | 12 | 22 | 13 | 6 | 17 / 132 | 12.88% | 22.09% | 42.07% |
| 6-10 | 14 | 22 | 13 | 5 | 17 / 110 | 15.45% | 19.26% | 37.37% |
| 6-10 | 16 | 12 | 3 | 3 | 3 / 36 | 8.33% | 17.07% | 33.60% |
| 11-15 | 4 | 22 | 15 | 14 | 26 / 308 | 8.44% | 52.71% | 80.56% |
| 11-15 | 6 | 21 | 14 | 12 | 19 / 252 | 7.54% | 39.30% | 66.44% |
| 11-15 | 8 | 20 | 13 | 10 | 15 / 200 | 7.50% | 31.23% | 55.91% |
| 11-15 | 10 | 20 | 13 | 8 | 15 / 160 | 9.38% | 25.89% | 48.06% |
| 11-15 | 12 | 20 | 13 | 6 | 15 / 120 | 12.50% | 22.09% | 42.07% |
| 11-15 | 14 | 20 | 13 | 5 | 15 / 100 | 15.00% | 19.26% | 37.37% |
| 11-15 | 16 | 7 | 0 | 3 | 0 / 21 | 0.00% | 17.07% | 33.60% |

![后续失败频率与两条上界](figures/reliability_check.png)

# Post-opening exploration · Reliability after failure-free weeks

Each window retains builds feasible in every one of the first k calendar weeks. The frequency is the fraction of subsequent build-weeks with failed service among weeks with registered duties. Zero complete duty-days proves a week empty. In every other week the no-connector build is infeasible, establishing at least one registered duty.

Both 95% bounds assume independent, identically distributed weeks. With zero failures, the fixed-build bound is 1 − 0.05^(1/k); simultaneous coverage for 35 builds uses 1 − (0.05/35)^(1/k). Consecutive weeks share an operator, duties vary with the calendar and the windows overlap. The independence and identical-distribution premise does not hold here. The comparison audits the claims; the pooled frequency measures observed build-week failures. It does not estimate the future failure probability of any individual build.

Across 21 sub-fleet × window combinations, observed frequency exceeded the fixed-build bound in 1 and was at or below it in 20. It exceeded the menu-wide bound in 0 and was at or below it in 21.

| Trucks | Prefix weeks | Feasible in prefix | Ever failed later | Later active weeks | Failed / total build-weeks | Frequency | Fixed bound | Menu bound |
|---|---|---|---|---|---|---|---|---|
| 1-5 | 4 | 30 | 22 | 14 | 34 / 420 | 8.10% | 52.71% | 80.56% |
| 1-5 | 6 | 30 | 22 | 12 | 34 / 360 | 9.44% | 39.30% | 66.44% |
| 1-5 | 8 | 30 | 22 | 10 | 34 / 300 | 11.33% | 31.23% | 55.91% |
| 1-5 | 10 | 24 | 16 | 8 | 20 / 192 | 10.42% | 25.89% | 48.06% |
| 1-5 | 12 | 24 | 16 | 6 | 20 / 144 | 13.89% | 22.09% | 42.07% |
| 1-5 | 14 | 24 | 16 | 5 | 20 / 120 | 16.67% | 19.26% | 37.37% |
| 1-5 | 16 | 24 | 16 | 3 | 20 / 72 | 27.78% | 17.07% | 33.60% |
| 6-10 | 4 | 22 | 13 | 14 | 17 / 308 | 5.52% | 52.71% | 80.56% |
| 6-10 | 6 | 22 | 13 | 12 | 17 / 264 | 6.44% | 39.30% | 66.44% |
| 6-10 | 8 | 22 | 13 | 10 | 17 / 220 | 7.73% | 31.23% | 55.91% |
| 6-10 | 10 | 22 | 13 | 8 | 17 / 176 | 9.66% | 25.89% | 48.06% |
| 6-10 | 12 | 22 | 13 | 6 | 17 / 132 | 12.88% | 22.09% | 42.07% |
| 6-10 | 14 | 22 | 13 | 5 | 17 / 110 | 15.45% | 19.26% | 37.37% |
| 6-10 | 16 | 12 | 3 | 3 | 3 / 36 | 8.33% | 17.07% | 33.60% |
| 11-15 | 4 | 22 | 15 | 14 | 26 / 308 | 8.44% | 52.71% | 80.56% |
| 11-15 | 6 | 21 | 14 | 12 | 19 / 252 | 7.54% | 39.30% | 66.44% |
| 11-15 | 8 | 20 | 13 | 10 | 15 / 200 | 7.50% | 31.23% | 55.91% |
| 11-15 | 10 | 20 | 13 | 8 | 15 / 160 | 9.38% | 25.89% | 48.06% |
| 11-15 | 12 | 20 | 13 | 6 | 15 / 120 | 12.50% | 22.09% | 42.07% |
| 11-15 | 14 | 20 | 13 | 5 | 15 / 100 | 15.00% | 19.26% | 37.37% |
| 11-15 | 16 | 7 | 0 | 3 | 0 / 21 | 0.00% | 17.07% | 33.60% |

![Subsequent failure frequencies and bounds](figures/reliability_check.png)

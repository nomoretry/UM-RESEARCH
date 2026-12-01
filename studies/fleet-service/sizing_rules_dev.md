# 事后评估（开发用） · 四种车队充电定容办法

三条定容办法在承运人 1 以外的结果仅来自已接触的承运人，不作为跨承运人证据；未接触承运人中没有可用于办法比较的组。[跨承运人封存检验](cross_carrier_test.md)

这四种办法写于承运人 1 的结果公开之后。这里的表现属于开发用事后评估，不算检验。检验留给其他承运人（该检验已完成，见上）。所有选择只使用前 12 周；所选设施固定后，再查其后 7 周登记服务和补电需求。

每个登记段的 r 是本站使单车可行的最小 0.1 kW 刻度，另一站取菜单最大配置。单车上限 50 kW，电池容量 300 kWh，行程储备 30 kWh，段首末 150 kWh，仓库放行 45 分钟，效率 0.9。无需本站充电时 r 为零。超过单车上限时给出失败约束及该处缺口。

最便宜法取选型期全部可行设施中年费上界最低者。E1 逐站取各周段需求最大值，空周为 0，再以第一大乘以第一大与第二大的比值。第二大为 0 时比值取 1，并列最大时比值同为 1。E2 把最大必需电量 Q 和最短正时长 T 配对，要求为 Q/(0.9 T)。Q 是本站在该段最低可行功率下必须补入的最少电池侧电量，T 是本站该段全部已放行窗口时长。两个极值可以来自不同段，T 的计算包括有窗口但本站无需充电的段。E3 将行程带符号耗电乘 1.1，在原选型期登记段上重算，逐站取最大 r。

功率均按港区 / 仓库次序。超过 50 kW 的原始要求截为 50 kW，再从全选型期可行且满足两站要求的有价设施中选账单上界最低者。年费采用官方网费、新建接入、额定点。加价为相对同组最便宜法的账单区间差，同设施差额为零。功率和费用按显示精度取整，选择使用完整精度。

| 子车队 | 办法 | 站点要求 kW | 所选设施 | 选型 €/年 | 加价 €/年 | 七周服务 | 补电次数 | 补电 kWh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1-5 | 最便宜 | 无要求 | p1-40-w20 | 17,641.58–17,641.79 | 0.00 | 未完成 | 1 | 46.237 |
| 1-5 | E1 | 17.12 / 12.30 | p1-40-w20 | 17,641.58–17,641.79 | 0.00 | 未完成 | 1 | 46.237 |
| 1-5 | E2 | 50.00 / 50.00 | p1-50-w50 | 24,221.87–24,222.18 | 6,580.08–6,580.60 | 完成 | 0 | 0.000 |
| 1-5 | E3 | 50.00 / 50.00 | p1-50-w50 | 24,221.87–24,222.18 | 6,580.08–6,580.60 | 完成 | 0 | 0.000 |
| 6-10 | 最便宜 | 无要求 | p1-30-w20 | 11,859.57–11,859.65 | 0.00 | 未完成 | 2 | 24.378 |
| 6-10 | E1 | 23.82 / 15.93 | p1-30-w20 | 11,859.57–11,859.65 | 0.00 | 未完成 | 2 | 24.378 |
| 6-10 | E2 | 50.00 / 50.00 | p1-50-w50 | 18,875.93–18,876.02 | 7,016.28–7,016.45 | 完成 | 0 | 0.000 |
| 6-10 | E3 | 23.60 / 48.20 | p1-30-w50 | 15,876.06–15,876.14 | 4,016.41–4,016.57 | 未完成 | 1 | 19.540 |
| 11-15 | 最便宜 | 无要求 | p1-40-w20 | 25,790.48–25,790.61 | 0.00 | 未完成 | 1 | 25.952 |
| 11-15 | E1 | 19.72 / 22.66 | p1-40-w30 | 26,392.11–26,392.27 | 601.50–601.78 | 未完成 | 1 | 16.447 |
| 11-15 | E2 | 50.00 / 50.00 | p1-50-w50 | 31,846.01–31,846.27 | 6,055.41–6,055.79 | 完成 | 0 | 0.000 |
| 11-15 | E3 | 50.00 / 50.00 | p1-50-w50 | 31,846.01–31,846.27 | 6,055.41–6,055.79 | 完成 | 0 | 0.000 |

表中选择 50/50 kW 的设施与登记基准同额定。这些行的“完成”按构造成立，对能否守住没有额外信息。

## 情景总费用

按每补入电池 0.40 €/kWh，事件代价取表头所列值。年总费用 = 选型年费 + (52/7) ×（每次代价 × 七周事件数 + 电量单价 × 七周补电量）。单位为 2025 €/年，原场站购电账单沿用。

| 子车队 | 办法 | 50 €/次 | 150 €/次 | 300 €/次 |
| --- | --- | --- | --- | --- |
| 1-5 | 最便宜 | 18,150.40–18,150.61 | 18,893.26–18,893.46 | 20,007.55–20,007.75 |
| 1-5 | E1 | 18,150.40–18,150.61 | 18,893.26–18,893.46 | 20,007.55–20,007.75 |
| 1-5 | E2 | 24,221.87–24,222.18 | 24,221.87–24,222.18 | 24,221.87–24,222.18 |
| 1-5 | E3 | 24,221.87–24,222.18 | 24,221.87–24,222.18 | 24,221.87–24,222.18 |
| 6-10 | 最便宜 | 12,674.87–12,674.94 | 14,160.58–14,160.66 | 16,389.16–16,389.23 |
| 6-10 | E1 | 12,674.87–12,674.94 | 14,160.58–14,160.66 | 16,389.16–16,389.23 |
| 6-10 | E2 | 18,875.93–18,876.02 | 18,875.93–18,876.02 | 18,875.93–18,876.02 |
| 6-10 | E3 | 16,305.55–16,305.63 | 17,048.41–17,048.49 | 18,162.69–18,162.77 |
| 11-15 | 最便宜 | 26,239.03–26,239.15 | 26,981.88–26,982.01 | 28,096.17–28,096.30 |
| 11-15 | E1 | 26,812.41–26,812.57 | 27,555.26–27,555.42 | 28,669.55–28,669.71 |
| 11-15 | E2 | 31,846.01–31,846.27 | 31,846.01–31,846.27 | 31,846.01–31,846.27 |
| 11-15 | E3 | 31,846.01–31,846.27 | 31,846.01–31,846.27 | 31,846.01–31,846.27 |

## 事后参照 · 逐站最大所需功率与各办法要求（kW）

| 子车队 | 检验期最大 r | 最便宜法 R | E1 R | E2 R | E3 R |
| --- | --- | --- | --- | --- | --- |
| 1-5 | 34.2 / 30.7 | 无要求 | 17.12 / 12.30 | 50.00 / 50.00 | 50.00 / 50.00 |
| 6-10 | 41.5 / 21.0 | 无要求 | 23.82 / 15.93 | 50.00 / 50.00 | 23.60 / 48.20 |
| 11-15 | 38.3 / 31.9 | 无要求 | 19.72 / 22.66 | 50.00 / 50.00 | 50.00 / 50.00 |

## 规则超出菜单与无解

共有 5 个队列与办法组合触发截断，规则无解 0 个。E3 的 >50 表示两站单车均达上限仍有原登记段无法完成，超出的具体 kW 数不可识别。截断后的设施按原耗电的选型期记录检查可行性。

| 子车队 | 办法 | 原始要求 kW | 截断要求 kW |
| --- | --- | --- | --- |
| 1-5 | E2 | 88.67 / 9,752.83 | 50.00 / 50.00 |
| 1-5 | E3 | >50 / >50 | 50.00 / 50.00 |
| 6-10 | E2 | 87.58 / 1,144.53 | 50.00 / 50.00 |
| 11-15 | E2 | 404.80 / 1,054.29 | 50.00 / 50.00 |
| 11-15 | E3 | >50 / >50 | 50.00 / 50.00 |

## 选型期极值

| 子车队 | 站点 | 最大周值 kW | 第二大 kW | 外推比 | 最大 Q (kWh) | 最短正 T (h) |
| --- | --- | --- | --- | --- | --- | --- |
| 1-5 | PORT | 16.6 | 16.1 | 1.0311 | 686.621 | 8.60422 |
| 1-5 | WAREHOUSE | 12.3 | 0.0 | 1.0000 | 123.851 | 0.01411 |
| 6-10 | PORT | 19.4 | 15.8 | 1.2278 | 745.197 | 9.45440 |
| 6-10 | WAREHOUSE | 14.5 | 13.2 | 1.0985 | 78.673 | 0.07638 |
| 11-15 | PORT | 17.2 | 15.0 | 1.1467 | 878.738 | 2.41201 |
| 11-15 | WAREHOUSE | 18.8 | 15.6 | 1.2051 | 167.819 | 0.17686 |

1–5 子车队仓库的第二大周值为零，按约定取比值 1。

# Post hoc evaluation (development use) · Four fleet charging sizing rules

Results beyond carrier 1 for the three sizing rules came only from the previously exposed carrier and are not cross-carrier evidence. No group from an unexposed carrier contributed to the comparison. [Sealed cross-carrier test](cross_carrier_test.md)

The four rules were written after results for carrier 1 became public. Performance here is a post hoc development assessment and does not count as validation. Validation was reserved for other carriers (that test is now complete, see above). Each choice uses only the first 12 weeks. After fixing the chosen builds, we look up registered service and top-ups in the subsequent 7 weeks.

For each registered segment, r is the smallest feasible site rating on a 0.1 kW grid with exclusive access and maximum equipment at the other site. The truck limit is 50 kW, battery capacity is 300 kWh, trip reserve is 30 kWh, segment endpoints are 150 kWh, warehouse release takes 45 minutes and efficiency is 0.9. A segment requiring no energy at this site has zero r. Above the truck limit, the records give the failed constraint and its shortfall.

Cheapest takes the build with the lowest upper annual bill among those feasible throughout sizing. E1 takes each site's maximum segment requirement in each week, using 0 for empty weeks, then multiplies the largest weekly maximum by the ratio of largest to second largest. A second maximum of 0 sets the ratio to 1, and tied maxima also give 1. E2 combines maximum necessary charge Q with shortest positive dwell T, requiring Q/(0.9 T). Q is the minimum battery-side energy needed from this site at its minimum feasible rating for the segment. T sums all released windows at this site in the segment. The extrema can come from different segments, and positive dwell counts even for segments requiring no charge at this site. E3 scales signed trip energy by 1.1 on the original sizing-period segments and takes the largest recomputed r at each site.

Power pairs give port / warehouse. Raw requirements above 50 kW are capped at 50 kW. Among quoted builds feasible in every sizing week and meeting both thresholds, choose the lowest upper bill. Bills use official tariffs, new connections and rated power. Premiums are interval differences relative to Cheapest within the group, with zero difference for the same build. Displayed values are rounded; selection uses full precision.

| Sub-fleet | Rule | Required kW | Selected build | Sizing EUR/year | Premium EUR/year | Seven-week service | Events | Battery kWh |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1-5 | Cheapest | None | p1-40-w20 | 17,641.58–17,641.79 | 0.00 | Failed | 1 | 46.237 |
| 1-5 | E1 | 17.12 / 12.30 | p1-40-w20 | 17,641.58–17,641.79 | 0.00 | Failed | 1 | 46.237 |
| 1-5 | E2 | 50.00 / 50.00 | p1-50-w50 | 24,221.87–24,222.18 | 6,580.08–6,580.60 | Held | 0 | 0.000 |
| 1-5 | E3 | 50.00 / 50.00 | p1-50-w50 | 24,221.87–24,222.18 | 6,580.08–6,580.60 | Held | 0 | 0.000 |
| 6-10 | Cheapest | None | p1-30-w20 | 11,859.57–11,859.65 | 0.00 | Failed | 2 | 24.378 |
| 6-10 | E1 | 23.82 / 15.93 | p1-30-w20 | 11,859.57–11,859.65 | 0.00 | Failed | 2 | 24.378 |
| 6-10 | E2 | 50.00 / 50.00 | p1-50-w50 | 18,875.93–18,876.02 | 7,016.28–7,016.45 | Held | 0 | 0.000 |
| 6-10 | E3 | 23.60 / 48.20 | p1-30-w50 | 15,876.06–15,876.14 | 4,016.41–4,016.57 | Failed | 1 | 19.540 |
| 11-15 | Cheapest | None | p1-40-w20 | 25,790.48–25,790.61 | 0.00 | Failed | 1 | 25.952 |
| 11-15 | E1 | 19.72 / 22.66 | p1-40-w30 | 26,392.11–26,392.27 | 601.50–601.78 | Failed | 1 | 16.447 |
| 11-15 | E2 | 50.00 / 50.00 | p1-50-w50 | 31,846.01–31,846.27 | 6,055.41–6,055.79 | Held | 0 | 0.000 |
| 11-15 | E3 | 50.00 / 50.00 | p1-50-w50 | 31,846.01–31,846.27 | 6,055.41–6,055.79 | Held | 0 | 0.000 |

Rows selecting 50/50 kW use the same ratings as the registration baseline. Service holds by construction in those rows and provides no additional evidence.

## Scenario total cost

At 0.40 EUR per battery kWh, vary the event charge as shown. Annual total = sizing bill + (52/7) × (event charge × seven-week events + energy price × seven-week battery energy). Units are 2025 EUR/year; the original site procurement bills are retained.

| Sub-fleet | Rule | 50 EUR/event | 150 EUR/event | 300 EUR/event |
| --- | --- | --- | --- | --- |
| 1-5 | Cheapest | 18,150.40–18,150.61 | 18,893.26–18,893.46 | 20,007.55–20,007.75 |
| 1-5 | E1 | 18,150.40–18,150.61 | 18,893.26–18,893.46 | 20,007.55–20,007.75 |
| 1-5 | E2 | 24,221.87–24,222.18 | 24,221.87–24,222.18 | 24,221.87–24,222.18 |
| 1-5 | E3 | 24,221.87–24,222.18 | 24,221.87–24,222.18 | 24,221.87–24,222.18 |
| 6-10 | Cheapest | 12,674.87–12,674.94 | 14,160.58–14,160.66 | 16,389.16–16,389.23 |
| 6-10 | E1 | 12,674.87–12,674.94 | 14,160.58–14,160.66 | 16,389.16–16,389.23 |
| 6-10 | E2 | 18,875.93–18,876.02 | 18,875.93–18,876.02 | 18,875.93–18,876.02 |
| 6-10 | E3 | 16,305.55–16,305.63 | 17,048.41–17,048.49 | 18,162.69–18,162.77 |
| 11-15 | Cheapest | 26,239.03–26,239.15 | 26,981.88–26,982.01 | 28,096.17–28,096.30 |
| 11-15 | E1 | 26,812.41–26,812.57 | 27,555.26–27,555.42 | 28,669.55–28,669.71 |
| 11-15 | E2 | 31,846.01–31,846.27 | 31,846.01–31,846.27 | 31,846.01–31,846.27 |
| 11-15 | E3 | 31,846.01–31,846.27 | 31,846.01–31,846.27 | 31,846.01–31,846.27 |

## Hindsight reference · Site maxima and rule requirements (kW)

| Sub-fleet | Test maximum r | Cheapest R | E1 R | E2 R | E3 R |
| --- | --- | --- | --- | --- | --- |
| 1-5 | 34.2 / 30.7 | None | 17.12 / 12.30 | 50.00 / 50.00 | 50.00 / 50.00 |
| 6-10 | 41.5 / 21.0 | None | 23.82 / 15.93 | 50.00 / 50.00 | 23.60 / 48.20 |
| 11-15 | 38.3 / 31.9 | None | 19.72 / 22.66 | 50.00 / 50.00 | 50.00 / 50.00 |

## Requirements beyond the menu and rules without a solution

5 group-rule combinations trigger capping; 0 rules have no solution. For E3, >50 means that a registered segment still fails with both sites at the truck limit; the excess kW cannot be quantified. Build feasibility after capping uses the original sizing energy.

| Sub-fleet | Rule | Raw kW | Capped kW |
| --- | --- | --- | --- |
| 1-5 | E2 | 88.67 / 9,752.83 | 50.00 / 50.00 |
| 1-5 | E3 | >50 / >50 | 50.00 / 50.00 |
| 6-10 | E2 | 87.58 / 1,144.53 | 50.00 / 50.00 |
| 11-15 | E2 | 404.80 / 1,054.29 | 50.00 / 50.00 |
| 11-15 | E3 | >50 / >50 | 50.00 / 50.00 |

## Sizing-period extrema

| Sub-fleet | Site | Largest weekly kW | Second kW | Ratio | Maximum Q (kWh) | Shortest positive T (h) |
| --- | --- | --- | --- | --- | --- | --- |
| 1-5 | PORT | 16.6 | 16.1 | 1.0311 | 686.621 | 8.60422 |
| 1-5 | WAREHOUSE | 12.3 | 0.0 | 1.0000 | 123.851 | 0.01411 |
| 6-10 | PORT | 19.4 | 15.8 | 1.2278 | 745.197 | 9.45440 |
| 6-10 | WAREHOUSE | 14.5 | 13.2 | 1.0985 | 78.673 | 0.07638 |
| 11-15 | PORT | 17.2 | 15.0 | 1.1467 | 878.738 | 2.41201 |
| 11-15 | WAREHOUSE | 18.8 | 15.6 | 1.2051 | 167.819 | 0.17686 |

For the 1–5 sub-fleet warehouse, the second weekly maximum is zero, giving a ratio of 1 by convention.

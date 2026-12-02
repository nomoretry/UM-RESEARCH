# 接口占用放松与场站定容

这是一次探索性的方法对照。承运人 1 的数据在分析前已全部开封。本轮是事后分析，不是预登记检验，也不提供样本外证据或外部验证。

在每个子车队的 35 套有价设施中，两种模型得到相同的可行集合，也选出了相同的最低年费设施。把所选设施放回精确模型，三个子车队都能完成选型期登记服务，随后均有登记服务未能完成。

| 车辆名次 | 精确可行 | 放松可行 | 新增可行设施 | 两种模型的最低设施，港区/仓库 kW | 精确模型下的选型期 / 随后各周 |
|---|---:|---:|---|---|---|
| 1–5 | 24 | 24 | 无 | 40/20 | 可行 / 未守住 |
| 6–10 | 22 | 22 | 无 | 30/20 | 可行 / 未守住 |
| 11–15 | 20 | 20 | 无 | 40/20 | 可行 / 未守住 |

| 车辆名次 | 精确年费（€/年） | 放松年费（€/年） | 少计（€/年） | 少计（占精确年费） |
|---|---:|---:|---:|---:|
| 1–5 | 17,641.58–17,641.79 | 17,640.56 | 1.02–1.23 | 0.00581%–0.00696% |
| 6–10 | 11,859.57–11,859.65 | 11,859.41 | 0.16–0.23 | 0.00137%–0.00196% |
| 11–15 | 25,790.48–25,790.61 | 25,787.23 | 3.26–3.38 | 0.01263%–0.01312% |

精确模型在整个刻钟内将一个接口预留给一辆车。放松模型允许将这份预留分给多辆车，仍限制每辆车的占用份额、车辆和站点功率、电池电量及行程储备。仓库仍在到达后 45 分钟放行。选型期从 2021-09-27 起共 12 周，随后 7 周用于回查。两个时期分别沿用 50/50 kW 基准在精确模型下登记的任务。

年费采用额定点、官方网费和新建接入，以 2025 年欧元计，选型期购电按 52/12 年化。最低集合包括所有费用下界不超过最小完整上界加 0.00000001 欧元的设施。差额按精确下界减放松上界、精确上界减放松下界计算，百分比分别除以对应的精确费用端点。表中金额四舍五入到分。区间两端显示相同时只列一个数。

三个子车队的最低集合都只有表中一套设施。“选小且精确不可行”和“选小但精确仍可行”两种结局均未出现。两种选法的随后各周结果取自同一设施的既有精确证书。

**不能据此推断什么。** 这些结果不能判断货运流模型的结论是否有误，也不能外推到其他承运人或车队规模。

**未做。** 本轮没有放松登记步骤或网费分段，没有分析 16–18 号车或其他承运人。

---

# Connector relaxation and depot sizing

This exploratory comparison uses carrier 1 data that had already been opened in full. It is a post hoc analysis, not a preregistered test, out-of-sample evidence or external validation.

Among the 35 priced builds for each subfleet, both models identified the same feasible set and selected the same minimum-cost facility. In the exact model, each selected facility served all registered duties during sizing and missed registered service in the following weeks.

| Vehicle ranks | Exact feasible | Relaxed feasible | Additional feasible builds | Minimum under both models, port/warehouse kW | Exact service during sizing / following weeks |
|---|---:|---:|---|---|---|
| 1–5 | 24 | 24 | None | 40/20 | Feasible / missed service |
| 6–10 | 22 | 22 | None | 30/20 | Feasible / missed service |
| 11–15 | 20 | 20 | None | 40/20 | Feasible / missed service |

| Vehicle ranks | Exact annual bill (€/year) | Relaxed annual bill (€/year) | Understatement (€/year) | Understatement (% of exact bill) |
|---|---:|---:|---:|---:|
| 1–5 | 17,641.58–17,641.79 | 17,640.56 | 1.02–1.23 | 0.00581%–0.00696% |
| 6–10 | 11,859.57–11,859.65 | 11,859.41 | 0.16–0.23 | 0.00137%–0.00196% |
| 11–15 | 25,790.48–25,790.61 | 25,787.23 | 3.26–3.38 | 0.01263%–0.01312% |

The exact model reserves a connector for one truck throughout a quarter-hour. The relaxed model allows trucks to share that reservation while retaining the limits on each truck’s occupancy, vehicle and site power, battery energy and trip reserves. Warehouse access still begins 45 minutes after arrival. Sizing began on 2021-09-27 and covered 12 weeks, followed by 7 weeks for the service comparison. Both periods used their existing duties registered by the exact model at the 50/50 kW baseline.

Bills use rated operation, official network charges and new connections, in 2025 euros. Sizing-period purchases are annualised by 52/12. The minimum-cost set includes every build with a lower bound at most 0.00000001 euros above the smallest complete upper bound. The difference pairs the exact lower bound with the relaxed upper bound and the exact upper bound with the relaxed lower bound. Each percentage uses the corresponding exact endpoint as its denominator. Amounts are rounded to cents. Matching rounded endpoints are shown once.

Each subfleet’s minimum-cost set contains only the facility shown. Neither a smaller build that was infeasible in the exact model nor a smaller build that remained feasible was observed. Both selections therefore share the same archived exact service certificates for the following weeks.

**Limits of inference.** These results cannot determine whether a freight-flow model’s conclusions are wrong or support extrapolation to other carriers or fleet sizes.

**Outside the comparison.** Registration and tariff bands were held fixed. Vehicle ranks 16–18 and other carriers were excluded.

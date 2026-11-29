# 车队充电设施的服务与费用模型

## 设施与下标

车辆 v、日期 d、车日 i、周 w、行程 j、站点 s、接口 b、刻钟 q。每个刻钟为 15 分钟。按行程、窗口、电价与刻钟边界划分片段 a，时长 hₐ 小时。集合 G 中前一项为港区与仓库关闭或各装单接口的组合，后一项为港区双接口的总额定功率与仓库各档的组合，每个双接口港区安装两台 50 kW 设备。

$$
i=(v,d),\quad K=\{0,20,30,40,50\}\ {\rm kW},\quad G=(K\times K)\ \dot\cup\ (\{50,100\}\times K),\quad |G|=35.\tag{1}
$$

`src/um_charging/site_sizing.py::design_grid` · `src/um_charging/site_sizing.py::Design.chargers` · `src/um_charging/fleet_service.py::_events`

## 停靠窗口

可用指标 A 表示车辆在整个片段均可于该站充电。仓库从真实到达时刻计算放行，日界裁切时也保留原抵达时刻。

$$
A_{vsa}=\mathbf1\{a\subseteq[\max(t_{\rm start},t_{\rm arr}+\delta_s),t_{\rm end}]\},\quad(\delta_P,\delta_W)=(0,45)\ {\rm min}.\tag{2}
$$

`src/um_charging/fleet_service.py::build_case` · `src/um_charging/energy_boundary.py::Period.__init__`

## 接口与单车功率

y 为接口占用，p 为电表侧 kW，e 为电表侧 kWh。每个接口在同一刻钟只分配给一辆车，每车最多占一枪。实现合并相同整时段的占用计数，排程再展开到具名接口。R 是站点额定功率。

$$
y_{vsbq}\in\{0,1\},\quad\sum_v y_{vsbq}\le1,\quad\sum_{s,b}y_{vsbq}\le1,\quad 0\le p_{vsa}\le A_{vsa}\min(50,R_s)\sum_b y_{vsbq(a)},\quad e_{vsa}=h_a p_{vsa}.\tag{3}
$$

`src/um_charging/site_sizing.py::_grouped_zero_delay_matrix` · `src/um_charging/site_sizing.py::_expand_grouped`

## 站点电表与接入

C 为额定运行点的限额。M 为刻钟平均功率，P 为由实际调度算出的需量峰值。登记设施两站各有一枪，各额定 50 kW，已有接入为港区 100 kW、仓库 75 kW。

$$
\sum_v p_{vsa}\le R_s,\qquad M_{sq}=4\sum_{v,a\subset q}e_{vsa}\le C_s,\qquad P_s=\max_q M_{sq}.\tag{4}
$$

`src/um_charging/site_sizing.py::_grouped_zero_delay_matrix` · `src/um_charging/site_sizing.py::meter_replay`

## 电池与行程

x 表示服务，D 为带符号行程耗电，再生可为负。出发前累加上一趟到达后至本趟出发的电量，首趟从当日初始电量开始。日末等于末次到达电量加其后的站内充电。状态以电池侧 kWh 表示。

$$
B^-_j=B^+_{j-1}+0.9\!\sum_{s,a\ {\rm between\ trips}}e_{vsa},\quad B^+_j=B^-_j-x_iD_j,\quad 30\le B^-_j,B^+_j\le300.\tag{5}
$$

`src/um_charging/cabinet_model.py::_balance`

## 边界 B

同车日历相邻且行程记录衔接的已服务车日组成连续段 l，按周独立。缺日、未登记车日和记录断点均断段。登记模型用服务指标激活段界，固定服务模型只保留登记车日。

$$
B_{\rm first(l)}=B_{\rm last(l)}=150\ {\rm kWh},\qquad B_{\rm close(i)}=B_{\rm open(i')}\quad(i,i'\ {\rm linked}).\tag{6}
$$

`src/um_charging/energy_boundary.py::calendar` · `src/um_charging/cabinet_model.py::_levels`

## 逐日登记

在基准设施下，先最大化当天完成车日数，锁定先前各日，受全周物理可行约束。当日有 n 个车日，r 是按顺序分配的平局位号。外部检验的参考重合集合为空。只有整数分数的界闭合时才锁定当天。

$$
\max\sum_{i\in d}(2^n+2^{r_i})x_i,\quad x_i\in\{0,1\},\quad x_{i'}=\bar x_{i'}\quad(d'<d).\tag{7}
$$

`src/um_charging/holdout_service.py::_day_weights` · `src/um_charging/holdout_service.py::solve_service_day` · `src/um_charging/m11_external_study.py::register`

## 固定服务与购电

先在给定设施逐周检查全部登记车日 F，空周直接可行。有一周不可行即排除。对完成整个选型期的设施，按周最小化日前购电。π 以实际柏林交付小时的 €/MWh 计，电量用 kWh。

$$
x_i=1\ (i\in F_w),\quad \min 0\ \text{(service)},\qquad H_{gw}=\min\sum_{v,s,a}\pi_a e_{vsa}/1000.\tag{8}
$$

`src/um_charging/m11_external_study.py::matrix` · `src/um_charging/m10_final_evidence.py::_shape` · `src/um_charging/m10_inputs.py::_prices` · `src/um_charging/m11_external_study.py::select`

## 两档网费

样本含 k 周，每站年用电量除以本期峰值得满负荷小时。零用电按零小时计。官方网费在分界点进入高档。单价依次为 €/kW·年和 €/kWh。

$$
Q_s=(52/k)\sum_{w,v,a}e_{vsa},\quad h_s=Q_s/P_s,\quad(d_s,t_s)=\begin{cases}(22.79,0.0876)&h_s<2500\\(208.38,0.0133)&h_s\ge2500.\end{cases}\tag{9}
$$

`src/um_charging/m10_costs.py::_parameters` · `src/um_charging/cabinet_tariff.py::select_band` · `src/um_charging/cabinet_tariff.py::settle`

## 年化投资

设备按装机档逐台求和，安装比例 sᵢ 随本金年化，维护比例 sₘ 按年计，r 为折现率，n 为寿命。50 kW 设备采用已有基准。β 为折成年金后的单位接入费。新建按额定容量，既有按超过已有容量的增量。登记基准另按登记接入额计。

$$
a=r/[1-(1+r)^{-n}],\quad K_b=I_b[(1+s_I)a+s_M],\quad K_{\rm conn}=\beta\sum_s R_s\ \text{or}\ \beta\sum_s(R_s-C_s^{\rm old})_+.\tag{10}
$$

`src/um_charging/site_sizing.py::_load_costs` · `src/um_charging/site_sizing.py::annual_capital_costs` · `src/um_charging/m10_final_bills.py::capital`

## 价格换算与年费

购电 H 按交付年 y 换算，网费按费率年换算，设备与接入采用同价格年口径。跨年周上界用分日排程，下界按较小换算系数并用负价时段下界校正。周内先满足服务、最小化购电，再用所得排程结算需量费并比较设施年费。

$$
I_{2021}=103.1,\ I_{2022}=110.2,\ I_{2024}=119.3,\ I_{2025}=121.9,\quad J_g=\sum_bK_b+K_{\rm conn}+\frac{52}{k}\sum_{w,y}H_{gwy}\frac{I_{2025}}{I_y}+\frac{I_{2025}}{I_{2024}}\sum_s(d_sP_s+t_sQ_s).\tag{11}
$$

`src/um_charging/m11_external_study.py::bill` · `src/um_charging/m11_external_study.py::purchase`

## 设施选择与证书

b 为设施选择指标，实现枚举整个菜单。分别比较新建、既有接入的年费区间，保留下界能触及最小上界的全部设施。限时的周购电结果须有可回放排程且区间足够窄。固定服务的可行由排程证明，不可行须有原生判定；两者均缺则未定。无求解回放核对输入、原生状态和界、行程、接口及电表。检验期全部最低成员可行则守住，全部失败则未守住，成员分歧或证据不足则未定。

$$
\sum_g b_g=1,\quad b_g\in\{0,1\},\quad G_{\min}=\{g:L_g\le\min_jU_j+10^{-8}\},\qquad U_w-L_w\le0.10\ {\rm EUR}.\tag{12}
$$

`src/um_charging/m11_external_study.py::rank` · `src/um_charging/m11_external_study.py::verdict` · `src/um_charging/m10_evidence.py::_admitted_result` · `src/um_charging/m11_external_evidence.py::replay`

## 适用范围

本研究限于单一承运人。行程耗电取自上游仿真，站点映射和停车时长上界由记录推断。电池容量 300 kWh、充电效率 0.9、仓库放行 45 分钟、段界电量 150 kWh、行程储备 30 kWh 和两站既有接入 100/75 kW 均为情景假设；模型不含双向充电或站点储能。全信息模型给定行程与停靠，省略途中补电、随电量变化的充电曲线、电池老化与排队等待。仅在 1–5 队列另做过非先知运营对照。事后补电扩展的需求量单列报告。

# Service and cost model for fleet charging facilities

## Facilities and indices

Index vehicles v, dates d, duties i, weeks w, trips j, stations s, connectors b and quarter-hours q. Each quarter-hour has 15 minutes. Split intervals a of duration hₐ hours at trip, dwell, price and meter boundaries. The first menu component combines closed or single-connector sites. The second combines two-connector port ratings with all warehouse ratings, installing two 50 kW units at the port.

$$
i=(v,d),\quad K=\{0,20,30,40,50\}\ {\rm kW},\quad G=(K\times K)\ \dot\cup\ (\{50,100\}\times K),\quad |G|=35.\tag{1}
$$

`src/um_charging/site_sizing.py::design_grid` · `src/um_charging/site_sizing.py::Design.chargers` · `src/um_charging/fleet_service.py::_events`

## Dwell windows

Eligibility A requires that the truck can use that station for the entire interval. Warehouse release uses the actual arrival, including for windows clipped at midnight.

$$
A_{vsa}=\mathbf1\{a\subseteq[\max(t_{\rm start},t_{\rm arr}+\delta_s),t_{\rm end}]\},\quad(\delta_P,\delta_W)=(0,45)\ {\rm min}.\tag{2}
$$

`src/um_charging/fleet_service.py::build_case` · `src/um_charging/energy_boundary.py::Period.__init__`

## Connectors and truck power

Binary y reserves a connector, p is grid-side kW and e is grid-side kWh. A connector has a single owner per quarter and a truck at most one connector. Equivalent whole-quarter reservations are pooled and then expanded to named connectors. R is the site rating.

$$
y_{vsbq}\in\{0,1\},\quad\sum_v y_{vsbq}\le1,\quad\sum_{s,b}y_{vsbq}\le1,\quad 0\le p_{vsa}\le A_{vsa}\min(50,R_s)\sum_b y_{vsbq(a)},\quad e_{vsa}=h_a p_{vsa}.\tag{3}
$$

`src/um_charging/site_sizing.py::_grouped_zero_delay_matrix` · `src/um_charging/site_sizing.py::_expand_grouped`

## Site meters and connection

C is the cap at the rated operating point. M is the quarter-hour average and P the demand peak computed from dispatch. Registration uses one 50 kW connector per site, with existing connections of 100 kW at the port and 75 kW at the warehouse.

$$
\sum_v p_{vsa}\le R_s,\qquad M_{sq}=4\sum_{v,a\subset q}e_{vsa}\le C_s,\qquad P_s=\max_q M_{sq}.\tag{4}
$$

`src/um_charging/site_sizing.py::_grouped_zero_delay_matrix` · `src/um_charging/site_sizing.py::meter_replay`

## Battery and trips

Indicator x denotes service; signed trip draw D allows regeneration. Add charging between the previous arrival and the current departure, using the daily opening state before the first trip. The daily closing state is the last arrival plus subsequent site energy after losses. States are in battery-side kWh.

$$
B^-_j=B^+_{j-1}+0.9\!\sum_{s,a\ {\rm between\ trips}}e_{vsa},\quad B^+_j=B^-_j-x_iD_j,\quad 30\le B^-_j,B^+_j\le300.\tag{5}
$$

`src/um_charging/cabinet_model.py::_balance`

## Boundary B

A segment l consists of consecutively served dates of one truck with linked trip records, independently within a week. Missing dates, unregistered duties and unmatched trips break a segment. Service indicators activate these boundaries in registration. Fixed service retains registered duties only.

$$
B_{\rm first(l)}=B_{\rm last(l)}=150\ {\rm kWh},\qquad B_{\rm close(i)}=B_{\rm open(i')}\quad(i,i'\ {\rm linked}).\tag{6}
$$

`src/um_charging/energy_boundary.py::calendar` · `src/um_charging/cabinet_model.py::_levels`

## Daily registration

At the registration build, first maximise the day's completed duties, fixing earlier dates subject to week-wide feasibility. For n duties today, r is the ordered tie-break bit. The external comparison has an empty overlap reference. Lock today's decisions only when the integer score bounds close.

$$
\max\sum_{i\in d}(2^n+2^{r_i})x_i,\quad x_i\in\{0,1\},\quad x_{i'}=\bar x_{i'}\quad(d'<d).\tag{7}
$$

`src/um_charging/holdout_service.py::_day_weights` · `src/um_charging/holdout_service.py::solve_service_day` · `src/um_charging/m11_external_study.py::register`

## Fixed service and procurement

First check every registered duty F for the given build in each week. Empty weeks are feasible directly. One infeasible week excludes the build. For builds serving the full sizing period, minimise weekly day-ahead spending. Prices π are in EUR/MWh for the actual Berlin delivery hour; energy is in kWh.

$$
x_i=1\ (i\in F_w),\quad \min 0\ \text{(service)},\qquad H_{gw}=\min\sum_{v,s,a}\pi_a e_{vsa}/1000.\tag{8}
$$

`src/um_charging/m11_external_study.py::matrix` · `src/um_charging/m10_final_evidence.py::_shape` · `src/um_charging/m10_inputs.py::_prices` · `src/um_charging/m11_external_study.py::select`

## Two-band network tariff

Annualise each site's k sampled weeks and divide by its period peak for full-load hours. Set hours to zero for an unused meter. The official tariff applies the high band at the boundary. Rate pairs are EUR/kW-year and EUR/kWh.

$$
Q_s=(52/k)\sum_{w,v,a}e_{vsa},\quad h_s=Q_s/P_s,\quad(d_s,t_s)=\begin{cases}(22.79,0.0876)&h_s<2500\\(208.38,0.0133)&h_s\ge2500.\end{cases}\tag{9}
$$

`src/um_charging/m10_costs.py::_parameters` · `src/um_charging/cabinet_tariff.py::select_band` · `src/um_charging/cabinet_tariff.py::settle`

## Annualised investment

Sum equipment annuities by installed unit. Capitalise installation share sᵢ and charge maintenance share sₘ annually; r is the discount rate and n the lifetime. The 50 kW unit uses the benchmark. β is the annualised unit connection charge. New connections pay for rated capacity and existing ones pay for incremental capacity. The registration baseline uses its separately specified connections.

$$
a=r/[1-(1+r)^{-n}],\quad K_b=I_b[(1+s_I)a+s_M],\quad K_{\rm conn}=\beta\sum_s R_s\ \text{or}\ \beta\sum_s(R_s-C_s^{\rm old})_+.\tag{10}
$$

`src/um_charging/site_sizing.py::_load_costs` · `src/um_charging/site_sizing.py::annual_capital_costs` · `src/um_charging/m10_final_bills.py::capital`

## Price conversion and annual bill

Convert purchases H by delivery year y and network fees by tariff year, using equipment and connection annuities in the same price year. For a crossing week use the daily schedule for the upper bound and the smaller conversion factor with a negative-price correction for the lower bound. Serve registered duties and minimise weekly procurement before settling demand charges on that schedule and comparing annual bills.

$$
I_{2021}=103.1,\ I_{2022}=110.2,\ I_{2024}=119.3,\ I_{2025}=121.9,\quad J_g=\sum_bK_b+K_{\rm conn}+\frac{52}{k}\sum_{w,y}H_{gwy}\frac{I_{2025}}{I_y}+\frac{I_{2025}}{I_{2024}}\sum_s(d_sP_s+t_sQ_s).\tag{11}
$$

`src/um_charging/m11_external_study.py::bill` · `src/um_charging/m11_external_study.py::purchase`

## Facility choice and certificates

Index facility choice by b; the implementation enumerates the menu. Compare new and existing bills separately and retain every build whose lower bound reaches the smallest upper bound. A time-limited weekly purchase needs a replayable schedule and a sufficiently narrow interval. A schedule establishes fixed-service feasibility and a native infeasibility status establishes failure. Otherwise retain an undetermined result. Replay checks inputs, native status and bounds, trips, reservations and meters without optimisation. The endpoint holds if all minimum members serve, fails if all fail, and is undetermined on disagreement or insufficient evidence.

$$
\sum_g b_g=1,\quad b_g\in\{0,1\},\quad G_{\min}=\{g:L_g\le\min_jU_j+10^{-8}\},\qquad U_w-L_w\le0.10\ {\rm EUR}.\tag{12}
$$

`src/um_charging/m11_external_study.py::rank` · `src/um_charging/m11_external_study.py::verdict` · `src/um_charging/m10_evidence.py::_admitted_result` · `src/um_charging/m11_external_evidence.py::replay`

## Scope

The study covers a single carrier. Trip energy comes from upstream simulation. Site assignments and upper bounds on dwell time are inferred from the records. Battery capacity of 300 kWh, charging efficiency of 0.9, a warehouse release delay of 45 minutes, segment endpoints of 150 kWh, a trip reserve of 30 kWh and existing site connections of 100/75 kW are scenario assumptions. The model omits bidirectional charging and stationary storage. The full-information model takes trips and stops as given and omits en-route charging, state-dependent charging curves, battery ageing and queueing delays. Non-anticipative operations were compared separately only for trucks 1–5. The post-opening top-up requirements are reported separately.

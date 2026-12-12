# 跨承运人封存检验

有信息且明确的完整组 0 个，其中 0 个未守住。可判承运人 0 家，其中 0 家达到至少一半的阈值。

中文句子采用预登记用语。

## 逐家结果

| 承运人 | 车辆 | 完整组 | 末组名次 | 过门槛 | 未定 | 按构造守住 | 不可评 | 明确有信息 | 未守住 | 已接触 | 至少半数未守住 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 5 | 1 | — | 0 | 0 | 0 | 1 | 0 | 0 | 否 | 无法判定 |
| 3 | 12 | 2 | 11-12 | 2 | 0 | 0 | 0 | 2 | 0 | 是 | 否 |
| 4 | 18 | 3 | 16-18 | 0 | 0 | 0 | 3 | 0 | 0 | 否 | 无法判定 |
| 5 | 13 | 2 | 11-13 | 0 | 0 | 0 | 2 | 0 | 0 | 否 | 无法判定 |
| 6 | 84 | 16 | 81-84 | 0 | 0 | 0 | 16 | 0 | 0 | 否 | 无法判定 |

末栏只对未接触承运人有判定意义。已接触承运人的“否”不计入任何标题计数，也不表示现象在该承运人上未出现或办法得到验证。数据文件中该栏的字段名为 `reproduced`，`null` 表示无法判定。

有信息可判的完整组少于三个，外部检验证据有限。

承运人 6 不可评（日历不同，无冻结电价）。

已接触承运人的结果单列，不进入两种主分母。

预登记正文、执行计划、附录和时间戳证明见[预登记文件](preregistration/cross_carrier/README.md)，机器可读结果见 [cross_carrier_test.json](cross_carrier_test.json)。

## 问题与观察单位

这项预登记检验只开封一次。公开德国货运行程中，纳入承运人 1 以外的全部承运人。各家按车号升序、每 5 辆分组，问前 12 周新建年费最低的设施能否完成随后 7 周的全部登记任务。先判完整子车队，再按组和按家计数。末组仅作次要描述，定容与途中补电是次要终点。

柏林本地日历从 2021-09-27 开始，2021-12-20 转入检验期，至 2022-02-06 结束。逐组分母只含未接触者中明确且有信息的完整组，逐家分母只含有这类组的承运人。某家至少半数此类组未守住即达到阈值，含恰好一半。

## 冻结、授权与封存时间

| 事件 | 时间（UTC） |
|---|---|
| 清单提交公共日历 | 2026-11-30T13:37:27+00:00 |
| 清单及待定证明入库 | 2026-11-30T13:37:36+00:00 |
| 比特币区块 978206 | 2026-11-30T15:26:16+00:00 |
| 比特币区块 978207 | 2026-11-30T15:30:33+00:00 |
| 开封授权 | 2026-11-30T17:28:42+00:00 |
| 正式运行开始 | 2026-11-30T23:07:24.442378+00:00 |
| 主终点共同封存 | 2026-11-30T23:14:14+00:00 |
| 汇总封存，正式运行完成 | 2026-11-30T23:27:59+00:00 |

## 既有接触与车辆总数

冻结前唯一查阅的说明为 TUMFTM/flex-depot · `0f498fe5ed67a58ca2cfb574b641d944d3ca6a32` · `data/example/flexibility/source/README.md`，第 24 行写明 `fleet_test_id = 3`（12 辆）。该文件 SHA-256 为 `cdf143d2af28bd20c42d3f56f5d6b1508b08dfd99220225e86c9991e5de6876e`，对象标识为 `99fb266dbc6ac0aea53fae0f167f9ff4ceb00a67`。

各家计数全部封存后只按车辆数匹配一次。唯一匹配的是承运人 3。另项研究的车辆数和最多同时在场数均未用于匹配。车辆数相符不足以确定两种编号采用相同划分。

5 家外部承运人合计 132 辆。封存的一致性检查含承运人 1 的 18 辆，总和 150，与公开汇总 150 一致。实际外部承运人家数与预期相符，两种计数的去重口径见披露。

## 逐组门槛

按全家默认日历、选型期完整车日、检验期完整车日、两类站点、选型期登记、检验期登记的顺序，列首个未通过的门槛。日历不同者只列阶段一的计数和整家判定。

| 承运人 | 名次 | 选型完整车日 | 检验完整车日 | 两类站点齐备 | 首个原因 | 判定 |
|---|---|---|---|---|---|---|
| 2 | 1-5 | 28 | 5 | 是 | 选型期完整车日 | 不可评 |
| 3 | 1-5 | 115 | 49 | 是 | — | 守住 |
| 3 | 6-10 | 135 | 36 | 是 | — | 守住 |
| 3 | 11-12 | 19 | 2 | 是 | 选型期完整车日 | 不可评 |
| 4 | 1-5 | 25 | 14 | 是 | 选型期完整车日 | 不可评 |
| 4 | 6-10 | 23 | 14 | 是 | 选型期完整车日 | 不可评 |
| 4 | 11-15 | 46 | 21 | 是 | 选型期完整车日 | 不可评 |
| 4 | 16-18 | 12 | 6 | 是 | 选型期完整车日 | 不可评 |
| 5 | 1-5 | 4 | 24 | 是 | 选型期完整车日 | 不可评 |
| 5 | 6-10 | 0 | 41 | 是 | 选型期完整车日 | 不可评 |
| 5 | 11-13 | 1 | 13 | 是 | 选型期完整车日 | 不可评 |
| 6 | 1-5 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 6-10 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 11-15 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 16-20 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 21-25 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 26-30 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 31-35 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 36-40 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 41-45 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 46-50 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 51-55 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 56-60 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 61-65 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 66-70 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 71-75 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 76-80 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |
| 6 | 81-84 | 0 | 0 | 否 | 全家默认日历无完整车日 | 不可评 |

## 承运人 3（已接触，不计入主分母）

下表列出登记车日、选型期可行设施、新建年费最低集合和检验判定。名次为两期都可行的最低设施在选型期的名次区间。

| 名次 | 选型登记 | 检验登记 | 选型可行设施 | 最低集合成员 | 新建 €/年 | 检验 | 两期可行最低设施 | 名次区间 |
|---|---|---|---|---|---|---|---|---|
| 1-5 | 56 | 21 | 9 | p1-50-w30 | [17523.708, 17523.791] | 守住 | p1-50-w30 | [1, 1] |
| 6-10 | 133 | 33 | 15 | p1-50-w0 | [18434.363, 18434.571] | 守住 | p1-50-w0 | [1, 1] |

港区、仓库两栏分别列未截断要求 → 采用要求（kW）及是否超菜单；>50 表示超出上限，未获得更高额定功率的确值。事件和电量为检验期上下界。

| 名次 | 办法 | 港区 | 仓库 | 所选设施 | 固定服务 | 按构造标注 | 事件数 | 电池侧 kWh |
|---|---|---|---|---|---|---|---|---|
| 1-5 | 最便宜法 | — | — | p1-50-w30 | 守住 | — | [0.0, 0.0] | [0.0, 0.0] |
| 1-5 | E1 | 49.150 → 49.150 (否) | 45.000 → 45.000 (否) | p1-50-w50 | 守住 | 按构造，无信息 | [0.0, 0.0] | [0.0, 0.0] |
| 1-5 | E2 | 115.697 → 50.000 (是) | 2061.626 → 50.000 (是) | p1-50-w50 | 守住 | 按构造，无信息 | [0.0, 0.0] | [0.0, 0.0] |
| 1-5 | E3 | >50 → 50.000 (是) | >50 → 50.000 (是) | p1-50-w50 | 守住 | 按构造，无信息 | [0.0, 0.0] | [0.0, 0.0] |
| 6-10 | 最便宜法 | — | — | p1-50-w0 | 守住 | — | [0.0, 0.0] | [0.0, 0.0] |
| 6-10 | E1 | 43.110 → 43.110 (否) | 0.000 → 0.000 (否) | p1-50-w0 | 守住 | — | [0.0, 0.0] | [0.0, 0.0] |
| 6-10 | E2 | 131.602 → 50.000 (是) | 0.000 → 0.000 (否) | p1-50-w0 | 守住 | — | [0.0, 0.0] | [0.0, 0.0] |
| 6-10 | E3 | >50 → 50.000 (是) | >50 → 50.000 (是) | p1-50-w50 | 守住 | 按构造，无信息 | [0.0, 0.0] | [0.0, 0.0] |

### 各价格情景相对最便宜法的年费差额

每格为 €/年差额区间和预登记分类（低于、相同、高于、未定）。原精度端点及其余次要分析见[结果数据](cross_carrier_test.json)。

| 名次 | 电价 €/kWh | 事件费 €/次 | E1 | E2 | E3 |
|---|---|---|---|---|---|
| 1-5 | 0.40 | 50 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 |
| 1-5 | 0.40 | 150 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 |
| 1-5 | 0.40 | 300 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 |
| 1-5 | 0.60 | 50 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 |
| 1-5 | 0.60 | 150 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 |
| 1-5 | 0.60 | 300 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 |
| 1-5 | 0.72 | 50 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 |
| 1-5 | 0.72 | 150 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 |
| 1-5 | 0.72 | 300 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 | [3363.911, 3364.041] 高于 |
| 6-10 | 0.40 | 50 | [0.000, 0.000] 相同 | [0.000, 0.000] 相同 | [5381.933, 5382.422] 高于 |
| 6-10 | 0.40 | 150 | [0.000, 0.000] 相同 | [0.000, 0.000] 相同 | [5381.933, 5382.422] 高于 |
| 6-10 | 0.40 | 300 | [0.000, 0.000] 相同 | [0.000, 0.000] 相同 | [5381.933, 5382.422] 高于 |
| 6-10 | 0.60 | 50 | [0.000, 0.000] 相同 | [0.000, 0.000] 相同 | [5381.933, 5382.422] 高于 |
| 6-10 | 0.60 | 150 | [0.000, 0.000] 相同 | [0.000, 0.000] 相同 | [5381.933, 5382.422] 高于 |
| 6-10 | 0.60 | 300 | [0.000, 0.000] 相同 | [0.000, 0.000] 相同 | [5381.933, 5382.422] 高于 |
| 6-10 | 0.72 | 50 | [0.000, 0.000] 相同 | [0.000, 0.000] 相同 | [5381.933, 5382.422] 高于 |
| 6-10 | 0.72 | 150 | [0.000, 0.000] 相同 | [0.000, 0.000] 相同 | [5381.933, 5382.422] 高于 |
| 6-10 | 0.72 | 300 | [0.000, 0.000] 相同 | [0.000, 0.000] 相同 | [5381.933, 5382.422] 高于 |

## 办法比较

主分母中没有可比较的组。按构造覆盖基准者在汇总中单列。因整家日历不同而只有阶段一计数的末组没有进入办法比较。

E1 为主要定容办法，E2 为第二办法，E3 和最便宜法作对照。各项按预设价格和事件费给区间。整周全信息的最小补电次数为实际运营下界，电量下界以相同最少事件数为条件。

主分母，E1，p=0.40，f=50：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 0，补电不可行 0。

主分母，E1，p=0.40，f=150：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 0，补电不可行 0。

主分母，E1，p=0.40，f=300：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 0，补电不可行 0。

主分母，E2，p=0.40，f=50：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 0，补电不可行 0。

主分母中，E2 有 0 个组的守住按构造，无信息。要求超出菜单 0 组。

主分母，E2，p=0.40，f=150：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 0，补电不可行 0。

主分母，E2，p=0.40，f=300：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 0，补电不可行 0。

主分母，E3，p=0.40，f=50：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 0，补电不可行 0。

主分母，E3，p=0.40，f=150：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 0，补电不可行 0。

主分母，E3，p=0.40，f=300：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 0，补电不可行 0。

已接触完整组，E1，p=0.40，f=50：低于 0，相同 1，高于 0，未定 0；选出覆盖基准的设施 1，补电不可行 0。

已接触完整组，E1，p=0.40，f=150：低于 0，相同 1，高于 0，未定 0；选出覆盖基准的设施 1，补电不可行 0。

已接触完整组，E1，p=0.40，f=300：低于 0，相同 1，高于 0，未定 0；选出覆盖基准的设施 1，补电不可行 0。

已接触完整组，E2，p=0.40，f=50：低于 0，相同 1，高于 0，未定 0；选出覆盖基准的设施 1，补电不可行 0。

已接触完整组中，E2 有 1 个组的守住按构造，无信息。要求超出菜单 2 组。

已接触完整组，E2，p=0.40，f=150：低于 0，相同 1，高于 0，未定 0；选出覆盖基准的设施 1，补电不可行 0。

已接触完整组，E2，p=0.40，f=300：低于 0，相同 1，高于 0，未定 0；选出覆盖基准的设施 1，补电不可行 0。

已接触完整组，E3，p=0.40，f=50：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 2，补电不可行 0。

已接触完整组，E3，p=0.40，f=150：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 2，补电不可行 0。

已接触完整组，E3，p=0.40，f=300：低于 0，相同 0，高于 0，未定 0；选出覆盖基准的设施 2，补电不可行 0。

末组，E1，p=0.40，f=50：低于 0，相同 0，高于 0，未定 3；选出覆盖基准的设施 0，补电不可行 0。

末组，E1，p=0.40，f=150：低于 0，相同 0，高于 0，未定 3；选出覆盖基准的设施 0，补电不可行 0。

末组，E1，p=0.40，f=300：低于 0，相同 0，高于 0，未定 3；选出覆盖基准的设施 0，补电不可行 0。

末组，E2，p=0.40，f=50：低于 0，相同 0，高于 0，未定 3；选出覆盖基准的设施 0，补电不可行 0。

末组中，E2 有 0 个组的守住按构造，无信息。要求超出菜单 0 组。

末组，E2，p=0.40，f=150：低于 0，相同 0，高于 0，未定 3；选出覆盖基准的设施 0，补电不可行 0。

末组，E2，p=0.40，f=300：低于 0，相同 0，高于 0，未定 3；选出覆盖基准的设施 0，补电不可行 0。

末组，E3，p=0.40，f=50：低于 0，相同 0，高于 0，未定 3；选出覆盖基准的设施 0，补电不可行 0。

末组，E3，p=0.40，f=150：低于 0，相同 0，高于 0，未定 3；选出覆盖基准的设施 0，补电不可行 0。

末组，E3，p=0.40，f=300：低于 0，相同 0，高于 0，未定 3；选出覆盖基准的设施 0，补电不可行 0。

## 运行记录

启动时可用物理内存 988545024 字节，冻结的子进程峰值 203288576 字节。取可用内存除以 2 倍峰值的下取整，限制在 1 至 8，得到并发数 2。

共 3446 个启动请求，3446 份证书，中断 0，程序错误 0。正式运行 1 轮完成。

## 信息披露

全文件 42,701 趟，其中 27,054 趟有原始模拟能耗，涉及跨承运人按车号去重的 150 辆；15,647 趟缺能耗。承运人 1 有 18 辆、6,888 趟。

相关项目接触过六队汇总，已知一队 84 辆，单车记录最长不超过 30 周。

公开车队 3 曾用于 23 周算例，周均约 7,083 与 7,470 kWh、同时在场最多 11 辆、1,814 段中 18 段需途中补电。已接触两周不可行的原因以及 11/12 周划分。

项目能耗说明公开全体车辆汇总，上游论文有分车队结果，所有承运人共用同一源文件，已有汇总可见于状态记录。此前同源说明没有确定车队 3 的对应身份。

承运人 1 全部结果在定容办法开发前已经公开。开发表现不计作本次检验。

源文件按承运人对所有行的车号去重，包括缺能耗的行。同一车号可见于不同承运人。公开汇总按有原始模拟能耗的行跨承运人去重。纳入实际出现的全部承运人，格式错误导致计数缺失时，总和及一致性应记未知。

原能耗说明按独立行程标识计数。采用原始模拟字段 `energy_consumption_kwh` 及 `duration_h`、`distance_km`。即使上游清洗字段有值，原始能耗缺失的行仍剔除。纳入行的距离、时长均为正，保留带符号净耗电，含八趟非正值。共 1,604,920 km、31,355.56 小时。缺失能耗可改变样本构成。

同一作者的另一项进行中研究接触过公开车队 1 至 6 的车辆数、可用周数和周电量量级。项目的同源说明见 `docs/literature/20261118/DIAGNOSIS.md` 第 22 行与 `studies/fleet-service/DATA.md` 第 9 行。冻结至开封期间，车队 3 的新结果未用于修订设计。

E1、E2、E3 均形成于承运人 1 结果公开之后。开发彩排只放行该家记录，核对名册、19 周计数、跨期凭据与两期索引对应的物理记录，另用既有归档独立回放全流程。

每期最后一个停靠窗口使用期后紧邻发车作证，有效窗口截在当天午夜。紧邻发车只证明午夜前未再出发且此后仍有记录。用期末边界替换该发车须保持期内有效窗口相同。另设丢弃跨期窗口的严格隔离对照。

68/28 个完整车日和 50/20 个登记车日约为承运人 1 原队列已知规模的一半，对其余承运人没有另行校准。登记集合由额定 50/50 kW 双站基准定义，未加裕度。

承运人 1 三个可评子车队均未守住，失败均在 2022 年 1 月。事后规格检验的 24 个组合有 20 个未守住。默认检验期也跨年，更换承运人与季节的影响无法分开。

承运人 1 的 E1 两组选到与最便宜法相同的设施，另一组为 40/30 kW，三组均未守住。E2 在三组均超菜单，均选登记基准同额定的 50/50 kW，按构造守住。按组序，仓库最短正窗口为 0.014110、0.076376、0.176864 小时，未截断要求为 9,752.83、1,144.53、1,054.29 kW。E3 两组超菜单。三条办法沿用原定义。

基地到达映射为港区，工业区到达映射为仓库。各家工业区停靠共用一个模型仓库接口及接入点。两站设备年费、接入年费及网费参数沿用承运人 1。两个地点标签不能识别实际场站。

选型前已显示两期逐周完整车日、两期索引行程数，以及跨期凭据中各车检验期首趟发车时刻（有记录时）。站点门槛使用检验期已映射停靠，只保存默认 19 周的逐周计数。

行程源为 `TUMFTM/truck_fleet_electrification`，提交 `2763d5aa04365958b54ec014c8b4cf47ea1a75fd`，文件 `output/csvs/tracks_with_energy.csv`，SHA-256 为 `d92ab77cafe21c1aad3e9be8de1e26b453846a677f91b07ee0ac5f652ec8c50e`。

## 表述边界与未做分析

零可判组不能说明现象不存在。比例只描述纳入的组和承运人，不是概率或可靠性估计。未定项不归入守住或未守住。E1 与最便宜法同选不足以证明有效或无害。0.40 €/kWh 是情景电价。结果不支持承运人优劣比较、显著性推断、普遍机制、设施或补电建议，也不外推至纳入范围以外。

未用阶段一计数另选日历窗口，未放宽门槛，未补充电价。这些变更只能另行标明为事后探索。

---

# Sealed cross-carrier test

There were 0 informative full groups with a definite outcome, of which 0 failed to maintain service. There were 0 assessable carriers, of which 0 reached the at-least-half threshold.

The Chinese sentences are the registered wording.

## Carrier counts

| Carrier | Vehicles | Full groups | Partial ranks | Passed gates | Undetermined | Held by construction | Unevaluable | Informative and definite | Failed | Prior exposure | At least half failed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 | 5 | 1 | — | 0 | 0 | 0 | 1 | 0 | 0 | no | indeterminate |
| 3 | 12 | 2 | 11-12 | 2 | 0 | 0 | 0 | 2 | 0 | yes | no |
| 4 | 18 | 3 | 16-18 | 0 | 0 | 0 | 3 | 0 | 0 | no | indeterminate |
| 5 | 13 | 2 | 11-13 | 0 | 0 | 0 | 2 | 0 | 0 | no | indeterminate |
| 6 | 84 | 16 | 81-84 | 0 | 0 | 0 | 16 | 0 | 0 | no | indeterminate |

The last column is meaningful only for unexposed carriers. The "no" for the previously exposed carrier enters no headline count, and it does not show that the pattern was absent for that carrier or that any rule was validated. The data file names this column `reproduced`; `null` means indeterminate.

Fewer than three full groups had an informative, definite outcome. External test evidence is limited.

Carrier 6 was unevaluable (different calendar, no frozen tariff).

Results for the previously exposed carrier are reported separately and excluded from both primary denominators.

The registered protocol, execution plan, appendix and timestamp proof are in the [preregistration files](preregistration/cross_carrier/README.md). Machine-readable results are in [cross_carrier_test.json](cross_carrier_test.json).

## Question and units of observation

This preregistered test was opened once. All carriers except carrier 1 in the public German freight records were included. Within each carrier, vehicles were sorted by numeric ID into groups of 5. Could the lowest annual-cost new-build design in the first 12 weeks serve every registered task in the next 7 weeks? Each full subfleet was assessed before counting by group and by carrier. Partial groups were descriptive. Sizing and en-route charging were secondary endpoints.

The Berlin calendar started on 2021-09-27, switched to evaluation on 2021-12-20 and ended on 2022-02-06. The group denominator includes only informative, definite full groups of unexposed carriers. The carrier denominator includes carriers with such groups. A carrier reaches the threshold when at least half of these groups fail, including exactly half.

## Freeze, authorization and sealing times

| Event | Time (UTC) |
|---|---|
| Manifest submitted to public calendars | 2026-11-30T13:37:27+00:00 |
| Manifest and pending proof committed | 2026-11-30T13:37:36+00:00 |
| Bitcoin block 978206 | 2026-11-30T15:26:16+00:00 |
| Bitcoin block 978207 | 2026-11-30T15:30:33+00:00 |
| Opening authorized | 2026-11-30T17:28:42+00:00 |
| Formal run started | 2026-11-30T23:07:24.442378+00:00 |
| Primary endpoints sealed together | 2026-11-30T23:14:14+00:00 |
| Summary sealed, formal run complete | 2026-11-30T23:27:59+00:00 |

## Prior exposure and vehicle counts

The only source consulted for the frozen size was TUMFTM/flex-depot · `0f498fe5ed67a58ca2cfb574b641d944d3ca6a32` · `data/example/flexibility/source/README.md`. Line 24 identifies `fleet_test_id = 3` (12 vehicles). Its SHA-256 is `cdf143d2af28bd20c42d3f56f5d6b1508b08dfd99220225e86c9991e5de6876e` and its object ID is `99fb266dbc6ac0aea53fae0f167f9ff4ceb00a67`.

After all carrier counts were sealed, one match was made using vehicle count alone. Only carrier 3 matched. Counts from the related study and peak simultaneous presence were excluded from matching. Equal fleet size does not establish that the identifiers define identical partitions.

The 5 external carriers totalled 132 vehicles. The sealed consistency check included carrier 1 with 18 vehicles, giving 150, in agreement with the public total of 150. The observed and expected external carrier counts agreed. The deduplication conventions are disclosed below.

## Gates by subfleet

The first failed gate is shown in registered order: carrier-wide calendar, complete selection days, complete evaluation days, both sites, selection registration, evaluation registration. For a different calendar only the initial counts and the carrier-wide decision are reported.

| Carrier | Ranks | Complete selection days | Complete evaluation days | Both sites | First exclusion | Outcome |
|---|---|---|---|---|---|---|
| 2 | 1-5 | 28 | 5 | yes | Complete selection days | unevaluable |
| 3 | 1-5 | 115 | 49 | yes | — | maintained service |
| 3 | 6-10 | 135 | 36 | yes | — | maintained service |
| 3 | 11-12 | 19 | 2 | yes | Complete selection days | unevaluable |
| 4 | 1-5 | 25 | 14 | yes | Complete selection days | unevaluable |
| 4 | 6-10 | 23 | 14 | yes | Complete selection days | unevaluable |
| 4 | 11-15 | 46 | 21 | yes | Complete selection days | unevaluable |
| 4 | 16-18 | 12 | 6 | yes | Complete selection days | unevaluable |
| 5 | 1-5 | 4 | 24 | yes | Complete selection days | unevaluable |
| 5 | 6-10 | 0 | 41 | yes | Complete selection days | unevaluable |
| 5 | 11-13 | 1 | 13 | yes | Complete selection days | unevaluable |
| 6 | 1-5 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 6-10 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 11-15 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 16-20 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 21-25 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 26-30 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 31-35 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 36-40 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 41-45 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 46-50 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 51-55 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 56-60 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 61-65 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 66-70 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 71-75 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 76-80 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |
| 6 | 81-84 | 0 | 0 | no | No complete day on carrier calendar | unevaluable |

## Carrier 3 (previously exposed, excluded from primary denominators)

The table gives registered vehicle-days, feasible selection designs, the lowest new-build annual-cost set and the evaluation outcome. Rank is the selection-period rank interval for the cheapest design feasible in both periods.

| Ranks | Selection days | Evaluation days | Feasible designs | Minimum-set member | New build €/year | Evaluation | Cheapest feasible in both | Rank interval |
|---|---|---|---|---|---|---|---|---|
| 1-5 | 56 | 21 | 9 | p1-50-w30 | [17523.708, 17523.791] | maintained service | p1-50-w30 | [1, 1] |
| 6-10 | 133 | 33 | 15 | p1-50-w0 | [18434.363, 18434.571] | maintained service | p1-50-w0 | [1, 1] |

Port and warehouse columns show uncapped → applied requirements (kW) and whether the menu was exceeded. >50 means the exact higher rating was undetermined. Events and energy are evaluation-period bounds.

| Ranks | Method | Port | Warehouse | Selected design | Fixed service | Construction annotation | Events | Battery kWh |
|---|---|---|---|---|---|---|---|---|
| 1-5 | Cheapest | — | — | p1-50-w30 | maintained service | — | [0.0, 0.0] | [0.0, 0.0] |
| 1-5 | E1 | 49.150 → 49.150 (no) | 45.000 → 45.000 (no) | p1-50-w50 | maintained service | by construction, uninformative | [0.0, 0.0] | [0.0, 0.0] |
| 1-5 | E2 | 115.697 → 50.000 (yes) | 2061.626 → 50.000 (yes) | p1-50-w50 | maintained service | by construction, uninformative | [0.0, 0.0] | [0.0, 0.0] |
| 1-5 | E3 | >50 → 50.000 (yes) | >50 → 50.000 (yes) | p1-50-w50 | maintained service | by construction, uninformative | [0.0, 0.0] | [0.0, 0.0] |
| 6-10 | Cheapest | — | — | p1-50-w0 | maintained service | — | [0.0, 0.0] | [0.0, 0.0] |
| 6-10 | E1 | 43.110 → 43.110 (no) | 0.000 → 0.000 (no) | p1-50-w0 | maintained service | — | [0.0, 0.0] | [0.0, 0.0] |
| 6-10 | E2 | 131.602 → 50.000 (yes) | 0.000 → 0.000 (no) | p1-50-w0 | maintained service | — | [0.0, 0.0] | [0.0, 0.0] |
| 6-10 | E3 | >50 → 50.000 (yes) | >50 → 50.000 (yes) | p1-50-w50 | maintained service | by construction, uninformative | [0.0, 0.0] | [0.0, 0.0] |

### Annual cost differences from the cheapest design

Each cell gives the difference interval in €/year and its registered category (lower, same, higher or undetermined). Full-precision bounds and the remaining secondary analyses are in the [result data](cross_carrier_test.json).

| Ranks | Energy €/kWh | Fee €/event | E1 | E2 | E3 |
|---|---|---|---|---|---|
| 1-5 | 0.40 | 50 | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher |
| 1-5 | 0.40 | 150 | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher |
| 1-5 | 0.40 | 300 | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher |
| 1-5 | 0.60 | 50 | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher |
| 1-5 | 0.60 | 150 | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher |
| 1-5 | 0.60 | 300 | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher |
| 1-5 | 0.72 | 50 | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher |
| 1-5 | 0.72 | 150 | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher |
| 1-5 | 0.72 | 300 | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher | [3363.911, 3364.041] higher |
| 6-10 | 0.40 | 50 | [0.000, 0.000] same | [0.000, 0.000] same | [5381.933, 5382.422] higher |
| 6-10 | 0.40 | 150 | [0.000, 0.000] same | [0.000, 0.000] same | [5381.933, 5382.422] higher |
| 6-10 | 0.40 | 300 | [0.000, 0.000] same | [0.000, 0.000] same | [5381.933, 5382.422] higher |
| 6-10 | 0.60 | 50 | [0.000, 0.000] same | [0.000, 0.000] same | [5381.933, 5382.422] higher |
| 6-10 | 0.60 | 150 | [0.000, 0.000] same | [0.000, 0.000] same | [5381.933, 5382.422] higher |
| 6-10 | 0.60 | 300 | [0.000, 0.000] same | [0.000, 0.000] same | [5381.933, 5382.422] higher |
| 6-10 | 0.72 | 50 | [0.000, 0.000] same | [0.000, 0.000] same | [5381.933, 5382.422] higher |
| 6-10 | 0.72 | 150 | [0.000, 0.000] same | [0.000, 0.000] same | [5381.933, 5382.422] higher |
| 6-10 | 0.72 | 300 | [0.000, 0.000] same | [0.000, 0.000] same | [5381.933, 5382.422] higher |

## Method comparisons

There were no comparable groups in the primary denominator. Designs covering the reference by construction are counted separately. The partial group with only initial counts under a different carrier calendar did not enter method comparisons.

E1 was the primary sizing method, E2 the second method, and E3 and the cheapest design were comparators. Intervals use the preset prices and event fees. The whole-week full-information minimum event count is a lower bound for operations. The energy lower bound is conditional on the same minimum event count.

Primary denominator, E1, p=0.40, f=50: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 0, top-up infeasible 0.

Primary denominator, E1, p=0.40, f=150: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 0, top-up infeasible 0.

Primary denominator, E1, p=0.40, f=300: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 0, top-up infeasible 0.

Primary denominator, E2, p=0.40, f=50: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 0, top-up infeasible 0.

In primary denominator, E2 maintained service by construction in 0 groups, which is uninformative. Requirements exceeded the menu in 0 groups.

Primary denominator, E2, p=0.40, f=150: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 0, top-up infeasible 0.

Primary denominator, E2, p=0.40, f=300: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 0, top-up infeasible 0.

Primary denominator, E3, p=0.40, f=50: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 0, top-up infeasible 0.

Primary denominator, E3, p=0.40, f=150: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 0, top-up infeasible 0.

Primary denominator, E3, p=0.40, f=300: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 0, top-up infeasible 0.

Previously exposed full groups, E1, p=0.40, f=50: lower 0, same 1, higher 0, undetermined 0. Designs covering the reference 1, top-up infeasible 0.

Previously exposed full groups, E1, p=0.40, f=150: lower 0, same 1, higher 0, undetermined 0. Designs covering the reference 1, top-up infeasible 0.

Previously exposed full groups, E1, p=0.40, f=300: lower 0, same 1, higher 0, undetermined 0. Designs covering the reference 1, top-up infeasible 0.

Previously exposed full groups, E2, p=0.40, f=50: lower 0, same 1, higher 0, undetermined 0. Designs covering the reference 1, top-up infeasible 0.

In previously exposed full groups, E2 maintained service by construction in 1 group, which is uninformative. Requirements exceeded the menu in 2 groups.

Previously exposed full groups, E2, p=0.40, f=150: lower 0, same 1, higher 0, undetermined 0. Designs covering the reference 1, top-up infeasible 0.

Previously exposed full groups, E2, p=0.40, f=300: lower 0, same 1, higher 0, undetermined 0. Designs covering the reference 1, top-up infeasible 0.

Previously exposed full groups, E3, p=0.40, f=50: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 2, top-up infeasible 0.

Previously exposed full groups, E3, p=0.40, f=150: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 2, top-up infeasible 0.

Previously exposed full groups, E3, p=0.40, f=300: lower 0, same 0, higher 0, undetermined 0. Designs covering the reference 2, top-up infeasible 0.

Partial groups, E1, p=0.40, f=50: lower 0, same 0, higher 0, undetermined 3. Designs covering the reference 0, top-up infeasible 0.

Partial groups, E1, p=0.40, f=150: lower 0, same 0, higher 0, undetermined 3. Designs covering the reference 0, top-up infeasible 0.

Partial groups, E1, p=0.40, f=300: lower 0, same 0, higher 0, undetermined 3. Designs covering the reference 0, top-up infeasible 0.

Partial groups, E2, p=0.40, f=50: lower 0, same 0, higher 0, undetermined 3. Designs covering the reference 0, top-up infeasible 0.

In partial groups, E2 maintained service by construction in 0 groups, which is uninformative. Requirements exceeded the menu in 0 groups.

Partial groups, E2, p=0.40, f=150: lower 0, same 0, higher 0, undetermined 3. Designs covering the reference 0, top-up infeasible 0.

Partial groups, E2, p=0.40, f=300: lower 0, same 0, higher 0, undetermined 3. Designs covering the reference 0, top-up infeasible 0.

Partial groups, E3, p=0.40, f=50: lower 0, same 0, higher 0, undetermined 3. Designs covering the reference 0, top-up infeasible 0.

Partial groups, E3, p=0.40, f=150: lower 0, same 0, higher 0, undetermined 3. Designs covering the reference 0, top-up infeasible 0.

Partial groups, E3, p=0.40, f=300: lower 0, same 0, higher 0, undetermined 3. Designs covering the reference 0, top-up infeasible 0.

## Run record

Available physical memory at launch was 988545024 bytes and the frozen child-process peak was 203288576 bytes. Available memory divided by 2 times the peak, rounded down and bounded from 1 to 8, gave 2 concurrent workers.

There were 3446 started requests, 3446 certificates, 0 interruptions and 0 program errors. The formal run finished in 1 execution window.

## Disclosure

The file contains 42,701 trips. Of these, 27,054 have original simulated energy for 150 vehicles after deduplicating vehicle IDs across carriers. Energy is missing for 15,647 trips. Carrier 1 has 18 vehicles and 6,888 trips.

A related project had seen six-fleet aggregates, including a fleet of 84 vehicles and a maximum record length of 30 weeks per vehicle.

Public fleet 3 was used in a 23-week study, with weekly means of about 7,083 and 7,470 kWh, at most 11 vehicles present together, and 1,814 segments of which 18 required en-route charging. The reasons for two infeasible weeks and the 11/12-week split were known.

The project energy description reported aggregate vehicle data. The upstream paper included fleet-level results. All carriers share a source file, and prior aggregates appeared in project records. The common-source note did not establish the identity of fleet 3.

All results for carrier 1 were public before development of the sizing methods. Development results are excluded from this test.

Carrier rosters count distinct vehicle IDs across all rows within each carrier, including rows with missing energy. An ID can occur under different carriers. The public total counts distinct IDs across carriers among trips with original simulated energy. All observed external carriers were included. A missing count due to a format error would leave the total and its agreement unknown.

The energy description counts distinct published track IDs and uses the original simulated field `energy_consumption_kwh` with `duration_h` and `distance_km`. Rows missing original energy were excluded even when the cleaned field had a value. Included distances and durations were positive. Signed net energy was retained, including eight nonpositive trips. Coverage was 1,604,920 km and 31,355.56 hours. Missing energy can change sample composition.

Another ongoing study by the same author had seen vehicle counts, available weeks and weekly energy magnitudes for public fleets 1 through 6. The common source was documented in `docs/literature/20261118/DIAGNOSIS.md`, line 22, and `studies/fleet-service/DATA.md`, line 9. New results for fleet 3 did not inform design revisions before opening.

E1, E2 and E3 were defined after the results for carrier 1 were public. Its development rehearsal admitted only that carrier’s records and checked the roster, 19 weekly counts, boundary evidence and the physical records indexed for both periods. An independent replay used the existing sealed archive.

The last stop window in a period uses the next departure after the period as evidence and ends at local midnight. That departure establishes only that no earlier departure occurred before midnight and that a later record exists. Replacing it with the period boundary must preserve every effective window within the period. A strict isolation comparison discards cross-period windows.

The thresholds of 68/28 complete and 50/20 registered vehicle-days are about half the known size of the original cohorts of carrier 1. They received no separate calibration for the other carriers. The rated 50/50 kW two-site reference defined registration without a margin.

For carrier 1, all three evaluable subfleets failed to maintain service in 2022, month 1. The post hoc specification check had 24 combinations, of which 20 failed. The default evaluation period also crosses the year boundary, so carrier and seasonal effects cannot be separated.

For carrier 1, E1 selected the cheapest design in two groups and 40/30 kW in the other. All three failed. E2 exceeded the menu in all three and selected 50/50 kW, matching the reference rating and maintaining service by construction. In group order the shortest positive warehouse windows were 0.014110, 0.076376 and 0.176864 hours, with uncapped requirements of 9,752.83, 1,144.53 and 1,054.29 kW. E3 exceeded the menu in two groups. All three definitions were retained.

Base arrivals map to the port and industrial-area arrivals to the warehouse. Each carrier’s industrial stops share one modelled warehouse interface and connection. Equipment, connection and network charges at both sites use the parameters from carrier 1. These labels cannot identify physical sites.

Before selection, the weekly complete vehicle-days, the indexed trip counts in both periods and each vehicle’s first evaluation departure in the boundary evidence were visible where recorded. The site gate used mapped evaluation stops. Weekly counts were retained only for the default 19 weeks.

The trip source is `TUMFTM/truck_fleet_electrification`, commit `2763d5aa04365958b54ec014c8b4cf47ea1a75fd`, file `output/csvs/tracks_with_energy.csv`, SHA-256 `d92ab77cafe21c1aad3e9be8de1e26b453846a677f91b07ee0ac5f652ec8c50e`.

## Interpretation and analyses not performed

Zero assessable groups cannot establish absence of the phenomenon. Fractions describe the included groups and carriers and do not estimate probability or reliability. Undetermined outcomes remain separate from maintained and failed service. E1 agreeing with the cheapest design does not establish effectiveness or absence of harm. The price of 0.40 €/kWh is a scenario. The findings do not support carrier rankings, significance inference, a universal mechanism, or design or charging recommendations. Inference is limited to the carriers included.

The initial counts were not used to select another calendar window. The gates were not relaxed and no supplemental tariffs were supplied. Any such changes would require separately labelled post hoc exploration.

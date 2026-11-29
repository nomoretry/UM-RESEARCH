"""Fixed descriptive wording for the formal cross-carrier count report."""


DISCLOSURE = (
    "公开统计覆盖六家、150 辆、42,701 趟，承运人 1 为 18 辆、6,888 趟。",
    "相关项目接触过六队汇总，已知一队 84 辆，单车记录最长不超过 30 周。",
    "公开车队 3 曾用于 23 周算例，周均约 7,083 与 7,470 kWh、同时在场最多 11 辆、"
    "1,814 段中 18 段需途中补电。已接触两周不可行的原因以及 11/12 周划分。",
    "项目能耗说明公开全体车辆汇总，上游论文有分车队结果，所有承运人共用同一源文件，"
    "已有汇总可见于状态记录。此前同源说明没有确定车队 3 的对应身份。",
    "承运人 1 全部结果在定容办法开发前已经公开。开发表现不计作本次检验。",
)


def report(summary):
    rows = ["# 跨承运人封存检验"]
    if summary["subtitle"]:
        rows.extend(["",summary["subtitle"]])
    n = summary["primary"]
    rows.extend(["",f"有信息且明确的完整组 {n['groups']} 个，其中 {n['failed']} 个未守住。"
                    f"可判承运人 {n['carriers']} 家，其中 {n['reproduced']} 家达到至少一半的阈值。",
                 "", "| 承运人 | 已接触 | 过门槛 | 未定 | 按构造守住 | 不可评 | 明确有信息 | 未守住 | 至少半数未守住 |",
                 "|---|---|---:|---:|---:|---:|---:|---:|---|"])
    for c,r in summary["by_carrier"].items():
        state = {True:"是",False:"否",None:"无法判定"}[r["reproduced"]]
        rows.append(f"| {c} | {'是' if r['exposed'] else '否'} | {r['gate_pass']} | {r['undetermined']} | "
                    f"{r['constructed']} | {r['unevaluable']} | {r['informative']} | {r['failed']} | {state} |")
    if n["groups"]<3:
        rows.extend(["","有信息可判的完整组少于三个，外部检验证据有限。"])
    if summary["leave_one_out"]:
        rows.extend(["","| 去掉的承运人 | 未守住组 / 有信息组 | 达到阈值的承运人 / 可判承运人 |","|---|---:|---:|"])
        for c,v in summary["leave_one_out"].items():
            rows.append(f"| {c} | {v['failed']} / {v['groups']} | {v['reproduced']} / {v['carriers']} |")
    rows.extend(["","E1 为主要定容办法，E2 为第二办法，E3 和最便宜法作对照。"
                 "各项按预设价格和事件费给区间。整周全信息的最小补电次数为实际运营下界，"
                 "电量下界以相同最少事件数为条件。","",*DISCLOSURE,"",
                 "12 月 10 日前开封并完成审查的结果才用于此次申请。已经预登记但审查未完成时写“已预登记，进行中”。"])
    return "\n".join(rows)


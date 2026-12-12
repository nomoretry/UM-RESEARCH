"""Fixed descriptive wording for the formal cross-carrier count report."""


DISCLOSURE = (
    "全文件 42,701 趟，其中 27,054 趟有原始模拟能耗，涉及跨承运人按车号去重的 150 辆；15,647 趟缺能耗。承运人 1 有 18 辆、6,888 趟。",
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
    rows.extend(["",direction(n)])
    for c in summary.get("source_errors",[]):
        rows.append(f"承运人 {c} 不可评（源记录格式不符）。")
    for c in summary.get("calendar_excluded",[]):
        rows.append(f"承运人 {c} 不可评（日历不同，无冻结电价）。")
    if any(r["exposed"] for r in summary["by_carrier"].values()):
        rows.append("已接触承运人的结果单列，不进入两种主分母。")
    for record in summary.get("methods",[]):
        counts = record["counts"]
        rows.append(f"{record['scope']}，{record['method']}，p={record['price']:.2f}，f={record['event_fee']}："
                    f"低于 {counts['低于']}，相同 {counts['相同']}，高于 {counts['高于']}，未定 {counts['未定']}；"
                    f"选出覆盖基准的设施 {counts['按构造']}，补电不可行 {counts['补电不可行']}。")
        if record["method"]=="E2" and record["price"]==.4 and record["event_fee"]==50:
            rows.append(f"{record['scope']}中，E2 有 {counts['按构造守住']} 个组的守住按构造，无信息。"
                        f"要求超出菜单 {counts['超出菜单']} 组。")
    if summary.get("method_details"):
        rows.extend(["","| 承运人 | 组 | 办法 | 设施 | 判定 | 超菜单站点与原要求 kW | 相对最便宜法年费差额 € |",
                     "|---|---|---|---|---|---|---|"])
        for cell in summary["method_details"]:
            rows.append("| "+" | ".join(str(x) for x in cell)+" |")
    if summary["leave_one_out"]:
        rows.extend(["","| 去掉的承运人 | 未守住组 / 有信息组 | 达到阈值的承运人 / 可判承运人 |","|---|---:|---:|"])
        for c,v in summary["leave_one_out"].items():
            rows.append(f"| {c} | {v['failed']} / {v['groups']} | {v['reproduced']} / {v['carriers']} |")
    rows.extend(["","E1 为主要定容办法，E2 为第二办法，E3 和最便宜法作对照。"
                 "各项按预设价格和事件费给区间。整周全信息的最小补电次数为实际运营下界，"
                 "电量下界以相同最少事件数为条件。","",*DISCLOSURE])
    return "\n".join(rows)

def direction(n):
    if n["groups"]<3:
        return "有信息可判的完整组少于三个，外部检验证据有限。"
    if n["failed"]==n["groups"]:
        return "在该数据和这次日历划分下，全部有信息可判的完整组均未守住。"
    if n["failed"]==0:
        return "在该数据和这次日历划分下，全部有信息可判的完整组均守住。"
    return "在该数据和这次日历划分下，部分有信息可判的完整组守住，部分未守住。"


def method_counts(groups,decision):
    from .m13_endpoints import PRICES,EVENT_FEES
    table = []
    for scope in ("主分母","已接触完整组","末组"):
        for method in ("E1","E2","E3"):
            for price in PRICES:
                for fee in EVENT_FEES:
                    counts = dict.fromkeys(("低于","相同","高于","未定","按构造","按构造守住","补电不可行","超出菜单"),0)
                    for carrier,_,size,primary,result in groups:
                        band = "末组" if size<5 else "已接触完整组" if carrier in decision["exposed"] else "主分母"
                        if scope!=band or scope=="主分母" and primary["verdict"] not in ("守住","未守住"):
                            continue
                        row = result.get("by_method",{}).get(method,{})
                        if any(site.get("exceeds_menu") for site in row.get("choice",{}).get("requirements",{}).values()):
                            counts["超出菜单"]+=1
                        if row.get("constructed"):
                            if row.get("annotation")=="按构造，无信息":
                                counts["按构造守住"]+=1
                            counts["按构造"]+=1
                            continue
                        design = row.get("choice",{}).get("design")
                        if result.get("by_design",{}).get(design,{}).get("status")=="补电不可行":
                            counts["补电不可行"]+=1
                        items = row.get("difference") or []
                        counts[next((x["category"] for x in items if (x["price"],x["event_fee"])==(price,fee)),"未定")]+=1
                    table.append(dict(scope=scope,method=method,price=price,event_fee=fee,counts=counts))
    return table


def method_details(groups):
    rows = []
    for carrier,group,_,_,result in groups:
        for name,row in result.get("by_method",{}).items():
            choice = row.get("choice",{})
            label = choice.get("design")
            state = row.get("status") or row.get("annotation") or row.get("outcome")
            physical = result.get("by_design",{}).get(label,{})
            if physical.get("status") in ("补电不可行","未完成（程序错误）"):
                state = physical["status"]
            outside = []
            for site,req in choice.get("requirements",{}).items():
                if req["exceeds_menu"]:
                    raw = req["raw_kw"]
                    outside.append(f"{site} {raw:.3f} → 50" if raw is not None else f"{site} >50 → 50")
            deltas = []
            for d in row.get("difference") or ():
                interval = ", ".join("缺项" if x is None else f"{x:.3f}" for x in d["annual"])
                deltas.append(f"{d['price']:.2f}/{d['event_fee']} [{interval}]")
            rows.append([carrier,group,name,label or "无",state or "规则无解","，".join(outside) or "—",
                         "，".join(deltas) or "不适用"])
    return rows

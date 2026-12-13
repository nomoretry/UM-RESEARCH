# 论文图表复算 · Reproducing the paper figures and tables

## 运行 · Commands

从公开仓库的 Git 工作树根目录运行，使用 Python 3.12。第一条命令安装绘图依赖。第二条先生成六张表的 CSV 和 TeX，再生成六张图的数据表（`figure_data/` 下 14 个 CSV）以及六张图的 PDF 和 PNG。程序将结果保存在新的临时目录。指定其他输出目录时可追加 `--output <目录>`，目标文件名须尚未使用。

Run from the root of a public Git checkout with Python 3.12. The first command installs the plotting dependencies. The second generates CSV and TeX for six tables, followed by the data tables of the six figures (14 CSV files under `figure_data/`) and PDF and PNG for the six figures. It saves the files in a new temporary directory. To choose another directory, append `--output <directory>` and use a location where the output names are available.

```powershell
python -m pip install -r studies/fleet-service/paper/requirements.txt
python studies/fleet-service/paper/reproduce.py
```

预期摘要为 `Verified 12 table files and 6 figures.`，下一行给出输出目录。每份表和每份图的数据表直接与当前提交的 Git 对象逐字节比较。每幅图核对实际绘出的数据及其位置、坐标轴范围、承载数据的点的大小（图 5）、充电窗口带（图 3）、写在图上的数字，以及 PNG 像素尺寸和 PDF 页面尺寸。期望值由 `figure_checks.py` 直接从公开 JSON 计算，不经 `figure_code/` 里的数据和出图模块；有三处是推算而非原值：图 3 中充满电的拐点按公开的额定功率和效率算出，坐标轴范围和图 1 的时钟轴按所绘数据算出，图 1 的区块高度读自已发布的外部检验报告。图按 190 mm 宽绘制，排列方式确定，无随机抽样；PDF 和 PNG 不记录创建时间和软件名。入库的图用 matplotlib 3.11.2 和 Arial 字体绘制，版面按 Arial 的字宽排定。出图需要 Arial 或字宽相同的字体（Liberation Sans、Arimo、Helvetica）；这几种都没有时，出图给出明确的报错并停止，表格仍可用 `--tables-only` 复算。用替代字体时数据和尺寸核对的是同样的内容，但文件不会与入库的逐字节相同；替代字体下没有实测过。

Expect `Verified 12 table files and 6 figures.` followed by the output directory. Each table file and each figure data table is compared byte for byte with the Git object at the current commit. Each figure is checked for its plotted data and positions, axis ranges, marker sizes that carry data (Figure 5), the charging-window bands (Figure 3), the numbers written on it, PNG dimensions in pixels and PDF page dimensions. `figure_checks.py` computes the expected values from the public JSON, independently of the data and drawing modules in `figure_code/`; three kinds of value are derived rather than read: the full-charge corner points in Figure 3 follow from the published power rating and efficiency, the axis ranges and the clock axis of Figure 1 follow from the plotted data, and the block height in Figure 1 is read from the published external-test report. Figures are drawn 190 mm wide with deterministic placement and no random sampling; PDF and PNG files omit creation times and software names. The committed figures were drawn with matplotlib 3.11.2 and Arial, and their layouts are fitted to Arial's widths. Drawing needs Arial or a face with the same widths (Liberation Sans, Arimo or Helvetica); with none of these installed the figure step stops with a clear message, and the tables can still be reproduced with `--tables-only`. With a substitute face the same data and dimension checks apply, but the files will not be byte-identical to the committed ones; the substitutes have not been tested.

仅复算表格或核对数字出处时，Python 标准库即可处理数据。表格核对还使用 Git 读取入库字节。

The table-only and source-register checks process data with the Python standard library. The table check also uses Git to read the committed bytes.

```powershell
python studies/fleet-service/paper/reproduce.py --tables-only
python studies/fleet-service/paper/check_sources.py
```

两页摘要使用图 2 的两个措辞变体（英文、中文），数据与图 2 相同。追加 `--summary` 可一并生成 `summary_figure2_en` 和 `summary_figure2_zh`；中文版需要系统装有中文字体（宋体、Noto CJK 或思源宋体之一）。

The two-page summaries use two wording variants of Figure 2 (English and Chinese) with the same data. Append `--summary` to draw `summary_figure2_en` and `summary_figure2_zh` as well; the Chinese variant needs an installed Chinese font (SimSun, Noto CJK or Source Han Serif).

```powershell
python studies/fleet-service/paper/reproduce.py --summary
```

## 公开输入 · Public inputs

下表文件均位于 `studies/fleet-service/`。每行列出该项实际用到的数据。

All files below are in `studies/fleet-service/`. Each row lists the data used for that output.

| 文件或图 / Output | 稿中 / In the paper | 内容 / Content | 公开 JSON / Public JSON |
|---|---|---|---|
| `table1_cohorts` | 表 5 / Table 5 | 队列、登记车日与可行设施数 / Cohorts, registered duty-days and feasible builds | `external_designs.json`, `external_test.json` |
| `table2_failures` | 表 5、表 8 / Tables 5 and 8 | 入选设施的账单与失败段 / Selected bills and failed segments | `external_designs.json`, `external_test.json`, `external_segments.json` |
| `table3_rules` | 表 10 / Table 10 | 各规则的设施、溢价与结果 / Rule choices, premiums and outcomes | `external_designs.json` |
| `table4_specifications` | 表 11 / Table 11 | 规格检验 / Specification checks | `spec_check.json` |
| `table5_operations` | 表 12 / Table 12 | 运行策略、限峰与年费 / Operating policies, caps and annual bills | `second_holdout.json` |
| `table6_connector_relaxation` | 表 C.2 / Table C.2 | 接口占用放松对照（事后分析） / Post hoc connector relaxation comparison | `connector_relaxation.json` |
| 图 1 / Figure 1 | 同号 / Same number | 共用日历、各子车队的角色和外部检验的冻结与开封时间 / Shared calendar, sub-fleet roles and the freeze-and-open sequence of the external test | `external_test.json` |
| 图 2 / Figure 2 | 同号 / Same number | 相对所选设施的选型年费与后续服务 / Sizing bill relative to the selected build and subsequent service | `external_designs.json`, `external_test.json` |
| 图 3 / Figure 3 | 同号 / Same number | 四个失败段的可达电量上界 / Reachable energy bounds for the four failed segments | `external_segments.json` |
| 图 4 / Figure 4 | 同号 / Same number | 按两站所需功率分组的服务段数 / Segment counts by required ratings at both sites | `external_designs.json` |
| 图 5 / Figure 5 | 同号 / Same number | 后续设施周失败频率与两条零失败上界（事后分析） / Subsequent build-week failure frequency against two zero-failure bounds (post hoc) | `reliability_check.json` |
| 图 6 / Figure 6 | 同号 / Same number | 所选设施加途中补电的年费用随单次费用的变化（事后分析） / Annual cost of the selected build plus en-route top-ups against the per-event charge (post hoc) | `recourse_requirement.json` |

## 数字出处 · Source register

图 1 的角色和完整车日另取自已入库的 `table1_cohorts`。图 6 的数据表 `figure6_lines.csv` 里，`cheapest_both` 一行是零线的参照（两期都能完成的最便宜设施，差值为 0），图上不为它另画一条线。`sources.csv` 的 `use` 标明图、表或报告。`value` 与 `unit` 合读为带单位的数值。每个区间端点分别入列。表的文字与空格也列入，以便将各部分按 `join` 拼回 CSV 的每个正文单元格。`source` 从仓库根目录起算。JSON 使用精确键路径，`rule` 标明原值、显示精度、计数或单位换算。Markdown 定位由唯一行内短语、数值前文和数值后文组成，`as printed` 保留报告的写法。核对脚本会指出出错的记录行。

Figure 1 also takes the roles and complete-day counts from the committed `table1_cohorts`. In the Figure 6 data table `figure6_lines.csv`, the `cheapest_both` row is the reference of the zero line (the cheapest build serving both periods, difference 0); the figure draws no separate line for it. In `sources.csv`, `use` identifies the figure, table or report. Read `value` and `unit` together. Interval endpoints have separate entries. Table text and empty cells are included so that `join` can reconstruct every body cell of the CSV tables. Paths in `source` are relative to the repository root. JSON entries use exact key paths and a `rule` for direct use, displayed precision, counting or conversion. A Markdown locator gives a unique line anchor and the text immediately before and after the quantity. The `as printed` rule retains the report's wording. A failed check identifies the register row.

## 复核范围 · Verification scope

公开仓库支持全部论文图表、数字出处清单及已发布结果的一致性测试。仓库保留结果 JSON、双语报告、预登记文件和外部时间戳证明。各轮原生求解证书的独立回放和封存检验的逐阶段回放还需要未公开的证书归档。完整测试套件中的归档专用项在缺少相应输入时跳过。图的核对只有 `figure_checks.py` 这一套：复算入口和测试调用的都是它，测试另对每幅图做一次改错数据的反向检验。

The public checkout supports all paper figures and tables, the source register, and consistency tests for the published results. It contains the result JSON files, bilingual reports, preregistration files and external timestamp proofs. Independent replay of native solver certificates and stage-by-stage replay of the sealed tests require the private certificate archives. Archive-specific tests skip when their inputs are unavailable. The figures have a single check, `figure_checks.py`: the reproduction entry point and the tests both call it, and the tests add one altered-data check per figure.

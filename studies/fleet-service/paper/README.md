# 论文图表复算 · Reproducing the paper figures and tables

## 运行 · Commands

从公开仓库的 Git 工作树根目录运行，使用 Python 3.12。第一条命令安装绘图依赖。第二条先生成五张表的 CSV 和 TeX，再生成六张图的 PDF 和 PNG。程序将结果保存在新的临时目录。指定其他输出目录时可追加 `--output <目录>`，目标文件名须尚未使用。

Run from the root of a public Git checkout with Python 3.12. The first command installs the plotting dependencies. The second generates CSV and TeX for five tables, followed by PDF and PNG for six figures. It saves the files in a new temporary directory. To choose another directory, append `--output <directory>` and use a location where the output names are available.

```powershell
python -m pip install -r studies/fleet-service/paper/requirements.txt
python studies/fleet-service/paper/reproduce.py
```

预期摘要为 `Verified 10 table files and 6 figures.`，下一行给出输出目录。每份表直接与当前提交的 Git 对象逐字节比较。每幅图核对实际绘出的数据、PNG 像素尺寸和 PDF 页面尺寸。图使用固定字体和确定性的排列方式，无随机抽样。PDF 不记录创建和修改时间。

Expect `Verified 10 table files and 6 figures.` followed by the output directory. Each table file is compared byte for byte with the Git object at the current commit. Each figure is checked for its plotted data, PNG dimensions in pixels and PDF page dimensions. Figures use a fixed font, deterministic placement and no random sampling. PDFs omit creation and modification times.

仅复算表格或核对数字出处时，Python 标准库即可处理数据。表格核对还使用 Git 读取入库字节。

The table-only and source-register checks process data with the Python standard library. The table check also uses Git to read the committed bytes.

```powershell
python studies/fleet-service/paper/reproduce.py --tables-only
python studies/fleet-service/paper/check_sources.py
```

## 公开输入 · Public inputs

下表文件均位于 `studies/fleet-service/`。每行列出该项实际用到的数据。

All files below are in `studies/fleet-service/`. Each row lists the data used for that output.

| 图表 / Output | 内容 / Content | 公开 JSON / Public JSON |
|---|---|---|
| 表 1 / Table 1 | 队列、登记车日与可行设施数 / Cohorts, registered duty-days and feasible builds | `external_designs.json`, `external_test.json` |
| 表 2 / Table 2 | 入选设施的账单与失败段 / Selected bills and failed segments | `external_designs.json`, `external_test.json`, `external_segments.json` |
| 表 3 / Table 3 | 各规则的设施、溢价与结果 / Rule choices, premiums and outcomes | `external_designs.json` |
| 表 4 / Table 4 | 规格检验 / Specification checks | `spec_check.json` |
| 表 5 / Table 5 | 运行策略、限峰与年费 / Operating policies, caps and annual bills | `second_holdout.json` |
| 图 1 / Figure 1 | 日历、门槛和封存时间 / Calendar, eligibility gate and sealing timeline | `external_test.json` |
| 图 2 / Figure 2 | 选型年费区间中点与后续服务 / Sizing bill midpoints and subsequent service | `external_designs.json`, `external_test.json` |
| 图 3 / Figure 3 | 各期可行设施数 / Feasible designs by period | `external_designs.json`, `external_test.json` |
| 图 4 / Figure 4 | 四个失败段的可达电量上界 / Reachable energy bounds for the four failed segments | `external_segments.json` |
| 图 5 / Figure 5 | 按两站所需功率分组的服务段数 / Segment counts by required ratings at both sites | `external_designs.json` |
| 图 6 / Figure 6 | 各规格的检验结果与入选功率 / Outcomes and selected ratings by specification | `spec_check.json` |

## 数字出处 · Source register

`sources.csv` 的 `use` 标明图、表或报告。`value` 与 `unit` 合读为带单位的数值。每个区间端点分别入列。表的文字与空格也列入，以便将各部分按 `join` 拼回 CSV 的每个正文单元格。`source` 从仓库根目录起算。JSON 使用精确键路径，`rule` 标明原值、显示精度、计数或单位换算。Markdown 定位由唯一行内短语、数值前文和数值后文组成，`as printed` 保留报告的写法。核对脚本会指出出错的记录行。

In `sources.csv`, `use` identifies the figure, table or report. Read `value` and `unit` together. Interval endpoints have separate entries. Table text and empty cells are included so that `join` can reconstruct every body cell of the CSV tables. Paths in `source` are relative to the repository root. JSON entries use exact key paths and a `rule` for direct use, displayed precision, counting or conversion. A Markdown locator gives a unique line anchor and the text immediately before and after the quantity. The `as printed` rule retains the report's wording. A failed check identifies the register row.

## 复核范围 · Verification scope

公开仓库支持全部论文图表、数字出处清单及已发布结果的一致性测试。仓库保留结果 JSON、双语报告、预登记文件和外部时间戳证明。各轮原生求解证书的独立回放和封存检验的逐阶段回放还需要未公开的证书归档。完整测试套件中的归档专用项在缺少相应输入时跳过。

The public checkout supports all paper figures and tables, the source register, and consistency tests for the published results. It contains the result JSON files, bilingual reports, preregistration files and external timestamp proofs. Independent replay of native solver certificates and stage-by-stage replay of the sealed tests require the private certificate archives. Archive-specific tests skip when their inputs are unavailable.

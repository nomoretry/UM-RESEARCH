# 跨承运人检验预登记

正文规定研究对象、门槛、终点、两种分母和报告用语。执行计划规定开封与封存顺序，附录固定数值规则。清单绑定三份冻结文字、执行提交和留存于离线归档的核验材料。相邻的时间戳证明绑定清单的原始字节。区块核验记录保存了开封前查到的区块高度、默克尔根和时间。

准备版本 P 为 `0544817e73e49fc7aa68d7a611bce7a80176c91a`。冻结版本 F 为 `da33bbd8886c17da7e5aa77eab64255059bfe85d`，直接继承 P，唯一改动是将正文的摘要写入 `FROZEN_SHA256`。三份文字先定稿，随后清单于 2026-11-30T13:37:27+00:00 提交公共日历。比特币区块 978206 与 978207 的区块时间分别为 2026-11-30T15:26:16+00:00 和 2026-11-30T15:30:33+00:00。开封授权在 2026-11-30T17:28:42+00:00，正式运行在 2026-11-30T23:07:24.442378+00:00 开始。

独立核验时，按原始字节计算下表各文件的 SHA-256。将三份文字的摘要与清单中同名条目核对，将正文摘要与 F 中的冻结常量核对。保持清单及其同名 `.ots` 文件相邻，用任意兼容 OpenTimestamps 的验证程序读取证明、计算清单摘要并核对比特币链上的证明。独立同步的节点可提供对应高度的区块头。核对两项证明各自的默克尔根、区块高度与时间，再与授权时间比较。[正式结果](../../cross_carrier_test.md)

# Cross-carrier preregistration

The registration defines the population, gates, endpoints, denominators and reporting language. The execution plan fixes the order of opening and sealing. The appendix specifies numerical rules. The manifest binds the three frozen texts, the execution revision and verification material retained offline. The adjacent timestamp proof commits to the original manifest bytes. The contemporary block check records the heights, Merkle roots and times observed before opening.

Preparation revision P is `0544817e73e49fc7aa68d7a611bce7a80176c91a`. Frozen revision F is `da33bbd8886c17da7e5aa77eab64255059bfe85d`. Its sole change from its parent P binds the registration digest in `FROZEN_SHA256`. The three texts were finalized before the manifest was submitted to public calendars at 2026-11-30T13:37:27+00:00. Bitcoin blocks 978206 and 978207 have block times of 2026-11-30T15:26:16+00:00 and 2026-11-30T15:30:33+00:00. Opening was authorized at 2026-11-30T17:28:42+00:00, and the formal run began at 2026-11-30T23:07:24.442378+00:00.

For independent verification, compute the SHA-256 of each file below over its original bytes. Compare the three text digests with their entries in the manifest and the registration digest with the frozen constant in F. Keep the manifest and its matching `.ots` file together. With any compatible OpenTimestamps verifier, read the proof, hash the manifest and verify the Bitcoin attestations against the chain. An independently synchronized node can supply the block headers. Compare each Merkle root, height and block time with the block check and the authorization time. [Formal results](../../cross_carrier_test.md)

在本目录核验清单证明的命令示例 / Example verification command from this directory

```sh
ots verify prereg_manifest_m13.txt.ots
```

| 文件 / File | SHA-256 |
|---|---|
| `PREREG_M13.md` | `5f42a1d3cb96128b726500b5785cec657c8b6844d088e866c6a438d40e2e2fec` |
| `EXECUTION_PLAN_M13.md` | `f831ccad1e623616677ad24163279dc5cab8cc2bd3d4d0e315bf4a11132f484b` |
| `APPENDIX_RULES_M13.md` | `4b16f70bf36377a9a8fe0daef60ef8bf316e527826118f87fa64872394c3ad7f` |
| `prereg_manifest_m13.txt` | `aa664c64e358c39541a867a14f5ff0a1e43cc7d83999a44f64c32c79d60b05a6` |
| `prereg_manifest_m13.txt.ots` | `e301818d336161b5dc7cdc014e4b1d5768a9b0d36c41a7e929fecc0e2903e659` |
| `block_proof_check.txt` | `855749a0f9b681b052f073a9794ff0fa1d1d03be172eebcbce9560dd4bc81b51` |

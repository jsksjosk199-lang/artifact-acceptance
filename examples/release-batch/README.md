# Verify ten public Skill releases with one contract

Every ZIP in this batch was shipped as a GitHub release asset. The [contract](acceptance.json) records each required filename, its published byte size as a lower bound, and the SHA-256 from its versioned release notes. The download step also checks the exact size from GitHub's asset metadata.

From the repository root, run with Python 3.10 or later.

~~~shell
python examples/release-batch/replay.py
~~~

The replay downloads the ten original ZIPs into a temporary folder. It runs Artifact Acceptance three times and expects all ten archives to pass, the checker to reject a missing ZIP, and the checker to flag a one-byte change even though the size stays the same. It cleans up the temporary copies when it finishes.

Each filename is checked against the digest frozen in the contract. This verifies the downloaded bytes against the published reference. Verify publisher identity and archive contents separately if your handoff requires them.

[Public GitHub Actions runs](https://github.com/jsksjosk199-lang/artifact-acceptance/actions/workflows/release-batch.yml)

## 十个 Skill 安装包的真实验收

这次核对的是实际发布的十个 GitHub ZIP 安装包。[验收契约](acceptance.json)记录了必需文件名、字节数下限和从各版本发布说明抄录的 SHA-256。下载步骤会另外核对 GitHub 记录的精确大小。

在仓库根目录用 Python 3.10 或更新版本运行上面的命令。预期先看到十个原包都通过，再看到缺失一个 ZIP 和修改同一 ZIP 的一个字节分别被拦下。实验只改临时副本，结束后自动清理。

验收结果说明下载文件与固定的发布参考一致。如需核验发布者身份或安装包的内容，还要另做检查。

## Published references · 发布参考

- [Artifact Acceptance v0.1.0](https://github.com/jsksjosk199-lang/artifact-acceptance/releases/tag/v0.1.0)
- [Slide Handoff Check v0.1.0](https://github.com/jsksjosk199-lang/slide-handoff-check/releases/tag/v0.1.0)
- [Figure Crosscheck v0.1.0](https://github.com/jsksjosk199-lang/figure-crosscheck/releases/tag/v0.1.0)
- [Word Review Handoff v0.1.0](https://github.com/jsksjosk199-lang/word-review-handoff/releases/tag/v0.1.0)
- [Data Delivery Diff v0.1.0](https://github.com/jsksjosk199-lang/data-delivery-diff/releases/tag/v0.1.0)
- [Source Trace v0.1.0](https://github.com/jsksjosk199-lang/source-trace/releases/tag/v0.1.0)
- [Prompt Casebook v0.1.0](https://github.com/jsksjosk199-lang/prompt-casebook/releases/tag/v0.1.0)
- [Release Docs Check v0.1.0](https://github.com/jsksjosk199-lang/release-docs-check/releases/tag/v0.1.0)
- [Subtitle Bridge v0.1.0](https://github.com/jsksjosk199-lang/subtitle-bridge/releases/tag/v0.1.0)
- [Decision Followthrough v0.1.0](https://github.com/jsksjosk199-lang/decision-followthrough/releases/tag/v0.1.0)

# Artifact Acceptance

**给 AI 交付的整包文件做一次可复验的验收。**

AI 说交齐了。打开才发现附录没交，CSV 少了来源列，摘要也缺审核人。把原先约定写成一份 JSON，验收器就能告诉你是哪一个文件、哪一条规则没通过。

[在线试用](https://jsksjosk199-lang.github.io/artifact-acceptance/) · [从预期文件名生成验收清单](https://jsksjosk199-lang.github.io/artifact-acceptance/contract.html) · [查看十个 Skill](https://jsksjosk199-lang.github.io/artifact-acceptance/skills-zh.html)

[试跑传输校验](https://jsksjosk199-lang.github.io/artifact-acceptance/transfer.html)可以为内置合成样例生成 SHA-256 回执，对比原样送达和 CSV 被改动的结果。

[在浏览器验收自己的文件夹](https://jsksjosk199-lang.github.io/artifact-acceptance/check.html)可直接检查文件是否齐全、是否达到要求大小以及 SHA-256 是否匹配。文件留在本机，可下载 JSON 回执。检查 CSV 列、JSON 字段、传输回执、符号链接或大于 64 MiB 的文件，请使用命令行。

[下载浏览器练习包](https://jsksjosk199-lang.github.io/artifact-acceptance/artifact-acceptance-practice.zip)，解压后打开 `START-HERE.md`。练习包含正常交付、缺少摘要和 CSV 数值被改动三种目录。

十个公开 Skill 安装包已用同一份契约验收。案例可复现下载、缺件和等长改动三种结果。[真实发布包验收案例](examples/release-batch/README.md)

在仓库根目录运行下面的命令，需使用 Python 3.10 或更新版本。

```shell
python skills/artifact-acceptance/scripts/artifact_acceptance.py examples/delivery examples/broken-contract.json
```

命令会找到三个样例缺项，并以状态码 1 退出。`--format json` 会输出逐文件验收回执。用 `--against` 加上发出方可信的回执，就能检查重新下载的文件是否仍是同一份。

把 `skills/artifact-acceptance/` 文件夹复制到 Agent 读取的 Skills 目录。例如，在 Codex 项目中放入 `.agents/skills/`。把原始交付要求和待验收目录一起给 Agent，要求它返回缺项和具体路径。

工具离线读取合同列出的文件，不修改交付内容。文件内容质量、视觉效果和回执来源仍需单独确认。

详见[英文说明](README.md)和[合同格式](skills/artifact-acceptance/references/contract.md)。

想在打包后、上传前自动验收文件？[GitHub Actions 样例](examples/github-actions/README.md)演示怎样把验收加为工作流的一步，并提供一组通过样例和一组失败样例。

想快速看懂 JSON 回执？打开[在线查看器](https://jsksjosk199-lang.github.io/artifact-acceptance/)试跑合成演示，或选择自己的回执。浏览器在本地读取文件并按文件列出失败原因。也可以下载[离线演示包](https://github.com/jsksjosk199-lang/artifact-acceptance/releases/download/v0.3.0/artifact-acceptance-offline-demo.zip)离线使用。

欢迎用合成文件[报告问题或建议工作流](https://github.com/jsksjosk199-lang/artifact-acceptance/issues/new/choose)。

## 相关检查

- [Release Docs Check](https://github.com/jsksjosk199-lang/release-docs-check) 检查即将发布的 Git 版本中的 Markdown 链接和图片。
- [Figure Crosscheck](https://github.com/jsksjosk199-lang/figure-crosscheck) 用来源 CSV 核对 Markdown 报告中的数字。

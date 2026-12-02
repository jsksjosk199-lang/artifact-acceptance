# Artifact Acceptance

**给 AI 交付的整包文件做一次可复验的验收。**

AI 说交齐了。打开才发现附录没交，CSV 少了来源列，摘要也缺审核人。把原先约定写成一份 JSON，验收器就能告诉你是哪一个文件、哪一条规则没通过。

在仓库根目录运行下面的命令，需使用 Python 3.10 或更新版本。

```shell
python skills/artifact-acceptance/scripts/artifact_acceptance.py examples/delivery examples/broken-contract.json
```

命令会找到三个样例缺项，并以状态码 1 退出。`--format json` 会输出逐文件验收回执。用 `--against` 加上发出方可信的回执，就能检查重新下载的文件是否仍是同一份。

把 `skills/artifact-acceptance/` 文件夹复制到 Agent 读取的 Skills 目录。例如，在 Codex 项目中放入 `.agents/skills/`。把原始交付要求和待验收目录一起给 Agent，要求它返回缺项和具体路径。

工具离线读取合同列出的文件，不修改交付内容。文件内容质量、视觉效果和回执来源仍需单独确认。

详见[英文说明](README.md)和[合同格式](skills/artifact-acceptance/references/contract.md)。

想在打包后、上传前自动验收文件？[GitHub Actions 样例](examples/github-actions/README.md)提供一组通过样例和一组失败样例。也欢迎用合成文件[报告问题或建议工作流](https://github.com/jsksjosk199-lang/artifact-acceptance/issues/new/choose)。

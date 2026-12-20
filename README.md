# Virtual I/O Device (VIRTIO) 1.4 非官方简体中文译本

<p align="center">
    <img src="docs/_static/oasis.png"/>
</p>

---

## 非规范性译本免责声明 / Disclaimer Notice

> 本文档译本由 VIRTIO 1.4 简体中文社区翻译组作为面向全球社区的信息服务提供。本文档是官方文件《Virtual I/O Device (VIRTIO) Version 1.4》（官方地址：https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html ，Copyright © OASIS Open 2023）的非官方、非规范性译本。本译本在知悉并同意遵守[《OASIS 翻译政策》](https://www.oasis-open.org/policies-guidelines/translation/)（OASIS Translation Policy）所规定条款的前提下发布。OASIS 与 VIRTIO 1.4 简体中文社区翻译组均不对本译本中包含的任何错误承担责任。
>
> This translated document is provided by the VIRTIO 1.4 Simplified Chinese Community Translation Team as an informational service to the global community. This is an unofficial, non-normative translation of the official document, Virtual I/O Device (VIRTIO) Version 1.4, located at https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html, Copyright © OASIS Open 2023. This translation is published with acknowledgement of and in agreement with terms specified in the [OASIS Translation Policy](https://www.oasis-open.org/policies-guidelines/translation/). Neither OASIS nor the VIRTIO 1.4 Simplified Chinese Community Translation Team assume responsibility for any errors contained herein.

## OASIS 翻译政策声明 / OASIS Translation Policy Statement

> The VIRTIO 1.4 Simplified Chinese Community Translation Team have translated Virtual I/O Device (VIRTIO) Version 1.4 into Simplified Chinese as a service to the community. This translation is publicly accessible at https://qcn3ep.github.io/VirtIO-Spec-CN-Translation/. The VIRTIO 1.4 Simplified Chinese Community Translation Team have read the OASIS Translation Policy and agreed to its terms. We also agree to the redistribution terms of the OASIS copyright notice. We acknowledge that this translation may be republished by OASIS or other entities if it is done in compliance with the terms of the notice and that OASIS may rescind our right to publish or distribute the derivative work if OASIS finds that it leads to confusion regarding the original document’s status or integrity. The VIRTIO 1.4 Simplified Chinese Community Translation Team acknowledges that the copyright of any translations of OASIS copyrighted documents are owned by OASIS.

---

## 📖 在线阅读 / Read Online

译本网站：<https://qcn3ep.github.io/VirtIO-Spec-CN-Translation/>

英文原文：<https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html>

## ✅ 翻译进度 / Translation Status

全部章节已完成**初译**，目前进入校对阶段。欢迎通过 Issue / PR 指出错译、漏译或术语不统一之处。

| 章节 | 英文原名 | 源文件 | 状态 |
| :--- | :--- | :--- | :--- |
| 封面与声明 | Title Page, Abstract, Status & Notices | [`docs/index.md`](docs/index.md) | ✅已翻译 |
| 第 1 章 | Introduction | [`docs/01-introduction/`](docs/01-introduction/) | ✅已翻译 |
| 第 2 章 | Basic Facilities of a Virtio Device | [`docs/02-basic-facilities/`](docs/02-basic-facilities/) | ✅已翻译 |
| 第 3 章 | General Initialization And Device Operation | [`docs/03-general-init/`](docs/03-general-init/) | ✅已翻译 |
| 第 4 章 | Virtio Transport Options | [`docs/04-transports/`](docs/04-transports/) | ✅已翻译 |
| 第 5 章 | Device Types | [`docs/05-device-types/`](docs/05-device-types/) | ✅已翻译 |
| 第 6 章 | Reserved Feature Bits | [`docs/06-reserved-features/`](docs/06-reserved-features/) | ✅已翻译 |
| 第 7 章 | Conformance | [`docs/07-conformance/`](docs/07-conformance/) | ✅已翻译 |
| 附录 A–E | `virtio_queue.h` / 新设备 / 新传输 / 致谢 / 修订历史 | [`docs/appendices/`](docs/appendices/) | ✅已翻译 |

---

## 🛠️ 本地构建 / Build Locally

本项目使用 [Sphinx](https://www.sphinx-doc.org/) + [MyST](https://myst-parser.readthedocs.io/) 构建，Python 依赖由 [uv](https://docs.astral.sh/uv/) 管理：

```bash
uv sync --locked
uv run sphinx-build -b html -W --keep-going docs _build/html
```

构建产物位于 `_build/html/index.html`。CI 使用同样的命令，并开启 `-W`（警告即失败），提交 PR 前请先在本地确认 0 警告。

推送 `v*` 标签或手动触发工作流时，CI 还会通过 XeLaTeX 生成中文 PDF 和 HTML 压缩包。

## 🤝 参与贡献 / Contributing

翻译与校对请遵循以下约定，与已合并的章节保持一致：

- **术语**：`virtqueue`、`device status`、各 `VIRTIO_*` 常量、寄存器与字段名保留英文；driver / device / guest / host 译作 驱动 / 设备 / 客户机 / 主机；legacy interface / transitional 译作 传统接口 / 过渡设备（过渡驱动）；device part 译作 设备部件。
- **规范性关键词**：MUST / MUST NOT / SHOULD / SHOULD NOT / MAY 译作加粗的 **必须** / **不得** / **应当** / **不应当** / **可以**。
- **结构**：保留原文所有 `(sec:…)`、`(tab:…)` 等标签、`{numref}` / `{ref}` 交叉引用、标题层级、表格行数与指令块；代码块与原文保持逐字节一致。
- **格式**：每个段落写成一行；长句按中文习惯拆分，避免逐词硬译。
- **原文笔误**：照原样保留，如需修正请单独提交。
- **流程**：开工前先开 Issue 认领章节，避免重复翻译；每个 PR 尽量只包含一组相关章节，方便审阅。

---

## 翻译成员 / Translation Team

* Shirong Qu
* Haoxiang Lin
* Xinwang Zhou (@Zxwxainsheng)

## 贡献者 / Contributors

感谢所有参与翻译与审阅的贡献者：

[QcN3ep](https://github.com/QcN3ep) ·
[G1en-114](https://github.com/G1en-114) ·
[Zxwxainsheng](https://github.com/Zxwxainsheng) ·
[Wuyan-bu](https://github.com/Wuyan-bu) ·
[Ltdaaa](https://github.com/Ltdaaa)

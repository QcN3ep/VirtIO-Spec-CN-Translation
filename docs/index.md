# Virtual I/O Device (VIRTIO) 1.4 非官方简体中文译本

```{image} _static/oasis.png
:alt: OASIS Open
:height: 48px
```

**Virtual I/O Device (VIRTIO) Version 1.4 — Committee Specification 01（2026 年 4 月 8 日）**

::::{admonition} 非规范性译本免责声明 / Disclaimer Notice
:class: important

本译本由 VIRTIO 1.4 简体中文社区翻译组作为面向全球社区的信息服务提供。本文档是官方文件《Virtual I/O Device (VIRTIO) Version 1.4》（官方地址：<https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html>，Copyright © OASIS Open 2023）的非官方、非规范性译本。本译本在知悉并同意遵守[《OASIS 翻译政策》](https://www.oasis-open.org/policies-guidelines/translation/)（OASIS Translation Policy）所规定条款的前提下发布。OASIS 与 VIRTIO 1.4 简体中文社区翻译组均不对本译本中包含的任何错误承担责任。

This translated document is provided by the VIRTIO 1.4 Simplified Chinese Community Translation Team as an informational service to the global community. This is an unofficial, non-normative translation of the official document, Virtual I/O Device (VIRTIO) Version 1.4, located at <https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html>, Copyright © OASIS Open 2023. This translation is published with acknowledgement of and in agreement with terms specified in the [OASIS Translation Policy](https://www.oasis-open.org/policies-guidelines/translation/). Neither OASIS nor the VIRTIO 1.4 Simplified Chinese Community Translation Team assume responsibility for any errors contained herein.

The VIRTIO 1.4 Simplified Chinese Community Translation Team have translated Virtual I/O Device (VIRTIO) Version 1.4 into Simplified Chinese as a service to the community. This translation is publicly accessible at <https://qcn3ep.github.io/VirtIO-Spec-CN-Translation/>. The VIRTIO 1.4 Simplified Chinese Community Translation Team have read the OASIS Translation Policy and agreed to its terms. We also agree to the redistribution terms of the OASIS copyright notice. We acknowledge that this translation may be republished by OASIS or other entities if it is done in compliance with the terms of the notice and that OASIS may rescind our right to publish or distribute the derivative work if OASIS finds that it leads to confusion regarding the original document’s status or integrity. The VIRTIO 1.4 Simplified Chinese Community Translation Team acknowledges that the copyright of any translations of OASIS copyrighted documents are owned by OASIS.
::::

```{rubric} 当前阶段：
```

<https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/tex/>（权威版本）\
<https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.pdf>  
<https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html>

```{rubric} 上一阶段：
```

<https://docs.oasis-open.org/virtio/virtio/v1.2/csd01/tex/>（权威版本）\
<https://docs.oasis-open.org/virtio/virtio/v1.2/csd01/virtio-v1.2-csd01.pdf>  
<https://docs.oasis-open.org/virtio/virtio/v1.2/csd01/virtio-v1.2-csd01.html>

```{rubric} 最新阶段：
```

<https://docs.oasis-open.org/virtio/virtio/v1.4/virtio-v1.4.pdf>  
<https://docs.oasis-open.org/virtio/virtio/v1.4/virtio-v1.4.html>

```{rubric} 技术委员会：
```

[OASIS 虚拟 I/O 设备（VIRTIO）技术委员会](https://groups.oasis-open.org/communities/tc-community-home2?CommunityKey=b3f5efa5-0e12-4320-873b-018dc7d3f25c)

(sec:chair)=
```{rubric} 主席：
```

Michael S. Tsirkin ([mst@redhat.com](mailto:mst@redhat.com)), [Red Hat](https://www.redhat.com/)  
Cornelia Huck ([cohuck@redhat.com](mailto:cohuck@redhat.com)), [Red Hat](https://www.redhat.com/)  
Matias Ezequiel Vara Larsen ([mvaralar@redhat.com](mailto:mvaralar@redhat.com)), [Red Hat](https://www.redhat.com/)

```{rubric} 编辑：
```

Michael S. Tsirkin ([mst@redhat.com](mailto:mst@redhat.com)), [Red Hat](https://www.redhat.com/)  
Cornelia Huck ([cohuck@redhat.com](mailto:cohuck@redhat.com)), [Red Hat](https://www.redhat.com/)  
Parav Pandit ([parav@nvidia.com](mailto:parav@nvidia.com)), [Nvidia](https://www.nvidia.com/)

```{rubric} 附加产物：
```

本叙述性规范文档是工作产品（Work Product）的组成部分之一，该工作产品还包括：

- 示例驱动代码清单（Example Driver Listing）：<https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/listings/>

```{rubric} 相关工作：
```

本规范取代或废止以下文档：

- 《Virtual I/O Device (VIRTIO) Version 1.2》，由 Michael S. Tsirkin 与 Cornelia Huck 编辑。最新阶段：<https://docs.oasis-open.org/virtio/virtio/v1.2/virtio-v1.2.html>
- 《Virtual I/O Device (VIRTIO) Version 1.1》，由 Michael S. Tsirkin 与 Cornelia Huck 编辑。最新阶段：<https://docs.oasis-open.org/virtio/virtio/v1.1/virtio-v1.1.html>
- 《Virtual I/O Device (VIRTIO) Version 1.0》，由 Rusty Russell、Michael S. Tsirkin、Cornelia Huck 与 Pawel Moll 编辑。最新阶段：<https://docs.oasis-open.org/virtio/virtio/v1.0/virtio-v1.0.html>
- 《Virtio PCI Card Specification Version 0.9.5》：<http://ozlabs.org/~rusty/virtio-spec/virtio-0.9.5.pdf>

```{rubric} 摘要：
```

本文档描述了“virtio”系列设备的规范。这些设备出现于虚拟化环境中，但其设计使它们在虚拟机内的客户机眼中呈现为物理设备——本文档亦据此将其作为物理设备对待。正是这种相似性，使得客户机可以使用标准的驱动和发现机制。

virtio 及本规范的目的，在于让虚拟环境和客户机拥有一套直接、高效、标准且可扩展的虚拟设备机制，而不是每个环境或每个操作系统各自定制的小众机制。

```{rubric} 状态：
```

本文档由虚拟 I/O 设备（VIRTIO）技术委员会（TC）于上述日期完成最后一次修订或批准，批准级别亦已在上文列出。请查阅上文注明的“最新阶段”地址，以获取本文档可能的后续修订版本。该技术委员会（TC）产出的所有其他编号版本及其他技术工作成果，列于 <https://groups.oasis-open.org/communities/tc-community-home2?CommunityKey=b3f5efa5-0e12-4320-873b-018dc7d3f25c>。

技术委员会成员对本规范的意见，请发送至技术委员会的邮件列表。其他人士应通过技术委员会网页 <https://www.oasis-open.org/committees/virtio/> 上的“[发送意见](https://www.oasis-open.org/committees/comments/form.php?wg_abbrev=virtio)”按钮，向技术委员会提交意见。

本规范依据[《OASIS IPR（知识产权）政策》](https://www.oasis-open.org/policies-guidelines/ipr/)的[不主张（Non-Assertion）模式](https://www.oasis-open.org/policies-guidelines/ipr/#Non-Assertion-Mode)提供，即技术委员会成立时所选择的模式。关于是否已披露可能为实施本规范所必需的专利，以及任何已提出的专利许可条款，请查阅该 TC GitHub 代码仓库中的知识产权页面（<https://github.com/oasis-tcs/virtio-admin/blob/master/IPR.md>）。

请注意，本工作产品中被声明为规范性（Normative）的机器可读内容（[计算机语言定义](https://www.oasis-open.org/policies-guidelines/tc-process-2017-05-26/#wpComponentsCompLang)）以独立的纯文本文件提供。若此类纯文本文件与工作产品叙述性文档中显示的内容存在不一致，则以独立纯文本文件中的内容为准。

```{rubric} 引用格式：
```

引用本规范时，应采用以下引用格式：

**[VIRTIO-v1.4]**  
*Virtual I/O Device (VIRTIO) Version 1.4*. Edited by Michael S. Tsirkin, Cornelia Huck and Parav Pandit. 8 April 2026. OASIS Committee Specification 01. <https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html>. Latest stage: <https://docs.oasis-open.org/virtio/virtio/v1.4/virtio-v1.4.html>.

```{rubric} 声明
```

Copyright © OASIS Open 2023. 保留所有权利。

以下正文中所有首字母大写的术语，均具有《OASIS 知识产权政策》（即“《OASIS IPR 政策》”）为其赋予的含义。该[政策](https://www.oasis-open.org/policies-guidelines/ipr/)全文可在 OASIS 网站查阅。

本文档及其译本可以被复制并提供给他人；对该文档进行评论、作出其他解释或协助其实施的衍生作品，可以整体或部分地编制、复制、出版和分发，不受任何限制，但所有此类副本及衍生作品中均须包含上述版权声明及本章节。然而，本文档本身不得以任何方式被修改，包括删除版权声明或对 OASIS 的引用；除非为开发 OASIS 技术委员会产出的任何文档或交付物所需（此时必须遵循《OASIS IPR 政策》中规定的适用于版权的规则），或因需要将本文档翻译为英语以外的语种。

上述授予的有限许可是永久性的，不会被 OASIS 及其继任者或受让人撤销。

本文档及其中所载信息按“现状（AS IS）”基础提供，OASIS **否认所有明示或暗示的保证**，包括但不限于以下保证：使用本文档所载信息不会侵犯任何所有权，以及关于**适销性**或**特定用途适用性**的任何暗示保证。对于因使用本文档或其任何部分而引起的任何直接、间接、特殊或后果性损害，OASIS 及其成员**概不承担责任**。

如《OASIS IPR 政策》所述，以下括号中的三段文字适用于 OASIS 标准最终交付文档（委员会规范、OASIS 标准或已批准的勘误）。

[OASIS 请求任何 OASIS 成员及其关联方（OASIS Party）或任何其他方，若认为其拥有某些专利权利要求，而本 OASIS 委员会规范或 OASIS 标准的实施必然侵犯该等权利要求，应通知 OASIS TC 管理员，并表明其愿意按照与产出本规范的 OASIS 技术委员会的 IPR 模式相符的方式，就此类专利权利要求授予专利许可。]

[OASIS 欢迎任何一方在知悉以下情形时联系 OASIS TC 管理员：某专利权人声称拥有某些专利权利要求，本规范的实施必然侵犯该等权利要求，而该专利权人不愿按照与产出本规范的 OASIS 技术委员会的 IPR 模式相符的方式，就此类专利权利要求提供许可。OASIS 可以将其知悉的该等权利要求列入其网站，但不承担必须这样做的任何义务。]

[OASIS 对可能据称与本文档所述技术的实施或使用相关的任何知识产权或其他权利的有效性或范围，或对依据该等权利获得的任何许可在多大程度上可以或不可以获得，均不持任何立场；OASIS 也不声明其已为识别任何该等权利作出任何努力。关于 OASIS 对 OASIS 技术委员会产出的任何文档或交付物中所涉权利的处理程序的信息，可在 OASIS 网站查阅。可供发布的权利主张副本、任何将提供许可的保证，或本 OASIS 委员会规范或 OASIS 标准的实施者或用户为获得使用该等专有权利的一般许可或授权而进行尝试的结果，均可向 OASIS TC 管理员索取。OASIS 不声明任何信息或知识产权清单在任何时候均为完整，也不声明该清单中的任何权利要求确属必要权利要求。]

“OASIS”名称是 [OASIS](https://www.oasis-open.org/)（本规范的所有者与开发者）的商标，应仅用于指称该组织及其官方产出。OASIS 欢迎对其规范进行引用、实施和使用，同时保留对误导性使用行为追究其商标权利的权利。上述指引请参见 <https://www.oasis-open.org/policies-guidelines/trademark/>。

```{toctree}
:maxdepth: 2
:numbered: 6
:hidden:
:caption: 规范正文

01-introduction/index
02-basic-facilities/index
03-general-init/index
04-transports/index
05-device-types/index
06-reserved-features/index
07-conformance/index
```

::::{only} html
```{toctree}
:maxdepth: 2
:hidden:
:caption: 附录

appendices/a-headerfile
appendices/b-newdevice
appendices/c-newtransport
appendices/d-acknowledgements
appendices/e-changelog
```
::::

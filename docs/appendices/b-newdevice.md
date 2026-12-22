(sec:creating-new-device-types)=
# 创建新设备类型

创建新设备类型时需要考虑多方面因素。

(sec:creating-new-device-types-how-many-virtqueues)=
## 需要多少个 virtqueue？

非常简单的设备可能只靠设备配置空间就能工作，但大多数设备至少需要一个 virtqueue 来存放请求。同时具有输入和输出的设备（例如本文所述的控制台设备和网络设备）需要两个队列。驱动向一个队列放入用于接收输入的缓冲区，向另一个队列放入用于发送输出的缓冲区。

(sec:creating-new-device-types-what-device-configuration-space-layout)=
## 设备配置空间应采用何种布局？

设备配置空间应当只用于存放初始化阶段的参数。配置空间有限，驱动对不同字段的写入操作之间也没有同步机制，因此大多数情况下最好使用 virtqueue 更新配置信息。例如，网络设备就采用这种方式配置过滤规则，否则配置空间中的过滤表可能会非常大。

请注意，驱动可能无法以原子方式写入宽度超过 32 位的配置字段。因此，写入时会触发操作的字段都不应当超过 32 位。

(sec:creating-new-device-types-what-device-number)=
## 使用哪个设备 ID？

OASIS 委员会可以为设备预留 ID。要申请唯一的设备 ID，请先向 <virtio-comment+subscribe@lists.linux.dev> 发送邮件订阅邮件列表，再向 <virtio-comment@lists.linux.dev> 发送申请。

在此期间，实验性驱动可以从 65535 开始，按降序选用设备 ID。[^tn-experimental-id]

(sec:creating-new-device-types-how-many-msi-x-vectors-for-pci)=
## 需要多少个 MSI-X 向量？（适用于 PCI）

设备可以利用可选的 MSI-X 能力加快中断处理。这样，客户机驱动就无需读取 ISR 状态寄存器（这一操作的开销可能很大）。使用 MSI-X 还可以减少不同设备之间以及同一设备各队列之间的中断共享，并可处理来自多个 CPU 的中断。[^tn-msix-cpu]

有些系统会限制可分配给所有设备的 MSI-X 向量总数，上限可能低至 256。设备和/或驱动应当考虑这一限制。除非预计设备会产生大量中断，否则应当限制所用的向量数。

设备可以限制 MSI-X 表的大小，也可以不在 PCI 配置空间中呈现 MSI-X 能力。驱动可以将事件映射到尽可能少的向量上，也可以完全禁用 MSI-X 能力。

(sec:creating-new-device-types-device-improvements)=
## 设备改进

无论是更改设备配置空间、新增 virtqueue，还是改变设备行为，都应当通过协商新的特性位来表明这一变化。这样既能明确说明改动[^fn1]，也能避免日后扩展时出现问题。

如果一组功能总是需要一起实现，可以使用单个特性位；但如果某个特性在没有其他特性的情况下也有意义，就不应当为了节省特性位而将它们随意地组合在一起。

(sec:creating-new-device-types-or-extending-the-device-how-to-define-a-new-device-part)=
## 如何定义新的设备部件？

创建新设备部件或扩展设备部件结构时，需要考虑新字段的适用范围。如果所有或大多数设备类型都可以使用这个字段，就应当申请一个新的 `type` 值[^tn-part-type]，定义一个新的通用设备部件。如果该字段仅适用于某一种设备类型，就应当为该类型添加一个专用的设备部件。[^tn-stray-range]

(sec:creating-new-device-types-or-extending-the-device-when-to-define-a-new-device-part)=
## 何时定义新的设备部件？

如果某个字段还没有对应的设备部件，就应当定义一个新的设备部件。[^tn-exists]

(sec:creating-new-device-types-or-extending-the-device-how-to-avoid-device-part-duplication-with-existing-structure)=
## 如何避免设备部件与现有结构重复？

如果设备的控制 virtqueue 或其他现有结构已经定义了某个字段，设备就应当复用该字段的定义。

(sec:creating-new-device-types-or-extending-the-device-how-to-extend-the-existing-device-part-definition)=
## 如何扩展现有设备部件定义？

如果已定义的设备部件缺少某个字段，应当在该部件的末尾添加新字段。**不得**在设备部件结构的开头或中间添加新字段。[^tn-must-not]**不得**删除任何已有字段。

[^tn-experimental-id]: **译注**　原文未限定这一建议适用的传输方式。按第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery>` 节，非过渡 PCI 设备的 PCI 设备 ID 由 Virtio 设备 ID 加上 `0x1040` 得到。将 65535 代入该公式，结果超出了 16 位 PCI 设备 ID 的取值范围。

[^tn-msix-cpu]: **译注**　原文为“handling interrupts from multiple CPUs”，容易让人误以为中断由 CPU 发出。按第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-msi-x-vector-configuration>` 节，配置变更中断和队列中断由设备事件触发，可分别映射到不同的 MSI-X 向量。这里可能是指可由多个 CPU 分担中断处理。

[^fn1]: 即便这意味着要记录设计或实现中的错误！

[^tn-part-type]: **译注**　原文写作 `type`。第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts>` 节的 `struct virtio_dev_part_hdr` 中，标识设备部件类型的字段名为 `part_type`。

[^tn-stray-range]: **译注**　原文在此句之后还有一个孤立的“range.”，所指不明。

[^tn-exists]: **译注**　原文此处的“does not exists”和下一节的“may exists”均有语法笔误，助动词后应使用动词原形“exist”。

[^tn-must-not]: **译注**　原文此句写作“MUST not”，下一句写作“MUST NOT”。第 {numref}`{number} <terminology>` 节规定，关键词仅在全部大写时才按所引 RFC 的定义解释。

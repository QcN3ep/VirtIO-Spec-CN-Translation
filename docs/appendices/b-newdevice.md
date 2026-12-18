(sec:creating-new-device-types)=
# 创建新设备类型

创建新设备类型时需要考虑多方面因素。

(sec:creating-new-device-types-how-many-virtqueues)=
## 需要多少个 virtqueue？

一个非常简单的设备有可能完全通过其设备配置空间来工作，但大多数设备至少需要一个 virtqueue 来放置请求。同时具有输入和输出的设备（例如本文所述的控制台设备和网络设备）需要两个队列：一个由驱动填入缓冲区以接收输入，另一个由驱动放入缓冲区以发送输出。

(sec:creating-new-device-types-what-device-configuration-space-layout)=
## 设备配置空间应采用何种布局？

设备配置空间应当只用于初始化阶段的参数。它是一种有限资源，并且驱动写入各字段时相互之间没有同步机制，因此对大多数用途来说，最好使用 virtqueue 来更新配置信息（网络设备就是这样处理过滤的，否则配置空间中的表可能会非常大）。

请记住，宽度超过 32 位的配置字段可能无法由驱动以原子方式写入。因此，任何会触发动作的可写字段都不应当宽于 32 位。

(sec:creating-new-device-types-what-device-number)=
## 使用什么设备编号？

设备编号可以由 OASIS 委员会保留：请发送邮件至 virtio-comment@lists.linux.dev（需先通过 virtio-comment+subscribe@lists.linux.dev 订阅）以获得唯一编号。

与此同时，对于实验性驱动，可以使用 65535 并向前递减。

(sec:creating-new-device-types-how-many-msi-x-vectors-for-pci)=
## 需要多少个 MSI-X 向量？（适用于 PCI）

使用可选的 MSI-X 能力后，设备可以加快中断处理：客户机驱动无需再读取 ISR 状态寄存器（这可能是一项开销很大的操作），设备与设备内各队列之间的中断共享得以减少，并且可以处理来自多个 CPU 的中断。不过，有些系统会限制可分配给所有设备的 MSI-X 向量总数（这个上限可能低至 256）。设备和/或驱动应当考虑这一点，除非预期设备会产生大量中断，否则应限制所使用的向量数。设备可以通过限制 MSI-X 表大小，或不在 PCI 配置空间中呈现 MSI-X 能力，来控制所用向量数。驱动则可以通过尽可能将事件映射到较少数量的向量上，或完全禁用 MSI-X 能力来控制这一点。

(sec:creating-new-device-types-device-improvements)=
## 设备改进

任何对设备配置空间的更改、新增 virtqueue 或行为上的改动，都应当通过协商一个新的特性位来表示。这样可以保证清晰性[^fn1]，并避免将来扩展时出现问题。

如果一组功能总是需要一起实现，可以使用单个特性位；但如果某个特性在没有其他特性的情况下也有意义，就不应当为了节省特性位而将它们随意地组合在一起。

(sec:creating-new-device-types-or-extending-the-device-how-to-define-a-new-device-part)=
## 如何定义新的设备部件？

在创建新的设备部件或扩展设备部件结构时，需要考虑少量因素。如果新字段对全部或大多数设备类型都通用，则应当声明一个新的 `type` 值，将该新设备部件定义为通用设备部件。如果新字段是某个设备类型所独有的，则应当添加一个该设备类型专属的设备部件。

(sec:creating-new-device-types-or-extending-the-device-when-to-define-a-new-device-part)=
## 何时定义新的设备部件？

当某个特定字段对应的设备部件尚不存在时，就应当定义一个新的设备部件。

(sec:creating-new-device-types-or-extending-the-device-how-to-avoid-device-part-duplication-with-existing-structure)=
## 如何避免设备部件与现有结构重复？

每个设备都应当复用设备控制 virtqueue 或任何其他现有结构定义中可能已经存在的字段定义。

(sec:creating-new-device-types-or-extending-the-device-how-to-extend-the-existing-device-part-definition)=
## 如何扩展现有设备部件定义？

当已定义的设备部件中缺少某个字段时，应当在现有设备部件的末尾添加新字段。新字段**不得**添加在设备部件结构的开头或中间。任何已经存在的字段都**不得**删除。

[^fn1]: 即便这意味着要记录设计或实现中的错误！

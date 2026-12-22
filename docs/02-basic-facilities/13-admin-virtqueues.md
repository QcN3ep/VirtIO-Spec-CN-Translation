(sec:basic-facilities-of-a-virtio-device-administration-virtqueues)=
# 管理 virtqueue

所属设备的管理 virtqueue 用于提交组管理命令。一个所属设备可以拥有多个管理 virtqueue。

如果已协商 VIRTIO_F_ADMIN_VQ，所属设备会暴露一个或多个管理 virtqueue。管理 virtqueue 的数量和位置由所属设备暴露，具体方式由传输方式决定。

驱动把请求入队到任意一个管理 virtqueue，设备也在同一个 virtqueue 上处理这些请求。命令的严格顺序要由驱动自己保证，因为设备处理这些命令时不受任何顺序约束。[^tn-admin-order]例如，若需要保证一致性，驱动可以等设备处理完第一条命令，再提交依赖它的另一条命令。

管理 virtqueue 的使用方式如下：

- 驱动使用 `struct virtio_admin_cmd` 结构提交命令，所用缓冲区由两部分组成：设备可读部分在前，设备可写部分在后。

- 设备可读部分包含从 `opcode` 到 `command_specific_data` 的各字段。

- 设备可写缓冲区包含从 `status` 到 `command_specific_result`（含两端）的各字段。

本规范为每条命令分别描述了用于 `command_specific_data` 和 `command_specific_result` 的格式结构，这些字段的长度取决于具体命令。

不过，为确保向前兼容：

- 驱动可以提交比设备预期更长的缓冲区（即长于从 `opcode` 到 `command_specific_data` 的长度）。这样，即使设备不使用某些结构字段，驱动也只需维护一个格式结构。

- 驱动可以提交比设备预期更短的缓冲区（即短于从 `status` 到 `command_specific_result` 的长度）。这样，即使驱动不使用某些结构字段，设备也只需维护一个格式结构。

设备会比较驱动提交的缓冲区两部分的长度（设备可读部分与设备可写部分）与各自预期的长度，然后把结构静默截断为两者中较短的那个，也就是驱动提交的长度或本规范描述的长度，并静默忽略超出这个长度的数据。缺失的字段都视为置零。

类似地，驱动会比较已用缓冲区的长度与预期长度，然后把结构静默截断为已用缓冲区的长度，并静默忽略超出设备所报告的已用缓冲区长度的数据。缺失的字段都视为置零。

这简化了驱动和设备的实现：驱动/设备只需为一条命令及其结果维护一个较大的结构（例如 C 结构体）。设计新版本规范时，可以把新字段添加到结构尾部，驱动/设备直接使用完整结构，无需关心版本问题。

(devicenormative:basic-facilities-of-a-virtio-device-administration-virtqueues)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：组管理命令

设备**必须**支持比本规范描述更短的设备可读和设备可写缓冲区，方式为：

1. 把本应读取但超出设备可读缓冲区的数据视为置零，并且

2. 丢弃会写到指定设备可写缓冲区之外的数据。

设备**必须**支持比本规范描述更长的设备可读和设备可写缓冲区，方式为：

1. 忽略设备可读缓冲区中超出预期长度的任何数据，并且

2. 只向设备可写缓冲区写入预期的结构，忽略任何多余的缓冲区，并以字节为单位报告实际写入的数据长度，作为缓冲区已用长度。

设备**应当**按本规范描述的结构长度和驱动提供的缓冲区长度中较短者来初始化设备可写缓冲区（即使缓冲区全部置零）。

设备**不得**仅因提供的缓冲区比本规范描述的更短或更长而使命令失败。

设备**必须**初始化 `struct virtio_admin_cmd` 的设备可写部分，该部分的长度为 64 位的整数倍。[^tn-init-length]

设备**必须**初始化 `struct virtio_admin_cmd` 中的 `status` 和 `status_qualifier`。

设备**必须**按照命令入队的顺序处理给定管理 virtqueue 上的命令。

如果配置了多个管理 virtqueue，设备**可以**在不施加顺序约束的情况下处理不同 virtqueue 上的命令。

如果设备将 `status` 设置为 VIRTIO_ADMIN_STATUS_EAGAIN 或 VIRTIO_ADMIN_STATUS_ENOMEM，则该命令**不得**产生任何副作用，这样重试才是安全的。

(drivernormative:basic-facilities-of-a-virtio-device-administration-virtqueues)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：组管理命令

驱动**可以**提供比本规范描述更长的 `struct virtio_admin_cmd` 设备可读或设备可写部分。

驱动**应当**提供至少与本规范描述的结构一样大的 `struct virtio_admin_cmd` 设备可读部分（即使该结构全部置零）。

驱动**必须**提供长度均为 64 位整数倍的 `struct virtio_admin_cmd` 设备可读和设备可写两部分。

设备**必须**提供长度均大于零的 `struct virtio_admin_cmd` 设备可读和设备可写两部分。[^tn-supply]不过，除非某条命令另有规定，`command_specific_data` 和 `command_specific_result` 的长度**可以**为零。

驱动**不得**假定设备会按本规范的描述初始化 `struct virtio_admin_cmd` 的整个设备可写部分；相反，**必须**将该结构中超出设备已用缓冲区的那部分内容视为置零。

如果配置了多个管理 virtqueue，驱动**必须**保证放在不同管理 virtqueue 上的命令之间的顺序。

驱动**应当**重试那些完成时 `status` 为 VIRTIO_ADMIN_STATUS_EAGAIN 的命令。

[^tn-admin-order]: **译注**　原文此处未区分同一队列与不同队列。按第 {numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-administration-virtqueues>` 节的设备要求，设备必须按入队顺序处理同一管理 virtqueue 上的命令，不同管理 virtqueue 上的命令则可以无序处理。

[^tn-init-length]: **译注**　原文未明确“64 位的整数倍”修饰的是驱动提供的设备可写部分的长度，还是设备实际初始化的长度。上文建议按结构长度与缓冲区长度中的较小值初始化。下文要求驱动提供的两部分长度均为 64 位的整数倍，并明确驱动不得假定设备已初始化整个可写部分。

[^tn-supply]: **译注**　本条列在驱动要求下，原文却写作“The device MUST supply”，其中的“device”疑应为“driver”（驱动）。

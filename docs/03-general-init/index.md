(sec:general-initialization-and-device-operation)=
# 通用初始化与设备操作

本章先概述设备初始化流程，再介绍设备的相关细节以及各步骤的具体执行方式。阅读本章时，最好同时参阅相应的总线章节，了解如何与特定设备通信。

(sec:general-initialization-and-device-operation-device-initialization)=
## 设备初始化

(drivernormative:general-initialization-and-device-operation-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

驱动**必须**按以下顺序初始化设备：

1. 复位设备。

2. 设置 ACKNOWLEDGE 状态位：客户机操作系统已发现该设备。

3. 设置 DRIVER 状态位：客户机操作系统知道如何驱动该设备。

4. (itm:general-initialization-and-device-operation-device-initialization-read-feature-bits)=
   读取设备特性位，并将操作系统和驱动所能理解的特性位子集写入设备。在此步骤中，驱动**可以**读取（但**不得**写入）设备特定配置字段，以便在接受该设备之前确认自己能够支持它。

5. (itm:general-initialization-and-device-operation-device-initialization-set-features-ok)=
   设置 FEATURES_OK 状态位。在此步骤之后，驱动**不得**再接受新的特性位。

6. (itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok)=
   重新读取 `device status`，确认 FEATURES_OK 位仍处于置位状态。否则，说明设备不支持驱动所选的特性子集，该设备不可用。

7. (itm:general-initialization-and-device-operation-device-initialization-device-specific-setup)=
   执行设备特定的设置，包括发现该设备的 virtqueue、执行可选的总线特定设置、读取并可能写入设备的 virtio 配置空间，以及填充 virtqueue。

8. (itm:general-initialization-and-device-operation-device-initialization-set-driver-ok)=
   设置 DRIVER_OK 状态位。此时设备即处于“就绪可用”（live）状态。

若上述任一步骤出现无法恢复的错误，驱动**应当**设置 FAILED 状态位，表示已放弃该设备（如有需要，之后可以复位设备重新开始）。在这种情况下，驱动**不得**继续初始化。

在设置 DRIVER_OK 之前，驱动**不得**向设备发送任何可用缓冲区通知。

(sec:general-initialization-and-device-operation-device-initialization-legacy-interface-device-initialization)=
### 传统接口：设备初始化

传统设备不支持 FEATURES_OK 状态位，因此没有合适的方式表明自己不支持某些特性组合。传统设备也没有明确的机制来结束特性协商，直到首次使用时才最终确定所协商的特性。因此，无法引入会彻底改变设备初始操作方式的特性。

传统驱动常常在设置 DRIVER_OK 位之前就开始使用设备，有时甚至还未向设备写入特性位。

这些实现省略了步骤 {ref}`5 <itm:general-initialization-and-device-operation-device-initialization-set-features-ok>` 和 {ref}`6 <itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok>`，执行时也没有严格区分步骤 {ref}`4 <itm:general-initialization-and-device-operation-device-initialization-read-feature-bits>`、{ref}`7 <itm:general-initialization-and-device-operation-device-initialization-device-specific-setup>` 和 {ref}`8 <itm:general-initialization-and-device-operation-device-initialization-set-driver-ok>`。

因此，在使用传统接口时：

- 过渡驱动**必须**按照 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>` 所述执行初始化序列，但省略步骤 {ref}`5 <itm:general-initialization-and-device-operation-device-initialization-set-features-ok>` 和 {ref}`6 <itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok>`。

- 过渡设备**必须**支持驱动在步骤 {ref}`4 <itm:general-initialization-and-device-operation-device-initialization-read-feature-bits>` 之前写入设备配置字段。

- 过渡设备**必须**支持驱动在步骤 {ref}`8 <itm:general-initialization-and-device-operation-device-initialization-set-driver-ok>` 之前使用该设备。

(sec:general-initialization-and-device-operation-device-operation)=
## 设备操作

设备运行时，设备配置空间中的每个字段都可以由驱动或设备修改。[^tn-config-access]

只要配置变更由设备触发，驱动就会收到通知。这使驱动可以缓存设备配置，除非收到通知，否则无需进行开销高昂的配置读取。

(sec:general-initialization-and-device-operation-device-operation-notification-of-device-configuration-changes)=
### 设备配置变更通知

如果设备特定配置可以更改，设备就会在该配置发生变化时发送配置变更通知。

此外，设备设置 DEVICE_NEEDS_RESET 也会触发该通知（参见第 {numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-device-status-field>` 节）。[^tn-config-notification]

(sec:general-initialization-and-device-operation-device-cleanup)=
## 设备清理

驱动设置 DRIVER_OK 状态位后，该设备所有已配置的 virtqueue 均被视为就绪可用。设备一旦复位，其任何 virtqueue 都不再就绪可用。

(drivernormative:general-initialization-and-device-operation-device-cleanup)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备清理

对于就绪可用的 virtqueue，驱动**不得**修改已暴露的缓冲区所对应的 virtqueue 条目。已暴露的缓冲区是指已提供给设备、但尚未被设备标记为已用的缓冲区。

因此，驱动**必须**先确保 virtqueue 不再就绪可用（通过复位设备），才能移除已暴露的缓冲区。[^tn-queue-reset]

(sec:general-initialization-and-device-operation-device-suspend)=
## 设备挂起

若已协商 VIRTIO_F_SUSPEND，驱动可以将 `device status` 中的 SUSPEND 位设为 1 来挂起设备。设备完成挂起后会将 DRIVER_OK 位清零。

若设备已挂起，驱动可以将 `device status` 中的 DRIVER_OK 位设为 1 来恢复设备运行。设备恢复运行后会将 SUSPEND 位清零。

(drivernormative:general-initialization-and-device-operation-device-suspend)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备挂起

若 DRIVER_OK 未置位，或未协商 VIRTIO_F_SUSPEND，驱动**不应当**设置 SUSPEND 位。

驱动一旦将 `device status` 中的 SUSPEND 位设为 1：

- 驱动**必须**重新读取 `device status`，检查 SUSPEND 位是否为 1、DRIVER_OK 位是否为 0，以确认设备是否已挂起。

- 驱动**不得**再向设备提供任何可用缓冲区。

- 驱动**不得**为任何 virtqueue 发送通知。

- 除 `device status`（若其属于配置空间）外，驱动**不得**对设备配置空间做任何更改。

设备挂起后，驱动一旦将 `device status` 中的 DRIVER_OK 位设为 1，就**必须**等到 `device status` 中的 SUSPEND 位变为 0 且 `device_status` 中的 DRIVER_OK 位变为 1，才能执行任何常规操作。[^tn-status-name]

(devicenormative:general-initialization-and-device-operation-device-suspend)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备挂起

若设备尚未按 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>` 中的流程完成初始化，设备**必须**忽略驱动对 SUSPEND 位的任何操作。

设备挂起期间**应当**忽略对其配置空间的任何写访问，`device status`（若其属于配置空间）除外。

设备挂起期间**不得**为任何 virtqueue 发送通知、访问任何 virtqueue，或修改其配置空间中的任何字段。

若挂起期间配置空间发生变化，设备**不得**发送任何配置变更通知，而**必须**在恢复运行时发送该通知。

若驱动将 `device status` 中的 SUSPEND 位设为 1，设备**必须**将自身挂起，或在挂起失败时将 `device status` 中的 DEVICE_NEEDS_RESET 位设为 1。[^tn-suspend-init]

若设备已挂起，且驱动将 `device status` 中的 DRIVER_OK 位设为 1 以恢复设备运行，设备**必须**恢复正常运行，或在恢复失败时将 `device status` 中的 DEVICE_NEEDS_RESET 位设为 1。

驱动将 SUSPEND 位设为 1 后，设备**应当**在 `device status` 显示 SUSPEND 位为 1、DRIVER_OK 位为 0 之前执行以下操作：

- 不再从任何 virtqueue 中消费缓冲区。

- 等待所有正在处理的缓冲区都被标记为已用。

- 向驱动发送已用缓冲区通知。

[^tn-config-access]: **译注**　原文此处未说明各设备对字段修改的限制。例如，第 {numref}`{number} <drivernormative:device-types-network-device-device-configuration-layout>` 节禁止驱动写入网络设备的任何配置字段，第 {numref}`{number} <devicenormative:device-types-network-device-device-configuration-layout>` 节也禁止设备修改已设定的 `mtu` 字段。

[^tn-config-notification]: **译注**　原文所引的{ref}`设备要求 <sec:basic-facilities-of-a-virtio-device-device-status-field-deviceneedsreset>`规定，若 DRIVER_OK 已置位，设备在设置 DEVICE_NEEDS_RESET 后必须通知驱动。另据第 {numref}`{number} <devicenormative:general-initialization-and-device-operation-device-suspend>` 节，挂起期间发生的配置变更要等到设备恢复运行时才通知驱动。

[^tn-queue-reset]: **译注**　原文此处只提到复位整个设备。第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>` 节还规定，若已协商 VIRTIO_F_RING_RESET，驱动可以单独复位某个 virtqueue。在确认该队列复位成功后，驱动可以释放与该队列关联的任何资源。

[^tn-status-name]: **译注**　原文在同一句中先后使用 `device status` 和 `device_status`，按上下文均指设备状态字段。PCI 通用配置结构中的字段名为 `device_status`，而 MMIO 中对应的寄存器名为 `Status`。

[^tn-suspend-init]: **译注**　本节开头要求尚未完成初始化的设备忽略驱动对 SUSPEND 位的任何操作。原文此处未明确说明挂起或设置 DEVICE_NEEDS_RESET 的要求是否仅适用于已完成初始化的设备。

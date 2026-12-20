(sec:general-initialization-and-device-operation)=
# 通用初始化与设备操作

本章先概述设备初始化，再展开设备细节以及每一步的具体执行方式。阅读本章时，最好同时参阅相应的总线章节，其中描述了如何与特定设备通信。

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
   重新读取 `device status`，确认 FEATURES_OK 位仍处于置位状态；否则说明设备不支持我们所选的特性子集，该设备不可用。

7. (itm:general-initialization-and-device-operation-device-initialization-device-specific-setup)=
   执行设备特定的设置，包括发现该设备的 virtqueue、可选的按总线进行的设置、读取并可能写入设备的 virtio 配置空间，以及填充 virtqueue。

8. (itm:general-initialization-and-device-operation-device-initialization-set-driver-ok)=
   设置 DRIVER_OK 状态位。此时设备即处于“就绪可用”（live）状态。

若上述任一步骤出现无法恢复的错误，驱动**应当**设置 FAILED 状态位，表示已放弃该设备（如有需要，之后可以复位设备重新开始）。在这种情况下，驱动**不得**继续初始化。

在设置 DRIVER_OK 之前，驱动**不得**向设备发送任何可用缓冲区通知。

(sec:general-initialization-and-device-operation-device-initialization-legacy-interface-device-initialization)=
### 传统接口：设备初始化

传统设备不支持 FEATURES_OK 状态位，因此无法以优雅的方式表明自己不支持某些特性组合。它们也未提供明确的机制来结束特性协商，这意味着设备直到首次使用时才最终确定特性，因此无法引入会彻底改变设备初始操作方式的特性。

传统驱动的实现常常在设置 DRIVER_OK 位之前就使用设备，有时甚至早于向设备写入特性位。

结果是省略了步骤 {ref}`5 <itm:general-initialization-and-device-operation-device-initialization-set-features-ok>` 和 {ref}`6 <itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok>`，并把步骤 {ref}`4 <itm:general-initialization-and-device-operation-device-initialization-read-feature-bits>`、{ref}`7 <itm:general-initialization-and-device-operation-device-initialization-device-specific-setup>` 和 {ref}`8 <itm:general-initialization-and-device-operation-device-initialization-set-driver-ok>` 合并执行。

因此，在使用传统接口时：

- 过渡驱动**必须**按照 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>` 所述执行初始化序列，但省略步骤 {ref}`5 <itm:general-initialization-and-device-operation-device-initialization-set-features-ok>` 和 {ref}`6 <itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok>`。

- 过渡设备**必须**支持驱动在步骤 {ref}`4 <itm:general-initialization-and-device-operation-device-initialization-read-feature-bits>` 之前写入设备配置字段。

- 过渡设备**必须**支持驱动在步骤 {ref}`8 <itm:general-initialization-and-device-operation-device-initialization-set-driver-ok>` 之前使用该设备。

(sec:general-initialization-and-device-operation-device-operation)=
## 设备操作

在操作设备时，设备配置空间中的每个字段都可以由驱动或设备修改。

只要配置变更由设备触发，驱动就会收到通知。这使驱动可以缓存设备配置，除非收到通知，否则无需进行开销高昂的配置读取。

(sec:general-initialization-and-device-operation-device-operation-notification-of-device-configuration-changes)=
### 设备配置变更通知

对于设备特定配置信息可能发生变化的设备，当设备特定配置发生变更时，会发送配置变更通知。

此外，设备设置 DEVICE_NEEDS_RESET 也会触发该通知（参见 {ref}`DEVICENEEDSRESET <sec:basic-facilities-of-a-virtio-device-device-status-field-deviceneedsreset>`）。

(sec:general-initialization-and-device-operation-device-cleanup)=
## 设备清理

驱动设置 DRIVER_OK 状态位后，该设备所有已配置的 virtqueue 均被视为就绪可用。设备一旦复位，其任何 virtqueue 都不再就绪可用。

(drivernormative:general-initialization-and-device-operation-device-cleanup)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备清理

对于就绪可用的 virtqueue，驱动**不得**修改已暴露缓冲区对应的 virtqueue 条目；已暴露缓冲区指已提供给设备、但尚未被设备使用的缓冲区。

因此，驱动**必须**先确保 virtqueue 不再就绪可用（通过复位设备），才能移除已暴露的缓冲区。

(sec:general-initialization-and-device-operation-device-suspend)=
## 设备挂起

若已协商 VIRTIO_F_SUSPEND，驱动便可以将 `device status` 中的 SUSPEND 位置为 1 来挂起设备；设备完成挂起后会将 DRIVER_OK 位置为 0。

若设备已被挂起，驱动可以将 `device status` 中的 DRIVER_OK 位置为 1 来恢复设备运行；设备恢复运行后会将 SUSPEND 位置为 0。

(drivernormative:general-initialization-and-device-operation-device-suspend)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备挂起

若 DRIVER_OK 未置位，或未协商 VIRTIO_F_SUSPEND，驱动**不应当**设置 SUSPEND 位。

驱动一旦将 `device status` 中的 SUSPEND 位置为 1：

- 驱动**必须**重新读取 `device status` 以确认设备是否已挂起，即检查 SUSPEND 位是否已置为 1、DRIVER_OK 位是否已置为 0。

- 驱动**不得**再向设备提供任何可用缓冲区。

- 驱动**不得**为任何 virtqueue 发送通知。

- 除 `device status`（若其属于配置空间）外，驱动**不得**对设备配置空间做任何更改。

设备挂起后，驱动将 `device status` 中的 DRIVER_OK 位置为 1 时，**必须**先等待 `device status` 中的 SUSPEND 位变为 0、`device_status` 中的 DRIVER_OK 位变为 1，才能执行任何常规操作。

(devicenormative:general-initialization-and-device-operation-device-suspend)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备挂起

若设备尚未按 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>` 中的流程完成初始化，设备**必须**忽略驱动对 SUSPEND 位的任何操作。

设备挂起期间**应当**忽略对其配置空间的任何写访问，`device status`（若其属于配置空间）除外。

设备挂起期间**不得**为任何 virtqueue 发送通知、访问任何 virtqueue，或修改其配置空间中的任何字段。

若挂起期间配置空间发生变化，设备**不得**发送任何配置变更通知，而**必须**在恢复运行时发送该通知。

若驱动将 `device status` 中的 SUSPEND 位置为 1，设备**必须**将自身挂起，或在挂起失败时将 `device status` 中的 DEVICE_NEEDS_RESET 位置为 1。

若设备已被挂起，且驱动通过将 `device status` 中的 DRIVER_OK 位置为 1 来恢复设备运行，设备**必须**恢复正常运行，或在恢复失败时将 `device status` 中的 DEVICE_NEEDS_RESET 位置为 1。

驱动将 SUSPEND 位置为 1 后，设备**应当**先执行以下操作，再在 `device status` 中显示 SUSPEND 位为 1、DRIVER_OK 位为 0：

- 停止继续消费任何 virtqueue 中的缓冲区。

- 等待所有正在处理的缓冲区都变为已用。

- 向驱动发送已用缓冲区通知。
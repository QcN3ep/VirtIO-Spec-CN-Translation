(sec:general-initialization-and-device-operation)=
# 通用初始化与设备操作

本章先概览设备初始化，再展开设备本身以及每一步具体如何执行的细节。
阅读本章时，最好同时参考描述如何与特定设备通信的总线相关章节。

(sec:general-initialization-and-device-operation-device-initialization)=
## 设备初始化

(drivernormative:general-initialization-and-device-operation-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

驱动**必须**按以下顺序初始化设备：

1. 复位设备。

2. 置位 ACKNOWLEDGE 状态位：客户机操作系统已发现该设备。

3. 置位 DRIVER 状态位：客户机操作系统知道如何驱动该设备。

4. (itm:general-initialization-and-device-operation-device-initialization-read-feature-bits)=
   读取设备特性位，并将操作系统和驱动所能理解的特性位子集写入设备。在此步骤中，
      驱动**可以**读取（但**不得**写入）设备特定配置字段，以便在接受该设备之前确认自己能够支持它。

5. (itm:general-initialization-and-device-operation-device-initialization-set-features-ok)=
   置位 FEATURES_OK 状态位。在此步骤之后，驱动**不得**再接受新的特性位。

6. (itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok)=
   重新读取 `device status`，确认 FEATURES_OK 位仍处于置位状态：否则说明设备不支持我们选择的
      特性子集，该设备不可用。

7. (itm:general-initialization-and-device-operation-device-initialization-device-specific-setup)=
   执行设备特定的设置，包括发现该设备的 virtqueue、可选的按总线进行的设置、
      读取并可能写入设备的 virtio 配置空间，以及填充 virtqueue。

8. (itm:general-initialization-and-device-operation-device-initialization-set-driver-ok)=
   置位 DRIVER_OK 状态位。此时设备即处于“就绪可用”（live）状态。

若上述任一步骤出现无法恢复的错误，驱动**应当**置位 FAILED 状态位，表示已放弃该设备
（如有需要，之后可以复位设备重新开始）。在这种情况下，驱动**不得**继续初始化。

在置位 DRIVER_OK 之前，驱动**不得**向设备发送任何缓冲区可用通知。

(sec:general-initialization-and-device-operation-device-initialization-legacy-interface-device-initialization)=
### 传统接口：设备初始化

传统设备不支持 FEATURES_OK 状态位，因此设备没有一种优雅的方式来表明自己不支持的特性组合。
它们也没有提供明确的机制来结束特性协商，这意味着设备在首次使用时才最终确定特性，
从而无法引入会彻底改变设备初始操作方式的特性。

传统驱动的实现常常在置位 DRIVER_OK 之前就使用设备，有时甚至是在把特性位写入设备之前。

其结果就是省略了步骤 {ref}`5 <itm:general-initialization-and-device-operation-device-initialization-set-features-ok>` 和
{ref}`6 <itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok>`，并把步骤
{ref}`4 <itm:general-initialization-and-device-operation-device-initialization-read-feature-bits>`、
{ref}`7 <itm:general-initialization-and-device-operation-device-initialization-device-specific-setup>` 和 {ref}`8 <itm:general-initialization-and-device-operation-device-initialization-set-driver-ok>`
混为一谈。

因此，在使用传统接口时：

- 过渡驱动**必须**按照 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>`
  所述执行初始化序列，但省略步骤 {ref}`5 <itm:general-initialization-and-device-operation-device-initialization-set-features-ok>` 和
  {ref}`6 <itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok>`。

- 过渡设备**必须**支持驱动在步骤 {ref}`4 <itm:general-initialization-and-device-operation-device-initialization-read-feature-bits>` 之前
  写入设备配置字段。

- 过渡设备**必须**支持驱动在步骤 {ref}`8 <itm:general-initialization-and-device-operation-device-initialization-set-driver-ok>` 之前
  使用该设备。

(sec:general-initialization-and-device-operation-device-operation)=
## 设备操作

在操作设备时，设备配置空间中的每个字段都可以由驱动或设备修改。

无论何时，只要这类配置变更是由设备触发的，驱动都会收到通知。这使得驱动可以缓存设备配置，
除非收到通知，否则不必进行昂贵的配置读取。

(sec:general-initialization-and-device-operation-device-operation-notification-of-device-configuration-changes)=
### 设备配置变更通知

对于设备特定配置信息可能发生变化的设备，当设备特定配置发生变更时，会发送配置变更通知。

此外，该通知也可由设备置位 DEVICE_NEEDS_RESET 来触发（参见 {ref}`DEVICENEEDSRESET <sec:basic-facilities-of-a-virtio-device-device-status-field-deviceneedsreset>`）。

(sec:general-initialization-and-device-operation-device-cleanup)=
## 设备清理

一旦驱动置位 DRIVER_OK 状态位，该设备所有已配置的 virtqueue 都被视为就绪可用。
设备被复位之后，它的任何 virtqueue 都不再处于就绪可用状态。

(drivernormative:general-initialization-and-device-operation-device-cleanup)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备清理

对于处于就绪可用状态的 virtqueue，驱动**不得**修改已暴露缓冲区的 virtqueue 条目，
即那些已经提供给设备（且尚未被设备使用）的缓冲区。

因此，驱动在移除已暴露的缓冲区之前，**必须**确保该 virtqueue 不再处于就绪可用状态（通过复位设备）。

(sec:general-initialization-and-device-operation-device-suspend)=
## 设备挂起

若已协商 VIRTIO_F_SUSPEND，驱动即有权将 `device status` 中的 SUSPEND 位置为 1 来挂起设备，
设备在挂起完成后会将 DRIVER_OK 位置为 0。

若设备已被挂起，驱动可以将 `device status` 中的 DRIVER_OK 位置为 1 来恢复设备运行，
设备在恢复运行后会将 SUSPEND 位置为 0。

(drivernormative:general-initialization-and-device-operation-device-suspend)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备挂起

若 DRIVER_OK 未置位，或未协商 VIRTIO_F_SUSPEND，驱动**不应当**置位 SUSPEND 位。

驱动一旦将 `device status` 中的 SUSPEND 位置为 1：

- 驱动**必须**通过重新读取 `device status` 来确认设备是否已挂起，即检查 SUSPEND 位是否已置为 1、
  DRIVER_OK 位是否已置为 0。

- 驱动**不得**再向设备提供任何缓冲区。

- 驱动**不得**为任何 virtqueue 发送通知。

- 驱动**不得**对设备配置空间做任何更改，但 `device status` 本身属于配置空间时除外。

设备已挂起后，驱动一旦将 `device status` 中的 DRIVER_OK 位置为 1，
在执行任何常规操作之前，驱动**必须**等待 `device status` 中的 SUSPEND 位变为 0、
`device status` 中的 DRIVER_OK 位变为 1。

(devicenormative:general-initialization-and-device-operation-device-suspend)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备挂起

若设备尚未按 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>` 中的流程
完成初始化，设备**必须**忽略驱动对 SUSPEND 位的任何操作。

设备处于挂起状态时，**应当**忽略对其配置空间的任何写访问，但 `device status` 本身属于配置空间时除外。

设备处于挂起状态时，**不得**为任何 virtqueue 发送通知、访问任何 virtqueue，
或修改其配置空间中的任何字段。

若在挂起期间配置空间发生变化，设备**不得**发送任何配置变更通知，
而**必须**在恢复运行时发送该通知。

若驱动将 `device status` 中的 SUSPEND 位置为 1，设备**必须**将自己挂起，
或在挂起失败时把 `device status` 中的 DEVICE_NEEDS_RESET 位置为 1。

若设备已被挂起，且驱动通过将 `device status` 中的 DRIVER_OK 位置为 1 来恢复设备运行，
设备**必须**恢复正常运行，或在恢复失败时把 `device status` 中的 DEVICE_NEEDS_RESET 位置为 1。

当驱动将 SUSPEND 位置为 1 时，设备**应当**在 `device status` 中呈现 SUSPEND 位为 1、
DRIVER_OK 位为 0 之前，执行以下操作：

- 停止继续消费任何 virtqueue 的缓冲区。

- 等待正在处理的所有缓冲区都已被使用。

- 向驱动发送已用缓冲区通知。

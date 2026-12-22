(sec:basic-facilities-of-a-virtio-device-device-status-field)=
# `Device Status` 字段

驱动程序初始化设备时，遵循 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>` 中规定的步骤顺序。

`device status` 字段以一种简单的底层方式，指示该序列中已完成的步骤。最直观的理解方式，是把它想象成接在控制台上、用来指示各设备状态的交通信号灯。下列状态位按通常的置位顺序列出。[^tn-status-order]

ACKNOWLEDGE (1)
: 表示客户机操作系统已发现该设备，并将其识别为有效的 virtio 设备。

DRIVER (2)
: 表示客户机操作系统知道如何驱动该设备。

  ::::{note}
  在设置此位之前，可能会有相当长（甚至无限）的延迟。例如，在 Linux 下，驱动可以是可加载模块。
  ::::

DRIVER_OK (4)
: 表示驱动已完成设置，可以驱动该设备。

FEATURES_OK (8)
: 表示驱动已确认其所能理解的全部特性，特性协商已完成。

SUSPEND (16)
: 若已协商 VIRTIO_F_SUSPEND，则表示设备已被驱动挂起。

DEVICE_NEEDS_RESET (64)
: 表示设备遇到了无法从中恢复的错误。

FAILED (128)
: 表示客户机中出现了问题，并已放弃该设备。这可能是内部错误，或者驱动出于某种原因不认可该设备，甚至是设备运行期间的致命错误。

`device status` 字段的初始值为 0，设备复位时会将其重新初始化为 0。

(drivernormative:basic-facilities-of-a-virtio-device-device-status-field)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：Device Status 字段

驱动**必须**更新 `device status`，为 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>` 中规定的驱动初始化序列里已完成的步骤设置相应的位。驱动**不得**清除 `device status` 位。如果驱动设置了 FAILED 位，则**必须**在尝试重新初始化之前先复位设备。

如果 DEVICE_NEEDS_RESET 已置位，驱动**不应当**依赖设备操作能够完成。

::::{note}
例如，如果 DEVICE_NEEDS_RESET 已置位，驱动不能假定在途请求一定会完成，也不能假定它们尚未完成。良好的实现会尝试发起复位以恢复。
::::

(devicenormative:basic-facilities-of-a-virtio-device-device-status-field)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：Device Status 字段

在 DRIVER_OK 置位之前，设备**不得**消费缓冲区或向驱动发送任何已用缓冲区通知。

(sec:basic-facilities-of-a-virtio-device-device-status-field-deviceneedsreset)=
当设备进入需要复位的错误状态时，设备**应当**设置 DEVICE_NEEDS_RESET。如果 DRIVER_OK 已置位，设备在设置 DEVICE_NEEDS_RESET 之后，**必须**向驱动发送设备配置变更通知。

[^tn-status-order]: **译注**　原文将 DRIVER_OK 列在 FEATURES_OK 之前。按第 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>` 节的初始化流程，使用非传统接口的驱动先设置并确认 FEATURES_OK，再设置 DRIVER_OK。

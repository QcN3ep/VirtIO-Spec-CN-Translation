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
## Device Operation

When operating the device, each field in the device configuration
space can be changed by either the driver or the device.

Whenever such a configuration change is triggered by the device,
driver is notified. This makes it possible for drivers to
cache device configuration, avoiding expensive configuration
reads unless notified.

(sec:general-initialization-and-device-operation-device-operation-notification-of-device-configuration-changes)=
### Notification of Device Configuration Changes

For devices where the device-specific configuration information can be
changed, a configuration change notification is sent when a
device-specific configuration change occurs.

In addition, this notification is triggered by the device setting
DEVICE_NEEDS_RESET (see {ref}`DEVICENEEDSRESET <sec:basic-facilities-of-a-virtio-device-device-status-field-deviceneedsreset>`).

(sec:general-initialization-and-device-operation-device-cleanup)=
## Device Cleanup

Once the driver has set the DRIVER_OK status bit, all the configured
virtqueue of the device are considered live.  None of the virtqueues
of a device are live once the device has been reset.

(drivernormative:general-initialization-and-device-operation-device-cleanup)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Cleanup

A driver MUST NOT alter virtqueue entries for exposed buffers,
i.e., buffers which have been
made available to the device (and not been used by the device)
of a live virtqueue.

Thus a driver MUST ensure a virtqueue isn't live (by device reset) before removing exposed buffers.

(sec:general-initialization-and-device-operation-device-suspend)=
## Device Suspend

If VIRTIO_F_SUSPEND is negotiated, the driver is eligible to suspend the device by setting the SUSPEND bit in `device status` to 1, and the device sets the DRIVER_OK bit to 0 once it has been suspended.

If the device has been suspended, the driver can resume the device running by setting the DRIVER_OK bit in `device status` to 1, and the device sets the SUSPEND bit to 0 once it resumes running.

(drivernormative:general-initialization-and-device-operation-device-suspend)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Suspend

The driver SHOULD NOT set SUSPEND bit if DRIVER_OK is not set or VIRTIO_F_SUSPEND is not negotiated.

Once the driver sets SUSPEND bit in `device status` to 1:

- The driver MUST verify whether the device has been suspended by re-reading `device status`, examining whether the SUSPEND bit is set to 1 and the DRIVER_OK bit is set to 0.

- The driver MUST NOT make any more buffers available to the device.

- The driver MUST NOT send notifications for any virtqueues.

- The driver MUST NOT make any changes to Device Configuration Space except for `device status` if it is part of the Configuration Space.

When the device has been suspended, once the driver sets DRIVER_OK bit in `device status` to 1,
the driver MUST wait for the SUSPEND bit in `device status` to turn 0 and the DRIVER_OK bit in `device_status` to turn 1
before any normal operations."

(devicenormative:general-initialization-and-device-operation-device-suspend)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Suspend

The device MUST ignore any operations on the SUSPEND bit from the driver if the device has not been completely initialized by the procedures in {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>`

The device SHOULD ignore any write access to its Configuration Space while
suspended, except for `device status` if it is part of the Configuration Space.

A device MUST NOT send any notifications for any virtqueues,
access any virtqueues, or modify any fields in
its Configuration Space while suspended.

If changes occur in the Configuration Space during suspended period,
the device MUST NOT send any configuration change notifications.
Instead, the device MUST send the notification when it resumes running.

If the driver sets the SUSPEND bit in `device status` to 1,
the device MUST either suspend itself or set the DEVICE_NEEDS_RESET bit in `device status` to 1 when it fails to suspend.

If the device has been suspended and the driver resumes the device running by setting the DRIVER_OK bit in `device status` to 1,
the device MUST either resume normal operation or set the DEVICE_NEEDS_RESET bit in `device status` to 1 when it fails to resume.

When the driver sets the SUSPEND bit to 1,
the device SHOULD perform the following actions before presenting the SUSPEND bit as 1 and DRIVER_OK bit as 0 in the `device status`:

- Stop consuming more buffers of any virtqueues.

- Wait until all buffers that are being processed have been used.

- Send used buffer notifications to the driver.

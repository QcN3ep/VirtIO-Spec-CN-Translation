(sec:basic-facilities-of-a-virtio-device-device-reset)=
# 设备复位

驱动可能在多种时机想要发起设备复位；特别地，在设备初始化和设备清理期间必须执行复位。

驱动发起复位所用的机制是传输方式特定的。

(devicenormative:basic-facilities-of-a-virtio-device-device-reset)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：设备复位

设备在收到复位后**必须**将 `device status` 重新初始化为 0。

设备将 `device status` 重新初始化为 0 以指示复位完成后，在驱动重新初始化设备之前，**不得**发送通知或与队列交互。

(drivernormative:basic-facilities-of-a-virtio-device-device-reset)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：设备复位

驱动读取到 `device status` 为 0 时，**应当**认为自己发起的复位已完成。
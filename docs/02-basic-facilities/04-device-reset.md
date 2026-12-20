(sec:basic-facilities-of-a-virtio-device-device-reset)=
# 设备复位

驱动可能会在不同时机发起设备复位；尤其是在设备初始化和设备清理期间，驱动必须这样做。

驱动发起复位的机制由传输方式决定。

(devicenormative:basic-facilities-of-a-virtio-device-device-reset)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：设备复位

设备在收到复位后**必须**将 `device status` 重新初始化为 0。

设备把 `device status` 重新初始化为 0，表示复位已经完成；此后在驱动重新初始化设备之前，**不得**发送通知，也不得与队列交互。

(drivernormative:basic-facilities-of-a-virtio-device-device-reset)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：设备复位

驱动读取到 `device status` 为 0 时，**应当**认为自己发起的复位已完成。
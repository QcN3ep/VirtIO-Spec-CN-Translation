(sec:device-types-entropy-device)=
# 熵设备

virtio 熵设备向客户机提供高质量的随机数据。

(sec:device-types-entropy-device-device-id)=
## 设备 ID

4

(sec:device-types-entropy-device-virtqueues)=
## virtqueue

- 0：requestq

(sec:device-types-entropy-device-feature-bits)=
## 特性位

目前没有定义。

(sec:device-types-entropy-device-device-configuration-layout)=
## 设备配置布局

目前没有定义。

(sec:device-types-entropy-device-device-initialization)=
## 设备初始化

1. 初始化 virtqueue。

(sec:device-types-entropy-device-device-operation)=
## 设备操作

当驱动需要随机字节时，它将一个或多个缓冲区的描述符放入队列。设备会用随机数据将缓冲区完全填满。[^tn-buffer-length]

(drivernormative:device-types-entropy-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**不得**将设备可读的缓冲区放入该队列。

驱动**必须**检查设备写入的长度，以确定收到了多少随机字节。

(devicenormative:device-types-entropy-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

设备**必须**向缓冲区写入一个或多个随机字节，但**可以**不使用缓冲区的全部长度。

[^tn-buffer-length]: **译注**　原文此处说设备会将缓冲区完全填满，但下文的设备要求允许设备只写入部分缓冲区。驱动要求明确规定，驱动须检查设备实际写入的长度，才能确定收到的随机字节数。
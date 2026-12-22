(sec:basic-facilities-of-a-virtio-device)=
# Virtio 设备的基本设施

virtio 设备通过总线特定的方式发现和识别（参见各总线对应的章节：{numref}`{number} {name} <sec:virtio-transport-options-virtio-over-pci-bus>`、{numref}`{number} {name} <sec:virtio-transport-options-virtio-over-mmio>` 和 {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-channel-i-o>`）。每个设备由以下几部分组成：

- 设备状态字段

- 特性位

- 通知

- 设备配置空间

- 一个或多个 virtqueue（虚拟队列）[^tn-queue-count]

```{toctree}
:maxdepth: 1

01-device-status
02-feature-bits
03-notifications
04-device-reset
05-device-config
06-virtqueues
07-split-virtqueues
08-packed-virtqueues
09-driver-notifications
10-shared-memory
11-exporting-objects
12-device-groups
13-admin-virtqueues
14-device-parts
```

[^tn-queue-count]: **译注**　原文在此写作“一个或多个”，在第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues>` 节则写作“零个或多个”。

(sec:creating-new-transports)=
# 创建新传输方式

设备和驱动可以通过 PCI、MMIO、通道 I/O 等多种传输方式通信。传输方式决定了设备与驱动之间交互的许多细节，包括设备发现、能力交换、中断处理和数据传输。例如，在主机/客户机架构中，主机可以通过虚拟 PCI 总线向客户机暴露一个设备，客户机则使用 PCI 设备驱动与该设备交互。

本节概述传输方式必须满足的各项要求。

1. 为设备提供实现配置空间的机制。
2. 让驱动能够识别设备类型。
3. 让驱动能够读取设备的 FEATURES_OK 和 DEVICE_NEEDS_RESET 状态位。
4. 让驱动能够修改设备状态。
5. 让驱动能够读取和修改设备的特性位。[^tn-transport-features]
6. 允许设备实现一个或多个 virtqueue。virtqueue 的数量由设备决定，传输方式不作规定。
7. 让驱动能够将 virtqueue 的配置及其在内存中的位置告知设备。
8. 让设备能够向驱动发送设备通知，例如已用缓冲区通知。
9. 让驱动能够向设备发送驱动通知，例如可用缓冲区通知。
10. 让驱动能够发起设备复位。

[^tn-transport-features]: **译注**　原文写作“read and modify the device's feature bits”。根据第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-feature-bits>` 节，驱动读取设备提供的特性，再将自己接受的子集告知设备。例如在 PCI 上，驱动读取 `device_feature`，将接受的特性写入 `driver_feature`。

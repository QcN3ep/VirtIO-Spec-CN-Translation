(sec:reserved-feature-bits)=
# 保留特性位

目前已定义以下与设备类型无关的特性位：

VIRTIO_F_INDIRECT_DESC (28)
: 协商此特性表示驱动可以使用设置了 VIRTQ_DESC_F_INDIRECT 标志的描述符，如 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors>` 和 {numref}`{number} {name} <sec:packed-virtqueues-indirect-flag-scatter-gather-support>` 所述。

VIRTIO_F_EVENT_IDX (29)
: 此特性启用 `used_event` 和 `avail_event` 字段，如 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression>`、{numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring>` 和 {numref}`{number} <sec:packed-virtqueues-driver-and-device-event-suppression>` 所述。[^tn-event-idx]

VIRTIO_F_VERSION_1 (32)
: 这表示符合本规范，提供了一种检测传统设备或驱动的简便方法。

VIRTIO_F_ACCESS_PLATFORM (33)
: 此特性表示设备可以用于这样一类平台：设备对内存中数据的访问受到限制和/或经过转换。例如，设备可能位于某个 IOMMU 之后，该 IOMMU 将来自设备的总线地址转换为内存中的物理地址；设备可能被限制为只能访问某些内存地址；或者可能需要缓存刷新等特殊命令，才能将内存中的数据与设备同步。访问实际上是否受限或经过转换，由平台特定的方式描述。若此特性位为 0，则设备对提供给它的内存地址的访问权限与驱动相同。特别地，设备将始终使用与驱动所用地址一致的物理地址（通常指 CPU 使用的物理地址），而不做进一步转换，并且可以访问驱动提供给它的任何地址。此位为 0 时，会覆盖平台特定描述中关于设备访问是否以任何方式受限或经过转换的说明，例如是否存在 IOMMU。

VIRTIO_F_RING_PACKED (34)
: 此特性表示支持 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-packed-virtqueues>` 所述的紧凑式 virtqueue 布局。

VIRTIO_F_IN_ORDER (35)
: 此特性表示设备按照缓冲区变为可用的顺序使用所有缓冲区。

VIRTIO_F_ORDER_PLATFORM (36)
: 此特性表示驱动和设备的内存访问按照平台所描述的方式排序。

  协商了此特性位后，如果驱动和设备的内存访问之间有特定的先后顺序要求，驱动就需要遵循平台为这类设备规定的排序规则，并使用相应的内存屏障。例如，对于硬件 PCI 设备，驱动需要使用适用于 PCI 传输的内存屏障。

  如果未协商此特性位，则可以假定设备和驱动均由软件实现，运行在对称多处理（SMP）系统的同构 CPU 上。此时使用较弱的内存屏障就足以满足要求，还能提高性能。

VIRTIO_F_SR_IOV (37)
: 此特性表示设备支持单根 I/O 虚拟化（SR-IOV）。目前只有 PCI 设备支持此特性。

VIRTIO_F_NOTIFICATION_DATA (38)
: 此特性表示驱动向设备发送可用缓冲区通知时，除了标识 virtqueue，还会传递额外的数据。参见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`。

VIRTIO_F_NOTIF_CONFIG_DATA (39)
: 此特性表示驱动在可用缓冲区通知中使用设备提供的数据作为 virtqueue 标识符。如第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-driver-notifications>` 节所述，驱动需要向设备发送可用缓冲区通知时，会发送相应的 virtqueue 索引。[^tn-notif-id]具体如何发送通知由传输方式决定。

  对于 PCI 传输，设备可以为每个 virtqueue 提供一个值。驱动发送通知时，可以用这个值代替 virtqueue 索引。有些设备可以借此提供内部使用的 virtqueue 标识符，或与 virtqueue 索引相关的内部偏移量。

  此特性表明上述值可用。驱动通知中数据的含义以及如何传递这些数据，由具体的传输方式决定。驱动通过 PCI 发送通知的细节见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-available-buffer-notifications>` 节。

VIRTIO_F_RING_RESET (40)
: 此特性表示驱动可以单独复位某个队列。参见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`。

VIRTIO_F_ADMIN_VQ (41)
: 此特性表示设备暴露一个或多个管理 virtqueue。[^tn-feature-41]目前只有采用 PCI 传输的设备支持此特性，参见 {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-pci-bus>`。对于使用其他传输方式的设备，此特性保留供将来使用。如何处理这类保留特性，参见第 {numref}`{number} <drivernormative:basic-facilities-of-a-virtio-device-feature-bits>` 节和第 {numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-feature-bits>` 节。

VIRTIO_F_SUSPEND (43)
: 此特性表示驱动可以通过将 SUSPEND 位设置为 1 来挂起设备。参见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-status-field>`。

(drivernormative:reserved-feature-bits)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：保留特性位

如果设备提供 VIRTIO_F_VERSION_1，驱动**必须**接受它。如果设备未提供 VIRTIO_F_VERSION_1，驱动**可以**停止运行。

如果设备提供 VIRTIO_F_ACCESS_PLATFORM，驱动**应当**接受它；接受后，驱动**必须**禁用 IOMMU，或配置 IOMMU 将传递给设备的总线地址转换为内存中的物理地址。如果设备未提供 VIRTIO_F_ACCESS_PLATFORM，则驱动**必须**只向设备传递物理地址。

如果设备提供 VIRTIO_F_RING_PACKED，驱动**应当**接受它。

如果设备提供 VIRTIO_F_ORDER_PLATFORM，驱动**应当**接受它。如果已协商 VIRTIO_F_ORDER_PLATFORM，驱动**必须**使用适用于硬件设备的内存屏障。

如果已协商 VIRTIO_F_SR_IOV，驱动**可以**通过设备的 PCI SR-IOV 能力结构启用虚拟功能。如果设备没有 PCI SR-IOV 能力结构或不是 PCI 设备，驱动**不得**协商 VIRTIO_F_SR_IOV。驱动在通过设备的 PCI SR-IOV 能力结构启用虚拟功能之前，**必须**先协商 VIRTIO_F_SR_IOV 并完成特性协商（包括检查 `device status` 中的 FEATURES_OK 位）。一旦成功协商 VIRTIO_F_SR_IOV，即使设备或系统已被全部或部分复位，并且复位后未重新协商 VIRTIO_F_SR_IOV，驱动也**可以**通过设备的 PCI SR-IOV 能力结构启用虚拟功能。

如果设备提供 VIRTIO_F_NOTIF_CONFIG_DATA，驱动**应当**接受它。

(devicenormative:reserved-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：保留特性位

设备**必须**提供 VIRTIO_F_VERSION_1。如果 VIRTIO_F_VERSION_1 未被接受，设备**可以**停止运行。

满足下列任一条件时，设备**应当**提供 VIRTIO_F_ACCESS_PLATFORM。

- 设备使用的总线地址与驱动使用的物理地址不同。设备访问内存时，平台将前者转换为后者。
- 设备只能访问某些内存地址，且平台指定了可访问的地址范围、授予了相应的访问权限，或两者兼有。

如果驱动未接受 VIRTIO_F_ACCESS_PLATFORM，设备**可以**停止运行。

如果已协商 VIRTIO_F_IN_ORDER，设备**必须**按照缓冲区变为可用的顺序使用缓冲区。

如果设备提供了 VIRTIO_F_ORDER_PLATFORM，但驱动未接受，设备**可以**停止运行，也**可以**在较慢的仿真模式下运行。

基于扩展卡的 PCI 设备**应当**同时提供 VIRTIO_F_ACCESS_PLATFORM 和 VIRTIO_F_ORDER_PLATFORM，以实现最大的可移植性。

如果设备是 PCI 设备并呈现 PCI SR-IOV 能力结构，则**应当**提供 VIRTIO_F_SR_IOV；否则**不得**提供 VIRTIO_F_SR_IOV。

(sec:reserved-feature-bits-legacy-interface-reserved-feature-bits)=
## 传统接口：保留特性位

过渡设备**可以**提供以下特性：

VIRTIO_F_NOTIFY_ON_EMPTY (24)
: 如果驱动已协商此特性，那么即使通过 VIRTQ_AVAIL_F_NO_INTERRUPT 标志或 `used_event` 字段抑制了通知，只要设备用完某个 virtqueue 上的可用描述符，设备就**必须**发出已用缓冲区通知。

  ::::{note}
  传统网络驱动就是使用此特性的一个例子：它不需要知道每个数据包何时被发送，但确实需要在数据包发送后的有限时间内释放已发送的数据包。如果设备在所有数据包发送完毕时通知驱动，驱动就可以避免使用定时器。
  ::::

过渡设备**必须**提供以下特性。如果设备提供了这些特性，过渡驱动**必须**接受。

VIRTIO_F_ANY_LAYOUT (27)
: 此特性表示设备接受任意描述符布局，如 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing-legacy-interface-message-framing>` 所述。

UNUSED (30)
: qemu 使用第 30 位来识别未正确执行特性协商的早期实验性 virtio 版本。**不应当**协商该位。[^tn-unused-30]

[^tn-event-idx]: **译注**　原文在此一并引用了分离式和紧凑式 virtqueue 的说明。`used_event` 和 `avail_event` 是分离式 virtqueue 的字段。在紧凑式 virtqueue 中，协商此特性后可将事件标志设为 `RING_EVENT_FLAGS_DESC`，通过 `desc_event_off` 和 `desc_event_wrap` 指定触发事件的描述符，见第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-packed-virtqueues-event-suppression-structure-format>` 节。

[^tn-notif-id]: **译注**　原文在这句话中未说明发送 virtqueue 索引的条件。按第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-driver-notifications>` 节，未协商 `VIRTIO_F_NOTIF_CONFIG_DATA` 时，驱动使用 virtqueue 索引。协商了该特性时，驱动使用设备提供的通知配置数据。以 PCI 为例，该数据取自 `queue_notif_config_data`，见第 {numref}`{number} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-available-buffer-notifications>` 节。

[^tn-feature-41]: **译注**　原文在本章将第 41 位定义为与设备类型无关的 `VIRTIO_F_ADMIN_VQ`。第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-feature-bits>` 节却将该位归入特定设备类型的特性位，第 {numref}`{number} <sec:device-types-network-device-feature-bits-legacy-interface-feature-bits>` 节还在网络设备的传统接口下列出了同为第 41 位的 `VIRTIO_NET_F_GUEST_RSC4`。

[^tn-unused-30]: **译注**　原文将 `UNUSED (30)` 与 `VIRTIO_F_ANY_LAYOUT (27)` 列在同一列表中。按列表前的要求，过渡设备“必须”提供第 30 位，过渡驱动在设备提供时“必须”接受该位，但此处又说“不应当”协商该位。原文未说明如何协调这两处要求。

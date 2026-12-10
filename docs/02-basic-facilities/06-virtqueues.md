(sec:basic-facilities-of-a-virtio-device-virtqueues)=
# Virtqueue

virtio 设备上用于批量数据传输的机制，称为 virtqueue（虚拟队列）。每个设备可以有零个或多个 virtqueue[^fn1]。

一个 virtio 设备最多可以有 65536 个 virtqueue。每个 virtqueue 由一个 virtqueue 索引标识。virtqueue 索引的取值范围为 0 到 65535。

驱动通过向队列添加可用缓冲区，使请求对设备可用，即向 virtqueue 添加描述该请求的缓冲区，并可选地触发驱动事件，即向设备发送可用缓冲区通知。

设备执行请求，并在完成时向队列添加已用缓冲区，即把缓冲区标记为已用，以此告知驱动。设备随后可以触发设备事件，即向驱动发送已用缓冲区通知。

设备会报告其使用的每个缓冲区已写入内存的字节数，这称为“已用长度”（used length）。

设备通常不必按照驱动使缓冲区可用的顺序来使用缓冲区。

有些设备总是按照描述符置为可用的顺序使用描述符。这些设备可以提供 VIRTIO_F_IN_ORDER 特性。若协商了该特性，这一信息可能带来优化，或简化驱动和/或设备的代码。

每个 virtqueue 最多可由 3 个部分组成：

- 描述符区域（Descriptor Area）——用于描述缓冲区

- 驱动区域（Driver Area）——驱动提供给设备的额外数据

- 设备区域（Device Area）——设备提供给驱动的额外数据

::::{note}
注意，本规范的先前版本对这些部分使用了不同的名称（对应 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-split-virtqueues>`）：

- 描述符表（Descriptor Table）——对应描述符区域

- 可用环（Available Ring）——对应驱动区域

- 已用环（Used Ring）——对应设备区域
::::

支持两种格式：分离式 virtqueue（参见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-split-virtqueues>`）和紧凑式 virtqueue（参见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-packed-virtqueues>`）。

每个驱动和设备都支持紧凑式或分离式 virtqueue 格式，或两者都支持。

(sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset)=
## Virtqueue 复位

若协商了 VIRTIO_F_RING_RESET，驱动可以单独复位某个 virtqueue。复位 virtqueue 的方式是传输方式特定的。

virtqueue 复位分为两个部分。驱动首先复位队列，之后可以选择性地重新启用它。

(sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-reset)=
### Virtqueue 复位

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-reset)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：Virtqueue 复位

驱动复位队列后，设备**不得**执行来自该 virtqueue 的任何请求，也不得就此通知驱动。

设备**必须**将 virtqueue 的所有状态复位为默认状态，包括可用状态和已用状态。

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-reset)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：Virtqueue 复位

驱动告知设备复位某个队列后，**必须**验证该队列确实已复位。

队列成功复位后，驱动**可以**释放与该 virtqueue 关联的任何资源。

(sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-re-enable)=
### Virtqueue 重新启用

此过程与整个设备初始化期间单个队列的初始化过程相同。

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-re-enable)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：Virtqueue 重新启用

设备**必须**遵循驱动可能已更改的任何队列配置，例如最大队列大小。

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-re-enable)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：Virtqueue 重新启用

重新启用队列时，驱动**必须**像最初发现 virtqueue 时那样配置队列资源，但可以使用不同的参数。

[^fn1]: 例如，最简单的网络设备有一个用于发送的 virtqueue 和一个用于接收的 virtqueue。
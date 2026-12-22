(sec:device-types-scmi-device)=
# SCMI 设备

SCMI 设备实现 Arm 的系统控制与管理接口（System Control and Management Interface，SCMI）。SCMI 可用于传感器、电源状态管理、时钟管理和性能管理等诸多方面。

本节沿用 {ref}`SCMI 规范 <intro:scmi>` 中的定义。

Virtio SCMI 设备和驱动分别对应 SCMI 平台（platform）和 SCMI 代理（agent）。设备对某个特定的 SCMI 代理可见。借助该设备，客户机可以作为 SCMI 代理，使用一个或多个 SCMI 协议进行通信。默认的 SCMI 协议在 {ref}`SCMI 规范 <intro:scmi>` 中定义。Virtio 为 SCMI 代理与平台之间交换 SCMI 消息提供了一种传输媒介。virtio SCMI 传输允许多条消息和响应排队。

不支持 SCMI FastChannels。

(sec:device-types-scmi-device-device-id)=
## 设备 ID

32

(sec:device-types-scmi-device-virtqueues)=
## virtqueue

- 0：cmdq
- 1：eventq

驱动使用 cmdq 向设备发送命令。设备通过 cmdq 返回响应（而非延迟响应）。

设备使用 eventq 发送通知和延迟响应。仅当已协商 VIRTIO_SCMI_F_P2A_CHANNELS 时，eventq 才存在。

(sec:device-types-scmi-device-feature-bits)=
## 特性位

VIRTIO_SCMI_F_P2A_CHANNELS (0)
: 设备实现了至少一个 SCMI 通知或延迟响应。

VIRTIO_SCMI_F_SHARED_MEMORY (1)
: 设备实现了至少一个 SCMI 统计共享内存区域。

VIRTIO_SCMI_F_P2A_CHANNELS 用于确定 eventq 是否存在。SCMI 通知和延迟响应都需要 eventq。

VIRTIO_SCMI_F_SHARED_MEMORY 用于确定设备是否提供 SCMI 统计共享内存区域。SCMI 统计共享内存区域由某些 SCMI 协议定义。

SCMI 协议提供了 PROTOCOL_MESSAGE_ATTRIBUTES 命令，可用来查询设备具体实现了哪些 SCMI 通知和延迟响应。SCMI 协议还提供了其他命令，用于探测设备实现的其他特性。

(devicenormative:device-types-scmi-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：特性位

如果设备能够实现至少一个 SCMI 通知或延迟响应，则**必须**提供 VIRTIO_SCMI_F_P2A_CHANNELS。

如果设备能够实现至少一个 SCMI 统计共享内存区域，则**必须**提供 VIRTIO_SCMI_F_SHARED_MEMORY。

(sec:device-types-scmi-device-device-configuration-layout)=
## 设备配置布局

该设备没有配置数据。

(sec:device-types-scmi-device-device-initialization)=
## 设备初始化

适用{ref}`设备初始化的通用要求 <sec:general-initialization-and-device-operation-device-initialization>`。

(sec:device-types-scmi-device-device-operation)=
## 设备操作

该设备所用的 SCMI 传输将每条 SCMI 消息放入一个专用的 virtio 缓冲区。驱动使用 cmdq 发送 SCMI 命令并接收相应的 SCMI 响应。设备使用 eventq 发送 SCMI 通知和延迟响应。每条消息都包含 SCMI 协议头和载荷，其定义见 {ref}`SCMI 规范 <intro:scmi>`。

(sec:device-types-scmi-device-device-operation-cmdq-operation)=
### cmdq 操作

cmdq 中的每个缓冲区在变为可用后承载一条 SCMI 命令。当该缓冲区被标记为已用时，其中包含 SCMI 响应。同一时刻可以有任意数量的此类 SCMI 消息处于传输中。从概念上讲，cmdq 中的每条 SCMI 消息都使用各自的 SCMI A2P（代理到平台）通道。

SCMI 响应与对应的 SCMI 命令位于同一个 virtio 缓冲区中。响应包含 SCMI 为每条命令规定的返回值，无论该命令是同步还是异步的。延迟响应则是独立的 SCMI 消息，通过 eventq 传输。

cmdq 中的缓冲区同时容纳请求和响应。请求的布局如下：

```c
struct virtio_scmi_request {
        le32 hdr;
        u8 params[<actual parameters size>];
};
```

virtio_scmi_request 的各字段含义如下：

`hdr`
: （设备可读）包含 SCMI 消息头

`params`
: （设备可读）包含 SCMI 消息参数

cmdq 响应的布局如下：

```c
struct virtio_scmi_response {
        le32 hdr;
        u8 ret_values[<actual return values size>];
};
```

virtio_scmi_response 的各字段含义如下：

`hdr`
: （设备可写）包含 SCMI 消息头

`ret_values`
: （设备可写）包含 SCMI 消息返回值

如果未协商 VIRTIO_SCMI_F_P2A_CHANNELS，设备在响应 SCMI 命令时，表现得如同未实现任何 SCMI 通知或延迟响应。

(devicenormative:device-types-scmi-device-device-operation-cmdq-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：cmdq 操作

设备**可以**乱序、并行地处理可用命令。

即使出现多条命令消息突发到达的情况，设备也**必须**最终处理所有可用命令。

如果 `virtio_scmi_response` 的 `ret_values` 中 `status` 字段的值不是 SUCCESS，设备**必须**把 `ret_values` 的大小设为 `status` 字段的大小。

如果驱动请求 SCMI 通知或延迟响应，而 eventq 中当前没有足够的可用缓冲区，设备**应当**仍然返回 SCMI 状态码 SUCCESS。

如果未协商 VIRTIO_SCMI_F_P2A_CHANNELS，设备**必须**通过返回 SCMI 状态码 NOT_SUPPORTED 来拒绝任何 SCMI 通知或延迟响应请求。

如果未协商 VIRTIO_SCMI_F_P2A_CHANNELS，设备**不得**在 PROTOCOL_MESSAGE_ATTRIBUTES 的返回值中表示自己实现了任何 SCMI 通知或延迟响应。

(drivernormative:device-types-scmi-device-device-operation-cmdq-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：cmdq 操作

如果驱动认为某条命令的执行依赖于其他命令的完成，那么在发送该命令之前，驱动**必须**等到所有这些前置命令都返回响应。

对于每条命令消息，驱动**必须**提供足够的设备可写内存，以便设备返回相应的返回值。

如果未协商 VIRTIO_SCMI_F_P2A_CHANNELS，驱动**不得**请求任何 SCMI 通知，也**不得**请求任何延迟响应。

### 设置 eventq 缓冲区

在设备能够使用 eventq 之前，驱动需要先向其中填充缓冲区。

(drivernormative:device-types-scmi-device-device-operation-setting-up-eventq-buffers)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设置 eventq 缓冲区

如果已协商 VIRTIO_SCMI_F_P2A_CHANNELS，驱动**应当**向 eventq 填充缓冲区。

驱动**不得**将设备可读的描述符放入 eventq。

驱动**不得**将小于其将要请求的最大 SCMI P2A（平台到代理）消息的任何缓冲区放入 eventq。

### eventq 操作

eventq 中的每个缓冲区（在被标记为已用后）承载一条 SCMI 通知或一条 SCMI 延迟响应。同一时刻可以有任意数量的此类 SCMI 消息处于传输中。从概念上讲，通过 eventq 传输的每条 SCMI 消息都使用各自的 SCMI P2A（平台到代理）通道。eventq 中缓冲区的布局如下：

```c
struct virtio_scmi_event_msg {
        /* start of device-writable data */
        le32 hdr;
        u8 payload[<actual payload size>];
};
```

`hdr`
: （设备可写）包含 SCMI 消息头

`payload`
: （设备可写）包含 SCMI 消息载荷

(devicenormative:device-types-scmi-device-device-operation-eventq-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：eventq 操作

如果设备打算发送通知，而 eventq 中没有可用缓冲区，设备**可以**丢弃该通知，或者在有足够的缓冲区可用后，稍后发送相应的通知。

如果触发通知的事件在短时间内接连发生，设备**可以**稍后再发送通知。

如果设备稍后发送通知，则**可以**使用更新后的数据发送该通知，除非具体的 SCMI 协议不允许这样做。

如果设备打算发送通知，且有可用缓冲区，但其中一个缓冲区太小、无法容纳该通知，则设备**可以**省略该通知。

如果设备打算发送延迟响应，而 eventq 中没有可用缓冲区，则设备**必须**在有足够的缓冲区可用后发送相应的延迟响应。

如果延迟响应的 `payload` 中 `status` 字段的值不是 SUCCESS，设备**必须**把 `payload` 的大小设为 `status` 字段的大小。

### 共享内存操作

多种 SCMI 协议定义了统计共享内存区域（用于统计数据和传感器值）。

(devicenormative:device-types-scmi-device-device-operation-shared-memory-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：共享内存操作

如果已协商 VIRTIO_SCMI_F_SHARED_MEMORY，设备**可以**使用 virtio 共享内存区域来实现 SCMI 统计共享内存区域。

如果设备实现了共享内存区域，则**必须**按下表分配相应的 shmid：

::::{list-table}
:header-rows: 1

* - SCMI 统计共享内存区域
  - Virtio shmid
* - 保留（无效）
  - 0
* - 电源状态统计共享内存区域
  - 1
* - 性能域统计共享内存区域
  - 2
* - 传感器值共享内存
  - 3
* - 保留，供将来使用
  - 4 到 0x7F
* - 厂商专属统计共享内存区域
  - 0x80 到 0xFF
* - 保留，供将来使用
  - 0x100 及以上
::::
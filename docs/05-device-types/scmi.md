(sec:device-types-scmi-device)=
# SCMI 设备

SCMI 设备实现 Arm 的系统控制与管理接口（System Control and Management Interface，SCMI）。SCMI 可用于传感器、电源状态管理、时钟管理和性能管理等诸多方面。

本节沿用 {ref}`SCMI 规范 <intro:scmi>` 中的定义。

Virtio SCMI 设备对应 SCMI 平台（platform），Virtio SCMI 驱动对应 SCMI 代理（agent）。设备对特定的 SCMI 代理可见。客户机借助该设备，可以作为一个 SCMI 代理，通过一个或多个 SCMI 协议进行通信。默认的 SCMI 协议见 {ref}`SCMI 规范 <intro:scmi>`。Virtio 为 SCMI 代理与平台之间交换 SCMI 消息提供了一种传输媒介。virtio SCMI 传输支持多条消息和响应同时排队。

不支持 SCMI FastChannels。

(sec:device-types-scmi-device-device-id)=
## 设备 ID

32

(sec:device-types-scmi-device-virtqueues)=
## virtqueue

0
: cmdq

1
: eventq

cmdq 由驱动用来向设备发送命令。设备通过 cmdq 回送响应（不是延迟响应）。

eventq 由设备用来发送通知和延迟响应。只有协商了 VIRTIO_SCMI_F_P2A_CHANNELS，eventq 才存在。

(sec:device-types-scmi-device-feature-bits)=
## 特性位

VIRTIO_SCMI_F_P2A_CHANNELS (0)
: 设备实现了若干 SCMI 通知，或延迟响应。

VIRTIO_SCMI_F_SHARED_MEMORY (1)
: 设备实现了某个 SCMI 统计共享内存区域。

VIRTIO_SCMI_F_P2A_CHANNELS 用来判断 eventq 是否存在。SCMI 通知和延迟响应都需要 eventq。

VIRTIO_SCMI_F_SHARED_MEMORY 用来判断设备是否提供 SCMI 统计共享内存区域。这类区域由某些 SCMI 协议定义。

SCMI 协议提供了 PROTOCOL_MESSAGE_ATTRIBUTES 命令，可用来查询设备具体实现了哪些 SCMI 通知和延迟响应。SCMI 协议还提供了其他命令，用于探测设备实现的其他特性。

(devicenormative:device-types-scmi-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：特性位

只要设备能够实现至少一个 SCMI 通知或延迟响应，就**必须**提供 VIRTIO_SCMI_F_P2A_CHANNELS。

只要设备能够实现至少一个 SCMI 统计共享内存区域，就**必须**提供 VIRTIO_SCMI_F_SHARED_MEMORY。

(sec:device-types-scmi-device-device-configuration-layout)=
## 设备配置布局

该设备没有配置数据。

(sec:device-types-scmi-device-device-initialization)=
## 设备初始化

适用 {ref}`设备初始化的通用要求 <sec:general-initialization-and-device-operation-device-initialization>`。

(sec:device-types-scmi-device-device-operation)=
## 设备操作

该设备所用的 SCMI 传输把每条 SCMI 消息放进一个专用的 virtio 缓冲区。驱动用 cmdq 发送 SCMI 命令并接收相应的 SCMI 响应。设备用 eventq 发送 SCMI 通知和延迟响应。每条消息都包含 SCMI 协议头和载荷，定义见 {ref}`SCMI 规范 <intro:scmi>`。

(sec:device-types-scmi-device-device-operation-cmdq-operation)=
### cmdq 操作

缓冲区一旦被置为可用，cmdq 中的每个缓冲区就承载一条 SCMI 命令；当它被标记为已用时，里面是 SCMI 响应。同时可以有任意多条这样的 SCMI 消息在传输中。从概念上说，cmdq 中的每条 SCMI 消息都使用自己的一条 SCMI A2P（代理到平台）通道。

SCMI 响应与对应的 SCMI 命令在同一个 virtio 缓冲区里。响应中包含 SCMI 为每条命令规定的返回值，无论该命令是同步的还是异步的。延迟响应则是另一条独立的 SCMI 消息，通过 eventq 传输。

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

若未协商 VIRTIO_SCMI_F_P2A_CHANNELS，设备回应 SCMI 命令时，就当作没有实现任何 SCMI 通知或延迟响应。

(devicenormative:device-types-scmi-device-device-operation-cmdq-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：cmdq 操作

设备**可以**乱序、并行地处理可用命令。

即使一次涌来多条命令消息，设备也**必须**最终处理完所有可用命令。

若 `virtio_scmi_response` 的 `ret_values` 中 `status` 字段的值不是 SUCCESS，设备**必须**把 `ret_values` 的大小设为 `status` 字段的大小。

若驱动请求 SCMI 通知或延迟响应，而 eventq 中当前没有足够的可用缓冲区，设备**应当**仍然返回 SCMI 状态码 SUCCESS。

若未协商 VIRTIO_SCMI_F_P2A_CHANNELS，对于任何 SCMI 通知或延迟响应的请求，设备**必须**返回 SCMI 状态码 NOT_SUPPORTED 予以拒绝。

若未协商 VIRTIO_SCMI_F_P2A_CHANNELS，设备**不得**在 PROTOCOL_MESSAGE_ATTRIBUTES 的返回值中表示自己实现了任何 SCMI 通知或延迟响应。

(drivernormative:device-types-scmi-device-device-operation-cmdq-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：cmdq 操作

发送某条命令之前，如果驱动认为某些命令的完成是该命令执行的前提，就**必须**先等这些命令的响应回来。

每发一条命令消息，驱动**必须**提供足够的设备可写内存，以便设备返回相应的返回值。

若未协商 VIRTIO_SCMI_F_P2A_CHANNELS，驱动**不得**请求任何 SCMI 通知，也**不得**请求任何延迟响应。

### 设置 eventq 缓冲区

设备要使用 eventq，驱动得先把它填好。

(drivernormative:device-types-scmi-device-device-operation-setting-up-eventq-buffers)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设置 eventq 缓冲区

若协商了 VIRTIO_SCMI_F_P2A_CHANNELS，驱动**应当**在 eventq 中放入缓冲区。

驱动**不得**把设备可读的描述符放进 eventq。

驱动放进 eventq 的任何缓冲区，都**不得**小于驱动将来可能请求的最大 SCMI P2A（平台到代理）消息。

### eventq 操作

eventq 中的每个缓冲区（一旦被标记为已用）承载一条 SCMI 通知，或一条 SCMI 延迟响应。同时可以有任意多条这样的 SCMI 消息在传输中。从概念上说，通过 eventq 传输的每条 SCMI 消息都使用自己的一条 SCMI P2A（平台到代理）通道。eventq 中缓冲区的布局如下：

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

设备打算发送通知而 eventq 中没有可用缓冲区时，**可以**丢弃该通知，也可以在之后有足够缓冲区时再补发一条相应的通知。

如果触发通知的事件接连发生，设备**可以**稍后再发通知。

设备稍后再发通知时，**可以**用更新过的数据发送，除非具体的 SCMI 协议不允许这样做。

设备打算发送通知、eventq 中也有可用缓冲区，但其中一个缓冲区太小、放不下该通知时，设备**可以**不发这条通知。

设备打算发送延迟响应而 eventq 中没有可用缓冲区时，**必须**等到有足够缓冲区后再发送相应的延迟响应。

若延迟响应的 `payload` 中 `status` 字段的值不是 SUCCESS，设备**必须**把 `payload` 的大小设为 `status` 字段的大小。

### 共享内存操作

若干 SCMI 协议定义了统计共享内存区域（用于统计数据和传感器读数）。

(devicenormative:device-types-scmi-device-device-operation-shared-memory-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：共享内存操作

若协商了 VIRTIO_SCMI_F_SHARED_MEMORY，设备**可以**用 virtio 共享内存区域来实现 SCMI 统计共享内存区域。

设备实现共享内存区域时，**必须**按下表分配对应的 shmid：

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
* - 传感器读数共享内存
  - 3
* - 保留备将来使用
  - 4 到 0x7F
* - 厂商专属统计共享内存区域
  - 0x80 到 0xFF
* - 保留备将来使用
  - 0x100 及以上
::::
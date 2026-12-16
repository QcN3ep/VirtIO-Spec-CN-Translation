(sec:device-types-can-device)=
# CAN 设备

virtio-can 是一个基于 virtio 的 CAN（控制器局域网）控制器，用来让虚拟机接入 CAN 总线。这条 CAN 总线既可以是物理的，也可以是虚拟机之间的虚拟 CAN 总线，或者两者兼有。

(sec:device-types-can-device-device-id)=
## 设备 ID

36

(sec:device-types-can-device-virtqueues)=
## virtqueue

0
: Txq

1
: Rxq

2
: Controlq

`Txq` 用于向 CAN 总线发送 CAN 报文。

`Rxq` 用于从 CAN 总线接收 CAN 报文。

`Controlq` 用于控制 CAN 控制器的状态。

## 特性位

设备类型 / CAN 设备 / 特性位

实际的 CAN 控制器既支持 29 位的扩展 CAN ID（CAN 2.0B），也支持 11 位的标准 CAN ID（CAN 2.0A）。本规范把对 CAN 2.0B 扩展 CAN ID 的支持视为必须。

VIRTIO_CAN_F_CAN_CLASSIC (0)
: 设备支持经典 CAN 帧，最大载荷 8 字节。

VIRTIO_CAN_F_CAN_FD (1)
: 设备支持 CAN FD 帧，最大载荷 64 字节。

VIRTIO_CAN_F_RTR_FRAMES (2)
: 设备支持 RTR（远程发送请求）帧。RTR 帧只在经典 CAN 下支持。

VIRTIO_CAN_F_LATE_TX_ACK (3)
: 协商该特性后，virtio CAN 设备要等 CAN 报文在 CAN 总线上发送完成，
  才把 `Txq` 中的发送请求标记为已用。若未协商该特性，设备在报文已排入
  发送计划、但可能尚未真正发到 CAN 总线上时，就可以把发送请求标记为已用。

(sec:device-types-can-device-feature-bits-feature-bit-requirements)=
### 特性位之间的依赖

有些 CAN 特性位依赖其他 CAN 特性位：

VIRTIO_CAN_F_RTR_FRAMES
: 依赖 VIRTIO_CAN_F_CAN_CLASSIC。

VIRTIO_CAN_F_CAN_CLASSIC 与 VIRTIO_CAN_F_CAN_FD 至少要协商其中一个。

(sec:device-types-can-device-device-configuration-layout)=
## 设备配置布局

设备配置字段如下，对驱动都是只读的。`status` 总是存在。目前 `status` 中为驱动定义了这样一个只读位：

```c
struct virtio_can_config {
#define VIRTIO_CAN_S_CTRL_BUSOFF (1 << 0)
        le16 status;
};
```

`status` 中的 VIRTIO_CAN_S_CTRL_BUSOFF 位用于表示：设备检测到总线关闭（bus off）条件，于是 CAN 控制器从已启动状态自行切换到已停止状态。

(drivernormative:device-types-can-device-device-operation-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

驱动**必须**在 `Rxq` 中放入空的、设备可写的缓冲区，大小至少为 struct virtio_can_rx，见 {ref}`struct virtio-can-rx <struct-virtio-can-rx>` 一节。

(sec:device-types-can-device-device-operation)=
## 设备操作

一次设备操作会有一个结果，取值为下列之一：

```c
#define VIRTIO_CAN_RESULT_OK     0
#define VIRTIO_CAN_RESULT_NOT_OK 1
```

其他取值一律按 VIRTIO_CAN_RESULT_NOT_OK 对待。

(sec:device-types-can-device-device-operation-controller-mode)=
### 控制器模式

`Controlq` 中请求的通用格式是

```c
struct virtio_can_control_out {
#define VIRTIO_CAN_SET_CTRL_MODE_START  0x0201
#define VIRTIO_CAN_SET_CTRL_MODE_STOP   0x0202
        le16 msg_type;
};
```

要让 CAN 控制器参与总线通信，就发送 VIRTIO_CAN_SET_CTRL_MODE_START 控制消息把它启动；要让它退出总线通信，就发送 VIRTIO_CAN_SET_CTRL_MODE_STOP 控制消息把它停止。两种请求都以操作结果作为确认。

```c
struct virtio_can_control_in {
        u8 result;
};
```

切换成功时 `result` 为 VIRTIO_CAN_RESULT_OK，否则为 VIRTIO_CAN_RESULT_NOT_OK。如果需要更新状态，设备会在把请求标记为已用之前先更新配置中的 `status`。由于配置 `status` 的变化本身就是驱动发请求引起的，设备此时可以不发配置变更通知。CAN 控制器完成到目标模式的切换后，设备把这个请求标记为已用。

切换到 STOPPED 状态时，设备会取消所有已排队等待发送的 CAN 报文，并把它们标记为已用，`result` 为 VIRTIO_CAN_RESULT_NOT_OK。处于 STOPPED 状态时，设备从 `Txq` 收到的报文会被直接标记为已用，`result` 为 VIRTIO_CAN_RESULT_NOT_OK，不会发到 CAN 总线上。

CAN 控制器初始处于 STOPPED 状态。

控制队列中的消息按顺序处理。

(devicenormative:device-types-can-device-device-operation-can-message-transmission)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：CAN 报文发送

驱动把待发出的 CAN 报文放进 `Txq` virtqueue，以此发送报文。

(struct-virtio-can-tx-out)=

```c
struct virtio_can_tx_out {
#define VIRTIO_CAN_TX 0x0001
        le16 msg_type;
        le16 length; /* 0..8 CC, 0..64 CAN-FD, 0..2048 CAN-XL, 12 bits */
        u8 reserved_classic_dlc; /* If CAN classic length = 8 then DLC can be 8..15 */
        u8 padding;
        le16 reserved_xl_priority; /* May be needed for CAN XL priority */
#define VIRTIO_CAN_FLAGS_FD            0x4000
#define VIRTIO_CAN_FLAGS_EXTENDED      0x8000
#define VIRTIO_CAN_FLAGS_RTR           0x2000
        le32 flags;
        le32 can_id;
        u8 sdu[];
};

struct virtio_can_tx_in {
        u8 result;
};
```

`sdu` 的长度由 `length` 决定。

CAN 报文标识符的类型由 `flags` 决定。`can_id` 最高的 3 位不承载标识符类型信息，取值为 0。

对于未协商支持的任何 CAN 帧类型，设备**必须**以 `result` 中的 VIRTIO_CAN_RESULT_NOT_OK 拒绝，且**不得**把该报文排入发送计划。`flags` 中置起了未定义位的 CAN 帧，按未协商支持的帧处理。

若 `can_id` 或 `sdu` 长度越界，或 CAN 控制器处于非法状态，设备**必须**以 `result` 中的 VIRTIO_CAN_RESULT_NOT_OK 拒绝该 CAN 帧，且**不得**把该报文排入发送计划。

参数都合法时，报文被排入发送计划。

若协商了 VIRTIO_CAN_F_CAN_LATE_TX_ACK 特性，则要等 CAN 控制器确认报文已在 CAN 总线上成功发送之后，才把该发送请求标记为已用，`result` 置为 VIRTIO_CAN_OK。若未协商该特性，virtio CAN 设备处理完该发送请求、并把它沿协议栈交下去排入发送计划之后，就可以把它标记为已用，`result` 置为 VIRTIO_CAN_OK。

(sec:device-types-can-device-device-operation-can-message-reception)=
### CAN 报文接收

向 virtqueue `Rxq` 提供空的接收缓冲区，就能接收报文。

(struct-virtio-can-rx)=

```c
struct virtio_can_rx {
#define VIRTIO_CAN_RX 0x0101
        le16 msg_type;
        le16 length; /* 0..8 CC, 0..64 CAN-FD, 0..2048 CAN-XL, 12 bits */
        u8 reserved_classic_dlc; /* If CAN classic length = 8 then DLC can be 8..15 */
        u8 padding;
        le16 reserved_xl_priority; /* May be needed for CAN XL priority */
        le32 flags;
        le32 can_id;
        u8 sdu[];
};
```

若协商了 VIRTIO_CAN_F_CAN_FD 特性，`sdu` 的最大长度为 64；未协商时最大长度为 8。

`sdu` 的实际长度由 `length` 决定。

CAN 报文标识符的类型由 `flags` 决定，判定方式与发送的 CAN 报文相同，见 {ref}`struct virtio-can-tx-out <struct-virtio-can-tx-out>` 一节。`can_id` 最高的 3 位不承载标识符类型信息，取值为 0。标志位与 struct virtio_can_tx_out 的 `flags` 完全一致。

(sec:device-types-can-device-device-operation-busoff-indication)=
### 总线关闭（BusOff）指示

某些错误条件会迫使物理 CAN 控制器不再参与总线上的 CAN 通信。出现这类错误条件时，设备在配置的 `status` 字段中置起 VIRTIO_CAN_S_CTRL_BUSOFF 位，以此告知驱动 CAN 控制器发生了这次自发状态变化。

检测到总线关闭之后，CAN 控制器处于 STOPPED 状态。此时它已不再参与总线通信，所有排队等待发送的 CAN 报文都被放进已用队列，`result` 为 VIRTIO_CAN_RESULT_NOT_OK。
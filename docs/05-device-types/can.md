(sec:device-types-can-device)=
# CAN 设备

virtio-can 是一种基于 virtio 的 CAN（控制器局域网，Controller Area Network）控制器，用于使虚拟机能够访问 CAN 总线。该 CAN 总线可以是物理 CAN 总线，也可以是虚拟机之间的虚拟 CAN 总线，或者是两者的组合。

(sec:device-types-can-device-device-id)=
## 设备 ID

36

(sec:device-types-can-device-virtqueues)=
## virtqueue

- 0：Txq
- 1：Rxq
- 2：Controlq

`Txq` 用于向 CAN 总线发送 CAN 报文。

`Rxq` 用于从 CAN 总线接收 CAN 报文。

`Controlq` 用于控制 CAN 控制器的状态。

## 特性位

设备类型 / CAN 设备 / 特性位

实际的 CAN 控制器既支持 29 位的扩展 CAN ID（CAN 2.0B），也支持 11 位的标准 CAN ID（CAN 2.0A）。本规范将支持 CAN 2.0B 扩展 CAN ID 视为强制要求。

VIRTIO_CAN_F_CAN_CLASSIC (0)
: 设备支持经典 CAN 帧，最大载荷大小为 8 字节。

VIRTIO_CAN_F_CAN_FD (1)
: 设备支持 CAN FD 帧，最大载荷大小为 64 字节。

VIRTIO_CAN_F_RTR_FRAMES (2)
: 设备支持 RTR（远程发送请求）帧。RTR 帧仅在经典 CAN 中受支持。

VIRTIO_CAN_F_LATE_TX_ACK (3)
: virtio CAN 设备在 CAN 报文已在 CAN 总线上发送之后，才将来自 `Txq` 的发送请求标记为已用。如果未协商此特性位，则允许设备在 CAN 报文已被调度发送、但可能尚未在 CAN 总线上发送时，就将发送请求标记为已用。

(sec:device-types-can-device-feature-bits-feature-bit-requirements)=
### 特性位要求

某些 CAN 特性位要求同时具备其他 CAN 特性位：

VIRTIO_CAN_F_RTR_FRAMES
: 要求 VIRTIO_CAN_F_CAN_CLASSIC。

要求至少协商 VIRTIO_CAN_F_CAN_CLASSIC 和 VIRTIO_CAN_F_CAN_FD 中的一个。

(sec:device-types-can-device-device-configuration-layout)=
## 设备配置布局

下面列出设备配置字段，这些字段对驱动是只读的。`status` 始终存在。目前为 `status` 定义了一个（对驱动而言）只读的位：

```c
struct virtio_can_config {
#define VIRTIO_CAN_S_CTRL_BUSOFF (1 << 0)
        le16 status;
};
```

`status` 中的 VIRTIO_CAN_S_CTRL_BUSOFF 位用于指示：由于检测到总线关闭（bus off）条件，CAN 控制器发生了从已启动到已停止的、未经请求的状态变化。

(drivernormative:device-types-can-device-device-operation-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

驱动**必须**向 `Rxq` 填充空的、设备可写的缓冲区，其大小至少为 struct virtio_can_rx 的大小，参见 {ref}`struct virtio-can-rx <struct-virtio-can-rx>` 一节。

(sec:device-types-can-device-device-operation)=
## 设备操作

设备操作的结果由下列值之一描述：

```c
#define VIRTIO_CAN_RESULT_OK     0
#define VIRTIO_CAN_RESULT_NOT_OK 1
```

其他值均按 VIRTIO_CAN_RESULT_NOT_OK 处理。

(sec:device-types-can-device-device-operation-controller-mode)=
### 控制器模式

`Controlq` 中请求的通用格式如下：

```c
struct virtio_can_control_out {
#define VIRTIO_CAN_SET_CTRL_MODE_START  0x0201
#define VIRTIO_CAN_SET_CTRL_MODE_STOP   0x0202
        le16 msg_type;
};
```

为参与总线通信，通过发送 VIRTIO_CAN_SET_CTRL_MODE_START 控制消息来启动 CAN 控制器；为停止参与总线通信，通过发送 VIRTIO_CAN_SET_CTRL_MODE_STOP 控制消息来停止 CAN 控制器。这两种请求都通过操作结果进行确认。

```c
struct virtio_can_control_in {
        u8 result;
};
```

如果切换成功，`result` 为 VIRTIO_CAN_RESULT_OK，否则为 VIRTIO_CAN_RESULT_NOT_OK。如果需要更新状态，设备会在将请求标记为已用之前更新配置中的 `status`。由于配置 `status` 的变化是由驱动的请求引起的，此处允许设备省略配置变更通知。当 CAN 控制器完成到所请求控制器模式的切换后，设备将该请求标记为已用。

切换到 STOPPED 状态时，设备会取消所有已在等待发送的 CAN 报文，并将它们标记为已用，`result` 为 VIRTIO_CAN_RESULT_NOT_OK。在 STOPPED 状态下，设备将从 `Txq` 收到的报文标记为已用，`result` 为 VIRTIO_CAN_RESULT_NOT_OK，而不将其发送到 CAN 总线上。

CAN 控制器初始处于 STOPPED 状态。

控制队列中的消息按顺序处理。

(devicenormative:device-types-can-device-device-operation-can-message-transmission)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：CAN 报文发送

驱动通过将待发送的 CAN 报文放入 `Txq` virtqueue 来发送报文。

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

CAN 报文标识符的类型由 `flags` 决定。`can_id` 的最高 3 位不承载 CAN 报文标识符类型的信息，其值为 0。

对于任何未协商支持的 CAN 帧类型，设备**必须**拒绝该帧并在 `result` 中返回 VIRTIO_CAN_RESULT_NOT_OK，且**不得**调度该报文进行发送。`flags` 中设置了未定义位的 CAN 帧，按未协商支持的 CAN 帧处理。

如果 `can_id` 或 `sdu` 长度超出范围，或者 CAN 控制器处于无效状态，设备**必须**拒绝该 CAN 帧并在 `result` 中返回 VIRTIO_CAN_RESULT_NOT_OK，且**不得**调度该报文进行发送。

如果参数有效，则调度该报文进行发送。

如果已协商 VIRTIO_CAN_F_CAN_LATE_TX_ACK 特性，设备**必须**等到 CAN 控制器确认报文已在 CAN 总线上成功发送后，才将该发送请求标记为已用，并将 `result` 设为 VIRTIO_CAN_OK。如果未协商此特性，virtio CAN 设备在处理完该发送请求并将其沿协议栈向下传递以调度发送时，就**可以**将该请求标记为已用，并将 `result` 设为 VIRTIO_CAN_OK。[^tn-tx-ack]

(sec:device-types-can-device-device-operation-can-message-reception)=
### CAN 报文接收

通过向 virtqueue `Rxq` 提供空的接收缓冲区，即可接收报文。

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

如果已协商 VIRTIO_CAN_F_CAN_FD 特性，`sdu` 的最大可能长度为 64；如果未协商该特性，`sdu` 的最大可能长度为 8。

`sdu` 的实际长度由 `length` 决定。

CAN 报文标识符的类型由 `flags` 决定，方式与发送的 CAN 报文相同，参见 {ref}`struct virtio-can-tx-out <struct-virtio-can-tx-out>` 一节。`can_id` 的最高 3 位不承载 CAN 报文标识符类型的信息，其值为 0。标志位与 struct virtio_can_tx_out 的 `flags` 完全一致。

(sec:device-types-can-device-device-operation-busoff-indication)=
### 总线关闭（BusOff）指示

某些错误条件会导致物理 CAN 控制器必须停止参与总线上的 CAN 通信。如果出现此类错误条件，设备通过设置配置 `status` 字段中的 VIRTIO_CAN_S_CTRL_BUSOFF 位，告知驱动 CAN 控制器发生了未经请求的状态变化。

检测到总线关闭之后，CAN 控制器处于 STOPPED 状态。CAN 控制器不再参与总线通信，因此所有等待发送的 CAN 报文都被放入已用队列，`result` 为 VIRTIO_CAN_RESULT_NOT_OK。

[^tn-tx-ack]: **译注**　原文此处将特性名写作 `VIRTIO_CAN_F_CAN_LATE_TX_ACK`，将成功结果码写作 `VIRTIO_CAN_OK`。上文的定义分别为 `VIRTIO_CAN_F_LATE_TX_ACK` 和 `VIRTIO_CAN_RESULT_OK`。
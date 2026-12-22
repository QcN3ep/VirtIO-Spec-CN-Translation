(sec:device-types-i2c-adapter-device)=
# I2C 适配器设备

virtio-i2c 是一种虚拟 I2C 适配器设备。它使客户机能够灵活地组织和使用主机上受 I2C 控制的设备。将主机中受 I2C 控制的 ACPI 节点挂接到虚拟 I2C 适配器设备上之后，客户机无需为这些受控 I2C 设备修改驱动或添加额外的驱动，即可与它们通信。

(sec:device-types-i2c-adapter-device-device-id)=
## 设备 ID

34

(sec:device-types-i2c-adapter-device-virtqueues)=
## virtqueue

- 0：requestq

(sec:device-types-i2c-adapter-device-feature-bits)=
## 特性位

VIRTIO_I2C_F_ZERO_LENGTH_REQUEST (0)
: 设备支持零长度 I2C 请求和 `VIRTIO_I2C_FLAGS_M_RD` 标志。此特性必须实现。

::::{note}
`VIRTIO_I2C_FLAGS_M_RD` 标志在本规范最初的实现中并不存在，当时传输方向（读或写）是根据缓冲区本身的权限（只读或只写）推断的。由于无需与旧版规范保持向后兼容，`VIRTIO_I2C_FLAGS_FAIL_NEXT` 特性被定为强制要求。[^tn-fail-next]如果设备不提供此特性，驱动应中止与设备的协商。
::::

(sec:device-types-i2c-adapter-device-device-configuration-layout)=
## 设备配置布局

目前没有定义。

(sec:device-types-i2c-adapter-device-device-initialization)=
## 设备初始化

1. 初始化 virtqueue。

(sec:device-types-i2c-adapter-device-device-operation)=
## 设备操作

(sec:device-types-i2c-adapter-device-device-operation-request-queue)=
### 设备操作：请求队列

驱动将请求排入 virtqueue，由设备使用。请求表示一次 I2C 事务中的若干段。每个请求的形式如下：

```c
struct virtio_i2c_out_hdr {
        le16 addr;
        le16 padding;
        le32 flags;
};
```

```c
struct virtio_i2c_in_hdr {
        u8 status;
};
```

```c
struct virtio_i2c_req {
        struct virtio_i2c_out_hdr out_hdr;
        u8 buf[];
        struct virtio_i2c_in_hdr in_hdr;
};
```

请求中的 `addr` 是受 I2C 控制的设备的地址。对于 7 位地址模式（A0 … A6）和 10 位地址模式（A0 … A9），`addr` 的格式定义如下：

::::{list-table}
:header-rows: 1

* - 位
  - 15
  - 14
  - 13
  - 12
  - 11
  - 10
  - 9
  - 8
  - 7
  - 6
  - 5
  - 4
  - 3
  - 2
  - 1
  - 0
* - 7 位地址
  - 0
  - 0
  - 0
  - 0
  - 0
  - 0
  - 0
  - 0
  - A6
  - A5
  - A4
  - A3
  - A2
  - A1
  - A0
  - 0
* - 10 位地址
  - A7
  - A6
  - A5
  - A4
  - A3
  - A2
  - A1
  - A0
  - 1
  - 1
  - 1
  - 1
  - 0
  - A9
  - A8
  - 0
::::

`padding` 用于填充至完整的双字。

请求中的 `flags` 定义如下：

VIRTIO_I2C_FLAGS_FAIL_NEXT(0)
: 用于将请求分组。对于一组请求，驱动在最后一个请求中清除该位，在其他请求中设置该位。如果该位已置位且设备处理当前请求失败，设备需要使下一个请求失败，而不是尝试执行它。

VIRTIO_I2C_FLAGS_M_RD(1)
: 用于将请求标记为读（READ）或写（WRITE）。如果 `flags` 中的 `VIRTIO_I2C_FLAGS_M_RD` 位已置位，则该请求称为读请求；如果 `flags` 中的 `VIRTIO_I2C_FLAGS_M_RD` 位未置位，则该请求称为写请求。

`flags` 的其他位目前保留为零，以供将来扩展特性。

`buf` 是可选的，零长度请求（例如 SMBus 的“Quick”命令）中不存在 `buf`。`buf` 包含一次 I2C 事务中从设备读取或向设备写入的一个段，具体取决于 `flags` 字段中 `VIRTIO_I2C_FLAGS_M_RD` 位的值。

请求末尾的 `status` 字节由设备写入：成功时为 VIRTIO_I2C_MSG_OK，出错时为 VIRTIO_I2C_MSG_ERR。

```c
#define VIRTIO_I2C_MSG_OK     0
#define VIRTIO_I2C_MSG_ERR    1
```

通过使用 `VIRTIO_I2C_FLAGS_FAIL_NEXT` 标志将一系列请求组合在一起，virtio I2C 协议支持“写-读”请求，即一个 I2C 写段之后紧跟一个读段（通常由写段给出要读取的受 I2C 控制设备的寄存器编号）。

(sec:device-types-i2c-adapter-device-device-operation-operation-status)=
### 设备操作：操作状态

`addr`、`flags` 以及“`buf` 的长度”由驱动决定，而 `status` 由设备的处理结果决定。对于写请求，驱动将要写入设备的数据放入 `buf`；对于读请求，设备按照驱动的请求，将从设备读取的数据放入 `buf`。

驱动可以一次向设备发送一个或多个请求。virtqueue 中的请求按顺序排队，并按顺序处理。

如果驱动一次发送多个请求，而设备处理其中部分请求失败，则设备需要将第一个失败请求的 `status` 设为 VIRTIO_I2C_MSG_ERR。对于与第一个失败请求同组的其余请求，无论其 `status` 为何值，驱动都需要将其视为 VIRTIO_I2C_MSG_ERR；设备则需要根据 VIRTIO_I2C_FLAGS_FAIL_NEXT 位使这些请求失败，而不是尝试执行它们。

(drivernormative:device-types-i2c-adapter-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**必须**接受 `VIRTIO_I2C_F_ZERO_LENGTH_REQUEST` 特性；如果设备不提供此特性，驱动**必须**中止与设备的协商。

发送请求之前，驱动**必须**设置 `addr` 和 `flags`。

驱动**必须**将 `flags` 的保留位设为零。

对于零长度请求，驱动**不得**发送 `buf`。

对于读请求，如果设备返回的最终 `status` 为 VIRTIO_I2C_MSG_ERR，驱动**不得**使用 `buf`。

对于读操作（此时缓冲区对设备只写），驱动**必须**设置 `VIRTIO_I2C_FLAGS_M_RD` 标志。

对于写操作（此时缓冲区对设备只读），驱动**不得**设置 `VIRTIO_I2C_FLAGS_M_RD` 标志。

如果要一次发送多个请求，驱动**必须**按顺序将这些请求排队。

如果一次发送了多个请求，而设备返回的其中部分请求的 `status` 为 VIRTIO_I2C_MSG_ERR，驱动**必须**将第一个失败的请求以及与之同组的其余请求均视为 VIRTIO_I2C_MSG_ERR。

(devicenormative:device-types-i2c-adapter-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

设备**必须**提供 `VIRTIO_I2C_F_ZERO_LENGTH_REQUEST` 特性，并**必须**拒绝任何未协商该特性的驱动。

设备**应当**与 {ref}`I2C <intro:i2c>` 中描述的硬件保持行为一致。

设备**不得**改变 `addr` 的值以及 `flags` 的保留位。

对于写请求，设备**不得**改变 `buf` 的值。

对于读请求，设备**必须**按照驱动的请求，将一个长度为“`buf` 的长度”的 I2C 段放入 `buf`。

如果一次收到多个请求，设备**必须**保证 virtqueue 中的请求按顺序处理。

如果一次收到多个请求，而其中部分请求处理失败，设备**必须**将第一个失败请求的 `status` 设为 VIRTIO_I2C_MSG_ERR，并且**可以**将与之同组的其余请求的 `status` 也设为 VIRTIO_I2C_MSG_ERR。

[^tn-fail-next]: **译注**　原文在这里将 `VIRTIO_I2C_FLAGS_FAIL_NEXT` 称为特性。下文将其定义为请求的 `flags` 字段中的标志位。特性位列表和驱动要求中强制协商的特性是 `VIRTIO_I2C_F_ZERO_LENGTH_REQUEST`。
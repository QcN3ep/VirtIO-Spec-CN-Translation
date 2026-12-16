(sec:device-types-i2c-adapter-device)=
# I2C 适配器设备

virtio-i2c 是一个虚拟 I2C 适配器设备。它让客户机可以灵活地组织和使用主机上受 I2C 控制的设备：把主机中由 ACPI 描述的 I2C 节点挂到虚拟 I2C 适配器上，客户机就能直接与这些设备通信，既不必改动驱动，也不必为它们额外添加驱动。

(sec:device-types-i2c-adapter-device-device-id)=
## 设备 ID

34

(sec:device-types-i2c-adapter-device-virtqueues)=
## virtqueue

0
: requestq

(sec:device-types-i2c-adapter-device-feature-bits)=
## 特性位

VIRTIO_I2C_F_ZERO_LENGTH_REQUEST (0)
: 设备支持零长度 I2C 请求和 `VIRTIO_I2C_FLAGS_M_RD` 标志。
  这一特性必须实现。

::::{note}
`VIRTIO_I2C_FLAGS_M_RD` 标志在本规范最初的实现中并不存在，当时传输方向
（读还是写）是靠缓冲区本身的权限（只读或只写）推断出来的。这里不必再
兼容旧版规范，因此把 `VIRTIO_I2C_FLAGS_FAIL_NEXT` 定为强制要求。如果
设备不提供这一特性，驱动应当中止与设备的协商。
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

驱动把请求排入 virtqueue，由设备取用。一个请求代表一次 I2C 事务中的若干段，其形式如下：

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

请求中的 `addr` 是受 I2C 控制的设备地址。对 7 位地址模式（A0 … A6）和 10 位地址模式（A0 … A9），`addr` 的格式规定如下：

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

`padding` 用于补齐到一个双字。

请求中的 `flags` 定义如下：

VIRTIO_I2C_FLAGS_FAIL_NEXT(0)
: 用于把若干请求分成一组。对一组请求，驱动在最后一个请求上清掉该位，
      其余请求都置起该位。若该位置起，而设备处理当前请求失败，设备应当
      让下一个请求失败，而不是去执行它。

VIRTIO_I2C_FLAGS_M_RD(1)
: 用于标明该请求是读还是写。若 `flags` 中的 `VIRTIO_I2C_FLAGS_M_RD`
      位置起，该请求称为读请求；若该位未置起，则该请求称为写请求。

`flags` 的其余位目前保留为零，供将来扩展特性使用。

`buf` 是可选的，零长度请求（例如 SMBus 的 "Quick" 命令）中没有它。`buf` 存放一次 I2C 事务中的一段数据，方向取决于 `flags` 字段中 `VIRTIO_I2C_FLAGS_M_RD` 位的取值：读请求时由设备写入，写请求时由设备读出。

请求末尾的 `status` 字节由设备写入：成功为 VIRTIO_I2C_MSG_OK，出错为 VIRTIO_I2C_MSG_ERR。

```c
#define VIRTIO_I2C_MSG_OK     0
#define VIRTIO_I2C_MSG_ERR    1
```

virtio I2C 协议支持“先写后读”的请求，即先一个 I2C 写段、随后一个读段（通常写段给出要读取的受控设备寄存器号），做法是用 `VIRTIO_I2C_FLAGS_FAIL_NEXT` 标志把一组请求串起来。

(sec:device-types-i2c-adapter-device-device-operation-operation-status)=
### 设备操作：操作状态

`addr`、`flags` 以及“`buf` 的长度”由驱动决定，`status` 则由设备的处理结果决定。写请求中，驱动把要写给设备的数据放进 `buf`；读请求中，设备按驱动的要求把从设备读到的数据放进 `buf`。

驱动一次可以只发一个请求，也可以发多个请求。virtqueue 中的请求按顺序排队，也按顺序处理。

如果驱动一次发了多个请求，而设备处理其中一些时失败，那么设备需要把第一个失败请求的 `status` 置为 VIRTIO_I2C_MSG_ERR。对与第一个失败请求同组的其余请求，驱动需要一律按 VIRTIO_I2C_MSG_ERR 对待，不管它们的 `status` 是什么；设备则要按 VIRTIO_I2C_FLAGS_FAIL_NEXT 位把它们判为失败，而不是去执行它们。

(drivernormative:device-types-i2c-adapter-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**必须**接受 `VIRTIO_I2C_F_ZERO_LENGTH_REQUEST` 特性；如果设备不提供这一特性，驱动**必须**中止与设备的协商。

发送请求之前，驱动**必须**先设置 `addr` 和 `flags`。

驱动**必须**把 `flags` 的保留位设为零。

对零长度请求，驱动**不得**发送 `buf`。

对读请求，如果设备返回的最终 `status` 是 VIRTIO_I2C_MSG_ERR，驱动**不得**使用 `buf`。

读操作时缓冲区对设备是只写的，驱动**必须**设置 `VIRTIO_I2C_FLAGS_M_RD` 标志。

写操作时缓冲区对设备是只读的，驱动**不得**设置 `VIRTIO_I2C_FLAGS_M_RD` 标志。

一次要发多个请求时，驱动**必须**按顺序把它们排队。

一次发送多个请求，而设备返回的 `status` 中有 VIRTIO_I2C_MSG_ERR 时，驱动**必须**把第一个失败的请求，以及与它同组的其余请求，一律按 VIRTIO_I2C_MSG_ERR 对待。

(devicenormative:device-types-i2c-adapter-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

设备**必须**提供 `VIRTIO_I2C_F_ZERO_LENGTH_REQUEST` 特性，并**必须**拒绝任何未协商该特性的驱动。

设备**应当**与 {ref}`I2C <intro:i2c>` 所述的硬件行为保持一致。

设备**不得**改变 `addr` 的取值，也**不得**改变 `flags` 的保留位。

对写请求，设备**不得**改变 `buf` 的取值。

对读请求，设备**必须**按驱动的要求，把长度为“`buf` 的长度”的一段 I2C 数据放进 `buf`。

一次收到多个请求时，设备**必须**保证 virtqueue 中的请求按顺序处理。

一次收到多个请求，而其中一些处理失败时，设备**必须**把第一个失败请求的 `status` 置为 VIRTIO_I2C_MSG_ERR，并且**可以**把与它同组的其余请求的 `status` 也置为 VIRTIO_I2C_MSG_ERR。
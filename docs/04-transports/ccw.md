(sec:virtio-transport-options-virtio-over-channel-i-o)=
# 通道 I/O 上的 Virtio

基于 S/390 的虚拟机既不支持 PCI，也不支持 MMIO，因此需要另有一套传输方式。

virtio-ccw 沿用 S/390 上大多数设备所用的标准通道 I/O 机制。一台控制单元类型特殊的虚拟通道设备充当 virtio 设备的代理（类似 virtio-pci 借用 PCI 设备的方式），virtio 设备的配置和操作大部分都通过通道命令完成。这样一来，virtio 设备可以用操作系统的标准算法发现，要支持 virtio，主要就是支持一种新的控制单元类型。

S/390 是大端机器，所以通道命令传输的数据结构也是大端序的。结构里特意用了 be16、be32、be64 这几种类型，就是为了把这一点写明白。

(sec:virtio-transport-options-virtio-over-channel-i-o-basic-concepts)=
## 基本概念

作为代理设备，virtio-ccw 使用一个挂在通道上的 I/O 控制单元，其控制单元类型为 0x3832，控制单元型号则与所挂 virtio 设备的子系统设备 ID 相对应；访问要经过一条虚拟 I/O 子通道和一条类型为 0x32 的虚拟通道路径。这个代理设备可以通过通道子系统的常规设备发现流程找到（通常是一个 STORE SUBCHANNEL 循环），并响应以下基本通道命令：

- NO-OPERATION (0x03)

- BASIC SENSE (0x04)

- TRANSFER IN CHANNEL (0x08)

- SENSE ID (0xe4)

对 virtio-ccw 代理设备来说，SENSE ID 会返回下面的信息：

::::{list-table}
:header-rows: 1

* - 字节
  - 说明
  - 内容
* - 0
  - 保留
  - 0xff
* - 1-2
  - 控制单元类型
  - 0x3832
* - 3
  - 控制单元型号
  - \<virtio device id\>
* - 4-5
  - 设备类型
  - 全零（未设置）
* - 6
  - 设备型号
  - 全零（未设置）
* - 7-255
  - 扩展 SenseId 数据
  - 全零（未设置）
::::

virtio-ccw 代理设备为以下几件事提供便利：

- 发现并挂接 virtio 设备（如上所述）。

- 初始化 virtqueue 和传输专属设施（使用 virtio 专用的通道命令）。

- 发送通知（通过 hypercall，以及 I/O 中断与指示位的组合）。

(sec:virtio-transport-options-virtio-over-channel-i-o-basic-concepts-channel-commands-for-virtio)=
### 用于 Virtio 的通道命令

除基本通道命令之外，virtio-ccw 还定义了一组用于配置和操作 virtio 的通道命令：

```c
#define CCW_CMD_SET_VQ 0x13
#define CCW_CMD_VDEV_RESET 0x33
#define CCW_CMD_SET_IND 0x43
#define CCW_CMD_SET_CONF_IND 0x53
#define CCW_CMD_SET_IND_ADAPTER 0x73
#define CCW_CMD_READ_FEAT 0x12
#define CCW_CMD_WRITE_FEAT 0x11
#define CCW_CMD_READ_CONF 0x22
#define CCW_CMD_WRITE_CONF 0x21
#define CCW_CMD_WRITE_STATUS 0x31
#define CCW_CMD_READ_VQ_CONF 0x32
#define CCW_CMD_SET_VIRTIO_REV 0x83
#define CCW_CMD_READ_STATUS 0x72
```

(sec:virtio-transport-options-virtio-over-channel-i-o-basic-concepts-notifications)=
### 通知

可用缓冲区通知通过 hypercall 实现，驱动不需要额外设置。可用缓冲区通知的工作过程见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification>` 节。

已用缓冲区通知则做成所谓的“经典 I/O 中断”或“适配器 I/O 中断”，用哪一种取决于传输层的协商结果。两种方式的初始化分别见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-classic-queue-indicators>` 节和第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators>` 节，工作过程分别见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-classic-i-o-interrupts>` 节和第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts>` 节。

配置变更通知使用所谓的经典 I/O 中断。初始化见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-configuration-change-indicators>` 节，工作过程见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-classic-i-o-interrupts>` 节。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-basic-concepts)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：基本概念

virtio-ccw 设备的行为与普通通道设备一致，具体规定见 {ref}`[S390 PoP] <intro:s390-pop>` 和 {ref}`[S390 Common I/O] <intro:s390-common-i-o>`。主要有以下几点：

- 对于任何不支持的命令，设备**必须**给出单元检查（unit check），并带命令拒绝（command reject）。

- 如果驱动没有对某条通道命令抑制长度检查，而实际长度与期望长度不符，设备**必须**按体系结构的规定给出子通道状态。

- 如果驱动对某条通道命令抑制了长度检查，而传输的数据不足以处理该命令，设备**必须**给出校验条件（check condition）；若驱动提交的缓冲区过长，设备**应当**接受该命令。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-basic-concepts)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：基本概念

virtio-ccw 设备的驱动**必须**检查控制单元类型是否为 0x3832，并**必须**忽略设备类型和型号。

即使驱动对某条通道命令抑制了长度检查，也**应当**尽量给出正确的长度。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization)=
## 设备初始化

virtio-ccw 用若干条通道命令来完成设备设置。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision)=
### 设置 Virtio 修订版本

驱动发出 CCW_CMD_SET_VIRTIO_REV，用来设定它打算用哪个版本的 virtio-ccw 传输来驱动设备。该命令使用如下通信结构：

```c
struct virtio_rev_info {
        be16 revision;
        be16 length;
        u8 data[];
};
```

`revision` 是期望的修订版本号，`length` 是数据部分的长度，`data` 放与修订版本相关的附加选项。

支持以下取值：

::::{list-table}
:header-rows: 1

* - `revision`
  - `length`
  - `data`
  - 备注
* - 0
  - 0
  - \<empty\>
  - 传统接口；仅过渡设备使用
* - 1
  - 0
  - \<empty\>
  - Virtio 1
* - 2
  - 0
  - \<empty\>
  - 支持 CCW_CMD_READ_STATUS
* - 3-n
  -
  -
  - 保留给后续修订版本
::::

需要注意，virtio 标准的版本变化不一定对应 virtio-ccw 修订版本的变化。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设置 Virtio 修订版本

对于任何不支持的 `revision`，设备**必须**给出单元检查并带命令拒绝。`revision`、`length` 和 `data` 的任何非法组合，同样**必须**给出单元检查并带命令拒绝。非过渡设备**必须**拒绝修订版本号 0。

对于驱动所选修订版本中未包含的任何 virtio-ccw 专用通道命令，设备**应当**以命令拒绝作答。

驱动成功选定某个修订版本之后，设备对任何试图改选其他修订版本的请求都**必须**以命令拒绝作答。

从相关子通道被启用开始，直到驱动成功设定修订版本为止，设备**必须**把修订版本视为未设定。这意味着修订版本不会在子通道禁用再启用之后保留下来。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设置 Virtio 修订版本

驱动**应当**先尝试设定自己支持的最高修订版本，遇到命令拒绝再依次往低版本试。

设定修订版本之前，驱动**不得**发出任何其他 virtio-ccw 专用通道命令。

驱动成功选定某个修订版本之后，**不得**再试图改选其他修订版本。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision-legacy-interfaces-a-note-on-setting-the-virtio-revision)=
#### 传统接口：关于设置 Virtio 修订版本的说明

传统设备不支持 CCW_CMD_SET_VIRTIO_REV，会以命令拒绝作答。遇到这种情况，非过渡驱动**必须**放弃操作该设备；过渡驱动则**必须**按“已设定为修订版本 0”来操作该设备。

传统驱动在发出其他 virtio-ccw 专用通道命令之前，不会先发 CCW_CMD_SET_VIRTIO_REV。因此非过渡设备对这类尝试**必须**一律以命令拒绝作答。过渡设备遇到这种情况，**必须**假定对方是传统驱动，并按驱动已选定修订版本 0 继续处理。这意味着设备**必须**拒绝所有对修订版本 0 无效的命令，包括随后发来的 CCW_CMD_SET_VIRTIO_REV。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue)=
### 配置 virtqueue

驱动发出 CCW_CMD_READ_VQ_CONF，以取得队列的相关信息。该命令使用下面的结构进行通信：

```c
struct vq_config_block {
        be16 index;
        be16 max_queue_size; /* previously known as max_num */
};
```

队列 `index` 可用的缓冲区数量通过 `max_queue_size` 返回。

随后驱动发出 CCW_CMD_SET_VQ，把队列所用的位置告知设备。传输的结构是：

```c
struct vq_info_block {
        be64 desc;
        be32 res0;
        be16 index;
        be16 size; /* previously known as num */
        be64 driver;
        be64 device;
};
```

`desc`、`driver` 和 `device` 分别是队列 `index` 的描述符区、可用区和已用区在客户机中的地址。实际的 virtqueue 长度（已分配的缓冲区数量）通过 `size` 传输。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：配置 virtqueue

`res0` 为保留字段，设备**必须**忽略。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue-legacy-interface-a-note-on-configuring-a-virtqueue)=
#### 传统接口：关于配置 virtqueue 的说明

对于传统驱动，或选定了修订版本 0 的驱动，CCW_CMD_SET_VQ 使用下面这个通信块：

```c
struct vq_info_block_legacy {
        be64 queue;
        be32 align;
        be16 index;
        be16 size; /* previously known as num */
};
```

`queue` 是队列 `index` 在客户机中的地址，`size` 是缓冲区数量，`align` 是对齐值。队列布局遵循 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout>`。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information)=
### 传递状态信息

驱动通过 CCW_CMD_WRITE_STATUS 命令改变设备状态，该命令传输一个 8 位状态值。

如 {numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-feature-bits>` 所述，设备有时会没能写入 `device status` 字段。比如在设备初始化期间，它可能没能接受 FEATURES_OK 状态位。

从修订版本 2 起定义了 CCW_CMD_READ_STATUS：它从设备读回一个 8 位状态值，作用与 CCW_CMD_WRITE_STATUS 相反。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：传递状态信息

如果设备对 CCW_CMD_WRITE_STATUS 命令给出单元检查并带命令拒绝，驱动**必须**认为设备没能写入状态，`device status` 字段仍保持原值。

如果至少协商到修订版本 2，那么在检测到配置变更之后，驱动**应当**用 CCW_CMD_READ_STATUS 命令取回 `device status` 字段。

如果没有协商到修订版本 2，驱动**不得**试图发出 CCW_CMD_READ_STATUS 命令。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：传递状态信息

如果设备没能把 `device status` 字段设成驱动写入的值，设备**必须**保证该字段保持不变，并**必须**给出单元检查并带命令拒绝。

如果至少协商到修订版本 2，那么在收到 CCW_CMD_READ_STATUS 命令时，设备**必须**返回当前的 `device status` 字段。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-handling-device-features)=
### 处理设备特性

特性位按 32 位值的数组排列，总共 8192 个特性位。特性位采用小端字节序。

处理特性的 CCW 命令使用如下通信块：

```c
struct virtio_feature_desc {
        le32 features;
        u8 index;
};
```

`features` 是当前访问的 32 个特性位，`index` 指明访问的是哪一组特性位值。结构末尾没有填充，长度正好 5 字节。

客户机通过 CCW_CMD_READ_FEAT 命令取得设备的特性集合：设备把 `index` 所指的那一组特性写入 `features`。

驱动要向设备表明自己支持哪些特性，则使用 CCW_CMD_WRITE_FEAT 命令，给出一组 `features`/`index`。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-device-configuration)=
### 设备配置

设备的配置空间位于主机内存中。

驱动要读取配置空间，使用 CCW_CMD_READ_CONF，并指定一块客户机内存供设备写入。

要修改配置信息，驱动使用 CCW_CMD_WRITE_CONF，并指定一块客户机内存供设备读取。

这两种情况下传输的都是完整的配置空间。这样一来，驱动可以把新旧配置空间作比较，并在配置发生变化时于内部维护一个生成计数。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators)=
### 设置指示位

为了设置主机 → 客户机通知所用的指示位，驱动要按自己的选择使用不同的通道命令：virtqueue 通知可以走绑定在子通道上的传统 I/O 中断，也可以走适配器 I/O 中断。对同一个设备来说，这两种机制互斥。

配置变更指示位则只提供了基于传统 I/O 中断的机制，无论 virtqueue 通知用的是传统 I/O 中断还是适配器 I/O 中断。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-classic-queue-indicators)=
#### 设置经典队列指示位

经典 I/O 中断通知所用的指示位，每个 virtio-ccw 代理设备占一个 64 位值。

驱动用 CCW_CMD_SET_IND 命令告知这些指示位的位置；命令指向的位置里存放着一个 64 位值，即指示位在客户机中的地址。

如果驱动已经用 CCW_CMD_SET_IND_ADAPTER 设置过两段式队列指示位，那么设备对之后任何 CCW_CMD_SET_IND 命令都**必须**给出单元检查并带命令拒绝。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-configuration-change-indicators)=
#### 设置配置变更指示位

配置变更的主机 → 客户机通知所用的指示位，每个 virtio-ccw 代理设备占一个 64 位值。

驱动用 CCW_CMD_SET_CONF_IND 命令告知这些指示位的位置；命令指向的位置里存放着一个 64 位值，即指示位在客户机中的地址。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators)=
#### 设置两段式队列指示位

适配器 I/O 中断通知所用的指示位分两级：

- 一个汇总指示字节，覆盖一个或多个 virtio-ccw 代理设备的 virtqueue

- 一组连续的指示位，对应一个 virtio-ccw 代理设备的各 virtqueue

驱动用 CCW_CMD_SET_IND_ADAPTER 命令告知汇总指示位和队列指示位的位置，负载如下：

```c
struct virtio_thinint_area {
        be64 summary_indicator;
        be64 indicator;
        be64 bit_nr;
        u8 isc;
} __attribute__ ((packed));
```

`summary_indicator` 是 8 位汇总指示位在客户机中的地址。
`indicator` 是一块区域的客户机地址，各设备的指示位就放在这块区域里，从 `bit_nr` 开始，设备的每个 virtqueue 占一位。位号从左边算起，即第一个字节的最高位是 0 号位。
`isc` 是适配器 I/O 中断要使用的 I/O 中断子类，它可以与该 virtio-ccw 代理设备子通道所用的 isc 不同。
结构末尾没有填充，长度正好 25 字节。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设置两段式队列指示位

如果驱动已经用 CCW_CMD_SET_IND 设置过经典队列指示位，那么设备对之后任何 CCW_CMD_SET_IND_ADAPTER 命令都**必须**给出单元检查并带命令拒绝。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-legacy-interfaces-a-note-on-setting-up-indicators)=
#### 传统接口：关于设置指示位的说明

有些传统设备只支持经典队列指示位，这种情况下它们不认识 CCW_CMD_SET_IND_ADAPTER，会直接拒绝。不过也有部分传统设备支持两段式队列指示位，驱动用 CCW_CMD_SET_IND_ADAPTER 就能顺利设置好。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation)=
## 设备操作

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification)=
### 主机 → 客户机通知

主机 → 客户机通知有两种工作方式：经典 I/O 中断和适配器 I/O 中断。用哪一种由驱动决定——它设置队列指示位时用的是 CCW_CMD_SET_IND 还是 CCW_CMD_SET_IND_ADAPTER。

配置变更则始终使用经典 I/O 中断。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-classic-i-o-interrupts)=
#### 通过经典 I/O 中断通知

如果驱动用 CCW_CMD_SET_IND 设置队列指示位，设备就会用经典 I/O 中断来做 virtqueue 活动的主机 → 客户机通知。

要通知驱动某个 virtqueue 有缓冲区，设备会在客户机提供的指示位中置起对应位。如果该子通道上还没有待处理的中断，设备会主动产生一次非请求 I/O 中断。

设备要通知配置变更，就在配置指示位中置起 0 号位，需要时再产生一次非请求 I/O 中断。即使队列通知用的是适配器 I/O 中断，这一条同样适用。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts)=
#### 通过适配器 I/O 中断通知

如果驱动用 CCW_CMD_SET_IND_ADAPTER 设置队列指示位，设备就会用适配器 I/O 中断来做 virtqueue 活动的主机 → 客户机通知。

要通知驱动某个 virtqueue 有缓冲区，设备在客户机提供的指示区中按对应偏移置位，把客户机提供的汇总指示位置为 0x01，并针对相应的中断子类产生一次适配器 I/O 中断。

驱动处理适配器 I/O 中断，推荐按下面的顺序：

- 先处理该汇总指示位对应的所有队列指示位。

- 清除汇总指示位，随后做一次同步（内存屏障）。

- 再处理一遍该汇总指示位对应的所有队列指示位。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：通过适配器 I/O 中断通知

只有在发出通知之前汇总指示位尚未置起时，设备才**应当**产生适配器 I/O 中断。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：通过适配器 I/O 中断通知

驱动收到适配器 I/O 中断后，**必须**先清除汇总指示位，再处理各队列指示位。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-legacy-interfaces-a-note-on-host-guest-notification)=
#### 传统接口：关于主机 → 客户机通知的说明

传统设备和驱动只支持经典队列指示位，因此主机 → 客户机通知总是通过经典 I/O 中断完成。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification)=
### 客户机 → 主机通知

驱动要通知设备某个 virtqueue 上有缓冲区，可惜没法用通道命令（通道 I/O 的异步特性与主机块 I/O 后端配合得不好）。它改用 subcode 为 3 的 diagnose 0x500 调用，在调用中指明队列，具体如下：

::::{list-table}
:header-rows: 1

* - GPR
  - 输入值
  - 输出值
* - 1
  - 0x3
  -
* - 2
  - 子通道 ID
  - 主机 Cookie
* - 3
  - 通知数据
  -
* - 4
  - 主机 Cookie
  -
::::

未协商 VIRTIO_F_NOTIFICATION_DATA 时，`Notification data` 就是 virtqueue 索引。

协商了 VIRTIO_F_NOTIFICATION_DATA 时，该值的格式如下：

```{literalinclude} ../code/notifications-be.c
:language: c
```

各字段的含义见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：客户机 → 主机通知

设备**必须**忽略 GPR2 中从左数起的 0–31 位。这样，传递子通道 ID 的方式就与现有 I/O 指令保持一致。

设备**可以**在 GPR2 中返回一个 64 位主机 Cookie，以加快通知的执行。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：客户机 → 主机通知

每次通知时，驱动**应当**把上一次通知中从 GPR2 收到的主机 Cookie 通过 GPR4 传回去。

::::{note}
例如：

```c
info->cookie = do_notify(schid,
                         virtqueue_get_queue_index(vq),
                         info->cookie);
```
::::

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices)=
### 复位设备

驱动复位设备时发送 CCW_CMD_VDEV_RESET 命令，该命令不带任何负载。

设备通过 CCW_CMD_VDEV_RESET 通道命令成功结束来表示 virtio 复位已完成。具体说来，这条命令不仅触发复位，而且命令成功结束时，复位本身也已经做完了。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：复位设备

设备**必须**先完成 virtio 复位，并把 `device status` 重新初始化为零，然后才能让 CCW_CMD_VDEV_RESET 命令成功结束。

设备一旦表示 CCW_CMD_VDEV_RESET 命令已成功结束，就**不得**再发送通知，也**不得**再与各队列交互。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：复位设备

CCW_CMD_VDEV_RESET 通道命令成功结束后，驱动**可以**直接认为 virtio 复位已完成；不过它**也可以**再通过 CCW_CMD_READ_STATUS 读一次 `device status`，确认其值为 0，以此核实复位确实完成。

(sec:virtio-transport-options-virtio-over-channel-i-o-features-reserved-for-future-use)=
## 保留备将来使用的特性

使用通道 I/O 上的 Virtio 的设备和驱动不支持以下特性：

- VIRTIO_F_ADMIN_VQ

- VIRTIO_F_RING_RESET

- 共享内存区域，包括 VIRTIO_PMEM_F_SHMEM_REGION

这些特性保留备将来使用。
(sec:virtio-transport-options-virtio-over-channel-i-o)=
# 通道 I/O 上的 Virtio

基于 S/390 的虚拟机既不支持 PCI，也不支持 MMIO，因此需要另一种传输方式。

virtio-ccw 采用 S/390 上大多数设备所使用的基于通道 I/O 的标准机制。一个具有特殊控制单元类型的虚拟通道设备充当 virtio 设备的代理（类似于 virtio-pci 使用 PCI 设备的方式），virtio 设备的配置和操作（主要）通过通道命令完成。这意味着可以通过操作系统的标准算法发现 virtio 设备，而添加 virtio 支持主要就是支持一种新的控制单元类型。

由于 S/390 是大端机器，通过通道命令传输的数据结构均采用大端序。所用的 `be16`、`be32` 和 `be64` 类型明确体现了这一点。[^tn-ccw-endianness]

(sec:virtio-transport-options-virtio-over-channel-i-o-basic-concepts)=
## 基本概念

作为代理设备，virtio-ccw 使用一个连接在通道上的 I/O 控制单元，该控制单元具有特殊的控制单元类型（0x3832），其控制单元型号与所连接 virtio 设备的子系统设备 ID 相对应，并通过一条虚拟 I/O 子通道和一条类型为 0x32 的虚拟通道路径进行访问。该代理设备可以通过常规的通道子系统设备发现过程（通常是一个 STORE SUBCHANNEL 循环）发现，并响应以下基本通道命令：

- NO-OPERATION (0x03)

- BASIC SENSE (0x04)

- TRANSFER IN CHANNEL (0x08)

- SENSE ID (0xe4)

对于 virtio-ccw 代理设备，SENSE ID 返回以下信息：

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

virtio-ccw 代理设备支持以下功能：

- 发现并连接 virtio 设备（如上所述）。

- 初始化 virtqueue 和传输方式专用设施（使用 virtio 专用通道命令）。

- 通知（通过 hypercall，以及 I/O 中断与指示位的组合）。

(sec:virtio-transport-options-virtio-over-channel-i-o-basic-concepts-channel-commands-for-virtio)=
### 用于 Virtio 的通道命令

除基本通道命令之外，virtio-ccw 还定义了一组与 virtio 配置和操作相关的通道命令：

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

可用缓冲区通知以 hypercall 的形式实现，驱动无需额外设置。可用缓冲区通知的操作见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification>` 节。

已用缓冲区通知根据传输层协商的结果，以所谓的经典 I/O 中断或适配器 I/O 中断的形式实现。两者的初始化分别见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-classic-queue-indicators>` 节和第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators>` 节，各自的操作分别见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-classic-i-o-interrupts>` 节和第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts>` 节。

配置变更通知使用所谓的经典 I/O 中断实现。其初始化见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-configuration-change-indicators>` 节，操作见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-classic-i-o-interrupts>` 节。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-basic-concepts)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：基本概念

virtio-ccw 设备的行为与 {ref}`[S390 PoP] <intro:s390-pop>` 和 {ref}`[S390 Common I/O] <intro:s390-common-i-o>` 中规定的普通通道设备相同。具体而言：

- 对于任何不支持的命令，设备**必须**给出带命令拒绝（command reject）的单元检查（unit check）。

- 如果驱动没有对某条通道命令抑制长度检查，则当实际长度与期望长度不符时，设备**必须**按体系结构中的详细规定给出子通道状态。

- 如果驱动对某条通道命令抑制了长度检查，则当传输的数据不足以处理该命令时，设备**必须**给出检查条件（check condition）。如果驱动提交的缓冲区过长，设备**应当**接受该命令。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-basic-concepts)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：基本概念

virtio-ccw 设备的驱动**必须**检查控制单元类型是否为 0x3832，并且**必须**忽略设备类型和设备型号。

即使驱动对某条通道命令抑制了长度检查，也**应当**尽量在该命令中提供正确的长度。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization)=
## 设备初始化

virtio-ccw 使用若干通道命令来设置设备。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision)=
### 设置 Virtio 修订版本

驱动发出 CCW_CMD_SET_VIRTIO_REV，以设置它打算用来驱动设备的 virtio-ccw 传输方式修订版本。该命令使用以下通信结构：

```c
struct virtio_rev_info {
        be16 revision;
        be16 length;
        u8 data[];
};
```

`revision` 包含期望的修订版本号，`length` 包含数据部分的长度，`data` 包含与修订版本相关的其他期望选项。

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
  - 传统接口；仅限过渡设备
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

注意，virtio 标准的变化不一定对应 virtio-ccw 修订版本的变化。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设置 Virtio 修订版本

对于任何不支持的 `revision`，设备**必须**给出带命令拒绝的单元检查。对于 `revision`、`length` 和 `data` 的任何无效组合，设备同样**必须**给出带命令拒绝的单元检查。非过渡设备**必须**拒绝修订版本号 0。

对于驱动所选修订版本中不包含的任何 virtio-ccw 专用通道命令，设备**应当**以命令拒绝作答。

驱动成功选定某个修订版本之后，对于任何选择其他修订版本的尝试，设备**必须**以命令拒绝作答。

从相关子通道被启用起，直到驱动成功设置修订版本为止，设备**必须**将修订版本视为未设置。这意味着修订版本在相关子通道被禁用后再启用时不会保留。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设置 Virtio 修订版本

驱动**应当**首先尝试设置自己支持的最高修订版本；若收到命令拒绝，则继续尝试更低的修订版本。

在设置修订版本之前，驱动**不得**发出任何其他 virtio-ccw 专用通道命令。

驱动成功选定某个修订版本之后，**不得**再尝试选择其他修订版本。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision-legacy-interfaces-a-note-on-setting-the-virtio-revision)=
#### 传统接口：关于设置 Virtio 修订版本的说明

传统设备不支持 CCW_CMD_SET_VIRTIO_REV，并会以命令拒绝作答。在这种情况下，非过渡驱动**必须**停止尝试操作该设备；过渡驱动**必须**按已成功设置修订版本 0 的情形来操作该设备。

传统驱动在发出其他 virtio-ccw 专用通道命令之前，不会先发出 CCW_CMD_SET_VIRTIO_REV。因此，对于任何此类尝试，非过渡设备**必须**以命令拒绝作答。在这种情况下，过渡设备**必须**假定该驱动是传统驱动，并按驱动已选定修订版本 0 的情形继续处理。这意味着设备**必须**拒绝任何对修订版本 0 无效的命令，包括随后发出的 CCW_CMD_SET_VIRTIO_REV。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue)=
### 配置 virtqueue

驱动发出 CCW_CMD_READ_VQ_CONF，以获取有关某个队列的信息。该命令使用以下结构进行通信：

```c
struct vq_config_block {
        be16 index;
        be16 max_queue_size; /* previously known as max_num */
};
```

队列 `index` 所需的缓冲区数量通过 `max_queue_size` 返回。

随后，驱动发出 CCW_CMD_SET_VQ，将其队列所用的位置告知设备。传输的结构如下：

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

`desc`、`driver` 和 `device` 分别包含队列 `index` 的描述符区域、可用区域和已用区域的客户机地址。实际的 virtqueue 大小（已分配的缓冲区数量）通过 `size` 传输。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：配置 virtqueue

`res0` 为保留字段，设备**必须**忽略该字段。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue-legacy-interface-a-note-on-configuring-a-virtqueue)=
#### 传统接口：关于配置 virtqueue 的说明

对于传统驱动或选定了修订版本 0 的驱动，CCW_CMD_SET_VQ 使用以下通信块：

```c
struct vq_info_block_legacy {
        be64 queue;
        be32 align;
        be16 index;
        be16 size; /* previously known as num */
};
```

`queue` 包含队列 `index` 的客户机地址，`size` 包含缓冲区数量，`align` 包含对齐值。队列布局遵循 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout>`。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information)=
### 传递状态信息

驱动通过 CCW_CMD_WRITE_STATUS 命令更改设备的状态，该命令传输一个 8 位状态值。

如 {numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-feature-bits>` 所述，设备有时无法设置 `device status` 字段：例如，在设备初始化期间，设备可能无法接受 FEATURES_OK 状态位。

修订版本 2 定义了 CCW_CMD_READ_STATUS：该命令从设备读取一个 8 位状态值，其作用与 CCW_CMD_WRITE_STATUS 相反。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：传递状态信息

如果设备对 CCW_CMD_WRITE_STATUS 命令给出带命令拒绝的单元检查，驱动**必须**认为设备未能设置该状态，且 `device status` 字段保留了先前的值。

如果至少协商了修订版本 2，那么在检测到配置变更后，驱动**应当**使用 CCW_CMD_READ_STATUS 命令获取 `device status` 字段。

如果协商的修订版本低于 2，驱动**不得**尝试发出 CCW_CMD_READ_STATUS 命令。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：传递状态信息

如果设备无法将 `device status` 字段设置为驱动写入的值，设备**必须**确保 `device status` 字段保持不变，并且**必须**给出带命令拒绝的单元检查。

如果至少协商了修订版本 2，那么在收到 CCW_CMD_READ_STATUS 命令时，设备**必须**返回当前的 `device status` 字段。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-handling-device-features)=
### 处理设备特性

特性位排列为一个由 32 位值组成的数组，总共 8192 个特性位。特性位采用小端字节序。

处理特性的 CCW 命令使用以下通信块：

```c
struct virtio_feature_desc {
        le32 features;
        u8 index;
};
```

`features` 是当前访问的 32 个特性位，`index` 指明要访问的是哪一组特性位值。结构末尾不添加填充，其长度恰好为 5 字节。

客户机通过 CCW_CMD_READ_FEAT 命令获取设备提供的特性集合。设备将 `index` 处的特性存入 `features`。

驱动使用 CCW_CMD_WRITE_FEAT 命令向设备告知自己支持的特性，并给出一组 `features`/`index` 组合。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-device-configuration)=
### 设备配置

设备的配置空间位于主机内存中。

为从配置空间获取信息，驱动使用 CCW_CMD_READ_CONF，并指定供设备写入的客户机内存。

为更改配置信息，驱动使用 CCW_CMD_WRITE_CONF，并指定供设备读取的客户机内存。

这两种操作都会传输完整的配置空间。因此，驱动可以将新的配置空间与旧版本进行比较，每当配置空间发生变化时，就更新内部维护的版本计数。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators)=
### 设置指示位

设置主机 → 客户机通知所用的指示位时，驱动根据 virtqueue 通知所用的中断类型选择相应的通道命令。驱动可以选择绑定到子通道的经典 I/O 中断或适配器 I/O 中断。对同一设备，这两种机制互斥。

无论 virtqueue 通知使用经典 I/O 中断还是适配器 I/O 中断，配置变更指示位都只支持经典 I/O 中断。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-classic-queue-indicators)=
#### 设置经典队列指示位

每个 virtio-ccw 代理设备用一个 64 位值存放经典 I/O 中断通知所用的指示位。

驱动通过 CCW_CMD_SET_IND 命令告知设备队列指示位的位置，供主机向客户机发送通知。该命令指向一个 64 位值，其中存放着这些指示位的客户机地址。

如果驱动已经通过 CCW_CMD_SET_IND_ADAPTER 命令设置了两段式队列指示位，则对于之后的任何 CCW_CMD_SET_IND 命令，设备**必须**给出带命令拒绝的单元检查。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-configuration-change-indicators)=
#### 设置配置变更指示位

每个 virtio-ccw 代理设备用一个 64 位值存放主机向客户机发送配置变更通知所用的指示位。

驱动通过 CCW_CMD_SET_CONF_IND 命令告知设备配置变更指示位的位置，供主机向客户机发送通知。该命令指向一个 64 位值，其中存放着这些指示位的客户机地址。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators)=
#### 设置两段式队列指示位

适配器 I/O 中断通知采用两级指示机制：

- 一个汇总指示字节，覆盖一个或多个 virtio-ccw 代理设备的 virtqueue

- 一组连续的指示位，对应一个 virtio-ccw 代理设备的 virtqueue

驱动通过 CCW_CMD_SET_IND_ADAPTER 命令告知设备汇总指示字节和队列指示位的位置。该命令的负载如下：

```c
struct virtio_thinint_area {
        be64 summary_indicator;
        be64 indicator;
        be64 bit_nr;
        u8 isc;
} __attribute__ ((packed));
```

`summary_indicator` 存放汇总指示字节（8 位）的客户机地址。`indicator` 存放指示区域的客户机地址。设备的队列指示位从该区域的第 `bit_nr` 位开始，每个 virtqueue 占一位。位号从左向右计数，第一个字节的最高有效位为第 0 位。`isc` 指定适配器 I/O 中断使用的 I/O 中断子类（interruption subclass），其值**可以**与该 virtio-ccw 代理设备的子通道所用的 `isc` 不同。结构末尾没有填充，长度恰好为 25 字节。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设置两段式队列指示位

如果驱动已经通过 CCW_CMD_SET_IND 命令设置了经典队列指示位，则对于之后的任何 CCW_CMD_SET_IND_ADAPTER 命令，设备**必须**给出带命令拒绝的单元检查。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-legacy-interfaces-a-note-on-setting-up-indicators)=
#### 传统接口：关于设置指示位的说明

在某些情况下，传统设备只支持经典队列指示位；此时，由于不认识 CCW_CMD_SET_IND_ADAPTER 命令，它们会拒绝该命令。不过，也有一些传统设备支持两段式队列指示位，驱动能够成功地使用 CCW_CMD_SET_IND_ADAPTER 来设置这些指示位。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation)=
## 设备操作

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification)=
### 主机 → 客户机通知

主机 → 客户机通知有两种操作模式：经典 I/O 中断和适配器 I/O 中断。所用模式由驱动决定，即驱动使用 CCW_CMD_SET_IND 还是 CCW_CMD_SET_IND_ADAPTER 来设置队列指示位。

对于配置变更，驱动始终使用经典 I/O 中断。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-classic-i-o-interrupts)=
#### 通过经典 I/O 中断通知

如果驱动使用 CCW_CMD_SET_IND 命令设置队列指示位，设备将使用经典 I/O 中断进行有关 virtqueue 活动的主机 → 客户机通知。

设备向驱动发送 virtqueue 的已用缓冲区通知时，会将客户机提供的相应队列指示位设为 1。如果该子通道上尚无挂起的中断，设备会产生一个非请求 I/O 中断。

设备向驱动通知配置变更时，会将配置变更指示位中的第 0 位设为 1，并在需要时产生一个非请求 I/O 中断。即使队列通知使用适配器 I/O 中断，配置变更通知也采用这种方式。

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts)=
#### 通过适配器 I/O 中断通知

如果驱动使用 CCW_CMD_SET_IND_ADAPTER 命令设置队列指示位，设备将使用适配器 I/O 中断进行有关 virtqueue 活动的主机 → 客户机通知。

设备向驱动发送 virtqueue 的已用缓冲区通知时，会将客户机提供的指示区域中相应偏移处的位设为 1，并将客户机提供的汇总指示字节设为 0x01。随后，设备针对相应的中断子类产生一个适配器 I/O 中断。

驱动处理适配器 I/O 中断的推荐方式如下：

- 处理与该汇总指示字节关联的所有队列指示位。

- 清除汇总指示字节，随后执行一次同步（内存屏障）。

- 再次处理与该汇总指示字节关联的所有队列指示位。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：通过适配器 I/O 中断通知

设备**应当**仅在发送通知前汇总指示字节尚未设置的情况下产生适配器 I/O 中断。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：通过适配器 I/O 中断通知

驱动收到适配器 I/O 中断后，**必须**先清除汇总指示字节，再处理队列指示位。[^tn-ccw-indicator-order]

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-legacy-interfaces-a-note-on-host-guest-notification)=
#### 传统接口：关于主机 → 客户机通知的说明

由于传统设备和驱动只支持经典队列指示位，主机 → 客户机通知始终通过经典 I/O 中断完成。[^tn-ccw-legacy-indicators]

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification)=
### 客户机 → 主机通知

由于通道 I/O 的异步机制与主机块 I/O 后端配合不佳，驱动无法通过通道命令向设备发送 virtqueue 的可用缓冲区通知。因此，驱动改用子码（subcode）为 3 的 diagnose 0x500 调用，在调用中指明队列，具体如下：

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
  - 通知数据（Notification data）
  -
* - 4
  - 主机 Cookie
  -
::::

未协商 VIRTIO_F_NOTIFICATION_DATA 时，`Notification data` 包含 virtqueue 索引。

协商了 VIRTIO_F_NOTIFICATION_DATA 时，该值的格式如下：

```{literalinclude} ../code/notifications-be.c
:language: c
```

各组成部分的定义参见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：客户机 → 主机通知

设备**必须**忽略 GPR2 的第 0–31 位（从左侧开始计数）。这使子通道 ID 的传递方式与现有 I/O 指令保持一致。

设备**可以**在 GPR2 中返回一个 64 位主机 Cookie，以加快通知的执行。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：客户机 → 主机通知

每次通知时，驱动**应当**使用 GPR4 传递上一次通知中从 GPR2 收到的主机 Cookie。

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

为复位设备，驱动发送 CCW_CMD_VDEV_RESET 命令。该命令不携带任何负载。

设备通过成功结束 CCW_CMD_VDEV_RESET 通道命令来表示 virtio 复位操作已完成。具体而言，该命令不仅会触发复位操作，而且在该命令成功结束时，复位操作就已经完成。

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：复位设备

设备**必须**先完成 virtio 复位操作，并将 `device status` 重新初始化为零，然后才能成功结束 CCW_CMD_VDEV_RESET 命令。

设备在表示 CCW_CMD_VDEV_RESET 命令已成功结束之后，**不得**再发送通知或与队列交互。

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：复位设备

CCW_CMD_VDEV_RESET 通道命令成功结束后，驱动**可以**认为 virtio 复位操作已经完成。驱动也**可以**随后通过 CCW_CMD_READ_STATUS 读取 `device status`，检查其值是否为 0，以核实复位已完成。[^tn-ccw-read-status]

(sec:virtio-transport-options-virtio-over-channel-i-o-features-reserved-for-future-use)=
## 保留供将来使用的特性

使用通道 I/O 上的 Virtio 的设备和驱动不支持以下特性：

- VIRTIO_F_ADMIN_VQ

- VIRTIO_F_RING_RESET

- 共享内存区域，包括 VIRTIO_PMEM_F_SHMEM_REGION

这些特性保留供将来使用。

[^tn-ccw-endianness]: **译注**　第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-handling-device-features>` 节给出了一个例外。传输设备特性位时，`struct virtio_feature_desc` 中的 `features` 字段类型为 `le32`，采用小端序。

[^tn-ccw-indicator-order]: **译注**　原文的推荐流程和驱动要求对首次处理队列指示位的时机说法不同。第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts>` 节建议先处理一遍队列指示位，再清除汇总指示字节、执行内存屏障，随后再处理一遍。本条则要求在处理队列指示位之前先清除汇总指示字节。

[^tn-ccw-legacy-indicators]: **译注**　原文此处称传统设备和驱动只支持经典队列指示位。第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-legacy-interfaces-a-note-on-setting-up-indicators>` 节则明确提到，部分传统设备支持两段式队列指示位，驱动可以通过 CCW_CMD_SET_IND_ADAPTER 设置这些指示位。

[^tn-ccw-read-status]: **译注**　这里的回读操作受修订版本限制。按第 {numref}`{number} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information>` 节，若协商的修订版本低于 2，驱动不得尝试发出 CCW_CMD_READ_STATUS 命令。

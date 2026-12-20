(sec:device-types-input-device)=
# 输入设备

virtio 输入设备可以用来创建虚拟的人机接口设备，例如键盘、鼠标和数位板。每个 virtio 输入设备实例代表一个这样的输入设备。设备行为与 Linux 中的 evdev 层保持一致，从而便于在 evdev 之上实现透传。

本规范规定 evdev 事件如何通过 virtio 传输，以及驱动如何发现设备支持哪些事件。但本规范不定义输入事件的语义，因为语义取决于具体的 evdev 实现。关于 Linux 输入设备所用的事件列表，请参见 Linux 源码树中的 [include/uapi/linux/input-event-codes.h](https://git.kernel.org/cgit/linux/kernel/git/torvalds/linux.git/tree/include/uapi/linux/input-event-codes.h)。

(sec:device-types-input-device-device-id)=
## 设备 ID

18

(sec:device-types-input-device-virtqueues)=
## virtqueue

0
: eventq

1
: statusq

(sec:device-types-input-device-feature-bits)=
## 特性位

无。

(sec:device-types-input-device-device-configuration-layout)=
## 设备配置布局

设备配置包含客户机处理该设备所需的全部信息，其中最重要的是设备所支持的事件。

```c
enum virtio_input_config_select {
	VIRTIO_INPUT_CFG_UNSET      = 0x00,
	VIRTIO_INPUT_CFG_ID_NAME    = 0x01,
	VIRTIO_INPUT_CFG_ID_SERIAL  = 0x02,
	VIRTIO_INPUT_CFG_ID_DEVIDS  = 0x03,
	VIRTIO_INPUT_CFG_PROP_BITS  = 0x10,
	VIRTIO_INPUT_CFG_EV_BITS    = 0x11,
	VIRTIO_INPUT_CFG_ABS_INFO   = 0x12,
};

struct virtio_input_absinfo {
	le32  min;
	le32  max;
	le32  fuzz;
	le32  flat;
	le32  res;
};

struct virtio_input_devids {
	le16  bustype;
	le16  vendor;
	le16  product;
	le16  version;
};

struct virtio_input_config {
	u8    select;
	u8    subsel;
	u8    size;
	u8    reserved[5];
	union {
		char string[128];
		u8   bitmap[128];
		struct virtio_input_absinfo abs;
		struct virtio_input_devids ids;
	} u;
};
```

要查询某一项特定信息，驱动相应地设置 `select` 和 `subsel`，然后检查 `size`，以确定有多少可用信息。如果没有可用信息，`size` 可以为零。字符串不包含 NUL 终止符。下文同时给出相关的 evdev ioctl 名称以供参考。

VIRTIO_INPUT_CFG_ID_NAME
: `subsel` 为零。在 `u.string` 中返回设备名称。

  与 Linux evdev 设备的 EVIOCGNAME ioctl 类似。

VIRTIO_INPUT_CFG_ID_SERIAL
: `subsel` 为零。在 `u.string` 中返回设备序列号。

VIRTIO_INPUT_CFG_ID_DEVIDS
: `subsel` 为零。在 `u.ids` 中返回设备的 ID 信息。

  与 Linux evdev 设备的 EVIOCGID ioctl 类似。

VIRTIO_INPUT_CFG_PROP_BITS
: `subsel` 为零。在 `u.bitmap` 中返回设备的输入属性。位图中的各个位对应底层 evdev 实现所使用的 INPUT_PROP_* 常量。

  与 Linux evdev 设备的 EVIOCGPROP ioctl 类似。

VIRTIO_INPUT_CFG_EV_BITS
: `subsel` 使用底层 evdev 实现中的 EV_* 常量指定事件类型。如果 `size` 不为零，则表示支持该事件类型，并在 `u.bitmap` 中返回所支持事件码的位图。位图中的各个位对应由实现定义的输入事件码，例如按键或指点设备的坐标轴。

  与 Linux evdev 设备的 EVIOCGBIT ioctl 类似。

VIRTIO_INPUT_CFG_ABS_INFO
: `subsel` 使用底层 evdev 实现中的 ABS_* 常量指定绝对坐标轴。该坐标轴的信息在 `u.abs` 中返回。

  与 Linux evdev 设备的 EVIOCGABS ioctl 类似。

(sec:device-types-input-device-device-initialization)=
## 设备初始化

1. 查询设备所支持的事件类型和事件码。

2. 向 eventq 中填充接收缓冲区。

(drivernormative:device-types-input-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

查询设备配置时，驱动**必须**同时设置 `select` 和 `subsel`，设置顺序不限。

驱动**不得**写入除 `select` 和 `subsel` 以外的配置字段。

访问配置信息之前，驱动**应当**先检查 `size` 字段。

(devicenormative:device-types-input-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备初始化

如果设备不支持给定的 `select` 和 `subsel` 组合，则**必须**将 `size` 字段设为零。

(sec:device-types-input-device-device-operation)=
## 设备操作

1. 输入事件（例如按键和按钮的按下与释放事件，以及指点设备的移动事件）由设备通过 eventq 发送给驱动。

2. 状态反馈（例如键盘 LED 更新）由驱动通过 statusq 发送给设备。

3. 两个队列使用相同的 virtio_input_event 结构。`type`、`code` 和 `value` 按照 Linux 输入层（evdev）接口填写，区别在于这些字段采用小端字节序，而 evdev ioctl 接口使用本机字节序。

```c
struct virtio_input_event {
	le16 type;
	le16 code;
	le32 value;
};
```

(drivernormative:device-types-input-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**应当**使 eventq 中始终填充有缓冲区。这些缓冲区**必须**是设备可写的，且大小**必须**不小于 struct virtio_input_event。

驱动放入 statusq 的缓冲区，大小**必须**不小于 struct virtio_input_event。

驱动**应当**忽略 eventq 中无法识别的输入事件。注意，evdev 设备通常通过发送冗余事件来保持向后兼容，并依赖接收方只使用其能理解的事件、忽略其余事件。

(devicenormative:device-types-input-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

如果 eventq 中没有足够的可用缓冲区，设备**可以**丢弃输入事件。如果若干输入事件属于构成一次输入设备更新的事件序列，设备**不应当**丢弃其中的单个事件。例如，一次指点设备更新通常由若干输入事件组成（每个坐标轴一个），并以一个 EV_SYN 事件结束。设备**应当**缓存或丢弃整个序列。
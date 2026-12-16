(sec:device-types-input-device)=
# 输入设备

virtio 输入设备可以用来创建虚拟的人机接口设备，比如键盘、鼠标和数位板。每个 virtio 输入设备实例代表一个这样的输入设备。设备行为与 Linux 的 evdev 层一致，因此基于 evdev 做透传实现很容易。

本规范规定 evdev 事件如何通过 virtio 传输，以及驱动如何发现设备支持哪些事件。至于输入事件本身的语义，本规范不作规定，因为这取决于具体的 evdev 实现。Linux 输入设备所用的事件列表，见 Linux 源码树中的 [include/uapi/linux/input-event-codes.h](https://git.kernel.org/cgit/linux/kernel/git/torvalds/linux.git/tree/include/uapi/linux/input-event-codes.h)。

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

设备配置存放客户机处理该设备所需的全部信息，其中最重要的是支持哪些事件。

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

驱动要查询某一项信息时，先相应地设置 `select` 和 `subsel`，再检查 `size`，看有多少信息可取。没有信息可取时 `size` 为零。字符串末尾不带 NUL 终止符。为便于对照，下面同时给出相关的 evdev ioctl 名称。

VIRTIO_INPUT_CFG_ID_NAME
: `subsel` 为零。
  返回设备名称，放在 `u.string` 中。

  与 Linux evdev 设备的 EVIOCGNAME ioctl 类似。

VIRTIO_INPUT_CFG_ID_SERIAL
: `subsel` 为零。
  返回设备序列号，放在 `u.string` 中。

VIRTIO_INPUT_CFG_ID_DEVIDS
: `subsel` 为零。
  返回设备的 ID 信息，放在 `u.ids` 中。

  与 Linux evdev 设备的 EVIOCGID ioctl 类似。

VIRTIO_INPUT_CFG_PROP_BITS
: `subsel` 为零。
  返回设备的输入属性，放在 `u.bitmap` 中。位图中的各个位对应
  底层 evdev 实现所用的 INPUT_PROP_* 常量。

  与 Linux evdev 设备的 EVIOCGPROP ioctl 类似。

VIRTIO_INPUT_CFG_EV_BITS
: `subsel` 用底层 evdev 实现中的 EV_* 常量指定事件类型。
  若 `size` 非零，说明支持该事件类型，并在 `u.bitmap` 中返回
  受支持事件码的位图。位图中的各个位对应实现定义的输入事件码，
  例如按键或指点设备的坐标轴。

  与 Linux evdev 设备的 EVIOCGBIT ioctl 类似。

VIRTIO_INPUT_CFG_ABS_INFO
: `subsel` 用底层 evdev 实现中的 ABS_* 常量指定绝对坐标轴。
  该坐标轴的信息在 `u.abs` 中返回。

  与 Linux evdev 设备的 EVIOCGABS ioctl 类似。

(sec:device-types-input-device-device-initialization)=
## 设备初始化

1. 查询设备支持哪些事件类型和事件码。

2. 在 eventq 中放入接收缓冲区。

(drivernormative:device-types-input-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

查询设备配置时，驱动**必须**同时设置 `select` 和 `subsel`，两者顺序不限。

除了 `select` 和 `subsel`，驱动**不得**写配置中的其他字段。

读取配置信息之前，驱动**应当**先检查 `size` 字段。

(devicenormative:device-types-input-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备初始化

对于不支持的 `select` 和 `subsel` 组合，设备**必须**把 `size` 字段置为零。

(sec:device-types-input-device-device-operation)=
## 设备操作

1. 按键和按钮的按下、抬起，以及指点设备的移动这类输入事件，
     由设备通过 eventq 发给驱动。

2. 键盘 LED 更新之类的状态反馈，由驱动通过 statusq 发给设备。

3. 两个队列使用同一种 virtio_input_event 结构。`type`、`code`
     和 `value` 按 Linux 输入层（evdev）接口填写，区别在于这些字段
     采用小端字节序，而 evdev ioctl 接口用的是本机字节序。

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

驱动**应当**让 eventq 中始终有缓冲区。这些缓冲区**必须**是设备可写的，且**必须**至少有 struct virtio_input_event 那么大。

驱动放进 statusq 的缓冲区，**必须**至少有 struct virtio_input_event 那么大。

对于 eventq 中不认识的事件，驱动**应当**忽略。要注意，evdev 设备通常靠发送冗余事件来保持向后兼容：它假定接收方只用自己理解的事件，其余一概忽略。

(devicenormative:device-types-input-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

如果 eventq 中可用缓冲区不够，设备**可以**丢弃输入事件。若若干事件构成一次完整的输入设备更新，设备**不应当**只丢掉其中个别事件。例如一次指点设备更新通常由若干输入事件组成，每个坐标轴一个，最后以一个 EV_SYN 事件收尾。设备**应当**要么整组缓存，要么整组丢弃。
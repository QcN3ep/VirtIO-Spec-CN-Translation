(sec:device-types-console-device)=
# 控制台设备

virtio 控制台设备是一种用于数据输入和输出的简单设备。一个设备**可以**有一个或多个端口，每个端口各有一对输入和输出 virtqueue。此外，设备还有一对控制 IO virtqueue。控制 virtqueue 用于在设备与驱动之间传递以下信息：连接任一端的端口打开和关闭；设备指示某个端口是否为控制台端口、添加新端口、端口热插拔等；驱动指示端口或设备是否添加成功、端口打开或关闭等。对于数据 IO，接收队列中放置一个或多个空缓冲区，用于接收传入的数据；待发送的字符则放入发送队列。

(sec:device-types-console-device-device-id)=
## 设备 ID

  3

(sec:device-types-console-device-virtqueues)=
## virtqueue

0
: receiveq(port0)

1
: transmitq(port0)

2
: control receiveq

3
: control transmitq

4
: receiveq(port1)

5
: transmitq(port1)

...
: —

端口 0 的接收队列和发送队列始终存在；其他队列仅在设置了 VIRTIO_CONSOLE_F_MULTIPORT 时才存在。

(sec:device-types-console-device-feature-bits)=
## 特性位

VIRTIO_CONSOLE_F_SIZE (0)
: 配置中的 `cols` 和 `rows` 有效。

VIRTIO_CONSOLE_F_MULTIPORT (1)
: 设备支持多个端口；`max_nr_ports` 有效，并且会用到控制 virtqueue。

VIRTIO_CONSOLE_F_EMERG_WRITE (2)
: 设备支持应急写入。配置字段 emerg_wr 有效。

(sec:device-types-console-device-device-configuration-layout)=
## 设备配置布局

  如果设置了 VIRTIO_CONSOLE_F_SIZE 特性，配置空间中会提供控制台的尺寸。此外，如果设置了 VIRTIO_CONSOLE_F_MULTIPORT 特性，还可以从中获取设备支持的最大端口数。

  如果设置了 VIRTIO_CONSOLE_F_EMERG_WRITE，驱动可以使用应急写入来输出单个字符，而无需初始化 virtio 队列，甚至无需确认该特性。

```c
struct virtio_console_config {
        le16 cols;
        le16 rows;
        le32 max_nr_ports;
        le32 emerg_wr;
};
```

(sec:device-types-console-device-device-configuration-layout-legacy-interface-device-configuration-layout)=
### 传统接口：设备配置布局

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_console_config 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-console-device-device-initialization)=
## 设备初始化

1. 如果设备提供了 VIRTIO_CONSOLE_F_EMERG_WRITE 特性，则配置中的 `emerg_wr` 字段可以随时写入。因此，它既适用于启动极早期的调试输出，也适用于操作系统发生灾难性故障（例如 virtio 环损坏）的情形。

2. 如果协商了 VIRTIO_CONSOLE_F_SIZE 特性，驱动可以从 `cols` 和 `rows` 读取控制台的尺寸。

3. 如果协商了 VIRTIO_CONSOLE_F_MULTIPORT 特性，驱动可以创建多个端口，这些端口不一定都连接到控制台，其中一些可以是通用端口。在这种情况下，控制 virtqueue 被启用，并根据 `max_nr_ports` 创建相应数量的 virtqueue。随后向设备发送一条控制消息，表明驱动已就绪。此后，设备可以发送控制消息来向设备添加新端口。每创建并初始化一个端口后，都会为该端口向设备发送一条 VIRTIO_CONSOLE_PORT_READY 控制消息，以便设备将该端口上设置的其他配置选项告知驱动。

4. 每个端口的 receiveq 中都要放入一个或多个接收缓冲区。

(devicenormative:device-types-console-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备初始化

即使设备尚未配置，设备也**必须**允许对 `emerg_wr` 的写入。

设备**应当**将写入 `emerg_wr` 的低字节传送到合适的日志或输出途径。

(sec:device-types-console-device-device-operation)=
## 设备操作

1. 进行输出时，将包含待输出字符的缓冲区放入该端口的 transmitq[^fn1]。

2. 当 receiveq 中的缓冲区被使用时（通过已用缓冲区通知告知），其内容即为收到该通知的 virtqueue 所关联端口的输入。

3. 如果驱动协商了 VIRTIO_CONSOLE_F_SIZE 特性，配置变更通知表示可以从配置字段中读取更新后的尺寸。该尺寸仅适用于端口 0。

4. 如果驱动协商了 VIRTIO_CONSOLE_F_MULTIPORT 特性，设备使用 VIRTIO_CONSOLE_PORT_ADD 控制消息通告活动端口。端口热插拔同样使用该消息。

(drivernormative:device-types-console-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**不得**将设备可读的缓冲区放入 receiveq。驱动**不得**将设备可写的缓冲区放入 transmitq。

(sec:device-types-console-device-device-operation-multiport-device-operation)=
### 多端口设备的操作

如果驱动协商了 VIRTIO_CONSOLE_F_MULTIPORT，则使用两个控制队列来操作各个控制台端口：控制 receiveq 用于设备发往驱动的消息，控制 sendq 用于驱动发往设备的消息。控制消息的布局如下：

```c
struct virtio_console_control {
        le32 id;    /* Port number */
        le16 event; /* The kind of control event */
        le16 value; /* Extra information for the event */
};
```

`event` 的取值如下：

VIRTIO_CONSOLE_DEVICE_READY (0)
: 由驱动在初始化时发送，表示其已准备好接收控制消息。值为 1 表示成功，为 0 表示失败。端口号 `id` 未使用。

VIRTIO_CONSOLE_DEVICE_ADD (1)
: 由设备发送，用于创建新端口。`value` 未使用。

VIRTIO_CONSOLE_DEVICE_REMOVE (2)
: 由设备发送，用于移除已有端口。`value` 未使用。

VIRTIO_CONSOLE_PORT_READY (3)
: 由驱动发送，作为对设备 VIRTIO_CONSOLE_PORT_ADD 消息的响应，表示该端口已可使用。`value` 为 1 表示成功，为 0 表示失败。

VIRTIO_CONSOLE_CONSOLE_PORT (4)
: 由设备发送，指定某个端口为控制台端口。控制台端口**可以**不止一个。

VIRTIO_CONSOLE_RESIZE (5)
: 由设备发送，表示控制台尺寸发生变化。`value` 未使用。该缓冲区之后紧跟列数和行数：

  ```c
  struct virtio_console_resize {
          le16 cols;
          le16 rows;
  };
  ```

VIRTIO_CONSOLE_PORT_OPEN (6)
: 设备和驱动都会发送此消息。`value` 表示状态：0（端口已关闭）或 1（端口已打开）。这使得客户机进程和主机进程可以直接使用端口，以应用自行定义的方式进行通信。

VIRTIO_CONSOLE_PORT_NAME (7)
: 由设备发送，为端口指定一个标签。此控制命令之后紧跟端口的 UTF-8 名称，供客户机内部识别使用（不带 NUL 终止符）。

(devicenormative:device-types-console-device-device-operation-multiport-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：多端口设备的操作

设备**不得**在 VIRTIO_CONSOLE_DEVICE_ADD 消息中指定已存在的端口，也不得指定编号大于或等于 `max_nr_ports` 的端口。

设备**不得**在 VIRTIO_CONSOLE_DEVICE_REMOVE 中指定此前未通过 VIRTIO_CONSOLE_DEVICE_ADD 创建的端口。

(drivernormative:device-types-console-device-device-operation-multiport-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：多端口设备的操作

如果协商了 VIRTIO_CONSOLE_F_MULTIPORT，驱动**必须**发送 VIRTIO_CONSOLE_DEVICE_READY 消息。

收到 VIRTIO_CONSOLE_CONSOLE_PORT 消息后，驱动**应当**以适合文本控制台访问的方式处理该端口，并且**必须**以一条 VIRTIO_CONSOLE_PORT_OPEN 消息作为响应，该消息的 `value` **必须**设为 1。

(sec:device-types-console-device-device-operation-legacy-interface-device-operation)=
### 传统接口：设备操作

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_console_control 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

使用传统接口时，驱动**应当**忽略发送队列和控制 transmitq 的已用长度值。

::::{note}
历史上，有些设备会在此处填入描述符的总长度，尽管实际上并未写入任何数据。
::::

(sec:device-types-console-device-legacy-interface-framing-requirements)=
### 传统接口：分帧要求

使用传统接口时，未协商 VIRTIO_F_ANY_LAYOUT 的过渡驱动**必须**对控制 receiveq 和控制 transmitq 中的所有缓冲区只使用单个描述符。

[^fn1]: 由于这一操作重要性高、带宽低，当前的 Linux 实现通过轮询等待缓冲区被使用，而不是等待已用缓冲区通知，从而大大简化了实现。不过，对于设置了 O_NONBLOCK 标志的通用串口，轮询限制会放宽，已使用的缓冲区会在下一次 write 或 poll 调用时释放，或者在端口关闭或被热拔出时释放。
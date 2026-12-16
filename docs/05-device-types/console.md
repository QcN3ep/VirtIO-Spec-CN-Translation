(sec:device-types-console-device)=
# 控制台设备

virtio 控制台设备是一个简单的数据输入输出设备。一个设备**可以**有一个或多个端口，每个端口各有一对输入、输出 virtqueue。此外，设备还有一对控制 IO virtqueue。控制 virtqueue 用于在设备与驱动之间传递这些信息：连接两端的端口打开或关闭；设备通知某个端口是否为控制台端口、新增端口、端口热插拔或拔出等；驱动通知端口或设备是否添加成功、端口打开或关闭等。数据 IO 方面，接收队列里放一个或多个空缓冲区等待数据到来，要发送的字符则放进发送队列。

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

端口 0 的接收队列和发送队列总是存在；其他队列只有在设置了 VIRTIO_CONSOLE_F_MULTIPORT 时才存在。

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

  如果设置了 VIRTIO_CONSOLE_F_SIZE 特性，配置空间中会给出控制台大小。此外，如果
  设置了 VIRTIO_CONSOLE_F_MULTIPORT 特性，可以取得设备支持的最大端口数。

  如果设置了 VIRTIO_CONSOLE_F_EMERG_WRITE，驱动就可以借助应急写入输出单个字符，
  既不需要初始化 virtio 队列，甚至不需要确认该特性。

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

1. 如果设备提供了 VIRTIO_CONSOLE_F_EMERG_WRITE 特性，配置中的 `emerg_wr` 字段
     随时可写。因此它既能用于启动极早期的调试输出，也能应对操作系统
     灾难性故障（例如 virtio 环被破坏）。

2. 如果协商了 VIRTIO_CONSOLE_F_SIZE 特性，驱动可以从 `cols` 和 `rows`
     读出控制台尺寸。

3. 如果协商了 VIRTIO_CONSOLE_F_MULTIPORT 特性，驱动可以创建多个端口，
     这些端口不一定都接在控制台上，有些可以是通用端口。这种情况下要启用
     控制 virtqueue，并按照 `max_nr_ports` 创建相应数量的 virtqueue。
     驱动会先发一条控制消息表示自己已就绪。之后设备就可以发控制消息
     来新增端口。每创建并初始化一个端口，驱动都要为该端口向设备发送
     VIRTIO_CONSOLE_PORT_READY 控制消息，好让设备把该端口上设置的
     其他配置选项告知驱动。

4. 每个端口的 receiveq 中都要放入一个或多个接收缓冲区。

(devicenormative:device-types-console-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备初始化

即使设备尚未配置，也**必须**允许向 `emerg_wr` 写入。

设备**应当**把写入 `emerg_wr` 的低字节送到合适的日志或输出渠道。

(sec:device-types-console-device-device-operation)=
## 设备操作

1. 输出时，把装着待输出字符的缓冲区放进该端口的 transmitq[^fn1]。

2. receiveq 中有缓冲区被用完时（由已用缓冲区通知告知），其内容就是
     该 virtqueue 所对应端口的输入。

3. 如果驱动协商了 VIRTIO_CONSOLE_F_SIZE 特性，收到配置变更通知就表示
     配置字段中的尺寸已更新，可以读取。该尺寸只作用于端口 0。

4. 如果驱动协商了 VIRTIO_CONSOLE_F_MULTIPORT 特性，设备会用
     VIRTIO_CONSOLE_PORT_ADD 控制消息通告活动端口。端口热插拔也用
     同一条消息。

(drivernormative:device-types-console-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**不得**把设备可读的缓冲区放进 receiveq，**不得**把设备可写的缓冲区放进 transmitq。

(sec:device-types-console-device-device-operation-multiport-device-operation)=
### 多端口设备的操作

如果驱动协商了 VIRTIO_CONSOLE_F_MULTIPORT，就用两个控制队列来管理各个控制台端口：控制 receiveq 承载设备发给驱动的消息，控制 sendq 承载驱动发给设备的消息。控制消息的布局如下：

```c
struct virtio_console_control {
        le32 id;    /* Port number */
        le16 event; /* The kind of control event */
        le16 value; /* Extra information for the event */
};
```

`event` 的取值如下：

VIRTIO_CONSOLE_DEVICE_READY (0)
: 驱动在初始化时发送，表示自己已准备好接收控制消息。`value`
    为 1 表示成功，为 0 表示失败。端口号 `id` 不使用。

VIRTIO_CONSOLE_DEVICE_ADD (1)
: 设备发送，用于创建新端口。`value` 不使用。

VIRTIO_CONSOLE_DEVICE_REMOVE (2)
: 设备发送，用于删除已有端口。`value` 不使用。

VIRTIO_CONSOLE_PORT_READY (3)
: 驱动在回应设备的 VIRTIO_CONSOLE_PORT_ADD 消息时发送，
    表示该端口已可使用。`value` 为 1 表示成功，为 0
    表示失败。

VIRTIO_CONSOLE_CONSOLE_PORT (4)
: 设备发送，指定某个端口为控制台端口。控制台端口
    **可以**不止一个。

VIRTIO_CONSOLE_RESIZE (5)
: 设备发送，表示控制台尺寸变化。`value` 不使用。消息缓冲区后面
    跟着列数和行数：

  ```c
  struct virtio_console_resize {
          le16 cols;
          le16 rows;
  };
  ```

VIRTIO_CONSOLE_PORT_OPEN (6)
: 设备和驱动都会发送这条消息。`value` 表示状态：0 为端口
    已关闭，1 为端口已打开。这样客户机进程和主机进程就能
    直接使用这些端口，按应用自己约定的方式通信。

VIRTIO_CONSOLE_PORT_NAME (7)
: 设备发送，给端口起一个标签。这条控制命令后面紧接着
    端口的 UTF-8 名称，供客户机内部识别（末尾不带
    NUL 终止符）。

(devicenormative:device-types-console-device-device-operation-multiport-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：多端口设备的操作

设备在 VIRTIO_CONSOLE_DEVICE_ADD 消息中**不得**指定已经存在的端口，也不得指定大于或等于 `max_nr_ports` 的端口。

设备在 VIRTIO_CONSOLE_DEVICE_REMOVE 中**不得**指定此前没有用 VIRTIO_CONSOLE_DEVICE_ADD 创建过的端口。

(drivernormative:device-types-console-device-device-operation-multiport-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：多端口设备的操作

如果协商了 VIRTIO_CONSOLE_F_MULTIPORT，驱动**必须**发送 VIRTIO_CONSOLE_DEVICE_READY 消息。

收到 VIRTIO_CONSOLE_CONSOLE_PORT 消息后，驱动**应当**按文本控制台访问的需要来处理该端口，并**必须**回应一条 VIRTIO_CONSOLE_PORT_OPEN 消息，其中 `value` **必须**置为 1。

(sec:device-types-console-device-device-operation-legacy-interface-device-operation)=
### 传统接口：设备操作

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_console_control 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

使用传统接口时，驱动**应当**忽略发送队列和控制 transmitq 的已用长度值。

::::{note}
过去有些设备会把描述符总长度写在那里，尽管实际上并没有写入数据。
::::

(sec:device-types-console-device-legacy-interface-framing-requirements)=
### 传统接口：分帧要求

使用传统接口时，没有协商 VIRTIO_F_ANY_LAYOUT 的过渡驱动，对控制 receiveq 和控制 transmitq 中的所有缓冲区**必须**只使用一个描述符。

[^fn1]: 这条路径重要性高、带宽低，因此目前的 Linux 实现是轮询缓冲区是否已被用完，
    而不是等已用缓冲区通知，实现上因此简单许多。不过对于设置了
    O_NONBLOCK 标志的通用串口，轮询的限制会放宽，用完的缓冲区会在下一次
    写调用或 poll 调用时释放，或者在端口关闭、热拔出时释放。
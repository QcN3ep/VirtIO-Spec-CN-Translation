(sec:device-types-spi-controller-device)=
# SPI 控制器设备

Virtio SPI（串行外设接口，Serial Peripheral Interface）设备是一种虚拟 SPI 控制器，它使驱动能够操作和使用受主机控制的 SPI 控制器，该控制器可以是物理 SPI 控制器，也可以是模拟的 SPI 控制器。

Virtio SPI 设备只有一个 virtqueue。驱动将 SPI 传输请求放入该 virtqueue，由设备进行处理。

在采用 Virtio SPI 设备的典型主机与客户机架构中，Virtio SPI 驱动是运行在客户机中的前端，Virtio SPI 设备是位于主机中的后端。

(sec:device-types-spi-controller-device-device-id)=
## 设备 ID

45

(sec:device-types-spi-controller-device-virtqueues)=
## virtqueue

0
: requestq

(sec:device-types-spi-controller-device-feature-bits)=
## 特性位

无

(sec:device-types-spi-controller-device-device-configuration-layout)=
## 设备配置布局

该配置中的所有字段都是必需的，并且对驱动只读。配置空间给出设备所支持的特性和设置。

```c
struct virtio_spi_config {
	u8 cs_max_number;
	u8 cs_change_supported;
	u8 tx_nbits_supported;
	u8 rx_nbits_supported;
	le32 bits_per_word_mask;
	le32 mode_func_supported;
	le32 max_freq_hz;
	le32 max_word_delay_ns;
	le32 max_cs_setup_ns;
	le32 max_cs_hold_ns;
	le32 max_cs_inactive_ns;
};
```

`cs_max_number` 是设备支持的片选（chipselect）数量上限。

注：片选是一种电信号，用于选择连接到控制器的 SPI 外设。

`cs_change_supported` 表示设备是否支持在一条消息中的每次传输之后切换片选：
        0：不支持，片选在整个消息事务期间保持有效状态；
        1：支持。

注：此处的“消息”包含一系列 SPI 传输。

`tx_nbits_supported` 和 `rx_nbits_supported` 分别表示设备在写和读方向上支持的各种 n 位传输模式。SINGLE 始终受支持。某位置位表示支持对应的 n 位传输，否则表示不支持：
        bit 0：DUAL；
        bit 1：QUAD；
        bit 2：OCTAL；
        其他位保留，设备必须将其设为 0。

注：常用的 SPI n 位传输方式有：

- SINGLE：1 位传输

- DUAL：2 位传输

- QUAD：4 位传输

- OCTAL：8 位传输

`bits_per_word_mask` 是一个掩码，表示支持哪些 bits_per_word 取值。如果 `bits_per_word_mask` 的第 n 位置位，则支持值为 (n+1) 的 bits_per_word。如果 `bits_per_word_mask` 为 0，则 bits_per_word 不受限制。

注：bits_per_word 对应 `struct virtio_spi_transfer_head` 中的 `bits_per_word`。

`mode_func_supported` 表示是否支持下列特性：
        bit 0-1：CPHA 特性，
            0b00：无效，必须至少支持一种 CPHA 设置；
            0b01：只支持 CPHA=0；
            0b10：只支持 CPHA=1；
            0b11：CPHA=0 和 CPHA=1 都支持；

        bit 2-3：CPOL 特性，
            0b00：无效，必须至少支持一种 CPOL 设置；
            0b01：只支持 CPOL=0；
            0b10：只支持 CPOL=1；
            0b11：CPOL=0 和 CPOL=1 都支持；

        bit 4：片选高有效特性，0 为不支持，1 为支持，
            片选低有效必须始终支持。

        bit 5：LSB 在前特性，0 为不支持，1 为支持，MSB 在前
            必须始终支持。

        bit 6：回环模式特性，0 为不支持，1 为支持，普通模式
            必须始终支持。

注：CPOL 是时钟极性，CPHA 是时钟相位。CPOL 为 0 时，时钟在空闲时处于逻辑低电平，否则处于逻辑高电平。CPHA 决定数据如何输出和采样。CPHA 为 0 时，片选有效后立即输出第一位，后续各位在时钟从有效电平跳变到空闲电平的边沿输出；数据在时钟从空闲电平跳变到有效电平的边沿采样。CPHA 为 1 时，片选有效后的第一个时钟边沿输出第一位，后续各位在时钟从空闲电平跳变到有效电平的边沿输出；数据在时钟从有效电平跳变到空闲电平的边沿采样。

注：LSB 在前表示数据按最低有效位在前的顺序传输，MSB 在前表示数据按最高有效位在前的顺序传输。

`max_freq_hz` 是所支持的最高时钟频率，单位为 Hz；为 0 表示传输速度不受限制。

`max_word_delay_ns` 是所支持的最大字间延时，单位为 ns；为 0 表示不支持字间延时特性。

注：正如一条消息包含一系列传输，一次传输也可能包含一系列字。

`max_cs_setup_ns` 是片选置为有效之后所支持的最大延时，单位为 ns；为 0 表示不支持在片选置为有效之后引入延时。

`max_cs_hold_ns` 是片选撤销之前所支持的最大延时，单位为 ns；为 0 表示不支持在片选撤销之前引入延时。

`max_cs_incative_ns` 是片选撤销之后所支持的最大延时，单位为 ns；为 0 表示不支持在片选撤销之后引入延时。

::::{note}
译注：原文中的字段名 `max_cs_incative_ns` 疑为 `max_cs_inactive_ns` 的拼写错误，此处忠实保留。
::::

(sec:device-types-spi-controller-device-device-initialization)=
## 设备初始化

1. Virtio SPI 驱动配置并初始化 virtqueue。

(sec:device-types-spi-controller-device-device-operation)=
## 设备操作

(sec:device-types-spi-controller-device-device-operation-request-queue)=
### 设备操作：请求队列

Virtio SPI 驱动将请求排入 virtqueue，由 Virtio SPI 设备使用。每个请求表示一次 SPI 传输，其形式如下：

```c
struct virtio_spi_transfer_head {
        u8 chip_select_id;
        u8 bits_per_word;
        u8 cs_change;
        u8 tx_nbits;
        u8 rx_nbits;
        u8 reserved[3];
        le32 mode;
        le32 freq;
        le32 word_delay_ns;
        le32 cs_setup_ns;
        le32 cs_delay_hold_ns;
        le32 cs_change_delay_inactive_ns;
};
```

```c
struct virtio_spi_transfer_result {
        u8 result;
};
```

```c
struct virtio_spi_transfer_req {
        struct virtio_spi_transfer_head head;
        u8 tx_buf[];
        u8 rx_buf[];
        struct virtio_spi_transfer_result result;
};
```

`chip_select_id` 表示本次 SPI 传输要使用的片选编号。

`bits_per_word` 表示每个 SPI 传输字的位数。

`cs_change` 表示在开始下一次 SPI 传输之前是否取消选中设备：0 表示片选保持有效，1 表示片选先撤销，然后再次置为有效。

`tx_nbits` 和 `rx_nbits` 分别表示写和读的 n 位传输模式：
        0, 1：SINGLE；
        2   ：DUAL；
        4   ：QUAD；
        8   ：OCTAL；
        其他值无效。

`reserved` 目前未使用，将来可能用于进一步扩展。

`mode` 表示若干传输设置。各位定义如下：
        bit 0：CPHA，决定数据位相对于时钟脉冲的时序（即相位）。
        bit 1：CPOL，决定时钟极性。
        bit 2：CS_HIGH，为 1 时片选高有效，否则低有效。
        bit 3：LSB_FIRST，决定每个字在线路上的位序，为 0 时 MSB 在前，否则 LSB 在前。
        bit 4：LOOP，为 1 时设备处于回环模式，否则为普通模式。

`freq` 表示 SPI 传输速度，单位为 Hz。

`word_delay_ns` 表示在一次传输的相邻字之间插入的延时，单位为 ns。

`cs_setup_ns` 表示在片选置为有效之后引入的延时，单位为 ns。

`cs_delay_hold_ns` 表示在片选撤销之前引入的延时，单位为 ns。

`cs_change_delay_inactive_ns` 表示在片选撤销之后、下一次置为有效之前引入的延时，单位为 ns。

`tx_buf` 是用于存放发送给设备的数据的缓冲区。

`rx_buf` 是用于存放从设备接收的数据的缓冲区。

`result` 是传输结果，可以是下列值之一：

```c
#define VIRTIO_SPI_TRANS_OK     0
#define VIRTIO_SPI_PARAM_ERR    1
#define VIRTIO_SPI_TRANS_ERR    2
```

VIRTIO_SPI_TRANS_OK 表示传输成功完成。

VIRTIO_SPI_PARAM_ERR 表示参数错误，即 `struct virtio_spi_transfer_head` 中的参数并非全部有效，或者某些字段被设为非零值，但设备不支持相应的特性。特别地，对于全双工传输，VIRTIO_SPI_PARAM_ERR 也可以表示 `tx_buf` 与 `rx_buf` 的长度不同。

VIRTIO_SPI_TRANS_ERR 表示传输错误，即参数全部有效，但传输过程失败。

(sec:device-types-spi-controller-device-device-operation-operation-status)=
### 设备操作：操作状态

`struct virtio_spi_transfer_head` 中的字段由 Virtio SPI 驱动写入，`struct virtio_spi_transfer_result` 中的 `result` 由 Virtio SPI 设备写入。

virtio-spi 支持三种传输类型：

- 半双工读；

- 半双工写；

- 全双工传输。

对于半双工读和全双工传输，`rx_buf` 由 Virtio SPI 设备填充，由 Virtio SPI 驱动消费。对于半双工写和全双工传输，`tx_buf` 由 Virtio SPI 驱动填充，由 Virtio SPI 设备消费。

(drivernormative:device-types-spi-controller-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

对于半双工读，Virtio SPI 驱动**必须**按 `struct virtio_spi_transfer_head`、`rx_buf`、`struct virtio_spi_transfer_result` 的顺序将它们发送给 SPI Virtio 设备。

对于半双工写，Virtio SPI 驱动**必须**按 `struct virtio_spi_transfer_head`、`tx_buf`、`struct virtio_spi_transfer_result` 的顺序将它们发送给 SPI Virtio 设备。

对于全双工传输，Virtio SPI 驱动**必须**按 `struct virtio_spi_transfer_head`、`tx_buf`、`rx_buf`、`struct virtio_spi_transfer_result` 的顺序将它们发送给 SPI Virtio 设备。

对于全双工传输，Virtio SPI 驱动**必须**保证 `tx_buf` 与 `rx_buf` 的缓冲区大小相同。

如果 Virtio SPI 设备返回的 `result` 不是 VIRTIO_SPI_TRANS_OK，Virtio SPI 驱动**不得**使用 `rx_buf`。

(devicenormative:device-types-spi-controller-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

在 Virtio SPI 驱动读取 `struct virtio_spi_config` 的字段之前，Virtio SPI 设备**必须**设置好所有这些字段。

Virtio SPI 设备**不得**更改 `tx_buf` 中的数据。

收到请求后，Virtio SPI 设备**必须**校验 `struct virtio_spi_transfer_head` 中的参数；如果参数并非全部有效，或者设置了设备不支持的某些特性，设备**必须**将 `struct virtio_spi_transfer_result` 设为 VIRTIO_SPI_PARAM_ERR。

对于全双工传输，Virtio SPI 设备**必须**校验 `tx_buf` 的缓冲区大小是否等于 `rx_buf` 的缓冲区大小。如果不相等，Virtio SPI 设备**必须**将 `struct virtio_spi_transfer_result` 设为 VIRTIO_SPI_PARAM_ERR。
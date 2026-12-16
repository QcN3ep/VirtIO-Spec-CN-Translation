(sec:device-types-spi-controller-device)=
# SPI 控制器设备

Virtio SPI（串行外设接口）设备是一个虚拟 SPI 控制器，让驱动能够操作和使用受主机控制的 SPI 控制器——这个控制器可以是物理的，也可以是模拟出来的。

Virtio SPI 设备只有一个 virtqueue。驱动把 SPI 传输请求放进该 virtqueue，由设备处理。

在采用 Virtio SPI 设备的典型主机/客户机架构中，Virtio SPI 驱动是运行在客户机里的前端，Virtio SPI 设备是主机里的后端。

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

该配置中的所有字段都是必需的，并且对驱动只读。配置空间反映设备支持哪些特性和设置。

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

注意：片选是一根电信号线，用来选中挂在控制器上的 SPI 外设。

`cs_change_supported` 表示设备是否支持在一条消息内的每次传输之后翻转片选：
        0：不支持，片选在整条消息的事务期间保持有效；
        1：支持。

注意：这里的“消息”包含一串 SPI 传输。

`tx_nbits_supported` 和 `rx_nbits_supported` 分别表示设备在写和读方向上支持的 n 位传输模式。SINGLE 总是支持。某位置起表示支持对应的 n 位传输，否则不支持：
        bit 0：DUAL；
        bit 1：QUAD；
        bit 2：OCTAL；
        其他位保留，设备必须把它们置为 0。

注意：常用的 SPI n 位传输方式有：

- SINGLE：1 位传输

- DUAL：2 位传输

- QUAD：4 位传输

- OCTAL：8 位传输

`bits_per_word_mask` 是一个掩码，表示支持哪些 bits_per_word 取值。若 `bits_per_word_mask` 的第 n 位置起，则支持取值为 (n+1) 的 bits_per_word。若 `bits_per_word_mask` 为 0，则 bits_per_word 不受限制。

注意：bits_per_word 对应 `struct virtio_spi_transfer_head` 中的 `bits_per_word`。

`mode_func_supported` 表示是否支持下列特性：
        bit 0-1：CPHA 特性，
            0b00：非法，至少必须支持一种 CPHA 设置；
            0b01：只支持 CPHA=0；
            0b10：只支持 CPHA=1；
            0b11：CPHA=0 和 CPHA=1 都支持；

        bit 2-3：CPOL 特性，
            0b00：非法，至少必须支持一种 CPOL 设置；
            0b01：只支持 CPOL=0；
            0b10：只支持 CPOL=1；
            0b11：CPOL=0 和 CPOL=1 都支持；

        bit 4：片选高有效特性，0 为不支持，1 为支持，
            片选低有效必须始终支持。

        bit 5：LSB 在前特性，0 为不支持，1 为支持，MSB 在前
            必须始终支持。

        bit 6：回环模式特性，0 为不支持，1 为支持，普通模式
            必须始终支持。

注意：CPOL 是时钟极性，CPHA 是时钟相位。CPOL 为 0 时，时钟在空闲时处于逻辑低电平，否则处于逻辑高电平。CPHA 决定数据如何输出和采样。CPHA 为 0 时，片选有效后立即输出第一位，后续各位在时钟从有效电平跳变到空闲电平的边沿输出；数据在时钟从空闲电平跳变到有效电平的边沿采样。CPHA 为 1 时，片选有效后的第一个时钟边沿输出第一位，后续各位在时钟从空闲电平跳变到有效电平的边沿输出；数据在时钟从有效电平跳变到空闲电平的边沿采样。

注意：LSB 在前表示先传最低位，MSB 在前表示先传最高位。

`max_freq_hz` 是支持的最高时钟频率，单位 Hz；为 0 表示传输速度不受限制。

`max_word_delay_ns` 是支持的最大字间延时，单位 ns；为 0 表示不支持字间延时特性。

注意：正如一条消息包含一串传输，一次传输也可能包含一串字。

`max_cs_setup_ns` 是片选有效之后可引入的最大延时，单位 ns；为 0 表示片选有效之后不支持引入延时。

`max_cs_hold_ns` 是片选撤销之前可引入的最大延时，单位 ns；为 0 表示片选撤销之前不支持引入延时。

`max_cs_incative_ns` 是片选撤销之后可引入的最大延时，单位 ns；为 0 表示片选撤销之后不支持引入延时。

(sec:device-types-spi-controller-device-device-initialization)=
## 设备初始化

1. Virtio SPI 驱动配置并初始化 virtqueue。

(sec:device-types-spi-controller-device-device-operation)=
## 设备操作

(sec:device-types-spi-controller-device-device-operation-request-queue)=
### 设备操作：请求队列

Virtio SPI 驱动把请求排入 virtqueue，由 Virtio SPI 设备取用。每个请求代表一次 SPI 传输，形式如下：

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

`bits_per_word` 表示每个 SPI 传输字包含多少位。

`cs_change` 表示是否在开始下一次 SPI 传输之前先取消片选：0 表示片选保持有效，1 表示先撤销片选、随后重新置为有效。

`tx_nbits` 和 `rx_nbits` 分别表示写和读的 n 位传输模式：
        0, 1：SINGLE；
        2   ：DUAL；
        4   ：QUAD；
        8   ：OCTAL；
        其他取值非法。

`reserved` 目前未使用，将来可能用于扩展。

`mode` 表示若干传输设置，各位定义如下：
        bit 0：CPHA，决定数据位相对于时钟脉冲的时序（即相位）。
        bit 1：CPOL，决定时钟极性。
        bit 2：CS_HIGH，为 1 时片选高有效，否则低有效。
        bit 3：LSB_FIRST，决定每个字在线上先传哪一位，为 0 时 MSB 在前，否则 LSB 在前。
        bit 4：LOOP，为 1 时设备处于回环模式，否则为普通模式。

`freq` 表示 SPI 传输速度，单位 Hz。

`word_delay_ns` 表示一次传输中相邻两个字之间要插入的延时，单位 ns。

`cs_setup_ns` 表示片选有效之后要引入的延时，单位 ns。

`cs_delay_hold_ns` 表示片选撤销之前要引入的延时，单位 ns。

`cs_change_delay_inactive_ns` 表示片选撤销之后、下次置为有效之前要引入的延时，单位 ns。

`tx_buf` 是存放发往设备的数据的缓冲区。

`rx_buf` 是存放从设备收到的数据的缓冲区。

`result` 是传输结果，可能取下列值之一：

```c
#define VIRTIO_SPI_TRANS_OK     0
#define VIRTIO_SPI_PARAM_ERR    1
#define VIRTIO_SPI_TRANS_ERR    2
```

VIRTIO_SPI_TRANS_OK 表示传输成功完成。

VIRTIO_SPI_PARAM_ERR 表示参数错误，即 `struct virtio_spi_transfer_head` 中的参数并非全都合法，或者某些字段被设成了非零值而设备并不支持对应特性。具体到全双工传输，VIRTIO_SPI_PARAM_ERR 也可以表示 `tx_buf` 与 `rx_buf` 长度不一致。

VIRTIO_SPI_TRANS_ERR 表示传输错误，即参数全部合法，但传输过程失败。

(sec:device-types-spi-controller-device-device-operation-operation-status)=
### 设备操作：操作状态

`struct virtio_spi_transfer_head` 中的字段由 Virtio SPI 驱动写入，`struct virtio_spi_transfer_result` 中的 `result` 由 Virtio SPI 设备写入。

virtio-spi 支持三种传输类型：

- 半双工读；

- 半双工写；

- 全双工传输。

半双工读和全双工传输中，`rx_buf` 由 Virtio SPI 设备填充，由 Virtio SPI 驱动消费。半双工写和全双工传输中，`tx_buf` 由 Virtio SPI 驱动填充，由 Virtio SPI 设备消费。

(drivernormative:device-types-spi-controller-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

半双工读时，Virtio SPI 驱动**必须**按 `struct virtio_spi_transfer_head`、`rx_buf`、`struct virtio_spi_transfer_result` 的顺序把它们发给 SPI Virtio 设备。

半双工写时，Virtio SPI 驱动**必须**按 `struct virtio_spi_transfer_head`、`tx_buf`、`struct virtio_spi_transfer_result` 的顺序把它们发给 SPI Virtio 设备。

全双工传输时，Virtio SPI 驱动**必须**按 `struct virtio_spi_transfer_head`、`tx_buf`、`rx_buf`、`struct virtio_spi_transfer_result` 的顺序把它们发给 SPI Virtio 设备。

全双工传输时，Virtio SPI 驱动**必须**保证 `tx_buf` 与 `rx_buf` 的缓冲区大小相同。

如果 Virtio SPI 设备返回的 `result` 不是 VIRTIO_SPI_TRANS_OK，Virtio SPI 驱动**不得**使用 `rx_buf`。

(devicenormative:device-types-spi-controller-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

在被 Virtio SPI 驱动读取之前，Virtio SPI 设备**必须**把 `struct virtio_spi_config` 的所有字段都设置好。

Virtio SPI 设备**不得**改动 `tx_buf` 中的数据。

收到请求后，Virtio SPI 设备**必须**校验 `struct virtio_spi_transfer_head` 中的参数；若参数并非全部合法，或设置了设备不支持的某些特性，**必须**把 `struct virtio_spi_transfer_result` 置为 VIRTIO_SPI_PARAM_ERR。

全双工传输时，Virtio SPI 设备**必须**校验 `tx_buf` 与 `rx_buf` 的大小是否相等；若不相等，**必须**把 `struct virtio_spi_transfer_result` 置为 VIRTIO_SPI_PARAM_ERR。
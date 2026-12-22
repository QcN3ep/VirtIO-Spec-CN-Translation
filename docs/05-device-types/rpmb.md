(sec:device-types-rpmb-device)=
# RPMB 设备

virtio-rpmb 是一种基于 virtio 的 RPMB（重放保护内存块，Replay Protected Memory Block）设备，用作防篡改、防重放的存储。该设备由请求驱动，请求类型包括读、写、获取写计数器（get write counter）和编程密钥（program key），这些请求通过请求队列提交。本节沿用 {ref}`eMMC <intro:emmc>` 第 6.6.22 节中的定义。

(sec:device-types-rpmb-device-device-id)=
## 设备 ID

28

(sec:device-types-rpmb-device-virtqueues)=
## virtqueue

- 0：requestq

(sec:device-types-rpmb-device-feature-bits)=
## 特性位

无。

(sec:device-types-rpmb-device-device-configuration-layout)=
## 设备配置布局

该配置中的所有字段始终可用，并且对驱动只读。

```c
struct virtio_rpmb_config {
        u8 capacity;
        u8 max_wr_cnt;
        u8 max_rd_cnt;
}
```

`capacity`
: 设备容量，以 128KB 为单位。取值**必须**在 0x00 到 0x80 之间（含两端）。

`max_wr_cnt and max_rd_cnt`
: 一次请求中可以对设备执行的 RPMB 块（256B）数量的最大值。为 0 表示不限制。

(devicenormative:device-types-rpmb-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：设备初始化

1. 初始化 virtqueue。

2. 设备容量**必须**初始化为 128KB 的整数倍，最大 16MB。

(sec:device-types-rpmb-device-device-operation)=
## 设备操作

virtio RPMB 设备的操作由放入 virtqueue 的请求驱动。请求类型可以是编程密钥（VIRTIO_RPMB_REQ_PROGRAM_KEY）、获取写计数器（VIRTIO_RPMB_REQ_GET_WRITE_COUNTER）、写（VIRTIO_RPMB_REQ_DATA_WRITE）和读（VIRTIO_RPMB_REQ_DATA_READ）。编程密钥请求或写请求还可以与结果读取（VIRTIO_RPMB_REQ_RESULT_READ）组合，以获取返回结果。

```c
/* RPMB Request Types */
#define VIRTIO_RPMB_REQ_PROGRAM_KEY        0x0001
#define VIRTIO_RPMB_REQ_GET_WRITE_COUNTER  0x0002
#define VIRTIO_RPMB_REQ_DATA_WRITE         0x0003
#define VIRTIO_RPMB_REQ_DATA_READ          0x0004
#define VIRTIO_RPMB_REQ_RESULT_READ        0x0005

/* RPMB Response Types */
#define VIRTIO_RPMB_RESP_PROGRAM_KEY       0x0100
#define VIRTIO_RPMB_RESP_GET_COUNTER       0x0200
#define VIRTIO_RPMB_RESP_DATA_WRITE        0x0300
#define VIRTIO_RPMB_RESP_DATA_READ         0x0400
```

`VIRTIO_RPMB_REQ_PROGRAM_KEY`
: 请求编程认证密钥。如果请求了 VIRTIO_RPMB_REQ_RESULT_READ，设备返回 RPMB 帧，其中包含响应（VIRTIO_RPMB_RESP_PROGRAM_KEY）、计算出的 MAC 和结果。

`VIRTIO_RPMB_REQ_GET_WRITE_COUNTER`
: 请求读取写计数器。设备返回 RPMB 帧，其中包含响应（VIRTIO_RPMB_RESP_GET_COUNTER）、写计数器、请求中所收到 nonce 的副本、计算出的 MAC 和结果。

`VIRTIO_RPMB_REQ_DATA_WRITE`
: 请求经过认证的数据写入。如果请求了 VIRTIO_RPMB_REQ_RESULT_READ，设备返回 RPMB 数据帧，其中包含响应（VIRTIO_RPMB_RESP_DATA_WRITE）、递增后的计数器值、数据地址、计算出的 MAC 和结果。

`VIRTIO_RPMB_REQ_DATA_READ`
: 请求经过认证的数据读取。设备返回 RPMB 帧，其中包含响应（VIRTIO_RPMB_RESP_DATA_READ）、块数、请求中所收到 nonce 的副本、地址、数据、计算出的 MAC 和结果。

`VIRTIO_RPMB_REQ_RESULT_READ`
: 请求获取返回结果。它跟随 VIRTIO_RPMB_REQ_PROGRAM_KEY 或 VIRTIO_RPMB_REQ_DATA_WRITE 请求类型使用，用于在一个或多个 RPMB 帧中获取返回结果。如果未请求该类型，设备不会向驱动返回结果帧。

(sec:device-types-rpmb-device-device-operation-device-operation-request-queue)=
### 设备操作：请求队列

请求信息通过 RPMB 帧传递。帧的大小为 512B。

```c
struct virtio_rpmb_frame {
        u8 stuff[196];
        u8 key_mac[32];
        u8 data[256];
        u8 nonce[16];
        be32 write_counter;
        be16 address;
        be16 block_count;
        be16 result;
        be16 req_resp;
};

/* RPMB Operation Results */
#define VIRTIO_RPMB_RES_OK                     0x0000
#define VIRTIO_RPMB_RES_GENERAL_FAILURE        0x0001
#define VIRTIO_RPMB_RES_AUTH_FAILURE           0x0002
#define VIRTIO_RPMB_RES_COUNT_FAILURE          0x0003
#define VIRTIO_RPMB_RES_ADDR_FAILURE           0x0004
#define VIRTIO_RPMB_RES_WRITE_FAILURE          0x0005
#define VIRTIO_RPMB_RES_READ_FAILURE           0x0006
#define VIRTIO_RPMB_RES_NO_AUTH_KEY            0x0007
#define VIRTIO_RPMB_RES_WRITE_COUNTER_EXPIRED  0x0080
```

`stuff`
: 帧内填充。

`key_mac`
: 根据请求/响应类型的不同，为认证密钥或消息认证码（MAC）。如果请求为 VIRTIO_RPMB_REQ_PROGRAM_KEY，该字段用作认证密钥；否则用作 MAC。MAC 使用 HMAC SHA-256 计算，其输入为一个密钥和一条消息。用于计算 MAC 的密钥始终是 256 位的 RPMB 认证密钥。作为 MAC 计算输入的消息，是 RPMB 帧中除填充字节和 MAC 本身之外各字段的串联。

`data`
: 通过经认证的读/写访问写入或读取的数据，固定为 256B。

`nonce`
: 由用户为读请求或获取写计数器请求生成的随机数，由设备复制到响应中。它用于防重放保护。

`writer_counter`
: 成功完成的经认证数据写请求总数的计数器值。[^tn-write-counter]

`address`
: 要写入 RPMB virtio 设备或从中读取的数据的地址，即所访问半扇区（256B）的编号。

`block_count`
: 请求读/写的块（256B）数，受 `max_wr_cnt` 或 `max_rd_cnt` 限制。对于 RPMB 读请求，队列中放入一个包含请求命令的 virtio 缓冲区，以及随后用于响应数据的 [`block_count`] 个 virtio 缓冲区。对于 RPMB 写请求，队列中放入 [`block_count`] 个包含请求命令和数据的 virtio 缓冲区。

`result`
: 包含对设备所做访问的状态信息。它由设备写入。

`req_resp`
: 发往设备的请求或来自设备的响应的类型。

(devicenormative:device-types-rpmb-device-device-operation-device-operation-program-key)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：编程密钥

如果请求了 VIRTIO_RPMB_REQ_RESULT_READ，设备**应当**返回 RPMB 帧，其中包含响应、计算出的 MAC 和结果：

1. 如果 `block_count` 未设为 1，则**应当**以 VIRTIO_RPMB_RES_GENERAL_FAILURE 作为 `result` 进行响应。

2. 如果认证密钥编程失败，则**应当**以 VIRTIO_RPMB_RES_WRITE_FAILURE 作为 `result` 进行响应。

3. 如果发生其他错误，则**应当**以 VIRTIO_RPMB_RES_GENERAL_FAILURE 作为 `result` 进行响应。

4. **应当**以 `req_resp` 值 VIRTIO_RPMB_RESP_PROGRAM_KEY 进行响应。

(devicenormative:device-types-rpmb-device-device-operation-device-operation-get-write-counter)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：获取写计数器

如果认证密钥尚未编程，则**应当**在 `result` 中返回 VIRTIO_RPMB_RES_NO_AUTH_KEY。

如果块数未设为 1，则**应当**以 VIRTIO_RPMB_RES_GENERAL_FAILURE 作为 `result` 进行响应。

**应当**以 `req_resp` 值 VIRTIO_RPMB_RESP_GET_COUNTER 进行响应。

(devicenormative:device-types-rpmb-device-device-operation-device-operation-data-write)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：数据写入

如果请求了 VIRTIO_RPMB_REQ_RESULT_READ，设备**应当**返回 RPMB 数据帧，其中包含响应 VIRTIO_RPMB_RESP_DATA_WRITE、递增后的计数器值、数据地址、计算出的 MAC 和结果：

1. 如果认证密钥尚未编程，则**应当**在 `result` 中返回 VIRTIO_RPMB_RES_NO_AUTH_KEY。

2. 如果块数为零或大于 `max_wr_cnt`，则**应当**以 VIRTIO_RPMB_RES_GENERAL_FAILURE 进行响应。

3. 设备**必须**检查写计数器是否已过期。如果写计数器已过期，则 `result` **应当**设为 VIRTIO_RPMB_RES_WRITE_COUNTER_EXPIRED。

4. 如果地址有误（超出范围），则 `result` **应当**设为 VIRTIO_RPMB_RES_ADDR_FAILURE。

5. 设备**必须**以认证密钥和帧作为输入计算 MAC，并将其与请求中的 MAC 进行比较。如果两个 MAC 不同，则**应当**在 `result` 中返回 VIRTIO_RPMB_RES_AUTH_FAILURE。

6. 如果请求中的写计数器与设备维护的写计数器不同，则**应当**在 `result` 中返回 VIRTIO_RPMB_RES_COUNT_FAILURE。

7. 如果 MAC 和写计数器的比较结果均匹配，则该写请求被视为已通过认证。请求中的数据**应当**写入请求所指示的地址，写计数器**应当**加 1。

8. 如果写入失败，则 `result` **应当**为 VIRTIO_RPMB_RES_WRITE_FAILURE。

9. 如果写入过程中发生其他错误，则 `result` **应当**为 VIRTIO_RPMB_RES_GENERAL_FAILURE。

10. **应当**以 `req_resp` 值 VIRTIO_RPMB_RESP_DATA_WRITE 进行响应。

(devicenormative:device-types-rpmb-device-device-operation-device-operation-data-read)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：数据读取

1. 如果认证密钥尚未编程，则**应当**在 `result` 中返回 VIRTIO_RPMB_RES_NO_AUTH_KEY。

2. 如果块数为零或大于 `max_rd_cnt`，则**应当**以 VIRTIO_RPMB_RES_GENERAL_FAILURE 作为 `result` 进行响应。

3. 如果地址有误（超出范围），则 `result` **应当**设为 VIRTIO_RPMB_RES_ADDR_FAILURE。

4. 如果从设备内的寻址位置获取数据失败，则 `result` **应当**为 VIRTIO_RPMB_RES_READ_FAILURE。

5. 如果读取过程中发生其他错误，则 `result` **应当**为 VIRTIO_RPMB_RES_GENERAL_FAILURE。

6. 设备**应当**以 `block_count` 个帧进行响应，这些帧包含数据，且 `req_resp` 值设为 VIRTIO_RPMB_RESP_DATA_READ。

(devicenormative:device-types-rpmb-device-device-operation-device-operation-result-read)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：结果读取

如果 VIRTIO_RPMB_REQ_RESULT_READ 请求的 `block_count` 未设为 1，则**应当**以 VIRTIO_RPMB_RES_GENERAL_FAILURE 作为 `result` 进行响应。

(drivernormative:device-types-rpmb-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**不得**对 RPMB 帧进行打包（packed）。驱动**必须**为从其调用方收到的 RPMB 请求配置、初始化并格式化 virtqueue，然后将其发送给设备。

(devicenormative:device-types-rpmb-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

virtio-rpmb 设备可以有多种后端实现方式。它**应当**与 {ref}`eMMC <intro:emmc>` 第 6.6.22 节中描述的硬件保持行为一致。以下要素由设备维护：

1. 设备**必须**维护一个一次性可编程的认证密钥。该密钥不能被覆盖、擦除或读取。该密钥用于在计算 MAC 时对访问进行认证。无论设备复位还是重启，该密钥都**必须**保留。

2. 设备**必须**维护一个只读的单调写计数器。该计数器**必须**初始化为零，并随每次成功的写操作自动加一。其值不能被复位。计数器达到最大值 0xFFFF FFFF 之后将不再递增。无论设备复位还是重启，该计数器都**必须**保留。

3. 设备**必须**维护通过经认证访问进行读/写的数据。

[^tn-write-counter]: **译注**　原文在字段说明中写作 `writer_counter`，上文结构体中的字段名为 `write_counter`。
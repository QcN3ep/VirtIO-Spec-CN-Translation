(sec:device-types-rpmb-device)=
# RPMB 设备

virtio-rpmb 是一个基于 virtio 的 RPMB（重放保护内存块）设备，用作防篡改、防重放的存储。设备通过请求队列收发各类请求来驱动，包括读、写、取写计数器（get write counter）和编程密钥（program key）。本节沿用 {ref}`eMMC <intro:emmc>` 第 6.6.22 节的定义。

(sec:device-types-rpmb-device-device-id)=
## 设备 ID

28

(sec:device-types-rpmb-device-virtqueues)=
## virtqueue

0
: requestq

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
: 一次请求中可以对设备操作的 RPMB 块（256B）数量上限。
     为 0 表示不限制。

(devicenormative:device-types-rpmb-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：设备初始化

1. 初始化 virtqueue。

2. 设备容量**必须**初始化为 128KB 的整数倍，最大 16MB。

(sec:device-types-rpmb-device-device-operation)=
## 设备操作

virtio RPMB 设备的操作由放在 virtqueue 上的请求驱动。请求类型可以是编程密钥（VIRTIO_RPMB_REQ_PROGRAM_KEY）、取写计数器（VIRTIO_RPMB_REQ_GET_WRITE_COUNTER）、写（VIRTIO_RPMB_REQ_DATA_WRITE）和读（VIRTIO_RPMB_REQ_DATA_READ）。编程密钥请求或写请求还可以跟一个结果读取（VIRTIO_RPMB_REQ_RESULT_READ），用来取回结果。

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
: 请求编程认证密钥。如果同时请求了 VIRTIO_RPMB_REQ_RESULT_READ，
    设备会返回 RPMB 帧，其中含响应（VIRTIO_RPMB_RESP_PROGRAM_KEY）、
    算出的 MAC 和结果。

`VIRTIO_RPMB_REQ_GET_WRITE_COUNTER`
: 请求读取写计数器。设备返回 RPMB 帧，其中含响应
     （VIRTIO_RPMB_RESP_GET_COUNTER）、写计数器、请求中 nonce 的副本、
     算出的 MAC 和结果。

`VIRTIO_RPMB_REQ_DATA_WRITE`
: 请求经过认证的数据写入。如果同时请求了
     VIRTIO_RPMB_REQ_RESULT_READ，设备会返回 RPMB 数据帧，其中含响应
     （VIRTIO_RPMB_RESP_DATA_WRITE）、递增后的计数器值、数据地址、
     算出的 MAC 和结果。

`VIRTIO_RPMB_REQ_DATA_READ`
: 请求经过认证的数据读取。设备返回 RPMB 帧，其中含响应
     （VIRTIO_RPMB_RESP_DATA_READ）、块数、请求中 nonce 的副本、地址、
     数据、算出的 MAC 和结果。

`VIRTIO_RPMB_REQ_RESULT_READ`
: 请求取回结果。它跟在 VIRTIO_RPMB_REQ_PROGRAM_KEY 或
     VIRTIO_RPMB_REQ_DATA_WRITE 请求之后，用于在一个或多个 RPMB 帧中
     取回结果。若不请求它，设备不会向驱动返回结果帧。

(sec:device-types-rpmb-device-device-operation-device-operation-request-queue)=
### 设备操作：请求队列

请求信息装在 RPMB 帧里传输，每帧 512B。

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
: 按请求/响应类型不同，存放认证密钥或消息认证码（MAC）。若请求是
     VIRTIO_RPMB_REQ_PROGRAM_KEY，这里用作认证密钥；否则用作 MAC。
     MAC 用 HMAC SHA-256 计算，输入是一个密钥和一条消息。计算 MAC 用的
     密钥始终是 256 位的 RPMB 认证密钥；作为输入的消息，则是 RPMB 帧中
     除填充字节和 MAC 本身之外各字段的拼接。

`data`
: 经认证读写访问所写入或读出的数据，固定 256B。

`nonce`
: 用户在读请求或取写计数器请求中生成的随机数，由设备复制到响应中，
     用于防重放保护。

`writer_counter`
: 成功的认证数据写请求累计次数的计数器值。

`address`
: 数据在 RPMB virtio 设备中的地址，即被访问的半扇区（256B）编号。

`block_count`
: 请求读/写的块数（每块 256B），受 `max_wr_cnt` 或 `max_rd_cnt` 限制。
     对 RPMB 读请求，队列中放一个 virtio 缓冲区承载请求命令，随后放
     [`block_count`] 个 virtio 缓冲区承载响应数据。
     对 RPMB 写请求，队列中放 [`block_count`] 个 virtio 缓冲区，
     承载请求命令和数据。

`result`
: 包含对设备访问的状态信息，由设备写入。

`req_resp`
: 请求或响应的类型，标明是发给设备还是来自设备。

(devicenormative:device-types-rpmb-device-device-operation-device-operation-program-key)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：编程密钥

如果请求了 VIRTIO_RPMB_REQ_RESULT_READ，设备**应当**返回 RPMB 帧，其中含响应、算出的 MAC 和结果：

1. 若 `block_count` 未设为 1，`result` **应当**回应
      VIRTIO_RPMB_RES_GENERAL_FAILURE。

2. 若认证密钥编程失败，`result` **应当**回应
      VIRTIO_RPMB_RES_WRITE_FAILURE。

3. 若发生其他错误，`result` **应当**回应
      VIRTIO_RPMB_RES_GENERAL_FAILURE。

4. `req_resp` **应当**回应 VIRTIO_RPMB_RESP_PROGRAM_KEY。

(devicenormative:device-types-rpmb-device-device-operation-device-operation-get-write-counter)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：取写计数器

若认证密钥尚未编程，`result` 中**应当**返回 VIRTIO_RPMB_RES_NO_AUTH_KEY。

若块数未设为 1，`result` **应当**回应 VIRTIO_RPMB_RES_GENERAL_FAILURE。

`req_resp` **应当**回应 VIRTIO_RPMB_RESP_GET_COUNTER。

(devicenormative:device-types-rpmb-device-device-operation-device-operation-data-write)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：数据写入

如果请求了 VIRTIO_RPMB_REQ_RESULT_READ，设备**应当**返回 RPMB 数据帧，其中含响应 VIRTIO_RPMB_RESP_DATA_WRITE、递增后的计数器值、数据地址、算出的 MAC 和结果：

1. 若认证密钥尚未编程，`result` 中**应当**返回
      VIRTIO_RPMB_RES_NO_AUTH_KEY。

2. 若块数为零或大于 `max_wr_cnt`，**应当**回应
      VIRTIO_RPMB_RES_GENERAL_FAILURE。

3. 设备**必须**检查写计数器是否已经过期。若已过期，`result`
     **应当**置为 VIRTIO_RPMB_RES_WRITE_COUNTER_EXPIRED。

4. 若地址有误（越界），`result` **应当**置为
     VIRTIO_RPMB_RES_ADDR_FAILURE。

5. 设备**必须**以认证密钥和帧为输入计算 MAC，并与请求中的 MAC
     比较。若两者不同，`result` 中**应当**返回
     VIRTIO_RPMB_RES_AUTH_FAILURE。

6. 若请求中的写计数器与设备维护的值不同，`result` 中**应当**返回
     VIRTIO_RPMB_RES_COUNT_FAILURE。

7. 若 MAC 与写计数器的比对都通过，该写请求即视为通过认证。
     请求中的数据**应当**写入请求所指的地址，写计数器**应当**加 1。

8. 若写入失败，`result` **应当**为 VIRTIO_RPMB_RES_WRITE_FAILURE。

9. 若写入过程中发生其他错误，`result` **应当**为
     VIRTIO_RPMB_RES_GENERAL_FAILURE。

10. `req_resp` **应当**回应 VIRTIO_RPMB_RESP_DATA_WRITE。

(devicenormative:device-types-rpmb-device-device-operation-device-operation-data-read)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：数据读取

1. 若认证密钥尚未编程，`result` 中**应当**返回
     VIRTIO_RPMB_RES_NO_AUTH_KEY。

2. 若块数为零或大于 `max_rd_cnt`，`result` **应当**回应
     VIRTIO_RPMB_RES_GENERAL_FAILURE。

3. 若地址有误（越界），`result` **应当**置为
     VIRTIO_RPMB_RES_ADDR_FAILURE。

4. 若从设备内所指位置取数据失败，`result` **应当**为
     VIRTIO_RPMB_RES_READ_FAILURE。

5. 若读取过程中发生其他错误，`result` **应当**为
     VIRTIO_RPMB_RES_GENERAL_FAILURE。

6. 设备**应当**回送 `block_count` 个帧，其中含数据和置为 VIRTIO_RPMB_RESP_DATA_READ 的 `req_resp`。

(devicenormative:device-types-rpmb-device-device-operation-device-operation-result-read)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：结果读取

若 VIRTIO_RPMB_REQ_RESULT_READ 请求的 `block_count` 未设为 1，`result` **应当**回应 VIRTIO_RPMB_RES_GENERAL_FAILURE。

(drivernormative:device-types-rpmb-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**不得**把多个 RPMB 帧打包在一起。
驱动**必须**为调用方交来的 RPMB 请求配置、初始化并格式化 virtqueue，然后再发给设备。

(devicenormative:device-types-rpmb-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

virtio-rpmb 设备可以基于多种方式实现。它**应当**与 {ref}`eMMC <intro:emmc>` 第 6.6.22 节所述的硬件行为保持一致。其中有几项由设备负责维护：

1. 设备**必须**维护一个一次性可编程的认证密钥。该密钥不可覆盖、不可擦除、不可读出，用于计算 MAC 时认证访问。无论设备复位还是重启，该密钥都**必须**保留。

2. 设备**必须**维护一个只读的单调写计数器。它**必须**初始化为零，并在每次成功写入后自动加一，其值不可复位。计数器达到最大值 0xFFFF FFFF 之后不再增加。无论设备复位还是重启，该计数器都**必须**保留。

3. 设备**必须**保存经认证访问所读写的数据。
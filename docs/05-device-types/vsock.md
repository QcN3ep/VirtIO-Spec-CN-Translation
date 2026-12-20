(sec:device-types-socket-device)=
# Socket 设备

virtio socket 设备是一种零配置的套接字通信设备。它便于在客户机与设备之间传输数据，而无需使用以太网或 IP 协议。

(sec:device-types-socket-device-device-id)=
## 设备 ID

  19

(sec:device-types-socket-device-virtqueues)=
## virtqueue

0
: rx

1
: tx

2
: event

(sec:device-types-socket-device-feature-bits)=
## 特性位

VIRTIO_VSOCK_F_STREAM (0)
: 支持流式套接字类型。

VIRTIO_VSOCK_F_SEQPACKET (1)
: 支持顺序包（seqpacket）套接字类型。

VIRTIO_VSOCK_F_NO_IMPLIED_STREAM (2)
: 不隐含流式套接字类型。

(drivernormative:device-types-socket-device-feature-bits)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：特性位

如果设备提供了 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM 特性，驱动**应当**接受该特性。

如果未协商任何特性位，驱动**应当**表现得如同已协商 VIRTIO_VSOCK_F_STREAM。

如果已协商 VIRTIO_VSOCK_F_SEQPACKET，但未协商 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM，驱动**可以**表现得如同 VIRTIO_VSOCK_F_STREAM 也已协商。

(devicenormative:device-types-socket-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：特性位

设备**应当**提供 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM 特性。

如果未协商任何特性位，设备**应当**表现得如同已协商 VIRTIO_VSOCK_F_STREAM。

如果已协商 VIRTIO_VSOCK_F_SEQPACKET，但未协商 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM，设备**可以**表现得如同 VIRTIO_VSOCK_F_STREAM 也已协商。

(sec:device-types-socket-device-device-configuration-layout)=
## 设备配置布局

Socket 设备配置使用以下布局结构：

```c
struct virtio_vsock_config {
	le64 guest_cid;
};
```

`guest_cid` 字段包含客户机的上下文 ID（CID），该 ID 在设备的整个生命周期内唯一标识该设备。CID 的高 32 位保留，且为零。

以下 CID 保留，不能用作客户机的上下文 ID：

::::{list-table}
:header-rows: 1

* - CID
  - 说明
* - 0
  - 保留
* - 1
  - 保留
* - 2
  - 主机的众所周知的 CID
* - 0xffffffff
  - 保留
* - 0xffffffffffffffff
  - 保留
::::

(sec:device-types-socket-device-device-initialization)=
## 设备初始化

1. 从 `guest_cid` 读取客户机的 CID。

2. 向 event virtqueue 添加缓冲区，用于接收来自设备的事件。

3. 向 rx virtqueue 添加缓冲区，以开始接收数据包。

(sec:device-types-socket-device-device-operation)=
## 设备操作

发送或接收的数据包在载荷之前都包含一个头部：

```c
struct virtio_vsock_hdr {
	le64 src_cid;
	le64 dst_cid;
	le32 src_port;
	le32 dst_port;
	le32 len;
	le16 type;
	le16 op;
	le32 flags;
	le32 buf_alloc;
	le32 fwd_cnt;
};
```

src_cid 和 dst_cid 的高 32 位保留，且为零。

大多数数据包只用于传输数据，但控制包也用于连接管理和缓冲区空间管理。`op` 为下列操作常量之一：

```c
#define VIRTIO_VSOCK_OP_INVALID        0
/* Connect operations */
#define VIRTIO_VSOCK_OP_REQUEST        1
#define VIRTIO_VSOCK_OP_RESPONSE       2
#define VIRTIO_VSOCK_OP_RST            3
#define VIRTIO_VSOCK_OP_SHUTDOWN       4
/* To send payload */
#define VIRTIO_VSOCK_OP_RW             5
/* Tell the peer our credit info */
#define VIRTIO_VSOCK_OP_CREDIT_UPDATE  6
/* Request the peer to send the credit info to us */
#define VIRTIO_VSOCK_OP_CREDIT_REQUEST 7
```

`len` 是载荷的大小，以字节为单位。不过，驱动为载荷提供的缓冲区总大小可以大于 `len`，此时只有前 `len` 个字节用于存放实际数据。

(sec:device-types-socket-device-device-operation-virtqueue-flow-control)=
### virtqueue 流控

tx virtqueue 承载由应用发起的数据包以及对已接收数据包的回复。rx virtqueue 承载由设备发起的数据包以及对先前已发送数据包的回复。

如果驱动和设备同时填满了 rx 和 tx 两个 virtqueue，就会出现看似死锁的情况。驱动没有空闲的 tx 描述符来发送回复，设备也没有空闲的 rx 描述符来发送回复。因此，设备和驱动都无法处理 virtqueue，因为处理 virtqueue 可能需要发送新的回复。

这一问题通过在 virtqueue 之外使用额外资源来暂存数据包加以解决。借助这些额外资源，即使无法发送外发数据包，也能够处理传入的数据包。

这些额外资源最终也会耗尽，此后在另一方处理其所忽略的 virtqueue 之前，无法再继续处理。这种处理上的停止可以防止一方导致另一方无限制地消耗资源。

(drivernormative:device-types-socket-device-device-operation-virtqueue-flow-control)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：virtqueue 流控

只要在 tx virtqueue 之外还有可用于暂存数据包的额外资源，即使 tx virtqueue 已满，rx virtqueue 也**必须**得到处理。

(devicenormative:device-types-socket-device-device-operation-virtqueue-flow-control)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：virtqueue 流控

只要在 rx virtqueue 之外还有可用于暂存数据包的额外资源，即使 rx virtqueue 已满，tx virtqueue 也**必须**得到处理。

(sec:device-types-socket-device-device-operation-addressing)=
### 地址

流由（源，目的）地址二元组标识。地址由（CID，端口号）二元组构成。用于此目的的头部字段为 `src_cid`、`src_port`、`dst_cid` 和 `dst_port`。

目前支持流式套接字和顺序包套接字。对于流式套接字类型，`type` 为 1（VIRTIO_VSOCK_TYPE_STREAM）；对于顺序包套接字类型，`type` 为 2（VIRTIO_VSOCK_TYPE_SEQPACKET）。

```c
#define VIRTIO_VSOCK_TYPE_STREAM    1
#define VIRTIO_VSOCK_TYPE_SEQPACKET 2
```

流式套接字提供有序、可靠、面向连接的投递，不保留消息边界。顺序包套接字提供有序、可靠、面向连接的投递，并保留消息边界和记录边界。

(sec:device-types-socket-device-device-operation-buffer-space-management)=
### 缓冲区空间管理

`buf_alloc` 和 `fwd_cnt` 用于流式套接字的缓冲区空间管理。客户机和设备会公布每个套接字可用的缓冲区空间大小。只统计载荷字节，不包括头部字节。这有助于实现流控，从而保证数据不会被丢弃。

`buf_alloc` 是该套接字的接收缓冲区总空间，以字节为单位，包括空闲和正在使用的缓冲区。`fwd_cnt` 是自由运行（free-running）的已接收字节计数器。发送方按如下方式计算空闲接收缓冲区空间的大小：

```c
/* tx_cnt is the sender's free-running bytes transmitted counter */
u32 peer_free = peer_buf_alloc - (tx_cnt - peer_fwd_cnt);
```

如果缓冲区空间不足，发送方会等待 virtqueue 缓冲区被归还，然后再次检查 `buf_alloc` 和 `fwd_cnt`。发送 VIRTIO_VSOCK_OP_CREDIT_REQUEST 包可以查询可用的缓冲区空间大小，对该查询的回复是 VIRTIO_VSOCK_OP_CREDIT_UPDATE 包。在此前未收到 VIRTIO_VSOCK_OP_CREDIT_REQUEST 包的情况下发送 VIRTIO_VSOCK_OP_CREDIT_UPDATE 包也是有效的。这使得缓冲区空间一旦发生变化，就可以随时通告更新。

(drivernormative:device-types-socket-device-device-operation-buffer-space-management)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：缓冲区空间管理

VIRTIO_VSOCK_OP_RW 数据包**必须**仅在对端有足够的空闲缓冲区空间容纳载荷时才发送。

与流式（stream）流（flow）相关联的所有数据包，其 `buf_alloc` 和 `fwd_cnt` 字段**必须**包含有效信息。

(devicenormative:device-types-socket-device-device-operation-buffer-space-management)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：缓冲区空间管理

VIRTIO_VSOCK_OP_RW 数据包**必须**仅在对端有足够的空闲缓冲区空间容纳载荷时才发送。

与流式（stream）流（flow）相关联的所有数据包，其 `buf_alloc` 和 `fwd_cnt` 字段**必须**包含有效信息。

(sec:device-types-socket-device-device-operation-receive-and-transmit)=
### 接收与发送

驱动将外发数据包排入 tx virtqueue，将用于接收传入数据包的缓冲区排入 rx virtqueue。数据包的形式如下：

```c
struct virtio_vsock_packet {
    struct virtio_vsock_hdr hdr;
    u8 data[];
};
```

用于外发数据包的 virtqueue 缓冲区是只读的。用于传入数据包的 virtqueue 缓冲区是只写的。

(drivernormative:device-types-socket-device-device-operation-receive-and-transmit)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：接收与发送

发送外发数据包时，**必须**使用 `guest_cid` 配置字段作为源 CID。

如果收到的数据包带有未知的 `type` 值，**必须**发送 VIRTIO_VSOCK_OP_RST 回复。

(devicenormative:device-types-socket-device-device-operation-receive-and-transmit)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：接收与发送

`guest_cid` 配置字段**不得**包含 {numref}`{number} <sec:device-types-socket-device-device-configuration-layout>` 中列出的保留 CID。

如果收到的数据包带有未知的 `type` 值，**必须**发送 VIRTIO_VSOCK_OP_RST 回复。

(sec:device-types-socket-device-device-operation-stream-sockets)=
### 流式套接字

连接通过发送 VIRTIO_VSOCK_OP_REQUEST 包来建立。如果目的端存在监听套接字，则发送 VIRTIO_VSOCK_OP_RESPONSE 回复，连接随即建立。如果目的端不存在监听套接字，或者目的端没有足够的资源建立连接，则发送 VIRTIO_VSOCK_OP_RST 回复。

当已连接的套接字收到 VIRTIO_VSOCK_OP_SHUTDOWN 时，头部 `flags` 字段中的 VIRTIO_VSOCK_SHUTDOWN_F_RECEIVE 位（位 0）置位表示对端将不再接收任何数据，VIRTIO_VSOCK_SHUTDOWN_F_SEND 位（位 1）置位表示对端将不再发送任何数据。这些提示一经发出即永久有效，后续这些位被清除的数据包也不会将其重置。

```c
#define VIRTIO_VSOCK_SHUTDOWN_F_RECEIVE 0
#define VIRTIO_VSOCK_SHUTDOWN_F_SEND    1
```

VIRTIO_VSOCK_OP_RST 包用于中止连接过程，或强制断开已连接的套接字。

正常断开通过一个或多个表明不再发送和接收数据的 VIRTIO_VSOCK_OP_SHUTDOWN 包来完成，随后由对端回复 VIRTIO_VSOCK_OP_RST 响应。如果在由实现决定的时间内未收到 VIRTIO_VSOCK_OP_RST 响应，则发送 VIRTIO_VSOCK_OP_RST 包以强制断开该套接字。

正常断开流程确保：在一方仍在处理旧连接时，任何一方都不会将该（源，目的）地址二元组复用于新连接。

(sec:device-types-socket-device-device-operation-seqpacket-sockets)=
### 顺序包套接字

(sec:device-types-socket-device-device-operation-seqpacket-sockets-boundaries)=
#### 消息边界与记录边界

支持两种边界：消息边界和记录边界。

消息包含在单次操作中发送的数据。一条消息可以拆分为多个 RW 包。为提供消息边界，每条消息的最后一个 RW 包会在包头的 `flags` 中设置 VIRTIO_VSOCK_SEQ_EOM 位（位 0）。

记录是任意数量的连续消息，其中最后一条消息在发送时设置了 POSIX 的 MSG_EOR 标志。记录边界意味着，发送方在哪条消息上设置了 MSG_EOR 标志，接收方就会在对应的消息中得到已设置的 MSG_EOR 标志。为提供记录边界，每条记录的最后一个 RW 包会在包头的 `flags` 中设置 VIRTIO_VSOCK_SEQ_EOR 位（位 1）。

```c
#define VIRTIO_VSOCK_SEQ_EOM (1 << 0)
#define VIRTIO_VSOCK_SEQ_EOR (1 << 1)
```

(sec:device-types-socket-device-device-operation-device-events)=
### 设备事件

某些事件由设备通过 event virtqueue 传达给驱动。

事件缓冲区如下所示：

```c
#define VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 0

struct virtio_vsock_event {
        le32 id;
};
```

VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 事件表示通信已被中断。这通常发生在客户机被物理迁移之后。驱动关闭已建立的连接，并重新获取 `guest_cid` 配置字段。现有的监听套接字仍然保留，但其 CID 会更新以反映当前的 `guest_cid`。

(drivernormative:device-types-socket-device-device-operation-device-events)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：设备事件

event virtqueue 的缓冲区**应当**尽快得到补充，以免遗漏事件。

收到 VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 事件时，**必须**获取 `guest_cid` 配置字段以确定当前 CID。

收到 VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 事件时，**必须**关闭现有连接。

收到 VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 事件时，监听连接**必须**以当前 CID 继续正常工作。
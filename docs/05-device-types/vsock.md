(sec:device-types-socket-device)=
# Socket 设备

virtio socket 设备是一种零配置的套接字通信设备，它让客户机与设备之间可以直接传输数据，不必经过以太网或 IP 协议。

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

如果设备提供 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM 特性，驱动**应当**接受它。

如果一个特性位都没协商，驱动**应当**按已协商 VIRTIO_VSOCK_F_STREAM 处理。

如果协商了 VIRTIO_VSOCK_F_SEQPACKET 但没有协商 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM，驱动**可以**按 VIRTIO_VSOCK_F_STREAM 也已协商来处理。

(devicenormative:device-types-socket-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：特性位

设备**应当**提供 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM 特性。

如果一个特性位都没协商，设备**应当**按已协商 VIRTIO_VSOCK_F_STREAM 处理。

如果协商了 VIRTIO_VSOCK_F_SEQPACKET 但没有协商 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM，设备**可以**按 VIRTIO_VSOCK_F_STREAM 也已协商来处理。

(sec:device-types-socket-device-device-configuration-layout)=
## 设备配置布局

Socket 设备的配置使用下面的布局结构：

```c
struct virtio_vsock_config {
	le64 guest_cid;
};
```

`guest_cid` 字段存放客户机的上下文 ID（CID），它在设备生命周期内唯一标识该设备。CID 的高 32 位是保留位，取值为零。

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

1. 从 `guest_cid` 读出客户机的 CID。

2. 在 event virtqueue 中放入缓冲区，用于接收设备发来的事件。

3. 在 rx virtqueue 中放入缓冲区，开始接收数据包。

(sec:device-types-socket-device-device-operation)=
## 设备操作

无论发送还是接收，数据包在载荷之前都有一个头部：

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

src_cid 和 dst_cid 的高 32 位是保留位，取值为零。

大多数据包只用来传数据，不过连接管理和缓冲区空间管理也要用到控制包。`op` 的取值为下列操作常量之一：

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

`len` 是载荷的字节数。不过驱动为载荷提供的缓冲区总长度可以大于 `len`，这种情况下只有前 `len` 个字节用于存放实际数据。

(sec:device-types-socket-device-device-operation-virtqueue-flow-control)=
### virtqueue 流控

tx virtqueue 承载应用发起的包，以及对收到包的回复。rx virtqueue 承载设备发起的包，以及对先前所发包的回复。

如果驱动和设备同时把 rx、tx 两个 virtqueue 都塞满，看起来就会死锁：驱动没有空闲的 tx 描述符来发回复，设备也没有空闲的 rx 描述符来发回复。于是双方都无法继续处理 virtqueue，而处理 virtqueue 本身又可能牵扯到发新的回复。

解决办法是在 virtqueue 之外另备一些资源来暂存数据包。有了这些额外资源，即使发不出去包，也能处理进来的包。

这些额外资源最终也会耗尽，这时如果对方一直不去处理被它忽略的 virtqueue，本方就无法继续处理。这种“停下来”的机制，可以防止一方把另一方的资源无限制地耗光。

(drivernormative:device-types-socket-device-device-operation-virtqueue-flow-control)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：virtqueue 流控

只要 tx virtqueue 之外还有额外资源可以暂存数据包，即使 tx virtqueue 已满，也**必须**继续处理 rx virtqueue。

(devicenormative:device-types-socket-device-device-operation-virtqueue-flow-control)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：virtqueue 流控

只要 rx virtqueue 之外还有额外资源可以暂存数据包，即使 rx virtqueue 已满，也**必须**继续处理 tx virtqueue。

(sec:device-types-socket-device-device-operation-addressing)=
### 地址

一条流由（源、目的）地址二元组标识。地址由（CID、端口号）二元组构成，用到的头部字段是 `src_cid`、`src_port`、`dst_cid` 和 `dst_port`。

目前支持流式套接字和顺序包套接字。`type` 为 1（VIRTIO_VSOCK_TYPE_STREAM）时是流式套接字，为 2（VIRTIO_VSOCK_TYPE_SEQPACKET）时是顺序包套接字。

```c
#define VIRTIO_VSOCK_TYPE_STREAM    1
#define VIRTIO_VSOCK_TYPE_SEQPACKET 2
```

流式套接字提供有序、可靠、面向连接的投递，不保留消息边界。顺序包套接字提供有序、可靠、面向连接的投递，并保留消息边界和记录边界。

(sec:device-types-socket-device-device-operation-buffer-space-management)=
### 缓冲区空间管理

`buf_alloc` 和 `fwd_cnt` 用于流式套接字的缓冲区空间管理。客户机和设备都会公布每个套接字可用多少缓冲区空间。这里只统计载荷字节，不含头部字节。有了这套机制，流控得以实现，数据不会丢失。

`buf_alloc` 是该套接字接收缓冲区的总大小（字节），包含空闲和已占用的部分。`fwd_cnt` 是已接收字节数的自由递增计数器。发送方按下面的方式算出对方还有多少空闲接收缓冲区：

```c
/* tx_cnt is the sender's free-running bytes transmitted counter */
u32 peer_free = peer_buf_alloc - (tx_cnt - peer_fwd_cnt);
```

缓冲区空间不足时，发送方就等 virtqueue 缓冲区被归还，然后再查一次 `buf_alloc` 和 `fwd_cnt`。发送 VIRTIO_VSOCK_OP_CREDIT_REQUEST 包可以查询还剩多少缓冲区空间，对该查询的回复是 VIRTIO_VSOCK_OP_CREDIT_UPDATE 包。在没有收到 VIRTIO_VSOCK_OP_CREDIT_REQUEST 包的情况下主动发送 VIRTIO_VSOCK_OP_CREDIT_UPDATE 包也是允许的，这样就可以在缓冲区空间一有变化时就把更新告诉对方。

(drivernormative:device-types-socket-device-device-operation-buffer-space-management)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：缓冲区空间管理

只有当对端有足够的空闲缓冲区空间容纳载荷时，才**必须**发送 VIRTIO_VSOCK_OP_RW 数据包。

同一条流上的所有包，其 `buf_alloc` 和 `fwd_cnt` 字段**必须**携带有效信息。

(devicenormative:device-types-socket-device-device-operation-buffer-space-management)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：缓冲区空间管理

只有当对端有足够的空闲缓冲区空间容纳载荷时，才**必须**发送 VIRTIO_VSOCK_OP_RW 数据包。

同一条流上的所有包，其 `buf_alloc` 和 `fwd_cnt` 字段**必须**携带有效信息。

(sec:device-types-socket-device-device-operation-receive-and-transmit)=
### 接收与发送

驱动把要发出的包排入 tx virtqueue，把接收用的缓冲区排入 rx virtqueue。包的格式如下：

```c
struct virtio_vsock_packet {
    struct virtio_vsock_hdr hdr;
    u8 data[];
};
```

用于发出包的 virtqueue 缓冲区是只读的，用于接收包的 virtqueue 缓冲区是只写的。

(drivernormative:device-types-socket-device-device-operation-receive-and-transmit)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：接收与发送

发送外发包时，**必须**把 `guest_cid` 配置字段作为源 CID。

如果收到的包带有未知的 `type` 值，**必须**回一条 VIRTIO_VSOCK_OP_RST。

(devicenormative:device-types-socket-device-device-operation-receive-and-transmit)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：接收与发送

`guest_cid` 配置字段**不得**包含 {numref}`{number} <sec:device-types-socket-device-device-configuration-layout>` 中列出的保留 CID。

如果收到的包带有未知的 `type` 值，**必须**回一条 VIRTIO_VSOCK_OP_RST。

(sec:device-types-socket-device-device-operation-stream-sockets)=
### 流式套接字

连接通过发送 VIRTIO_VSOCK_OP_REQUEST 包建立。目的端存在监听套接字时，会回一条 VIRTIO_VSOCK_OP_RESPONSE，连接就此建立。目的端没有监听套接字，或者目的端资源不足、建不了连接，则回一条 VIRTIO_VSOCK_OP_RST。

已连接的套接字收到 VIRTIO_VSOCK_OP_SHUTDOWN 时，头部 `flags` 字段中的 VIRTIO_VSOCK_SHUTDOWN_F_RECEIVE 位（位 0）置起表示对端不会再接收数据，VIRTIO_VSOCK_SHUTDOWN_F_SEND 位（位 1）置起表示对端不会再发送数据。这些提示一经发出就是永久的，之后收到把这些位清掉的包也不会撤销它们。

```c
#define VIRTIO_VSOCK_SHUTDOWN_F_RECEIVE 0
#define VIRTIO_VSOCK_SHUTDOWN_F_SEND    1
```

VIRTIO_VSOCK_OP_RST 包用于中止连接建立过程，或者强制断开一个已连接的套接字。

正常断开靠一个或多个 VIRTIO_VSOCK_OP_SHUTDOWN 包完成：先表明不再收发数据，再由对端回一条 VIRTIO_VSOCK_OP_RST。如果在实现相关的时限内没有收到 VIRTIO_VSOCK_OP_RST，就发一条 VIRTIO_VSOCK_OP_RST 包强制断开。

这套正常断开流程保证：一方还在处理旧连接时，另一方的（源、目的）地址二元组不会被新连接复用。

(sec:device-types-socket-device-device-operation-seqpacket-sockets)=
### 顺序包套接字

(sec:device-types-socket-device-device-operation-seqpacket-sockets-boundaries)=
#### 消息边界与记录边界

支持两种边界：消息边界和记录边界。

一条消息就是一次操作中发出的数据。一条消息可以拆成多个 RW 包。为了标出消息边界，每条消息的最后一个 RW 包要把包头 `flags` 中的 VIRTIO_VSOCK_SEQ_EOM 位（位 0）置起。

一条记录是若干个连续的消息，其中最后一条消息发送时带 POSIX 的 MSG_EOR 标志。记录边界意味着：发送方在哪个消息上置了 MSG_EOR，接收方就在对应的消息上得到置起的 MSG_EOR。为了标出记录边界，每条记录的最后一个 RW 包要把包头 `flags` 中的 VIRTIO_VSOCK_SEQ_EOR 位（位 1）置起。

```c
#define VIRTIO_VSOCK_SEQ_EOM (1 << 0)
#define VIRTIO_VSOCK_SEQ_EOR (1 << 1)
```

(sec:device-types-socket-device-device-operation-device-events)=
### 设备事件

某些事件由设备通过 event virtqueue 告知驱动。

事件缓冲区的格式如下：

```c
#define VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 0

struct virtio_vsock_event {
        le32 id;
};
```

VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 事件表示通信被中断，通常发生在客户机被物理迁移之后。驱动会关掉已建立的连接，并重新读取 `guest_cid` 配置字段。原有的监听套接字仍然保留，但其 CID 会更新为当前的 `guest_cid`。

(drivernormative:device-types-socket-device-device-operation-device-events)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：设备事件

event virtqueue 的缓冲区**应当**尽快补上，以免漏掉事件。

收到 VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 事件时，**必须**读取 `guest_cid` 配置字段以确定当前 CID。

收到 VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 事件时，**必须**关闭已有的连接。

收到 VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 事件时，监听连接**必须**以当前 CID 继续正常工作。
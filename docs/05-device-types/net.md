(sec:device-types-network-device)=
# 网络设备

virtio 网络设备是一个虚拟网络接口控制器。它由一条虚拟以太网链路构成，把设备接到以太网上。设备具有发送队列和接收队列。驱动向接收 virtqueue 中加入空缓冲区。设备从链路接收传入的报文，并将这些报文放入接收 virtqueue 的缓冲区。驱动将待发送的报文加入发送 virtqueue，设备从发送 virtqueue 中取出这些报文并发送到链路上。设备可以有一个控制 virtqueue，驱动使用控制 virtqueue 动态调整已初始化设备的各项特性。

(sec:device-types-network-device-device-id)=
## 设备 ID

1

(sec:device-types-network-device-virtqueues)=
## virtqueue

- 0：receiveq1
- 1：transmitq1
- ...
- 2(N-1)：receiveqN
- 2(N-1)+1：transmitqN
- 2N：controlq

若 VIRTIO_NET_F_MQ 和 VIRTIO_NET_F_RSS 均未协商，则 N=1；否则 N 由 `max_virtqueue_pairs` 设定。

controlq 是可选的，只有在协商了 VIRTIO_NET_F_CTRL_VQ 时才存在。

(sec:device-types-network-device-feature-bits)=
## 特性位

VIRTIO_NET_F_CSUM (0)
: 设备能处理带部分校验和卸载的报文。

VIRTIO_NET_F_GUEST_CSUM (1)
: 驱动能处理带部分校验和的报文。

VIRTIO_NET_F_CTRL_GUEST_OFFLOADS (2)
: 支持通过控制通道重新配置卸载。

VIRTIO_NET_F_MTU(3)
: 支持报告设备的最大 MTU。若设备提供该特性，设备会将其最大 MTU 的值告知驱动。若已协商该特性，驱动将 `mtu` 用作最大 MTU 值。

VIRTIO_NET_F_MAC (5)
: 设备具有给定的 MAC 地址。

VIRTIO_NET_F_GUEST_TSO4 (7)
: 驱动能接收 TSOv4。

VIRTIO_NET_F_GUEST_TSO6 (8)
: 驱动能接收 TSOv6。

VIRTIO_NET_F_GUEST_ECN (9)
: 驱动能接收带 ECN 的 TSO。

VIRTIO_NET_F_GUEST_UFO (10)
: 驱动能接收 UFO。

VIRTIO_NET_F_HOST_TSO4 (11)
: 设备能接收 TSOv4。

VIRTIO_NET_F_HOST_TSO6 (12)
: 设备能接收 TSOv6。

VIRTIO_NET_F_HOST_ECN (13)
: 设备能接收带 ECN 的 TSO。

VIRTIO_NET_F_HOST_UFO (14)
: 设备能接收 UFO。

VIRTIO_NET_F_MRG_RXBUF (15)
: 驱动可以合并接收缓冲区。

VIRTIO_NET_F_STATUS (16)
: 配置空间中的状态字段可用。

VIRTIO_NET_F_CTRL_VQ (17)
: 控制通道可用。

VIRTIO_NET_F_CTRL_RX (18)
: 控制通道支持 RX 模式设置。

VIRTIO_NET_F_CTRL_VLAN (19)
: 控制通道支持 VLAN 过滤。

VIRTIO_NET_F_CTRL_RX_EXTRA (20)
: 控制通道支持额外的 RX 模式。

VIRTIO_NET_F_GUEST_ANNOUNCE(21)
: 驱动可以发送免费（gratuitous）报文。

VIRTIO_NET_F_MQ(22)
: 设备支持多队列，并自动完成接收分流。

VIRTIO_NET_F_CTRL_MAC_ADDR(23)
: 可通过控制通道设置 MAC 地址。

VIRTIO_NET_F_DEVICE_STATS(50)
: 设备可以通过控制 virtqueue 向驱动提供设备级统计信息。

VIRTIO_NET_F_HASH_TUNNEL(51)
: 设备支持对封装报文计算内层头哈希。

VIRTIO_NET_F_VQ_NOTF_COAL(52)
: 设备支持 virtqueue 通知合并。

VIRTIO_NET_F_NOTF_COAL(53)
: 设备支持通知合并。

VIRTIO_NET_F_GUEST_USO4 (54)
: 驱动能接收 USOv4 报文。

VIRTIO_NET_F_GUEST_USO6 (55)
: 驱动能接收 USOv6 报文。

VIRTIO_NET_F_HOST_USO (56)
: 设备能接收 USO 报文。与 UFO（对报文进行分片）不同，USO 将大的 UDP 报文拆分为若干段，其中每个较小的报文都带有 UDP 头。

VIRTIO_NET_F_HASH_REPORT(57)
: 设备可以报告每个报文的哈希值以及所计算哈希的类型。

VIRTIO_NET_F_GUEST_HDRLEN(59)
: 驱动可以提供准确的 `hdr_len` 值。设备可因获知准确的头部长度而受益。

VIRTIO_NET_F_RSS(60)
: 设备支持 RSS（接收端缩放），采用 Toeplitz 哈希计算，并可为接收分流配置哈希参数。

VIRTIO_NET_F_RSC_EXT(61)
: 设备能处理重复 ACK，并报告已合并的分段数和重复 ACK 数。

VIRTIO_NET_F_STANDBY(62)
: 设备可以作为同 MAC 地址主设备的备用设备。

VIRTIO_NET_F_SPEED_DUPLEX(63)
: 设备报告速率和双工状态。

VIRTIO_NET_F_RSS_CONTEXT(64)
: 设备支持多个 RSS 上下文。

VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO (65)
: 驱动能接收由 UDP 隧道承载的 GSO 报文。

VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM (66)
: 驱动能处理由 UDP 隧道承载、且外层头带部分校验和的报文。

VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO (67)
: 设备能接收由 UDP 隧道承载的 GSO 报文。

VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM (68)
: 设备能处理由 UDP 隧道承载、且外层头带部分校验和的报文。

VIRTIO_NET_F_OUT_NET_HEADER(69)
: 驱动可以提供 `outer_nh_offset` 值（外层网络头的起始位置）。设备因此无需读取报文来计算外层网络头偏移，从而获益。

VIRTIO_NET_F_IPSEC(70)
: 设备支持内联 IPsec 处理。协商 VIRTIO_NET_F_IPSEC 后，`struct virtio_net_hdr` 的大小会扩展到 `sturct ipsec_resource_hdr` 字段为止。[^tn-ipsec-header]设备提供 IPsec 特性时，**应当**同时提供 VIRTIO_NET_F_OUT_NET_HEADER 特性。

(sec:device-types-network-device-feature-bits-feature-bit-requirements)=
### 特性位之间的依赖

有些网络特性位依赖其他网络特性位（见 {numref}`{number} <drivernormative:basic-facilities-of-a-virtio-device-feature-bits>`）：

VIRTIO_NET_F_GUEST_TSO4
: 依赖 VIRTIO_NET_F_GUEST_CSUM。

VIRTIO_NET_F_GUEST_TSO6
: 依赖 VIRTIO_NET_F_GUEST_CSUM。

VIRTIO_NET_F_GUEST_ECN
: 依赖 VIRTIO_NET_F_GUEST_TSO4 或 VIRTIO_NET_F_GUEST_TSO6。

VIRTIO_NET_F_GUEST_UFO
: 依赖 VIRTIO_NET_F_GUEST_CSUM。

VIRTIO_NET_F_GUEST_USO4
: 依赖 VIRTIO_NET_F_GUEST_CSUM。

VIRTIO_NET_F_GUEST_USO6
: 依赖 VIRTIO_NET_F_GUEST_CSUM。

VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO
: 依赖 VIRTIO_NET_F_GUEST_TSO4、VIRTIO_NET_F_GUEST_TSO6、VIRTIO_NET_F_GUEST_USO4 和 VIRTIO_NET_F_GUEST_USO6。

VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM
: 依赖 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO。

VIRTIO_NET_F_HOST_TSO4
: 依赖 VIRTIO_NET_F_CSUM。

VIRTIO_NET_F_HOST_TSO6
: 依赖 VIRTIO_NET_F_CSUM。

VIRTIO_NET_F_HOST_ECN
: 依赖 VIRTIO_NET_F_HOST_TSO4 或 VIRTIO_NET_F_HOST_TSO6。

VIRTIO_NET_F_HOST_UFO
: 依赖 VIRTIO_NET_F_CSUM。

VIRTIO_NET_F_HOST_USO
: 依赖 VIRTIO_NET_F_CSUM。

VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO
: 依赖 VIRTIO_NET_F_HOST_TSO4、VIRTIO_NET_F_HOST_TSO6 和 VIRTIO_NET_F_HOST_USO。

VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM
: 依赖 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO。

VIRTIO_NET_F_CTRL_RX
: 依赖 VIRTIO_NET_F_CTRL_VQ。

VIRTIO_NET_F_CTRL_VLAN
: 依赖 VIRTIO_NET_F_CTRL_VQ。

VIRTIO_NET_F_GUEST_ANNOUNCE
: 依赖 VIRTIO_NET_F_CTRL_VQ。

VIRTIO_NET_F_MQ
: 依赖 VIRTIO_NET_F_CTRL_VQ。

VIRTIO_NET_F_CTRL_MAC_ADDR
: 依赖 VIRTIO_NET_F_CTRL_VQ。

VIRTIO_NET_F_NOTF_COAL
: 依赖 VIRTIO_NET_F_CTRL_VQ。

VIRTIO_NET_F_RSC_EXT
: 依赖 VIRTIO_NET_F_HOST_TSO4 或 VIRTIO_NET_F_HOST_TSO6。

VIRTIO_NET_F_RSS
: 依赖 VIRTIO_NET_F_CTRL_VQ。

VIRTIO_NET_F_VQ_NOTF_COAL
: 依赖 VIRTIO_NET_F_CTRL_VQ。

VIRTIO_NET_F_HASH_TUNNEL
: 依赖 VIRTIO_NET_F_CTRL_VQ，同时还依赖 VIRTIO_NET_F_RSS 或 VIRTIO_NET_F_HASH_REPORT。

VIRTIO_NET_F_RSS_CONTEXT
: 依赖 VIRTIO_NET_F_CTRL_VQ 和 VIRTIO_NET_F_RSS。

::::{note}
UDP_TUNNEL_GSO_CSUM 与 UDP_TUNNEL_GSO 之间的依赖方向，有意与普通 GSO 特性和普通校验和卸载之间的依赖方向相反，原因是 UDP 隧道校验和卸载对非 GSO 报文收益甚微，而在硬件中实现又相当复杂。
::::

(sec:device-types-network-device-feature-bits-legacy-interface-feature-bits)=
### 传统接口：特性位

VIRTIO_NET_F_GSO (6)
: 设备能处理任何 GSO 类型的报文。该位原本用于表示支持分段卸载，但进一步研究后发现需要多个位才能表达。

VIRTIO_NET_F_GUEST_RSC4 (41)
: 设备合并 TCP/IP v4 报文。该特性由虚拟机监控器（hypervisor）的一个补丁为认证目的而实现，当前的 Windows 驱动依赖于它。如果 virtio-net 设备报告该特性，它将无法正常工作。

VIRTIO_NET_F_GUEST_RSC6 (42)
: 设备合并 TCP/IP v6 报文。与 VIRTIO_NET_F_GUEST_RSC4 类似。

(sec:device-types-network-device-device-configuration-layout)=
(sec:device-types-block-device-feature-bits-device-configuration-layout)=
## 设备配置布局

网络设备的设备配置布局如下。所有设备配置字段对驱动都是只读的。

```c
struct virtio_net_config {
        u8 mac[6];
        le16 status;
        le16 max_virtqueue_pairs;
        le16 mtu;
        le32 speed;
        u8 duplex;
        u8 rss_max_key_size;
        le16 rss_max_indirection_table_length;
        le32 supported_hash_types;
        le32 supported_tunnel_types;
};
```

`mac` 地址字段总是存在（不过只有设置了 VIRTIO_NET_F_MAC 时才有效）。

只有设置了 VIRTIO_NET_F_STATUS，`status` 才存在。目前为状态字段定义了两个位：VIRTIO_NET_S_LINK_UP 和 VIRTIO_NET_S_ANNOUNCE。

```c
#define VIRTIO_NET_S_LINK_UP     1
#define VIRTIO_NET_S_ANNOUNCE    2
```

下一个字段 `max_virtqueue_pairs` 只在设置了 VIRTIO_NET_F_MQ 或 VIRTIO_NET_F_RSS 时存在。该字段指定在协商了其中至少一个特性后，可配置的发送 virtqueue 和接收 virtqueue 各自的最大数量（分别为 receiveq1……receiveqN 和 transmitq1……transmitqN）。

再下一个字段 `mtu` 只在设置了 VIRTIO_NET_F_MTU 时存在，它指定驱动可使用的最大 MTU。

接下来两个字段 `speed` 和 `duplex` 只在设置了 VIRTIO_NET_F_SPEED_DUPLEX 时存在。

`speed` 为设备速率，以 1 Mbit/s 为单位，取值范围为 0 到 0x7fffffff；速率未知时为 0xffffffff。

`duplex` 取值 0x01 表示全双工，0x00 表示半双工，0xff 表示双工状态未知。

`speed` 和 `duplex` 都可能变化，因此驱动在收到配置变更通知后应重新读取这两个值。

下一个字段 `rss_max_key_size` 只在设置了 VIRTIO_NET_F_RSS 或 VIRTIO_NET_F_HASH_REPORT 时存在，它指定所支持的 RSS 密钥的最大长度（以字节为单位）。

下一个字段 `rss_max_indirection_table_length` 只在设置了 VIRTIO_NET_F_RSS 时存在，它指定 RSS 间接表中 16 位表项的最大数量。

再下一个字段 `supported_hash_types` 只在设备支持哈希计算时存在，即设置了 VIRTIO_NET_F_RSS 或 VIRTIO_NET_F_HASH_REPORT 时。

`supported_hash_types` 字段包含所支持哈希类型的位掩码，各类哈希的细节见 {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-supported-enabled-hash-types>`。

字段 `supported_tunnel_types` 只在设备支持内层头哈希时存在，即设置了 VIRTIO_NET_F_HASH_TUNNEL 时。

`supported_tunnel_types` 字段是一个位掩码，表示设备支持对哪些封装类型计算内层头哈希。封装类型见 {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-encapsulation-types-supported-enabled-for-inner-header-hash>`。

(devicenormative:device-types-network-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备配置布局

如果设备提供 VIRTIO_NET_F_MQ，**必须**把 `max_virtqueue_pairs` 设为 1 到 0x8000 之间（含两端）。

如果设备提供 VIRTIO_NET_F_MTU，**必须**把 `mtu` 设为 68 到 65535 之间（含两端）。

如果设备提供 VIRTIO_NET_F_MTU，**应当**把 `mtu` 设为至少 1280。

`mtu` 一旦设定，设备**不得**再修改。

VIRTIO_NET_F_MTU 成功协商之后，设备**不得**把 `gso_type` 为 NONE 或 ECN、且大小超过 `mtu`（加上底层以太网头长度）的接收报文交给驱动。

VIRTIO_NET_F_MTU 成功协商之后，设备**必须**转发 `gso_type` 为 NONE 或 ECN、大小不超过 `mtu`（加上底层以太网头长度）的发送报文，且不进行分片。

如果设备提供 VIRTIO_NET_F_RSS 或 VIRTIO_NET_F_HASH_REPORT，**必须**把 `rss_max_key_size` 设为至少 40。

如果设备提供 VIRTIO_NET_F_RSS，**必须**把 `rss_max_indirection_table_length` 设为至少 128。

如果驱动协商了 VIRTIO_NET_F_STANDBY 特性，设备**可以**充当同 MAC 地址主设备的备用设备。

如果协商了 VIRTIO_NET_F_SPEED_DUPLEX，`speed` **必须**为设备速率，以 1 Mbit/s 为单位，取值范围为 0 到 0x7ffffffff；未知时为 0xfffffffff。[^tn-speed]

如果协商了 VIRTIO_NET_F_SPEED_DUPLEX，`duplex` **必须**取 0x00 表示全双工、0x01 表示半双工、0xff 表示未知。[^tn-duplex]

如果 VIRTIO_NET_F_SPEED_DUPLEX 和 VIRTIO_NET_F_STATUS 都已协商，那么只要 `status` 中的 VIRTIO_NET_S_LINK_UP 处于置位状态，设备就**不应当**改变 `speed` 和 `duplex` 字段。

如果设备不提供 VIRTIO_NET_F_CTRL_VQ，**不应当**提供 VIRTIO_NET_F_HASH_REPORT。

如果设备不提供 VIRTIO_NET_F_CTRL_VQ，**不应当**提供 VIRTIO_NET_F_CTRL_RX_EXTRA。

(drivernormative:device-types-network-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备配置布局

驱动**不得**写入任何设备配置字段。

如果设备提供 VIRTIO_NET_F_MAC，驱动**应当**协商它。协商了 VIRTIO_NET_F_MAC 特性后，驱动**必须**把网卡的物理地址设为 `mac`；否则**应当**使用本地管理（locally-administered）的 MAC 地址（见 {ref}`IEEE 802 <intro:ieee-802>` 的“9.2 48-bit universal LAN MAC addresses”）。

如果驱动没有协商 VIRTIO_NET_F_STATUS 特性，**应当**认为链路处于活动状态；否则**应当**从 `status` 的最低位读取链路状态。

如果设备提供 VIRTIO_NET_F_MTU，驱动**应当**协商它。

如果驱动协商了 VIRTIO_NET_F_MTU，**必须**提供足够的接收缓冲区，至少能接收一个大小为 `mtu`（加上底层以太网头长度）、`gso_type` 为 NONE 或 ECN 的接收报文。

如果驱动协商了 VIRTIO_NET_F_MTU，**不得**发送大小超过 `mtu`（加上底层以太网头长度）、`gso_type` 为 NONE 或 ECN 的报文。

如果设备提供 VIRTIO_NET_F_STANDBY 特性，驱动**应当**协商该特性。

如果协商了 VIRTIO_NET_F_SPEED_DUPLEX，驱动**必须**把大于 0x7fffffff 的任何 `speed` 取值，以及不匹配 0x00 或 0x01 的任何 `duplex` 取值，都视为未知值。

如果协商了 VIRTIO_NET_F_SPEED_DUPLEX，驱动**应当**在配置变更通知之后重新读取 `speed` 和 `duplex`。

如果驱动不协商 VIRTIO_NET_F_CTRL_VQ，就**不应当**协商 VIRTIO_NET_F_HASH_REPORT。

如果驱动不协商 VIRTIO_NET_F_CTRL_VQ，就**不应当**协商 VIRTIO_NET_F_CTRL_RX_EXTRA。

(sec:device-types-network-device-device-configuration-layout-legacy-interface-device-configuration-layout)=
(sec:device-types-block-device-feature-bits-device-configuration-layout-legacy-interface-device-configuration-layout)=
### 传统接口：设备配置布局

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_net_config 中的 `status` 和 `max_virtqueue_pairs`，而不是用小端序（不使用传统接口时才必须用小端序）。

使用传统接口时，`mac` 对驱动可写，这为驱动提供了一种无需协商 VIRTIO_NET_F_CTRL_MAC_ADDR 即可更新 MAC 地址的途径。

(sec:device-types-network-device-device-initialization)=
## 设备初始化

驱动通常按如下方式完成初始化：

1. 识别并初始化接收 virtqueue 和发送 virtqueue，每种最多 N 个。如果协商了 VIRTIO_NET_F_MQ 特性位，则 N=`max_virtqueue_pairs`，否则 N=1。

2. 如果协商了 VIRTIO_NET_F_CTRL_VQ 特性位，则识别控制 virtqueue。

3. 向接收队列填充缓冲区：见 {numref}`{number} <sec:device-types-network-device-device-operation-setting-up-receive-buffers>`。

4. 即使协商了 VIRTIO_NET_F_MQ，默认也只使用 receiveq1、transmitq1 和 controlq。驱动会发送 VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET 命令，指定要使用的发送队列和接收队列的数量。

5. 如果设置了 VIRTIO_NET_F_MAC 特性位，配置空间中的 `mac` 项给出设备的“物理”地址；否则驱动通常会生成一个随机的本地 MAC 地址。

6. 如果协商了 VIRTIO_NET_F_STATUS 特性位，链路状态取自 `status` 的最低位；否则驱动认为链路处于活动状态。

7. 注重性能的驱动会协商 VIRTIO_NET_F_CSUM 特性，表明它将生成不带校验和的报文。

8. 如果协商了该特性，驱动可以通过协商 VIRTIO_NET_F_HOST_TSO4（IPv4 TCP）、VIRTIO_NET_F_HOST_TSO6（IPv6 TCP）、VIRTIO_NET_F_HOST_UFO（UDP 分片）和 VIRTIO_NET_F_HOST_USO（UDP 分段）特性，使用 TCP 分段卸载或 UDP 分段/分片卸载。

9. 如果协商了 VIRTIO_NET_F_HOST_TSO6、VIRTIO_NET_F_HOST_TSO4 和 VIRTIO_NET_F_HOST_USO 这几个分段特性，那么在外层头不需要计算校验和时（例如外层 UDP 校验和为零），驱动可以通过协商 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO 特性，在 UDP 封装卸载之上使用 TCP 分段或 UDP 分段。UDP 隧道 GSO 报文带有两组头部：外层头部和内层头部。外层传输协议为 UDP，内层可以是 TCP 或 UDP。仅支持单层封装卸载。

10. 如果协商了 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO，驱动还可以通过协商 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM 特性，在外层头需要校验和卸载的 UDP 封装之上使用 TCP 分段或 UDP 分段。

11. 也有相反方向的对应特性：驱动可以通过协商这些特性，为虚拟设备减少一些工作。例如，在同一系统上的两台客户机之间传输的网络报文，如果双方客户机都允许，可能根本不需要计算校验和，也不需要分段。
     VIRTIO_NET_F_GUEST_CSUM 特性表示可以接收带部分校验和的报文；在此基础上，VIRTIO_NET_F_GUEST_TSO4、VIRTIO_NET_F_GUEST_TSO6、VIRTIO_NET_F_GUEST_UFO、VIRTIO_NET_F_GUEST_ECN、VIRTIO_NET_F_GUEST_USO4、VIRTIO_NET_F_GUEST_USO6、VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO 和 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM 是上述各特性在接收方向上的对应特性。见下文 {numref}`{number} {name} <sec:device-types-network-device-device-operation-setting-up-receive-buffers>` 和 {numref}`{number} {name} <sec:device-types-network-device-device-operation-processing-of-incoming-packets>`。

真正最精简的驱动只会接受 VIRTIO_NET_F_MAC，而忽略其他所有特性。

(sec:device-types-network-device-device-and-driver-capabilities)=
## 设备与驱动能力

网络设备具有以下能力。

::::{list-table}
:header-rows: 1

* - 标识符
  - 名称
  - 说明
* - 0x0800
  - {ref}`VIRTIO_NET_FF_RESOURCE_CAP <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-resource-cap>`
  - 流过滤器资源能力
* - 0x0801
  - {ref}`VIRTIO_NET_FF_SELECTOR_CAP <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap>`
  - 流过滤分类器能力
* - 0x0802
  - {ref}`VIRTIO_NET_FF_ACTION_CAP <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-action-cap>`
  - 流过滤器动作能力
* - 0x0803
  - {ref}`VIRTIO_NET_IPSEC_RESOURCE_CAP <par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-resource-cap>`
  - IPsec 资源能力
* - 0x0804
  - {ref}`VIRTIO_NET_IPSEC_SA_CAP <par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap>`
  - IPsec 安全关联（SA）能力
::::

(sec:device-types-network-device-device-resource-objects)=
## 设备资源对象

网络设备有以下资源对象。

::::{list-table}
:header-rows: 1

* - 类型
  - 名称
  - 说明
* - 0x0200
  - {ref}`VIRTIO_NET_RESOURCE_OBJ_FF_GROUP <par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-group>`
  - 流过滤器组资源对象
* - 0x0201
  - {ref}`VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER <par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-classifier>`
  - 流过滤器掩码对象
* - 0x0202
  - {ref}`VIRTIO_NET_RESOURCE_OBJ_FF_RULE <par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-rule>`
  - 流过滤器规则对象
* - 0x0203
  - {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>`
  - IPsec 出方向 SA 资源对象
* - 0x0204
  - {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-inbound-sa>`
  - IPsec 入方向 SA 资源对象
::::

(sec:device-types-network-device-device-parts)=
## 设备部件

网络设备部件表示驱动通过控制 virtqueue 命令所做的配置。网络设备部件的格式为 `struct virtio_dev_part`。

::::{list-table}
:header-rows: 1

* - 类型
  - 名称
  - 说明
* - 0x200
  - VIRTIO_NET_DEV_PART_CVQ_CFG_PART
  - 表示通过控制 virtqueue 命令完成的设备配置，见 {numref}`{number} <sec:device-types-network-device-device-parts-virtio-net-dev-part-cvq-cfg-part>`
* - 0x201 - 0x5FF
  - \-
  - 保留供将来使用
::::

(sec:device-types-network-device-device-parts-virtio-net-dev-part-cvq-cfg-part)=
### VIRTIO_NET_DEV_PART_CVQ_CFG_PART

对于 VIRTIO_NET_DEV_PART_CVQ_CFG_PART，`part_type` 设为 0x200。VIRTIO_NET_DEV_PART_CVQ_CFG_PART 部件表示驱动通过控制 virtqueue 命令所做的配置。

```c
struct virtio_net_dev_part_cvq_selector {
        u8 class;
        u8 command;
        u8 reserved[6];
};
```

每一项单独的配置都对应一个 VIRTIO_NET_DEV_PART_CVQ_CFG_PART 类型的设备部件，每个部件由唯一的选择器值标识。选择器 `device_type_raw` 的格式为 `struct virtio_net_dev_part_cvq_selector`。

选择器由 `class` 和 `command` 两个字段组成，分别对应 `struct virtio_net_ctrl` 中定义的 `class` 和 `command`，详见 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue>` 的相关各节。

每个部件的选择器所对应的值，其格式与 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue>` 相关各节中所述的相应 `command-specific-data` 相同。

例如 `class` 为 VIRTIO_NET_CTRL_MAC 时，`command` 可以是 VIRTIO_NET_CTRL_MAC_TABLE_SET 或 VIRTIO_NET_CTRL_MAC_ADDR_SET；当 `command` 为 VIRTIO_NET_CTRL_MAC_TABLE_SET 时，`value` 的格式为 `struct virtio_net_ctrl_mac`。

支持的选择器见下表：

::::{list-table}
:header-rows: 1

* - class 选择器
  - command 选择器
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_PROMISC
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_ALLMULTI
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_ALLUNI
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_NOMULTI
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_NOUNI
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_NOBCAST
* - VIRTIO_NET_CTRL_MAC
  - VIRTIO_NET_CTRL_MAC_TABLE_SET
* - VIRTIO_NET_CTRL_MAC
  - VIRTIO_NET_CTRL_MAC_ADDR_SET
* - VIRTIO_NET_CTRL_VLAN
  - VIRTIO_NET_CTRL_VLAN_ADD
* - VIRTIO_NET_CTRL_ANNOUNCE
  - VIRTIO_NET_CTRL_ANNOUNCE_ACK
* - VIRTIO_NET_CTRL_MQ
  - VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET
* - VIRTIO_NET_CTRL_MQ
  - VIRTIO_NET_CTRL_MQ_RSS_CONFIG
* - VIRTIO_NET_CTRL_MQ
  - VIRTIO_NET_CTRL_MQ_HASH_CONFIG
::::

对于命令选择器 VIRTIO_NET_CTRL_VLAN_ADD，设备部件由整个 VLAN 表构成。

`reserved` 为保留字段，置为零。

(sec:device-types-network-device-device-operation)=
## 设备操作

发送报文时，将报文放入 transmitq1……transmitqN；用于接收报文的缓冲区则放入 receiveq1……receiveqN。无论哪种情况，报文本身之前都有一个头部：

```c
struct virtio_net_hdr {
#define VIRTIO_NET_HDR_F_NEEDS_CSUM    1
#define VIRTIO_NET_HDR_F_DATA_VALID    2
#define VIRTIO_NET_HDR_F_RSC_INFO      4
#define VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 8
#define VIRTIO_NET_HDR_F_SECURITY      16
#define VIRTIO_NET_HDR_F_SECURITY_ERR  32
#define VIRTIO_NET_HDR_F_SECURITY_SA_SOFT_EXPIRY_WARN 64
        u8 flags;
#define VIRTIO_NET_HDR_GSO_NONE        0
#define VIRTIO_NET_HDR_GSO_TCPV4       1
#define VIRTIO_NET_HDR_GSO_UDP         3
#define VIRTIO_NET_HDR_GSO_TCPV6       4
#define VIRTIO_NET_HDR_GSO_UDP_L4      5
#define VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 0x20
#define VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 0x40
#define VIRTIO_NET_HDR_GSO_ECN      0x80
        u8 gso_type;
        le16 hdr_len;
        le16 gso_size;
        le16 csum_start;
        le16 csum_offset;
        le16 num_buffers;
        le32 hash_value;        (Only if VIRTIO_NET_F_HASH_REPORT negotiated)
        le16 hash_report;       (Only if VIRTIO_NET_F_HASH_REPORT negotiated)
        le16 padding_reserved;  (Only if VIRTIO_NET_F_HASH_REPORT negotiated)
        le16 outer_th_offset    (Only if VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO or VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO negotiated)
        le16 inner_nh_offset;   (Only if VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO or VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO negotiated)
        le16 outer_nh_offset;   /* Only if VIRTIO_NET_F_OUT_NET_HEADER negotiated */
        /* Only if VIRTIO_NET_F_OUT_NET_HEADER or VIRTIO_NET_F_IPSEC negotiated */
        union {
                u8 padding_reserved_2[6];
                struct ipsec_resource_hdr {
                        le32 resource_id;
                        le16 resource_type;
                } ipsec_resource_hdr;
        };
};
```

controlq 用于控制设备的各项特性，这些特性将在 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue>` 节中进一步描述。

(sec:device-types-network-device-device-operation-legacy-interface-device-operation)=
### 传统接口：设备操作

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 `struct virtio_net_hdr` 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

传统驱动只在协商了 VIRTIO_NET_F_MRG_RXBUF 时，才在 `struct virtio_net_hdr` 中给出 `num_buffers`；未协商该特性时，该结构短 2 个字节。

使用传统接口时，驱动**应当**忽略发送队列和 controlq 的已用长度值。

::::{note}
历史上，有些设备会在此处填入描述符的总长度，即使实际上并没有写入任何数据。
::::

(sec:device-types-network-device-device-operation-packet-transmission)=
### 报文发送

发送单个报文很简单，但具体做法因驱动所协商的特性而异。

1. 驱动可以发送已完整计算校验和的报文。这种情况下，`flags` 为零，`gso_type` 为 VIRTIO_NET_HDR_GSO_NONE。

2. 协商了 VIRTIO_NET_F_OUT_NET_HEADER 时，驱动**可以**提供 `outer_nh_offset` 值。`outer_nh_offset` 为非零值时，表示报文中存在有效的外层网络头，并指定该头相对于报文起始处的字节偏移；否则**不得**使用 `outer_nh_offset`。

3. 如果驱动协商了 VIRTIO_NET_F_CSUM，它可以跳过报文校验和的计算：

   - `flags` 中设置了 VIRTIO_NET_HDR_F_NEEDS_CSUM；

   - `csum_start` 设为报文中开始计算校验和的偏移；

   - `csum_offset` 表示设备将新的（16 位反码）校验和放在 csum_start 之后多少字节处；

   - 报文中的 TCP 校验和字段设为 TCP 伪头的和，这样将其替换为 TCP 头和正文的反码校验和之后，即可得到正确结果。

   ::::{note}
   例如，考虑一个带部分校验和的 TCP（IPv4）报文。它有 14 字节的以太网头和 20 字节的 IP 头，其后是 TCP 头（TCP 校验和字段位于该头内偏移 16 字节处）。`csum_start` 为 14+20 = 34（TCP 校验和包含 TCP 头），`csum_offset` 为 16。如果该报文设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，则上述校验和字段指的是内层头的校验和，见下面的示例。
   ::::

4. 如果驱动协商了 VIRTIO_NET_F_HOST_TSO4、TSO6、USO 或 UFO，且报文需要进行 TCP 分段、UDP 分段或分片，则 `gso_type` 设为 VIRTIO_NET_HDR_GSO_TCPV4、TCPV6、UDP_L4 或 UDP（否则设为 VIRTIO_NET_HDR_GSO_NONE）。这种情况下，可以发送大于 1514 字节的报文：元数据指明如何复制报文头，以便将其切分为更小的报文。其他 gso 字段的设置如下：

   - 如果已协商 VIRTIO_NET_F_GUEST_HDRLEN 特性，`hdr_len` 表示每个报文需要复制的头部长度，即从报文起始处到传输层载荷起始处的字节数。如果 `gso_type` 设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，`hdr_len` 涵盖直到内层传输层头（含）为止的所有头部。否则，如果未协商 VIRTIO_NET_F_GUEST_HDRLEN 特性，`hdr_len` 是给设备的提示，说明需要保留多少字节的头部以复制到每个报文中，通常设为包括传输层头在内的头部长度[^fn1]。

     ::::{note}
     有些设备可因获知准确的头部长度而受益。
     ::::

   - `gso_size` 是每个报文在该头部之后的最大长度（即 MSS）。

   - 如果驱动协商了 VIRTIO_NET_F_HOST_ECN 特性，`gso_type` 中的 VIRTIO_NET_HDR_GSO_ECN 位表示该 TCP 报文设置了 ECN 位[^fn2]。

5. 如果驱动协商了 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO 特性，且 `gso_type` 设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，则 GSO 协议封装在 UDP 隧道中。如果外层 UDP 头需要计算校验和，驱动必须已额外协商 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM 特性，并相应地卸载外层校验和；否则，外层 UDP 头必须不要求校验和验证，即外层 UDP 校验和必须为 UDP RFC 768 所定义的正零（0x0）。其他与隧道相关的字段指明如何复制报文头，以便将其切分为更小的报文：

   - `outer_th_offset` 字段指明报文中外层传输层头的位置。该字段与 `csum_start` 不同，后者指向报文中的内层传输层头。

   - `inner_nh_offset` 字段指明报文中内层网络头的位置。

   ::::{note}
   例如，考虑一个经由 Geneve UDP 隧道（同样为 IPv4）承载、不带隧道选项、带部分校验和的 TCP（IPv4）报文。与隧道类型相关的唯一变量是隧道头长度。该报文有 14 字节的外层以太网头、20 字节的外层 IP 头，其后是 8 字节的 UDP 头（校验和值为 0）、8 字节的 Geneve 头、14 字节的内层以太网头、20 字节的内层 IP 头，以及 TCP 头（TCP 校验和字段位于该头内偏移 16 字节处）。`csum_start` 为 14+20+8+8+14+20 = 84（TCP 校验和包含 TCP 头），`csum_offset` 为 16。`inner_nh_offset` 为 14+20+8+8+14 = 62，`outer_th_offset` 为 14+20+8 = 42，`gso_type` 为 VIRTIO_NET_HDR_GSO_TCPV4 | VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 = 0x21。[^tn-geneve-offsets]
   ::::

6. 如果驱动协商了 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM 特性，所发送的报文是封装在 UDP 隧道中的 GSO 报文，且外层 UDP 头需要计算校验和，则驱动可以跳过外层头校验和的计算：

   - `flags` 中设置了 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM；

   - 报文中的外层 UDP 校验和字段设为 UDP 伪头的和，这样将其替换为外层 UDP 头和载荷的反码校验和之后，即可得到正确结果。

7. `num_buffers` 设为零。发送的报文不使用该字段。

8. 头部和报文作为一个输出描述符加入 transmitq，并通知设备有新的表项（见 {numref}`{number} {name} <sec:device-types-network-device-device-initialization>`）。
(drivernormative:device-types-network-device-device-operation-packet-transmission)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：报文发送

对于发送报文缓冲区，驱动使用的 `struct virtio_net_hdr` 结构大小**必须**与接收报文缓冲区相同。

驱动**必须**将 `num_buffers` 置为零。

如果未协商 VIRTIO_NET_F_CSUM，驱动**必须**将 `flags` 置为零，并且**应当**向设备提供已完整计算校验和的报文。

如果已协商 VIRTIO_NET_F_OUT_NET_HEADER 特性，且报文中含有有效的网络头，驱动**可以**将 `outer_nh_offset` 设为非零值，以指明外层网络头的起始偏移；否则不使用 `outer_nh_offset`。

如果协商了 VIRTIO_NET_F_HOST_TSO4，驱动**可以**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_TCPV4，以请求 TCPv4 分段；否则驱动**不得**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_TCPV4。

如果协商了 VIRTIO_NET_F_HOST_TSO6，驱动**可以**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_TCPV6，以请求 TCPv6 分段；否则驱动**不得**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_TCPV6。

如果协商了 VIRTIO_NET_F_HOST_UFO，驱动**可以**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_UDP，以请求 UDP 分片；否则驱动**不得**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_UDP。

如果协商了 VIRTIO_NET_F_HOST_USO，驱动**可以**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_UDP_L4，以请求 UDP 分段；否则驱动**不得**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_UDP_L4。

驱动**不应当**向设备发送设置了显式拥塞通知（ECN）位且需要分段卸载的 TCP 报文，除非已协商 VIRTIO_NET_F_HOST_ECN 特性；在已协商该特性的情况下，驱动**必须**在 `gso_type` 中设置 VIRTIO_NET_HDR_GSO_ECN 位。

如果协商了 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO，驱动**可以**根据内层网络头的协议类型，在 `gso_type` 中设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，以请求对 UDPv4 或 UDPv6 隧道上的 GSO 报文进行分段；否则驱动**不得**在 `gso_type` 中设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位中的任何一位。

请求对 UDP 隧道上的 GSO 报文进行分段时，如果内层网络头是 IPv4（即该报文是 TCPv4 GSO 报文），驱动**必须**设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位；否则，如果内层网络头是 IPv6，驱动**必须**设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位。

驱动**不得**向设备发送需要分段且需要外层 UDP 校验和卸载的 UDP 隧道 GSO 报文，除非 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO 和 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM 两个特性均已协商；在均已协商的情况下，驱动**必须**在 `gso_type` 中设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，并在 `flags` 中设置 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位。

如果未协商 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM，驱动**不得**在 `flags` 中设置 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位，并且**不得**向设备发送需要分段且需要外层 UDP 校验和卸载的 UDP 隧道 GSO 报文。

驱动**不得**将 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位与 VIRTIO_NET_HDR_GSO_UDP 同时设置，因为后者已被弃用、由 UDP_L4 取代，任何新特性都不会再支持它。

驱动**不得**同时设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位和 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位。

如果没有在 `gso_type` 中设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，驱动就**不得**在 `flags` 中设置 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位。

如果已协商 VIRTIO_NET_F_CSUM 特性，驱动**可以**在 `flags` 中设置 VIRTIO_NET_HDR_F_NEEDS_CSUM 位。在这种情况下：

1. 驱动**必须**校验报文中从 `csum_start` 起偏移 `csum_offset` 处的校验和，以及此前所有偏移处的校验和；

   ::::{note}
   如果 `gso_type` 不是 VIRTIO_NET_HDR_GSO_NONE，且 `gso_type` 中未设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，则 `csum_offset` 指向报文中唯一的传输层头，并且不存在由 VIRTIO_NET_HDR_F_NEEDS_CSUM 校验的其他前置校验和。
   ::::

2. 驱动**必须**将缓冲区中存放的报文校验和设为 TCP/UDP 伪头的校验和；

3. 驱动**必须**设置 `csum_start` 和 `csum_offset`，使得从 `csum_start` 到报文末尾计算反码校验和，再将结果写入相对于 `csum_start` 偏移 `csum_offset` 的位置，即可得到校验和完整的报文。

如果 VIRTIO_NET_F_HOST_TSO4、TSO6、USO 和 UFO 选项均未协商，驱动**必须**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_NONE。

如果 `gso_type` 不是 VIRTIO_NET_HDR_GSO_NONE，驱动还**必须**在 `flags` 中设置 VIRTIO_NET_HDR_F_NEEDS_CSUM 位，并且**必须**将 `gso_size` 设为期望的 MSS。

如果协商了 VIRTIO_NET_F_HOST_TSO4、TSO6、USO 或 UFO 选项中的某一个：

- 如果已协商 VIRTIO_NET_F_GUEST_HDRLEN 特性，且 `gso_type` 不是 VIRTIO_NET_HDR_GSO_NONE，驱动**必须**将 `hdr_len` 设为头部长度（包括传输层头）。如果 `gso_type` 设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，`hdr_len` 包括内层传输层头。
- 如果未协商 VIRTIO_NET_F_GUEST_HDRLEN 特性，或者 `gso_type` 为 VIRTIO_NET_HDR_GSO_NONE，驱动**应当**将 `hdr_len` 设为不小于头部长度（包括传输层头）的值。

如果已协商 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO 选项，驱动**可以**在 `gso_type` 中设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位。在这种情况下：

- 驱动**必须**将 `outer_th_offset` 设为外层 UDP 头的偏移，将 `inner_nh_offset` 设为内层网络头的偏移。`csum_start` 和 `csum_offset` 字段分别指向内层传输层头和内层传输层校验和字段。

如果已协商 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM 特性，且 `gso_type` 中设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，驱动**可以**在 `flags` 中设置 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位；在这种情况下，驱动**必须**将报文外层 UDP 头的校验和设为外层 UDP 伪头的校验和。

::::{note}
从 `outer_th_offset` 开始计算反码校验和，直至报文末尾，再将结果写入相对于 `outer_th_offset` 偏移 6 字节的位置，即可得到外层 UDP 校验和完整的报文。
::::

如果 `gso_type` 中设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，而未协商 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM 特性，则外层 UDP 头**不得**要求校验和验证。也就是说，外层 UDP 校验和的值**必须**为 0，或者为该头部经过验证的完整校验和。

::::{note}
只有当 GSO 报文的大小是 `gso_size` 的整数倍时，驱动才能在分段之前计算出各个分段外层 UDP 头的有效完整校验和，因为此时所有分段大小相同，外层 UDP 校验和所覆盖的全部数据对每个分段都相同。这些预先计算出的分段长度字段和校验和字段与 GSO 报文中的相应字段不同。在这种情况下，GSO 报文的外层 UDP 头必须携带分段后的 UDP 报文长度。
::::

如果未协商 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO 选项，驱动**不得**在 `gso_type` 中设置 VIRTIO_NET_HDR_F_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_F_GSO_UDP_TUNNEL_IPV6 位。[^tn-tunnel-flags]

如果未协商 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM 选项，驱动**不得**在 `flags` 中设置 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位。

如果设备提供了 VIRTIO_NET_F_GUEST_HDRLEN 特性，且驱动能够提供准确的头部长度，驱动**应当**接受该特性。

驱动**不得**在 `flags` 中设置 VIRTIO_NET_HDR_F_DATA_VALID 位和 VIRTIO_NET_HDR_F_RSC_INFO 位。

驱动**不得**在 `flags` 中设置 VIRTIO_NET_HDR_F_DATA_VALID 位的同时，在 `gso_type` 中设置 VIRTIO_NET_HDR_F_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_F_GSO_UDP_TUNNEL_IPV6 位。[^tn-tunnel-flags]

如果设备支持 {ref}`IPsec 操作 <sec:device-types-network-device-device-operation-ipsec-operation>`，驱动可以在 `flags` 中设置 VIRTIO_NET_HDR_F_SECURITY 位。在这种情况下：

1. 驱动**必须**创建 IPsec 出方向资源对象 {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>`；

2. 驱动**必须**将 `resource_id` 设为有效的 IPsec 出方向资源对象 ID。
(devicenormative:device-types-network-device-device-operation-packet-transmission)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：报文发送

设备**必须**忽略自己无法识别的 `flag` 位。[^tn-flag]

如果 `flags` 中未设置 VIRTIO_NET_HDR_F_NEEDS_CSUM 位，设备**不得**使用 `csum_start` 和 `csum_offset`。

如果已协商 VIRTIO_NET_F_OUT_NET_HEADER 特性，且 `outer_nh_offset` 非零，设备**可以**将 `outer_nh_offset` 用作外层网络头的偏移；否则设备**不得**使用 `outer_nh_offset`。

如果协商了 VIRTIO_NET_F_HOST_TSO4、TSO6、USO 或 UFO 选项中的某一个：

- 如果已协商 VIRTIO_NET_F_GUEST_HDRLEN 特性，且 `gso_type` 不是 VIRTIO_NET_HDR_GSO_NONE，设备**可以**将 `hdr_len` 用作传输层头的长度。

  ::::{note}
  实现应当谨慎，防止恶意驱动通过设置错误的 hdr_len 来攻击设备。
  ::::

- 如果未协商 VIRTIO_NET_F_GUEST_HDRLEN 特性，或者 `gso_type` 为 VIRTIO_NET_HDR_GSO_NONE，设备**可以**仅将 `hdr_len` 用作关于传输层头长度的提示。设备**不得**依赖 `hdr_len` 的正确性。

  ::::{note}
  这是由于各种实现中存在缺陷。
  ::::

如果 `gso_type` 中 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位和 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位均已设置，设备**不得**接受该报文。

如果 `gso_type` 中 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位和 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位均未设置，设备**不得**使用 `outer_th_offset` 和 `inner_nh_offset`。

如果 `gso_type` 中设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，且满足下列任一条件：

- `flags` 中未设置 VIRTIO_NET_HDR_F_NEEDS_CSUM；
- `flags` 中设置了 VIRTIO_NET_HDR_F_DATA_VALID；
- 除去 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位和 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位之后，`gso_type` 为 VIRTIO_NET_HDR_GSO_NONE；

设备**不得**接受该报文。

如果 `flags` 中设置了 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位，而 `gso_type` 中 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位和 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位均未设置，设备**不得**接受该报文。[^tn-most-not]

如果未设置 VIRTIO_NET_HDR_F_NEEDS_CSUM，设备**不得**依赖报文校验和的正确性。

如果 `flags` 中未设置 VIRTIO_NET_HDR_F_SECURITY 位，设备**不得**使用 `resource_id` 和 `resource_type`。

(sec:device-types-network-device-device-operation-packet-transmission-packet-transmission-interrupt)=
#### 报文发送中断

驱动通常会抑制发送 virtqueue 的中断，而在后续报文的发送路径中检查已用的报文。

该中断处理程序的常规行为是从 virtqueue 中取回已用缓冲区，并释放相应的头部和报文。

(sec:device-types-network-device-device-operation-setting-up-receive-buffers)=
### 设置接收缓冲区

通常应尽可能让接收 virtqueue 保持填满：一旦缓冲区耗尽，网络性能就会下降。

如果使用了 VIRTIO_NET_F_GUEST_TSO4、VIRTIO_NET_F_GUEST_TSO6、VIRTIO_NET_F_GUEST_UFO、VIRTIO_NET_F_GUEST_USO4 或 VIRTIO_NET_F_GUEST_USO6 特性，最大的传入报文长度为 65589 字节（14 字节以太网头，加 40 字节 IPv6 头，再加 65535 字节最大 IPv6 载荷，载荷包括所有扩展头）；否则为 1514 字节。未协商 VIRTIO_NET_F_HASH_REPORT 时，所需的接收缓冲区大小为 65601 或 1526 字节，即 12 字节的 `struct virtio_net_hdr` 加上其后的接收报文。协商了 VIRTIO_NET_F_HASH_REPORT 时，所需的接收缓冲区大小为 65609 或 1534 字节，即 20 字节的 `struct virtio_net_hdr` 加上其后的接收报文。

(drivernormative:device-types-network-device-device-operation-setting-up-receive-buffers)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设置接收缓冲区

- 如果未协商 VIRTIO_NET_F_MRG_RXBUF：

  - 如果协商了 VIRTIO_NET_F_GUEST_TSO4、VIRTIO_NET_F_GUEST_TSO6、VIRTIO_NET_F_GUEST_UFO、VIRTIO_NET_F_GUEST_USO4 或 VIRTIO_NET_F_GUEST_USO6，则在协商了 VIRTIO_NET_F_HASH_REPORT 时，驱动**应当**向接收队列填充至少 65609 字节的缓冲区，未协商时则至少为 65601 字节。

  - 否则，在协商了 VIRTIO_NET_F_HASH_REPORT 时，驱动**应当**向接收队列填充至少 1534 字节的缓冲区，未协商时则至少为 1526 字节。

- 如果协商了 VIRTIO_NET_F_MRG_RXBUF，每个缓冲区的大小**必须**至少为 `struct virtio_net_hdr` 的大小，即协商了 VIRTIO_NET_F_HASH_REPORT 时为 20 字节，未协商时为 12 字节。

::::{note}
显然，每个缓冲区都可以拆分到多个描述符元素中。
::::

计算 `struct virtio_net_hdr` 的大小时，驱动**必须**计入直到 `padding_reserved_2`（含）为止的所有字段，即协商了 VIRTIO_NET_F_OUT_NET_HEADER 或 VIRTIO_NET_F_IPSEC 时为 32 字节；或者计入直到 `inner_nh_offset` 为止的所有字段，即协商了 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO 时为 24 字节；或者计入直到 `padding_reserved` 为止的所有字段，即协商了 VIRTIO_NET_F_HASH_REPORT 时为 20 字节，未协商时为 12 字节。[^tn-header-size]

如果协商了 VIRTIO_NET_F_MQ，receiveq1……receiveqN 中将会使用的每个接收队列都**应当**填充接收缓冲区。

(devicenormative:device-types-network-device-device-operation-setting-up-receive-buffers)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设置接收缓冲区

设备**必须**将 `num_buffers` 设为容纳该传入报文所使用的描述符数量。

如果未协商 VIRTIO_NET_F_MRG_RXBUF，设备**必须**只使用一个描述符。

::::{note}
这意味着未协商 VIRTIO_NET_F_MRG_RXBUF 时，`num_buffers` 始终为 1。
::::
(sec:device-types-network-device-device-operation-processing-of-incoming-packets)=
(sec:device-types-network-device-device-operation-processing-of-packets)=
### 接收报文的处理

当报文被复制到接收队列的缓冲区中时，最佳处理方式是：先禁用该接收队列后续的已用缓冲区通知，持续处理报文直到再也找不到报文为止，然后重新启用这些通知。

处理传入报文包括以下内容：

1. `num_buffers` 表示该报文分布在多少个描述符上（包括当前描述符）：如果未协商 VIRTIO_NET_F_MRG_RXBUF，该值始终为 1。这样无需分配大缓冲区也能接收大报文：单个缓冲区放不下的报文可以延续到下一个缓冲区，依此类推。这种情况下，virtqueue 中至少会有 `num_buffers` 个已用缓冲区，设备将它们链接在一起构成一个报文，其方式类似于将报文存放在一个分布于多个描述符上的缓冲区中。其余缓冲区不以 `struct virtio_net_hdr` 开头。

2. 如果 `num_buffers` 为 1，则整个报文都包含在该缓冲区中，紧跟在 struct virtio_net_hdr 之后。

3. 如果协商了 VIRTIO_NET_F_GUEST_CSUM 特性，则 `flags` 中的 VIRTIO_NET_HDR_F_DATA_VALID 位可以被设置：此时表示设备已校验报文校验和。如果已协商 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM 特性，且 `flags` 中设置了 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位，则外层 UDP 校验和与内层传输层校验和均已校验；否则只校验了一层校验和（隧道场景下为外层校验和）。

4. 如果已协商 VIRTIO_NET_F_OUT_NET_HEADER，且报文中含有有效的网络头，则 `outer_nh_offset` **可以**设为非零值，以指明报文中外层网络头的偏移。

此外，VIRTIO_NET_F_GUEST_CSUM、TSO4、TSO6、UDP、UDP_TUNNEL 和 ECN 特性启用了接收校验和、大接收卸载和 ECN 支持，它们是 {numref}`{number} <sec:device-types-network-device-device-operation-packet-transmission>` 中所述的发送校验和、发送分段卸载和 ECN 特性在接收方向上的对应特性：

1. 如果协商了 VIRTIO_NET_F_GUEST_TSO4、TSO6、UFO、USO4 或 USO6 选项，则 `gso_type` **可以**是 VIRTIO_NET_HDR_GSO_NONE 以外的值，`gso_size` 字段表示期望的 MSS（见“报文发送”第 2 点）。

2. 如果协商了 VIRTIO_NET_F_RSC_EXT 选项（这意味着协商了 VIRTIO_NET_F_GUEST_TSO4 或 TSO6 之一），设备还会处理重复的 ACK 分段，在 `csum_start` 字段中报告已合并的 TCP 分段数，在 `csum_offset` 字段中报告重复 ACK 分段数，并在 `flags` 中设置 VIRTIO_NET_HDR_F_RSC_INFO 位。

3. 如果协商了 VIRTIO_NET_F_GUEST_CSUM 特性，则 `flags` 中的 VIRTIO_NET_HDR_F_NEEDS_CSUM 位可以被设置：此时表示报文中从 `csum_start` 起偏移 `csum_offset` 处的校验和以及此前的所有校验和均已校验。报文上的校验和是不完整的；如果 `flags` 中未设置 VIRTIO_NET_HDR_F_RSC_INFO 位，则 `csum_start` 和 `csum_offset` 指明如何计算该校验和（见“报文发送”第 1 点）。

   ::::{note}
   如果 `gso_type` 不是 VIRTIO_NET_HDR_GSO_NONE，且未设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，则 `csum_offset` 指向报文中唯一的传输层头，并且不存在由 VIRTIO_NET_HDR_F_NEEDS_CSUM 校验的其他前置校验和。
   ::::

4. 如果协商了 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO 选项，且 `gso_type` 不是 VIRTIO_NET_HDR_GSO_NONE，则**可以**设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位。在这种情况下，`outer_th_offset` 和 `inner_nh_offset` 字段给出相应头部的信息。

5. 如果协商了 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM 特性，且 `gso_type` 中设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，则 `flags` 中的 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位可以被设置：此时表示外层 UDP 校验和已校验，并且从 `outer_th_offset` 起偏移 6 处的 UDP 头校验和已设为外层 UDP 伪头的校验和。

   ::::{note}
   如果 `gso_type` 中设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，则 `csum_start` 字段指的是内层传输层头的偏移（见“报文发送”第 1 点）。如果 `flags` 中设置了 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位，则内层和外层头的校验和均已由 VIRTIO_NET_HDR_F_NEEDS_CSUM 校验；否则只校验了内层传输层头的校验和。
   ::::

如果适用，设备按照 {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets>` 中的定义，为传入报文逐个计算哈希。

如果适用，设备按照 {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-reporting-for-incoming-packets>` 中的定义，报告传入报文的哈希信息。

(devicenormative:device-types-network-device-device-operation-processing-of-incoming-packets)=
(devicenormative:device-types-network-device-device-operation-processing-of-packets)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：接收报文的处理

如果未协商 VIRTIO_NET_F_MRG_RXBUF，设备**必须**将 `num_buffers` 置为 1。

如果已协商 VIRTIO_NET_F_MRG_RXBUF，设备**必须**设置 `num_buffers`，以指明该报文（包括头部）分布在多少个缓冲区上。

如果一个接收报文分布在多个缓冲区上，设备**必须**将除最后一个以外的所有缓冲区（即前 `num_buffers` - 1 个缓冲区）完全用满，直至驱动所提供的每个缓冲区的全部长度。

设备**必须**将单个接收报文所用的全部缓冲区一起使用，使驱动观察到至少 `num_buffers` 个缓冲区已被使用。

如果未协商 VIRTIO_NET_F_GUEST_CSUM，设备**必须**将 `flags` 置为零，并且**应当**向驱动提供已完整计算校验和的报文。

如果未协商 VIRTIO_NET_F_GUEST_TSO4，设备**不得**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_TCPV4。

如果未协商 VIRTIO_NET_F_GUEST_UDP，设备**不得**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_UDP。[^tn-guest-udp]

如果未协商 VIRTIO_NET_F_GUEST_TSO6，设备**不得**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_TCPV6。

如果 VIRTIO_NET_F_GUEST_USO4 和 VIRTIO_NET_F_GUEST_USO6 均未协商，设备**不得**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_UDP_L4。

如果未协商 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO，设备**不得**在 `gso_type` 中设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位。

如果未协商 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM，设备**不得**在 `flags` 中设置 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位。

设备**不应当**向驱动发送设置了显式拥塞通知（ECN）位且需要分段卸载的 TCP 报文，除非已协商 VIRTIO_NET_F_GUEST_ECN 特性；在已协商该特性的情况下，设备**必须**在 `gso_type` 中设置 VIRTIO_NET_HDR_GSO_ECN 位。

如果已协商 VIRTIO_NET_F_OUT_NET_HEADER，且报文中含有有效的网络头，设备**可以**将 `outer_nh_offset` 设为非零值，以指明外层网络头的偏移；否则设备**不得**使用 `outer_nh_offset`。

如果已协商 VIRTIO_NET_F_GUEST_CSUM 特性，设备**可以**在 `flags` 中设置 VIRTIO_NET_HDR_F_NEEDS_CSUM 位。在这种情况下：

1. 设备**必须**校验报文中从 `csum_start` 起偏移 `csum_offset` 处的校验和，以及此前所有偏移处的校验和；

2. 设备**必须**将接收缓冲区中存放的报文校验和设为 TCP/UDP 伪头的校验和；

3. 设备**必须**设置 `csum_start` 和 `csum_offset`，使得从 `csum_start` 到报文末尾计算反码校验和，再将结果写入相对于 `csum_start` 偏移 `csum_offset` 的位置，即可得到校验和完整的报文。

设备**不得**向驱动发送封装在 UDP 隧道中且需要分段卸载的 GSO 报文，除非已协商 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO；在已协商该特性的情况下，设备**必须**根据内层网络头的协议类型，在 `gso_type` 中设置 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，**必须**将 `outer_th_offset` 和 `inner_nh_offset` 字段设为相应的头部信息，并且外层 UDP 头**不得**要求校验和卸载。

如果未协商 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM 特性，设备**不得**向驱动发送封装在 UDP 隧道中、需要分段且需要外层校验和卸载的 GSO 报文。

如果 VIRTIO_NET_F_GUEST_TSO4、TSO6、UFO、USO4 和 USO6 选项均未协商，设备**必须**将 `gso_type` 设为 VIRTIO_NET_HDR_GSO_NONE。

如果 `gso_type` 不是 VIRTIO_NET_HDR_GSO_NONE，设备还**必须**在 `flags` 中设置 VIRTIO_NET_HDR_F_NEEDS_CSUM 位，并且**必须**将 `gso_size` 设为期望的 MSS。如果协商了 VIRTIO_NET_F_RSC_EXT，设备还**必须**在 `flags` 中设置 VIRTIO_NET_HDR_F_RSC_INFO 位，将 `csum_start` 设为已合并的 TCP 分段数，并将 `csum_offset` 设为收到的重复 ACK 分段数。

如果未协商 VIRTIO_NET_F_RSC_EXT，设备**不得**在 `flags` 中设置 VIRTIO_NET_HDR_F_RSC_INFO 位。

如果协商了 VIRTIO_NET_F_GUEST_TSO4、TSO6、UFO、USO4 或 USO6 选项中的某一个，设备**应当**将 `hdr_len` 设为不小于头部长度（包括传输层头）的值。如果 `gso_type` 设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，此处所说的传输层头是指内层传输层头。

如果已协商 VIRTIO_NET_F_GUEST_CSUM 特性，设备**可以**在 `flags` 中设置 VIRTIO_NET_HDR_F_DATA_VALID 位；在这种情况下，设备**必须**校验报文校验和。如果已协商 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM 特性，且 `flags` 中设置了 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位，则外层 UDP 校验和与内层传输层校验和均已校验；否则只校验了一层校验和：在存在多层封装协议时，为最外层的校验和。

如果 `gso_type` 中设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，设备**不得**在 `flags` 中设置 VIRTIO_NET_HDR_F_DATA_VALID 位。

如果已协商 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM 特性，且 `gso_type` 中设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，设备**可以**在 `flags` 中设置 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位；在这种情况下，设备**必须**将接收缓冲区中存放的报文外层 UDP 校验和设为外层 UDP 伪头的校验和。

否则，如果已协商 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM 特性，`gso_type` 中设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，但 `flags` 中未设置 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位，则设备**必须**提供值为零的外层 UDP 头校验和，或者提供校验和完整的外层 UDP 头。

如果报文经过了 IPsec 处理，设备**必须**在 `flags` 中设置 VIRTIO_NET_HDR_F_SECURITY 位；否则**必须**清除该位。无论是否设置 VIRTIO_NET_HDR_F_SECURITY_ERR 位或 VIRTIO_NET_HDR_F_SECURITY_SA_SOFT_EXPIRY_WARN 位，设备都**必须**设置或清除该位。

如果在 IPsec 处理过程中遇到任何错误，设备**必须**在 `flags` 中设置 VIRTIO_NET_HDR_F_SECURITY_ERR 位；否则**必须**清除该位。无论是否设置 VIRTIO_NET_HDR_F_SECURITY_SA_SOFT_EXPIRY_WARN 位，设备都**必须**设置或清除该位。

如果与 `resource_id` 关联的 SA 达到了 `struct virtio_crypto_ipsec_lifetime` 中配置的 SA 生命周期软限制，设备**必须**在 `flags` 中设置 VIRTIO_NET_HDR_F_SECURITY_SA_SOFT_EXPIRY_WARN 位。见 {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>`。
(drivernormative:device-types-network-device-device-operation-processing-of-incoming-packets)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：接收报文的处理

驱动**必须**忽略自己无法识别的 `flag` 位。[^tn-flag]

如果已协商 VIRTIO_NET_F_OUT_NET_HEADER，且 `outer_nh_offset` 非零，驱动**可以**将 `outer_nh_offset` 用作外层网络头的偏移；否则驱动**不得**使用 `outer_nh_offset`。

如果 `flags` 中未设置 VIRTIO_NET_HDR_F_NEEDS_CSUM 位，或者 `flags` 中设置了 VIRTIO_NET_HDR_F_RSC_INFO 位，驱动**不得**使用 `csum_start` 和 `csum_offset`。

如果协商了 VIRTIO_NET_F_GUEST_TSO4、TSO6、UFO、USO4 或 USO6 选项中的某一个，驱动**可以**仅将 `hdr_len` 用作关于传输层头长度的提示。驱动**不得**依赖 `hdr_len` 的正确性。

::::{note}
这是由于各种实现中存在缺陷。
::::

如果 VIRTIO_NET_HDR_F_NEEDS_CSUM 和 VIRTIO_NET_HDR_F_DATA_VALID 均未设置，驱动**不得**依赖报文校验和的正确性。

如果 `gso_type` 中 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位和 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位均已设置，驱动**不得**接受该报文。

如果 `gso_type` 中 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位和 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位均未设置，驱动**不得**使用 `outer_th_offset` 和 `inner_nh_offset`。

如果 `gso_type` 中设置了 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位或 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位，且满足下列任一条件：

- `flags` 中未设置 VIRTIO_NET_HDR_F_NEEDS_CSUM 位；
- `flags` 中设置了 VIRTIO_NET_HDR_F_DATA_VALID 位；
- 除去 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 位和 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 位之后，`gso_type` 为 VIRTIO_NET_HDR_GSO_NONE；

驱动**不得**接受该报文。

如果 `flags` 中设置了 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位和 VIRTIO_NET_HDR_F_NEEDS_CSUM 位，而 `gso_type` 中的 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 和 VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 两位均未设置，驱动**不得**接受该报文。[^tn-most-not]

`flags` 中同时设置 VIRTIO_NET_HDR_F_SECURITY 和 VIRTIO_NET_HDR_F_SECURITY_ERR 位，表示设备在处理该 IPsec 报文时遇到了处理错误。该报文未必是“错误报文”，例如某个 SA 未被卸载，或者 SA 已达到 `struct virtio_crypto_ipsec_lifetime` 中配置的 SA 生命周期硬限制。因此，`vnet_hdr` 中的这两位都会被设置。

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets)=
#### 接收报文的哈希计算

设备在下列情况下尝试计算逐报文哈希：

- 协商了 VIRTIO_NET_F_RSS 特性。设备使用该哈希来确定将传入报文放入哪个接收 virtqueue。
- 协商了 VIRTIO_NET_F_HASH_REPORT 特性。设备随报文报告哈希值和哈希类型。

如果协商了 VIRTIO_NET_F_RSS 特性：

- 设备将 virtio_net_rss_config 结构的 `hash_types` 用作“已启用哈希类型”位掩码。
- 如果还协商了 VIRTIO_NET_F_HASH_TUNNEL 特性，设备将 virtnet_hash_tunnel 结构的 `enabled_tunnel_types` 用作“已启用内层头哈希的封装类型”位掩码。
- 设备使用 virtio_net_rss_config 结构的 `hash_key_data` 和 `hash_key_length` 所定义的密钥（见 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-setting-rss-parameters>`）。

如果未协商 VIRTIO_NET_F_RSS 特性：

- 设备将 virtio_net_hash_config 结构的 `hash_types` 用作“已启用哈希类型”位掩码。
- 如果还协商了 VIRTIO_NET_F_HASH_TUNNEL 特性，设备将 virtnet_hash_tunnel 结构的 `enabled_tunnel_types` 用作“已启用内层头哈希的封装类型”位掩码。
- 设备使用 virtio_net_hash_config 结构的 `hash_key_data` 和 `hash_key_length` 所定义的密钥（见 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode-hash-calculation>`）。

注意，如果设备提供 VIRTIO_NET_F_HASH_REPORT，那么即使设备只支持一对 virtqueue，也**必须**支持 VIRTIO_NET_CTRL_MQ 类中的至少一条命令，用于配置所报告的哈希参数：

- 如果设备提供 VIRTIO_NET_F_RSS，则**必须**按照 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-setting-rss-parameters>` 支持 VIRTIO_NET_CTRL_MQ_RSS_CONFIG 命令。
- 否则，设备**必须**按照 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode-hash-calculation>` 支持 VIRTIO_NET_CTRL_MQ_HASH_CONFIG 命令。

逐报文哈希的计算可能取决于 IP 报文的类型。见 {ref}`[IP] <intro:ip>`、{ref}`[UDP] <intro:udp>` 和 {ref}`[TCP] <intro:tcp>`。

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-supported-enabled-hash-types)=
##### 支持/启用的哈希类型

适用于 IPv4 报文的哈希类型：

```c
#define VIRTIO_NET_HASH_TYPE_IPv4              (1 << 0)
#define VIRTIO_NET_HASH_TYPE_TCPv4             (1 << 1)
#define VIRTIO_NET_HASH_TYPE_UDPv4             (1 << 2)
```

适用于不带扩展头的 IPv6 报文的哈希类型

```c
#define VIRTIO_NET_HASH_TYPE_IPv6              (1 << 3)
#define VIRTIO_NET_HASH_TYPE_TCPv6             (1 << 4)
#define VIRTIO_NET_HASH_TYPE_UDPv6             (1 << 5)
```

适用于带扩展头的 IPv6 报文的哈希类型

```c
#define VIRTIO_NET_HASH_TYPE_IP_EX             (1 << 6)
#define VIRTIO_NET_HASH_TYPE_TCP_EX            (1 << 7)
#define VIRTIO_NET_HASH_TYPE_UDP_EX            (1 << 8)
```

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-ipv4-packets)=
##### IPv4 报文

设备根据“已启用哈希类型”位掩码，按如下方式计算 IPv4 报文的哈希：

- 若设置了 VIRTIO_NET_HASH_TYPE_TCPv4，且报文有 TCP 头，哈希对下列字段计算：

  - 源 IP 地址

  - 目的 IP 地址

  - 源 TCP 端口

  - 目的 TCP 端口

- 否则，若设置了 VIRTIO_NET_HASH_TYPE_UDPv4，且报文有 UDP 头，哈希对下列字段计算：

  - 源 IP 地址

  - 目的 IP 地址

  - 源 UDP 端口

  - 目的 UDP 端口

- 否则，若设置了 VIRTIO_NET_HASH_TYPE_IPv4，哈希对下列字段计算：

  - 源 IP 地址

  - 目的 IP 地址

- 否则，设备不计算哈希。

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-ipv6-packets-without-extension-header)=
##### 不带扩展头的 IPv6 报文

设备根据“已启用哈希类型”位掩码，按如下方式计算不带扩展头的 IPv6 报文的哈希：

- 若设置了 VIRTIO_NET_HASH_TYPE_TCPv6，且报文有 TCPv6 头，哈希对下列字段计算：

  - 源 IPv6 地址

  - 目的 IPv6 地址

  - 源 TCP 端口

  - 目的 TCP 端口

- 否则，若设置了 VIRTIO_NET_HASH_TYPE_UDPv6，且报文有 UDPv6 头，哈希对下列字段计算：

  - 源 IPv6 地址

  - 目的 IPv6 地址

  - 源 UDP 端口

  - 目的 UDP 端口

- 否则，若设置了 VIRTIO_NET_HASH_TYPE_IPv6，哈希对下列字段计算：

  - 源 IPv6 地址

  - 目的 IPv6 地址

- 否则，设备不计算哈希。

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-ipv6-packets-with-extension-header)=
##### 带扩展头的 IPv6 报文

设备根据“已启用哈希类型”位掩码，按如下方式计算带扩展头的 IPv6 报文的哈希：

- 若设置了 VIRTIO_NET_HASH_TYPE_TCP_EX，且报文有 TCPv6 头，哈希对下列字段计算：

  - IPv6 目的选项头中家乡地址选项所含的家乡地址；若不存在该扩展头，则使用源 IPv6 地址。

  - 相关扩展头中 Routing-Header-Type-2 所含的 IPv6 地址；若不存在该扩展头，则使用目的 IPv6 地址。

  - 源 TCP 端口

  - 目的 TCP 端口

- 否则，若设置了 VIRTIO_NET_HASH_TYPE_UDP_EX，且报文有 UDPv6 头，哈希对下列字段计算：

  - IPv6 目的选项头中家乡地址选项所含的家乡地址；若不存在该扩展头，则使用源 IPv6 地址。

  - 相关扩展头中 Routing-Header-Type-2 所含的 IPv6 地址；若不存在该扩展头，则使用目的 IPv6 地址。

  - 源 UDP 端口

  - 目的 UDP 端口

- 否则，若设置了 VIRTIO_NET_HASH_TYPE_IP_EX，哈希对下列字段计算：

  - IPv6 目的选项头中家乡地址选项所含的家乡地址；若不存在该扩展头，则使用源 IPv6 地址。

  - 相关扩展头中 Routing-Header-Type-2 所含的 IPv6 地址；若不存在该扩展头，则使用目的 IPv6 地址。

- 否则，跳过 IPv6 扩展头，按照不带扩展头的 IPv6 报文的定义计算哈希（见 {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-ipv6-packets-without-extension-header>`）。

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-inner-header-hash)=
#### 内层头哈希

如果协商了 VIRTIO_NET_F_HASH_TUNNEL，驱动可以发送 VIRTIO_NET_CTRL_HASH_TUNNEL_SET 命令来配置内层头哈希的计算。

```c
struct virtnet_hash_tunnel {
    le32 enabled_tunnel_types;
};

#define VIRTIO_NET_CTRL_HASH_TUNNEL 7
 #define VIRTIO_NET_CTRL_HASH_TUNNEL_SET 0
```

`enabled_tunnel_types` 字段是一个位掩码，表示已对哪些封装类型启用内层头哈希。见 {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-encapsulation-types-supported-enabled-for-inner-header-hash>`。

VIRTIO_NET_CTRL_HASH_TUNNEL 类只有一条命令：VIRTIO_NET_CTRL_HASH_TUNNEL_SET，它使用 virtnet_hash_tunnel 结构为设备设置 `enabled_tunnel_types`，该结构对设备只读。

通过将 `enabled_tunnel_types` 设为 0 的 VIRTIO_NET_CTRL_HASH_TUNNEL_SET 命令，可以禁用内层头哈希。

初始时（驱动发出任何 VIRTIO_NET_CTRL_HASH_TUNNEL_SET 命令之前），所有封装类型的内层头哈希都是禁用的。

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-encapsulated-packet)=
##### 封装报文

多种隧道协议允许将内层的载荷报文封装在外层的封装报文中。因此，封装报文同时包含外层头和内层头，设备基于内层头或外层头计算哈希。

如果已协商 VIRTIO_NET_F_HASH_TUNNEL，且收到的封装报文的外层头与 `enabled_tunnel_types` 中启用的某个封装类型匹配，则设备使用内层头计算哈希（目前仅支持单层封装）。

如果已协商 VIRTIO_NET_F_HASH_TUNNEL，且收到的报文的（外层）头与 `enabled_tunnel_types` 中启用的任何封装类型都不匹配，则设备使用外层头计算哈希。

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-encapsulation-types-supported-enabled-for-inner-header-hash)=
##### 内层头哈希支持/启用的封装类型

适用于内层头哈希的封装类型：

```c
#define VIRTIO_NET_HASH_TUNNEL_TYPE_GRE_2784    (1 << 0) /* [RFC2784] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_GRE_2890    (1 << 1) /* [RFC2890] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_GRE_7676    (1 << 2) /* [RFC7676] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_GRE_UDP     (1 << 3) /* [GRE-in-UDP] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_VXLAN       (1 << 4) /* [VXLAN] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_VXLAN_GPE   (1 << 5) /* [VXLAN-GPE] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_GENEVE      (1 << 6) /* [GENEVE] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_IPIP        (1 << 7) /* [IPIP] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_NVGRE       (1 << 8) /* [NVGRE] */
```

##### 建议

内层头哈希的用法示例：

- 对于外层头缺乏熵的早期隧道协议，可以将 RSS 与内层头哈希结合使用，把外层头相同但内层头不同的流分散到不同队列上，从而提高性能。
- 识别分布在多条外层隧道上的同一条内层流。

由于使用内层头哈希会完全舍弃外层头的熵，如果内层头受攻击者控制，必须谨慎对待，因为攻击者可以故意构造熵不足的配置。

除了禁用内层头哈希之外，缓解措施还取决于哈希的用途。当哈希只用于 RSS 队列选择时，内层头哈希可能带来服务质量（QoS）方面的限制。

(devicenormative:device-types-network-device-device-operation-control-virtqueue-inner-header-hash)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：内层头哈希

如果收到的报文（外层）头不匹配 `enabled_tunnel_types` 中启用的任何封装类型，设备**必须**对外层头计算哈希。

如果设备在 `enabled_tunnel_types` 中收到任何未在 `supported_tunnel_types` 中设置的位，则**应当**以 VIRTIO_NET_ERR 回应 VIRTIO_NET_CTRL_HASH_TUNNEL_SET 命令。

如果驱动通过 VIRTIO_NET_CTRL_HASH_TUNNEL_SET 将 `enabled_tunnel_types` 设为 0，或者在设备复位时，设备**必须**对所有封装类型禁用内层头哈希。

(drivernormative:device-types-network-device-device-operation-control-virtqueue-inner-header-hash)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：内层头哈希

驱动在发出 VIRTIO_NET_CTRL_HASH_TUNNEL_SET 命令时，**必须**已协商 VIRTIO_NET_F_HASH_TUNNEL 特性。

驱动**不得**在 `enabled_tunnel_types` 中设置任何未在 `supported_tunnel_types` 中设置的位。

驱动**必须**忽略 `supported_tunnel_types` 中本规范未说明的位。

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-reporting-for-incoming-packets)=
#### 接收报文的哈希上报

如果已协商 VIRTIO_NET_F_HASH_REPORT，且设备已为该报文计算出哈希，则设备将所计算哈希的报告类型填入 `hash_report`，并将所计算的哈希值填入 `hash_value`。

如果已协商 VIRTIO_NET_F_HASH_REPORT，但由于某种原因未计算哈希，则设备将 `hash_report` 设为 VIRTIO_NET_HASH_REPORT_NONE。

设备可以在 `hash_report` 中报告的可能取值定义如下。它们与 {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-supported-enabled-hash-types>` 中定义的受支持哈希类型按如下关系对应：

VIRTIO_NET_HASH_TYPE_XXX = 1 << (VIRTIO_NET_HASH_REPORT_XXX - 1)

```c
#define VIRTIO_NET_HASH_REPORT_NONE            0
#define VIRTIO_NET_HASH_REPORT_IPv4            1
#define VIRTIO_NET_HASH_REPORT_TCPv4           2
#define VIRTIO_NET_HASH_REPORT_UDPv4           3
#define VIRTIO_NET_HASH_REPORT_IPv6            4
#define VIRTIO_NET_HASH_REPORT_TCPv6           5
#define VIRTIO_NET_HASH_REPORT_UDPv6           6
#define VIRTIO_NET_HASH_REPORT_IPv6_EX         7
#define VIRTIO_NET_HASH_REPORT_TCPv6_EX        8
#define VIRTIO_NET_HASH_REPORT_UDPv6_EX        9
```

(sec:device-types-network-device-device-operation-control-virtqueue)=
### 控制 virtqueue

驱动使用控制 virtqueue（如果已协商 VIRTIO_NET_F_CTRL_VQ）发送命令，以操作设备中那些不易映射到配置空间的各项特性。

所有命令的形式如下：

```c
struct virtio_net_ctrl {
        u8 class;
        u8 command;
        u8 command-specific-data[];
        u8 ack;
        u8 command-specific-result[];
};

/* ack values */
#define VIRTIO_NET_OK     0
#define VIRTIO_NET_ERR    1
```

`class`、`command` 和 `command-specific-data` 由驱动设置，`ack` 字节和可选的 `command-specific-result` 由设备设置。如果 `ack` 不是 VIRTIO_NET_OK，驱动除了发出诊断信息之外几乎无能为力。

VIRTIO_NET_CTRL_STATS_QUERY 和 VIRTIO_NET_CTRL_STATS_GET 命令包含 `command-specific-result`。

(sec:device-types-network-device-device-operation-control-virtqueue-packet-receive-filtering)=
(sec:device-types-network-device-device-operation-control-virtqueue-setting-promiscuous-mode)=
#### 报文接收过滤

如果协商了 VIRTIO_NET_F_CTRL_RX 和 VIRTIO_NET_F_CTRL_RX_EXTRA 特性，驱动可以发送用于混杂模式、组播接收、单播接收和广播接收的控制命令。

::::{note}
一般而言，这些命令只是尽力而为：不需要的报文仍可能到达。
::::

```c
#define VIRTIO_NET_CTRL_RX    0
 #define VIRTIO_NET_CTRL_RX_PROMISC      0
 #define VIRTIO_NET_CTRL_RX_ALLMULTI     1
 #define VIRTIO_NET_CTRL_RX_ALLUNI       2
 #define VIRTIO_NET_CTRL_RX_NOMULTI      3
 #define VIRTIO_NET_CTRL_RX_NOUNI        4
 #define VIRTIO_NET_CTRL_RX_NOBCAST      5
```

(devicenormative:device-types-network-device-device-operation-control-virtqueue-packet-receive-filtering)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：报文接收过滤

如果协商了 VIRTIO_NET_F_CTRL_RX 特性，设备**必须**支持以下 VIRTIO_NET_CTRL_RX 类命令：

- VIRTIO_NET_CTRL_RX_PROMISC 用于打开和关闭混杂模式。`command-specific-data` 为一个字节，取值 0（关闭）或 1（打开）。混杂模式打开时，设备**应当**接收所有传入报文。即使由 VIRTIO_NET_CTRL_RX 类命令设置的其他某种模式处于打开状态，该命令也**应当**生效。
- VIRTIO_NET_CTRL_RX_ALLMULTI 用于打开和关闭全组播接收。`command-specific-data` 为一个字节，取值 0（关闭）或 1（打开）。全组播接收打开时，设备**应当**允许所有传入的组播报文。

如果协商了 VIRTIO_NET_F_CTRL_RX_EXTRA 特性，设备**必须**支持以下 VIRTIO_NET_CTRL_RX 类命令：

- VIRTIO_NET_CTRL_RX_ALLUNI 用于打开和关闭全单播接收。`command-specific-data` 为一个字节，取值 0（关闭）或 1（打开）。全单播接收打开时，设备**应当**允许所有传入的单播报文。
- VIRTIO_NET_CTRL_RX_NOMULTI 用于抑制组播接收。`command-specific-data` 为一个字节，取值 0（允许组播接收）或 1（抑制组播接收）。组播接收被抑制时，设备**不应当**向驱动发送组播报文。即使 VIRTIO_NET_CTRL_RX_ALLMULTI 处于打开状态，该命令也**应当**生效。该过滤**不应当**作用于广播报文。
- VIRTIO_NET_CTRL_RX_NOUNI 用于抑制单播接收。`command-specific-data` 为一个字节，取值 0（允许单播接收）或 1（抑制单播接收）。单播接收被抑制时，设备**不应当**向驱动发送单播报文。即使 VIRTIO_NET_CTRL_RX_ALLUNI 处于打开状态，该命令也**应当**生效。
- VIRTIO_NET_CTRL_RX_NOBCAST 用于抑制广播接收。`command-specific-data` 为一个字节，取值 0（允许广播接收）或 1（抑制广播接收）。广播接收被抑制时，设备**不应当**向驱动发送广播报文。即使 VIRTIO_NET_CTRL_RX_ALLMULTI 处于打开状态，该命令也**应当**生效。

(drivernormative:device-types-network-device-device-operation-control-virtqueue-packet-receive-filtering)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：报文接收过滤

如果未协商 VIRTIO_NET_F_CTRL_RX 特性，驱动**不得**发出 VIRTIO_NET_CTRL_RX_PROMISC 或 VIRTIO_NET_CTRL_RX_ALLMULTI 命令。

如果未协商 VIRTIO_NET_F_CTRL_RX_EXTRA 特性，驱动**不得**发出 VIRTIO_NET_CTRL_RX_ALLUNI、VIRTIO_NET_CTRL_RX_NOMULTI、VIRTIO_NET_CTRL_RX_NOUNI 或 VIRTIO_NET_CTRL_RX_NOBCAST 命令。

(sec:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering)=
#### 设置 MAC 地址过滤

如果协商了 VIRTIO_NET_F_CTRL_RX 特性，驱动可以发送用于 MAC 地址过滤的控制命令。

```c
struct virtio_net_ctrl_mac {
        le32 entries;
        u8 macs[entries][6];
};

#define VIRTIO_NET_CTRL_MAC    1
 #define VIRTIO_NET_CTRL_MAC_TABLE_SET        0
 #define VIRTIO_NET_CTRL_MAC_ADDR_SET         1
```

设备可以按任意数量的目的 MAC 地址过滤传入报文[^fn3]。该表通过 VIRTIO_NET_CTRL_MAC 类的 VIRTIO_NET_CTRL_MAC_TABLE_SET 命令设置。`command-specific-data` 是两个由 6 字节 MAC 地址组成的变长表（格式如 `struct virtio_net_ctrl_mac` 所述）：第一个表包含单播地址，第二个表包含组播地址。

VIRTIO_NET_CTRL_MAC_ADDR_SET 命令用于设置接收过滤所接受的默认 MAC 地址（如果协商了 VIRTIO_NET_F_MAC，该值会反映到配置空间的 `mac` 中）。

VIRTIO_NET_CTRL_MAC_ADDR_SET 的 `command-specific-data` 是 6 字节 MAC 地址。

(devicenormative:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设置 MAC 地址过滤

复位时，设备的 MAC 过滤表**必须**为空。

设备**必须**在消费 VIRTIO_NET_CTRL_MAC_TABLE_SET 命令之前更新 MAC 过滤表。

如果协商了 VIRTIO_NET_F_MAC，设备**必须**在消费 VIRTIO_NET_CTRL_MAC_ADDR_SET 命令之前更新配置空间中的 `mac`。

如果传入报文的目的 MAC 既不匹配 `mac`（或通过 VIRTIO_NET_CTRL_MAC_ADDR_SET 设置的地址），也不匹配 MAC 过滤表，设备**应当**丢弃该报文。

(drivernormative:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设置 MAC 地址过滤

如果未协商 VIRTIO_NET_F_CTRL_RX，驱动**不得**发出 VIRTIO_NET_CTRL_MAC 类命令。[^tn-mac-features]

如果协商了 VIRTIO_NET_F_CTRL_RX，且默认 MAC 地址与 `mac` 不同，驱动**应当**发出 VIRTIO_NET_CTRL_MAC_ADDR_SET 命令来设置默认 MAC 地址。

驱动**必须**在 VIRTIO_NET_CTRL_MAC_TABLE_SET 命令之后依次给出：一个 le32 数值、该数值个非组播 MAC 地址、另一个 le32 数值、该数值个组播地址。两个数值都**可以**为 0。

(sec:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering-legacy-interface-setting-mac-address-filtering)=
##### 传统接口：设置 MAC 地址过滤

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_net_ctrl_mac 中的 `entries`，而不是用小端序（不使用传统接口时才必须用小端序）。

未协商 VIRTIO_NET_F_CTRL_MAC_ADDR 的传统驱动会在网卡接收报文时修改配置空间中的 `mac`。这些驱动总是从第一个字节到最后一个字节依次写入 MAC 地址。因此，检测到这类驱动后，过渡设备**可以**推迟更新 MAC 地址，也**可以**推迟处理收到的报文，直到驱动写完配置空间中 `mac` 的最后一个字节。

(sec:device-types-network-device-device-operation-control-virtqueue-vlan-filtering)=
#### VLAN 过滤

如果驱动协商了 VIRTIO_NET_F_CTRL_VLAN 特性，驱动可以控制设备中的 VLAN 过滤表。VLAN 过滤表只作用于带 VLAN 标记的报文。

协商了 VIRTIO_NET_F_CTRL_VLAN 时，设备的 VLAN 过滤表初始为空。

::::{note}
与基于 MAC 地址的过滤类似，VLAN 过滤也只是尽力而为：不需要的报文仍可能到达。
::::

```c
#define VIRTIO_NET_CTRL_VLAN       2
 #define VIRTIO_NET_CTRL_VLAN_ADD             0
 #define VIRTIO_NET_CTRL_VLAN_DEL             1
```

VIRTIO_NET_CTRL_VLAN_ADD 和 VIRTIO_NET_CTRL_VLAN_DEL 两条命令都以一个小端 16 位 VLAN ID 作为 `command-specific-data`。

VIRTIO_NET_CTRL_VLAN_ADD 命令将指定的 VLAN 加入 VLAN 过滤表。

VIRTIO_NET_CTRL_VLAN_DEL 命令将指定的 VLAN 从 VLAN 过滤表中删除。

(devicenormative:device-types-network-device-device-operation-control-virtqueue-vlan-filtering)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：VLAN 过滤

未协商 VIRTIO_NET_F_CTRL_VLAN 时，设备**必须**接受所有带 VLAN 标记的报文。

协商了 VIRTIO_NET_F_CTRL_VLAN 时，对于 VLAN 标记存在于 VLAN 过滤表中的所有带 VLAN 标记的报文，设备**必须**接受；对于 VLAN 标记不在 VLAN 过滤表中的所有带 VLAN 标记的报文，设备**应当**丢弃。

(sec:device-types-network-device-device-operation-control-virtqueue-vlan-filtering-legacy-interface-vlan-filtering)=
##### 传统接口：VLAN 过滤

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 VLAN ID，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-network-device-device-operation-control-virtqueue-gratuitous-packet-sending)=
#### 免费（gratuitous）报文发送

如果驱动协商了 VIRTIO_NET_F_GUEST_ANNOUNCE（依赖 VIRTIO_NET_F_CTRL_VQ），设备可以要求驱动发送免费报文；这通常发生在客户机被物理迁移之后，此时客户机需要在新的网络链路上宣告自己的存在。（由于虚拟机监控器不了解客户机的网络配置（例如带标记的 VLAN），以这种方式提示客户机是最简单的做法。）

```c
#define VIRTIO_NET_CTRL_ANNOUNCE       3
 #define VIRTIO_NET_CTRL_ANNOUNCE_ACK             0
```

驱动注意到设备配置发生变化时，会检查设备配置 `status` 字段中的 VIRTIO_NET_S_ANNOUNCE 位。VIRTIO_NET_CTRL_ANNOUNCE_ACK 命令用于表示驱动已收到该通知，设备随即清除 `status` 中的 VIRTIO_NET_S_ANNOUNCE 位。

处理该通知包括：

1. 发送免费报文（例如 ARP），或者标记存在待发送的免费报文，交由延迟例程发送。

2. 通过控制 vq 发送 VIRTIO_NET_CTRL_ANNOUNCE_ACK 命令。

(drivernormative:device-types-network-device-device-operation-control-virtqueue-gratuitous-packet-sending)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：免费报文发送

如果驱动协商了 VIRTIO_NET_F_GUEST_ANNOUNCE，它**应当**在 `status` 中看到 VIRTIO_NET_S_ANNOUNCE 位之后，把自己的新位置告知网络对端。驱动**必须**在命令队列上发送一条 class 为 VIRTIO_NET_CTRL_ANNOUNCE、command 为 VIRTIO_NET_CTRL_ANNOUNCE_ACK 的命令。

(devicenormative:device-types-network-device-device-operation-control-virtqueue-gratuitous-packet-sending)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：免费报文发送

如果协商了 VIRTIO_NET_F_GUEST_ANNOUNCE，设备在收到 class 为 VIRTIO_NET_CTRL_ANNOUNCE、command 为 VIRTIO_NET_CTRL_ANNOUNCE_ACK 的命令缓冲区后，**必须**在将该缓冲区标记为已用之前，清除 `status` 中的 VIRTIO_NET_S_ANNOUNCE 位。

(sec:device-types-network-device-device-operation-control-virtqueue-device-operation-in-multiqueue-mode)=
#### 多队列模式下的设备操作

本规范定义了以下几种模式，设备在使用多个发送/接收 virtqueue 工作时**可以**实现这些模式：

- 自动接收分流，定义见 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode>`。如果设备支持该模式，则提供 VIRTIO_NET_F_MQ 特性位。
- 接收端缩放（RSS），定义见 {numref}`{number} <devicenormative:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-rss-processing>`。如果设备支持该模式，则提供 VIRTIO_NET_F_RSS 特性位。

设备**可以**只支持其中一种，也可以两种都支持。驱动**可以**协商设备支持的任何一组特性。

多队列默认关闭。

驱动通过发送 `class` 为 VIRTIO_NET_CTRL_MQ 的命令来启用多队列。`command` 用于选择多队列的工作模式，如下所示：

```c
#define VIRTIO_NET_CTRL_MQ    4
 #define VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET        0 (for automatic receive steering)
 #define VIRTIO_NET_CTRL_MQ_RSS_CONFIG          1 (for configurable receive steering)
 #define VIRTIO_NET_CTRL_MQ_HASH_CONFIG         2 (for configurable hash calculation)
```

如果协商了多种多队列模式，最终的设备配置由驱动最后发送的命令决定。

(sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode)=
#### 多队列模式下的自动接收分流

如果驱动协商了 VIRTIO_NET_F_MQ 特性位（依赖 VIRTIO_NET_F_CTRL_VQ），驱动**可以**在多个 transmitq1……transmitqN 中的某一个上发送传出报文，并要求设备根据报文流将传入报文放入多个 receiveq1……receiveqN 中的某一个。

驱动通过发送 VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET 命令启用多队列，该命令指定要使用的发送队列和接收队列的数量（最多为 `max_virtqueue_pairs`）；此后**可以**使用 transmitq1……transmitqn 和 receiveq1……receiveqn，其中 n=`virtqueue_pairs`。

```c
struct virtio_net_ctrl_mq_pairs_set {
       le16 virtqueue_pairs;
};
#define VIRTIO_NET_CTRL_MQ_VQ_PAIRS_MIN        1
#define VIRTIO_NET_CTRL_MQ_VQ_PAIRS_MAX        0x8000
```

通过 VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET 命令启用多队列后，设备**必须**基于报文流进行自动接收分流。接收分流分类器的配置是隐式的：驱动在 transmitqX 上发送了某个流的报文之后，设备**应当**将该流的传入报文分流到 receiveqX。对于单向协议，或者尚未发送任何报文时，设备**可以**将报文分流到指定的 receiveq1……receiveqn 中随机的一个队列。

发送 `virtqueue_pairs` 为 1（这是默认值）的 VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET 命令，并等待设备使用该命令缓冲区，即可禁用多队列。

(drivernormative:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：多队列模式下的自动接收分流

驱动**必须**先配置好各 virtqueue，然后再通过 VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET 命令启用它们。

驱动请求的 `virtqueue_pairs` **不得**为 0，也**不得**大于设备配置空间中的 `max_virtqueue_pairs`。

在发出 VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET 命令之前，驱动**必须**只将报文放入 transmitq1。

一旦将 VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET 命令放入可用环，驱动**不得**再将报文放入编号大于 `virtqueue_pairs` 的发送队列。

(devicenormative:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：多队列模式下的自动接收分流

复位初始化之后，设备**必须**只将报文放入 receiveq1。

设备一旦将 VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET 命令放入已用缓冲区，就**不得**再将报文放入编号大于 `virtqueue_pairs` 的接收队列。

如果目的接收队列正在复位（见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`），设备**应当**重新随机选择另一个队列。如果所有接收队列都在复位，设备**必须**丢弃该报文。

(sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode-legacy-interface-automatic-receive-steering-in-multiqueue-mode)=
##### 传统接口：多队列模式下的自动接收分流

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 `virtqueue_pairs`，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode-hash-calculation)=
##### 哈希计算

如果协商了 VIRTIO_NET_F_HASH_REPORT，且设备使用自动接收分流，设备**必须**支持一条用于配置哈希计算参数的命令。

驱动按如下方式提供哈希计算参数：

`class` 为 VIRTIO_NET_CTRL_MQ，`command` 为 VIRTIO_NET_CTRL_MQ_HASH_CONFIG。

`command-specific-data` 的格式如下：

```c
struct virtio_net_hash_config {
    le32 hash_types;
    le16 reserved[4];
    u8 hash_key_length;
    u8 hash_key_data[hash_key_length];
};
```

`hash_types` 字段包含允许的哈希类型的位掩码，定义见 {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-supported-enabled-hash-types>`。初始时，设备禁用所有哈希类型，只报告 VIRTIO_NET_HASH_REPORT_NONE。

`reserved` 字段**必须**全为零。定义该字段是为了使该结构的布局与 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss>` 中定义的 virtio_net_rss_config 结构一致。

`hash_key_length` 和 `hash_key_data` 字段定义哈希计算所用的密钥。

(sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss)=
#### 接收端缩放（RSS）

如果设备支持采用 Toeplitz 哈希计算且参数可配置的 RSS 接收分流，则设备提供 VIRTIO_NET_F_RSS 特性。

驱动按 {numref}`{number} <sec:device-types-network-device-device-configuration-layout>` 所述读取设备配置，以查询设备的 RSS 能力。

(sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-setting-rss-parameters)=
##### 设置 RSS 参数

驱动发送 VIRTIO_NET_CTRL_MQ_RSS_CONFIG 命令，其 `command-specific-data` 采用如下格式：

```c
struct rss_rq_id {
   le16 vq_index_1_16: 15; /* Bits 1 to 16 of the virtqueue index */
   le16 reserved: 1; /* Set to zero */
};

struct virtio_net_rss_config {
    le32 hash_types;
    le16 indirection_table_mask;
    struct rss_rq_id unclassified_queue;
    struct rss_rq_id indirection_table[indirection_table_length];
    le16 max_tx_vq;
    u8 hash_key_length;
    u8 hash_key_data[hash_key_length];
};
```

`hash_types` 字段包含允许的哈希类型的位掩码，定义见 {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-supported-enabled-hash-types>`。

`indirection_table_mask` 字段是一个掩码，作用于计算出的哈希，以得到 `indirection_table` 数组中的索引。`indirection_table` 的表项数为（`indirection_table_mask` + 1）。

`rss_rq_id` 是接收 virtqueue 的 ID。`vq_index_1_16` 由 virtqueue 索引的第 1 到 16 位组成。例如，`vq_index_1_16` 的值为 3 时对应 virtqueue 索引 6，即 receiveq4。

`unclassified_queue` 字段指定用于放置未分类报文的接收 virtqueue 的 ID。

`indirection_table` 字段是一个接收 virtqueue ID 数组。

驱动设置 `max_tx_vq`，告知设备驱动可以使用多少个发送 virtqueue（transmitq1……transmitq`max_tx_vq`）。

`hash_key_length` 和 `hash_key_data` 字段定义哈希计算所用的密钥。

(drivernormative:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设置 RSS 参数

如果未协商 VIRTIO_NET_F_RSS 特性，驱动**不得**发送 VIRTIO_NET_CTRL_MQ_RSS_CONFIG 命令。

驱动**必须**只使用已启用的接收 virtqueue ID 填充 `indirection_table` 数组。

`indirection_table` 的表项数（`indirection_table_mask` + 1）**必须**是 2 的幂。

驱动使用的 `indirection_table_mask` 值**必须**小于设备报告的 `rss_max_indirection_table_length`。

驱动**不得**设置设备不支持的任何 VIRTIO_NET_HASH_TYPE_ 标志。

(devicenormative:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-rss-processing)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：RSS 处理

设备**必须**按如下方式确定网络报文的目的队列：

- 按照 {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets>` 中的定义计算报文的哈希。
- 如果设备没有为该报文计算哈希，则将该报文导向 virtio_net_rss_config 结构中 `unclassified_queue` 所指定的接收队列。
- 将 `indirection_table_mask` 作用于计算出的哈希，并将结果用作间接表中的索引，以得到目的接收 virtqueue 的 ID。
- 如果目的接收队列正在复位（见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`），设备**必须**丢弃该报文。

(sec:device-types-network-device-device-operation-control-virtqueue-rss-context)=
#### RSS 上下文

一个 RSS 上下文由 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss>` 规定的可配置参数构成。

VIRTIO_NET_F_RSS 所支持的 RSS 配置视为默认的 RSS 配置。

如果设备支持一个或多个 RSS 上下文（不含默认 RSS 配置）及可配置参数，则设备提供 VIRTIO_NET_F_RSS_CONTEXT 特性。

(sec:device-types-network-device-device-operation-control-virtqueue-rss-context-querying-rss-context-capability)=
##### 查询 RSS 上下文能力

```c
#define VIRTNET_RSS_CTX_CTRL 9
 #define VIRTNET_RSS_CTX_CTRL_CAP_GET  0
 #define VIRTNET_RSS_CTX_CTRL_ADD      1
 #define VIRTNET_RSS_CTX_CTRL_MOD      2
 #define VIRTNET_RSS_CTX_CTRL_DEL      3

struct virtnet_rss_ctx_cap {
    le16 max_rss_contexts;
}
```

`max_rss_contexts` 字段指定设备支持的 RSS 上下文的最大数量（见 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-rss-context>`）。

驱动通过发送带 virtnet_rss_ctx_cap 结构的 VIRTNET_RSS_CTX_CTRL_CAP_GET 命令，查询设备的 RSS 上下文能力。

对于 VIRTNET_RSS_CTX_CTRL_CAP_GET 命令，virtnet_rss_ctx_cap 结构对设备只写。

(sec:device-types-network-device-device-operation-control-virtqueue-rss-context-setting-rss-context-parameters)=
##### 设置 RSS 上下文参数

```c
struct virtnet_rss_ctx_add_modify {
    le16 rss_ctx_id;
    u8 reserved[6];
    struct virtio_net_rss_config rss;
};

struct virtnet_rss_ctx_del {
    le16 rss_ctx_id;
};
```

RSS 上下文参数：

- `rss_ctx_id`：具体 RSS 上下文的 ID。
- `rss`：ID 为 `rss_ctx_id` 的特定 RSS 上下文的参数。

`reserved` 为保留字段，设备会忽略该字段。

如果协商了 VIRTIO_NET_F_RSS_CONTEXT 特性，驱动可以发送以下 VIRTNET_RSS_CTX_CTRL 类命令：

1. VIRTNET_RSS_CTX_CTRL_ADD：使用 virtnet_rss_ctx_add_modify 结构，为设备添加一个按 `rss` 配置、ID 为 `rss_ctx_id` 的 RSS 上下文。

2. VIRTNET_RSS_CTX_CTRL_MOD：使用 virtnet_rss_ctx_add_modify 结构，将设备中 ID 为 `rss_ctx_id` 的 RSS 上下文的参数配置为 `rss`。

3. VIRTNET_RSS_CTX_CTRL_DEL：使用 virtnet_rss_ctx_del 结构，删除设备中 ID 为 `rss_ctx_id` 的 RSS 上下文。

对于 VIRTNET_RSS_CTX_CTRL_ADD 和 VIRTNET_RSS_CTX_CTRL_MOD 命令，virtnet_rss_ctx_add_modify 结构对设备只读。对于 VIRTNET_RSS_CTX_CTRL_DEL 命令，virtnet_rss_ctx_del 结构对设备只读。

(devicenormative:device-types-network-device-device-operation-control-virtqueue-rss-context)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：RSS 上下文

如果设备提供 VIRTIO_NET_F_RSS_CONTEXT，则**必须**将 `max_rss_contexts` 设为至少 1。

复位时，设备**必须**清除此前配置的所有 RSS 上下文。

(drivernormative:device-types-network-device-device-operation-control-virtqueue-rss-context)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：RSS 上下文

驱动在发出 VIRTNET_RSS_CTX_CTRL 类命令时，**必须**已协商 VIRTIO_NET_F_RSS_CONTEXT 特性。

驱动**必须**将 `rss_ctx_id` 设为 1 到 `max_rss_contexts` 之间的值（含两端）。

设备成功配置了至少一个 RSS 上下文之后，驱动**不得**再发送 VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET 命令。

(sec:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration)=
#### 卸载状态配置

如果协商了 VIRTIO_NET_F_CTRL_GUEST_OFFLOADS 特性，驱动可以发送用于动态配置卸载状态的控制命令。

(sec:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration-setting-offloads-state)=
##### 设置卸载状态

配置卸载时，使用如下布局结构和定义：

```c
le64 offloads;

#define VIRTIO_NET_F_GUEST_CSUM       1
#define VIRTIO_NET_F_GUEST_TSO4       7
#define VIRTIO_NET_F_GUEST_TSO6       8
#define VIRTIO_NET_F_GUEST_ECN        9
#define VIRTIO_NET_F_GUEST_UFO        10
#define VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO  46
#define VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM 47
#define VIRTIO_NET_F_GUEST_USO4       54
#define VIRTIO_NET_F_GUEST_USO6       55

#define VIRTIO_NET_CTRL_GUEST_OFFLOADS       5
 #define VIRTIO_NET_CTRL_GUEST_OFFLOADS_SET   0
```

VIRTIO_NET_CTRL_GUEST_OFFLOADS 类只有一条命令：VIRTIO_NET_CTRL_GUEST_OFFLOADS_SET 应用新的卸载配置。

作为命令数据传入的 le64 值是一个位掩码：已设置的位表示要启用的卸载，已清除的位表示要禁用的卸载。[^tn-offload-bits]

每种卸载都有对应的设备特性。特性协商完成后，相应的卸载即被启用，以保持向后兼容。

(drivernormative:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration-setting-offloads-state)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设置卸载状态

驱动**不得**启用尚未协商相应特性的卸载。

(sec:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration-setting-offloads-state-legacy-interface-setting-offloads-state)=
##### 传统接口：设置卸载状态

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 `offloads`，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing)=
#### 通知合并

如果协商了 VIRTIO_NET_F_NOTF_COAL 特性，驱动可以发送 VIRTIO_NET_CTRL_NOTF_COAL_TX_SET 和 VIRTIO_NET_CTRL_NOTF_COAL_RX_SET 命令，用于通知合并。

如果协商了 VIRTIO_NET_F_VQ_NOTF_COAL 特性，驱动可以发送 VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET 和 VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET 命令，用于 virtqueue 通知合并。

```c
struct virtio_net_ctrl_coal {
    le32 max_packets;
    le32 max_usecs;
};

struct virtio_net_ctrl_coal_vq {
    le16 vq_index;
    le16 reserved;
    struct virtio_net_ctrl_coal coal;
};

#define VIRTIO_NET_CTRL_NOTF_COAL 6
 #define VIRTIO_NET_CTRL_NOTF_COAL_TX_SET  0
 #define VIRTIO_NET_CTRL_NOTF_COAL_RX_SET 1
 #define VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET 2
 #define VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET 3
```

合并参数：

- `vq_index`：某个已启用的发送或接收 virtqueue 的索引。
- RX 的 `max_usecs`：RX 通知最多可延迟的微秒数。
- TX 的 `max_usecs`：TX 通知最多可延迟的微秒数。
- RX 的 `max_packets`：发出 RX 通知之前最多接收的报文数。
- TX 的 `max_packets`：发出 TX 通知之前最多发送的报文数。

`reserved` 为保留字段，设备会忽略该字段。

合并参数的读写属性：

- 对于 VIRTIO_NET_CTRL_NOTF_COAL_TX_SET 和 VIRTIO_NET_CTRL_NOTF_COAL_RX_SET 命令，virtio_net_ctrl_coal 结构对驱动只写。
- 对于 VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET 命令，virtio_net_ctrl_coal_vq 结构对驱动只写。
- 对于 VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET 命令，`vq_index` 和 `reserved` 对驱动只写，virtio_net_ctrl_coal 结构对驱动只读。

VIRTIO_NET_CTRL_NOTF_COAL 类有以下命令：

1. VIRTIO_NET_CTRL_NOTF_COAL_TX_SET：使用 virtio_net_ctrl_coal 结构，为所有发送 virtqueue 设置 `max_usecs` 和 `max_packets` 参数。

2. VIRTIO_NET_CTRL_NOTF_COAL_RX_SET：使用 virtio_net_ctrl_coal 结构，为所有接收 virtqueue 设置 `max_usecs` 和 `max_packets` 参数。

3. VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET：使用 virtio_net_ctrl_coal_vq 结构，为索引为 `vq_index` 的已启用发送/接收 virtqueue 设置 `max_usecs` 和 `max_packets` 参数。

4. VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET：使用 virtio_net_ctrl_coal_vq 结构，获取索引为 `vq_index` 的已启用发送/接收 virtqueue 的 `max_usecs` 和 `max_packets` 参数。

设备生成通知的频率可能高于或低于 VIRTIO_NET_CTRL_NOTF_COAL 类的设置命令所指定的频率。

设置合并参数时，无论使用哪条命令设置参数，设备都采用为该 virtqueue 最后设置的合并参数。以使用两对 virtqueue 的如下命令序列为例，其中每条命令都为相应 virtqueue 设置 `max_usecs` 和 `max_packets` 参数：

- 命令 1：VIRTIO_NET_CTRL_NOTF_COAL_RX_SET 为索引 0 和索引 2 的 virtqueue 设置合并参数。索引 1 和索引 3 的 virtqueue 保留原有参数。
- 命令 2：`vq_index` = 0 的 VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET 为索引 0 的 virtqueue 设置合并参数。索引 2 的 virtqueue 保留命令 1 设置的参数。
- 命令 3：`vq_index` = 0 的 VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET，设备以命令 2 为 vq_index 0 设置的合并参数作为响应。
- 命令 4：`vq_index` = 1 的 VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET 为索引 1 的 virtqueue 设置合并参数。索引 3 的 virtqueue 保留原有参数。
- 命令 5：VIRTIO_NET_CTRL_NOTF_COAL_TX_SET 为索引 1 和索引 3 的 virtqueue 设置合并参数，覆盖命令 4 所设的值。
- 命令 6：`vq_index` = 1 的 VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET，设备以命令 5 为索引 1 设置的合并参数作为响应。

(sec:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing-operation)=
##### 工作方式

一旦满足通知条件，并且通知未按 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression>` 所述被抑制，设备就发送已用缓冲区通知。

当 `max_usecs` 和 `max_packets` 均非零时，设备在接收/发送一个报文时开始对微秒数和报文数计数。设备对每个接收 virtqueue 和发送 virtqueue 分别计数。在这种情况下，经过 `max_usecs` 微秒或发送/接收了 `max_packets` 个报文时（以先发生者为准），即满足通知条件。之后，设备等待下一个报文，并重新开始对报文数和微秒数计数。

当 `max_usecs` = 0 或 `max_packets` = 0 时，每收到/发出一个报文，通知条件即满足。

(sec:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing-rx-example)=
##### RX 示例

例如：

- `max_usecs` = 10。
- `max_packets` = 15。

那么设备的每个接收 virtqueue 将按如下方式工作：

- 设备对每个 virtqueue 上接收的报文计数，直到累计达到 15 个，或者自收到第一个报文起已经过 10 微秒。
- 如果驱动没有抑制通知，设备将发送已用缓冲区通知；否则，只要通知处于抑制状态，设备就不会发送已用缓冲区通知。

(sec:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing-tx-example)=
##### TX 示例

例如：

- `max_usecs` = 10。
- `max_packets` = 15。

那么设备的每个发送 virtqueue 将按如下方式工作：

- 设备对每个 virtqueue 上发送的报文计数，直到累计达到 15 个，或者自发送第一个报文起已经过 10 微秒。
- 如果驱动没有抑制通知，设备将发送已用缓冲区通知；否则，只要通知处于抑制状态，设备就不会发送已用缓冲区通知。

(sec:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing-notifications-when-coalescing-parameters-change)=
##### 合并参数变化时的通知

设备的合并参数发生变化时，设备需要检查新的通知条件是否已满足，若已满足则发送已用缓冲区通知。

例如，某设备只有一个发送 virtqueue，且 `max_packets` = 15：如果设备发送了 10 个报文，之后收到一条 `max_packets` = 8 的 VIRTIO_NET_CTRL_NOTF_COAL_TX_SET 命令，则通知条件立即被视为已满足；如果驱动没有抑制通知，设备需要立即发送已用缓冲区通知。

(drivernormative:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：通知合并

驱动**必须**将 `vq_index` 设为某个已启用的发送或接收 virtqueue 的索引。

驱动在发出 VIRTIO_NET_CTRL_NOTF_COAL_TX_SET 和 VIRTIO_NET_CTRL_NOTF_COAL_RX_SET 命令时，**必须**已协商 VIRTIO_NET_F_NOTF_COAL 特性。

驱动在发出 VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET 和 VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET 命令时，**必须**已协商 VIRTIO_NET_F_VQ_NOTF_COAL 特性。

如果设备以 VIRTIO_NET_ERR 回应 VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET 命令，驱动**必须**忽略收到的合并参数值。

(devicenormative:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：通知合并

设备**必须**忽略 `reserved`。

如果无法改变参数，设备**应当**以 VIRTIO_NET_ERR 回应 VIRTIO_NET_CTRL_NOTF_COAL_TX_SET 和 VIRTIO_NET_CTRL_NOTF_COAL_RX_SET 命令。

如果无法改变参数，设备**必须**以 VIRTIO_NET_ERR 回应 VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET 命令。

如果指定的 virtqueue 不是已启用的发送或接收 virtqueue，设备**必须**以 VIRTIO_NET_ERR 回应 VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET 和 VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET 命令。

禁用并重新启用某个发送 virtqueue 时，设备**必须**将该 virtqueue 的合并参数设为通过 VIRTIO_NET_CTRL_NOTF_COAL_TX_SET 命令配置的值；若驱动没有设置过任何 TX 合并参数，则设为 0。

禁用并重新启用某个接收 virtqueue 时，设备**必须**将该 virtqueue 的合并参数设为通过 VIRTIO_NET_CTRL_NOTF_COAL_RX_SET 命令配置的值；若驱动没有设置过任何 RX 合并参数，则设为 0。

设备对 VIRTIO_NET_CTRL_NOTF_COAL 类设置命令的响应行为是尽力而为的：设备**可以**以高于或低于指定值的频率生成通知。

如果通知处于抑制状态，即使通知条件已满足，设备也**不应当**向驱动发送已用缓冲区通知。

复位时，设备**必须**将所有合并参数初始化为 0。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics)=
#### 设备统计

如果协商了 VIRTIO_NET_F_DEVICE_STATS 特性，驱动可以使用下面的命令从设备获取设备统计信息。

不同类型的 virtqueue 具有不同的统计信息。receiveq 的统计信息与 transmitq 的不同。

某一类型 virtqueue 的统计信息还会进一步分为多种类型，因为不同类型需要不同的特性。这样便于扩展新的统计信息。

驱动可以在一条命令中获取一个或多个 virtqueue 的统计信息。此外，驱动还可以获取每个 virtqueue 的多种类型的统计信息。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-query-statistic-capabilities)=
##### 查询统计能力

```c
#define VIRTIO_NET_CTRL_STATS         8
#define VIRTIO_NET_CTRL_STATS_QUERY   0
#define VIRTIO_NET_CTRL_STATS_GET     1

struct virtio_net_stats_capabilities {

#define VIRTIO_NET_STATS_TYPE_CVQ       (1 << 32)

#define VIRTIO_NET_STATS_TYPE_RX_BASIC  (1 << 0)
#define VIRTIO_NET_STATS_TYPE_RX_CSUM   (1 << 1)
#define VIRTIO_NET_STATS_TYPE_RX_GSO    (1 << 2)
#define VIRTIO_NET_STATS_TYPE_RX_SPEED  (1 << 3)

#define VIRTIO_NET_STATS_TYPE_TX_BASIC  (1 << 16)
#define VIRTIO_NET_STATS_TYPE_TX_CSUM   (1 << 17)
#define VIRTIO_NET_STATS_TYPE_TX_GSO    (1 << 18)
#define VIRTIO_NET_STATS_TYPE_TX_SPEED  (1 << 19)

    le64 supported_stats_types[1];
}
```

要获取设备统计能力，使用 VIRTIO_NET_CTRL_STATS_QUERY 命令。命令成功完成时，`command-specific-result` 的格式为 `struct virtio_net_stats_capabilities`。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-get-statistics)=
##### 获取统计信息

```c
struct virtio_net_ctrl_queue_stats {
       struct {
           le16 vq_index;
           le16 reserved[3];
           le64 types_bitmap[1];
       } stats[];
};

struct virtio_net_stats_reply_hdr {
#define VIRTIO_NET_STATS_TYPE_REPLY_CVQ       32

#define VIRTIO_NET_STATS_TYPE_REPLY_RX_BASIC  0
#define VIRTIO_NET_STATS_TYPE_REPLY_RX_CSUM   1
#define VIRTIO_NET_STATS_TYPE_REPLY_RX_GSO    2
#define VIRTIO_NET_STATS_TYPE_REPLY_RX_SPEED  3

#define VIRTIO_NET_STATS_TYPE_REPLY_TX_BASIC  16
#define VIRTIO_NET_STATS_TYPE_REPLY_TX_CSUM   17
#define VIRTIO_NET_STATS_TYPE_REPLY_TX_GSO    18
#define VIRTIO_NET_STATS_TYPE_REPLY_TX_SPEED  19
    u8 type;
    u8 reserved;
    le16 vq_index;
    le16 reserved1;
    le16 size;
}
```

要获取设备统计信息，使用 VIRTIO_NET_CTRL_STATS_GET 命令，其 `command-specific-data` 格式为 `struct virtio_net_ctrl_queue_stats`。命令成功完成时，`command-specific-result` 中包含多个统计结果，每个统计结果都以 `struct virtio_net_stats_reply_hdr` 为头部。

`struct virtio_net_ctrl_queue_stats` 的字段：

vq_index
: 要获取其统计信息的 virtqueue 的索引。

types_bitmap
: 要获取的统计类型的位掩码。因此，`struct virtio_net_ctrl_queue_stats` 中的一个 `stats` 项可以为该 virtqueue 指示多个统计回复。

`struct virtio_net_stats_reply_hdr` 的字段：

type
: 该回复统计的类型。

vq_index
: 该回复统计对应的 virtqueue 索引。

size
: 该统计表项的字节数，包含 `struct virtio_net_stats_reply_hdr` 的大小。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-controlq-statistics)=
##### controlq 统计

controlq 统计对应的结构是 `struct virtio_net_stats_cvq`，对应类型为 VIRTIO_NET_STATS_TYPE_CVQ，适用于 controlq。

```c
struct virtio_net_stats_cvq {
    struct virtio_net_stats_reply_hdr hdr;

    le64 command_num;
    le64 ok_num;
};
```

command_num
: 设备收到的命令数，含当前这条命令。

ok_num
: 设备成功完成的命令数，含当前这条命令。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-receiveq-basic-statistics)=
##### 接收队列基本统计

接收队列基本统计对应的结构是 `struct virtio_net_stats_rx_basic`，对应类型为 VIRTIO_NET_STATS_TYPE_RX_BASIC，适用于接收队列。

接收队列基本统计不需要任何特性。只要设备支持 VIRTIO_NET_F_DEVICE_STATS，就有下面的接收队列基本统计。

```c
struct virtio_net_stats_rx_basic {
    struct virtio_net_stats_reply_hdr hdr;

    le64 rx_notifications;

    le64 rx_packets;
    le64 rx_bytes;

    le64 rx_interrupts;

    le64 rx_drops;
    le64 rx_drop_overruns;
};
```

下面这些报文都是在该 virtqueue 上出现过的。

rx_notifications
: 设备在接收队列上收到的驱动通知数量。

rx_packets
: 设备交给驱动的报文数量。

rx_bytes
: 设备交给驱动的报文字节数。

rx_interrupts
: 设备为该接收队列产生的中断次数。

rx_drops
: 设备丢弃的报文数量，包含设备丢弃的所有类型的报文。

rx_drop_overruns
: 因为没有可用描述符而被设备丢弃的报文数量。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-transmitq-basic-statistics)=
##### 发送队列基本统计

发送队列基本统计对应的结构是 `struct virtio_net_stats_tx_basic`，对应类型为 VIRTIO_NET_STATS_TYPE_TX_BASIC，适用于发送队列。

发送队列基本统计不需要任何特性。只要设备支持 VIRTIO_NET_F_DEVICE_STATS，就有下面的发送队列基本统计。

```c
struct virtio_net_stats_tx_basic {
    struct virtio_net_stats_reply_hdr hdr;

    le64 tx_notifications;

    le64 tx_packets;
    le64 tx_bytes;

    le64 tx_interrupts;

    le64 tx_drops;
    le64 tx_drop_malformed;
};
```

下面这些报文都是针对某条具体 virtqueue 的。

tx_notifications
: 设备在发送队列上收到的驱动通知数量。

tx_packets
: 设备发出的报文数量（不是从驱动那里收到的报文数量）。

tx_bytes
: 设备发出的所有报文的字节数（不是从驱动那里收到的字节数）。

tx_interrupts
: 设备为该发送队列产生的中断次数。

tx_drops
: 设备丢弃的报文数量，含设备丢弃的所有类型的报文。

tx_drop_malformed
: 因描述符格式有误（例如缓冲区太短）而被设备丢弃的报文数量。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-receiveq-csum-statistics)=
##### 接收队列 CSUM 统计

接收队列校验和统计对应的结构是 `struct virtio_net_stats_rx_csum`，对应类型为 VIRTIO_NET_STATS_TYPE_RX_CSUM，适用于接收队列。

只有协商了 VIRTIO_NET_F_GUEST_CSUM 之后，才能取得接收队列校验和统计。

```c
struct virtio_net_stats_rx_csum {
    struct virtio_net_stats_reply_hdr hdr;

    le64 rx_csum_valid;
    le64 rx_needs_csum;
    le64 rx_csum_none;
    le64 rx_csum_bad;
};
```

下面这些报文都是在该 virtqueue 上出现过的。

rx_csum_valid
: 带 VIRTIO_NET_HDR_F_DATA_VALID 的报文数量。

rx_needs_csum
: 带 VIRTIO_NET_HDR_F_NEEDS_CSUM 的报文数量。

rx_csum_none
: 不带硬件校验和的报文数量。这里的报文指设备识别不出的非 TCP/UDP 报文。

rx_csum_bad
: 校验和不匹配的报文数量。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-transmitq-csum-statistics)=
##### 发送队列 CSUM 统计

发送队列校验和统计对应的结构是 `struct virtio_net_stats_tx_csum`，对应类型为 VIRTIO_NET_STATS_TYPE_TX_CSUM，适用于发送队列。

只有协商了 VIRTIO_NET_F_CSUM 之后，才能取得发送队列校验和统计。

发送队列校验和统计如下：

```c
struct virtio_net_stats_tx_csum {
    struct virtio_net_stats_reply_hdr hdr;

    le64 tx_csum_none;
    le64 tx_needs_csum;
};
```

下面这些报文都是针对某条具体 virtqueue 的。

tx_csum_none
: 不需要硬件校验和的报文数量。

tx_needs_csum
: 需要设备计算校验和的报文数量。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-receiveq-gso-statistics)=
##### 接收队列 GSO 统计

接收队列 GSO 统计对应的结构是 `struct virtio_net_stats_rx_gso`，对应类型为 VIRTIO_NET_STATS_TYPE_RX_GSO，适用于接收队列。

如果协商了 VIRTIO_NET_F_GUEST_TSO4、VIRTIO_NET_F_GUEST_TSO6 中的一个或多个，就可以取得接收队列 GSO 统计。

GSO 报文指设备交给驱动的、`gso_type` 不是 VIRTIO_NET_HDR_GSO_NONE 的报文。

```c
struct virtio_net_stats_rx_gso {
    struct virtio_net_stats_reply_hdr hdr;

    le64 rx_gso_packets;
    le64 rx_gso_bytes;
    le64 rx_gso_packets_coalesced;
    le64 rx_gso_bytes_coalesced;
};
```

下面这些报文都是在该 virtqueue 上出现过的。

rx_gso_packets
: 设备收到的 GSO 报文数量。

rx_gso_bytes
: 设备收到的 GSO 报文字节数，含 GSO 报文的头部大小。

rx_gso_packets_coalesced
: 设备合并的 GSO 报文数量。

rx_gso_bytes_coalesced
: 设备合并的 GSO 报文字节数，含 GSO 报文的头部大小。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-transmitq-gso-statistics)=
##### 发送队列 GSO 统计

发送队列 GSO 统计对应的结构是 `struct virtio_net_stats_tx_gso`，对应类型为 VIRTIO_NET_STATS_TYPE_TX_GSO，适用于发送队列。

如果协商了 VIRTIO_NET_F_HOST_TSO4、VIRTIO_NET_F_HOST_TSO6、VIRTIO_NET_F_HOST_USO 中的一个或多个选项，就可以取得发送队列 GSO 统计。

GSO 报文指驱动交给设备的、`gso_type` 不是 VIRTIO_NET_HDR_GSO_NONE 的报文。详见 {numref}`{number} <sec:device-types-network-device-device-operation-packet-transmission>`。

```c
struct virtio_net_stats_tx_gso {
    struct virtio_net_stats_reply_hdr hdr;

    le64 tx_gso_packets;
    le64 tx_gso_bytes;
    le64 tx_gso_segments;
    le64 tx_gso_segments_bytes;
    le64 tx_gso_packets_noseg;
    le64 tx_gso_bytes_noseg;
};
```

下面这些报文都是针对某条具体 virtqueue 的。

tx_gso_packets
: 设备发出的 GSO 报文数量。

tx_gso_bytes
: 设备发出的 GSO 报文字节数。

tx_gso_segments
: 由 GSO 报文切分出的分段数量。

tx_gso_segments_bytes
: 由 GSO 报文切分出的分段的字节数。

tx_gso_packets_noseg
: 未做分段的 GSO 报文数量。

tx_gso_bytes_noseg
: 未做分段的 GSO 报文的字节数。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-receiveq-speed-statistics)=
##### 接收队列速率统计

接收队列速率统计对应的结构是 `struct virtio_net_stats_rx_speed`，对应类型为 VIRTIO_NET_STATS_TYPE_RX_SPEED，适用于接收队列。

设备对速率有配额限制。如果协商了 VIRTIO_NET_F_SPEED_DUPLEX，驱动可以通过 `speed` 得知该值。接收报文的比特率超过 `speed` 时，部分报文可能被设备丢弃。

```c
struct virtio_net_stats_rx_speed {
    struct virtio_net_stats_reply_hdr hdr;

    le64 rx_packets_allowance_exceeded;
    le64 rx_bytes_allowance_exceeded;
};
```

下面这些报文都是在该 virtqueue 上出现过的。

rx_packets_allowance_exceeded
: 因接收报文比特率超过 `speed` 而被设备丢弃的报文数量。

rx_bytes_allowance_exceeded
: 因接收报文比特率超过 `speed` 而被设备丢弃的报文字节数。

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-transmitq-speed-statistics)=
##### 发送队列速率统计

发送队列速率统计对应的结构是 `struct virtio_net_stats_tx_speed`，对应类型为 VIRTIO_NET_STATS_TYPE_TX_SPEED，适用于发送队列。

设备对速率有配额限制。如果协商了 VIRTIO_NET_F_SPEED_DUPLEX，驱动可以通过 `speed` 得知该值。发送报文的比特率超过 `speed` 时，部分报文可能被设备丢弃。

```c
struct virtio_net_stats_tx_speed {
    struct virtio_net_stats_reply_hdr hdr;

    le64 tx_packets_allowance_exceeded;
    le64 tx_bytes_allowance_exceeded;
};
```

下面这些报文都是在该 virtqueue 上出现过的。

tx_packets_allowance_exceeded
: 因发送报文比特率超过 `speed` 而被设备丢弃的报文数量。

tx_bytes_allowance_exceeded
: 因发送报文比特率超过 `speed` 而被设备丢弃的报文字节数。

(devicenormative:device-types-network-device-device-operation-control-virtqueue-device-statistics)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备统计

协商了 VIRTIO_NET_F_DEVICE_STATS 特性时，设备**必须**用 `struct virtio_net_stats_capabilities` 回应 VIRTIO_NET_CTRL_STATS_QUERY 命令。`supported_stats_types` 包含设备支持的所有统计类型。

如果 `struct virtio_net_ctrl_queue_stats` 有误（例如下列情况），设备**必须**把 `ack` 置为 VIRTIO_NET_ERR。即使只有一处错误，设备也**必须**让整条命令失败。

- `vq_index` 超出队列范围。
- `types_bitmap` 含未知类型。
- `types_bitmap` 中至少有一位被设为 1，但该位对指定的 virtqueue 无效。
- `types_bitmap` 对应的特性未协商。

设备**必须**把回复实际占用的字节数写入 `hdr` 的 `size`，并且**必须**设置统计头中的 `type` 和 `vq_index`。

驱动分配的 `command-specific-result` 缓冲区可能比 `struct virtio_net_ctrl_queue_stats` 所指定的全部统计更小或更大。设备**必须**只填到有效字节为止。

设备回复的统计计数器溢出时，**必须**回绕到零。

(drivernormative:device-types-network-device-device-operation-control-virtqueue-device-statistics)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设备统计

`types_bitmap` 中包含的类型，**必须**是通过 VIRTIO_NET_CTRL_STATS_QUERY 命令从设备查到的。

`struct virtio_net_ctrl_queue_stats` 中的 `types_bitmap`，**必须**对 `vq_index` 指定的 vq 有效。

驱动分配的 `command-specific-result` 缓冲区，**必须**有足够容量存放 `struct virtio_net_ctrl_queue_stats` 中定义的所有统计回复头。如果该缓冲区已被设备填满、却仍有部分回复缺失，说明某些统计可能超出了驱动记录的容量。这种情况下，驱动应当为 `command-specific-result` 缓冲区分配更多空间。

(sec:device-types-network-device-device-operation-flow-filter)=
### 流过滤器

网络设备可以支持一条或多条流过滤规则。每条流过滤规则的工作方式是：先匹配报文，然后执行某个动作，例如把报文导向指定的接收队列，或者丢弃该报文。匹配的一个例子是匹配特定的源、目的 IP 地址。

一条流过滤规则是一个设备资源对象，由键、处理优先级，以及“把报文导向某条接收队列”或“丢弃报文”的动作组成。

每条规则都用一个分类器。键通过与分类器匹配来与报文比对，分类器定义了报文中的哪些字段参与匹配。一个分类器资源对象由一个或多个字段选择器组成，每个选择器有类型（指明要匹配的头部字段）和掩码。掩码既能匹配整个字段，也能匹配头部中字段的一部分。每条规则资源对象都依赖某个分类器资源对象。

收到报文时，按分类器从报文和键中（以相同方式）取出相关字段，比对取出的内容：完全相同就执行规则的动作，不同则忽略该规则。

多条流过滤规则同属一个组，规则资源对象依赖该组。组内每条规则有规则优先级，每个组也有组优先级。对某个报文，先选出优先级最高的组；组内按优先级从高到低逐条应用规则，直到某条规则匹配并执行动作。如果组内所有规则都被忽略，就选优先级次高的组，依此类推。

设备与驱动通过 {numref}`{number} <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-resource-cap>` 中所述的能力表明流过滤器的资源上限，即流过滤规则、组、分类器资源对象的数量限制。{numref}`{number} <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap>` 中所述的能力表明设备支持哪些选择器。驱动在添加任何资源对象之前，先设置流过滤选择器能力，以表明自己使用哪些选择器。

{numref}`{number} <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-action-cap>` 中所述的能力表明设备支持哪些动作。

驱动用 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects>` 中所述的管理命令来管理流过滤规则、分类器和组资源对象。

(sec:sec-device-types-network-device-device-operation-flow-filter-packet-processing-order)=
#### 报文处理顺序

要注意，流过滤规则是在 MAC/VLAN 过滤之后应用的。流过滤规则优先于分流：只要某条流过滤规则执行了动作，分流配置就不再适用。分流配置只作用于没有任何流过滤规则动作的报文。例如，接收报文可以按下面的顺序处理：

- 应用通过控制 virtqueue 命令 VIRTIO_NET_CTRL_RX、VIRTIO_NET_CTRL_MAC 和
        VIRTIO_NET_CTRL_VLAN 下发的分流配置。

- 应用流过滤规则（如果有）。
- 若没有应用任何过滤规则，则应用通过 VIRTIO_NET_CTRL_MQ_RSS_CONFIG 命令
        下发的分流配置，或按自动接收分流处理。

一些接收报文处理的例子：

- 若报文被流过滤规则丢弃，则对该报文忽略 RSS 分流。
- 若报文被流过滤规则导向某条接收队列，则对该报文忽略 RSS 分流。
- 若报文因 VIRTIO_NET_CTRL_MAC 配置被丢弃，则对该报文既忽略流过滤规则，
        也忽略 RSS 分流。

- 若报文不匹配任何流过滤规则，则用 RSS 分流为该报文选择接收队列（若已启用）。
- 若有 group_A 和 group_B 两个流过滤组，组优先级分别为 4 和 5，则先应用
        优先级最高的 group_B 的规则；若有匹配，就忽略 group_A 的规则；若 group_B
        的规则都不匹配，则应用下一级 group_A 的规则。

(par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities)=
#### 设备与驱动能力

(par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-resource-cap)=
##### VIRTIO_NET_FF_RESOURCE_CAP

VIRTIO_NET_FF_RESOURCE_CAP 能力表明流过滤器的资源上限。`cap_specific_data` 的格式为 `struct virtio_net_ff_cap_data`。

```c
struct virtio_net_ff_cap_data {
        le32 groups_limit;
        le32 classifiers_limit;
        le32 rules_limit;
        le32 rules_per_group_limit;
        u8 last_rule_priority;
        u8 selectors_per_classifier_limit;
        u8 reserved[2];
};
```

`groups_limit` 和 `classifiers_limit` 分别表示驱动可以创建的流过滤组和分类器数量上限。`rules_limit` 表示驱动在所有组中总共可以创建的流过滤规则数量上限。`rules_per_group_limit` 表示驱动为每个流过滤组可以创建的规则数量上限。

`last_rule_priority` 是可以赋给流过滤规则的最高优先级。

`selectors_per_classifier_limit` 是一个分类器可以拥有的选择器数量上限。

`reserved` 为保留字段，置为零。

(par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap)=
##### VIRTIO_NET_FF_SELECTOR_CAP

VIRTIO_NET_FF_SELECTOR_CAP 能力列出支持的选择器，以及每个选择器支持的报文头字段。`cap_specific_data` 的格式为 `struct virtio_net_ff_cap_mask_data`。

(lst:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap-virtio-net-ff-selector)=
```c
struct virtio_net_ff_selector {
        u8 type;
        u8 flags;
        u8 reserved[2];
        u8 length;
        u8 reserved1[3];
        u8 mask[];
};

struct virtio_net_ff_cap_mask_data {
        u8 count;
        u8 reserved[7];
        struct virtio_net_ff_selector selectors[];
};

#define VIRTIO_NET_FF_MASK_F_PARTIAL_MASK (1 << 0)
```

`count` 表示 `selectors` 数组中有效表项的数量。`selectors[]` 是支持的选择器数组。在每个数组元素中，`type` 指明报文头的类型，定义见 {numref}`table:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap-flow-filter-selector-types`；`mask` 指明流过滤规则可以匹配该报文头的哪些字段。

每个 `type` 也在 {numref}`table:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap-flow-filter-selector-types` 中列出。`mask` 是按网络字节序排列的字节数组。例如 `type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV6 时，`mask` 的格式为 {ref}`IPv6 Header Format <intro:ipv6-header-format>`。

如果未启用部分掩码，那么每个字段的所有位要么全为 0（忽略该字段），要么全为 1（匹配该字段）。如果启用了部分掩码，则可以将任意组合的位设为 1，以匹配相应的位。例如选择器 `type` 为 VIRTIO_NET_FF_MASK_TYPE_ETH 时，若 `mask[0-12]` 为零、`mask[13-14]` 全为 0xff（全 1），表示只支持匹配 `Ethernet MAC frame` 的 `EtherType`，不支持匹配 `Destination Address` 和 `Source Address`。[^tn-eth-mask]

`selectors` 数组中的表项按 `type` 排序，每个 `type` 值只出现一次。

`length` 是动态数组 `mask` 的字节长度。`reserved` 和 `reserved1` 为保留字段，置为零。

::::{list-table} 流过滤选择器类型
:name: table:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap-flow-filter-selector-types
:header-rows: 1

* - 类型
  - 名称
  - 说明
* - 0x0
  - \-
  - 保留
* - 0x1
  - VIRTIO_NET_FF_MASK_TYPE_ETH
  - 从目的地址开始的 14 字节帧头，见 {ref}`IEEE 802.3-2022 <intro:ieee-802-3-2022>`
* - 0x2
  - VIRTIO_NET_FF_MASK_TYPE_IPV4
  - {ref}`IPv4: Internet Header Format <intro:internet-header-format>` 的 20 字节
* - 0x3
  - VIRTIO_NET_FF_MASK_TYPE_IPV6
  - {ref}`IPv6 Header Format <intro:ipv6-header-format>` 的 40 字节
* - 0x4
  - VIRTIO_NET_FF_MASK_TYPE_TCP
  - {ref}`TCP Header Format <intro:tcp-header-format>` 的 20 字节
* - 0x5
  - VIRTIO_NET_FF_MASK_TYPE_UDP
  - {ref}`UDP <intro:udp>` 所述的 8 字节 UDP 头
* - 0x6
  - VIRTIO_NET_FF_MASK_TYPE_ESP
  - ESP 头的 8 字节
* - 0x7 - 0xFF
  -
  - 保留供将来使用
::::

VIRTIO_NET_FF_MASK_F_PARTIAL_MASK（位 0）置位时，表示 `type` 指定的选择器的所有字段都支持部分掩码。

对于 `type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV4 的选择器，若不支持部分掩码，就不能单独匹配 `IPv4: Internet Header Format` 中 `Flags` 字段的某一位。在这种情况下，即使支持匹配 `Flags`，也只能匹配整个字段。

对于 `type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV4 的选择器，`mask` 只涵盖到 `Destination Address` 为止的字段，即不含 `Options` 和 `Padding`。

对于 `type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV6 的选择器，当报文中没有 `IPv6 Extension Headers` 时，`mask` 的 `Next Header` 字段对应报文中的 `Next Header`。当报文中含一个或多个 `IPv6 Extension Headers` 时，`mask` 的 `Next Header` 字段对应报文中最后一个 `IPv6 Extension Header` 的 `Next Header`。

对于 `type` 为 VIRTIO_NET_FF_MASK_TYPE_TCP 的选择器，`Control bits` 按独立字段处理匹配，也就是说，匹配单个 `Control bits` 不依赖部分掩码支持。

(par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-action-cap)=
##### VIRTIO_NET_FF_ACTION_CAP

VIRTIO_NET_FF_ACTION_CAP 能力列出规则中支持的动作。`cap_specific_data` 的格式为 `struct virtio_net_ff_cap_actions`。[^tn-actions]

```c
struct virtio_net_ff_actions {
        u8 count;
        u8 reserved[7];
        u8 actions[];
};
```

`actions` 是列出所有可能动作的数组。数组表项从小到大排列，每个支持的值只出现一次。每个表项可以取下列值：

::::{list-table} 流过滤规则动作
:name: table:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-action-cap-flow-filter-rule-actions
:header-rows: 1

* - 动作
  - 名称
  - 说明
* - 0x0
  - \-
  - 保留
* - 0x1
  - VIRTIO_NET_FF_ACTION_DROP
  - 匹配的报文将被设备丢弃
* - 0x2
  - VIRTIO_NET_FF_ACTION_DIRECT_RX_VQ
  - 匹配的报文将被导向某条接收队列
* - 0x3
  - VIRTIO_NET_FF_ACTION_IPSEC
  - 匹配的报文将进行 IPsec 处理
* - 0x4
  - VIRTIO_NET_FF_ACTION_IPSEC_RECIRCULATE
  - 匹配的报文先进行 IPsec 处理，然后再次经过流过滤规则
* - 0x5 - 0xFF
  -
  - 保留供将来使用
::::

(par:device-types-network-device-device-operation-flow-filter-resource-objects)=
#### 资源对象

(par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-group)=
##### VIRTIO_NET_RESOURCE_OBJ_FF_GROUP

一个流过滤组可以包含 0 到 `rules_limit` 条规则，上限由 VIRTIO_NET_FF_RESOURCE_CAP 能力给出。[^tn-rule-limits]对于流过滤组对象，`resource_obj_specific_data` 和 `resource_obj_specific_result` 的格式都是 `struct virtio_net_resource_obj_ff_group`。

```c
struct virtio_net_resource_obj_ff_group {
        le16 group_priority;
};
```

`group_priority` 指定该组的优先级。每个组的优先级各不相同。对每个接收报文，设备尝试按 `group_priority` 从高到低依次应用各组规则，直到某条规则匹配，或所有组都试过为止。

(par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-classifier)=
##### VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER

分类器用来把流过滤键与报文做匹配。分类器定义了要匹配的报文字段，用 VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER 设备资源对象表示。

对于流过滤分类器对象，`resource_obj_specific_data` 和 `resource_obj_specific_result` 的格式都是 `struct virtio_net_resource_obj_ff_classifier`。

```c
struct virtio_net_resource_obj_ff_classifier {
        u8 count;
        u8 reserved[7];
        struct virtio_net_ff_selector selectors[];
};
```

分类器是一个 `selectors` 数组，数组中的选择器数量由 `count` 给出。选择器有类型（指明要匹配的头部字段）和掩码。选择器的细节见 {ref}`相关代码清单 <lst:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap-virtio-net-ff-selector>`。

第一个选择器总是 VIRTIO_NET_FF_MASK_TYPE_ETH。有多个选择器时，第二个可以是 VIRTIO_NET_FF_MASK_TYPE_IPV4 或 VIRTIO_NET_FF_MASK_TYPE_IPV6。如果有第三个选择器，可以设为 VIRTIO_NET_FF_MASK_TYPE_UDP、VIRTIO_NET_FF_MASK_TYPE_TCP 或 VIRTIO_NET_FF_MASK_TYPE_ESP。[^tn-third-selector]例如要匹配以太网上的 IPv6 UDP 报文，就把 `selectors[0].type` 设为 VIRTIO_NET_FF_MASK_TYPE_ETH、`selectors[1].type` 设为 VIRTIO_NET_FF_MASK_TYPE_IPV6、`selectors[2].type` 设为 VIRTIO_NET_FF_MASK_TYPE_UDP；相应地，`selectors[0].mask[0-13]` 用于以太网头字段，`selectors[1].mask[0-39]` 用于 IPv6 头，`selectors[2].mask[0-7]` 用于 UDP 头。

有多个选择器时，第（N+1）个选择器的类型会影响第（N）个选择器的掩码。若 `count` 为 2 或更大，`selectors[0]` 中对应以太网头 `EtherType` 的掩码位要全部设为 1。

若 `count` 大于 2：

- 若 `selector[1].type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV4，则 `selector[1]`
  中对应 `Protocol` 的掩码位要全部设为 1。[^tn-selector]

- 若 `selector[1].type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV6，则 `selector[1]`
  中对应 `Next Header` 的掩码位要全部设为 1。

如果支持部分掩码，且只需匹配报文头某个字段中的部分位，流过滤掩码对象就可以指定一个掩码，其中设为 1 的位数少于该字段的位数。例如，对以太网头中的源 MAC 地址使用部分掩码时，只需匹配 1 位即可判断是否为组播地址，无需匹配全部 48 位。

(par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-rule)=
##### VIRTIO_NET_RESOURCE_OBJ_FF_RULE

每条流过滤规则资源对象由键、优先级和动作组成。对于流过滤规则对象，`resource_obj_specific_data` 和 `resource_obj_specific_result` 的格式都是 `struct virtio_net_resource_obj_ff_rule`。

```c
struct virtio_net_resource_obj_ff_rule {
        le32 group_id;
        le32 classifier_id;
        u8 rule_priority;
        u8 key_length; /* length of key in bytes */
        u8 action;
        u8 reserved;
        le16 vq_index;
        u8 reserved1[2];
        u8 keys[][];
};
```

`group_id` 是该规则所属流过滤组的资源对象 ID。`classifier_id` 是用于把 `key` 与报文做匹配的分类器的资源对象 ID。

`rule_priority` 表示该规则在 `group_id` 所指定组内的优先级。组内规则按优先级从高到低依次应用，直到某条规则匹配并执行动作。同一优先级的规则可以按任意顺序应用。

`reserved` 和 `reserved1` 为保留字段，置为 0。

`keys[][]` 是用于与报文匹配的键数组，匹配用的是 `classifier_id` 指定的分类器。每个表项（键）是一个字节数组，它们紧挨着依次排列。该数组的大小（表项数）与分类器中 `selectors` 的数量完全相同，也就是分类器中的 `count`。

`key_length` 指定 `keys` 的总字节长度。也就是说，它等于 `classifier_id` 所指定分类器中 `selectors` 各选择器 `length` 之和。

例如某个分类器对象的 `selectors[0].type` 为 VIRTIO_NET_FF_MASK_TYPE_ETH、`selectors[1].type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV6，那么 `selectors[0].length` 为 14、`selectors[1].length` 为 40，相应地 `key_length` 为 54。这表示 `key` 数组长 54 字节：第 0 至 13 字节是 14 字节的以太网 MAC 头，紧随其后的第 14 至 53 字节是 40 字节的 IPv6 头。[^tn-keys]

分类器对象中有多个选择器时，第（N）个选择器的键字节要设置成能让第（N+1）个选择器继续匹配。

若 `count` 为 2 或更大，`EtherType` 的键字节要按 {ref}`IEEE 802 Ethertypes <intro:ieee-802-ethertypes>` 分别对应 VIRTIO_NET_FF_MASK_TYPE_IPV4 或 VIRTIO_NET_FF_MASK_TYPE_IPV6 设置。

若 `count` 大于 2，且 `selector[1].type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV4 或 VIRTIO_NET_FF_MASK_TYPE_IPV6，则 `Protocol` 或 `Next Header` 的键字节分别按 {ref}`IANA Protocol Numbers <intro:iana-protocol-numbers>` 定义的 `Protocol Numbers` 设置。

`action` 是用 `classifier_id` 判断报文与 `key` 匹配后要执行的动作。支持的动作见 {numref}`table:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-action-cap-flow-filter-rule-actions`。

`vq_index` 指定一条接收 virtqueue。当 `action` 为 VIRTIO_NET_FF_ACTION_DIRECT_RX_VQ、且报文与 `key` 匹配时，匹配的报文被导向该 virtqueue。

注意，对一个报文最多只执行一个动作。若某条规则被应用并执行了动作，其他规则的动作就不再执行。

(devicenormative:device-types-network-device-device-operation-flow-filter)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：流过滤器

当设备支持流过滤器操作时：

- 设备**必须**在 VIRTIO_ADMIN_CMD_CAP_SUPPORT_QUERY 命令的 `supported_caps` 中
  给出 VIRTIO_NET_FF_RESOURCE_CAP、VIRTIO_NET_FF_SELECTOR_CAP 和
  VIRTIO_NET_FF_ACTION_CAP 能力。[^tn-cap-query]

- 对资源类型 VIRTIO_NET_RESOURCE_OBJ_FF_GROUP、
  VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER 和 VIRTIO_NET_RESOURCE_OBJ_FF_RULE，
  设备**必须**支持管理命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE、
  VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY、
  VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY。

当 VIRTIO_NET_FF_RESOURCE_CAP、VIRTIO_NET_FF_SELECTOR_CAP、VIRTIO_NET_FF_ACTION_CAP 中任何一个被禁用时，对于资源 `type` 为 VIRTIO_NET_RESOURCE_OBJ_FF_GROUP、VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER、VIRTIO_NET_RESOURCE_OBJ_FF_RULE 的 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY 和 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 命令，设备**应当**把 `status` 置为 VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE。[^tn-qualifier]

当资源 `type` 为 VIRTIO_NET_RESOURCE_OBJ_FF_GROUP、且已存在具有所给 `group_priority` 的流过滤组时，设备**应当**把 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令的 `status` 置为 VIRTIO_ADMIN_STATUS_EINVAL。

当资源 `type` 为 VIRTIO_NET_RESOURCE_OBJ_FF_GROUP、且设备中流过滤组对象的数量超过所配置驱动能力 `groups_limit` 与 `rules_per_group_limit` 中较小者时，设备**应当**把 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令的 `status` 置为 VIRTIO_ADMIN_STATUS_ENOSPC。[^tn-group-limits]

当资源 `type` 为 VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER、且设备中流过滤选择器对象的数量超过所配置驱动能力 `classifiers_limit` 时，设备**应当**把 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令的 `status` 置为 VIRTIO_ADMIN_STATUS_ENOSPC。[^tn-classifier-limit]

如果仍有一条或多条流过滤规则依赖某个流过滤组，设备在处理销毁该组的 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 命令时，**应当**将 `status` 设为 VIRTIO_ADMIN_STATUS_EBUSY。

如果仍有一条或多条流过滤规则依赖某个流过滤分类器，设备在处理销毁该分类器的 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 命令时，**应当**将 `status` 设为 VIRTIO_ADMIN_STATUS_EBUSY。

出现下列情况时，设备**应当**让流过滤规则资源对象的 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令失败：

- 对 VIRTIO_NET_FF_ACTION_DIRECT_RX_VQ 动作来说，`vq_index` 不是有效的
  接收 virtqueue 索引；

- `priority` 大于或等于 `last_rule_priority`；[^tn-rule-priority]
- `id` 大于或等于 `rules_limit`，或者大于或等于 `rules_per_group_limit`
  （以较小者为准）；[^tn-group-limits]

- `keys` 的长度与 `classifier_id` 所指 `selectors[].mask` 各掩码字节总长度
  不一致；

- VIRTIO_NET_FF_ACTION_CAP 能力不支持指定的 `action`。

如果流过滤器将报文导向 `vq_index` 指定的接收 virtqueue，而该队列处于复位状态，设备**必须**丢弃这类报文。

将流过滤规则应用于某个报文之后，设备**必须**停止应用其余规则，并停止应用其他任何分流配置。

存在多个流过滤组时，设备**必须**从优先级最高的组开始应用规则。只要该组中有规则被应用，设备**必须**忽略其余各组。如果优先级最高的组中没有任何规则匹配，设备**必须**按优先级依次应用次高组的规则，直到某条规则匹配，或所有组都试过。

在同一组内，设备**必须**按优先级从高到低依次应用规则，直到某条规则匹配当前报文。匹配后，设备**必须**执行该规则指定的动作。一旦执行了某个动作，设备**不得**再对该报文执行其他动作。

组内 `rule_priority` 相同的规则，设备**可以**按任意顺序应用。

设备**必须**按下面的顺序处理接收报文：

- 应用通过控制 virtqueue 命令 VIRTIO_NET_CTRL_RX、VIRTIO_NET_CTRL_MAC 和
        VIRTIO_NET_CTRL_VLAN 下发的分流配置。

- 应用流过滤规则（如果有）。
- 若没有应用任何过滤规则，则应用通过 VIRTIO_NET_CTRL_MQ_RSS_CONFIG 命令下发的
        分流配置，或按自动接收分流处理。

处理接收报文时，只要报文在任一阶段被丢弃，设备**必须**跳过后续处理。

当设备因控制 virtqueue 命令 VIRTIO_NET_CTRL_RX、VIRTIO_NET_CTRL_MAC 或 VIRTIO_NET_CTRL_VLAN 所做的配置而丢弃报文时，设备**必须**对该报文跳过流过滤规则。

设备进行流过滤匹配、而所有组都没有匹配时，接收报文的处理继续进入下一层，即应用通过 VIRTIO_NET_CTRL_MQ_RSS_CONFIG 命令所做的配置。

设备**必须**支持在 `flags` 置为 VIRTIO_NET_FF_MASK_F_PARTIAL_MASK 的情况下，用 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令创建流过滤分类器对象；只要选择器支持部分掩码，即使 `selectors` 中某字段的掩码位都已设为 1，也必须支持这样做。

(drivernormative:device-types-network-device-device-operation-flow-filter)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：流过滤器

驱动**必须**启用 VIRTIO_NET_FF_RESOURCE_CAP、VIRTIO_NET_FF_SELECTOR_CAP 和 VIRTIO_NET_FF_ACTION_CAP 这三项能力，才能使用流过滤器。

如果仍有一条或多条流过滤规则依赖某个流过滤组，驱动**不应当**使用 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 命令销毁该组。驱动**应当**先销毁所有相关规则，再销毁该组。

如果仍有一条或多条流过滤规则依赖某个流过滤分类器，驱动**不应当**使用 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 命令销毁该分类器。驱动**应当**先销毁所有相关规则，再销毁该分类器。

驱动**不应当**在同一个流过滤组内添加多条 `rule_priority` 相同的规则，因为这些规则**可以**匹配同一个报文。如果多条规则可能匹配同一个报文，驱动**应当**为它们分配不同的 `rule_priority`。

对于 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令，创建 `type` 为 VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER 的资源时，驱动**必须**设置：

- `selectors[0].type` 为 VIRTIO_NET_FF_MASK_TYPE_ETH。
- `count` 大于 1 时，`selectors[1].type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV4 或
        VIRTIO_NET_FF_MASK_TYPE_IPV6。

- `count` 大于 2 时，`selectors[2].type` 为 VIRTIO_NET_FF_MASK_TYPE_UDP 或
        VIRTIO_NET_FF_MASK_TYPE_TCP。[^tn-third-selector]

对于 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令，创建 `type` 为 VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER 的资源时，驱动**必须**设置：

- `count` 为 2 或更大时，`selectors[0].mask` 中 `EtherType` 对应的字节全为 1。
- `selector[1].type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV4 或 VIRTIO_NET_FF_MASK_TYPE_IPV6、
        且 `count` 大于 2 时，`selectors[1].mask` 中 `Protocol` 或 `Next Header`
        对应的字节全为 1。[^tn-selector]

对于 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令中 `type` 为 VIRTIO_NET_RESOURCE_OBJ_FF_RULE 的资源，若相应分类器对象的 `count` 为 2 或更大，驱动**必须**按 {ref}`IEEE 802 Ethertypes <intro:ieee-802-ethertypes>`，分别针对 VIRTIO_NET_FF_MASK_TYPE_IPV4 或 VIRTIO_NET_FF_MASK_TYPE_IPV6 设置 `EtherType` 的 `keys` 字节。

对于 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令，创建 `type` 为 VIRTIO_NET_RESOURCE_OBJ_FF_RULE 的资源时，若相应分类器对象的 `count` 大于 2、且 `selector[1].type` 为 VIRTIO_NET_FF_MASK_TYPE_IPV4 或 VIRTIO_NET_FF_MASK_TYPE_IPV6，驱动**必须**按 {ref}`IANA Protocol Numbers <intro:iana-protocol-numbers>` 分别设置 `Protocol` 或 `Next Header` 的 `keys` 字节。

除非启用了 VIRTIO_NET_FF_MASK_F_PARTIAL_MASK，否则驱动在能力和分类器对象中设置选择器掩码时，**应当**将要匹配的字段对应的所有位都设为 1。

(sec:device-types-network-device-device-operation-ipsec-operation)=
### IPsec 操作

协商 VIRTIO_NET_F_IPSEC 特性后，网络设备可以支持 IPsec 操作的处理。除常规报文处理之外，IPsec 协议处理也由网络设备承担，位置在发送之前和接收之后，从而提供内联 IPsec 能力。

IPsec 入方向处理：在接收路径上，设备对报文执行解密、认证、完整性检查，去掉附加头部（隧道模式下包括隧道头）以及 ESP/AH 头（见 {ref}`[IPSEC] <intro:ipsec>`）。处理得到的报文只含明文数据。

IPsec 出方向处理：在发送路径上，设备对报文执行加密、附加 ICV、更新/添加 IP 头、添加 ESP/AH 头及尾部，然后发送。

(par:device-types-network-device-device-operation-ipsec-operation-packet-processing-order)=
#### 报文处理顺序

如果在流过滤处理中匹配到 IPsec 动作规则（VIRTIO_NET_FF_ACTION_IPSEC 或 VIRTIO_NET_FF_ACTION_IPSEC_RECIRCULATE），就对报文应用 IPsec 处理。对于 VIRTIO_NET_FF_ACTION_IPSEC_RECIRCULATE，报文经过 IPsec 处理后只再回流一次，以避免设备中出现无限循环。报文回流时会带着更新后的内容再次经过流过滤处理。

流过滤器的细节见 {numref}`{number} <sec:device-types-network-device-device-operation-flow-filter>`。

注意存在一个小的竞态：某个 SA 对象可能在某接收报文还在处理途中时就被销毁。驱动**应当**妥善处理这种情况。

(par:device-types-network-device-device-operation-ipsec-operation-device-and-driver-capabilities)=
#### 设备与驱动能力

设备与驱动通过 {ref}`VIRTIO_NET_IPSEC_RESOURCE_CAP <par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-resource-cap>` 能力表明 IPsec SA 的资源上限。

{ref}`VIRTIO_NET_IPSEC_SA_CAP <par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap>` 能力表明设备支持哪些 IPsec 协议功能。驱动在添加任何资源对象之前，先设置 IPsec SA 能力，以表明所用的 IPsec 参数。

(par:device-types-network-device-device-operation-ipsec-operation-resource-objects)=
#### 资源对象

驱动用 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects>` 中所述的管理命令来管理 IPsec SA 资源对象。

IPsec SA 资源对象包含报文加解密所需的参数，包括 SPI、隧道头、IPsec 模式、IPsec 选项，以及加密和认证专属的数据。

见 {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>`。

见 {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-inbound-sa>`。

(devicenormative:device-types-network-device-device-operation-ipsec-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：IPsec 操作

当设备支持 IPsec 操作时：

- 设备**必须**在 VIRTIO_ADMIN_CMD_CAP_SUPPORT_QUERY 命令的 `supported_caps` 中
  给出 VIRTIO_NET_IPSEC_RESOURCE_CAP 和 VIRTIO_NET_IPSEC_SA_CAP 这两项能力。[^tn-cap-query]

- 对资源类型 VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA 和
  VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA，设备**必须**支持管理命令
  VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY、
  VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY。

当 VIRTIO_NET_IPSEC_RESOURCE_CAP 和 VIRTIO_NET_IPSEC_SA_CAP 中的任一能力被禁用时，对于资源类型 VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA 和 VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA，设备**必须**对 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY 和 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 命令把 `status` 置为 VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE。[^tn-qualifier]

当资源 `type` 为 VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA 或 VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA、且所给 `id` 对应的对象已存在时，设备**必须**把 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令的 `status` 置为 VIRTIO_ADMIN_STATUS_EEXIT。[^tn-eexist]

对于 VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA 对象，出现下列情况时，设备**必须**让 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令失败：

- `id` 大于或等于 `outb_sa_limit`。
- VIRTIO_NET_IPSEC_SA_CAP 能力不支持所给的 SA 参数（例如模式、选项、加密和认证算法）。

对于 VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA 对象，出现下列情况时，设备**必须**让 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令失败：

- `id` 大于或等于 `inb_sa_limit`。
- VIRTIO_NET_IPSEC_SA_CAP 能力不支持所给的 SA 参数（例如模式、选项、加密和认证算法）。

设备**应当**维护一张表，供后续按所给 `id` 查找对应的 SA 来处理入方向/出方向数据。

对于此前用 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 销毁的资源对象，设备**必须**允许用 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 重新创建，且不需要经历设备复位。

如果已有 `spi` 相同的资源对象，对于 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTB_SA 或 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INB_SA 命令，设备**可以**让 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 失败，并把 `status` 置为 VIRTIO_ADMIN_STATUS_EINVAL。[^tn-sa-names]

设备复位时，设备**必须**销毁所有已创建的资源对象。

(drivernormative:device-types-network-device-device-operation-ipsec-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：IPsec 操作

驱动**必须**使用 VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY 查询能力，以确定设备提供的能力类型。

如果 VIRTIO_NET_IPSEC_RESOURCE_CAP 和 VIRTIO_NET_IPSEC_SA_CAP 出现在 VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY 命令的结果中，驱动**必须**用 VIRTION_ADMIN_CMD_DEVICE_CAP_GET 取得它们，以了解设备能够提供哪些能力。[^tn-cap-get]

驱动**必须**用 VIRTIO_ADMIN_CMD_DEVICE_CAP_SET 设置 VIRTIO_NET_IPSEC_RESOURCE_CAP 和 VIRTIO_NET_IPSEC_SA_CAP，以便向设备表明自己使用哪些能力。[^tn-cap-set]

对于 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令，创建 VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA 资源时，驱动**必须**把 `struct virtio_crypto_resource_obj_ipsec_sa` 中的所有参数都设为相关取值。[^tn-sa-type]而创建 VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA 资源对象时，驱动**必须**设置除 `struct virtio_crypto_ipsec_tunnel_param` 之外的所有参数。

驱动**不应当**添加多个 `spi` 相同的入方向 SA 对象。

在出方向数据路径上，驱动**必须**保证报文发给设备之前不超过 PMTU（PMTU 的详细说明见 {ref}`[IPSEC] <intro:ipsec>`）。

(sec:device-types-network-device-legacy-interface-framing-requirements)=
### 传统接口：分帧要求

使用传统接口时，没有协商 VIRTIO_F_ANY_LAYOUT 的过渡驱动，在发送和接收两个方向上对 `struct virtio_net_hdr` 都**必须**只用一个描述符，网络数据放在随后的描述符中。

此外，使用控制 virtqueue（见 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue>`）时，没有协商 VIRTIO_F_ANY_LAYOUT 的过渡驱动**必须**：

- 对所有命令，用一个 2 字节描述符包含前两个字段 `class` 和 `command`；
- 对除 VIRTIO_NET_CTRL_MAC_TABLE_SET 之外的所有命令，用一个描述符包含
  `command-specific-data`，不加填充。

- 对 VIRTIO_NET_CTRL_MAC_TABLE_SET 命令，正好用两个描述符包含
  `command-specific-data`，不加填充：其中第一个描述符**必须**包含单播地址的
  `virtio_net_ctrl_mac` 表结构（不加填充），第二个描述符**必须**包含组播地址的
  `virtio_net_ctrl_mac` 表结构（不加填充）。

- 对所有命令，用一个 1 字节描述符装 `ack` 字段。

见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing>`。

[^fn1]: 由于实现中存在各种缺陷，该字段不能用作传输层头长度的保证。

[^fn2]: 某些较老的硬件不处理这种情况，因此协议中特意把它单独列了出来。

[^fn3]: 由于没有保证，如果给定的地址太多，设备可以用哈希过滤，
    或者干脆切到全组播或混杂模式。

[^tn-ipsec-header]: **译注**　原文此处将 `struct ipsec_resource_hdr` 中的 `struct` 拼作 `sturct`。

[^tn-speed]: **译注**　`speed` 的类型为 `le32`，此处原文给出的两个数值均超出 32 位无符号整数的范围。上文的配置字段说明将速率上限和未知值分别写作 `0x7fffffff` 和 `0xffffffff`。下文也要求驱动将大于 `0x7fffffff` 的值视为未知。

[^tn-duplex]: **译注**　原文此处的双工状态编码与上文的配置字段说明相反。上文用 `0x01` 表示全双工，`0x00` 表示半双工。

[^tn-geneve-offsets]: **译注**　按示例列出的各层头部长度，内层 IP 头的起始偏移 `inner_nh_offset` 为 14 + 20 + 8 + 8 + 14 = 64。外层 UDP 头的起始偏移 `outer_th_offset` 为 14 + 20 = 34。原文给出的 42 是紧随 UDP 头的 Geneve 头的起始偏移。

[^tn-tunnel-flags]: **译注**　原文在这两条驱动要求中使用了 `VIRTIO_NET_HDR_F_GSO_UDP_TUNNEL_IPV4` 和 `VIRTIO_NET_HDR_F_GSO_UDP_TUNNEL_IPV6`。上文 `gso_type` 的宏定义中没有中间的 `F_`，分别写作 `VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4` 和 `VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6`。

[^tn-flag]: **译注**　原文在发送和接收两处要求中均写作 `flag`，`struct virtio_net_hdr` 中的字段名为 `flags`。

[^tn-most-not]: **译注**　原文在发送侧的设备要求和接收侧的驱动要求中均写作 `MOST NOT`，疑为 `MUST NOT` 的笔误。译文按“不得”理解。

[^tn-header-size]: **译注**　上文对合并接收缓冲区的说明只列出 12 和 20 字节，此处又列出 24 和 32 字节。另据 `struct virtio_net_hdr` 的字段说明，协商 VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO 或 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO 时均有 `outer_th_offset` 和 `inner_nh_offset`，但此处的 24 字节分支只提到了前者。

[^tn-guest-udp]: **译注**　原文写作 `VIRTIO_NET_F_GUEST_UDP`。本节的特性位列表中没有这一名称，与 UDP 分片卸载对应的接收特性为 `VIRTIO_NET_F_GUEST_UFO`（位 10）。

[^tn-mac-features]: **译注**　原文用 `VIRTIO_NET_F_CTRL_RX` 约束整个 `VIRTIO_NET_CTRL_MAC` 类。特性位列表另将“通过控制通道设置 MAC 地址”列为 `VIRTIO_NET_F_CTRL_MAC_ADDR`（位 23）的功能。此处未说明发送 `VIRTIO_NET_CTRL_MAC_ADDR_SET` 是否还需要协商该特性。

[^tn-offload-bits]: **译注**　上方代码中的 46 和 47 是 64 位 `offloads` 掩码中的位号。在第 {numref}`{number} <sec:device-types-network-device-feature-bits>` 节的设备特性位列表中，同名的 `VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO` 和 `VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM` 分别对应位 65 和 66。

[^tn-eth-mask]: **译注**　下文的分类器示例将 14 字节以太网头的掩码范围写作 `mask[0-13]`。按从 0 开始且包含两端的下标计算，目的地址和源地址占第 0 至 11 字节，`EtherType` 占第 12 至 13 字节。原文此处的下标 14 已超出该范围。

[^tn-actions]: **译注**　原文写作 `struct virtio_net_ff_cap_actions`，紧随其后的代码则定义了 `struct virtio_net_ff_actions`。

[^tn-rule-limits]: **译注**　原文此处使用 `rules_limit`。按上文的资源能力定义，`rules_limit` 是所有组的规则总数上限，`rules_per_group_limit` 才是每个组的规则数上限。

[^tn-third-selector]: **译注**　原文在分类器的说明中列出了 UDP、TCP 和 ESP 三种选择。第 {numref}`{number} <drivernormative:device-types-network-device-device-operation-flow-filter>` 节要求驱动在 `count` 大于 2 时将 `selectors[2].type` 设为 UDP 或 TCP，未列出 ESP。

[^tn-selector]: **译注**　原文有几处将 `selectors[1]` 写作 `selector[1]`。分类器结构中的数组名为 `selectors`。

[^tn-keys]: **译注**　原文此处将数组写作 `key`，规则结构中的数组名为 `keys`。

[^tn-cap-query]: **译注**　原文写作 `VIRTIO_ADMIN_CMD_CAP_SUPPORT_QUERY`。第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>` 节中，返回 `supported_caps` 位图的命令为 `VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY`。

[^tn-qualifier]: **译注**　原文在此使用 `status` 字段。第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands>` 节将 `VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE` 列为 `status_qualifier` 的取值。

[^tn-group-limits]: **译注**　原文在创建组的条件中将组数与 `groups_limit` 和 `rules_per_group_limit` 中的较小值比较。这两个字段分别限制组数和每组的规则数。下文创建规则时又将规则 `id` 与总规则数上限和每组规则数上限比较。

[^tn-classifier-limit]: **译注**　原文此处写的是选择器对象的数量。按上文的资源能力定义，`classifiers_limit` 限制的是分类器的数量，一个分类器可以包含多个选择器。

[^tn-rule-priority]: **译注**　原文写作 `priority`，规则结构中的字段名为 `rule_priority`。上文将 `last_rule_priority` 定义为可分配的最高优先级，此处却建议在优先级大于或等于该值时拒绝创建规则。

[^tn-eexist]: **译注**　原文此处写作 `VIRTIO_ADMIN_STATUS_EEXIT`，第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects>` 节在描述同一类型和 ID 的资源对象已存在的情况时使用的是 `VIRTIO_ADMIN_STATUS_EEXIST`。

[^tn-sa-names]: **译注**　原文此处的两个名称以 `VIRTIO_CRYPTO_` 开头，却沿用了网络设备资源类型的 `OUTB_SA` 和 `INB_SA` 后缀。本节的资源类型以 `VIRTIO_NET_` 开头，加密设备中的相应名称则以 `OUTBOUND_SA` 和 `INBOUND_SA` 结尾。

[^tn-cap-get]: **译注**　原文写作 `VIRTION_ADMIN_CMD_DEVICE_CAP_GET`，第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>` 节中的命令名为 `VIRTIO_ADMIN_CMD_DEVICE_CAP_GET`。

[^tn-cap-set]: **译注**　原文写作 `VIRTIO_ADMIN_CMD_DEVICE_CAP_SET`。第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>` 节中，设置驱动能力的命令为 `VIRTIO_ADMIN_CMD_DRIVER_CAP_SET`。

[^tn-sa-type]: **译注**　原文写作 `struct virtio_crypto_resource_obj_ipsec_sa`，第 {numref}`{number} <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>` 节中定义的结构体名为 `struct virtio_crypto_resource_obj_ipsec_sa_256b_key`。
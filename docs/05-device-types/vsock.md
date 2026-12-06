(sec:device-types-socket-device)=
# Socket Device

The virtio socket device is a zero-configuration socket communications device.
It facilitates data transfer between the guest and device without using the
Ethernet or IP protocols.

(sec:device-types-socket-device-device-id)=
## Device ID

  19

(sec:device-types-socket-device-virtqueues)=
## Virtqueues

0
: rx

1
: tx

2
: event

(sec:device-types-socket-device-feature-bits)=
## Feature bits

VIRTIO_VSOCK_F_STREAM (0)
: stream socket type is supported.

VIRTIO_VSOCK_F_SEQPACKET (1)
: seqpacket socket type is supported.

VIRTIO_VSOCK_F_NO_IMPLIED_STREAM (2)
: stream socket type is not implied.

(drivernormative:device-types-socket-device-feature-bits)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Feature bits

The driver SHOULD accept the VIRTIO_VSOCK_F_NO_IMPLIED_STREAM feature if
offered by the device.

If no feature bit has been negotiated, the driver SHOULD act as if
VIRTIO_VSOCK_F_STREAM has been negotiated.

If VIRTIO_VSOCK_F_SEQPACKET has been negotiated, but not
VIRTIO_VSOCK_F_NO_IMPLIED_STREAM, the driver MAY act as if
VIRTIO_VSOCK_F_STREAM has also been negotiated.

(devicenormative:device-types-socket-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Feature bits

The device SHOULD offer the VIRTIO_VSOCK_F_NO_IMPLIED_STREAM feature.

If no feature bit has been negotiated, the device SHOULD act as if
VIRTIO_VSOCK_F_STREAM has been negotiated.

If VIRTIO_VSOCK_F_SEQPACKET has been negotiated, but not
VIRTIO_VSOCK_F_NO_IMPLIED_STREAM, the device MAY act as if
VIRTIO_VSOCK_F_STREAM has also been negotiated.

(sec:device-types-socket-device-device-configuration-layout)=
## Device configuration layout

Socket device configuration uses the following layout structure:

```c
struct virtio_vsock_config {
	le64 guest_cid;
};
```

The `guest_cid` field contains the guest's context ID, which uniquely
identifies the device for its lifetime.  The upper 32 bits of the CID are
reserved and zeroed.

The following CIDs are reserved and cannot be used as the guest's context ID:

::::{list-table}
:header-rows: 1

* - CID
  - Notes
* - 0
  - Reserved
* - 1
  - Reserved
* - 2
  - Well-known CID for the host
* - 0xffffffff
  - Reserved
* - 0xffffffffffffffff
  - Reserved
::::

(sec:device-types-socket-device-device-initialization)=
## Device Initialization

1. The guest's cid is read from `guest_cid`.

2. Buffers are added to the event virtqueue to receive events from the device.

3. Buffers are added to the rx virtqueue to start receiving packets.

(sec:device-types-socket-device-device-operation)=
## Device Operation

Packets transmitted or received contain a header before the payload:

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

The upper 32 bits of src_cid and dst_cid are reserved and zeroed.

Most packets simply transfer data but control packets are also used for
connection and buffer space management.  `op` is one of the following
operation constants:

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

`len` is the size of the payload, in bytes. However, the driver may
provide buffer(s) for the payload that have a total size longer than
`len`, in which case only the first `len` bytes will be used for
the actual data.

(sec:device-types-socket-device-device-operation-virtqueue-flow-control)=
### Virtqueue Flow Control

The tx virtqueue carries packets initiated by applications and replies to
received packets.  The rx virtqueue carries packets initiated by the device and
replies to previously transmitted packets.

If both rx and tx virtqueues are filled by the driver and device at the same
time then it appears that a deadlock is reached.  The driver has no free tx
descriptors to send replies.  The device has no free rx descriptors to send
replies either.  Therefore neither device nor driver can process virtqueues
since that may involve sending new replies.

This is solved using additional resources outside the virtqueue to hold
packets.  With additional resources, it becomes possible to process incoming
packets even when outgoing packets cannot be sent.

Eventually even the additional resources will be exhausted and further
processing is not possible until the other side processes the virtqueue that
it has neglected.  This stop to processing prevents one side from causing
unbounded resource consumption in the other side.

(drivernormative:device-types-socket-device-device-operation-virtqueue-flow-control)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Device Operation: Virtqueue Flow Control

The rx virtqueue MUST be processed even when the tx virtqueue is full so long as there are additional resources available to hold packets outside the tx virtqueue.

(devicenormative:device-types-socket-device-device-operation-virtqueue-flow-control)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Device Operation: Virtqueue Flow Control

The tx virtqueue MUST be processed even when the rx virtqueue is full so long as there are additional resources available to hold packets outside the rx virtqueue.

(sec:device-types-socket-device-device-operation-addressing)=
### Addressing

Flows are identified by a (source, destination) address tuple.  An address
consists of a (cid, port number) tuple. The header fields used for this are
`src_cid`, `src_port`, `dst_cid`, and `dst_port`.

Currently stream and seqpacket sockets are supported. `type` is 1 (VIRTIO_VSOCK_TYPE_STREAM)
for stream socket types, and 2 (VIRTIO_VSOCK_TYPE_SEQPACKET) for seqpacket socket types.

```c
#define VIRTIO_VSOCK_TYPE_STREAM    1
#define VIRTIO_VSOCK_TYPE_SEQPACKET 2
```

Stream sockets provide in-order, guaranteed, connection-oriented delivery
without message boundaries. Seqpacket sockets provide in-order, guaranteed,
connection-oriented delivery with message and record boundaries.

(sec:device-types-socket-device-device-operation-buffer-space-management)=
### Buffer Space Management

`buf_alloc` and `fwd_cnt` are used for buffer space management of
stream sockets. The guest and the device publish how much buffer space is
available per socket. Only payload bytes are counted and header bytes are not
included. This facilitates flow control so data is never dropped.

`buf_alloc` is the total receive buffer space, in bytes, for this socket.
This includes both free and in-use buffers. `fwd_cnt` is the free-running
bytes received counter. The sender calculates the amount of free receive buffer
space as follows:

```c
/* tx_cnt is the sender's free-running bytes transmitted counter */
u32 peer_free = peer_buf_alloc - (tx_cnt - peer_fwd_cnt);
```

If there is insufficient buffer space, the sender waits until virtqueue buffers
are returned and checks `buf_alloc` and `fwd_cnt` again. Sending
the VIRTIO_VSOCK_OP_CREDIT_REQUEST packet queries how much buffer space is
available. The reply to this query is a VIRTIO_VSOCK_OP_CREDIT_UPDATE packet.
It is also valid to send a VIRTIO_VSOCK_OP_CREDIT_UPDATE packet without
previously receiving a VIRTIO_VSOCK_OP_CREDIT_REQUEST packet. This allows
communicating updates any time a change in buffer space occurs.

(drivernormative:device-types-socket-device-device-operation-buffer-space-management)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Device Operation: Buffer Space Management

VIRTIO_VSOCK_OP_RW data packets MUST only be transmitted when the peer has
sufficient free buffer space for the payload.

All packets associated with a stream flow MUST contain valid information in
`buf_alloc` and `fwd_cnt` fields.

(devicenormative:device-types-socket-device-device-operation-buffer-space-management)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Device Operation: Buffer Space Management

VIRTIO_VSOCK_OP_RW data packets MUST only be transmitted when the peer has
sufficient free buffer space for the payload.

All packets associated with a stream flow MUST contain valid information in
`buf_alloc` and `fwd_cnt` fields.

(sec:device-types-socket-device-device-operation-receive-and-transmit)=
### Receive and Transmit

The driver enqueues outgoing packets to the tx virtqueue and incoming packet
receive buffers on the rx virtqueue. Packets are of the following form:

```c
struct virtio_vsock_packet {
    struct virtio_vsock_hdr hdr;
    u8 data[];
};
```

Virtqueue buffers for outgoing packets are read-only. Virtqueue buffers for
incoming packets are write-only.

(drivernormative:device-types-socket-device-device-operation-receive-and-transmit)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Device Operation: Receive and Transmit

The `guest_cid` configuration field MUST be used as the source CID when
sending outgoing packets.

A VIRTIO_VSOCK_OP_RST reply MUST be sent if a packet is received with an
unknown `type` value.

(devicenormative:device-types-socket-device-device-operation-receive-and-transmit)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Device Operation: Receive and Transmit

The `guest_cid` configuration field MUST NOT contain a reserved CID as listed in {numref}`{number} <sec:device-types-socket-device-device-configuration-layout>`.

A VIRTIO_VSOCK_OP_RST reply MUST be sent if a packet is received with an
unknown `type` value.

(sec:device-types-socket-device-device-operation-stream-sockets)=
### Stream Sockets

Connections are established by sending a VIRTIO_VSOCK_OP_REQUEST packet. If a
listening socket exists on the destination a VIRTIO_VSOCK_OP_RESPONSE reply is
sent and the connection is established.  A VIRTIO_VSOCK_OP_RST reply is sent if
a listening socket does not exist on the destination or the destination has
insufficient resources to establish the connection.

When a connected socket receives VIRTIO_VSOCK_OP_SHUTDOWN the header
`flags` field bit VIRTIO_VSOCK_SHUTDOWN_F_RECEIVE (bit 0) set indicates
that the peer will not receive any more data and bit VIRTIO_VSOCK_SHUTDOWN_F_SEND
(bit 1) set indicates that the peer will not send any more data.  These hints are
permanent once sent and successive packets with bits clear do not reset them.

```c
#define VIRTIO_VSOCK_SHUTDOWN_F_RECEIVE 0
#define VIRTIO_VSOCK_SHUTDOWN_F_SEND    1
```

The VIRTIO_VSOCK_OP_RST packet aborts the connection process or forcibly
disconnects a connected socket.

Clean disconnect is achieved by one or more VIRTIO_VSOCK_OP_SHUTDOWN packets
that indicate no more data will be sent and received, followed by a
VIRTIO_VSOCK_OP_RST response from the peer.  If no VIRTIO_VSOCK_OP_RST response
is received within an implementation-specific amount of time, a
VIRTIO_VSOCK_OP_RST packet is sent to forcibly disconnect the socket.

The clean disconnect process ensures that neither peer reuses the (source,
destination) address tuple for a new connection while the other peer is still
processing the old connection.

(sec:device-types-socket-device-device-operation-seqpacket-sockets)=
### Seqpacket Sockets

(sec:device-types-socket-device-device-operation-seqpacket-sockets-boundaries)=
#### Message and record boundaries

Two types of boundaries are supported: message and record boundaries.

A message contains data sent in a single operation. A single message can be
split into multiple RW packets.
To provide message boundaries, last RW packet of each message has
VIRTIO_VSOCK_SEQ_EOM bit (bit 0) set in the `flags` of packet's header.

Record is any number of subsequent messages, where last message is sent with POSIX
MSG_EOR flag set. Record boundary means that receiver gets MSG_EOR flag set
in the corresponding message where sender set it.
To provide record boundaries, last RW packet of each record has VIRTIO_VSOCK_SEQ_EOR
bit (bit 1) set in the `flags` of packet's header.

```c
#define VIRTIO_VSOCK_SEQ_EOM (1 << 0)
#define VIRTIO_VSOCK_SEQ_EOR (1 << 1)
```

(sec:device-types-socket-device-device-operation-device-events)=
### Device Events

Certain events are communicated by the device to the driver using the event
virtqueue.

The event buffer is as follows:

```c
#define VIRTIO_VSOCK_EVENT_TRANSPORT_RESET 0

struct virtio_vsock_event {
        le32 id;
};
```

The VIRTIO_VSOCK_EVENT_TRANSPORT_RESET event indicates that communication has
been interrupted.  This usually occurs if the guest has been physically
migrated.  The driver shuts down established connections and the
`guest_cid` configuration field is fetched again.  Existing listen
sockets remain but their CID is updated to reflect the current
`guest_cid`.

(drivernormative:device-types-socket-device-device-operation-device-events)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Device Operation: Device Events

Event virtqueue buffers SHOULD be replenished quickly so that no events are
missed.

The `guest_cid` configuration field MUST be fetched to determine the
current CID when a VIRTIO_VSOCK_EVENT_TRANSPORT_RESET event is received.

Existing connections MUST be shut down when a
VIRTIO_VSOCK_EVENT_TRANSPORT_RESET event is received.

Listen connections MUST remain operational with the current CID when a
VIRTIO_VSOCK_EVENT_TRANSPORT_RESET event is received.

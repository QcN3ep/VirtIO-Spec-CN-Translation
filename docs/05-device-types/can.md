(sec:device-types-can-device)=
# CAN Device

virtio-can is a virtio based CAN (Controller Area Network) controller.
It is used to give a virtual machine access to a CAN bus. The CAN bus
might either be a physical CAN bus or a virtual CAN bus between virtual
machines or a combination of both.

(sec:device-types-can-device-device-id)=
## Device ID

36

(sec:device-types-can-device-virtqueues)=
## Virtqueues

0
: Txq

1
: Rxq

2
: Controlq

The `Txq` is used to send CAN packets to the CAN bus.

The `Rxq` is used to receive CAN packets from the CAN bus.

The `Controlq` is used to control the state of the CAN controller.

## Feature bits

Device Types / CAN Device / Feature bits

Actual CAN controllers support Extended CAN IDs with 29 bits (CAN 2.0B)
as well as Standard CAN IDs with 11 bits (CAN 2.0A). The support of
CAN 2.0B Extended CAN IDs is considered as mandatory for this
specification.

VIRTIO_CAN_F_CAN_CLASSIC (0)
: The device supports classic CAN frames with a maximum payload size of 8
  bytes.

VIRTIO_CAN_F_CAN_FD (1)
: The device supports CAN FD frames with a maximum payload size of 64
  bytes.

VIRTIO_CAN_F_RTR_FRAMES (2)
: The device supports RTR (remote transmission request) frames. RTR frames
  are only supported with classic CAN.

VIRTIO_CAN_F_LATE_TX_ACK (3)
: The virtio CAN device marks transmission requests from the `Txq`
  as used after the CAN message has been transmitted on the CAN bus. If
  this feature bit has not been negotiated, the device is allowed to mark
  transmission requests already as used when the CAN message has been
  scheduled for transmission but might not yet have been transmitted on
  the CAN bus.

(sec:device-types-can-device-feature-bits-feature-bit-requirements)=
### Feature bit requirements

Some CAN feature bits require other CAN feature bits:

VIRTIO_CAN_F_RTR_FRAMES
: Requires VIRTIO_CAN_F_CAN_CLASSIC.

It is required that at least one of VIRTIO_CAN_F_CAN_CLASSIC and
VIRTIO_CAN_F_CAN_FD is negotiated.

(sec:device-types-can-device-device-configuration-layout)=
## Device configuration layout

Device configuration fields are listed below, they are read-only for a
driver. The `status` always exists. A single read-only bit (for
the driver) is currently defined for `status`:

```c
struct virtio_can_config {
#define VIRTIO_CAN_S_CTRL_BUSOFF (1 << 0)
        le16 status;
};
```

The bit VIRTIO_CAN_S_CTRL_BUSOFF in `status` is used to indicate
the unsolicited CAN controller state change from started to stopped due
to a detected bus off condition.

(drivernormative:device-types-can-device-device-operation-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Initialization

The driver MUST populate the `Rxq` with empty device-writeable
buffers of at least the size of struct virtio_can_rx, see section
{ref}`struct virtio-can-rx <struct-virtio-can-rx>`.

(sec:device-types-can-device-device-operation)=
## Device Operation

A device operation has an outcome which is described by one of the
following values:

```c
#define VIRTIO_CAN_RESULT_OK     0
#define VIRTIO_CAN_RESULT_NOT_OK 1
```

Other values are to be treated like VIRTIO_CAN_RESULT_NOT_OK.

(sec:device-types-can-device-device-operation-controller-mode)=
### Controller Mode

The general format of a request in the `Controlq` is

```c
struct virtio_can_control_out {
#define VIRTIO_CAN_SET_CTRL_MODE_START  0x0201
#define VIRTIO_CAN_SET_CTRL_MODE_STOP   0x0202
        le16 msg_type;
};
```

To participate in bus communication the CAN controller is started by
sending a VIRTIO_CAN_SET_CTRL_MODE_START control message, to stop
participating in bus communication it is stopped by sending a
VIRTIO_CAN_SET_CTRL_MODE_STOP control message. Both requests are
confirmed by the result of the operation.

```c
struct virtio_can_control_in {
        u8 result;
};
```

If the transition succeeded the `result` is VIRTIO_CAN_RESULT_OK
otherwise it is VIRTIO_CAN_RESULT_NOT_OK. If a status update is
necessary, the device updates the configuration `status` before
marking the request used. As the configuration `status` change is
caused by a request from the driver the device is allowed to omit the
configuration change notification here. The device marks the request
used when the CAN controller has finalized the transition to the
requested controller mode.

On transition to the STOPPED state the device cancels all CAN messages
already pending for transmission and marks them as used with
`result` VIRTIO_CAN_RESULT_NOT_OK. In the STOPPED state the
device marks messages received from the
`Txq` as used with `result` VIRTIO_CAN_RESULT_NOT_OK without
transmitting them to the CAN bus.

Initially the CAN controller is in the STOPPED state.

Control queue messages are processed in order.

(devicenormative:device-types-can-device-device-operation-can-message-transmission)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: CAN Message Transmission

The driver transmits messages by placing outgoing CAN messages in the
`Txq` virtqueue.

(struct-virtio-can-tx-out)=

```c
struct virtio_can_tx_out {
#define VIRTIO_CAN_TX 0x0001
        le16 msg_type;
        le16 length; /* 0..8 CC, 0..64 CAN-FD, 0..2048 CAN-XL, 12 bits */
        u8 reserved_classic_dlc; /* If CAN classic length = 8 then DLC can be 8..15 */
        u8 padding;
        le16 reserved_xl_priority; /* May be needed for CAN XL priority */
#define VIRTIO_CAN_FLAGS_FD            0x4000
#define VIRTIO_CAN_FLAGS_EXTENDED      0x8000
#define VIRTIO_CAN_FLAGS_RTR           0x2000
        le32 flags;
        le32 can_id;
        u8 sdu[];
};

struct virtio_can_tx_in {
        u8 result;
};
```

The length of the `sdu` is determined by the `length`.

The type of a CAN message identifier is determined by `flags`. The
3 most significant bits of `can_id` do not bear the information
about the type of the CAN message identifier and are 0.

The device MUST reject any CAN frame type for which support has not been
negotiated with VIRTIO_CAN_RESULT_NOT_OK in `result` and MUST NOT
schedule the message for transmission. A CAN frame with an undefined bit
set in `flags` is treated like a CAN frame for which support has
not been negotiated.

The device MUST reject any CAN frame for which `can_id` or
`sdu` length are out of range or the CAN controller is in an
invalid state with VIRTIO_CAN_RESULT_NOT_OK in `result` and MUST
NOT schedule the message for transmission.

If the parameters are valid the message is scheduled for transmission.

If feature VIRTIO_CAN_F_CAN_LATE_TX_ACK has been negotiated the
transmission request MUST be marked as used with `result` set to
VIRTIO_CAN_OK after the CAN controller acknowledged the successful
transmission on the CAN bus. If this feature bit has not been negotiated
the transmission request MAY already be marked as used with
`result` set to VIRTIO_CAN_OK when the transmission request has
been processed by the virtio CAN device and send down the protocol stack
being scheduled for transmission.

(sec:device-types-can-device-device-operation-can-message-reception)=
### CAN Message Reception

Messages can be received by providing empty incoming buffers to the
virtqueue `Rxq`.

(struct-virtio-can-rx)=

```c
struct virtio_can_rx {
#define VIRTIO_CAN_RX 0x0101
        le16 msg_type;
        le16 length; /* 0..8 CC, 0..64 CAN-FD, 0..2048 CAN-XL, 12 bits */
        u8 reserved_classic_dlc; /* If CAN classic length = 8 then DLC can be 8..15 */
        u8 padding;
        le16 reserved_xl_priority; /* May be needed for CAN XL priority */
        le32 flags;
        le32 can_id;
        u8 sdu[];
};
```

If the feature VIRTIO_CAN_F_CAN_FD has been negotiated the maximal
possible `sdu` length is 64, if the feature has not been
negotiated the maximal possible `sdu` length is 8.

The actual length of the `sdu` is determined by the `length`.

The type of a CAN message identifier is determined by `flags` in
the same way as for transmitted CAN messages, see section
{ref}`struct virtio-can-tx-out <struct-virtio-can-tx-out>`. The 3 most significant bits of `can_id` do not
bear the information about the type of the CAN message identifier and
are 0. The flag bits are exactly the same as for the `flags` of
struct virtio_can_tx_out.

(sec:device-types-can-device-device-operation-busoff-indication)=
### BusOff Indication

There are certain error conditions so that the physical CAN controller
has to stop participating in CAN communication on the bus. If such an
error condition occurs the device informs the driver about the
unsolicited CAN controller state change by setting the
VIRTIO_CAN_S_CTRL_BUSOFF bit in the configuration `status` field.

After bus-off detection the CAN controller is in STOPPED state. The CAN
controller does not participate in bus communication any more so all CAN
messages pending for transmission are put into the used queue with
`result` VIRTIO_CAN_RESULT_NOT_OK.

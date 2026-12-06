(sec:device-types-console-device)=
# Console Device

The virtio console device is a simple device for data input and
output. A device MAY have one or more ports. Each port has a pair
of input and output virtqueues. Moreover, a device has a pair of
control IO virtqueues. The control virtqueues are used to
communicate information between the device and the driver about
ports being opened and closed on either side of the connection,
indication from the device about whether a particular port is a
console port, adding new ports, port hot-plug/unplug, etc., and
indication from the driver about whether a port or a device was
successfully added, port open/close, etc. For data IO, one or
more empty buffers are placed in the receive queue for incoming
data and outgoing characters are placed in the transmit queue.

(sec:device-types-console-device-device-id)=
## Device ID

  3

(sec:device-types-console-device-virtqueues)=
## Virtqueues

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

The port 0 receive and transmit queues always exist: other queues
only exist if VIRTIO_CONSOLE_F_MULTIPORT is set.

(sec:device-types-console-device-feature-bits)=
## Feature bits

VIRTIO_CONSOLE_F_SIZE (0)
: Configuration `cols` and `rows`
      are valid.

VIRTIO_CONSOLE_F_MULTIPORT (1)
: Device has support for multiple
      ports; `max_nr_ports` is valid and control virtqueues will be used.

VIRTIO_CONSOLE_F_EMERG_WRITE (2)
: Device has support for emergency write.
      Configuration field emerg_wr is valid.

(sec:device-types-console-device-device-configuration-layout)=
## Device configuration layout

  The size of the console is supplied
  in the configuration space if the VIRTIO_CONSOLE_F_SIZE feature
  is set. Furthermore, if the VIRTIO_CONSOLE_F_MULTIPORT feature
  is set, the maximum number of ports supported by the device can
  be fetched.

  If VIRTIO_CONSOLE_F_EMERG_WRITE is set then the driver can use emergency write
  to output a single character without initializing virtio queues, or even
  acknowledging the feature.

```c
struct virtio_console_config {
        le16 cols;
        le16 rows;
        le32 max_nr_ports;
        le32 emerg_wr;
};
```

(sec:device-types-console-device-device-configuration-layout-legacy-interface-device-configuration-layout)=
### Legacy Interface: Device configuration layout

When using the legacy interface, transitional devices and drivers
MUST format the fields in struct virtio_console_config
according to the native endian of the guest rather than
(necessarily when not using the legacy interface) little-endian.

(sec:device-types-console-device-device-initialization)=
## Device Initialization

1. If the VIRTIO_CONSOLE_F_EMERG_WRITE feature is offered,
     `emerg_wr` field of the configuration can be written at any time.
     Thus it works for very early boot debugging output as well as
     catastophic OS failures (eg. virtio ring corruption).

2. If the VIRTIO_CONSOLE_F_SIZE feature is negotiated, the driver
     can read the console dimensions from `cols` and `rows`.

3. If the VIRTIO_CONSOLE_F_MULTIPORT feature is negotiated, the
     driver can spawn multiple ports, not all of which are necessarily
     attached to a console. Some could be generic ports. In this
     case, the control virtqueues are enabled and according to
     `max_nr_ports`, the appropriate number
     of virtqueues are created. A control message indicating the
     driver is ready is sent to the device. The device can then send
     control messages for adding new ports to the device. After
     creating and initializing each port, a
     VIRTIO_CONSOLE_PORT_READY control message is sent to the device
     for that port so the device can let the driver know of any additional
     configuration options set for that port.

4. The receiveq for each port is populated with one or more
     receive buffers.

(devicenormative:device-types-console-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Initialization

The device MUST allow a write to `emerg_wr`, even on an
unconfigured device.

The device SHOULD transmit the lower byte written to `emerg_wr` to
an appropriate log or output method.

(sec:device-types-console-device-device-operation)=
## Device Operation

1. For output, a buffer containing the characters is placed in
     the port's transmitq[^fn1].

2. When a buffer is used in the receiveq (signalled by a
     used buffer notification), the contents is the input to the port associated
     with the virtqueue for which the notification was received.

3. If the driver negotiated the VIRTIO_CONSOLE_F_SIZE feature, a
     configuration change notification indicates that the updated size can
     be read from the configuration fields.  This size applies to port 0 only.

4. If the driver negotiated the VIRTIO_CONSOLE_F_MULTIPORT
     feature, active ports are announced by the device using the
     VIRTIO_CONSOLE_PORT_ADD control message. The same message is
     used for port hot-plug as well.

(drivernormative:device-types-console-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Operation

The driver MUST NOT put a device-readable buffer in a receiveq. The driver
MUST NOT put a device-writable buffer in a transmitq.

(sec:device-types-console-device-device-operation-multiport-device-operation)=
### Multiport Device Operation

If the driver negotiated the VIRTIO_CONSOLE_F_MULTIPORT, the two
control queues are used to manipulate the different console ports: the
control receiveq for messages from the device to the driver, and the
control sendq for driver-to-device messages.  The layout of the
control messages is:

```c
struct virtio_console_control {
        le32 id;    /* Port number */
        le16 event; /* The kind of control event */
        le16 value; /* Extra information for the event */
};
```

The values for `event` are:

VIRTIO_CONSOLE_DEVICE_READY (0)
: Sent by the driver at initialization
    to indicate that it is ready to receive control messages.  A value of
    1 indicates success, and 0 indicates failure.  The port number `id` is unused.

VIRTIO_CONSOLE_DEVICE_ADD (1)
: Sent by the device, to create a new
    port.  `value` is unused.

VIRTIO_CONSOLE_DEVICE_REMOVE (2)
: Sent by the device, to remove an
    existing port. `value` is unused.

VIRTIO_CONSOLE_PORT_READY (3)
: Sent by the driver in response
    to the device's VIRTIO_CONSOLE_PORT_ADD message, to indicate that
    the port is ready to be used. A `value` of 1 indicates success, and 0
    indicates failure.

VIRTIO_CONSOLE_CONSOLE_PORT (4)
: Sent by the device to nominate
    a port as a console port.  There MAY be more than one console port.

VIRTIO_CONSOLE_RESIZE (5)
: Sent by the device to indicate
    a console size change.  `value` is unused.  The buffer is followed by the number of columns and rows:

  ```c
  struct virtio_console_resize {
          le16 cols;
          le16 rows;
  };
  ```

VIRTIO_CONSOLE_PORT_OPEN (6)
: This message is sent by both the
    device and the driver.  `value` indicates the state: 0 (port
    closed) or 1 (port open).  This allows for ports to be used directly
    by guest and host processes to communicate in an application-defined
    manner.

VIRTIO_CONSOLE_PORT_NAME (7)
: Sent by the device to give a tag
    to the port.  This control command is immediately
    followed by the UTF-8 name of the port for identification
    within the guest (without a NUL terminator).

(devicenormative:device-types-console-device-device-operation-multiport-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Multiport Device Operation

The device MUST NOT specify a port which exists in a
VIRTIO_CONSOLE_DEVICE_ADD message, nor a port which is equal or
greater than `max_nr_ports`.

The device MUST NOT specify a port in VIRTIO_CONSOLE_DEVICE_REMOVE
which has not been created with a previous VIRTIO_CONSOLE_DEVICE_ADD.

(drivernormative:device-types-console-device-device-operation-multiport-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Multiport Device Operation

The driver MUST send a VIRTIO_CONSOLE_DEVICE_READY message if
VIRTIO_CONSOLE_F_MULTIPORT is negotiated.

Upon receipt of a VIRTIO_CONSOLE_CONSOLE_PORT message, the driver
SHOULD treat the port in a manner suitable for text console access
and MUST respond with a VIRTIO_CONSOLE_PORT_OPEN message, which MUST
have `value` set to 1.

(sec:device-types-console-device-device-operation-legacy-interface-device-operation)=
### Legacy Interface: Device Operation

When using the legacy interface, transitional devices and drivers
MUST format the fields in struct virtio_console_control
according to the native endian of the guest rather than
(necessarily when not using the legacy interface) little-endian.

When using the legacy interface, the driver SHOULD ignore the
used length values for the transmit queues
and the control transmitq.

::::{note}
Historically, some devices put the total descriptor length there,
even though no data was actually written.
::::

(sec:device-types-console-device-legacy-interface-framing-requirements)=
### Legacy Interface: Framing Requirements

When using legacy interfaces, transitional drivers which have not
negotiated VIRTIO_F_ANY_LAYOUT MUST use only a single
descriptor for all buffers in the control receiveq and control transmitq.

[^fn1]: Because this is high importance and low bandwidth, the current
    Linux implementation polls for the buffer to become used, rather than
    waiting for a used buffer notification, simplifying the implementation
    significantly. However, for generic serial ports with the
    O_NONBLOCK flag set, the polling limitation is relaxed and the
    consumed buffers are freed upon the next write or poll call or
    when a port is closed or hot-unplugged.

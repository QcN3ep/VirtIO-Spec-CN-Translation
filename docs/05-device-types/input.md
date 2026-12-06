(sec:device-types-input-device)=
# Input Device

The virtio input device can be used to create virtual human interface
devices such as keyboards, mice and tablets. An instance of the virtio
device represents one such input device. Device behavior mirrors that
of the evdev layer in Linux, making pass-through implementations on top
of evdev easy.

This specification defines how evdev events are transported
over virtio and how the set of supported events is discovered by a driver.
It does not, however, define the semantics of input events as this is
dependent on the particular evdev implementation. For the list of events
used by Linux input devices, see
[include/uapi/linux/input-event-codes.h](https://git.kernel.org/cgit/linux/kernel/git/torvalds/linux.git/tree/include/uapi/linux/input-event-codes.h)
in the Linux source tree.

(sec:device-types-input-device-device-id)=
## Device ID

18

(sec:device-types-input-device-virtqueues)=
## Virtqueues

0
: eventq

1
: statusq

(sec:device-types-input-device-feature-bits)=
## Feature bits

None.

(sec:device-types-input-device-device-configuration-layout)=
## Device configuration layout

Device configuration holds all information the guest needs to handle
the device, most importantly the events which are supported.

```c
enum virtio_input_config_select {
	VIRTIO_INPUT_CFG_UNSET      = 0x00,
	VIRTIO_INPUT_CFG_ID_NAME    = 0x01,
	VIRTIO_INPUT_CFG_ID_SERIAL  = 0x02,
	VIRTIO_INPUT_CFG_ID_DEVIDS  = 0x03,
	VIRTIO_INPUT_CFG_PROP_BITS  = 0x10,
	VIRTIO_INPUT_CFG_EV_BITS    = 0x11,
	VIRTIO_INPUT_CFG_ABS_INFO   = 0x12,
};

struct virtio_input_absinfo {
	le32  min;
	le32  max;
	le32  fuzz;
	le32  flat;
	le32  res;
};

struct virtio_input_devids {
	le16  bustype;
	le16  vendor;
	le16  product;
	le16  version;
};

struct virtio_input_config {
	u8    select;
	u8    subsel;
	u8    size;
	u8    reserved[5];
	union {
		char string[128];
		u8   bitmap[128];
		struct virtio_input_absinfo abs;
		struct virtio_input_devids ids;
	} u;
};
```

To query a specific piece of information the driver sets
`select` and `subsel` accordingly, then checks `size`
to see how much information is available.  `size` can be
zero if no information is available.  Strings do not include a
NUL terminator. Related evdev ioctl names are provided for reference.

VIRTIO_INPUT_CFG_ID_NAME
: `subsel` is zero.
  Returns the name of the device, in `u.string`.

  Similar to EVIOCGNAME ioctl for Linux evdev devices.

VIRTIO_INPUT_CFG_ID_SERIAL
: `subsel` is zero.
  Returns the serial number of the device, in `u.string`.

VIRTIO_INPUT_CFG_ID_DEVIDS
: `subsel` is zero.
  Returns ID information of the device, in `u.ids`.

  Similar to EVIOCGID ioctl for Linux evdev devices.

VIRTIO_INPUT_CFG_PROP_BITS
: `subsel` is zero.
  Returns input properties of the device, in `u.bitmap`.
  Individual bits in the bitmap correspond to INPUT_PROP_*
  constants used by the underlying evdev implementation.

  Similar to EVIOCGPROP ioctl for Linux evdev devices.

VIRTIO_INPUT_CFG_EV_BITS
: `subsel` specifies the event type using EV_*
  constants in the underlying evdev implementation. If
  `size` is non-zero the event type is supported and
  a bitmap of supported event codes is returned in `u.bitmap`.
  Individual bits in the bitmap correspond to
  implementation-defined input event codes, for example keys
  or pointing device axes.

  Similar to EVIOCGBIT ioctl for Linux evdev devices.

VIRTIO_INPUT_CFG_ABS_INFO
: `subsel` specifies the absolute axis using ABS_*
  constants in the underlying evdev implementation.
  Information about the axis will be returned in `u.abs`.

  Similar to EVIOCGABS ioctl for Linux evdev devices.

(sec:device-types-input-device-device-initialization)=
## Device Initialization

1. The device is queried for supported event types and codes.

2. The eventq is populated with receive buffers.

(drivernormative:device-types-input-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Initialization

A driver MUST set both `select` and `subsel` when querying
  device configuration, in any order.

A driver MUST NOT write to configuration fields other than `select`
  and `subsel`.

A driver SHOULD check the `size` field before accessing the
  configuration information.

(devicenormative:device-types-input-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Initialization

A device MUST set the `size` field to zero if it doesn't support a
  given `select` and `subsel` combination.

(sec:device-types-input-device-device-operation)=
## Device Operation

1. Input events such as press and release events for keys and
     buttons, and motion events for pointing devices are sent from
     the device to the driver using the eventq.

2. Status feedback such as keyboard LED updates are sent from the
     driver to the device using the statusq.

3. Both queues use the same virtio_input_event struct.
     `type`, `code` and `value` are filled according to
     the Linux input layer (evdev) interface, except that the fields are
     in little endian byte order whereas the evdev ioctl interface uses
     native endian-ness.

```c
struct virtio_input_event {
	le16 type;
	le16 code;
	le32 value;
};
```

(drivernormative:device-types-input-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Operation

A driver SHOULD keep the eventq populated with buffers. These buffers
  MUST be device-writable and MUST be at least the size of
  struct virtio_input_event.

Buffers placed into the statusq by a driver MUST be at least the size
  of struct virtio_input_event.

A driver SHOULD ignore eventq input events it does not recognize. Note
  that evdev devices generally maintain backward compatibility by sending
  redundant events and relying on the consuming side using only the events
  it understands and ignoring the rest.

(devicenormative:device-types-input-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Operation

A device MAY drop input events if the eventq does not have enough
  available buffers. It SHOULD NOT drop individual input events if
  they are part of a sequence forming one input device update. For
  example, a pointing device update typically consists of several
  input events, one for each axis, and a terminating EV_SYN event.
  A device SHOULD either buffer or drop the entire sequence.

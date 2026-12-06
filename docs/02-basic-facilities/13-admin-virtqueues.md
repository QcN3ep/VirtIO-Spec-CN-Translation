(sec:basic-facilities-of-a-virtio-device-administration-virtqueues)=
# Administration Virtqueues

An administration virtqueue of an owner device is used to submit
group administration commands. An owner device can have more
than one administration virtqueue.

If VIRTIO_F_ADMIN_VQ has been negotiated, an owner device exposes one
or more administration virtqueues. The number and locations of the
administration virtqueues are exposed by the owner device in a transport
specific manner.

The driver enqueues requests to an arbitrary administration
virtqueue, and they are used by the device on that same
virtqueue. It is the responsibility of the driver to ensure
strict request ordering for commands, because they will be
consumed with no order constraints.  For example, if consistency
is required then the driver can wait for the processing of a
first command by the device to be completed before submitting
another command depending on the first one.

Administration virtqueues are used as follows:

- The driver submits the command using the `struct virtio_admin_cmd`
  structure using a buffer consisting of two parts: a device-readable one followed by a
  device-writable one.

- the device-readable part includes fields from `opcode`
  through `command_specific_data`.

- the device-writeable buffer includes fields from `status`
  through `command_specific_result` inclusive.

For each command, this specification describes a distinct
format structure used for `command_specific_data` and
`command_specific_result`, the length of these fields
depends on the command.

However, to ensure forward compatibility

- drivers are allowed to submit buffers that are longer
  than the device expects
  (that is, longer than the length of
  `opcode` through `command_specific_data`).
  This allows the driver to maintain
  a single format structure even if some structure fields are
  unused by the device.

- drivers are allowed to submit buffers that are shorter
  than what the device expects
  (that is, shorter than the length of `status` through
  `command_specific_result`). This allows the device to maintain
  a single format structure even if some structure fields are
  unused by the driver.

The device compares the length of each part (device-readable and
device-writeable) of the buffer as submitted by driver to what it
expects and then silently truncates the structures to either the
length submitted by the driver, or the length described in this
specification, whichever is shorter.  The device silently ignores
any data falling outside the shorter of the two lengths. Any
missing fields are interpreted as set to zero.

Similarly, the driver compares the used buffer length
of the buffer to what it expects and then silently
truncates the structure to the used buffer length.
The driver silently ignores any data falling outside
the used buffer length reported by the device.  Any missing
fields are interpreted as set to zero.

This simplifies driver and device implementations since the
driver/device can simply maintain a single large structure (such
as a C structure) for a command and its result. As new versions
of the specification are designed, new fields can be added to the
tail of a structure, with the driver/device using the full
structure without concern for versioning.

(devicenormative:basic-facilities-of-a-virtio-device-administration-virtqueues)=
```{rst-class} virtio-normative virtio-device-normative
```
## Device Requirements: Group administration commands

The device MUST support device-readable and device-writeable buffers
shorter than described in this specification, by

1. acting as if any data that would be read outside the
   device-readable buffers is set to zero, and

2. discarding data that would be written outside the
   specified device-writeable buffers.

The device MUST support device-readable and device-writeable buffers
longer than described in this specification, by

1. ignoring any data in device-readable buffers outside
   the expected length, and

2. only writing the expected structure to the device-writeable
   buffers, ignoring any extra buffers, and reporting the
   actual length of data written, in bytes,
   as buffer used length.

The device SHOULD initialize the device-writeable buffer
up to the length of the structure described by this specification or
the length of the buffer supplied by the driver (even if the buffer is
all set to zero), whichever is shorter.

The device MUST NOT fail a command solely because the buffers
provided are shorter or longer than described in this
specification.

The device MUST initialize the device-writeable part of
`struct virtio_admin_cmd` that is a multiple of 64 bit in
size.

The device MUST initialize `status` and
`status_qualifier` in `struct virtio_admin_cmd`.

The device MUST process commands on a given administration virtqueue
in the order in which they are queued.

If multiple administration virtqueues have been configured,
device MAY process commands on distinct virtqueues with
no order constraints.

If the device sets `status` to either VIRTIO_ADMIN_STATUS_EAGAIN
or VIRTIO_ADMIN_STATUS_ENOMEM, then the command MUST NOT
have any side effects, making it safe to retry.

(drivernormative:basic-facilities-of-a-virtio-device-administration-virtqueues)=
```{rst-class} virtio-normative virtio-driver-normative
```
## Driver Requirements: Group administration commands

The driver MAY supply device-readable or device-writeable parts
of `struct virtio_admin_cmd` that are longer than described in
this specification.

The driver SHOULD supply device-readable part of
`struct virtio_admin_cmd` that is at least as
large as the structure described by this specification
(even if the structure is all set to zero).

The driver MUST supply both device-readable or device-writeable parts
of `struct virtio_admin_cmd` that are a multiple of 64 bit
in length.

The device MUST supply both device-readable or device-writeable parts
of `struct virtio_admin_cmd` that are larger than zero in
length. However, `command_specific_data` and
`command_specific_result` MAY be zero in length, unless
specified otherwise for the command.

The driver MUST NOT assume that the device will initialize the whole
device-writeable part of `struct virtio_admin_cmd` as described in the specification; instead,
the driver MUST act as if the structure
outside the part of the buffer used by the device
is set to zero.

If multiple administration virtqueues have been configured,
the driver MUST ensure ordering for commands
placed on different administration virtqueues.

The driver SHOULD retry a command that completed with
`status` VIRTIO_ADMIN_STATUS_EAGAIN.

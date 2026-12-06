(sec:basic-facilities-of-a-virtio-device-virtqueues)=
# Virtqueues

The mechanism for bulk data transport on virtio devices is
pretentiously called a virtqueue. Each device can have zero or more
virtqueues[^fn1].

A virtio device can have maximum of 65536 virtqueues. Each virtqueue is
identified by a virtqueue index. A virtqueue index has a value in the
range of 0 to 65535.

Driver makes requests available to device by adding
an available buffer to the queue, i.e., adding a buffer
describing the request to a virtqueue, and optionally triggering
a driver event, i.e., sending an available buffer notification
to the device.

Device executes the requests and - when complete - adds
a used buffer to the queue, i.e., lets the driver
know by marking the buffer as used. Device can then trigger
a device event, i.e., send a used buffer notification to the driver.

Device reports the number of bytes it has written to memory for
each buffer it uses. This is referred to as “used length”.

Device is not generally required to use buffers in
the same order in which they have been made available
by the driver.

Some devices always use descriptors in the same order in which
they have been made available. These devices can offer the
VIRTIO_F_IN_ORDER feature. If negotiated, this knowledge
might allow optimizations or simplify driver and/or device code.

Each virtqueue can consist of up to 3 parts:

- Descriptor Area - used for describing buffers

- Driver Area - extra data supplied by driver to the device

- Device Area - extra data supplied by device to driver

::::{note}
Note that previous versions of this spec used different names for
these parts (following {numref}`{number} <sec:basic-facilities-of-a-virtio-device-split-virtqueues>`):

- Descriptor Table - for the Descriptor Area

- Available Ring - for the Driver Area

- Used Ring - for the Device Area
::::

Two formats are supported: Split Virtqueues (see {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-split-virtqueues>`) and Packed Virtqueues (see {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-packed-virtqueues>`).

Every driver and device supports either the Packed or the Split
Virtqueue format, or both.

(sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset)=
## Virtqueue Reset

When VIRTIO_F_RING_RESET is negotiated, the driver can reset a virtqueue
individually. The way to reset the virtqueue is transport specific.

Virtqueue reset is divided into two parts. The driver first resets a queue and
can afterwards optionally re-enable it.

(sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-reset)=
### Virtqueue Reset

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-reset)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Virtqueue Reset

After a queue has been reset by the driver, the device MUST NOT execute
any requests from that virtqueue, or notify the driver for it.

The device MUST reset any state of a virtqueue to the default state,
including the available state and the used state.

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-reset)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Virtqueue Reset

After the driver tells the device to reset a queue, the driver MUST verify that
the queue has actually been reset.

After the queue has been successfully reset, the driver MAY release any
resource associated with that virtqueue.

(sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-re-enable)=
### Virtqueue Re-enable

This process is the same as the initialization process of a single queue during
the initialization of the entire device.

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-re-enable)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Virtqueue Re-enable

The device MUST observe any queue configuration that may have been
changed by the driver, like the maximum queue size.

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-re-enable)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Virtqueue Re-enable

When re-enabling a queue, the driver MUST configure the queue resources
as during initial virtqueue discovery, but optionally with different
parameters.

[^fn1]: For example, the simplest network device has one virtqueue for
    transmit and one for receive.

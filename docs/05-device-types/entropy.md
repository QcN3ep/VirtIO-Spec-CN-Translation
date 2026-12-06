(sec:device-types-entropy-device)=
# Entropy Device

The virtio entropy device supplies high-quality randomness for
guest use.

(sec:device-types-entropy-device-device-id)=
## Device ID

  4

(sec:device-types-entropy-device-virtqueues)=
## Virtqueues

0
: requestq

(sec:device-types-entropy-device-feature-bits)=
## Feature bits

  None currently defined

(sec:device-types-entropy-device-device-configuration-layout)=
## Device configuration layout

  None currently defined.

(sec:device-types-entropy-device-device-initialization)=
## Device Initialization

1. The virtqueue is initialized

(sec:device-types-entropy-device-device-operation)=
## Device Operation

When the driver requires random bytes, it places the descriptor
of one or more buffers in the queue. It will be completely filled
by random data by the device.

(drivernormative:device-types-entropy-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Operation

The driver MUST NOT place device-readable buffers into the queue.

The driver MUST examine the length written by the device to determine
how many random bytes were received.

(devicenormative:device-types-entropy-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Operation

The device MUST place one or more random bytes into the buffer, but it
MAY use less than the entire buffer length.

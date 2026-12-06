(sec:basic-facilities-of-a-virtio-device-device-reset)=
# Device Reset

The driver may want to initiate a device reset at various times; notably,
it is required to do so during device initialization and device cleanup.

The mechanism used by the driver to initiate the reset is transport specific.

(devicenormative:basic-facilities-of-a-virtio-device-device-reset)=
```{rst-class} virtio-normative virtio-device-normative
```
## Device Requirements: Device Reset

A device MUST reinitialize `device status` to 0 after receiving a reset.

A device MUST NOT send notifications or interact with the queues after
indicating completion of the reset by reinitializing `device status`
to 0, until the driver re-initializes the device.

(drivernormative:basic-facilities-of-a-virtio-device-device-reset)=
```{rst-class} virtio-normative virtio-driver-normative
```
## Driver Requirements: Device Reset

The driver SHOULD consider a driver-initiated reset complete when it
reads `device status` as 0.

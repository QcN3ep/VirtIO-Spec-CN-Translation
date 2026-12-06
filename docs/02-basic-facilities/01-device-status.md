(sec:basic-facilities-of-a-virtio-device-device-status-field)=
# `Device Status` Field

During device initialization by a driver,
the driver follows the sequence of steps specified in
{numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>`.

The `device status` field provides a simple low-level
indication of the completed steps of this sequence.
It's most useful to imagine it hooked up to traffic
lights on the console indicating the status of each device.  The
following bits are defined (listed below in the order in which
they would be typically set):

ACKNOWLEDGE (1)
: Indicates that the guest OS has found the
    device and recognized it as a valid virtio device.

DRIVER (2)
: Indicates that the guest OS knows how to drive the
    device.

  ::::{note}
  There could be a significant (or infinite) delay before setting
      this bit.  For example, under Linux, drivers can be loadable modules.
  ::::

DRIVER_OK (4)
: Indicates that the driver is set up and ready to
    drive the device.

FEATURES_OK (8)
: Indicates that the driver has acknowledged all the
    features it understands, and feature negotiation is complete.

SUSPEND (16)
: When VIRTIO_F_SUSPEND is negotiated, indicates that the
    device has been suspended by the driver.

DEVICE_NEEDS_RESET (64)
: Indicates that the device has experienced
    an error from which it can't recover.

FAILED (128)
: Indicates that something went wrong in the guest,
    and it has given up on the device. This could be an internal
    error, or the driver didn't like the device for some reason, or
    even a fatal error during device operation.

The `device status` field starts out as 0, and is reinitialized to 0 by
the device during reset.

(drivernormative:basic-facilities-of-a-virtio-device-device-status-field)=
```{rst-class} virtio-normative virtio-driver-normative
```
## Driver Requirements: Device Status Field

The driver MUST update `device status`,
setting bits to indicate the completed steps of the driver
initialization sequence specified in
{numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>`.
The driver MUST NOT clear a
`device status` bit.  If the driver sets the FAILED bit,
the driver MUST later reset the device before attempting to re-initialize.

The driver SHOULD NOT rely on completion of operations of a
device if DEVICE_NEEDS_RESET is set.

::::{note}
For example, the driver can't assume requests in flight will be
completed if DEVICE_NEEDS_RESET is set, nor can it assume that
they have not been completed.  A good implementation will try to
recover by issuing a reset.
::::

(devicenormative:basic-facilities-of-a-virtio-device-device-status-field)=
```{rst-class} virtio-normative virtio-device-normative
```
## Device Requirements: Device Status Field

The device MUST NOT consume buffers or send any used buffer
notifications to the driver before DRIVER_OK.

(sec:basic-facilities-of-a-virtio-device-device-status-field-deviceneedsreset)=
The device SHOULD set DEVICE_NEEDS_RESET when it enters an error state
that a reset is needed.  If DRIVER_OK is set, after it sets DEVICE_NEEDS_RESET, the device
MUST send a device configuration change notification to the driver.

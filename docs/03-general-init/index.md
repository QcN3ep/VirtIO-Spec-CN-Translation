(sec:general-initialization-and-device-operation)=
# General Initialization And Device Operation

We start with an overview of device initialization, then expand on the
details of the device and how each step is performed.  This section
is best read along with the bus-specific section which describes
how to communicate with the specific device.

(sec:general-initialization-and-device-operation-device-initialization)=
## Device Initialization

(drivernormative:general-initialization-and-device-operation-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Initialization

The driver MUST follow this sequence to initialize a device:

1. Reset the device.

2. Set the ACKNOWLEDGE status bit: the guest OS has noticed the device.

3. Set the DRIVER status bit: the guest OS knows how to drive the device.

4. (itm:general-initialization-and-device-operation-device-initialization-read-feature-bits)=
   Read device feature bits, and write the subset of feature bits
      understood by the OS and driver to the device.  During this step the
      driver MAY read (but MUST NOT write) the device-specific configuration fields to check that it can support the device before accepting it.

5. (itm:general-initialization-and-device-operation-device-initialization-set-features-ok)=
   Set the FEATURES_OK status bit.  The driver MUST NOT accept
      new feature bits after this step.

6. (itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok)=
   Re-read `device status` to ensure the FEATURES_OK bit is still
      set: otherwise, the device does not support our subset of features
      and the device is unusable.

7. (itm:general-initialization-and-device-operation-device-initialization-device-specific-setup)=
   Perform device-specific setup, including discovery of virtqueues for the
      device, optional per-bus setup, reading and possibly writing the
      device's virtio configuration space, and population of virtqueues.

8. (itm:general-initialization-and-device-operation-device-initialization-set-driver-ok)=
   Set the DRIVER_OK status bit.  At this point the device is
      “live”.

If any of these steps go irrecoverably wrong, the driver SHOULD
set the FAILED status bit to indicate that it has given up on the
device (it can reset the device later to restart if desired).  The
driver MUST NOT continue initialization in that case.

The driver MUST NOT send any buffer available notifications to
the device before setting DRIVER_OK.

(sec:general-initialization-and-device-operation-device-initialization-legacy-interface-device-initialization)=
### Legacy Interface: Device Initialization

Legacy devices did not support the FEATURES_OK status bit, and thus did
not have a graceful way for the device to indicate unsupported feature
combinations.  They also did not provide a clear mechanism to end
feature negotiation, which meant that devices finalized features on
first-use, and no features could be introduced which radically changed
the initial operation of the device.

Legacy driver implementations often used the device before setting the
DRIVER_OK bit, and sometimes even before writing the feature bits
to the device.

The result was the steps {ref}`5 <itm:general-initialization-and-device-operation-device-initialization-set-features-ok>` and
{ref}`6 <itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok>` were omitted, and steps
{ref}`4 <itm:general-initialization-and-device-operation-device-initialization-read-feature-bits>`,
{ref}`7 <itm:general-initialization-and-device-operation-device-initialization-device-specific-setup>` and {ref}`8 <itm:general-initialization-and-device-operation-device-initialization-set-driver-ok>`
were conflated.

Therefore, when using the legacy interface:

- The transitional driver MUST execute the initialization
  sequence as described in {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>`
  but omitting the steps {ref}`5 <itm:general-initialization-and-device-operation-device-initialization-set-features-ok>` and
  {ref}`6 <itm:general-initialization-and-device-operation-device-initialization-re-read-features-ok>`.

- The transitional device MUST support the driver
  writing device configuration fields
  before the step {ref}`4 <itm:general-initialization-and-device-operation-device-initialization-read-feature-bits>`.

- The transitional device MUST support the driver
  using the device before the step {ref}`8 <itm:general-initialization-and-device-operation-device-initialization-set-driver-ok>`.

(sec:general-initialization-and-device-operation-device-operation)=
## Device Operation

When operating the device, each field in the device configuration
space can be changed by either the driver or the device.

Whenever such a configuration change is triggered by the device,
driver is notified. This makes it possible for drivers to
cache device configuration, avoiding expensive configuration
reads unless notified.

(sec:general-initialization-and-device-operation-device-operation-notification-of-device-configuration-changes)=
### Notification of Device Configuration Changes

For devices where the device-specific configuration information can be
changed, a configuration change notification is sent when a
device-specific configuration change occurs.

In addition, this notification is triggered by the device setting
DEVICE_NEEDS_RESET (see {ref}`DEVICENEEDSRESET <sec:basic-facilities-of-a-virtio-device-device-status-field-deviceneedsreset>`).

(sec:general-initialization-and-device-operation-device-cleanup)=
## Device Cleanup

Once the driver has set the DRIVER_OK status bit, all the configured
virtqueue of the device are considered live.  None of the virtqueues
of a device are live once the device has been reset.

(drivernormative:general-initialization-and-device-operation-device-cleanup)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Cleanup

A driver MUST NOT alter virtqueue entries for exposed buffers,
i.e., buffers which have been
made available to the device (and not been used by the device)
of a live virtqueue.

Thus a driver MUST ensure a virtqueue isn't live (by device reset) before removing exposed buffers.

(sec:general-initialization-and-device-operation-device-suspend)=
## Device Suspend

If VIRTIO_F_SUSPEND is negotiated, the driver is eligible to suspend the device by setting the SUSPEND bit in `device status` to 1, and the device sets the DRIVER_OK bit to 0 once it has been suspended.

If the device has been suspended, the driver can resume the device running by setting the DRIVER_OK bit in `device status` to 1, and the device sets the SUSPEND bit to 0 once it resumes running.

(drivernormative:general-initialization-and-device-operation-device-suspend)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Suspend

The driver SHOULD NOT set SUSPEND bit if DRIVER_OK is not set or VIRTIO_F_SUSPEND is not negotiated.

Once the driver sets SUSPEND bit in `device status` to 1:

- The driver MUST verify whether the device has been suspended by re-reading `device status`, examining whether the SUSPEND bit is set to 1 and the DRIVER_OK bit is set to 0.

- The driver MUST NOT make any more buffers available to the device.

- The driver MUST NOT send notifications for any virtqueues.

- The driver MUST NOT make any changes to Device Configuration Space except for `device status` if it is part of the Configuration Space.

When the device has been suspended, once the driver sets DRIVER_OK bit in `device status` to 1,
the driver MUST wait for the SUSPEND bit in `device status` to turn 0 and the DRIVER_OK bit in `device_status` to turn 1
before any normal operations."

(devicenormative:general-initialization-and-device-operation-device-suspend)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Suspend

The device MUST ignore any operations on the SUSPEND bit from the driver if the device has not been completely initialized by the procedures in {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>`

The device SHOULD ignore any write access to its Configuration Space while
suspended, except for `device status` if it is part of the Configuration Space.

A device MUST NOT send any notifications for any virtqueues,
access any virtqueues, or modify any fields in
its Configuration Space while suspended.

If changes occur in the Configuration Space during suspended period,
the device MUST NOT send any configuration change notifications.
Instead, the device MUST send the notification when it resumes running.

If the driver sets the SUSPEND bit in `device status` to 1,
the device MUST either suspend itself or set the DEVICE_NEEDS_RESET bit in `device status` to 1 when it fails to suspend.

If the device has been suspended and the driver resumes the device running by setting the DRIVER_OK bit in `device status` to 1,
the device MUST either resume normal operation or set the DEVICE_NEEDS_RESET bit in `device status` to 1 when it fails to resume.

When the driver sets the SUSPEND bit to 1,
the device SHOULD perform the following actions before presenting the SUSPEND bit as 1 and DRIVER_OK bit as 0 in the `device status`:

- Stop consuming more buffers of any virtqueues.

- Wait until all buffers that are being processed have been used.

- Send used buffer notifications to the driver.

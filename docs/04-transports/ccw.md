(sec:virtio-transport-options-virtio-over-channel-i-o)=
# Virtio Over Channel I/O

S/390 based virtual machines support neither PCI nor MMIO, so a
different transport is needed there.

virtio-ccw uses the standard channel I/O based mechanism used for
the majority of devices on S/390. A virtual channel device with a
special control unit type acts as proxy to the virtio device
(similar to the way virtio-pci uses a PCI device) and
configuration and operation of the virtio device is accomplished
(mostly) via channel commands. This means virtio devices are
discoverable via standard operating system algorithms, and adding
virtio support is mainly a question of supporting a new control
unit type.

As the S/390 is a big endian machine, the data structures transmitted
via channel commands are big-endian: this is made clear by use of
the types be16, be32 and be64.

(sec:virtio-transport-options-virtio-over-channel-i-o-basic-concepts)=
## Basic Concepts

As a proxy device, virtio-ccw uses a channel-attached I/O control
unit with a special control unit type (0x3832) and a control unit
model corresponding to the attached virtio device's subsystem
device ID, accessed via a virtual I/O subchannel and a virtual
channel path of type 0x32. This proxy device is discoverable via
normal channel subsystem device discovery (usually a STORE
SUBCHANNEL loop) and answers to the basic channel commands:

- NO-OPERATION (0x03)

- BASIC SENSE (0x04)

- TRANSFER IN CHANNEL (0x08)

- SENSE ID (0xe4)

For a virtio-ccw proxy device, SENSE ID will return the following
information:

::::{list-table}
:header-rows: 1

* - Bytes
  - Description
  - Contents
* - 0
  - reserved
  - 0xff
* - 1-2
  - control unit type
  - 0x3832
* - 3
  - control unit model
  - \<virtio device id\>
* - 4-5
  - device type
  - zeroes (unset)
* - 6
  - device model
  - zeroes (unset)
* - 7-255
  - extended SenseId data
  - zeroes (unset)
::::

A virtio-ccw proxy device facilitates:

- Discovery and attachment of virtio devices (as described above).

- Initialization of virtqueues and transport-specific facilities (using
        virtio-specific channel commands).

- Notifications (via hypercall and a combination of I/O interrupts
        and indicator bits).

(sec:virtio-transport-options-virtio-over-channel-i-o-basic-concepts-channel-commands-for-virtio)=
### Channel Commands for Virtio

In addition to the basic channel commands, virtio-ccw defines a
set of channel commands related to configuration and operation of
virtio:

```c
#define CCW_CMD_SET_VQ 0x13
#define CCW_CMD_VDEV_RESET 0x33
#define CCW_CMD_SET_IND 0x43
#define CCW_CMD_SET_CONF_IND 0x53
#define CCW_CMD_SET_IND_ADAPTER 0x73
#define CCW_CMD_READ_FEAT 0x12
#define CCW_CMD_WRITE_FEAT 0x11
#define CCW_CMD_READ_CONF 0x22
#define CCW_CMD_WRITE_CONF 0x21
#define CCW_CMD_WRITE_STATUS 0x31
#define CCW_CMD_READ_VQ_CONF 0x32
#define CCW_CMD_SET_VIRTIO_REV 0x83
#define CCW_CMD_READ_STATUS 0x72
```

(sec:virtio-transport-options-virtio-over-channel-i-o-basic-concepts-notifications)=
### Notifications

Available buffer notifications are realized as a hypercall. No additional
setup by the driver is needed. The operation of available buffer
notifications is described in section {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification>`.

Used buffer notifications are realized either as so-called classic or
adapter I/O interrupts depending on a transport level negotiation. The
initialization is described in sections {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-classic-queue-indicators>` and {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators>` respectively.  The
operation of each flavor is described in sections {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-classic-i-o-interrupts>` and
{numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts>` respectively.

Configuration change notifications are done using so-called classic I/O
interrupts. The initialization is described in section {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-configuration-change-indicators>` and
the operation in section {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-classic-i-o-interrupts>`.

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-basic-concepts)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Basic Concepts

The virtio-ccw device acts like a normal channel device, as specified
in {ref}`[S390 PoP] <intro:s390-pop>` and {ref}`[S390 Common I/O] <intro:s390-common-i-o>`. In particular:

- A device MUST post a unit check with command reject for any command
    it does not support.

- If a driver did not suppress length checks for a channel command,
    the device MUST present a subchannel status as detailed in the
    architecture when the actual length did not match the expected length.

- If a driver did suppress length checks for a channel command, the
    device MUST present a check condition if the transmitted data does
    not contain enough data to process the command. If the driver submitted
    a buffer that was too long, the device SHOULD accept the command.

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-basic-concepts)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Basic Concepts

A driver for virtio-ccw devices MUST check for a control unit
type of 0x3832 and MUST ignore the device type and model.

A driver SHOULD attempt to provide the correct length in a channel
command even if it suppresses length checks for that command.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization)=
## Device Initialization

virtio-ccw uses several channel commands to set up a device.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision)=
### Setting the Virtio Revision

CCW_CMD_SET_VIRTIO_REV is issued by the driver to set the revision of
the virtio-ccw transport it intends to drive the device with. It uses the
following communication structure:

```c
struct virtio_rev_info {
        be16 revision;
        be16 length;
        u8 data[];
};
```

`revision` contains the desired revision id, `length` the length of the
data portion and `data` revision-dependent additional desired options.

The following values are supported:

::::{list-table}
:header-rows: 1

* - `revision`
  - `length`
  - `data`
  - remarks
* - 0
  - 0
  - \<empty\>
  - legacy interface; transitional devices only
* - 1
  - 0
  - \<empty\>
  - Virtio 1
* - 2
  - 0
  - \<empty\>
  - CCW_CMD_READ_STATUS support
* - 3-n
  -
  -
  - reserved for later revisions
::::

Note that a change in the virtio standard does not necessarily
correspond to a change in the virtio-ccw revision.

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Setting the Virtio Revision

A device MUST post a unit check with command reject for any `revision`
it does not support. For any invalid combination of `revision`, `length`
and `data`, it MUST post a unit check with command reject as well. A
non-transitional device MUST reject revision id 0.

A device SHOULD answer with command reject to any virtio-ccw specific
channel command that is not contained in the revision selected by the
driver.

A device MUST answer with command reject to any attempt to select a different revision
after a revision has been successfully selected by the driver.

A device MUST treat the revision as unset from the time the associated
subchannel has been enabled until a revision has been successfully set
by the driver. This implies that revisions are not persistent across
disabling and enabling of the associated subchannel.

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Setting the Virtio Revision

A driver SHOULD start with trying to set the highest revision it
supports and continue with lower revisions if it gets a command reject.

A driver MUST NOT issue any other virtio-ccw specific channel commands
prior to setting the revision.

After a revision has been successfully selected by the driver, it
MUST NOT attempt to select a different revision.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision-legacy-interfaces-a-note-on-setting-the-virtio-revision)=
#### Legacy Interfaces: A Note on Setting the Virtio Revision

A legacy device will not support the CCW_CMD_SET_VIRTIO_REV and answer
with a command reject. A non-transitional driver MUST stop trying to
operate this device in that case. A transitional driver MUST operate
the device as if it had been able to set revision 0.

A legacy driver will not issue the CCW_CMD_SET_VIRTIO_REV prior to
issuing other virtio-ccw specific channel commands. A non-transitional
device therefore MUST answer any such attempts with a command reject.
A transitional device MUST assume in this case that the driver is a
legacy driver and continue as if the driver selected revision 0. This
implies that the device MUST reject any command not valid for revision
0, including a subsequent CCW_CMD_SET_VIRTIO_REV.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue)=
### Configuring a Virtqueue

CCW_CMD_READ_VQ_CONF is issued by the driver to obtain information
about a queue. It uses the following structure for communicating:

```c
struct vq_config_block {
        be16 index;
        be16 max_queue_size; /* previously known as max_num */
};
```

The requested number of buffers for queue `index` is returned in
`max_queue_size`.

Afterwards, CCW_CMD_SET_VQ is issued by the driver to inform the
device about the location used for its queue. The transmitted
structure is

```c
struct vq_info_block {
        be64 desc;
        be32 res0;
        be16 index;
        be16 size; /* previously known as num */
        be64 driver;
        be64 device;
};
```

`desc`, `driver` and `device` contain the guest
addresses for the descriptor area,
available area and used area for queue `index`, respectively. The actual
virtqueue size (number of allocated buffers) is transmitted in `size`.

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Configuring a Virtqueue

`res0` is reserved and MUST be ignored by the device.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue-legacy-interface-a-note-on-configuring-a-virtqueue)=
#### Legacy Interface: A Note on Configuring a Virtqueue

For a legacy driver or for a driver that selected revision 0,
CCW_CMD_SET_VQ uses the following communication block:

```c
struct vq_info_block_legacy {
        be64 queue;
        be32 align;
        be16 index;
        be16 size; /* previously known as num */
};
```

`queue` contains the guest address for queue `index`,
`size` the number of buffers
and `align` the alignment. The queue layout follows {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout>`.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information)=
### Communicating Status Information

The driver changes the status of a device via the
CCW_CMD_WRITE_STATUS command, which transmits an 8 bit status
value.

As described in
{numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-feature-bits>`,
a device sometimes fails to set the `device status` field: For example, it
might fail to accept the FEATURES_OK status bit during device initialization.

With revision 2, CCW_CMD_READ_STATUS is defined: It reads an 8 bit status
value from the device and acts as a reverse operation to CCW_CMD_WRITE_STATUS.

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Communicating Status Information

If the device posts a unit check with command reject in response to the
CCW_CMD_WRITE_STATUS command, the driver MUST assume that the device failed
to set the status and the `device status` field retained
its previous value.

If at least revision 2 has been negotiated, the driver SHOULD use the
CCW_CMD_READ_STATUS command to retrieve the `device status` field after
a configuration change has been detected.

If not at least revision 2 has been negotiated, the driver MUST NOT attempt
to issue the CCW_CMD_READ_STATUS command.

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Communicating Status Information

If the device fails to set the `device status` field
to the value written by the driver, the device MUST assure
that the `device status` field is left unchanged and
MUST post a unit check with command reject.

If at least revision 2 has been negotiated, the device MUST return the
current `device status` field if the CCW_CMD_READ_STATUS
command is issued.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-handling-device-features)=
### Handling Device Features

Feature bits are arranged in an array of 32 bit values, making
for a total of 8192 feature bits. Feature bits are in
little-endian byte order.

The CCW commands dealing with features use the following
communication block:

```c
struct virtio_feature_desc {
        le32 features;
        u8 index;
};
```

`features` are the 32 bits of features currently accessed, while
`index` describes which of the feature bit values is to be
accessed. No padding is added at the end of the structure, it is
exactly 5 bytes in length.

The guest obtains the device's device feature set via the
CCW_CMD_READ_FEAT command. The device stores the features at `index`
to `features`.

For communicating its supported features to the device, the driver
uses the CCW_CMD_WRITE_FEAT command, denoting a `features`/`index`
combination.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-device-configuration)=
### Device Configuration

The device's configuration space is located in host memory.

To obtain information from the configuration space, the driver
uses CCW_CMD_READ_CONF, specifying the guest memory for the device
to write to.

For changing configuration information, the driver uses
CCW_CMD_WRITE_CONF, specifying the guest memory for the device to
read from.

In both cases, the complete configuration space is transmitted.  This
allows the driver to compare the new configuration space with the old
version, and keep a generation count internally whenever it changes.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators)=
### Setting Up Indicators

In order to set up the indicator bits for host->guest notification,
the driver uses different channel commands depending on whether it
wishes to use traditional I/O interrupts tied to a subchannel or
adapter I/O interrupts for virtqueue notifications. For any given
device, the two mechanisms are mutually exclusive.

For the configuration change indicators, only a mechanism using
traditional I/O interrupts is provided, regardless of whether
traditional or adapter I/O interrupts are used for virtqueue
notifications.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-classic-queue-indicators)=
#### Setting Up Classic Queue Indicators

Indicators for notification via classic I/O interrupts are contained
in a 64 bit value per virtio-ccw proxy device.

To communicate the location of the indicator bits for host->guest
notification, the driver uses the CCW_CMD_SET_IND command,
pointing to a location containing the guest address of the
indicators in a 64 bit value.

If the driver has already set up two-staged queue indicators via the
CCW_CMD_SET_IND_ADAPTER command, the device MUST post a unit check
with command reject to any subsequent CCW_CMD_SET_IND command.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-configuration-change-indicators)=
#### Setting Up Configuration Change Indicators

Indicators for configuration change host->guest notification are
contained in a 64 bit value per virtio-ccw proxy device.

To communicate the location of the indicator bits used in the
configuration change host->guest notification, the driver issues the
CCW_CMD_SET_CONF_IND command, pointing to a location containing the
guest address of the indicators in a 64 bit value.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators)=
#### Setting Up Two-Stage Queue Indicators

Indicators for notification via adapter I/O interrupts consist of
two stages:

- a summary indicator byte covering the virtqueues for one or more
    virtio-ccw proxy devices

- a set of contiguous indicator bits for the virtqueues for a
    virtio-ccw proxy device

To communicate the location of the summary and queue indicator bits,
the driver uses the CCW_CMD_SET_IND_ADAPTER command with the following
payload:

```c
struct virtio_thinint_area {
        be64 summary_indicator;
        be64 indicator;
        be64 bit_nr;
        u8 isc;
} __attribute__ ((packed));
```

`summary_indicator` contains the guest address of the 8 bit summary
indicator.
`indicator` contains the guest address of an area wherein the indicators
for the devices are contained, starting at `bit_nr`, one bit per
virtqueue of the device. Bit numbers start at the left, i.e. the most
significant bit in the first byte is assigned the bit number 0.
`isc` contains the I/O interruption subclass to be used for the adapter
I/O interrupt. It MAY be different from the isc used by the proxy
virtio-ccw device's subchannel.
No padding is added at the end of the structure, it is exactly 25 bytes
in length.

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Setting Up Two-Stage Queue Indicators

If the driver has already set up classic queue indicators via the
CCW_CMD_SET_IND command, the device MUST post a unit check with
command reject to any subsequent CCW_CMD_SET_IND_ADAPTER command.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-legacy-interfaces-a-note-on-setting-up-indicators)=
#### Legacy Interfaces: A Note on Setting Up Indicators

In some cases, legacy devices will only support classic queue indicators;
in that case, they will reject CCW_CMD_SET_IND_ADAPTER as they don't know that
command. Some legacy devices will support two-stage queue indicators, though,
and a driver will be able to successfully use CCW_CMD_SET_IND_ADAPTER to set
them up.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation)=
## Device Operation

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification)=
### Host->Guest Notification

There are two modes of operation regarding host->guest notification,
classic I/O interrupts and adapter I/O interrupts. The mode to be
used is determined by the driver by using CCW_CMD_SET_IND respectively
CCW_CMD_SET_IND_ADAPTER to set up queue indicators.

For configuration changes, the driver always uses classic I/O
interrupts.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-classic-i-o-interrupts)=
#### Notification via Classic I/O Interrupts

If the driver used the CCW_CMD_SET_IND command to set up queue
indicators, the device will use classic I/O interrupts for
host->guest notification about virtqueue activity.

For notifying the driver of virtqueue buffers, the device sets the
corresponding bit in the guest-provided indicators. If an
interrupt is not already pending for the subchannel, the device
generates an unsolicited I/O interrupt.

If the device wants to notify the driver about configuration
changes, it sets bit 0 in the configuration indicators and
generates an unsolicited I/O interrupt, if needed. This also
applies if adapter I/O interrupts are used for queue notifications.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts)=
#### Notification via Adapter I/O Interrupts

If the driver used the CCW_CMD_SET_IND_ADAPTER command to set up
queue indicators, the device will use adapter I/O interrupts for
host->guest notification about virtqueue activity.

For notifying the driver of virtqueue buffers, the device sets the
bit in the guest-provided indicator area at the corresponding offset.
The guest-provided summary indicator is set to 0x01. An adapter I/O
interrupt for the corresponding interruption subclass is generated.

The recommended way to process an adapter I/O interrupt by the driver
is as follows:

- Process all queue indicator bits associated with the summary indicator.

- Clear the summary indicator, performing a synchronization (memory
  barrier) afterwards.

- Process all queue indicator bits associated with the summary indicator
  again.

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Notification via Adapter I/O Interrupts

The device SHOULD only generate an adapter I/O interrupt if the
summary indicator had not been set prior to notification.

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Notification via Adapter I/O Interrupts

The driver
MUST clear the summary indicator after receiving an adapter I/O
interrupt before it processes the queue indicators.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-legacy-interfaces-a-note-on-host-guest-notification)=
#### Legacy Interfaces: A Note on Host->Guest Notification

As legacy devices and drivers support only classic queue indicators,
host->guest notification will always be done via classic I/O interrupts.

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification)=
### Guest->Host Notification

For notifying the device of virtqueue buffers, the driver
unfortunately can't use a channel command (the asynchronous
characteristics of channel I/O interact badly with the host block
I/O backend). Instead, it uses a diagnose 0x500 call with subcode
3 specifying the queue, as follows:

::::{list-table}
:header-rows: 1

* - GPR
  - Input Value
  - Output Value
* - 1
  - 0x3
  -
* - 2
  - Subchannel ID
  - Host Cookie
* - 3
  - Notification data
  -
* - 4
  - Host Cookie
  -
::::

When VIRTIO_F_NOTIFICATION_DATA has not been negotiated,
the `Notification data` contains the virtqueue index.

When VIRTIO_F_NOTIFICATION_DATA has been negotiated,
the value has the following format:

```{literalinclude} ../code/notifications-be.c
:language: c
```

See {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`
for the definition of the components.

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Guest->Host Notification

The device MUST ignore bits 0-31 (counting from the left) of GPR2.
This aligns passing the subchannel ID with the way it is passed
for the existing I/O instructions.

The device MAY return a 64-bit host cookie in GPR2 to speed up the
notification execution.

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Guest->Host Notification

For each notification, the driver SHOULD use GPR4 to pass the host cookie received in GPR2 from the previous notification.

::::{note}
For example:

```c
info->cookie = do_notify(schid,
                         virtqueue_get_queue_index(vq),
                         info->cookie);
```
::::

(sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices)=
### Resetting Devices

In order to reset a device, a driver sends the
CCW_CMD_VDEV_RESET command. This command does not carry any payload.

The device signals completion of the virtio reset operation through successful
conclusion of the CCW_CMD_VDEV_RESET channel command. In particular, the
command not only triggers the reset operation, but the reset operation is
already completed when the operation concludes successfully.

(devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Resetting Devices

The device MUST finish the virtio reset operation and reinitialize
`device status` to zero before it concludes the CCW_CMD_VDEV_RESET
command successfully.

The device MUST NOT send notifications or interact with the queues after
it signaled successful conclusion of the CCW_CMD_VDEV_RESET command.

(drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Resetting Devices

The driver MAY consider the virtio reset operation to be complete already after
successful conclusion of the CCW_CMD_VDEV_RESET channel command, although it
MAY also choose to verify reset completion by reading `device status` via
CCW_CMD_READ_STATUS and checking whether it is 0 afterwards.

(sec:virtio-transport-options-virtio-over-channel-i-o-features-reserved-for-future-use)=
## Features reserved for future use

Devices and drivers utilizing Virtio over channel I/O
do not support the following features:

- VIRTIO_F_ADMIN_VQ

- VIRTIO_F_RING_RESET

- Shared memory regions including VIRTIO_PMEM_F_SHMEM_REGION

These features are reserved for future use.

(sec:basic-facilities-of-a-virtio-device-device-groups)=
# Device groups

It is occasionally useful to have a device control a group of
other devices (the group may occasionally include the device
itself) within a group. The owner device itself is not a
member of the group (except in the special case of the self group).
Terminology used in such cases:

Device group
: or just group, includes zero or more devices.

Owner device
: or owner, the device controlling the group.

Member device
: a device within a group. The owner device itself is not
  	a member of the group except for the `Self group type`.

Member identifier
: each member has this identifier, unique within the group
  	and used to address it through the owner device.

Group type identifier
: specifies what kind of member devices there are in a
  	group, how the member identifier is interpreted
  	and what kind of control the owner has.
  	A given owner can control multiple groups
  	of different types but only a single group of a given type,
  	thus the type and the owner together identify the group.
  	[^fn1]

::::{note}
Each device only has a single driver, thus for the purposes of
this section, "the driver" is usually unambiguous and refers to
the driver of the owner device.  When there's ambiguity, "owner
driver" refers to the driver of the owner device, while "member
driver" refers to the driver of a member device.
::::

The following group types, and their identifiers, are currently specified:

Self group type (0x0)
: This device group includes the owner device itself and no other devices.
  The group type identifier for this group is 0x0.
  The member identifier for this group has a value of 0x0.

SR-IOV group type (0x1)
: This device group has a PCI Single Root I/O Virtualization
  (SR-IOV) physical function (PF) device as the owner and includes
  all its SR-IOV virtual functions (VFs) as members (see
  {ref}`[PCIe] <intro:pcie>`).

  The PF device itself is not a member of the group.

  The group type identifier for this group is 0x1.

  A member identifier for this group can have a value from 0x1 to
  `NumVFs` as specified in the
  SR-IOV Extended Capability of the owner device
  and equals the SR-IOV VF number of the member device;
  the group only exists when the `VF Enable` bit
  in the SR-IOV Control Register within the
  SR-IOV Extended Capability of the owner device is set
  (see {ref}`[PCIe] <intro:pcie>`).

  Both owner and member devices for this group type use the Virtio
  PCI transport (see {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus>`).

(sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands)=
## Group administration commands

The driver sends group administration commands to the owner device of
a group to control member devices of the group.
This mechanism can
be used, for example, to configure a member device before it is
initialized by its driver.
[^fn2]

All the group administration commands are of the following form:

```c
struct virtio_admin_cmd {
        /* Device-readable part */
        le16 opcode;
        /*
         * 0       - Self
         * 1       - SR-IOV
         * 2-65535 - reserved
         */
        le16 group_type;
        /* unused, reserved for future extensions */
        u8 reserved1[12];
        le64 group_member_id;
        le64 command_specific_data[];

        /* Device-writable part */
        le16 status;
        le16 status_qualifier;
        /* unused, reserved for future extensions */
        u8 reserved2[4];
        u8 command_specific_result[];
};
```

For all commands, `opcode`, `group_type` and if
necessary `group_member_id` and `command_specific_data` are
set by the driver, and the owner device sets `status` and if
needed `status_qualifier` and
`command_specific_result`.

Generally, any unused device-readable fields are set to zero by the driver
and ignored by the device.  Any unused device-writeable fields are set to zero
by the device and ignored by the driver.

`opcode` specifies the command. The valid
values for `opcode` can be found in the following table:

::::{list-table}
:header-rows: 1

* - opcode
  - Name
  - Command Description
* - 0x0000
  - VIRTIO_ADMIN_CMD_LIST_QUERY
  - Provides to driver list of commands supported for this group type
* - 0x0001
  - VIRTIO_ADMIN_CMD_LIST_USE
  - Provides to device list of commands used for this group type
* - 0x0002
  - {ref}`VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-common-cfg-write>`
  - Writes into the legacy common configuration structure
* - 0x0003
  - {ref}`VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-common-cfg-read>`
  - Reads from the legacy common configuration structure
* - 0x0004
  - {ref}`VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-dev-cfg-write>`
  - Writes into the legacy device configuration structure
* - 0x0005
  - {ref}`VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-dev-cfg-read>`
  - Reads into the legacy device configuration structure
* - 0x0006
  - {ref}`VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-notify-info>`
  - Query the notification region information
* - 0x0007
  - {ref}`VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-cap-id-list-query>`
  - Query the supported device capabilities bitmap
* - 0x0008
  - {ref}`VIRTIO_ADMIN_CMD_DEVICE_CAP_GET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-device-cap-get>`
  - Get the device capabilities
* - 0x0009
  - {ref}`VIRTIO_ADMIN_CMD_DRIVER_CAP_SET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-driver-cap-set>`
  - Set the driver capabilities
* - 0x000a
  - {ref}`VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-create>`
  - Create a device resource object
* - 0x000c
  - {ref}`VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-modify>`
  - Modify a device resource object
* - 0x000b
  - {ref}`VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-query>`
  - Query a device resource object
* - 0x000d
  - {ref}`VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-destroy>`
  - Destroy a device resource object
* - 0x000e
  - {ref}`VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-metadata-get>`
  - Get the metadata of the device parts
* - 0x000f
  - {ref}`VIRTIO_ADMIN_CMD_DEV_PARTS_GET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-get>`
  - Get the device parts
* - 0x0010
  - {ref}`VIRTIO_ADMIN_CMD_DEV_PARTS_SET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-set>`
  - Set the device parts
* - 0x0011
  - {ref}`VIRTIO_ADMIN_CMD_DEV_MODE_SET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-mode-set>`
  - Stop or resume the device
* - 0x0013 - 0x7FFF
  - -
  - Commands using `struct virtio_admin_cmd`
* - 0x8000 - 0xFFFF
  - -
  - Reserved for future commands (possibly using a different structure)
::::

The `group_type` specifies the group type identifier.
The `group_member_id` specifies the member identifier within the group.
See section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups>`
for the definition of the group type identifier and group member
identifier.

The `status` describes the command result and possibly
failure reason at an abstract level, this is appropriate for
forwarding to applications. The `status_qualifier` describes
failures at a low virtio specific level, as appropriate for debugging.
The following table describes possible `status` values;
to simplify common implementations, they are intentionally
matching common {ref}`Linux error names and numbers <intro:errno>`:

::::{list-table}
:header-rows: 1

* - Status (decimal)
  - Name
  - Description
* - 00
  - VIRTIO_ADMIN_STATUS_OK
  - successful completion
* - 06
  - VIRTIO_ADMIN_STATUS_ENXIO
  - no such capability or resource
* - 11
  - VIRTIO_ADMIN_STATUS_EAGAIN
  - try again
* - 12
  - VIRTIO_ADMIN_STATUS_ENOMEM
  - insufficient resources
* - 16
  - VIRTIO_ADMIN_STATUS_EBUSY
  - device busy
* - 22
  - VIRTIO_ADMIN_STATUS_EINVAL
  - invalid command
* - 28
  - VIRTIO_ADMIN_STATUS_ENOSPC
  - resources exhausted on device
* - other
  - -
  - group administration command error
::::

When `status` is VIRTIO_ADMIN_STATUS_OK, `status_qualifier`
is reserved and set to zero by the device.

The following table describes possible `status_qualifier` values:

::::{list-table}
:header-rows: 1

* - Status
  - Name
  - Description
* - 0x00
  - VIRTIO_ADMIN_STATUS_Q_OK
  - used with VIRTIO_ADMIN_STATUS_OK
* - 0x01
  - VIRTIO_ADMIN_STATUS_Q_INVALID_COMMAND
  - command error: no additional information
* - 0x02
  - VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE
  - unsupported or invalid `opcode`
* - 0x03
  - VIRTIO_ADMIN_STATUS_Q_INVALID_FIELD
  - unsupported or invalid field within `command_specific_data`
* - 0x04
  - VIRTIO_ADMIN_STATUS_Q_INVALID_GROUP
  - unsupported or invalid `group_type`
* - 0x05
  - VIRTIO_ADMIN_STATUS_Q_INVALID_MEMBER
  - unsupported or invalid `group_member_id`
* - 0x06
  - VIRTIO_ADMIN_STATUS_Q_NORESOURCE
  - out of internal resources: ok to retry
* - 0x07
  - VIRTIO_ADMIN_STATUS_Q_TRYAGAIN
  - command blocks for too long: should retry
* - 0x08-0xFFFF
  - -
  - reserved for future use
::::

Each command uses a different `command_specific_data` and
`command_specific_result` structures and the length of
`command_specific_data` and `command_specific_result`
depends on these structures and is described separately or is
implicit in the structure description.

Before sending any group administration commands to the device, the driver
needs to communicate to the device which commands it is going to
use. Initially (after reset), only two commands are assumed to be used:
VIRTIO_ADMIN_CMD_LIST_QUERY and VIRTIO_ADMIN_CMD_LIST_USE.

Before sending any other commands for any member of a specific group to
the device, the driver queries the supported commands via
VIRTIO_ADMIN_CMD_LIST_QUERY and sends the commands it is
capable of using via VIRTIO_ADMIN_CMD_LIST_USE.

Commands VIRTIO_ADMIN_CMD_LIST_QUERY and
VIRTIO_ADMIN_CMD_LIST_USE
both use the following structure describing the
command opcodes:

```c
struct virtio_admin_cmd_list {
       /* Indicates which of the below fields were returned
       le64 device_admin_cmd_opcodes[];
};
```

This structure is an array of 64 bit values in little-endian byte
order, in which a bit is set if the specific command opcode
is supported. Thus, `device_admin_cmd_opcodes[0]` refers to the
first 64-bit value in this array corresponding to opcodes 0 to
63, `device_admin_cmd_opcodes[1]` is the second 64-bit value
corresponding to opcodes 64 to 127, etc.
For example, the array of size 2 including
the values 0x3 in `device_admin_cmd_opcodes[0]`
and 0x1 in `device_admin_cmd_opcodes[1]` indicates that only
opcodes 0, 1 and 64 are supported.
The length of the array depends on the supported opcodes - it is
large enough to include bits set for all supported opcodes,
that is the length can be calculated by starting with the largest
supported opcode adding one, dividing by 64 and rounding up.
In other words, for
VIRTIO_ADMIN_CMD_LIST_QUERY and VIRTIO_ADMIN_CMD_LIST_USE the
length of `command_specific_result` and
`command_specific_data` respectively will be
`DIV_ROUND_UP(max_cmd, 64) * 8` where DIV_ROUND_UP is integer division
with round up and `max_cmd` is the largest available command opcode.

The array is also allowed to be larger and to additionally
include an arbitrary number of all-zero entries.

Accordingly, bits 0 and 1 corresponding to opcode 0
(VIRTIO_ADMIN_CMD_LIST_QUERY) and 1
(VIRTIO_ADMIN_CMD_LIST_USE) are
always set in `device_admin_cmd_opcodes[0]` returned by VIRTIO_ADMIN_CMD_LIST_QUERY.

For the command VIRTIO_ADMIN_CMD_LIST_QUERY, `opcode` is set to 0x0.
The `group_member_id` is unused. It is set to zero by driver.
This command has no command specific data.
The device, upon success, returns a result in
`command_specific_result` in the format
`struct virtio_admin_cmd_list` describing the
list of group administration commands supported for the group type
specified by `group_type`.

For the command VIRTIO_ADMIN_CMD_LIST_USE, `opcode`
is set to 0x1.
The `group_member_id` is unused. It is set to zero by driver.
The `command_specific_data` is in the format
`struct virtio_admin_cmd_list` describing the
list of group administration commands used by the driver
with the group type specified by `group_type`.

This command has no command specific result.

The driver issues the command VIRTIO_ADMIN_CMD_LIST_QUERY to
query the list of commands valid for this group and before sending
any commands for any member of a group.

The driver then enables use of some of the opcodes by sending to
the device the command VIRTIO_ADMIN_CMD_LIST_USE with a subset
of the list returned by VIRTIO_ADMIN_CMD_LIST_QUERY that is
both understood and used by the driver.

If the device supports the command list used by the driver, the
device completes the command with status VIRTIO_ADMIN_STATUS_OK.
If the device does not support the command list
(for example, if the driver is not capable to use
some required commands), the device
completes the command with status
VIRTIO_ADMIN_STATUS_INVALID_FIELD.

Note: the driver is assumed not to set bits in
device_admin_cmd_opcodes
if it is not familiar with how the command opcode
is used, since the device could have dependencies between
command opcodes.

It is assumed that all members in a group support and are used
with the same list of commands. However, for owner devices
supporting multiple group types, the list of supported commands
might differ between different group types.

(sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface)=
### Legacy Interfaces

In some systems, there is a need to support utilizing a legacy driver with
a device that does not directly support the legacy interface. In such scenarios,
a group owner device can provide the legacy interface functionality for the
group member devices. The driver of the owner device can then access the legacy
interface of a member device on behalf of the legacy member device driver.

For example, with the SR-IOV group type, group members (VFs) can not present
the legacy interface in an I/O BAR in BAR0 as expected by the legacy pci driver.
If the legacy driver is running inside a virtual machine, the hypervisor
executing the virtual machine can present a virtual device with an I/O BAR in
BAR0. The hypervisor intercepts the legacy driver accesses to this I/O BAR and
forwards them to the group owner device (PF) using group administration commands.

The following commands support such a legacy interface functionality:

1. VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE

2. VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ

3. VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE

4. VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ

These commands are currently only defined for the SR-IOV group type and
have, generally, the same effect as member device accesses through a legacy
interface listed in section {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-legacy-interfaces-a-note-on-pci-device-layout>` except
that little-endian format is assumed unconditionally.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-common-cfg-write)=
#### VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE

This command has the same effect as writing into the virtio common configuration
structure through the legacy interface. The `command_specific_data` is in
the format `struct virtio_admin_cmd_legacy_common_cfg_wr_data` describing
the access to be performed.

```c
struct virtio_admin_cmd_legacy_common_cfg_wr_data {
        u8 offset; /* Starting byte offset within the common configuration structure to write */
        u8 reserved[7];
        u8 data[];
};
```

For the command VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE, `opcode`
is set to 0x2.
The `group_member_id` refers to the member device to be accessed.
The `offset` refers to the offset for the write within the virtio common
configuration structure, and excluding the device-specific configuration.
The length of the data to write is simply the length of `data`.

No length or alignment restrictions are placed on the value of the
`offset` and the length of the `data`, except that the resulting
access refers to a single field and is completely within the virtio common
configuration structure, excluding the device-specific configuration.

This command has no command specific result.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-common-cfg-read)=
#### VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ

This command has the same effect as reading from the virtio common configuration
structure through the legacy interface. The `command_specific_data` is in
the format `struct virtio_admin_cmd_legacy_common_cfg_rd_data` describing
the access to be performed.

```c
struct virtio_admin_cmd_legacy_common_cfg_rd_data {
        u8 offset; /* Starting byte offset within the common configuration structure to read */
};
```

For the command VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ, `opcode`
is set to 0x3.
The `group_member_id` refers to the member device to be accessed.
The `offset` refers to the offset for the read from the virtio common
configuration structure, and excluding the device-specific configuration.

```c
struct virtio_admin_cmd_legacy_common_cfg_rd_result {
        u8 data[];
};
```

No length or alignment restrictions are placed on the value of the
`offset` and the length of the `data`, except that the resulting
access refers to a single field and is completely within the virtio common
configuration structure, excluding the device-specific configuration.

When the command completes successfully, `command_specific_result`
is in the format `struct virtio_admin_cmd_legacy_common_cfg_rd_result`
returned by the device. The length of the data read is simply the length of
`data`.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-dev-cfg-write)=
#### VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE

This command has the same effect as writing into the virtio device-specific
configuration through the legacy interface. The `command_specific_data` is in
the format `struct virtio_admin_cmd_legacy_dev_reg_wr_data` describing
the access to be performed.

```c
struct virtio_admin_cmd_legacy_dev_reg_wr_data {
        u8 offset; /* Starting byte offset within the device-specific configuration to write */
        u8 reserved[7];
        u8 data[];
};
```

For the command VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE, `opcode`
is set to 0x4.
The `group_member_id` refers to the member device to be accessed.
The `offset` refers to the offset for the write within the virtio
device-specific configuration. The length of the data to write is simply
the length of `data`.

No length or alignment restrictions are placed on the value of the
`offset` and the length of the `data`, except that the resulting
access refers to a single field and is completely within the device-specific
configuration.

This command has no command specific result.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-dev-cfg-read)=
#### VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ

This command has the same effect as reading from the virtio device-specific
configuration through the legacy interface. The `command_specific_data` is in
the format `struct virtio_admin_cmd_legacy_common_cfg_rd_data` describing
the access to be performed.

```c
struct virtio_admin_cmd_legacy_dev_cfg_rd_data {
        u8 offset; /* Starting byte offset within the device-specific configuration to read */
};
```

For the command VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ, `opcode`
is set to 0x5.
The `group_member_id` refers to the member device to be accessed.
The `offset` refers to the offset for the read from the virtio device-specific
configuration.

```c
struct virtio_admin_cmd_legacy_dev_reg_rd_result {
        u8 data[];
};
```

No length or alignment restrictions are placed on the value of the
`offset` and the length of the `data`, except that the resulting
access refers to a single field and is completely within the device-specific
configuration.

When the command completes successfully, `command_specific_result` is in
the format `struct virtio_admin_cmd_legacy_dev_reg_rd_result`
returned by the device.

The length of the data read is simply the length of `data`.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-notify-info)=
#### VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO

The driver of the owner device can send a driver notification to the member
device operated using the legacy interface by executing
VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE with the `offset` matching
`Queue Notify` and the `data` containing a 16-bit virtqueue index to
be notified.

However, as VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE is also used for slow path
configuration a separate dedicated mechanism for sending such driver
notifications to the member device can be made available by the owner device.
For the SR-IOV group type, the optional command
VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO addresses this need by returning to the
driver one or more addresses which can be used to send such driver
notifications. The notification address returned can be in the device memory
(PCI BAR or VF BAR) of the device.

In this alternative approach, driver notifications are sent by
writing a 16-bit virtqueue index to be notified, in the little-endian
format, to the notification address returned by
the VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO command.

Any driver notification sent through the notification address has the same effect
as if it was sent using the VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE command with
the `offset` matching `Queue Notify`.

This command is only defined for the SR-IOV group type.

For the command VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO, `opcode`
is set to 0x6.
The `group_member_id` refers to the member device to be accessed.
This command does not use `command_specific_data`.

When the device supports the VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO command, the
group owner device hardwires VF BAR0 to zero in the SR-IOV Extended capability.

```c
struct virtio_pci_legacy_notify_info {
        u8 flags;  /* 0 = end of list, 1 = owner device, 2 = member device */
        u8 bar;    /* BAR of the member or the owner device */
        u8 padding[6];
        le64 offset; /* Offset within bar. */
};

struct virtio_admin_cmd_legacy_notify_info_result {
        struct virtio_pci_legacy_notify_info entries[4];
};
```

A `flags` value of 0x1 indicates that the notification address is of
the owner device, the value of 0x2 indicates that the notification address is of
the member device and the value of 0x0 indicates that all the entries starting
from that entry are invalid entries in `entries`. All other values in
`flags` are reserved.

The `bar` values 0x1 to 0x5 specify BAR1 to BAR5 respectively:
when the `flags` is 0x1 this is specified by the Base Address Registers
in the PCI header of the device,
when the `flags` is 0x2 this is specified by the VF BARn
registers in the SR-IOV Extended Capability of the device.

The `offset` indicates the notification address relative to BAR indicated
in `bar`. This value is 2-byte aligned.

When the command completes successfully, `command_specific_result` is in
the format `struct virtio_admin_cmd_legacy_notify_info_result`. The
device can supply up to 4 entries each with a different notification
address. In this case, any of the entries can be used by the driver. The order
of the entries serves as a preference hint to the driver. The driver is expected
to utilize the entries placed earlier in the array in preference to the later
ones. The driver is also expected to ignore any invalid entries, as well as
the end of list entry if present and any entries following the end of list.

(devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Legacy Interface

A device MUST either support all of, or none of
VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE,
VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ,
VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE and
VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ commands.

For VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE,
VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ,
VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE and
VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ commands,
the device MUST decode and encode (respectively) the value of the
`data` using the little-endian format.

For the VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE and
VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ commands,
the device MUST fail the command when the value of the
`offset` and the length of the `data` do not refer to a
single field or are not completely within the virtio common configuration
excluding the device-specific configuration.

For the VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE and
VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ commands,
the device MUST fail the command when the value of the
`offset` and the length of the `data` do not refer to a
single field or are not completely within the virtio device-specific
configuration.

The command VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE MUST have the same effect
as writing into the virtio common configuration structure through the legacy
interface.

The command VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ MUST have the same effect as
reading from the virtio common configuration structure through the legacy
interface.

The command VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE MUST have the same effect as
writing into the virtio device-specific configuration through the legacy
interface.

The command VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ MUST have the same effect as
reading from the virtio device-specific configuration through the legacy
interface.

For the SR-IOV group type, when the owner device supports
VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ,
VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE, VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ,
VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE and VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO
commands,

- the owner device and the group member device SHOULD follow the rules
  for the PCI Revision ID and Subsystem Device ID of the non-transitional devices
  documented in section {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery>`.

- the owner device SHOULD follow the rules for the PCI Device ID of the non-transitional
  devices documented in section
  {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery>`.

- any driver notification received by the device at any of the notification
  address supplied in the command result of
  VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO MUST function as if the device received
  the notification through VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE
  command at an offset `offset` matching `Queue Notify`.

If the device supports the VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO command,

- the device MUST also support all of VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE,
  VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ,
  VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE and
  VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ commands.

- in the command result of VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO, the last
  `struct virtio_pci_legacy_notify_info` entry MUST have `flags` of
  zero.

- in the command result of VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO, valid
  entries MUST have a `bar` which is not hardwired to zero.

- in the command result of VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO, valid
  entries MUST have an `offset` aligned to 2-byte.

- the device MAY support VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO with entries
  of the owner device or the member device or both of them.

- for the SR-IOV group type, the group owner device MUST hardwire VF BAR0
  to zero in the SR-IOV Extended capability.

(drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Legacy Interface

For VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE,
VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ,
VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE and
VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ commands,
the driver MUST encode and decode (respectively) the value of the `data`
using the little-endian format.

For the VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE and
VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ commands,
the driver SHOULD set `offset` and the length of the `data`
to refer to a single field within the virtio common configuration structure
excluding the device-specific configuration.

For the VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE and
VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ commands,
the driver SHOULD set `offset` and the length of the `data`
to refer to a single field within device specific configuration.

If VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO command is supported, the driver
SHOULD use the notification address to send all driver notifications to the
device.

If within `struct virtio_admin_cmd_legacy_notify_info_result` returned by
VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO, the `flags` value
for a specific `struct virtio_pci_legacy_notify_info` entry is 0x0, the
driver MUST ignore this entry and all the following `entries`.
Additionally, for all other entries, the driver MUST validate that

- the `flags` is either 0x1 or 0x2

- the `bar` corresponds to a valid BAR of either the owner or the
  member device, depending on the `flags`

- the `offset` is 2-byte aligned and corresponds to an address
  within the BAR specified by the `bar`
  on `flags`

, any entry which does not meet these constraints MUST be ignored
by the driver.

(sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities)=
### Device and driver capabilities

Device and driver capabilities are implemented as structured groupings for
specific device functionality and their related resource objects. The device exposes
its supported functionality and resource object limits through an administration
command, utilizing the 'self group type.' Each capability possesses a
unique ID. Through an administration command, also employing the
'self group type,' the driver reports the functionality and
resource object limits it intends to use. Before executing any operations
related to the capabilities, the driver communicates these
capabilities to the device. The driver is allowed to set the
capability at any time, provided there are no pending operations
at the device level associated with that capability.

The device presents the supported capability IDs to the driver as a bitmap.
The driver uses the administration command to learn about the
supported capabilities bitmap.

A capability consists of one or more fields, where each field can be a
limit number, a bitmap, or an array of entries. In an array field,
the structure depends on the specific array and the capability type.
For each bitmap field, the driver sets the desired bits - but only out of
those bits in a bitmap that the device has presented.
The driver sets each limit number field to a desired value that
is smaller than or equal to the value the device presented.
Similarly, for an array field, the driver sets the desired capability
entries but only out of the capability entries that the device has presented.

It is anticipated that any necessary new fields for a capability will be
appended to the structure's end, ensuring both forward and backward
compatibility between the device and driver. Furthermore, to avoid
indefinite growth of a single capability, it is expected that new
functionality will lead to the creation of new capability rather
than expanding existing ones.

Capabilities are categorized into two ranges by their IDs, as listed:

::::{list-table} Capability ids
:name: table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-capability-ids
:header-rows: 1

* - Id
  - Description
* - 0x0000-0x07ff
  - Generic capability for all device types
* - 0x0800-0x0fff
  - Device type specific capability
* - 0x1000 - 0xFFFF
  - Reserved for future
::::

Common capabilities are listed:

::::{list-table} Common capability ids
:name: table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-common-capability-ids
:header-rows: 1

* - Id
  - Name
  - Description
* - 0x0000
  - {ref}`VIRTIO_DEV_PARTS_CAP <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-virtio-dev-parts-cap>`
  - Device parts capability
* - 0x0001-0x07ff
  - -
  - Generic capability for all device types
::::

Device type specific capabilities are described separately for each device
type under `Device and driver capabilities`.

The device and driver capabilities commands are currently defined for self group
type.

1. VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY

2. VIRTIO_ADMIN_CMD_DEVICE_CAP_GET

3. VIRTIO_ADMIN_CMD_DRIVER_CAP_SET

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-cap-id-list-query)=
#### VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY

This command queries the bitmap of capability ids
listed in {numref}`table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-capability-ids`.

For the command VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY, `opcode` is set to 0x7.
`group_member_id` is set to zero.

This command has no command specific data.

```c
struct virtio_admin_cmd_query_cap_id_result {
        le64 supported_caps[];
};
```

When the command completes successfully, `command_specific_result`
is in the format `struct virtio_admin_cmd_query_cap_id_result`.

`supported_caps` is an array of 64 bit values in little-endian byte
order, in which a bit is set if the specific capability is supported.
Thus, `supported_caps[0]` refers to the first 64-bit value in this
array corresponding to capability ids 0 to
63, `supported_caps[1]` is the second 64-bit value corresponding to
capability ids 64 to 127, etc. For example, the array of size 2 including
the values 0x3 in `supported_caps[0]` and 0x1 in
`supported_caps[1]` indicates that only capability id 0, 1
and 64 are supported.
The length of the array depends on the supported capabilities - it is
large enough to include bits set for all supported capability ids,
that is the length can be calculated by starting with the largest
supported capability id adding one, dividing by 64 and rounding up.
In other words, for VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY the length of
`command_specific_result` will be
`DIV_ROUND_UP(max_cap_id, 64) * 8` where DIV_ROUND_UP is integer division
with round up and `max_cap_id` is the largest available capability id.

The array is also allowed to be larger and to additionally include an arbitrary
number of all-zero entries.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-device-cap-get)=
#### VIRTIO_ADMIN_CMD_DEVICE_CAP_GET

This command gets the device capability for the specified capability
id `id`.

For the command VIRTIO_ADMIN_CMD_DEVICE_CAP_GET, `opcode` is set to 0x8.
`group_member_id` is set to zero.

`command_specific_data` is in format
`struct virtio_admin_cmd_cap_get_data`.

```c
struct virtio_admin_cmd_cap_get_data {
        le16 id;
        u8 reserved[6];
};
```

`id` refers to the capability id listed in {numref}`table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-capability-ids`.
`reserved` is reserved for future use and set to zero.

```c
struct virtio_admin_cmd_cap_get_result {
        u8 cap_specific_data[];
};
```

When the command completes successfully, `command_specific_result`
is in the format `struct virtio_admin_cmd_cap_get_result` responded
by the device. Each capability uses different capability specific
`cap_specific_data` and is described separately.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-driver-cap-set)=
#### VIRTIO_ADMIN_CMD_DRIVER_CAP_SET

This command sets the driver capability, indicating to the device which capability
the driver uses. The driver can set a resource object limit capability that is smaller
than or equal to the value published by the device capability.
If the capability is a set of flags, the driver sets the flag bits that are set
in the device capability; the driver does not set any flag bits that are not
set by the device.

For the command VIRTIO_ADMIN_CMD_DRIVER_CAP_SET, `opcode` is set to 0x9.
`group_member_id` is set to zero.
The `command_specific_data` is in the format
`struct virtio_admin_cmd_cap_set_data`.

```c
struct virtio_admin_cmd_cap_set_data {
        le16 id;
        u8 reserved[6];
        u8 cap_specific_data[];
};
```

`id` refers to the capability id listed in {numref}`table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-capability-ids`.
`reserved` is reserved for future use and set to zero.

There is no command specific result.
When the command completes successfully, the driver capability is updated to
the values supplied in `cap_specific_data`.

(devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Device and driver capabilities

If the device supports capabilities, it MUST support the commands
VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY,
VIRTIO_ADMIN_CMD_DRIVER_CAP_SET, and
VIRTIO_ADMIN_CMD_DEVICE_CAP_GET.

For the VIRTIO_ADMIN_CMD_DRIVER_CAP_SET command,

- the device MUST support the setting of resource object limit driver capability to a
  value that is same as or smaller than the one reported in the device
  capability,

- the device MUST support the setting of capability flags bits to
  all or fewer bits than the one reported in the device capability;

this is applicable unless specific capability fields are explicitly
stated as non-writable in the VIRTIO_ADMIN_CMD_DEVICE_CAP_GET command.

The device MAY complete the command VIRTIO_ADMIN_CMD_DRIVER_CAP_SET with
`status` set to VIRTIO_ADMIN_STATUS_EINVAL,
if the capability resource object limit is larger than the value reported by the
device's capability, or the capability flag bit is set, which is not set in
the device's capability.

The device MUST complete the commands VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY,
VIRTIO_ADMIN_CMD_DRIVER_CAP_GET, and VIRTIO_ADMIN_CMD_DRIVER_CAP_SET
with `status` set to VIRTIO_ADMIN_STATUS_EINVAL if the commands are not
for the self group type.

The device SHOULD complete the commands VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY,
VIRTIO_ADMIN_CMD_DRIVER_CAP_GET, VIRTIO_ADMIN_CMD_DRIVER_CAP_SET with
`status` set to VIRTIO_ADMIN_STATUS_EINVAL if the commands are not for the
self group type.

The device SHOULD complete the command VIRTIO_ADMIN_CMD_DRIVER_CAP_SET with
`status` set to VIRTIO_ADMIN_STATUS_EBUSY if the command requests to disable
a capability while the device still has valid resource objects related to the
capability being disabled.

The device SHOULD complete the comands VIRTIO_ADMIN_CMD_DEVICE_CAP_GET and
VIRTIO_ADMIN_CMD_DRIVER_CAP_SET with `status` set to
VIRTIO_ADMIN_STATUS_ENXIO if the capability id is not reported
in command VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY.

Upon a device reset, the device MUST reset all driver capabilities.

The device SHOULD treat the driver resource limits as zero if the
driver has not set such capability, unless otherwise explicitly stated.

(drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Device and driver capabilities

The driver MUST send the command VIRTIO_ADMIN_CMD_DRIVER_CAP_SET before
using any resource objects that depend on such a capability.

In VIRTIO_ADMIN_CMD_DRIVER_CAP_SET command, the driver MUST NOT set

- the resource object limit value larger than the value reported
  by the device in the command VIRTIO_ADMIN_CMD_DEVICE_CAP_GET,

- flags bits which was not reported by the device in the command
  VIRTIO_ADMIN_CMD_DEVICE_CAP_GET,

- array entries not reported by the device in the command
  VIRTIO_ADMIN_CMD_DEVICE_CAP_GET.

The driver MUST NOT disable any of the driver capability using the command
VIRTIO_ADMIN_CMD_DRIVER_CAP_SET when related resource objects
are created but not destroyed.

(sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects)=
### Device resource objects

Providing certain functionality consumes limited device resources such as
memory, processing units, buffer memory, or end-to-end credits. A device may
support multiple types of resource objects, each controlling different device
functionality. To manage this, virtio provides
`Device resource objects` that the driver can create, modify, and
destroy using administration commands with the self group type. Creating and
destroying a resource object consume and release device resources, respectively.
The device resource object query command returns the resource object as
maintained by the device.

For each resource type, the number of resource objects that can be created
is reported by the device as part of a device capability
{numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>`.
The driver reports the desired (same or lower) number of resource objects
as part of a driver capability {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>`.
For each device object type, resource object limit is defined by field
`limit` using `Device and driver capabilities`.

```c
le32 limit; /* maximum resource id = limit - 1 */
```

Each resource object has a unique resource object ID - a driver-assigned number
in the range of 0 to `limit - 1`, where the `limit` is the maximum
number set by the driver for this resource object type. These resource IDs are unique within
each resource object type. The driver assigns the resource ID when creating a
device resource object. Once the resource object is successfully created,
subsequent resource modification, query, and destroy commands use this
resource object ID. No two resource objects share the same ID. Destroying a
resource object allows for the reuse of its ID for another resource object
of the same type.

A valid resource object id is `limit - 1`. For example, when a device
reports a `limit = 10` capability for a resource object, and drivers sets
`limit = 8`, the valid resource object id range for the device and the
driver is 0 to 7 for all the resource object commands. In this example,
the driver can only create 8 resource objects of a specified type.

A resource object of one type may depend on the resource object of another type.
Such dependency between resource objects is established by referring to the unique
resource ID in the administration commands. For example, a driver creates a
resource object identified by ID A of one type, then creates another resource
object identified by ID B of a different type, which depends on resource object
A. This dependency establishes the lifecycle of these resource objects. The driver
that creates the dependent resource object must destroy the resource objects in the
exact reverse order of their creation. In this example, the driver would
destroy resource object B before destroying resource object A.

Some resource object types are generic, common across multiple devices.
Others are specific for one device type.

::::{list-table}
:header-rows: 1

* - Resource object type
  - Description
* - 0x000-0x1ff
  - Generic resource object type common across all devices
* - 0x200-0x4ff
  - Device type specific resource object
* - 0x500-0xffff
  - Reserved for future use
::::

Following generic resource objects are defined which are described separately.

::::{list-table}
:header-rows: 1

* - Resource object type
  - Name
  - Description
* - 0x000
  - VIRTIO_RESOURCE_OBJ_DEV_PARTS
  - Device parts object, see {numref}`{number} <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-virtio-resource-obj-dev-parts>`
* - 0x001-0x1ff
  - -
  - Generic resource object range reserved
::::

When the device resets, it starts with zero resources of each type; the driver
can create resources up to the published `limit`. The driver can
destroy and recreate the resource one or multiple times. Upon device reset,
all resource objects created by the driver are destroyed within the device.

Following administration commands control device resource objects,
they are supported for the self group type, occasionally some resource
objects can be created for the SR-IOV group type as well. Such sr-iov group
type specific resource objects are listed where such objects is defined.

1. VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE

2. VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY

3. VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY

4. VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY

Each resource object administration command uses a common header
`struct virtio_admin_cmd_resource_obj_cmd_hdr`.

```c
struct virtio_admin_cmd_resource_obj_cmd_hdr {
        le16 type;
        u8 reserved[2];
        le32 id; /* Indicates unique resource object id per resource object type */
};
```

`type` refers to the device resource object type.
`id` uniquely identifies the resource object of a specified `type`.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-create)=
#### VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE

This command creates the specified resource object of `type` identified by the
resource id `id`. The valid range of `id` is defined by the
device in the related device capability. The driver assigns the unique `id`
for the resource for the specified `type`.

For the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE, `opcode` is set to 0xa.
`group_member_id` is set to zero for self-group type and set to
the member device to be accessed for the SR-IOV group type.
The `command_specific_data` is in the format
`struct virtio_admin_cmd_resource_obj_create_data`.
`resource_obj_specific_data` refers to the resource object specific data.
Each resource uses a different `resource_obj_specific_data` and is described
separately.

`flags` is reserved for future extension for optional resource object attributes and
is set to 0. Each resource object uses a different value for
`flags` and it is described separately.

```c
struct virtio_admin_cmd_resource_obj_create_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        le64 flags;
        u8 resource_obj_specific_data[];
};
```

When the command completes successfully, the resource object is created by the
device and the device can immediately begin using it.
This command has no command specific result.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-modify)=
#### VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY

This command modifies the attributes of an existing device resource object.
For the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY, `opcode` is set to 0xb.
The `command_specific_data` is in the format
`struct virtio_admin_cmd_resource_modify_data`.
`group_member_id` is set to zero for self-group type and set to
the member device to be accessed for the SR-IOV group type.
`id` identifies the resource object of type `type` whose attributes
to modify.
This command modifies the attributes supplied in `resource_obj_specific_data`.

```c
struct virtio_admin_cmd_resource_modify_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        le64 flags;
        u8 resource_obj_specific_data[];
};
```

This command has no command specific result.
When the command completes successfully, attributes of the resource object is
set to the values supplied in `resource_obj_specific_data`.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-query)=
#### VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY

This command queries attributes of the existing resource object.
For the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY, `opcode` is set to 0xc.
`group_member_id` is set to zero for self-group type and set to
the member device to be accessed for the SR-IOV group type.
The `command_specific_data` is in the format
`struct virtio_admin_cmd_resource_obj_query_data`.
`id` identifies the existing resource object of type `type` whose
attributes to query.

```c
struct virtio_admin_cmd_resource_obj_query_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        le64 flags;
};
```

```c
struct virtio_admin_cmd_resource_obj_query_result {
        u8 resource_obj_specific_result[];
};
```

`command_specific_result` is in the format
`virtio_admin_cmd_resource_obj_query_result`.

When the command completes successfully, the attributes of the specified
resource object are are set in `resource_obj_specific_data`.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-destroy)=
#### VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY

This command destroys the previously created device resource object.
For the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY, `opcode` is set to 0xd.
The `command_specific_data` is in the format
`struct virtio_admin_cmd_resource_obj_cmd_hdr`.
`group_member_id` is set to zero for self-group type and set to
the member device to be accessed for the SR-IOV group type.
`id` identifies the existing resource object of type `type`.

This command destroys the specified resource object of `type` identified
by `id`, which is previously created using
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE command.

This command has no command specific result.
When the command completes successfully, the resource object is destroyed from the device.

(devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Device resource objects

The device SHOULD complete the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE
with `status` set to VIRTIO_ADMIN_STATUS_EEXIST if a resource object already exists
with supplied resource `id` for the specified `type`.

The device SHOULD complete the commands VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY,
VIRTIO_ADMIN_CMD_RESOURCE_QUERY and
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY with `status` set to
VIRTIO_ADMIN_STATUS_ENXIO if the specified resource object does not exist.

The device SHOULD set `status` to VIRTIO_ADMIN_STATUS_ENOSPC for the
command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE if the device fail to create the
resource object.

The device SHOULD complete the commands VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY or
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY commands with `status` set to
VIRTIO_ADMIN_STATUS_EBUSY if other resource objects depend on the resource object
being modified or destroyed.

The device MUST allow recreating the resource object using the command
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE which was previously
destroyed using the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY respectively
without undergoing a device reset.

The device SHOULD allow creating the resource object using
the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE with any resource
id as long as the resource object is not created.

The device MAY fail the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE even if the
resources within the device have not reached up to the `max_limit`
but the device MAY have reached an internal limit.

When a capability represents a number of resource objects, the device SHOULD
allow creating as many resource objects as represented by the driver capability.

The device MUST NOT have any side effects on the resource object when the command
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY fails.

The device MUST complete the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY
with `resource_obj_specific_data` which is matching the
`resource_obj_specific_data` of last VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE
or VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY command.

On device reset, the device MUST destroy all the resource objects which
have been created.

(drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Device resource objects

The driver MUST not create a second resource object of the same type with same
ID using command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE before destroying the
previously created resource object.

The driver MUST NOT create more resource objects of a specified `type` using
command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE than the maximum limit set by the
driver capability.

The driver SHOULD NOT modify, query and destroy the resource object which is
already destroyed previously by the driver.

The driver SHOULD NOT destroy the resource object on which other resource objects
are depending; the driver SHOULD destroy all the resource objects which do not depend
on other resource objects.

The driver MUST NOT set the capability related to the resource objects if the
resource objects have been created using the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE
and not yet destroyed.

The driver MUST send the command VIRTIO_ADMIN_CMD_DRIVER_CAP_SET before using
any resources related to such capability.

(sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts)=
### Device parts

In some systems, there is a need to capture the state of all or part of
a device and subsequently restore either the same device or a
different one to this captured state. A group owner device can support
administration commands to facilitate these get and set operations for
the group member devices.

For example, a hypervisor can use the administration commands to
capture parts of the device state and save the result as part of
a VM snapshot. Later, the hypervisor can retrieve the snapshot and use the
administration commands to restore parts of a device to resume
VM operation.

As another example, these commands can be used to facilitate VM migration by the
hypervisor: one (source) hypervisor can get parts of a device and send
the results to another (destination) hypervisor, which will in turn
set (restore) parts of (another) device to resume the VM operation on
the destination.

The device comprises many device parts which the driver can get and set.
Administration commands are provided to either get and set all the device
parts at once, or to get the device parts metadata that indicates which
device parts are present, and later to get and set specific device parts.
To get and set the device parts or their metadata, the driver first creates a
device parts resource object, indicating whether the object should
handle get or set operations but not both simultaneously. The device and the
driver indicate the device parts resource objects' limit using the capability
VIRTIO_DEV_PARTS_CAP.

The device can be stopped to prevent device parts from changing.
When the device is stopped, it does not initiate any transport requests.
For instance, the device refrains from sending any configuration or
virtqueue notifications and does not access any virtqueues or the driver's
buffer memory. While the driver may remain active and continue to send
notifications to the device, potentially updating some device parts,
the device itself will not initiate any transport requests.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-virtio-dev-parts-cap)=
#### VIRTIO_DEV_PARTS_CAP

The capability VIRTIO_DEV_PARTS_CAP indicates the device parts resource objects limit.
`cap_specific_data` is in the format `struct virtio_dev_parts_cap`.

```c
struct virtio_dev_parts_cap {
        u8 get_parts_resource_objects_limit;
        u8 set_parts_resource_objects_limit;
};
```

`get_parts_resource_objects_limit` indicates the supported device parts
resource objects for retrieving the device parts.
`set_parts_resource_objects_limit` indicates the supported device parts
resource objects for restoring the device parts.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-virtio-resource-obj-dev-parts)=
#### VIRTIO_RESOURCE_OBJ_DEV_PARTS

A device parts resource object is used to either get or set the device parts.
Before performing any get or set operation for the device parts, the driver
creates the device parts resource object
VIRTIO_RESOURCE_OBJ_DEV_PARTS using the administration command
{ref}`par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-create`.
The driver indicates the intended purpose (get or set) at the time of creating the
device parts resource object.
For the device parts resource object, both `resource_obj_specific_data` and
`resource_obj_specific_result` are in the format
`struct virtio_resource_obj_dev_parts`.

```c
struct virtio_resource_obj_dev_parts {
        u8 type;
#define VIRTIO_RESOURCE_OBJ_DEV_PARTS_TYPE_GET 0
#define VIRTIO_RESOURCE_OBJ_DEV_PARTS_TYPE_SET 1
        u8 reserved[7];
};
```

When `type` is set to VIRTIO_RESOURCE_OBJ_DEV_PARTS_TYPE_GET,
the driver can use the object to capture the device parts and the metadata of
these device parts. When `type` is set to
VIRTIO_RESOURCE_OBJ_DEV_PARTS_TYPE_SET, the driver can use the
object to restore the device parts.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands)=
#### Device parts handling commands

The owner driver uses the following resource object handling administration
commands. These commands are only used for the device parts resource
object after the driver creates the VIRTIO_RESOURCE_OBJ_DEV_PARTS object.
These commands are currently only defined for the SR-IOV group type:

1. VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET

2. VIRTIO_ADMIN_CMD_DEV_PARTS_GET

3. VIRTIO_ADMIN_CMD_DEV_PARTS_SET

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-metadata-get)=
##### VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET

This command obtains the metadata of the device parts. This metadata includes
the maximum size of the device parts, the count of device parts, and a list of
the device part headers.

For the command VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET, `opcode` is set
to 0xe. The `command_specific_data` is in the format
`struct virtio_admin_cmd_dev_parts_metadata_data`.
`group_member_id` refers to the member device to be accessed.
The resource object `type` in the `hdr` is set to
VIRTIO_RESOURCE_OBJ_DEV_PARTS and `id` is set to the ID of the
device parts resource object.

```c
struct virtio_admin_cmd_dev_parts_metadata_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        u8 type;
        u8 reserved[7];
};

#define VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_SIZE 0
#define VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_COUNT 1
#define VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_LIST  2

struct virtio_admin_cmd_dev_parts_metadata_result {
        union {
                struct {
                        le32 size;
                        le32 reserved;
                } parts_size;
                struct {
                        le32 count;
                        le32 reserved;
                } hdr_list_count;
                struct {
                        le32 count;
                        le32 reserved;
                        struct virtio_dev_part_hdr hdrs[];
                } hdr_list;
        };
};
```

When the command completes successfully, the
`command_specific_result` is in the format
`struct virtio_admin_cmd_dev_parts_metadata_result`.

When `type` is set to VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_SIZE,
the device responds with `parts_size`. `parts_size.size` indicates
the maximum size in bytes for all the device parts.

When `type` is set to VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_COUNT, the
device responds with `hdr_list_count.count`. The
`hdr_list_count.count` indicates an count of
`struct virtio_dev_part_hdr` metadata entries that the device can
provide when the `type` is set to VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_LIST
in a subsequent VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET command.

When `type` is set to VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_LIST,
the device responds with `hdr_list`. `hdr_list`
indicates the device parts metadata.

`reserved` is reserved and set to 0.

The command responds with the `status` VIRTIO_ADMIN_STATUS_ENOMEM
when the size of `command_specific_result` is not sufficient enough
for the response.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-get)=
##### VIRTIO_ADMIN_CMD_DEV_PARTS_GET

This command captures the device parts. For the command
VIRTIO_ADMIN_CMD_DEV_PARTS_GET, `opcode` is set to 0xf.
The `command_specific_data` is in the format
`struct virtio_admin_cmd_dev_parts_get_data`.
`group_member_id` refers to the member device to be accessed.
The resource object `type` in the `hdr` is set to
VIRTIO_RESOURCE_OBJ_DEV_PARTS and `id` is set to the ID of the
device parts resource object.

```c
struct virtio_admin_cmd_dev_parts_get_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        u8 type;
        u8 reserved[7];
        struct virtio_dev_part_hdr hdr_list[];
};

#define VIRTIO_ADMIN_CMD_DEV_PARTS_GET_TYPE_SELECTED 0
#define VIRTIO_ADMIN_CMD_DEV_PARTS_GET_TYPE_ALL 1

struct virtio_admin_cmd_dev_parts_get_result {
        struct virtio_dev_part parts[];
};
```

When the driver wants to capture specific device parts, `type` is set to
VIRTIO_ADMIN_CMD_DEV_PARTS_GET_TYPE_SELECTED and `hdr_list` is set to the
device parts of interest.

When the driver wants to retrieve all the device parts, `type` is set to
VIRTIO_ADMIN_CMD_DEV_PARTS_GET_TYPE_ALL, and `hdr_list` is empty.

`reserved` is reserved and set to 0.

When the command completes successfully, the `command_specific_result` is
in the format `struct virtio_admin_cmd_dev_parts_get_result`, containing
either the selected device parts or all the device parts.

If the requested device part does not exist, the device skips the device part
without any error.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-set)=
##### VIRTIO_ADMIN_CMD_DEV_PARTS_SET

This command sets one or multiple device parts. For the command
VIRTIO_ADMIN_CMD_DEV_PARTS_SET, `opcode` is set to 0x10.
The `group_member_id` refers to the member device to be accessed.
The resource object `type` in the `hdr` is set to
VIRTIO_RESOURCE_OBJ_DEV_PARTS and `id` is set to the ID of the
device parts resource object.

```c
struct virtio_admin_cmd_dev_parts_set_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        struct virtio_dev_part parts[];
};
```

The `command_specific_data` is in the format
`struct virtio_admin_cmd_dev_parts_set_data`.

This command has no command specific result.

The driver stops the device before setting any device parts.

When the command completes successfully, the device has updated device
parts to the value supplied in `virtio_admin_cmd_dev_parts_set_data`.

The device parts set by this command take effect when the device is resumed
using the VIRTIO_ADMIN_CMD_DEV_MODE_SET command.

When the command fails with a status other than VIRTIO_ADMIN_STATUS_OK, the
device does not have any side effects.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-mode-set)=
##### VIRTIO_ADMIN_CMD_DEV_MODE_SET

This command either stops the device from initiating any transport requests or
resumes the device operation. For the command VIRTIO_ADMIN_CMD_DEV_MODE_SET,
`opcode` is set to 0x11. `group_member_id` indicates the member
device to be accessed.

The `command_specific_data` is in the format
`struct virtio_admin_cmd_dev_mode_set_data`.

```c
struct virtio_admin_cmd_dev_mode_set_data {
        u8 flags;
};

#define VIRTIO_ADMIN_CMD_DEV_MODE_F_STOPPED 0
```

This command has no command specific result.

When the command completes successfully and if the `flags` field is set
to VIRTIO_ADMIN_CMD_DEV_MODE_F_STOPPED (bit 0), the device is stopped.
When the device is stopped, the device stops initiating all transport
communications, which includes:

1. stopping configuration change notifications

2. stopping all virtqueue notifications

3. stops accessing all virtqueues and the driver buffer memory

After the device is stopped, the device parts remain unchanged unless
the driver initiates any transport requests.

When the device is stopped, it writes back any associated descriptors for all
observed buffers to prevent out-of-order processing if the device is resumed.

When the command completes successfully and if the `flags` field
is set to zero, the device resumes its operation. If the command completes
with an error, it does not produce any side effects on the device.

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-order)=
#### Device parts order

Device parts are usually captured and restored using get and set administration
commands respectively; when multiple device parts are captured or restored,
they are arranged in the specific order listed:

Some of the device parts do not need to be written to the device when restored, such
device parts are listed as `O`. When a such an optional device part is
exchanged using `struct virtio_dev_part`, it is marked as optional by
setting VIRTIO_DEV_PART_F_OPTIONAL(bit 0) in the `flags`.

::::{list-table} Device parts order
:name: table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-order-device-parts-order
:header-rows: 1

* - Part name
  - Optional
  - Mandatory preceding parts
* - VIRTIO_DEV_PART_DEV_FEATURES
  - O
  - Nil
* - VIRTIO_DEV_PART_DRV_FEATURES
  - -
  - Nil
* - VIRTIO_DEV_PART_PCI_COMMON_CFG
  - -
  - VIRTIO_DEV_PART_DEV_FEATURES, VIRTIO_DEV_PART_DRV_FEATURES
* - VIRTIO_DEV_PART_DEVICE_STATUS
  - -
  - VIRTIO_DEV_PART_DEV_FEATURES, VIRTIO_DEV_PART_DRV_FEATURES, VIRTIO_DEV_PART_PCI_COMMON_CFG
* - VIRTIO_DEV_PART_VQ_CFG
  - -
  - VIRTIO_DEV_PART_DEV_FEATURES, VIRTIO_DEV_PART_DRV_FEATURES, VIRTIO_DEV_PART_PCI_COMMON_CFG,
                                 VIRTIO_DEV_PART_DEVICE_STATUS
* - VIRTIO_DEV_PART_VQ_NOTIFY_CFG
  - -
  - VIRTIO_DEV_PART_DEV_FEATURES, VIRTIO_DEV_PART_DRV_FEATURES, VIRTIO_DEV_PART_PCI_COMMON_CFG,
                                 VIRTIO_DEV_PART_DEVICE_STATUS, VIRTIO_DEV_PART_VQ_CFG
::::

(devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Device parts

A device MUST either support all of, or none of
VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET,
VIRTIO_ADMIN_CMD_DEV_PARTS_GET, VIRTIO_ADMIN_CMD_DEV_PARTS_SET,
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE,
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY, VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY, and
VIRTIO_ADMIN_CMD_DEV_MODE_SET commands, where resource commands apply to
the resource object VIRTIO_RESOURCE_OBJ_DEV_PARTS.

The device MUST support getting the device parts multiple times
with the command VIRTIO_ADMIN_CMD_DEV_PARTS_GET.

When there are multiple device parts in the command
VIRTIO_ADMIN_CMD_DEV_PARTS_GET, the device MUST respond the device parts in the
same order as listed in the table
{ref}`table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-order-device-parts-order`.

The device SHOULD respond with an error status for the command
VIRTIO_ADMIN_CMD_DEV_PARTS_SET if the device is not stopped.

The device MUST support the command VIRTIO_ADMIN_CMD_DEV_PARTS_SET,
allowing the same or different device parts to be set multiple times.

The device MUST respond with an error for the command
VIRTIO_ADMIN_CMD_DEV_PARTS_SET, if there is a mismatch between the
device part length supplied in the VIRTIO_ADMIN_CMD_DEV_PARTS_SET
and the device part length in the device.

The device MUST NOT set the device part VIRTIO_DEV_PART_DEV_FEATURES in
the command VIRTIO_ADMIN_CMD_DEV_PARTS_SET; instead,
it must verify that the device features supplied in
VIRTIO_DEV_PART_DEV_FEATURES match those the device has.

The device may ignore the setting of a device part that has the
VIRTIO_DEV_PART_F_OPTIONAL bit set.

For the SR-IOV group type, when the device is stopped using the command
VIRTIO_ADMIN_CMD_DEV_MODE_SET,

- the device MUST not initiate any PCI transaction,

- the device MUST finish all the outstanding PCI transactions before completing
        the command VIRTIO_ADMIN_CMD_DEV_MODE_SET,

- the device MUST write any associated descriptors to the driver memory for
        all the observed buffers,

- the device MUST accept driver notifications and the device MAY update any
        device parts,

- the device MUST respond with valid values for PCI read requests,

- the device MUST operate in the same way for the PCI architected interfaces
        regardless of the device mode.

- the device MUST not generate any PCI PME.

When the device is stopped,

- the device MUST not access any virtqueue memory or any memory referred
        by the virtqueue.

- the device MUST not generate any configuration change notification
        or any virtqueue notification.

For the SR-IOV group type,

- the device MUST respond to the commands
  VIRTIO_ADMIN_CMD_DEV_MODE_SET, VIRTIO_ADMIN_CMD_DEV_PARTS_SET
  after the member device completes FLR, if the FLR is in progress on the device
  when the device receives any of these commands.

- the member device MUST respond to the commands
  VIRTIO_ADMIN_CMD_DEV_MODE_SET and VIRTIO_ADMIN_CMD_DEV_PARTS_SET
  after the device reset completes in the device, if the
  device reset is in progress when the device receives any of these commands.

- the member device MUST respond to commands
  VIRTIO_ADMIN_CMD_DEV_MODE_SET and VIRTIO_ADMIN_CMD_DEV_PARTS_SET
  after the device power management state
  transition completes on the device, if the power management state transition
  is in progress when the device receives any of these commands.

When the `flags` is set to VIRTIO_ADMIN_CMD_DEV_MODE_FLAGS_STOPPED
in the command VIRTIO_ADMIN_CMD_DEV_MODE_SET, and if the device is already
stopped before, the device MUST complete the command successfully.

When the VIRTIO_ADMIN_CMD_DEV_MODE_FLAGS_STOPPED `flags` clear,
in the command VIRTIO_ADMIN_CMD_DEV_MODE_SET, and if the device is
not stopped before, the device MUST complete the command successfully.

For the SR-IOV group type, the device MUST clear all the device parts to
the default value when the member device is reset or undergo an PCI FLR.

The device MAY NOT respond to the selected device part in `hdr_list`
in the command VIRTIO_ADMIN_CMD_DEV_PARTS_GET if the device part is invalid
in the device.

For the commands VIRTIO_ADMIN_CMD_DEV_PARTS_GET and
VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET, when the device responds with:

- VIRTIO_DEV_PART_DRV_FEATURES or VIRTIO_DEV_PART_PCI_COMMON_CFG, it MUST be
  preceded by VIRTIO_DEV_PART_DEV_FEATURES.

- VIRTIO_DEV_PART_PCI_COMMON_CFG, it MUST be preceded by
  VIRTIO_DEV_PART_DEV_FEATURES.

- VIRTIO_DEV_PART_PCI_COMMON_CFG, it MUST be preceded by
  VIRTIO_DEV_PART_DEV_FEATURES and VIRTIO_DEV_PART_DRV_FEATURES.

- VIRTIO_DEV_PART_DEV_CFG, it MUST be preceded by VIRTIO_DEV_PART_DEV_FEATURES.

- VIRTIO_DEV_PART_DRV_CFG, it be preceded by VIRTIO_DEV_PART_DEV_FEATURES,
  VIRTIO_DEV_PART_DRV_FEATURES and VIRTIO_DEV_PART_DEV_CFG.

- VIRTIO_DEV_PART_DEVICE_STAtUS, it is preceded by VIRTIO_DEV_PART_DEV_FEATURES,
  VIRTIO_DEV_PART_DRV_FEATURES, and VIRTIO_DEV_PART_DEV_CFG.

When the device receives a VIRTIO_ADMIN_CMD_DEV_PARTS_SET command containing the
parts VIRTIO_DEV_PART_DEV_FEATURES, VIRTIO_DEV_PART_PCI_COMMON_CFG and
VIRTIO_DEV_PART_DEV_CFG, the device SHOULD only verify that the provided configuration is
correct but SHOULD NOT apply it, especially for the fields that are designated
as read-only and invariant. This ensures that the device respects the
immutability of certain configuration aspects while still performing necessary
validation checks.

(drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Device parts

The driver MUST set the mode to VIRTIO_ADMIN_CMD_DEV_MODE_F_STOPPED in
the command VIRTIO_ADMIN_CMD_DEV_MODE_SET before setting parts using the command
VIRTIO_ADMIN_CMD_DEV_PARTS_SET.

When there are multiple device parts in the command
VIRTIO_ADMIN_CMD_DEV_PARTS_SET, the driver MUST set the device parts in the same
order as listed in the table
{ref}`table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-order-device-parts-order`.

For the SR-IOV group type, the driver SHOULD NOT access the device configuration
space described in section
{numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-configuration-space>`
when the device is stopped.

The driver SHOULD allocate sufficient response buffer to receive all the device
parts metadata in the command VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET.

The driver SHOULD allocate sufficient response buffer to receive all the device
parts in the command VIRTIO_ADMIN_CMD_DEV_PARTS_GET.

(devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Group administration commands

The device MUST validate `opcode`, `group_type` and
`group_member_id`, and if any of these has an invalid or
unsupported value, set `status` to
VIRTIO_ADMIN_STATUS_EINVAL and set `status_qualifier`
accordingly:

- if `group_type` is invalid, `status_qualifier`
  	MUST be set to VIRTIO_ADMIN_STATUS_Q_INVALID_GROUP;

- otherwise, if `opcode` is invalid,
  	`status_qualifier` MUST be set to
  	VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE;

- otherwise, if `group_member_id` is used by the
  	specific command and is invalid, `status_qualifier` MUST be
  	set to VIRTIO_ADMIN_STATUS_Q_INVALID_MEMBER.

If a command completes successfully, the device MUST set
`status` to VIRTIO_ADMIN_STATUS_OK.

If a command fails, the device MUST set
`status` to a value different from VIRTIO_ADMIN_STATUS_OK.

If `status` is set to VIRTIO_ADMIN_STATUS_EINVAL, the
device state MUST NOT change, that is the command MUST NOT have
any side effects on the device, in particular the device MUST NOT
enter an error state as a result of this command.

If a command fails, the device state generally SHOULD NOT change,
as far as possible.

The device MAY enforce additional restrictions and dependencies on
opcodes used by the driver and MAY fail the command
VIRTIO_ADMIN_CMD_LIST_USE with `status` set to VIRTIO_ADMIN_STATUS_EINVAL
and `status_qualifier` set to VIRTIO_ADMIN_STATUS_Q_INVALID_FIELD
if the list of commands used violate internal device dependencies.

If the device supports multiple group types, commands for each group
type MUST operate independently of each other, in particular,
the device MAY return different results for VIRTIO_ADMIN_CMD_LIST_QUERY
for different group types.

After reset, if the device supports a given group type
and before receiving VIRTIO_ADMIN_CMD_LIST_USE for this group type
the device MUST assume
that the list of legal commands used by the driver consists of
the two commands VIRTIO_ADMIN_CMD_LIST_QUERY and VIRTIO_ADMIN_CMD_LIST_USE.

After completing VIRTIO_ADMIN_CMD_LIST_USE successfully,
the device MUST set the list of legal commands used by the driver
to the one supplied in `command_specific_data`.

The device MUST validate commands against the list used by
the driver and MUST fail any commands not in the list with
`status` set to VIRTIO_ADMIN_STATUS_EINVAL
and `status_qualifier` set to
VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE.

The list of supported commands reported by the device MUST NOT
shrink (but MAY expand): after reporting a given command as
supported through VIRTIO_ADMIN_CMD_LIST_QUERY the device MUST NOT
later report it as unsupported.  Further, after a given set of
commands has been used (via a successful
VIRTIO_ADMIN_CMD_LIST_USE), then after a device or system reset
the device SHOULD complete successfully any following calls to
VIRTIO_ADMIN_CMD_LIST_USE with the same list of commands; if this
command VIRTIO_ADMIN_CMD_LIST_USE fails after a device or system
reset, the device MUST not fail it solely because of the command
list used.  Failure to do so would interfere with resuming from
suspend and error recovery. Exceptions MAY apply if the system
configuration assures, in some way, that the driver does not
cache the previous value of VIRTIO_ADMIN_CMD_LIST_USE,
such as in the case of a firmware upgrade or downgrade.

When processing a command with the SR-IOV group type,
if the device does not have an SR-IOV Extended Capability or
if `VF Enable` is clear
then the device MUST fail all commands with
`status` set to VIRTIO_ADMIN_STATUS_EINVAL and
`status_qualifier` set to
VIRTIO_ADMIN_STATUS_Q_INVALID_GROUP;
otherwise, if `group_member_id` is not
between 1 and `NumVFs` inclusive,
the device MUST fail all commands with
`status` set to VIRTIO_ADMIN_STATUS_EINVAL and
`status_qualifier` set to
VIRTIO_ADMIN_STATUS_Q_INVALID_MEMBER;
`NumVFs`, `VF Migration Capable`  and
`VF Enable` refer to registers within the SR-IOV Extended
Capability as specified by {ref}`[PCIe] <intro:pcie>`.

(drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Group administration commands

The driver MAY discover whether device supports a specific group type
by issuing VIRTIO_ADMIN_CMD_LIST_QUERY with the matching
`group_type`.

The driver MUST issue VIRTIO_ADMIN_CMD_LIST_USE
and wait for it to be completed with status
VIRTIO_ADMIN_STATUS_OK before issuing any commands
(except for the initial VIRTIO_ADMIN_CMD_LIST_QUERY
and VIRTIO_ADMIN_CMD_LIST_USE).

The driver MAY issue VIRTIO_ADMIN_CMD_LIST_USE any number
of times but MUST NOT issue VIRTIO_ADMIN_CMD_LIST_USE commands
if any other command has been submitted to the
device and has not yet completed processing by the device.

The driver SHOULD NOT set bits in device_admin_cmd_opcodes
if it is not familiar with how the command opcode
is used, as dependencies between command opcodes might exist.

The driver MUST NOT request (via VIRTIO_ADMIN_CMD_LIST_USE)
the use of any commands not previously reported as
supported for the same group type by VIRTIO_ADMIN_CMD_LIST_QUERY.

The driver MUST NOT use any commands for a given group type
before sending VIRTIO_ADMIN_CMD_LIST_USE with the correct
list of command opcodes and group type.

The driver MAY block use of VIRTIO_ADMIN_CMD_LIST_QUERY and
VIRTIO_ADMIN_CMD_LIST_USE by issuing VIRTIO_ADMIN_CMD_LIST_USE
with respective bits cleared in `command_specific_data`.

The driver MUST handle a command error with a reserved `status`
value in the same way as `status` set to VIRTIO_ADMIN_STATUS_EINVAL
(except possibly for different error reporting/diagnostic messages).

The driver MUST handle a command error with a reserved
`status_qualifier` value in the same way as
`status_qualifier` set to
VIRTIO_ADMIN_STATUS_Q_INVALID_COMMAND (except possibly for
different error reporting/diagnostic messages).

When sending commands with the SR-IOV group type,
the driver specify a value for `group_member_id`
between 1 and `NumVFs` inclusive,
the driver MUST also make sure that as long as any such command
is outstanding, `VF Migration Capable` is clear and
`VF Enable` is set;
`NumVFs`, `VF Migration Capable`  and
`VF Enable` refer to registers within the SR-IOV Extended
Capability as specified by {ref}`[PCIe] <intro:pcie>`.

[^fn1]: Even though some group types only support
    			specific transports, group type identifiers
    			are global rather than transport-specific -
    			a flood of new group types is not expected.

[^fn2]: The term "administration" is intended to be interpreted
    widely to include any kind of control. See specific commands
    for detail.

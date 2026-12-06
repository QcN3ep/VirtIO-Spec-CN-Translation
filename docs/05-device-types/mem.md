(sec:device-types-memory-device)=
# Memory Device

The virtio memory device provides and manages a memory region in guest
physical address space.  This memory region is partitioned into memory
blocks of fixed size that can either be in the state plugged or unplugged.
Once plugged, a memory block can be used like ordinary RAM.  The driver
selects memory blocks to (un)plug and requests the device to perform the
(un)plug.

The device requests the driver to plug a certain amount of memory, by
setting the `requested_size` in the device configuration, which can
change at runtime.  It is up to the device driver to fulfill this request
by (un)plugging memory blocks.  Once the `plugged_size` is greater or
equal to the `requested_size`, requests to plug memory blocks will be
rejected by the device.

The device-managed memory region is split into two parts, the usable region
and the unusable region.  All memory blocks in the unusable region are
unplugged and requests to plug them will be rejected.  The device will grow
the usable region to fit the `requested_size`.  Usually, the usable
region is bigger than the `requested_size` of the device, to give the
driver some flexibility when selecting memory blocks to plug.

On initial start, and after a system reset, all memory blocks are
unplugged.  In corner cases, memory blocks might still be plugged after a
system reset, and the driver usually requests to unplug all memory while
initializing, before starting to select memory blocks to plug.

The device-managed memory region is not exposed as RAM via other firmware
/ hw interfaces (e.g., e820 on x86).  The driver is responsible for
deciding how plugged memory blocks will be used.  A common use case is to
expose plugged memory blocks to the operating system as system RAM,
available for the page allocator.

Some platforms provide memory properties for system RAM that are usually
queried and modified using special CPU instructions. Memory properties might
be implicitly queried or modified on memory access. Memory properties can
include advanced memory protection, access and change indication, or memory
usage indication relevant in virtualized environments. [^fn1] The device
provides the exact same properties with the exact same semantics for
plugged device memory as available for comparable RAM in the same configuration.

(sec:device-types-memory-device-device-id)=
## Device ID

24

(sec:device-types-memory-device-virtqueues)=
## Virtqueues

0
: guest-request

(sec:device-types-memory-device-feature-bits)=
## Feature bits

VIRTIO_MEM_F_ACPI_PXM (0)
: The field `node_id` in the device
  configuration is valid and corresponds to an ACPI PXM.

VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE (1)
: The driver is not allowed to
  access unplugged memory. [^fn2]

VIRTIO_MEM_F_PERSISTENT_SUSPEND (2)
: The driver can allow the guest
  to enter suspended state (deep sleep, suspend-to-RAM).

(sec:device-types-memory-device-device-configuration-layout)=
## Device configuration layout

All fields of this configuration are always available and read-only for the
driver.

```c
struct virtio_mem_config {
  le64 block_size;
  le16 node_id;
  le8 padding[6];
  le64 addr;
  le64 region_size;
  le64 usable_region_size;
  le64 plugged_size;
  le64 requested_size;
};
```

`block_size`
: is the size and the alignment in bytes of a
  memory block.  Cannot change.

`node_id`
: has no meaning without VIRTIO_MEM_F_ACPI_PXM.  With
  VIRTIO_MEM_F_ACPI_PXM, this field is valid and corresponds to an ACPI PXM.
  Cannot change.

`padding`
: has no meaning and is reserved for future use.

`addr`
: is the guest physical address of the start of the
  device-managed memory region in bytes.  Cannot change.

`region_size`
: is the size of device-managed memory region in
  bytes.  Cannot change.

`usable_region_size`
: is the size of the usable device-managed
  memory region.  Can grow up to `region_size`.  Can only shrink due to
  VIRTIO_MEM_REQ_UNPLUG_ALL requests.

`plugged_size`
: is the amount of plugged memory in bytes within
  the usable device-managed memory region.

`requested_size`
: is the requested amount of plugged memory
  within the usable device-managed memory region.

(drivernormative:device-types-memory-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device configuration layout

The driver MUST NOT write to device configuration fields.

The driver MUST ignore the value of `padding`.

The driver MUST ignore the value of `node_id` without
VIRTIO_MEM_F_ACPI_PXM.

(devicenormative:device-types-memory-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device configuration layout

The device MAY change `usable_region_size` and
`requested_size`.

The device MUST NOT change `block_size`, `node_id`,
`addr`, and `region_size`, except during a system reset.

The device MUST change `plugged_size` to reflect the size of plugged
memory blocks.

The device MUST set `usable_region_size` to `requested_size` or
greater.

The device MUST set `block_size` to a power of two.

The device MUST set `addr`, `region_size`,
`usable_region_size`, `plugged_size`, `requested_size` to
multiples of `block_size`.

The device MUST set `region_size` to 0 or greater.

The device MUST NOT shrink `usable_region_size`, except when
processing an UNPLUG ALL request, or during a system reset.

The device MUST send a configuration update notification when changing
`usable_region_size` or `requested_size`, except when
processing an UNPLUG ALL request.

The device SHOULD NOT send a configuration update notification when
changing `plugged_size`.

The device MAY send a configuration update notification even if nothing
changed.

(device-types-memory-device-device-initialization)=
## Device Initialization

On initialization, the driver first discovers the device's virtqueues.  It
then reads the device configuration.

In case the driver detects that the device still has memory plugged
(`plugged_size` in the device configuration is greater than 0), the
driver will either try to re-initialize by issuing STATE requests, or try
to unplug all memory before continuing.  Special handling might be
necessary in case some plugged memory might still be relevant (e.g., system
dump, memory still in use after unloading the driver).

(drivernormative:device-types-memory-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Initialization

The driver SHOULD accept VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE if it is
offered and the driver supports it.

The driver SHOULD issue UNPLUG ALL requests until successful if the device
still has memory plugged and the plugged memory is not in use.

(devicenormative:device-types-memory-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Initialization

A device MAY fail to operate further if VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE
is not accepted.

The device MUST NOT change the state of memory blocks during device reset.

The device MUST NOT modify memory or memory properties of plugged memory
blocks during device reset.

The device SHOULD offer VIRTIO_MEM_F_PERSISTENT_SUSPEND if the platform
supports suspending (deep sleep, suspend-to-RAM) with plugged memory blocks.

(sec:device-types-memory-device-device-operation)=
## Device Operation

The device notifies the driver about the amount of memory the device wants
the driver to consume via the device.  These resize requests from the
device are communciated via the `requested_size` in the device
configuration.  The driver will react by requesting to (un)plug specific
memory blocks, to make the `plugged_size` match the
`requested_size` as close as possible.

The driver sends requests to the device on the guest-request virtqueue,
notifies the device, and waits for the device to respond.  Requests have a
common header, defining the request type, followed by request-specific
data.  All requests are 24 bytes long and have the layout:

```c
struct virtio_mem_req {
  le16 type;
  le16 padding[3];

  union {
    struct virtio_mem_req_plug plug;
    struct virtio_mem_req_unplug unplug;
    struct virtio_mem_req_state state;
  } u;
}
```

Possible request types are:

```c
#define VIRTIO_MEM_REQ_PLUG            0
#define VIRTIO_MEM_REQ_UNPLUG          1
#define VIRTIO_MEM_REQ_UNPLUG_ALL      2
#define VIRTIO_MEM_REQ_STATE           3
```

Responses have a common header, defining the response type, followed by
request-specific data.  All responses are 10 bytes long and have the layout:

```c
struct virtio_mem_resp {
  le16 type;
  le16 padding[3];

  union {
    struct virtio_mem_resp_state state;
  } u;
}
```

Possible response types, in general, are:

```c
#define VIRTIO_MEM_RESP_ACK            0
#define VIRTIO_MEM_RESP_NACK           1
#define VIRTIO_MEM_RESP_BUSY           2
#define VIRTIO_MEM_RESP_ERROR          3
```

(drivernormative:device-types-memory-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Operation

The driver MUST NOT write memory or modify memory properties of
unplugged memory blocks.

The driver MUST NOT read memory or query memory properties of unplugged memory
blocks outside `usable_region_size`.

The driver MUST NOT read memory or query memory properties of unplugged memory
blocks inside `usable_region_size` via DMA.

If VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE has not been negotiated, the driver
SHOULD NOT read memory or query memory properties of unplugged memory blocks
inside `usable_region_size` via the CPU.

If VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE has been negotiated, the driver
MUST NOT read memory or query memory properties of unplugged memory blocks.

The driver MUST NOT request unplug of memory blocks while corresponding memory
or memory properties are still in use.

The driver SHOULD initialize memory blocks after plugging them, the content
is undefined.

The driver SHOULD react to resize requests from the device
(`requested_size` in the device configuration changed) by
(un)plugging memory blocks.

The driver SHOULD only plug memory blocks it can actually use.

The driver MAY not reach the requested size (`requested_size` in the
device configuration), for example, because it cannot free up any plugged
memory blocks to unplug them, or it would not be able to make use of
unplugged memory blocks after plugging them (e.g., alignment).

If VIRTIO_MEM_F_PERSISTENT_SUSPEND has not been negotiated, the driver MUST NOT
allow the guest to enter a suspended state (deep sleep, suspend-to-RAM).

(devicenormative:device-types-memory-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Operation

The device MUST provide the exact same memory properties with the exact same
semantics for device memory the platform provides in the same configuration for
comparable RAM.

The device MAY modify memory of unplugged memory blocks or reset memory
properties of such memory blocks to platform defaults at any time.

The device MUST NOT modify memory or memory properties of plugged memory
blocks.

The device MUST allow the driver to read and write memory and to query
and modify memory attributes of plugged memory blocks.

If VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE has not been negotiated, the device
MUST allow the driver to read memory and to query memory properties of
unplugged memory blocks inside `usable_region_size` via the CPU.
[^fn3]

The device MAY change the state of memory blocks during system resets.

The device SHOULD unplug all memory blocks during system resets.

If VIRTIO_MEM_F_PERSISTENT_SUSPEND has been negotiated, the device MUST NOT not
change the state of memory blocks when suspending or when waking up from
suspended state (deep sleep, suspend-to-RAM).

(sec:device-types-memory-device-device-operation-plug-request)=
### PLUG request

Request to plug consecutive memory blocks that are currently unplugged.

The request-specific data in a PLUG request has the format:

```c
struct virtio_mem_req_plug {
  le64 addr;
  le16 nb_blocks;
  le16 padding[3];
}
```

`addr` is the guest physical address of the first memory block.
`nb_blocks` is the number of consecutive memory blocks

Responses don't have request-specific data defined.

(drivernormative:device-types-memory-device-device-operation-plug-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: PLUG request

The driver MUST ignore anything except the response type in a response.

(devicenormative:device-types-memory-device-device-operation-plug-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: PLUG request

The device MUST ignore anything except the request type and the
request-specific data in a request.

The device MUST ignore the `padding` in the request-specific data in
a request.

The device MUST reject requests with VIRTIO_MEM_RESP_ERROR if `addr`
is not aligned to the `block_size` in the device configuration, if
`nb_blocks` is not greater than 0, or if any memory block outside of
the usable device-managed memory region is covered by the request.

The device MUST reject requests with VIRTIO_MEM_RESP_ERROR if any memory
block covered by the request is already plugged.

The device MAY reject requests with VIRTIO_MEM_RESP_BUSY if the request can
currently not be processed.

The device MUST acknowledge requests with VIRTIO_MEM_RESP_ACK in case all
memory blocks were successfully plugged.  The device MUST reflect the
change in the device configuration `plugged_size`.

(sec:device-types-memory-device-device-operation-unplug-request)=
### UNPLUG request

Request to unplug consecutive memory blocks that are currently plugged.

The request-specific data in an UNPLUG request has the format:

```c
struct virtio_mem_req_unplug {
  le64 addr;
  le16 nb_blocks;
  le16 padding[3];
}
```

`addr` is the guest physical address of the first memory block.
`nb_blocks` is the number of consecutive memory blocks

Responses don't have request-specific data defined.

(drivernormative:device-types-memory-device-device-operation-unplug-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: UNPLUG request

The driver MUST ignore anything except the response type in a response.

(devicenormative:device-types-memory-device-device-operation-unplug-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: UNPLUG request

The device MUST ignore anything except the request type and the
request-specific data in a request.

The device MUST ignore the `padding` in the request-specific data in
a request.

The device MUST reject requests with VIRTIO_MEM_RESP_ERROR if `addr`
is not aligned to the `block_size` in the device configuration, if
`nb_blocks` is not greater than 0, or if any memory block outside of
the usable device-managed memory region is covered by the request.

The device MUST reject requests with VIRTIO_MEM_RESP_ERROR if any memory
block covered by the request is already unplugged.

The device MAY reject requests with VIRTIO_MEM_RESP_BUSY if the request can
currently not be processed.

The device MUST acknowledge requests with VIRTIO_MEM_RESP_ACK in case all
memory blocks were successfully unplugged.  The device MUST reflect the
change in the device configuration `plugged_size`.

(sec:device-types-memory-device-device-operation-unplug-all-request)=
### UNPLUG ALL request

Request to unplug all memory blocks the device has currently plugged.  If
successful, the `plugged_size` in the device configuration will be 0
and `usable_region_size` might have changed.

Requests don't have request-specific data defined, only the request type is
relevant.  Responses don't have request-specific data defined, only the
response type is relevant.

(drivernormative:device-types-memory-device-device-operation-unplug-all-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: UNPLUG request

The driver MUST ignore any data in a response except the response type.

(devicenormative:device-types-memory-device-device-operation-unplug-all-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: UNPLUG request

The device MUST ignore any data in a request except the request type.

The device MUST ignore the `padding` in the request-specific data in
a request.

The device MAY reject requests with VIRTIO_MEM_RESP_BUSY if the request can
currently not be processed.

The device MUST acknowledge requests with VIRTIO_MEM_RESP_ACK in case all
memory blocks were successfully unplugged.

The device MUST set `plugged_size` to 0 in case the request is
acknowledged with VIRTIO_MEM_RESP_ACK.

The device MAY modify `usable_region_size` before responding with
VIRTIO_MEM_RESP_ACK.

(sec:device-types-memory-device-device-operation-state-request)=
### STATE request

Request the state (plugged, unplugged, mixed) of consecutive memory blocks.

The request-specific data in a STATE request has the format:

```c
struct virtio_mem_req_state {
  le64 addr;
  le16 nb_blocks;
  le16 padding[3];
};
```

`addr` is the guest physical address of the first memory block.
`nb_blocks` is the number of consecutive memory blocks.

The request-specific data in a STATE response has the format:

```c
struct virtio_mem_resp_state {
  le16 type;
};
```

Whereby `type` defines one of three different state types:

```c
#define VIRTIO_MEM_STATE_PLUGGED        0
#define VIRTIO_MEM_STATE_UNPLUGGED      1
#define VIRTIO_MEM_STATE_MIXED          2
```

(drivernormative:device-types-memory-device-device-operation-state-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: STATE request

The driver MUST ignore anything except the response type and the
request-specific data in a response.

The driver MUST ignore the request-specific data in a response in case the
response type is not VIRTIO_MEM_RESP_ACK.

(devicenormative:device-types-memory-device-device-operation-state-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: STATE request

The device MUST ignore anything except the request type and the
request-specific data in a request.

The device MUST ignore the `padding` in the request-specific data in
a request.

The device MUST reject requests with VIRTIO_MEM_RESP_ERROR if `addr`
is not aligned to the `block_size` in the device configuration, if
`nb_blocks` is not greater than 0, or if any memory block outside of
the usable device-managed memory region is covered by the request.

The device MUST acknowledge requests with VIRTIO_MEM_RESP_ACK, supplying
the state of the memory blocks.

The device MUST set the state type in the response to
VIRTIO_MEM_STATE_PLUGGED if all requested memory blocks are plugged.  The
device MUST set the state type in the response to
VIRTIO_MEM_STATE_UNPLUGGED if all requested memory blocks are unplugged.
Otherwise, the device MUST set state type in the response to
VIRTIO_MEM_STATE_MIXED.

[^fn1]: For example,
    s390x provides storage keys for each 4 KiB page and may, depending on the
    configuration, provide storage attributes for each 4 KiB page.

[^fn2]: On platforms with memory properties that
    might get modified implicitly on memory access, this feature is expected to
    be offered by the device.

[^fn3]: To allow for simplified dumping of memory. The CPU is expected to
    copy such memory to another location before starting DMA.

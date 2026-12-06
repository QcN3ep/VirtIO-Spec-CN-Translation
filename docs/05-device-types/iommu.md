(sec:device-types-iommu-device)=
# IOMMU device

The virtio-iommu device manages Direct Memory Access (DMA) from one or
more endpoints. It may act both as a proxy for physical IOMMUs managing
devices assigned to the guest, and as virtual IOMMU managing emulated and
paravirtualized devices.

The driver first discovers endpoints managed by the virtio-iommu device
using platform specific mechanisms. It then sends requests to create
virtual address spaces and virtual-to-physical mappings for these
endpoints. In its simplest form, the virtio-iommu supports four request
types:

1. Create a domain and attach an endpoint to it.

     `attach(endpoint = 0x8, domain = 1)`

2. Create a mapping between a range of guest-virtual and guest-physical
     address.

     `map(domain = 1, virt_start = 0x1000, virt_end = 0x1fff, phys = 0xa000, flags = READ)`

     Endpoint 0x8, for example a hardware PCI endpoint with BDF 00:01.0, can
     now read at addresses 0x1000-0x1fff. These accesses are translated
     into system-physical addresses by the IOMMU.

3. Remove the mapping.

     `unmap(domain = 1, virt_start = 0x1000, virt_end = 0x1fff)`

     Any access to addresses 0x1000-0x1fff by endpoint 0x8 would now be
     rejected.

4. Detach the device and remove the domain.

     `detach(endpoint = 0x8, domain = 1)`

(sec:device-types-iommu-device-device-id)=
## Device ID

23

(sec:device-types-iommu-device-virtqueues)=
## Virtqueues

0
: requestq

1
: eventq

(sec:device-types-iommu-device-feature-bits)=
## Feature bits

VIRTIO_IOMMU_F_INPUT_RANGE (0)
: Available range of virtual addresses is described in
      `input_range`.

VIRTIO_IOMMU_F_DOMAIN_RANGE (1)
: The number of domains supported is described in `domain_range`.

VIRTIO_IOMMU_F_MAP_UNMAP (2)
: Map and unmap requests are available.[^fn1]

VIRTIO_IOMMU_F_BYPASS (3)
: Endpoints that are not attached to a domain are in bypass mode.

VIRTIO_IOMMU_F_PROBE (4)
: The PROBE request is available.

VIRTIO_IOMMU_F_MMIO (5)
: The VIRTIO_IOMMU_MAP_F_MMIO flag is available.

VIRTIO_IOMMU_F_BYPASS_CONFIG (6)
: Field `bypass` of struct virtio_iommu_config determines
    whether endpoints that are not attached to a domain are in
    bypass mode. Flag VIRTIO_IOMMU_ATTACH_F_BYPASS determines
    whether endpoints that are attached to a domain are in bypass
    mode.

(drivernormative:device-types-iommu-device-feature-bits)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Feature bits

The driver SHOULD accept any of the VIRTIO_IOMMU_F_INPUT_RANGE,
VIRTIO_IOMMU_F_DOMAIN_RANGE and VIRTIO_IOMMU_F_PROBE feature bits if
offered by the device.

(devicenormative:device-types-iommu-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Feature bits

The device SHOULD offer feature bit VIRTIO_IOMMU_F_MAP_UNMAP.

The VIRTIO_IOMMU_F_BYPASS_CONFIG feature supersedes
VIRTIO_IOMMU_F_BYPASS. New devices SHOULD NOT offer
VIRTIO_IOMMU_F_BYPASS. Devices SHOULD NOT offer both
VIRTIO_IOMMU_F_BYPASS and VIRTIO_IOMMU_F_BYPASS_CONFIG.

(sec:device-types-iommu-device-device-configuration-layout)=
## Device configuration layout

The `page_size_mask` field is always present. Availability of the
others all depend on feature bits described in
{numref}`{number} <sec:device-types-iommu-device-feature-bits>`.

```c
struct virtio_iommu_config {
  le64 page_size_mask;
  struct virtio_iommu_range_64 {
    le64 start;
    le64 end;
  } input_range;
  struct virtio_iommu_range_32 {
    le32 start;
    le32 end;
  } domain_range;
  le32 probe_size;
  u8 bypass;
  u8 reserved[3];
};
```

(drivernormative:device-types-iommu-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device configuration layout

When the VIRTIO_IOMMU_F_BYPASS_CONFIG feature is negotiated, the
driver MAY write to `bypass`. The driver MUST NOT write to
any other device configuration field.

The driver MUST NOT write a value different than 0 or 1 to
`bypass`. The driver SHOULD ignore bits 1-7 of
`bypass`.

(devicenormative:device-types-iommu-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device configuration layout

The device MUST set at least one bit in `page_size_mask`, describing
the page granularity. The device MAY set more than one bit in
`page_size_mask`.

If the device offers the VIRTIO_IOMMU_F_BYPASS_CONFIG feature, it
MAY initialize the `bypass` field to 1. Field
`bypass` SHOULD NOT change on device reset, but SHOULD be
restored to its initial value on system reset.

The device MUST NOT present a value different than 0 or 1 in
`bypass`.

(sec:device-types-iommu-device-device-initialization)=
## Device initialization

When the device is reset, endpoints are not attached to any domain.

Future devices might support more modes of operation besides MAP/UNMAP.
Drivers verify that devices set VIRTIO_IOMMU_F_MAP_UNMAP and fail
gracefully if they don't.

(drivernormative:device-types-iommu-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Initialization

The driver MUST NOT negotiate VIRTIO_IOMMU_F_MAP_UNMAP if it is incapable
of sending VIRTIO_IOMMU_T_MAP and VIRTIO_IOMMU_T_UNMAP requests.

If the VIRTIO_IOMMU_F_PROBE feature is negotiated, the driver SHOULD send a
VIRTIO_IOMMU_T_PROBE request for each endpoint before attaching the
endpoint to a domain.

(sec:device-types-iommu-device-device-operations)=
## Device operations

Driver send requests on the request virtqueue, notifies the device and
waits for the device to return the request with a status in the used ring.
All requests are split in two parts: one device-readable, one device-
writable.

```c
struct virtio_iommu_req_head {
  u8   type;
  u8   reserved[3];
};

struct virtio_iommu_req_tail {
  u8   status;
  u8   reserved[3];
};
```

Type may be one of:

```c
#define VIRTIO_IOMMU_T_ATTACH     1
#define VIRTIO_IOMMU_T_DETACH     2
#define VIRTIO_IOMMU_T_MAP        3
#define VIRTIO_IOMMU_T_UNMAP      4
#define VIRTIO_IOMMU_T_PROBE      5
```

A few general-purpose status codes are defined here.

```c
/* All good! Carry on. */
#define VIRTIO_IOMMU_S_OK         0
/* Virtio communication error */
#define VIRTIO_IOMMU_S_IOERR      1
/* Unsupported request */
#define VIRTIO_IOMMU_S_UNSUPP     2
/* Internal device error */
#define VIRTIO_IOMMU_S_DEVERR     3
/* Invalid parameters */
#define VIRTIO_IOMMU_S_INVAL      4
/* Out-of-range parameters */
#define VIRTIO_IOMMU_S_RANGE      5
/* Entry not found */
#define VIRTIO_IOMMU_S_NOENT      6
/* Bad address */
#define VIRTIO_IOMMU_S_FAULT      7
/* Insufficient resources */
#define VIRTIO_IOMMU_S_NOMEM      8
```

When the device fails to parse a request, for instance if a request is too
small for its type and the device cannot find the tail, then it is unable
to set `status`. In that case, it returns the buffers without
writing to them.

Range limits of some request fields are described in the device
configuration:

- `page_size_mask` contains the bitmask of all page sizes that
    can be mapped. The least significant bit set defines the page
    granularity of IOMMU mappings.

    The smallest page granularity supported by the IOMMU is one byte. It is
    legal for the driver to map one byte at a time if bit 0 of
    `page_size_mask` is set.

    Other bits in `page_size_mask` are hints and describe larger page
    sizes that the IOMMU device handles efficiently. For example, when the
    device stores mappings using a page table tree, it may be able to
    describe large mappings using a few leaf entries in intermediate tables,
    rather than using lots of entries in the last level of the tree.
    Creating mappings aligned on large page sizes can improve performance
    since they require fewer page table and TLB entries.

- If the VIRTIO_IOMMU_F_DOMAIN_RANGE feature is offered,
    `domain_range` describes the values supported in a `domain`
    field. If the feature is not offered, any `domain` value is valid.

- If the VIRTIO_IOMMU_F_INPUT_RANGE feature is offered,
    `input_range` contains the virtual address range that the IOMMU is
    able to translate. Any mapping request to virtual addresses outside of
    this range fails.

    If the feature is not offered, virtual mappings span over the whole
    64-bit address space (`start = 0, end = 0xffffffff ffffffff`)

An endpoint is in bypass mode if:

- the VIRTIO_IOMMU_F_BYPASS_CONFIG feature is offered and:

  - config field `bypass` is 1 and the endpoint is
            not attached to a domain. This applies even if the driver
            does not accept the VIRTIO_IOMMU_F_BYPASS_CONFIG feature
            and the device initializes field `bypass` to 1.

            or

  - the endpoint is attached to a domain with
            VIRTIO_IOMMU_ATTACH_F_BYPASS.

    or

- the VIRTIO_IOMMU_F_BYPASS feature is negotiated and the
      endpoint is not attached to a domain.

All accesses from an endpoint in bypass mode are allowed and
translated by the IOMMU using the identity function.

(drivernormative:device-types-iommu-device-device-operations)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device operations

The driver SHOULD set field `reserved` of struct
virtio_iommu_req_head to zero and MUST ignore field `reserved` of
struct virtio_iommu_req_tail.

When a device uses a buffer without having written to it (i.e.
used length is zero), the driver SHOULD interpret it as a request failure.

If the VIRTIO_IOMMU_F_INPUT_RANGE feature is negotiated, the driver MUST
NOT send requests with `virt_start` less than
`input_range.start` or `virt_end` greater than
`input_range.end`.

If the VIRTIO_IOMMU_F_DOMAIN_RANGE feature is negotiated, the driver MUST
NOT send requests with `domain` less than `domain_range.start`
or greater than `domain_range.end`.

(devicenormative:device-types-iommu-device-device-operations)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device operations

The device SHOULD set `status` to VIRTIO_IOMMU_S_OK if a request
succeeds.

If a request `type` is not recognized, the device SHOULD NOT write
the buffer and SHOULD set the used length to zero.

The device MUST ignore field `reserved` of struct
virtio_iommu_req_head and SHOULD set field `reserved` of struct
virtio_iommu_req_tail to zero.

The device SHOULD NOT let unattached endpoints that are not in
bypass mode access the guest-physical address space.

(sec:device-types-iommu-device-device-operations-attach-request)=
### ATTACH request

```c
struct virtio_iommu_req_attach {
  struct virtio_iommu_req_head head;
  le32 domain;
  le32 endpoint;
  le32 flags;
  u8   reserved[4];
  struct virtio_iommu_req_tail tail;
};

#define VIRTIO_IOMMU_ATTACH_F_BYPASS  (1 << 0)
```

Attach an endpoint to a domain. `domain` uniquely identifies a
domain within the virtio-iommu device. If the domain doesn't exist in the
device, it is created. Semantics of the `endpoint` identifier are
platform specific, but the following rules apply:

- The endpoint ID uniquely identifies an endpoint from the
    virtio-iommu point of view. Multiple endpoints whose DMA transactions
    are not translated by the same virtio-iommu device can have the same
    endpoint ID. Endpoints whose DMA transactions may be translated by the
    same virtio-iommu device have different endpoint IDs.

- On some platforms, it might not be possible to completely isolate
    two endpoints from each other. For example on a conventional PCI bus,
    endpoints can snoop DMA transactions from other endpoints on the same
    bus. Such limitations need to be communicated in a platform specific
    way.

Multiple endpoints can be attached to the same domain. An endpoint can be
attached to a single domain at a time. Endpoints attached to different
domains are isolated from each other.

When the VIRTIO_IOMMU_F_BYPASS_CONFIG is negotiated, the driver
can set the VIRTIO_IOMMU_ATTACH_F_BYPASS flag to create a bypass
domain. Endpoints attached to this domain are in bypass mode.

(drivernormative:device-types-iommu-device-device-operations-attach-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: ATTACH request

The driver SHOULD set `reserved` to zero.

The driver SHOULD ensure that endpoints that cannot be isolated from each
other are attached to the same domain.

If the domain already exists and is a bypass domain, the driver
SHOULD set the VIRTIO_IOMMU_ATTACH_F_BYPASS flag. If the domain
exists and is not a bypass domain, the driver SHOULD NOT set the
VIRTIO_IOMMU_ATTACH_F_BYPASS flag.

(devicenormative:device-types-iommu-device-device-operations-attach-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: ATTACH request

If the `reserved` field of an ATTACH request is not zero, the device
MUST reject the request and set `status` to VIRTIO_IOMMU_S_INVAL.

If the device does not recognize a `flags` bit, it MUST
reject the request and set `status` to
VIRTIO_IOMMU_S_INVAL.

If the endpoint identified by `endpoint` doesn't exist, the device
MUST reject the request and set `status` to VIRTIO_IOMMU_S_NOENT.

If another endpoint is already attached to the domain identified by
`domain`, then the device MAY attach the endpoint identified by
`endpoint` to the domain. If it cannot do so, the device MUST reject
the request and set `status` to VIRTIO_IOMMU_S_UNSUPP.

If the domain already exists and the VIRTIO_IOMMU_ATTACH_F_BYPASS
flag is not consistent with that domain, the device SHOULD reject
the request and set `status` to VIRTIO_IOMMU_S_INVAL.

If the endpoint identified by `endpoint` is already attached to
another domain, then the device SHOULD first detach it from that domain
and attach it to the one identified by `domain`. In that case the
device SHOULD behave as if the driver issued a DETACH request with this
`endpoint`, followed by the ATTACH request. If the device cannot do
so, it MUST reject the request and set `status` to
VIRTIO_IOMMU_S_UNSUPP.

If properties of the endpoint (obtained with a PROBE request) are
compatible with properties of other endpoints already attached to the
requested domain, then the device SHOULD attach the endpoint. Otherwise
the device SHOULD reject the request and set `status` to
VIRTIO_IOMMU_S_UNSUPP.

A device that does not reject the request MUST attach the endpoint.

### DETACH request

```c
struct virtio_iommu_req_detach {
  struct virtio_iommu_req_head head;
  le32 domain;
  le32 endpoint;
  u8   reserved[8];
  struct virtio_iommu_req_tail tail;
};
```

Detach an endpoint from a domain. When this request completes,
the endpoint cannot access any mapping from that domain anymore.
However the endpoint may then be in bypass mode and access the
guest-physical address space.

After all endpoints have been successfully detached from a domain, it
ceases to exist and its ID can be reused by the driver for another domain.

(drivernormative:device-types-iommu-device-device-operations-detach-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: DETACH request

The driver SHOULD set `reserved` to zero.

(devicenormative:device-types-iommu-device-device-operations-detach-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: DETACH request

The device MUST ignore `reserved`.

If the endpoint identified by `endpoint` doesn't exist, then the
device MUST reject the request and set `status` to
VIRTIO_IOMMU_S_NOENT.

If the domain identified by `domain` doesn't exist, or if the
endpoint identified by `endpoint` isn't attached to this domain,
then the device MAY set the request `status` to
VIRTIO_IOMMU_S_INVAL.

The device MUST ensure that after being detached from a domain, the
endpoint cannot access any mapping from that domain.

(sec:device-types-iommu-device-device-operations-map-request)=
### MAP request

```c
struct virtio_iommu_req_map {
  struct virtio_iommu_req_head head;
  le32  domain;
  le64  virt_start;
  le64  virt_end;
  le64  phys_start;
  le32  flags;
  struct virtio_iommu_req_tail tail;
};

/* Read access is allowed */
#define VIRTIO_IOMMU_MAP_F_READ   (1 << 0)
/* Write access is allowed */
#define VIRTIO_IOMMU_MAP_F_WRITE  (1 << 1)
/* Accesses are to memory-mapped I/O device */
#define VIRTIO_IOMMU_MAP_F_MMIO   (1 << 2)
```

Map a range of virtually-contiguous addresses to a range of
physically-contiguous addresses of the same size. After the request
succeeds, all endpoints attached to this domain can access memory in the
range `[virt_start; virt_end]` (inclusive). For example, if an endpoint
accesses address `VA` ∈ `[virt_start; virt_end]`, the device (or the
physical IOMMU) translates the address: `PA = VA - virt_start +
phys_start`. If the access parameters are compatible with `flags`
(for instance, the access is write and `flags` are
VIRTIO_IOMMU_MAP_F_READ | VIRTIO_IOMMU_MAP_F_WRITE) then the IOMMU allows
the access to reach `PA`.

The range defined by `virt_start` and `virt_end` should be
within the limits specified by `input_range`. Given `phys_end =
phys_start + virt_end - virt_start`, the range defined by
`phys_start` and phys_end should be within the guest-physical
address space. This includes upper and lower limits, as well as any
carving of guest-physical addresses for use by the host. Guest physical
boundaries are set by the host in a platform specific way.

Availability and allowed combinations of `flags` depend on the
underlying IOMMU architectures. VIRTIO_IOMMU_MAP_F_READ and
VIRTIO_IOMMU_MAP_F_WRITE are usually implemented, although READ is
sometimes implied by WRITE. In addition combinations such as "WRITE and
not READ" might not be supported.

The VIRTIO_IOMMU_MAP_F_MMIO flag is a memory type rather than a protection
flag. It is only available when the VIRTIO_IOMMU_F_MMIO feature has been
negotiated. Accesses to the mapping are not speculated, buffered, cached,
split into multiple accesses or combined with other accesses. It may be
used, for example, to map Message Signaled Interrupt doorbells when a
VIRTIO_IOMMU_RESV_MEM_T_MSI region isn't available. To trigger interrupts
the endpoint performs a direct memory write to another peripheral, the IRQ
chip.

This request is only available when VIRTIO_IOMMU_F_MAP_UNMAP has been
negotiated.

(drivernormative:device-types-iommu-device-device-operations-map-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: MAP request

The driver SHOULD set undefined `flags` bits to zero.

The driver SHOULD NOT send MAP requests on a bypass domain.

`virt_end` MUST be strictly greater than `virt_start`.

The driver SHOULD set the VIRTIO_IOMMU_MAP_F_MMIO flag when the physical
range corresponds to memory-mapped device registers. The physical range
SHOULD have a single memory type: either normal memory or memory-mapped
I/O.

If it intends to allow read accesses from endpoints attached to
the domain, the driver MUST set the VIRTIO_IOMMU_MAP_F_READ flag.

If the VIRTIO_IOMMU_F_MMIO feature isn't negotiated, the driver MUST NOT
use the VIRTIO_IOMMU_MAP_F_MMIO flag.

(devicenormative:device-types-iommu-device-device-operations-map-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: MAP request

If `virt_start`, `phys_start` or (`virt_end` + 1) is
not aligned on the page granularity, the device SHOULD reject the request
and set `status` to VIRTIO_IOMMU_S_RANGE.

If a mapping already exists in the requested range, the device SHOULD
reject the request and set `status` to VIRTIO_IOMMU_S_INVAL.

If the device doesn't recognize a `flags` bit, it MUST reject the
request and set `status` to VIRTIO_IOMMU_S_INVAL.

If `domain` does not exist, the device SHOULD reject the request and
set `status` to VIRTIO_IOMMU_S_NOENT.

If the domain is a bypass domain, the device SHOULD reject the
request and set `status` to VIRTIO_IOMMU_S_INVAL.

The device MUST NOT allow writes to a range mapped without the
VIRTIO_IOMMU_MAP_F_WRITE flag. However, if the underlying architecture
does not support write-only mappings, the device MAY allow reads to a
range mapped with VIRTIO_IOMMU_MAP_F_WRITE but not
VIRTIO_IOMMU_MAP_F_READ.

(sec:device-types-iommu-device-device-operations-unmap-request)=
### UNMAP request

```c
struct virtio_iommu_req_unmap {
  struct virtio_iommu_req_head head;
  le32  domain;
  le64  virt_start;
  le64  virt_end;
  u8    reserved[4];
  struct virtio_iommu_req_tail tail;
};
```

Unmap a range of addresses mapped with VIRTIO_IOMMU_T_MAP. We define here
a mapping as a virtual region created with a single MAP request. All
mappings covered by the range `[virt_start; virt_end]` (inclusive) are
removed.

The semantics of unmapping are specified in {numref}`{number} <drivernormative:device-types-iommu-device-device-operations-unmap-request>` and
{numref}`{number} <devicenormative:device-types-iommu-device-device-operations-unmap-request>`, and illustrated with the following requests, assuming each
example sequence starts with a blank address space. We define two
pseudocode functions `map(virt_start, virt_end) -> mapping` and
`unmap(virt_start, virt_end)`.

```text
(1) unmap(virt_start=0,
          virt_end=4)            -> succeeds, doesn't unmap anything

(2) a = map(virt_start=0,
            virt_end=9);
    unmap(0, 9)                  -> succeeds, unmaps a

(3) a = map(0, 4);
    b = map(5, 9);
    unmap(0, 9)                  -> succeeds, unmaps a and b

(4) a = map(0, 9);
    unmap(0, 4)                  -> fails, doesn't unmap anything

(5) a = map(0, 4);
    b = map(5, 9);
    unmap(0, 4)                  -> succeeds, unmaps a

(6) a = map(0, 4);
    unmap(0, 9)                  -> succeeds, unmaps a

(7) a = map(0, 4);
    b = map(10, 14);
    unmap(0, 14)                 -> succeeds, unmaps a and b
```

As illustrated by example (4), partially removing a mapping isn't
supported.

This request is only available when VIRTIO_IOMMU_F_MAP_UNMAP has been
negotiated.

(drivernormative:device-types-iommu-device-device-operations-unmap-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: UNMAP request

The driver SHOULD set the `reserved` field to zero.

The range, defined by `virt_start` and `virt_end`, SHOULD
cover one or more contiguous mappings created with MAP requests. The range
MAY spill over unmapped virtual addresses.

The first address of a range MUST either be the first address of a mapping
or be outside any mapping. The last address of a range MUST either be the
last address of a mapping or be outside any mapping.

The driver SHOULD NOT send UNMAP requests on a bypass domain.

(devicenormative:device-types-iommu-device-device-operations-unmap-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: UNMAP request

If the `reserved` field of an UNMAP request is not zero, the device
MAY set the request `status` to VIRTIO_IOMMU_S_INVAL, in which case
the device MAY perform the UNMAP operation.

If `domain` does not exist, the device SHOULD set the request
`status` to VIRTIO_IOMMU_S_NOENT.

If the domain is a bypass domain, the device SHOULD reject the
request and set `status` to VIRTIO_IOMMU_S_INVAL.

If a mapping affected by the range is not covered in its entirety by the
range (the UNMAP request would split the mapping), then the device SHOULD
set the request `status` to VIRTIO_IOMMU_S_RANGE, and SHOULD NOT
remove any mapping.

If part of the range or the full range is not covered by an existing
mapping, then the device SHOULD remove all mappings affected by the range
and set the request `status` to VIRTIO_IOMMU_S_OK.

(sec:device-types-iommu-device-device-operations-probe-request)=
### PROBE request

If the VIRTIO_IOMMU_F_PROBE feature bit is present, the driver sends a
VIRTIO_IOMMU_T_PROBE request for each endpoint that the virtio-iommu
device manages. This probe is performed before attaching the endpoint to
a domain.

```c
struct virtio_iommu_req_probe {
  struct virtio_iommu_req_head head;
  /* Device-readable */
  le32  endpoint;
  u8    reserved[64];

  /* Device-writable */
  u8    properties[probe_size];
  struct virtio_iommu_req_tail tail;
};
```

`endpoint`
: has the same meaning as in ATTACH and DETACH
    requests.

`reserved`
: is used as padding, so that future extensions can
    add fields to the device-readable part.

`properties`
: contains a list of properties of the
    `endpoint`, filled by the device. The length of the
    `properties` field is `probe_size` bytes. Each property is
    described with a struct virtio_iommu_probe_property header, which may be
    followed by a value of size `length`.

  ```c
  struct virtio_iommu_probe_property {
    le16 {
      type      : 12;
      reserved  : 4;
    };
    le16  length;
  };
  ```

The driver allocates a buffer for the PROBE request, large enough to
accommodate `probe_size` bytes of `properties`. It writes
`endpoint` and adds the buffer to the request queue. The device
fills the `properties` field with a list of properties for this
endpoint.

The driver parses the first property by reading `type`, then
`length`. If the driver recognizes `type`, it reads and
handles the rest of the property. The driver then reads the next property,
that is located (`length` + 4) bytes after the beginning of the
first one, and so on. The driver parses all properties until it reaches an
empty property (`type` is 0) or the end of `properties`.

Available property types are described in section
{numref}`{number} <sec:device-types-iommu-device-device-operations-probe-properties>`.

(drivernormative:device-types-iommu-device-device-operations-probe-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: PROBE request

The size of `properties` MUST be `probe_size` bytes.

The driver SHOULD set field `reserved` of the PROBE request to zero.

If the driver doesn't recognize the `type` of a property, it SHOULD
ignore the property.

The driver SHOULD NOT deduce the property length from `type`.

The driver MUST ignore a property whose `reserved` field is not
zero.

If the driver ignores a property, it SHOULD continue parsing the list.

(devicenormative:device-types-iommu-device-device-operations-probe-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: PROBE request

The device MUST ignore field `reserved` of a PROBE request.

If the endpoint identified by `endpoint` doesn't exist, then the
device SHOULD reject the request and set `status` to
VIRTIO_IOMMU_S_NOENT.

If the device does not offer the VIRTIO_IOMMU_F_PROBE feature, and if the
driver sends a VIRTIO_IOMMU_T_PROBE request, then the device SHOULD NOT
write the buffer and SHOULD set the used length to zero.

The device SHOULD set field `reserved` of a property to zero.

The device MUST write the size of a property without the struct
virtio_iommu_probe_property header, in bytes, into `length`.

When two properties follow each other, the device MUST put the second
property exactly (`length` + 4) bytes after the beginning of the
first one.

If the `properties` list is smaller than `probe_size`, the
device SHOULD NOT write any property. It SHOULD reject the request and set
`status` to VIRTIO_IOMMU_S_INVAL.

If the device doesn't fill all `probe_size` bytes with properties,
it SHOULD fill the remaining bytes of `properties` with zeroes.

(sec:device-types-iommu-device-device-operations-probe-properties)=
### PROBE properties

```c
#define VIRTIO_IOMMU_PROBE_T_RESV_MEM   1
```

(sec:device-types-iommu-device-device-operations-probe-properties-resvmem)=
#### Property RESV_MEM

The RESV_MEM property describes a chunk of reserved virtual memory. It may
be used by the device to describe virtual address ranges that cannot be
used by the driver, or that are special.

```c
struct virtio_iommu_probe_resv_mem {
  struct virtio_iommu_probe_property head;
  u8    subtype;
  u8    reserved[3];
  le64  start;
  le64  end;
};
```

Fields `start` and `end` describe the range of reserved virtual
addresses. `subtype` may be one of:

VIRTIO_IOMMU_RESV_MEM_T_RESERVED (0)
: These virtual addresses cannot be used in a MAP requests. The region
      is be reserved by the device, for example, if the platform needs to
      setup DMA mappings of its own.

VIRTIO_IOMMU_RESV_MEM_T_MSI (1)
: This region is a doorbell for Message Signaled Interrupts (MSIs). It
      is similar to VIRTIO_IOMMU_RESV_MEM_T_RESERVED, in that the driver
      cannot map virtual addresses described by the property.

      In addition it provides information about MSI doorbells. If the
      endpoint doesn't have a VIRTIO_IOMMU_RESV_MEM_T_MSI property, then the
      driver creates an MMIO mapping to the doorbell of the MSI controller.

(drivernormative:device-types-iommu-device-device-operations-probe-properties-resvmem)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Property RESV_MEM

The driver SHOULD NOT map any virtual address described by a
VIRTIO_IOMMU_RESV_MEM_T_RESERVED or VIRTIO_IOMMU_RESV_MEM_T_MSI property.

The driver MUST ignore `reserved`.

The driver SHOULD treat any `subtype` it doesn't recognize as if it
was VIRTIO_IOMMU_RESV_MEM_T_RESERVED.

(devicenormative:device-types-iommu-device-device-operations-probe-properties-resvmem)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Property RESV_MEM

The device SHOULD set `reserved` to zero.

The device SHOULD NOT present more than one VIRTIO_IOMMU_RESV_MEM_T_MSI
property per endpoint.

The device SHOULD NOT present multiple RESV_MEM properties that overlap
each other for the same endpoint.

The device SHOULD reject a MAP request that overlaps a RESV_MEM region.

The device SHOULD NOT allow accesses from the endpoint to RESV_MEM regions
to affect any other component than the endpoint and the driver.

(sev:device-types-iommu-device-device-operations-fault-reporting)=
### Fault reporting

The device can report translation faults and other significant
asynchronous events on the event virtqueue. The driver initially populates
the queue with device-writeable buffers. When the device needs to report
an event, it fills a buffer and notifies the driver. The driver consumes
the report and adds a new buffer to the virtqueue.

If no buffer is available, the device can either wait for one to be
consumed, or drop the event.

```c
struct virtio_iommu_fault {
  u8    reason;
  u8    reserved[3];
  le32  flags;
  le32  endpoint;
  le32  reserved1;
  le64  address;
};

#define VIRTIO_IOMMU_FAULT_F_READ     (1 << 0)
#define VIRTIO_IOMMU_FAULT_F_WRITE    (1 << 1)
#define VIRTIO_IOMMU_FAULT_F_ADDRESS  (1 << 8)
```

`reason`
: The reason for this report. It may have the
      following values:

  VIRTIO_IOMMU_FAULT_R_UNKNOWN (0)
  : An internal error happened, or
            an error that cannot be described with the following reasons.

  VIRTIO_IOMMU_FAULT_R_DOMAIN (1)
  : The endpoint attempted to
            access `address` without being attached to a domain.

  VIRTIO_IOMMU_FAULT_R_MAPPING (2)
  : The endpoint attempted to
            access `address`, which wasn't mapped in the domain or
            didn't have the correct protection flags.

`flags`
: Information about the fault context.

`endpoint`
: The endpoint causing the fault.

`reserved` and `reserved1`
: Should be zero.

`address`
: If VIRTIO_IOMMU_FAULT_F_ADDRESS is set, the
      address causing the fault.

When the fault is reported by a physical IOMMU, the fault reasons may not
match exactly the reason of the original fault report. The device does its
best to find the closest match.

If the device encounters an internal error that wasn't caused by a
specific endpoint, it is unlikely that the driver would be able to do
anything else than print the fault and stop using the device, so reporting
the fault on the event queue isn't useful. In that case, we recommend
using the DEVICE_NEEDS_RESET status bit.

(drivernormative:device-types-iommu-device-device-operations-fault-reporting)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Fault reporting

If the `reserved` field is not zero, the driver MUST ignore the
fault report.

The driver MUST ignore `reserved1`.

The driver MUST ignore undefined `flags`.

If the driver doesn't recognize `reason`, it SHOULD treat the fault
as if it was VIRTIO_IOMMU_FAULT_R_UNKNOWN.

(devicenormative:device-types-iommu-device-device-operations-fault-reporting)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Fault reporting

The device SHOULD set `reserved` and `reserved1` to zero.

The device SHOULD set undefined `flags` to zero.

The device SHOULD write a valid endpoint ID in `endpoint`.

The device MAY omit setting VIRTIO_IOMMU_FAULT_F_ADDRESS and writing
`address` in any fault report, regardless of the `reason`.

If a buffer is too small to contain the fault report, the
device SHOULD NOT use multiple buffers to describe it. The device MAY fall
back to using an older fault report format that fits in the buffer.

This would happen for example if the device implements a
more recent version of this specification, whose fault report contains
additional fields.

[^fn1]: Future extensions may add
      different modes of operations. At the moment, only
      VIRTIO_IOMMU_F_MAP_UNMAP is supported.

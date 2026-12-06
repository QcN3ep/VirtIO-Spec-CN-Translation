(sec:device-types-pmem-device)=
# PMEM Device

The virtio pmem device is a persistent memory (NVDIMM) device
that provides a virtio based asynchronous flush mechanism. This avoids
the need for a separate page cache in the guest and keeps the page cache
only in the host. Under memory pressure, the host makes use of
efficient memory reclaim decisions for page cache pages of all the
guests. This helps to reduce the memory footprint and fits more guests
in the host system.

The virtio pmem device provides access to byte-addressable persistent
memory. The persistent memory is a directly accessible range of system memory.
Data written to this memory is made persistent by separately sending a
flush command. Writes that have been flushed are preserved across device
reset and power failure.

(sec:device-types-pmem-device-device-id)=
## Device ID

  27

(sec:device-types-pmem-device-virtqueues)=
## Virtqueues

0
: req_vq

(sec:device-types-pmem-device-feature-bits)=
## Feature bits

VIRTIO_PMEM_F_SHMEM_REGION (0)
: The guest physical address range will be
  indicated as a shared memory region.

(sec:device-types-pmem-device-device-configuration-layout)=
## Device configuration layout

```c
struct virtio_pmem_config {
	le64 start;
	le64 size;
};
```

`start`
: contains the physical address of the first byte of the
  persistent memory region, if VIRTIO_PMEM_F_SHMEM_REGION has not been negotiated.

`size`
: contains the length of this address range, if
  VIRTIO_PMEM_F_SHMEM_REGION has not been negotiated.

(sec:device-types-pmem-device-device-initialization)=
## Device Initialization

The device indicates the guest physical address to the driver in one of two ways:

1. As a physical address, using virtio_pmem_config.

2. As a shared memory region.

The driver determines the start address and size of the persistent memory region in preparation for reading or writing data.

The driver initializes req_vq in preparation for making flush requests.

(devicenormative:device-types-pmem-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Initialization

If VIRTIO_PMEM_F_SHMEM_REGION has been negotiated, the device MUST indicate the
guest physical address as a shared memory region. The device MUST use shared
memory region ID 0. The device SHOULD set `start` and `size` to zero.

If VIRTIO_PMEM_F_SHMEM_REGION has not been negotiated, the device MUST indicate
the guest physical address as a physical address. The device MUST set
`start` to the absolute address and `size` to the size of the
address range, in bytes.

(drivernormative:device-types-pmem-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Initialization

If VIRTIO_PMEM_F_SHMEM_REGION has been negotiated, the driver MUST query
shared memory ID 0 for the physical address ranges, and MUST NOT use
`start` or `stop`.

If VIRTIO_PMEM_F_SHMEM_REGION has not been negotiated, the driver MUST read the
physical address ranges from `start` and `stop`.

(sec:device-types-pmem-driver-driver-operation-request-queues)=
## Driver Operations

Requests have the following format:

```c
struct virtio_pmem_req {
        le32 type;
};
```

`type` is the request command type.

Possible request types are:

```c
#define VIRTIO_PMEM_REQ_TYPE_FLUSH      0
```

(sec:device-types-pmem-driver-device-operation)=
## Device Operations

(devicenormative:device-types-pmem-device-device-operation-virtqueue-flush)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Operation: Virtqueue flush

The device MUST ensure that all writes completed before a flush request persist across device reset and power failure before completing the flush request.

(sec:device-types-pmem-driver-device-operation-virtqueue-return)=
### Device Operations

```c
struct virtio_pmem_resp {
        le32 ret;
};
```

`ret` is the value which the device returns after command completion.

(devicenormative:device-types-pmem-device-device-operation-virtqueue-return)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Operation: Virtqueue return

The device MUST return "0" for success and "-1" for failure.

(sec:device-types-pmem-device-possible-security-implications)=
## Possible security implications

There could be potential security implications depending on how
memory mapped backing device is used. By default device emulation
is done with SHARED memory mapping. There is a contract between driver
and device to access shared memory region for read or write operations.

If a malicious driver or device maps the same memory region, the attacker
can make use of known side channel attacks to predict the current state of data.
If both attacker and victim somehow execute same shared code after a flush
or evict operation, with difference in execution timing attacker could infer
another device's data.

(sec:device-types-pmem-device-possible-security-implications-countermeasures)=
## Countermeasures

(sec:device-types-pmem-device-possible-security-implications-countermeasures-shared)=
### With SHARED mapping

If a device's backing region is shared between multiple devices, this may act
as a metric for side channel attacks. As a counter measure every device
should have its own (not shared with another driver) SHARED backing memory.

(sec:device-types-pmem-device-possible-security-implications-countermeasures-private)=
### With PRIVATE mapping

There maybe be chances of side channels attack with PRIVATE
memory mapping similar to SHARED with read-only shared mappings.
PRIVATE is not used for virtio pmem making this usecase
irrelevant.

(sec:device-types-pmem-device-possible-security-implications-countermeasures-workload)=
### Workload specific mapping

When using SHARED mappings with a workload that is a single application
inside the driver where the risk in sharing data is very low or
nonexisting, the device sharing the same backing region with a SHARED
mapping can be used as a valid configuration.

(sec:device-types-pmem-device-possible-security-implications-countermeasures-cache-eviction)=
### Prevent cache eviction

Don't allow device shared region eviction from driver filesystem trim or discard
like commands with virtio pmem. This rules out any possibility of evict-reload
cache side channel attacks if backing region is shared (SHARED)
between mutliple devices. Though if we use per device backing file with
shared mapping this countermeasure is not required.

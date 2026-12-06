(sec:basic-facilities-of-a-virtio-device-split-virtqueues)=
# Split Virtqueues

The split virtqueue format was the only format supported
by the version 1.0 (and earlier) of this standard.

The split virtqueue format separates the virtqueue into several
parts, where each part is write-able by either the driver or the
device, but not both. Multiple parts and/or locations within
a part need to be updated when making a buffer
available and when marking it as used.

Each queue has a 16-bit queue size
parameter, which sets the number of entries and implies the total size
of the queue.

Each virtqueue consists of three parts:

- Descriptor Table - occupies the Descriptor Area

- Available Ring - occupies the Driver Area

- Used Ring - occupies the Device Area

where each part is physically-contiguous in guest memory,
and has different alignment requirements.

The memory alignment and size requirements, in bytes, of each part of the
virtqueue are summarized in the following table:

::::{list-table}
:header-rows: 1

* - Virtqueue Part
  - Alignment
  - Size
* - Descriptor Table
  - 16
  - 16 *(Queue Size)
* - Available Ring
  - 2
  - 6 + 2 *(Queue Size)
* - Used Ring
  - 4
  - 6 + 8 *(Queue Size)
::::

The Alignment column gives the minimum alignment for each part
of the virtqueue.

The Size column gives the total number of bytes for each
part of the virtqueue.

Queue Size corresponds to the maximum number of buffers in the
virtqueue[^fn1].  Queue Size value is always a
power of 2.  The maximum Queue Size value is 32768.  This value
is specified in a bus-specific way.

When the driver wants to send a buffer to the device, it fills in
a slot in the descriptor table (or chains several together), and
writes the descriptor index into the available ring.  It then
notifies the device. When the device has finished a buffer, it
writes the descriptor index into the used ring, and sends a
used buffer notification.

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues)=
```{rst-class} virtio-normative virtio-driver-normative
```
## Driver Requirements: Virtqueues

The driver MUST ensure that the physical address of the first byte
of each virtqueue part is a multiple of the specified alignment value
in the above table.

(sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout)=
## Legacy Interfaces: A Note on Virtqueue Layout

For Legacy Interfaces, several additional
restrictions are placed on the virtqueue layout:

Each virtqueue occupies two or more physically-contiguous pages
(usually defined as 4096 bytes, but depending on the transport;
henceforth referred to as Queue Align)
and consists of three parts:

::::{list-table}

* - Descriptor Table
  - Available Ring (... padding...)
  - Used Ring
::::

The bus-specific Queue Size field controls the total number of bytes
for the virtqueue.
When using the legacy interface, the transitional
driver MUST retrieve the Queue Size field from the device
and MUST allocate the total number of bytes for the virtqueue
according to the following formula (Queue Align given in qalign and
Queue Size given in qsz):

```c
#define ALIGN(x) (((x) + qalign) & ~qalign)
static inline unsigned virtq_size(unsigned int qsz)
{
     return ALIGN(sizeof(struct virtq_desc)*qsz + sizeof(u16)*(3 + qsz))
          + ALIGN(sizeof(u16)*3 + sizeof(struct virtq_used_elem)*qsz);
}
```

This wastes some space with padding.
When using the legacy interface, both transitional
devices and drivers MUST use the following virtqueue layout
structure to locate elements of the virtqueue:

```c
struct virtq {
        // The actual descriptors (16 bytes each)
        struct virtq_desc desc[ Queue Size ];

        // A ring of available descriptor heads with free-running index.
        struct virtq_avail avail;

        // Padding to the next Queue Align boundary.
        u8 pad[ Padding ];

        // A ring of used descriptor heads with free-running index.
        struct virtq_used used;
};
```

(sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-endianness)=
## Legacy Interfaces: A Note on Virtqueue Endianness

Note that when using the legacy interface, transitional
devices and drivers MUST use the native
endian of the guest as the endian of fields and in the virtqueue.
This is opposed to little-endian for non-legacy interface as
specified by this standard.
It is assumed that the host is already aware of the guest endian.

(sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing)=
## Message Framing

The framing of messages with descriptors is
independent of the contents of the buffers. For example, a network
transmit buffer consists of a 12 byte header followed by the network
packet. This could be most simply placed in the descriptor table as a
12 byte output descriptor followed by a 1514 byte output descriptor,
but it could also consist of a single 1526 byte output descriptor in
the case where the header and packet are adjacent, or even three or
more descriptors (possibly with loss of efficiency in that case).

Note that, some device implementations have large-but-reasonable
restrictions on total descriptor size (such as based on IOV_MAX in the
host OS). This has not been a problem in practice: little sympathy
will be given to drivers which create unreasonably-sized descriptors
such as by dividing a network packet into 1500 single-byte
descriptors!

(devicenormative:basic-facilities-of-a-virtio-device-message-framing)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Message Framing

The device MUST NOT make assumptions about the particular arrangement
of descriptors.  The device MAY have a reasonable limit of descriptors
it will allow in a chain.

(drivernormative:basic-facilities-of-a-virtio-device-message-framing)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Message Framing

The driver MUST place any device-writable descriptor elements after
any device-readable descriptor elements.

The driver SHOULD NOT use an excessive number of descriptors to
describe a buffer.

(sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing-legacy-interface-message-framing)=
### Legacy Interface: Message Framing

Regrettably, initial driver implementations used simple layouts, and
devices came to rely on it, despite this specification wording.  In
addition, the specification for virtio_blk SCSI commands required
intuiting field lengths from frame boundaries (see
 {numref}`{number} {name} <sec:device-types-block-device-device-operation-legacy-interface-device-operation>`)

Thus when using the legacy interface, the VIRTIO_F_ANY_LAYOUT
feature indicates to both the device and the driver that no
assumptions were made about framing.  Requirements for
transitional drivers when this is not negotiated are included in
each device section.

(sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table)=
## The Virtqueue Descriptor Table

The descriptor table refers to the buffers the driver is using for
the device. `addr` is a physical address, and the buffers
can be chained via `next`. Each descriptor describes a
buffer which is read-only for the device (“device-readable”) or write-only for the device (“device-writable”), but a chain of
descriptors can contain both device-readable and device-writable buffers.

The actual contents of the memory offered to the device depends on the
device type.  Most common is to begin the data with a header
(containing little-endian fields) for the device to read, and postfix
it with a status tailer for the device to write.

```c
struct virtq_desc {
        /* Address (guest-physical). */
        le64 addr;
        /* Length. */
        le32 len;

/* This marks a buffer as continuing via the next field. */
#define VIRTQ_DESC_F_NEXT   1
/* This marks a buffer as device write-only (otherwise device read-only). */
#define VIRTQ_DESC_F_WRITE     2
/* This means the buffer contains a list of buffer descriptors. */
#define VIRTQ_DESC_F_INDIRECT   4
        /* The flags as indicated above. */
        le16 flags;
        /* Next field if flags & NEXT */
        le16 next;
};
```

The number of descriptors in the table is defined by the queue size
for this virtqueue: this is the maximum possible descriptor chain length.

If VIRTIO_F_IN_ORDER has been negotiated, driver uses
descriptors in ring order: starting from offset 0 in the table,
and wrapping around at the end of the table.

::::{note}
The legacy {ref}`[Virtio PCI Draft] <intro:virtio-pci-draft>`
referred to this structure as vring_desc, and the constants as
VRING_DESC_F_NEXT, etc, but the layout and values were identical.
::::

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: The Virtqueue Descriptor Table

A device MUST NOT write to a device-readable buffer, and a device SHOULD NOT
read a device-writable buffer (it MAY do so for debugging or diagnostic
purposes). A device MUST NOT write to any descriptor table entry.

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: The Virtqueue Descriptor Table

Drivers MUST NOT add a descriptor chain longer than 2{sup}`32` bytes in total;
this implies that loops in the descriptor chain are forbidden!

If VIRTIO_F_IN_ORDER has been negotiated, and when making a
descriptor with VRING_DESC_F_NEXT set in `flags` at offset
`x` in the table available to the device, driver MUST set
`next` to 0 for the last descriptor in the table
(where `x = queue_size - 1`) and to `x + 1` for the rest of the descriptors.

(sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors)=
### Indirect Descriptors

Some devices benefit by concurrently dispatching a large number
of large requests. The VIRTIO_F_INDIRECT_DESC feature allows this (see {ref}`sec:virtio-queue-h`). To increase
ring capacity the driver can store a table of indirect
descriptors anywhere in memory, and insert a descriptor in main
virtqueue (with `flags`&VIRTQ_DESC_F_INDIRECT on) that refers to memory buffer
containing this indirect descriptor table; `addr` and `len`
refer to the indirect table address and length in bytes,
respectively.

The indirect table layout structure looks like this
(`len` is the length of the descriptor that refers to this table,
which is a variable, so this code won't compile):

```c
struct indirect_descriptor_table {
        /* The actual descriptors (16 bytes each) */
        struct virtq_desc desc[len / 16];
};
```

The first indirect descriptor is located at start of the indirect
descriptor table (index 0), additional indirect descriptors are
chained by `next`. An indirect descriptor without a valid `next`
(with `flags`&VIRTQ_DESC_F_NEXT off) signals the end of the descriptor.
A single indirect descriptor
table can include both device-readable and device-writable descriptors.

If VIRTIO_F_IN_ORDER has been negotiated, indirect descriptors
use sequential indices, in-order: index 0 followed by index 1
followed by index 2, etc.

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Indirect Descriptors

The driver MUST NOT set the VIRTQ_DESC_F_INDIRECT flag unless the
VIRTIO_F_INDIRECT_DESC feature was negotiated.   The driver MUST NOT
set the VIRTQ_DESC_F_INDIRECT flag within an indirect descriptor (ie. only
one table per descriptor).

A driver MUST NOT create a descriptor chain longer than the Queue Size of
the device.

A driver MUST NOT set both VIRTQ_DESC_F_INDIRECT and VIRTQ_DESC_F_NEXT
in `flags`.

If VIRTIO_F_IN_ORDER has been negotiated, indirect descriptors
MUST appear sequentially, with `next` taking the value
of 1 for the 1st descriptor, 2 for the 2nd one, etc.

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Indirect Descriptors

The device MUST ignore the write-only flag (`flags`&VIRTQ_DESC_F_WRITE) in the descriptor that refers to an indirect table.

The device MUST handle the case of zero or more normal chained
descriptors followed by a single descriptor with `flags`&VIRTQ_DESC_F_INDIRECT.

::::{note}
While unusual (most implementations either create a chain solely using
non-indirect descriptors, or use a single indirect element), such a
layout is valid.
::::

(sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-available-ring)=
## The Virtqueue Available Ring

The available ring has the following layout structure:

```c
struct virtq_avail {
#define VIRTQ_AVAIL_F_NO_INTERRUPT      1
        le16 flags;
        le16 idx;
        le16 ring[ /* Queue Size */ ];
        le16 used_event; /* Only if VIRTIO_F_EVENT_IDX */
};
```

The driver uses the available ring to offer buffers to the
device: each ring entry refers to the head of a descriptor chain.  It is only
written by the driver and read by the device.

`idx` field indicates where the driver would put the next descriptor
entry in the ring (modulo the queue size). This starts at 0, and increases.

::::{note}
The legacy {ref}`[Virtio PCI Draft] <intro:virtio-pci-draft>`
referred to this structure as vring_avail, and the constant as
VRING_AVAIL_F_NO_INTERRUPT, but the layout and value were identical.
::::

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-available-ring)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: The Virtqueue Available Ring

A driver MUST NOT decrement the available `idx` on a virtqueue (ie.
there is no way to “unexpose” buffers).

(sec:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression)=
## Used Buffer Notification Suppression

If the VIRTIO_F_EVENT_IDX feature bit is not negotiated,
the `flags` field in the available ring offers a crude mechanism for the driver to inform
the device that it doesn't want notifications when buffers are used.  Otherwise
`used_event` is a more performant alternative where the driver
specifies how far the device can progress before a notification is
required.

Neither of these notification suppression methods are reliable, as they
are not synchronized with the device, but they serve as
useful optimizations.

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Used Buffer Notification Suppression

If the VIRTIO_F_EVENT_IDX feature bit is not negotiated:

- The driver MUST set `flags` to 0 or 1.

- The driver MAY set `flags` to 1 to advise
  the device that notifications are not needed.

Otherwise, if the VIRTIO_F_EVENT_IDX feature bit is negotiated:

- The driver MUST set `flags` to 0.

- The driver MAY use `used_event` to advise the device that
  notifications are unnecessary until the device writes an entry with an index specified by `used_event` into the used ring (equivalently, until `idx` in the
  used ring will reach the value `used_event` + 1).

The driver MUST handle spurious notifications from the device.

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Used Buffer Notification Suppression

If the VIRTIO_F_EVENT_IDX feature bit is not negotiated:

- The device MUST ignore the `used_event` value.

- After the device writes a descriptor index into the used ring:

  - If `flags` is 1, the device SHOULD NOT send a notification.

  - If `flags` is 0, the device MUST send a notification.

Otherwise, if the VIRTIO_F_EVENT_IDX feature bit is negotiated:

- The device MUST ignore the lower bit of `flags`.

- After the device writes a descriptor index into the used ring:

  - If the `idx` field in the used ring (which determined
        where that descriptor index was placed) was equal to
        `used_event`, the device MUST send a notification.

  - Otherwise the device SHOULD NOT send a notification.

::::{note}
For example, if `used_event` is 0, then a device using

  VIRTIO_F_EVENT_IDX would send a used buffer notification
  to the driver after the first buffer is
  used (and again after the 65536th buffer, etc).
::::

(sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring)=
## The Virtqueue Used Ring

The used ring has the following layout structure:

```c
struct virtq_used {
#define VIRTQ_USED_F_NO_NOTIFY  1
        le16 flags;
        le16 idx;
        struct virtq_used_elem ring[ /* Queue Size */];
        le16 avail_event; /* Only if VIRTIO_F_EVENT_IDX */
};

/* le32 is used here for ids for padding reasons. */
struct virtq_used_elem {
        /* Index of start of used descriptor chain. */
        le32 id;
        /*
         * The number of bytes written into the device writable portion of
         * the buffer described by the descriptor chain.
         */
        le32 len;
};
```

The used ring is where the device returns buffers once it is done with
them: it is only written to by the device, and read by the driver.

Each entry in the ring is a pair: `id` indicates the head entry of the
descriptor chain describing the buffer (this matches an entry
placed in the available ring by the guest earlier), and `len` the total
of bytes written into the buffer.

::::{note}
`len` is particularly useful
for drivers using untrusted buffers: if a driver does not know exactly
how much has been written by the device, the driver would have to zero
the buffer in advance to ensure no data leakage occurs.

For example, a network driver may hand a received buffer directly to
an unprivileged userspace application.  If the network device has not
overwritten the bytes which were in that buffer, this could leak the
contents of freed memory from other processes to the application.
::::

`idx` field indicates where the device would put the next descriptor
entry in the ring (modulo the queue size). This starts at 0, and increases.

::::{note}
The legacy {ref}`[Virtio PCI Draft] <intro:virtio-pci-draft>`
referred to these structures as vring_used and vring_used_elem, and
the constant as VRING_USED_F_NO_NOTIFY, but the layout and value were
identical.
::::

(sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring-legacy-interface-the-virtqueue-used-ring)=
### Legacy Interface: The Virtqueue Used Ring

Historically, many drivers ignored the `len` value, as a
result, many devices set `len` incorrectly.  Thus, when
using the legacy interface, it is generally a good idea to ignore
the `len` value in used ring entries if possible.  Specific
known issues are listed per device type.

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: The Virtqueue Used Ring

The device MUST set `len` prior to updating the used `idx`.

The device MUST write at least `len` bytes to descriptor,
beginning at the first device-writable buffer,
prior to updating the used `idx`.

The device MAY write more than `len` bytes to descriptor.

::::{note}
There are potential error cases where a device might not know what
parts of the buffers have been written.  This is why `len` is
permitted to be an underestimate: that's preferable to the driver believing
that uninitialized memory has been overwritten when it has not.
::::

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: The Virtqueue Used Ring

The driver MUST NOT make assumptions about data in device-writable buffers
beyond the first `len` bytes, and SHOULD ignore this data.

(sec:basic-facilities-of-a-virtio-device-virtqueues-in-order-use-of-descriptors)=
## In-order use of descriptors

Some devices always use descriptors in the same order in which
they have been made available. These devices can offer the
VIRTIO_F_IN_ORDER feature. If negotiated, this knowledge allows
devices to notify the use of a batch of buffers to the driver by
only writing out a single used ring entry with the `id`
corresponding to the head entry of the
descriptor chain describing the last buffer in the batch.

The device then skips forward in the ring according to the size of
the batch. Accordingly, it increments the used `idx` by the
size of the batch.

The driver needs to look up the used `id` and
calculate the batch size to be able to advance to where the next
used ring entry will be written by the device.

This will result in the used ring entry at an offset matching the
first available ring entry in the batch, the used ring entry for
the next batch at an offset matching the first available ring
entry in the next batch, etc.

The skipped buffers (for which no used ring entry was written)
are assumed to have been used (read or written) by the
device completely.

(sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-notification-suppression)=
## Available Buffer Notification Suppression

The device can suppress available buffer notifications in a manner
analogous to the way drivers can suppress used buffer notifications as
detailed in section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression>`.
The device manipulates `flags` or `avail_event` in the used ring the
same way the driver manipulates `flags` or `used_event` in the available ring.

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-available-buffer-notification-suppression)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Available Buffer Notification Suppression

The driver MUST initialize `flags` in the used ring to 0 when
allocating the used ring.

If the VIRTIO_F_EVENT_IDX feature bit is not negotiated:

- The driver MUST ignore the `avail_event` value.

- After the driver writes a descriptor index into the available ring:

  - If `flags` is 1, the driver SHOULD NOT send a notification.

  - If `flags` is 0, the driver MUST send a notification.

Otherwise, if the VIRTIO_F_EVENT_IDX feature bit is negotiated:

- The driver MUST ignore the lower bit of `flags`.

- After the driver writes a descriptor index into the available ring:

  - If the `idx` field in the available ring (which determined
              where that descriptor index was placed) was equal to
              `avail_event`, the driver MUST send a notification.

  - Otherwise the driver SHOULD NOT send a notification.

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-available-buffer-notification-suppression)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Available Buffer Notification Suppression

If the VIRTIO_F_EVENT_IDX feature bit is not negotiated:

- The device MUST set `flags` to 0 or 1.

- The device MAY set `flags` to 1 to advise
  the driver that notifications are not needed.

Otherwise, if the VIRTIO_F_EVENT_IDX feature bit is negotiated:

- The device MUST set `flags` to 0.

- The device MAY use `avail_event` to advise the driver that notifications are unnecessary until the driver writes entry with an index specified by `avail_event` into the available ring (equivalently, until `idx` in the
  available ring will reach the value `avail_event` + 1).

The device MUST handle spurious notifications from the driver.

(sec:basic-facilities-of-a-virtio-device-virtqueues-helpers-for-operating-virtqueues)=
## Helpers for Operating Virtqueues

The Linux Kernel Source code contains the definitions above and
helper routines in a more usable form, in
include/uapi/linux/virtio_ring.h. This was explicitly licensed by IBM
and Red Hat under the (3-clause) BSD license so that it can be
freely used by all other projects, and is reproduced (with slight
variation) in {ref}`sec:virtio-queue-h`.

(sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-operation)=
## Virtqueue Operation

There are two parts to virtqueue operation: supplying new
available buffers to the device, and processing used buffers from
the device.

::::{note}
As an
example, the simplest virtio network device has two virtqueues: the
transmit virtqueue and the receive virtqueue. The driver adds
outgoing (device-readable) packets to the transmit virtqueue, and then
frees them after they are used. Similarly, incoming (device-writable)
buffers are added to the receive virtqueue, and processed after
they are used.
::::

What follows is the requirements of each of these two parts
when using the split virtqueue format in more detail.

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device)=
## Supplying Buffers to The Device

The driver offers buffers to one of the device's virtqueues as follows:

1. (itm:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-place-buffers)=
   The driver places the buffer into free descriptor(s) in the
      descriptor table, chaining as necessary (see {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table>`).

2. (itm:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-place-index)=
   The driver places the index of the head of the descriptor chain
      into the next ring entry of the available ring.

3. Steps {ref}`1 <itm:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-place-buffers>` and {ref}`2 <itm:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-place-index>` MAY be performed repeatedly if batching
     is possible.

4. The driver performs a suitable memory barrier to ensure the device sees
     the updated descriptor table and available ring before the next
     step.

5. The available `idx` is increased by the number of
     descriptor chain heads added to the available ring.

6. The driver performs a suitable memory barrier to ensure that it updates
     the `idx` field before checking for notification suppression.

7. The driver sends an available buffer notification to the device if
       such notifications are not suppressed.

Note that the above code does not take precautions against the
available ring buffer wrapping around: this is not possible since
the ring buffer is the same size as the descriptor table, so step
(1) will prevent such a condition.

In addition, the maximum queue size is 32768 (the highest power
of 2 which fits in 16 bits), so the 16-bit `idx` value can always
distinguish between a full and empty buffer.

What follows is the requirements of each stage in more detail.

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-placing-buffers-into-the-descriptor-table)=
### Placing Buffers Into The Descriptor Table

A buffer consists of zero or more device-readable physically-contiguous
elements followed by zero or more physically-contiguous
device-writable elements (each has at least one element). This
algorithm maps it into the descriptor table to form a descriptor
chain:

for each buffer element, b:

1. Get the next free descriptor table entry, d

2. Set `d.addr` to the physical address of the start of b

3. Set `d.len` to the length of b.

4. If b is device-writable, set `d.flags` to VIRTQ_DESC_F_WRITE,
       otherwise 0.

5. If there is a buffer element after this:

   1. Set `d.next` to the index of the next free descriptor
            element.

   2. Set the VIRTQ_DESC_F_NEXT bit in `d.flags`.

In practice, `d.next` is usually used to chain free
descriptors, and a separate count kept to check there are enough
free descriptors before beginning the mappings.

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-updating-the-available-ring)=
### Updating The Available Ring

The descriptor chain head is the first d in the algorithm
above, ie. the index of the descriptor table entry referring to the first
part of the buffer.  A naive driver implementation MAY do the following (with the
appropriate conversion to-and-from little-endian assumed):

```c
avail->ring[avail->idx % qsz] = head;
```

However, in general the driver MAY add many descriptor chains before it updates
`idx` (at which point they become visible to the
device), so it is common to keep a counter of how many the driver has added:

```c
avail->ring[(avail->idx + added++) % qsz] = head;
```

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-updating-idx)=
### Updating `idx`

`idx` always increments, and wraps naturally at
65536:

```c
avail->idx += added;
```

Once available `idx` is updated by the driver, this exposes the
descriptor and its contents.  The device MAY
access the descriptor chains the driver created and the
memory they refer to immediately.

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-updating-idx)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Updating idx

The driver MUST perform a suitable memory barrier before the `idx` update, to ensure the
device sees the most up-to-date copy.

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-notifying-the-device)=
### Notifying The Device

The actual method of device notification is bus-specific, but generally
it can be expensive.  So the device MAY suppress such notifications if it
doesn't need them, as detailed in section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-notification-suppression>`.

The driver has to be careful to expose the new `idx`
value before checking if notifications are suppressed.

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-notifying-the-device)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Notifying The Device

The driver MUST perform a suitable memory barrier before reading `flags` or
`avail_event`, to avoid missing a notification.

(sec:basic-facilities-of-a-virtio-device-virtqueues-receiving-used-buffers-from-the-device)=
## Receiving Used Buffers From The Device

Once the device has used buffers referred to by a descriptor (read from or written to them, or
parts of both, depending on the nature of the virtqueue and the
device), it sends a used buffer notification to the driver as detailed
in section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression>`.

::::{note}
For optimal performance, a driver MAY disable used buffer notifications
while processing the used ring, but beware the problem of missing
notifications between emptying the ring and reenabling notifications.  This
is usually handled by re-checking for more used buffers after
notifications are re-enabled:

```c
virtq_disable_used_buffer_notifications(vq);

for (;;) {
        if (vq->last_seen_used != le16_to_cpu(virtq->used.idx)) {
                virtq_enable_used_buffer_notifications(vq);
                mb();

                if (vq->last_seen_used != le16_to_cpu(virtq->used.idx))
                        break;

                virtq_disable_used_buffer_notifications(vq);
        }

        struct virtq_used_elem *e = virtq.used->ring[vq->last_seen_used%vsz];
        process_buffer(e);
        vq->last_seen_used++;
}
```
::::

[^fn1]: For example, if Queue Size is 4 then at most 4 buffers
    can be queued at any given time.

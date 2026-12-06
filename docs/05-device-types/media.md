(sec:device-types-media-device)=
# Media Device

The virtio media device follows the same model (and structures) as V4L2. It
can be used to virtualize cameras, codec devices, or any other device
supported by V4L2. The complete definition of V4L2 structures and ioctls can
be found under the
[V4L2 UAPI documentation](https://www.kernel.org/doc/html/latest/userspace-api/media/index.html).

V4L2 is a UAPI that allows a less privileged entity (user-space) to use video
hardware exposed by a more privileged entity (the kernel). Virtio-media is an
encapsulation of this API into virtio, turning it into a virtualization API
for all classes of video devices supported by V4L2, where the device plays the
role of the kernel and the driver the role of user-space.

The device is therefore responsible for presenting a virtual device that behaves
like an actual V4L2 device, which the driver can control.

Note that virtio-media does not require the use of a V4L2 device driver or of
Linux on any side - V4L2 is only used as a transport protocol,
and both sides are free to convert it from/to any model that they wish to use.

(sec:device-types-media-device-device-id)=
## Device ID

48

(sec:device-types-media-device-virtqueues)=
## Virtqueues

0
: commandq - used for driver commands and device responses to these
  commands.

1
: eventq - used for events sent by the device to the driver.

(sec:device-types-media-device-feature-bits)=
## Feature Bits

None

(sec:device-types-media-device-device-configuration-layout)=
## Device Configuration Layout

The video device configuration space uses the following layout:

```c
struct virtio_media_config {
    le32 device_caps;
    le32 device_type;
    le8 card[32];
};
```

`device_caps`
: (driver-read-only) flags representing the device
  capabilities as used in
  [struct v4l2_capability](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/vidioc-querycap.html#c.V4L.v4l2_capability).
  It corresponds with the `device_caps` field in the *struct video_device*.

`device_type`
: (driver-read-only) informs the driver of the type
  of the video device. It corresponds with the `vfl_devnode_type` field of the device.

`card`
: (driver-read-only) name of the device, a NUL-terminated
  UTF-8 string. It corresponds with the `card` field of the *struct v4l2_capability*.
  If all the characters of the field are used, it does not need to be NUL-terminated.

## Device Initialization

A driver executes the following sequence to initialize a device:

1. Read the `device_caps` and `device_type` fields
   from the configuration layout to identify the device.

2. Set up the `commandq` and `eventq` virtqueues.

3. May open a session (see Section {numref}`{number} <sec:device-types-media-device-device-operation-open-device>`)
   to use the device and send V4L2 ioctls in order to receive more information
   about the device, such as supported formats or controls.

(sec:device-types-media-device-device-operation)=
## Device Operation

The driver enqueues commands in the command queue for the device to process.
The errors returned by each command are standard
[Linux kernel error codes](https://www.kernel.org/doc/html/latest/userspace-api/media/gen-errors.html).
For instance, a driver sending a command that contains invalid options will
receive *EINVAL* in return, after the device tries to process it.

The device enqueues events in the event queue for the driver to process.

### Command Virtqueue

#### Device Operation: Command headers

```c
#define VIRTIO_MEDIA_CMD_OPEN 1
#define VIRTIO_MEDIA_CMD_CLOSE 2
#define VIRTIO_MEDIA_CMD_IOCTL 3
#define VIRTIO_MEDIA_CMD_MMAP 4
#define VIRTIO_MEDIA_CMD_MUNMAP 5

/* Header for all virtio commands from the driver to the device on the commandq. */
struct virtio_media_cmd_header {
	le32 cmd;
	le32 __reserved;
};

/* Header for all virtio responses from the device to the driver on the commandq. */
struct virtio_media_resp_header {
	le32 status;
	le32 __reserved;
};
```

A command consists of a command header *virtio_media_cmd_header*
containing the following device-readable field:

`cmd`
: specifies a device request type (VIRTIO_MEDIA_CMD_*).

A response consists of a response header *virtio_media_resp_header*
containing the following device-writable field:

`status`
: indicates a device request status.

When the device executes the command successfully, the value of the status
field is 0. Conversely, when the device fails to execute the command, the value
of the status fields corresponds with one of the standard Linux error codes.

(drivernormative:device-types-media-device-device-operation-command-virtqueue)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Device Operation: Command Virtqueue: Sessions

Sessions are how the device is multiplexed, allowing several distinct works to
take place simultaneously. Before starting operation, the driver needs to open
a session. This is equivalent to opening the */dev/videoX* file of the
V4L2 device. Each session gets a unique ID assigned, which can be then used
to perform actions on it.

(sec:device-types-media-device-device-operation-open-device)=
#### Device Operation: Open device

**VIRTIO_MEDIA_CMD_OPEN** Command for creating a new session.

This is the equivalent of calling *open* on a V4L2 device node.
The driver uses *virtio_media_cmd_open* to send an open request.

```c
struct virtio_media_cmd_open {
    struct virtio_media_cmd_header hdr;
};
```

The device responds to *VIRTIO_MEDIA_CMD_OPEN* with *virtio_media_resp_open*.

```c
struct virtio_media_resp_open {
    struct virtio_media_resp_header hdr;
    le32 session_id;
    le32 __reserved;
};
```

`session_id`
: identifies the current session, which is used for
  other commands, predominantly ioctls.

(devicenormative:device-types-media-device-device-operation-open-device)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Device Operation: Open device

Upon success, the device MUST set a `session_id` in *virtio_media_resp_open*
to an integer that is NOT used by any other open session.

#### Device Operation: Close device

**VIRTIO_MEDIA_CMD_CLOSE** Command for closing an active session.

This is the equivalent of calling *close* on a previously opened V4L2
device node. All resources associated with this session will be freed.

This command does not require a response from the device.

```c
struct virtio_media_cmd_close {
    struct virtio_media_cmd_header hdr;
    le32 session_id;
    le32 __reserved;
};
```

`session_id`
: identifies the session to close.

(drivernormative:device-types-media-device-device-operation-close-device)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Device Operation: Close device

The session ID SHALL NOT be used again after queueing this command, until it has
been obtained again through a subsequent *VIRTIO_MEDIA_CMD_OPEN* call.

#### Device Operation: V4L2 ioctls

**VIRTIO_MEDIA_CMD_IOCTL** Command for executing an ioctl on an open
session.

This command tells the device to run one of the `VIDIOC_*` ioctls on the
session identified by *session_id*.

```c
struct virtio_media_cmd_ioctl {
    struct virtio_media_cmd_header hdr;
    le32 session_id;
    le32 code;
    /* Followed by the relevant ioctl command payload as defined in the macro */
};
```

`session_id`
: identifies the session to run the ioctl on.

`code`
: specifies the code of the `VIDIOC_*` ioctl to run.

The code is extracted from the
[videodev2.h](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/videodev.html),
header file. The file defines the ioctl's codes, type of payload, and
direction. The code consists of the second argument of the `_IO*` macro.

For example, the *VIDIOC_G_FMT* is defined as follows:

```c
#define VIDIOC_G_FMT _IOWR('V',  4, struct v4l2_format)
```

This means that its ioctl code is *4*, its payload is a
*struct v4l2_format*, and its direction is *WR* (i.e., the
payload is written by both the driver and the device).
See Section {numref}`{number} <sec:device-types-media-device-v4l2-ioctls-ioctls-payload>`
for more information about the direction of ioctls.

The payload struct layout always matches the 64-bit, little-endian
representation of the corresponding V4L2 structure.

The device responds to *VIRTIO_MEDIA_CMD_IOCTL* with *virtio_media_resp_ioctl*.

```c
struct virtio_media_resp_ioctl {
    struct virtio_media_resp_header hdr;
    /* Followed by the ioctl response payload as defined in the macro */
};
```

(sec:device-types-media-device-v4l2-ioctls-ioctls-payload)=
##### Ioctls payload

Each ioctl has a payload, which is defined by the third argument of the
`_IO*` macro.

The payload of an ioctl in the descriptor chain follows the command structure,
the response structure, or both depending on the direction:

- **_IOR** is read-only for the driver, meaning the payload
  follows the response in the device-writable section of the descriptor chain.

- **_IOW** is read-only for the device, meaning the payload
  follows the command in the device-readable section of the descriptor chain.

- **_IOWR** is writable by both the device and driver,
  meaning the payload must follow both the command in the device-readable section
  of the descriptor chain, and the response in the device-writable section.

A possible optimization for *WR* ioctls is to provide the payload using
descriptors that both point to the same buffer. This mimics the behavior of
V4L2 ioctls where the data is only passed once and used as both input and
output by the kernel.

(devicenormative:device-types-media-device-device-operation-v4l2-ioctls)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Device Operation: V4L2 ioctls

In case of success of a device-writable ioctl, the device MUST always write the
payload in the device-writable part of the descriptor chain.

In case of failure of a device-writable ioctl, the device is free to write the
payload in the device-writable part of the descriptor chain or not. Some errors
may still result in the payload being updated, and in this case the device is
expected to write the updated payload.

(drivernormative:device-types-media-device-device-operation-v4l2-ioctls)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Device Operation: V4L2 ioctls

For most V4L2 structures, the size is identical for both 32 and 64 bits versions.
If the payload struct layout size differs for 32 and 64 bits, the driver
MUST translate them to its the 64-bit, little-endian representation.

If the device has not written the payload after an error (i.e., only the
header is returned), the driver MUST assume that the payload has not
been modified.

(sec:device-types-media-device-v4l2-ioctls-pointers-in-v4l2-ioctls)=
##### Handling of pointers to data in ioctl payload

A few structures used as ioctl payloads contain pointers to further
data needed for the ioctl. There are notably:

- The `planes` pointer of
  [struct v4l2_buffer](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/buffer.html#struct-v4l2-buffer),
  which size is determined by the length member.

- The `controls` pointer of
  [struct v4l2_ext_controls](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/vidioc-g-ext-ctrls.html#c.V4L.v4l2_ext_controls),
  which size is determined by the count member.

If the size of the pointed area is non-zero, then the main
payload is immediately followed by the pointed data in their order of
appearance in the structure.

(devicenormative:device-types-media-device-device-operation-pointers-in-v4l2-ioctls)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Handling of pointers to data in ioctl payload

The pointer value, when its area is non-zero, is ignored by the device,
which MUST return the value initially passed by the driver.

(sec:device-types-media-device-v4l2-ioctls-userspace-memory)=
##### Handling of pointers to userspace memory in ioctl payload

A few pointers (used for *SHARED_PAGES* memory type,
see {numref}`{number} <sec:device-types-media-device-device-operation-shared-pages>`)
are special in that they point to userspace memory in the
original V4L2 specification. They are:

- The `m.userptr` member of *struct v4l2_buffer* and
  [struct v4l2_plane](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/buffer.html#struct-v4l2-plane)
  (technically an unsigned long, but designated a userspace address).

- The `ptr` member of *struct v4l2_ext_ctrl*.

These pointers may cover large areas of scattered memory, which has the
potential to require more descriptors than the virtio queue can provide. For
these particular pointers only, a list of *struct virtio_media_sg_entry*
that covers the needed amount of memory for the pointer is used instead of
using descriptors to map the pointed memory directly.

```c
struct virtio_media_sg_entry {
	le64 start;
	le32 len;
	le32 __reserved;
};
```

For each such pointer to read, the device reads as many SG entries as needed
to cover the length of the pointed buffer, as described by its parent
structure (`length` member of *struct v4l2_buffer* or
*struct v4l2_plane* for buffer memory, and `size` member of
*struct v4l2_ext_control* for control data).

Since the device never needs to modify the list of SG entries, it is only
provided by the driver in the device-readable section of the descriptor chain,
and not repeated in the device-writable section, even for WR ioctls.

##### Unsupported ioctls

A few ioctls are replaced by other, more suitable mechanisms.

- *VIDIOC_QUERYCAP* is replaced by reading the configuration area
  (see {numref}`{number} <sec:device-types-media-device-device-configuration-layout>`).

- *VIDIOC_DQBUF* and *VIDIOC_DQEVENT* are replaced by a dedicated event
  (see {numref}`{number} <sec:device-types-media-device-device-operation-event-virtqueue>`).

- *VIDIOC_G_JPEGCOMP* and *VIDIOC_S_JPEGCOMP* are deprecated
  and replaced by the controls of the JPEG class.

- *VIDIOC_LOG_STATUS* is a driver-only operation and shall not be
  implemented by the device.

(devicenormative:device-types-media-device-device-operation-unsupported-ioctls)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Device Operation: Unsupported ioctls

When a request is not supported, the device MUST return *ENOTTY*,
which corresponds to the response for unknown ioctls.

#### Device Operation: Mapping a MMAP buffer

**VIRTIO_MEDIA_CMD_MMAP** Command for mapping a MMAP buffer into the
driver's address space.

Shared memory region ID 0 is used to map MMAP buffers with
the *VIRTIO_MEDIA_CMD_MMAP* command.

```c
#define VIRTIO_MEDIA_MMAP_FLAG_RW (1 << 0)

struct virtio_media_cmd_mmap {
	struct virtio_media_cmd_header hdr;
	le32 session_id;
	le32 flags;
	le32 offset;
};
```

`session_id`
: identifies the session which the mapped buffer pertains to.

`flags`
: is the set of flags for the mapping. `VIRTIO_MEDIA_MMAP_FLAG_RW`
  can be set if a read-write mapping is desired. Without this flag the mapping
  will be read-only.

`offset`
: corresponds to the `mem_offset` field of the
  *union v4l2_plane* for the plane to map. This field can be obtained
  using the *VIDIOC_QUERYBUF* ioctl.

The device responds to *VIRTIO_MEDIA_CMD_MMAP* with *virtio_media_resp_mmap*.

```c
struct virtio_media_resp_mmap {
    struct virtio_media_resp_header hdr;
    le64 driver_addr;
    le64 len;
};
```

`driver_addr`
: offset into SHM region ID 0 of the start of the mapping.

`len`
: length of the mapping as indicated by the *struct v4l2_plane*
  the buffer belongs to.

(devicenormative:device-types-media-device-device-operation-mapping-a-mmap-buffer)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Device Operation: Mapping a MMAP buffer

The *len* parameter of the *virtio_media_resp_mmap* response sent
by the device MUST always be equal to the length of the buffer.

#### Device Operation: Unmapping a MMAP buffer

**VIRTIO_MEDIA_CMD_MUNMAP** unmaps a MMAP buffer previously mapped using `VIRTIO_MEDIA_CMD_MMAP`.

```c
struct virtio_media_cmd_munmap {
    struct virtio_media_cmd_header hdr;
    le64 driver_addr;
};
```

`driver_addr`
: offset into SHM region ID 0 previously returned by
  *VIRTIO_MEDIA_CMD_MMAP* at which the buffer has been previously mapped.

The device responds to *VIRTIO_MEDIA_CMD_MUNMAP* with *virtio_media_resp_munmap*.

```c
struct virtio_media_resp_munmap {
    struct virtio_media_resp_header hdr;
};
```

(devicenormative:device-types-media-device-device-operation-unmapping-a-mmap-buffer)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Device Operation: Unmapping a MMAP buffer

The device MUST keep mappings performed using *VIRTIO_MEDIA_CMD_MMAP*
valid until *VIRTIO_MEDIA_CMD_MUNMAP* is called, even if the buffers or
session they belong to are released or closed by the driver.

#### Device Operation: Memory Types

The semantics of the three V4L2 memory types (*MMAP*, *USERPTR*
and *DMABUF*) can easily be mapped to both driver and device context.

```c
enum virtio_media_memory {
    VIRTIO_MEDIA_MMAP = V4L2_MEMORY_MMAP,
    VIRTIO_MEDIA_SHARED_PAGES = V4L2_MEMORY_USERPTR,
    VIRTIO_MEDIA_OBJECT = V4L2_MEMORY_DMABUF,
};
```

##### MMAP

*MMAP* memory type is the semantic equivalent of
*V4L2_MEMORY_MMAP* in regular V4L2.

In virtio-media, *MMAP* buffers are provisioned by the device, just like
they are by the kernel in regular V4L2. Similarly to how userspace can map a
*MMAP* buffer into its address space using mmap and munmap, the
virtio-media driver can map device buffers into the driver space by queueing the
*struct virtio_media_cmd_mmap* and *struct virtio_media_cmd_munmap*
commands to the commandq.

(sec:device-types-media-device-device-operation-shared-pages)=
##### SHARED_PAGES

*SHARED_PAGES* memory type is the semantic equivalent of
*V4L2_MEMORY_USERPTR* in regular V4L2.

In virtio-media, *SHARED_PAGES* buffers are provisioned by the driver,
and use guest physical addresses. Instances of *struct v4l2_buffer*
and *struct v4l2_plane* of this memory type are followed by a list of
*struct virtio_media_sg_entry*. For more information, see
{numref}`{number} <sec:device-types-media-device-v4l2-ioctls-userspace-memory>`

(devicenormative:device-types-media-device-device-operation-shared-pages)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Device Operation: Shared Pages

The device MUST not alter the pointer values provided by the driver, i.e.
the `m.userptr` member of *struct v4l2_buffer* and
*struct v4l2_plane* MUST be returned to the driver with the same value
as it was provided.

(sec:device-types-media-device-device-operation-virtio-object)=
##### VIRTIO_OBJECT

*VIRTIO_OBJECT* memory type is the semantic equivalent of
*V4L2_MEMORY_DMABUF* in regular V4L2.

In virtio-media, *VIRTIO_OBJECT* buffers are provisioned by a virtio
object, just like they are by a *DMABUF* in regular V4L2. Virtio objects
are 16-bytes UUIDs and do not fit in the placeholders for file descriptors, so
they follow their embedding data structure as needed. For example, in multi-planar
buffers, *struct v4l2_plane* structures are located after the
*struct v4l2_buffer* in the memory layout. Then, after the last plane,
the memory contains an array of UUIDs in which the first element corresponds
with the first plane, and so on.

Conversely to *SHARED_PAGES* buffers, which SG lists are never
modified by the device, UUIDs of virtio objects need to be added in both
the device-readable and device-writable section of the descriptor chain
so the device can update them if needed.

Device-allocated buffers with the *VIRTIO_MEDIA_MMAP* memory type may also
be exported as virtio objects for use with another virtio device using the
*VIDIOC_EXPBUF* ioctl. The fd placefolder of *v4l2_exportbuffer*
means that space for the UUID needs to be reserved right after that structure.

(devicenormative:device-types-media-device-device-operation-virtio-object)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Device Operation: Virtio Object

The device MUST leave the `fd` placeholder of the V4L2 structure unchanged.

(sec:device-types-media-device-device-operation-event-virtqueue)=
### Event Virtqueue

Events are asynchronous notifications to the driver. In virtio-media,
they are used as a replacement for the *VIDIOC_DQBUF* and
*VIDIOC_DQEVENT* ioctls and the polling mechanism, which would be
impractical to implement on top of virtio.

#### Device Operation: Event header

```c
#define VIRTIO_MEDIA_EVT_ERROR 0
#define VIRTIO_MEDIA_EVT_DQBUF 1
#define VIRTIO_MEDIA_EVT_EVENT 2

/* Header for events queued by the device for the driver on the eventq. */
struct virtio_media_event_header {
    le32 event;
    le32 session_id;
};
```

`event`
: one of `VIRTIO_MEDIA_EVT_*`.

`session_id`
: ID of the session the event applies to.

#### Device Operation: Device-side error

**VIRTIO_MEDIA_EVT_ERROR** Unrecoverable session error. Upon
emitting this event, the device considers the session mentioned in the
header to be invalid, and returns an error to all future commands
referring to it. Upon receiving this event, the driver stops using the
session, and shall close it as soon as possible.

```c
struct virtio_media_event_error {
    struct virtio_media_event_header hdr;
    le32 errno;
    le32 __reserved;
};
```

`errno`
: error code describing the kind of error that occurred.

(devicenormative:device-types-media-device-device-operation-device-side-error)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Device Operation: Device-side error

After an error is signaled, when the device considers the session as
non-existing, the device MUST NOT recycle the session ID until the driver has
explicitly closed it.

(drivernormative:device-types-media-device-device-operation-device-side-error)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Device Operation: Device-side error

Upon receiving an error event for a session, the driver MUST
explicitly close the session using a *VIRTIO_MEDIA_CMD_CLOSE* command.

(sec:device-types-media-device-device-operation-dequeue-buffer)=
#### Device Operation: Dequeue buffer

**VIRTIO_MEDIA_EVT_DQBUF** signals that a buffer is not being used anymore
by the device and is returned to the driver.

Every time a buffer previously queued (i.e., using the
*VIDIOC_QBUF* ioctl) is done being processed, the
device queues a *struct virtio_media_event_dqbuf* event on
the eventq, signifying that the buffer may be used again by the driver.
This is like an implicit *VIDIOC_DQBUF* ioctl.

```c
#define VIRTIO_MEDIA_MAX_PLANES 8

struct virtio_media_event_dqbuf {
    struct virtio_media_event_header hdr;
    struct v4l2_buffer buffer;
    struct v4l2_plane planes[VIRTIO_MEDIA_MAX_PLANES];
};
```

`buffer`
: *struct v4l2_buffer* describing the buffer that has been dequeued.

`planes`
: array of *struct v4l2_plane* containing the plane information for multi-planar buffers.

Note that in the case of a `SHARED_PAGES` buffer, the *struct v4l2_buffer*
used as event payload is not followed by the buffer's SG entries: since that memory
is the same that the driver submitted with the *VIDIOC_QBUF*, it would
be redundant to have it here.

(drivernormative:device-types-media-device-device-operation-dequeue-buffer)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Device Operation: Dequeue buffer

Pointer values in the *struct v4l2_buffer* and *struct v4l2_plane*
are meaningless and MUST be ignored by the driver. It is recommended that the
device sets them to NULL in order to avoid leaking potential device addresses.

#### Device Operation: Emit an event

**VIRTIO_MEDIA_EVT_EVENT** Signals that a V4L2 event has been emitted for a session.

Every time an event for which the driver has been previously subcribed to
(i.e., using the *VIDIOC_SUBSCRIBE_EVENT* ioctl) is signaled, the
device queues a *struct virtio_media_event_event* event on the eventq.
This is like an implicit *VIDIOC_DQEVENT* ioctl.

```c
struct virtio_media_event_event {
    struct virtio_media_event_header hdr;
    struct v4l2_event event;
};
```

`event`
: *struct v4l2_event* describing the event that occurred.

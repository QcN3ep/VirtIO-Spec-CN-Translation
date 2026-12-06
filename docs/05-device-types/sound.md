(sec:device-types-sound-device)=
# Sound Device

The virtio sound card is a virtual audio device supporting input and output PCM
streams.

A device is managed by control requests and can send various notifications
through dedicated queues. A driver can transmit PCM frames using message-based
transport or shared memory.

A small part of the specification reuses existing layouts and values from the
High Definition Audio specification ({ref}`HDA <intro:hda>`). It allows to
provide the same functionality and assist in two possible cases:

1. implementation of a universal sound driver,

2. implementation of a sound driver as part of the High Definition Audio
   subsystem.

(sec:device-types-sound-device-device-id)=
## Device ID

25

(sec:device-types-sound-device-virtqueues)=
## Virtqueues

0
: controlq

1
: eventq

2
: txq

3
: rxq

The control queue is used for sending control messages from the driver to
the device.

The event queue is used for sending notifications from the device to the driver.

The tx queue is used to send PCM frames for output streams.

The rx queue is used to receive PCM frames from input streams.

(sec:device-types-sound-device-feature-bits)=
## Feature Bits

VIRTIO_SND_F_CTLS (0)
: Device supports control elements.

(sec:device-types-sound-device-device-configuration-layout)=
## Device Configuration Layout

```c
struct virtio_snd_config {
    le32 jacks;
    le32 streams;
    le32 chmaps;
    le32 controls;
};
```

A configuration space contains the following fields:

`jacks`
: (driver-read-only) indicates a total number of all available
  jacks.

`streams`
: (driver-read-only) indicates a total number of all available
  PCM streams.

`chmaps`
: (driver-read-only) indicates a total number of all available
  channel maps.

`controls`
: (driver-read-only) indicates a total number of all available
  control elements if VIRTIO_SND_F_CTLS has been negotiated.

## Device Initialization

1. Configure the control, event, tx and rx queues.

2. Read the `jacks` field and send a control request to query information
   about the available jacks.

3. Read the `streams` field and send a control request to query information
   about the available PCM streams.

4. Read the `chmaps` field and send a control request to query information
   about the available channel maps.

5. If VIRTIO_SND_F_CTLS has been negotiated, read the `controls` field
   and send a control request to query information about the available control elements.

6. Populate the event queue with empty buffers.

(drivernormative:device-types-sound-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Initialization

- The driver MUST NOT read the `controls` field
  if VIRTIO_SND_F_CTLS has not been negotiated.

- The driver MUST populate the event queue with empty buffers of at least
  the struct virtio_snd_event size.

- The driver MUST NOT put a device-readable buffers in the event queue.

(sec:device-types-sound-device-device-operation)=
## Device Operation

All control messages are placed into the control queue and all notifications
are placed into the event queue. They use the following layout structure and
definitions:

```c
enum {
    /* jack control request types */
    VIRTIO_SND_R_JACK_INFO = 1,
    VIRTIO_SND_R_JACK_REMAP,

    /* PCM control request types */
    VIRTIO_SND_R_PCM_INFO = 0x0100,
    VIRTIO_SND_R_PCM_SET_PARAMS,
    VIRTIO_SND_R_PCM_PREPARE,
    VIRTIO_SND_R_PCM_RELEASE,
    VIRTIO_SND_R_PCM_START,
    VIRTIO_SND_R_PCM_STOP,

    /* channel map control request types */
    VIRTIO_SND_R_CHMAP_INFO = 0x0200,

    /* control element request types */
    VIRTIO_SND_R_CTL_INFO = 0x0300,
    VIRTIO_SND_R_CTL_ENUM_ITEMS,
    VIRTIO_SND_R_CTL_READ,
    VIRTIO_SND_R_CTL_WRITE,
    VIRTIO_SND_R_CTL_TLV_READ,
    VIRTIO_SND_R_CTL_TLV_WRITE,
    VIRTIO_SND_R_CTL_TLV_COMMAND,

    /* jack event types */
    VIRTIO_SND_EVT_JACK_CONNECTED = 0x1000,
    VIRTIO_SND_EVT_JACK_DISCONNECTED,

    /* PCM event types */
    VIRTIO_SND_EVT_PCM_PERIOD_ELAPSED = 0x1100,
    VIRTIO_SND_EVT_PCM_XRUN,

    /* control element event types */
    VIRTIO_SND_EVT_CTL_NOTIFY = 0x1200,

    /* common status codes */
    VIRTIO_SND_S_OK = 0x8000,
    VIRTIO_SND_S_BAD_MSG,
    VIRTIO_SND_S_NOT_SUPP,
    VIRTIO_SND_S_IO_ERR
};

/* a common header */
struct virtio_snd_hdr {
    le32 code;
};

/* an event notification */
struct virtio_snd_event {
    struct virtio_snd_hdr hdr;
    le32 data;
};
```

A generic control message consists of a request part and a response part.

A request part has, or consists of, a common header containing the following
device-readable field:

`code`
: specifies a device request type (VIRTIO_SND_R_*).

A response part has, or consists of, a common header containing the following
device-writable field:

`code`
: indicates a device request status (VIRTIO_SND_S_*).

The status field can take one of the following values:

- VIRTIO_SND_S_OK - success.

- VIRTIO_SND_S_BAD_MSG - a control message is malformed or contains invalid
  parameters.

- VIRTIO_SND_S_NOT_SUPP - requested operation or parameters are not supported.

- VIRTIO_SND_S_IO_ERR - an I/O error occurred.

The request part may be followed by an additional device-readable payload,
and the response part may be followed by an additional device-writable payload.

An event notification contains the following device-writable fields:

`hdr`
: indicates an event type (VIRTIO_SND_EVT_*).

`data`
: indicates an optional event data.

For all entities involved in the exchange of audio data, the device uses one of
the following data flow directions:

```c
enum {
    VIRTIO_SND_D_OUTPUT = 0,
    VIRTIO_SND_D_INPUT
};
```

(sec:device-types-sound-device-device-operation-item-information-request)=
### Item Information Request

A special control message is used to request information about any kind of
configuration item. The request part uses the following structure definition:

```c
struct virtio_snd_query_info {
    struct virtio_snd_hdr hdr;
    le32 start_id;
    le32 count;
    le32 size;
};
```

The request contains the following device-readable fields:

`hdr`
: specifies a particular item request type (VIRTIO_SND_R_*_INFO).

`start_id`
: specifies the starting identifier for the item (the range
  of available identifiers is limited by the total number of particular items that
  is indicated in the device configuration space).

`count`
: specifies the number of items for which information is
  requested (the total number of particular items is indicated in the device
  configuration space).

`size`
: specifies the size of the structure containing information
  for one item (used for backward compatibility).

The response consists of the virtio_snd_hdr structure (contains the request
status code), followed by the device-writable information structures of the
item. Each information structure begins with the following common header:

```c
struct virtio_snd_info {
    le32 hda_fn_nid;
};
```

The header contains the following field:

`hda_fn_nid`
: indicates a function group node identifier
  (see {ref}`HDA <intro:hda>`, section 7.1.2). This field can be used to link
  together different types of resources (e.g. jacks with streams and channel maps
  with streams).

(drivernormative:device-types-sound-device-item-information-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Item Information Request

- The driver MUST NOT set `start_id` and `count` such that
  `start_id` + `count` is greater than the total number of particular
  items that is indicated in the device configuration space.

- The driver MUST provide a buffer of sizeof(struct virtio_snd_hdr) +
  `count` * `size` bytes for the response.

(sec:device-types-sound-device-device-operation-relationships-with-hda)=
### Relationships with the High Definition Audio Specification

The High Definition Audio specification introduces the codec as part of the
hardware that implements some of the functionality. The codec architecture and
capabilities are described by tree structure of special nodes each of which is
either a function module or a function group (see {ref}`HDA <intro:hda>` for
details).

The virtio sound specification assumes that a single codec is implemented in the
device. Function module nodes are simulated by item information structures,
and function group nodes are simulated by the `hda_fn_nid` field in each
such structure.

(sec:device-types-sound-device-device-operation-jack-control-messages)=
### Jack Control Messages

A jack control request has, or consists of, a common header with the following
layout structure:

```c
struct virtio_snd_jack_hdr {
    struct virtio_snd_hdr hdr;
    le32 jack_id;
};
```

The header consists of the following device-readable fields:

`hdr`
: specifies a request type (VIRTIO_SND_R_JACK_*).

`jack_id`
: specifies a jack identifier from 0 to `jacks` - 1.

#### VIRTIO_SND_R_JACK_INFO

Query information about the available jacks.

The request consists of the virtio_snd_query_info structure
(see {ref}`sec:device-types-sound-device-device-operation-item-information-request`).
The response consists of the virtio_snd_hdr structure, followed by the following
jack information structures:

```c
/* supported jack features */
enum {
    VIRTIO_SND_JACK_F_REMAP = 0
};

struct virtio_snd_jack_info {
    struct virtio_snd_info hdr;
    le32 features; /* 1 << VIRTIO_SND_JACK_F_XXX */
    le32 hda_reg_defconf;
    le32 hda_reg_caps;
    u8 connected;

    u8 padding[7];
};
```

The structure contains the following device-writable fields:

`features`
: indicates a supported feature bit map:

  - VIRTIO_SND_JACK_F_REMAP - jack remapping support.

`hda_reg_defconf`
: indicates a pin default configuration value
  (see {ref}`HDA <intro:hda>`, section 7.3.3.31).

`hda_reg_caps`
: indicates a pin capabilities value
  (see {ref}`HDA <intro:hda>`, section 7.3.4.9).

`connected`
: indicates the current jack connection status
  (1 - connected, 0 - disconnected).

(devicenormative:device-types-sound-device-device-operation-jack-information)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Jack Information

- The device MUST NOT set undefined feature values.

- The device MUST initialize the `padding` bytes to 0.

#### VIRTIO_SND_R_JACK_REMAP

If the VIRTIO_SND_JACK_F_REMAP feature bit is set in the jack information,
then the driver can send a control request to change the association and/or
sequence number for the specified jack ID.

The request uses the following structure and layout definitions:

```c
struct virtio_snd_jack_remap {
    struct virtio_snd_jack_hdr hdr; /* .code = VIRTIO_SND_R_JACK_REMAP */
    le32 association;
    le32 sequence;
};
```

The request contains the following device-readable fields:

`association`
: specifies the selected association number.

`sequence`
: specifies the selected sequence number.

### Jack Notifications

Jack notifications consist of a virtio_snd_event structure, which has the following
device-writable fields:

`hdr`
: indicates a jack event type:

  - VIRTIO_SND_EVT_JACK_CONNECTED - an external device has been connected to the jack.

  - VIRTIO_SND_EVT_JACK_DISCONNECTED - an external device has been disconnected from the jack.

`data`
: indicates a jack identifier from 0 to `jacks` - 1.

(sec:device-types-sound-device-device-operation-pcm-control-messages)=
### PCM Control Messages

A PCM control request has, or consists of, a common header with the following
layout structure:

```c
struct virtio_snd_pcm_hdr {
    struct virtio_snd_hdr hdr;
    le32 stream_id;
};
```

The header consists of the following device-readable fields:

`hdr`
: specifies request type (VIRTIO_SND_R_PCM_*).

`stream_id`
: specifies a PCM stream identifier from 0 to `streams` - 1.

#### PCM Command Lifecycle

A PCM stream has the following command lifecycle:

1. SET PARAMETERS

   The driver negotiates the stream parameters (format, transport, etc) with
   the device.

   Possible valid transitions: set parameters, prepare.

2. PREPARE

   The device prepares the stream (allocates resources, etc).

   Possible valid transitions: set parameters, prepare, start, release.

3. Output only: the driver transfers data for pre-buffing.

4. START

   The device starts the stream (unmute, putting into running state, etc).

   Possible valid transitions: stop.

5. The driver transfers data to/from the stream.

6. STOP

   The device stops the stream (mute, putting into non-running state, etc).

   Possible valid transitions: start, release.

7. RELEASE

   The device releases the stream (frees resources, etc).

   Possible valid transitions: set parameters, prepare.

#### VIRTIO_SND_R_PCM_INFO

Query information about the available streams.

The request consists of the virtio_snd_query_info structure
(see {ref}`sec:device-types-sound-device-device-operation-item-information-request`).
The response consists of the virtio_snd_hdr structure, followed by the following
stream information structures:

```c
/* supported PCM stream features */
enum {
    VIRTIO_SND_PCM_F_SHMEM_HOST = 0,
    VIRTIO_SND_PCM_F_SHMEM_GUEST,
    VIRTIO_SND_PCM_F_MSG_POLLING,
    VIRTIO_SND_PCM_F_EVT_SHMEM_PERIODS,
    VIRTIO_SND_PCM_F_EVT_XRUNS
};

/* supported PCM sample formats */
enum {
    /* analog formats (width / physical width) */
    VIRTIO_SND_PCM_FMT_IMA_ADPCM = 0,   /*  4 /  4 bits */
    VIRTIO_SND_PCM_FMT_MU_LAW,          /*  8 /  8 bits */
    VIRTIO_SND_PCM_FMT_A_LAW,           /*  8 /  8 bits */
    VIRTIO_SND_PCM_FMT_S8,              /*  8 /  8 bits */
    VIRTIO_SND_PCM_FMT_U8,              /*  8 /  8 bits */
    VIRTIO_SND_PCM_FMT_S16,             /* 16 / 16 bits */
    VIRTIO_SND_PCM_FMT_U16,             /* 16 / 16 bits */
    VIRTIO_SND_PCM_FMT_S18_3,           /* 18 / 24 bits */
    VIRTIO_SND_PCM_FMT_U18_3,           /* 18 / 24 bits */
    VIRTIO_SND_PCM_FMT_S20_3,           /* 20 / 24 bits */
    VIRTIO_SND_PCM_FMT_U20_3,           /* 20 / 24 bits */
    VIRTIO_SND_PCM_FMT_S24_3,           /* 24 / 24 bits */
    VIRTIO_SND_PCM_FMT_U24_3,           /* 24 / 24 bits */
    VIRTIO_SND_PCM_FMT_S20,             /* 20 / 32 bits */
    VIRTIO_SND_PCM_FMT_U20,             /* 20 / 32 bits */
    VIRTIO_SND_PCM_FMT_S24,             /* 24 / 32 bits */
    VIRTIO_SND_PCM_FMT_U24,             /* 24 / 32 bits */
    VIRTIO_SND_PCM_FMT_S32,             /* 32 / 32 bits */
    VIRTIO_SND_PCM_FMT_U32,             /* 32 / 32 bits */
    VIRTIO_SND_PCM_FMT_FLOAT,           /* 32 / 32 bits */
    VIRTIO_SND_PCM_FMT_FLOAT64,         /* 64 / 64 bits */
    /* digital formats (width / physical width) */
    VIRTIO_SND_PCM_FMT_DSD_U8,          /*  8 /  8 bits */
    VIRTIO_SND_PCM_FMT_DSD_U16,         /* 16 / 16 bits */
    VIRTIO_SND_PCM_FMT_DSD_U32,         /* 32 / 32 bits */
    VIRTIO_SND_PCM_FMT_IEC958_SUBFRAME  /* 32 / 32 bits */
};

/* supported PCM frame rates */
enum {
    VIRTIO_SND_PCM_RATE_5512 = 0,
    VIRTIO_SND_PCM_RATE_8000,
    VIRTIO_SND_PCM_RATE_11025,
    VIRTIO_SND_PCM_RATE_16000,
    VIRTIO_SND_PCM_RATE_22050,
    VIRTIO_SND_PCM_RATE_32000,
    VIRTIO_SND_PCM_RATE_44100,
    VIRTIO_SND_PCM_RATE_48000,
    VIRTIO_SND_PCM_RATE_64000,
    VIRTIO_SND_PCM_RATE_88200,
    VIRTIO_SND_PCM_RATE_96000,
    VIRTIO_SND_PCM_RATE_176400,
    VIRTIO_SND_PCM_RATE_192000,
    VIRTIO_SND_PCM_RATE_384000,
    VIRTIO_SND_PCM_RATE_12000,
    VIRTIO_SND_PCM_RATE_24000
};

struct virtio_snd_pcm_info {
    struct virtio_snd_info hdr;
    le32 features; /* 1 << VIRTIO_SND_PCM_F_XXX */
    le64 formats; /* 1 << VIRTIO_SND_PCM_FMT_XXX */
    le64 rates; /* 1 << VIRTIO_SND_PCM_RATE_XXX */
    u8 direction;
    u8 channels_min;
    u8 channels_max;

    u8 padding[5];
};
```

The structure contains the following device-writable fields:

`features`
: indicates a bit map of the supported features, which can
  be negotiated by setting the stream parameters:

  - VIRTIO_SND_PCM_F_SHMEM_HOST - supports sharing a host memory with a guest,

  - VIRTIO_SND_PCM_F_SHMEM_GUEST - supports sharing a guest memory with a host,

  - VIRTIO_SND_PCM_F_MSG_POLLING - supports polling mode for message-based
    transport,

  - VIRTIO_SND_PCM_F_EVT_SHMEM_PERIODS - supports elapsed period notifications
    for shared memory transport,

  - VIRTIO_SND_PCM_F_EVT_XRUNS - supports underrun/overrun notifications.

`formats`
: indicates a supported sample format bit map.

`rates`
: indicates a supported frame rate bit map.

`direction`
: indicates the direction of data flow (VIRTIO_SND_D_*).

`channels_min`
: indicates a minimum number of supported channels.

`channels_max`
: indicates a maximum number of supported channels.

Only interleaved samples are supported.

(devicenormative:device-types-sound-device-device-operation-pcm-stream-information)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Stream Information

- The device MUST NOT set undefined feature, format, rate and direction
  values.

- The device MUST initialize the `padding` bytes to 0.

(sec:device-types-sound-device-device-operation-pcm-stream-parameters)=
#### VIRTIO_SND_R_PCM_SET_PARAMS

Set selected stream parameters for the specified stream ID.

The request uses the following structure and layout definitions:

```c
struct virtio_snd_pcm_set_params {
    struct virtio_snd_pcm_hdr hdr; /* .code = VIRTIO_SND_R_PCM_SET_PARAMS */
    le32 buffer_bytes;
    le32 period_bytes;
    le32 features; /* 1 << VIRTIO_SND_PCM_F_XXX */
    u8 channels;
    u8 format;
    u8 rate;

    u8 padding;
};
```

The request contains the following device-readable fields:

`buffer_bytes`
: specifies the size of the hardware buffer used by
  the driver.

`period_bytes`
: specifies the size of the hardware period used by
  the driver.

`features`
: specifies a selected feature bit map:

  - VIRTIO_SND_PCM_F_SHMEM_HOST - use shared memory allocated by the host
    (is a placeholder and MUST NOT be selected at the moment),

  - VIRTIO_SND_PCM_F_SHMEM_GUEST - use shared memory allocated by the guest
    (is a placeholder and MUST NOT be selected at the moment),

  - VIRTIO_SND_PCM_F_MSG_POLLING - suppress available buffer notifications
    for tx and rx queues (device should poll virtqueue),

  - VIRTIO_SND_PCM_F_EVT_SHMEM_PERIODS - enable elapsed period notifications
    for shared memory transport,

  - VIRTIO_SND_PCM_F_EVT_XRUNS - enable underrun/overrun notifications.

`channels`
: specifies a selected number of channels.

`format`
: specifies a selected sample format (VIRTIO_SND_PCM_FMT_*).

`rate`
: specifies a selected frame rate (VIRTIO_SND_PCM_RATE_*).

(devicenormative:device-types-sound-device-device-operation-pcm-stream-parameters)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Stream Parameters

- If the device has an intermediate buffer, its size MUST be no less than
  the specified `buffer_bytes` value.

(drivernormative:device-types-sound-device-device-operation-pcm-stream-parameters)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Stream Parameters

- `period_bytes` MUST be a divider `buffer_bytes`, i.e. `buffer_bytes` % `period_bytes` == 0.

- The driver MUST NOT set undefined feature, format and rate values.

- The driver MUST NOT set the feature, format, and rate that are not specified
  in the stream configuration.

- The driver MUST NOT set the `channels` value as less than the `channels_min`
  or greater than the `channels_max` values specified in the stream configuration.

- The driver MUST NOT set the VIRTIO_SND_PCM_F_SHMEM_HOST and VIRTIO_SND_PCM_F_SHMEM_GUEST
  bits at the same time.

- The driver MUST initialize the `padding` byte to 0.

- If the bits associated with the shared memory are not selected, the driver
  MUST use the tx and rx queues for data transfer
  (see {ref}`sec:device-types-sound-device-device-operation-pcm-io-messages`).

#### VIRTIO_SND_R_PCM_PREPARE

Prepare a stream with specified stream ID.

#### VIRTIO_SND_R_PCM_RELEASE

Release a stream with specified stream ID.

(devicenormative:device-types-sound-device-device-operation-pcm-stream-release)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Stream Release

- The device MUST complete all pending I/O messages for the specified
  stream ID.

- The device MUST NOT complete the control request while there are pending
  I/O messages for the specified stream ID.

#### VIRTIO_SND_R_PCM_START

Start a stream with specified stream ID.

#### VIRTIO_SND_R_PCM_STOP

Stop a stream with specified stream ID.

### PCM Notifications

The device can announce support for different PCM events using feature bits
in the stream information structure. To enable notifications, the driver
must negotiate these features using the set stream parameters request
(see {numref}`{number} <sec:device-types-sound-device-device-operation-pcm-stream-parameters>`).

PCM stream notifications consist of a virtio_snd_event structure, which has the
following device-writable fields:

`hdr`
: indicates a PCM stream event type:

  - VIRTIO_SND_EVT_PCM_PERIOD_ELAPSED - a hardware buffer period has elapsed,
    the period size is controlled using the `period_bytes` field.

  - VIRTIO_SND_EVT_PCM_XRUN - an underflow for the output stream or an overflow
    for the input stream has occurred.

`data`
: indicates a PCM stream identifier from 0 to `streams` - 1.

(sec:device-types-sound-device-device-operation-pcm-io-messages)=
### PCM I/O Messages

An I/O message consists of the header part, followed by the buffer, and then
the status part.

```c
/* an I/O header */
struct virtio_snd_pcm_xfer {
    le32 stream_id;
};

/* an I/O status */
struct virtio_snd_pcm_status {
    le32 status;
    le32 latency_bytes;
};
```

The header part consists of the following device-readable field:

`stream_id`
: specifies a PCM stream identifier from 0 to `streams` - 1.

The status part consists of the following device-writable fields:

`status`
: contains VIRTIO_SND_S_OK if an operation is successful,
  and VIRTIO_SND_S_IO_ERR otherwise.

`latency_bytes`
: indicates the current device latency.

Since all buffers in the queue (with one exception) should be of the size
`period_bytes`, the completion of such an I/O request can be considered an
elapsed period notification.

#### Output Stream

In case of an output stream, the header is followed by a device-readable buffer
containing PCM frames for writing to the device. All messages are placed into
the tx queue.

(devicenormative:device-types-sound-device-device-operation-pcm-output-stream)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Output Stream

- The device MUST NOT complete the I/O request until the buffer is totally
  consumed.

(drivernormative:device-types-sound-device-device-operation-pcm-output-stream)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Output Stream

- The driver SHOULD populate the tx queue with `period_bytes` sized
  buffers. The only exception is the end of the stream.

- The driver MUST NOT place device-writable buffers into the tx queue.

#### Input Stream

In case of an input stream, the header is followed by a device-writable buffer
being populated with PCM frames from the device. All messages are placed into
the rx queue.

A used descriptor specifies the length of the buffer that was written by the
device. It should be noted that the length value contains the size of the
virtio_snd_pcm_status structure plus the size of the recorded frames.

(devicenormative:device-types-sound-device-device-operation-pcm-input-stream)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Input Stream

- The device MUST NOT complete the I/O request until the buffer is full.
  The only exception is the end of the stream.

(drivernormative:device-types-sound-device-device-operation-pcm-input-stream)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Input Stream

- The driver SHOULD populate the rx queue with `period_bytes` sized
  empty buffers before starting the stream.

- The driver MUST NOT place device-readable buffers into the rx queue.

(sec:device-types-sound-device-device-operation-channel-map-control-messages)=
### Channel Map Control Messages

A device can provide one or more channel maps assigned to all streams with
the same data flow direction in the same function group.

#### VIRTIO_SND_R_CHMAP_INFO

Query information about the available channel maps.

The request consists of the virtio_snd_query_info structure
(see {ref}`sec:device-types-sound-device-device-operation-item-information-request`).
The response consists of the virtio_snd_hdr structure, followed by the following
channel map information structures:

```c
/* standard channel position definition */
enum {
    VIRTIO_SND_CHMAP_NONE = 0,  /* undefined */
    VIRTIO_SND_CHMAP_NA,        /* silent */
    VIRTIO_SND_CHMAP_MONO,      /* mono stream */
    VIRTIO_SND_CHMAP_FL,        /* front left */
    VIRTIO_SND_CHMAP_FR,        /* front right */
    VIRTIO_SND_CHMAP_RL,        /* rear left */
    VIRTIO_SND_CHMAP_RR,        /* rear right */
    VIRTIO_SND_CHMAP_FC,        /* front center */
    VIRTIO_SND_CHMAP_LFE,       /* low frequency (LFE) */
    VIRTIO_SND_CHMAP_SL,        /* side left */
    VIRTIO_SND_CHMAP_SR,        /* side right */
    VIRTIO_SND_CHMAP_RC,        /* rear center */
    VIRTIO_SND_CHMAP_FLC,       /* front left center */
    VIRTIO_SND_CHMAP_FRC,       /* front right center */
    VIRTIO_SND_CHMAP_RLC,       /* rear left center */
    VIRTIO_SND_CHMAP_RRC,       /* rear right center */
    VIRTIO_SND_CHMAP_FLW,       /* front left wide */
    VIRTIO_SND_CHMAP_FRW,       /* front right wide */
    VIRTIO_SND_CHMAP_FLH,       /* front left high */
    VIRTIO_SND_CHMAP_FCH,       /* front center high */
    VIRTIO_SND_CHMAP_FRH,       /* front right high */
    VIRTIO_SND_CHMAP_TC,        /* top center */
    VIRTIO_SND_CHMAP_TFL,       /* top front left */
    VIRTIO_SND_CHMAP_TFR,       /* top front right */
    VIRTIO_SND_CHMAP_TFC,       /* top front center */
    VIRTIO_SND_CHMAP_TRL,       /* top rear left */
    VIRTIO_SND_CHMAP_TRR,       /* top rear right */
    VIRTIO_SND_CHMAP_TRC,       /* top rear center */
    VIRTIO_SND_CHMAP_TFLC,      /* top front left center */
    VIRTIO_SND_CHMAP_TFRC,      /* top front right center */
    VIRTIO_SND_CHMAP_TSL,       /* top side left */
    VIRTIO_SND_CHMAP_TSR,       /* top side right */
    VIRTIO_SND_CHMAP_LLFE,      /* left LFE */
    VIRTIO_SND_CHMAP_RLFE,      /* right LFE */
    VIRTIO_SND_CHMAP_BC,        /* bottom center */
    VIRTIO_SND_CHMAP_BLC,       /* bottom left center */
    VIRTIO_SND_CHMAP_BRC        /* bottom right center */
};

/* maximum possible number of channels */
#define VIRTIO_SND_CHMAP_MAX_SIZE 18

struct virtio_snd_chmap_info {
    struct virtio_snd_info hdr;
    u8 direction;
    u8 channels;
    u8 positions[VIRTIO_SND_CHMAP_MAX_SIZE];
};
```

The structure contains the following device-writable fields:

`direction`
: indicates the direction of data flow (VIRTIO_SND_D_*).

`channels`
: indicates the number of valid channel position values.

`positions`
: indicates channel position values (VIRTIO_SND_CHMAP_*).

(devicenormative:device-types-sound-device-device-operation-channel-map-information)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Channel Map Information

- The device MUST NOT set undefined direction values.

- The device MUST NOT set the channels value to more than VIRTIO_SND_CHMAP_MAX_SIZE.

(sec:device-types-sound-device-device-operation-control-elements)=
### Control Elements

Control elements can be used to set the volume level, mute/unmute the audio
signal, switch different modes/states of the virtual sound device, etc. Design
of virtual audio controls is based on and derived from ALSA audio controls.

The device informs about the support of audio controls by setting the
VIRTIO_SND_F_CTLS feature bit. If VIRTIO_SND_F_CTLS has been negotiated, the
following messages are available for manipulation of control elements.

A control request has, or consists of, a common header with the following
layout structure:

```c
struct virtio_snd_ctl_hdr {
    struct virtio_snd_hdr hdr;
    le32 control_id;
};
```

The header consists of the following device-readable fields:

`hdr`
: specifies request type (VIRTIO_SND_R_CTL_*).

`control_id`
: specifies a control element identifier from 0 to
  `virtio_snd_config::controls` - 1.

#### Query information

The VIRTIO_SND_R_CTL_INFO control message is used to query basic information
about the available control elements.

The request consists of the virtio_snd_query_info structure
(see {ref}`sec:device-types-sound-device-device-operation-item-information-request`).
The response consists of the virtio_snd_hdr structure, followed by the following
control element information structures:

```c
enum {
    VIRTIO_SND_CTL_ROLE_UNDEFINED = 0,
    VIRTIO_SND_CTL_ROLE_VOLUME,
    VIRTIO_SND_CTL_ROLE_MUTE,
    VIRTIO_SND_CTL_ROLE_GAIN
};

enum {
    VIRTIO_SND_CTL_TYPE_BOOLEAN = 0,
    VIRTIO_SND_CTL_TYPE_INTEGER,
    VIRTIO_SND_CTL_TYPE_INTEGER64,
    VIRTIO_SND_CTL_TYPE_ENUMERATED,
    VIRTIO_SND_CTL_TYPE_BYTES,
    VIRTIO_SND_CTL_TYPE_IEC958
};

enum {
    VIRTIO_SND_CTL_ACCESS_READ = 0,
    VIRTIO_SND_CTL_ACCESS_WRITE,
    VIRTIO_SND_CTL_ACCESS_VOLATILE,
    VIRTIO_SND_CTL_ACCESS_INACTIVE,
    VIRTIO_SND_CTL_ACCESS_TLV_READ,
    VIRTIO_SND_CTL_ACCESS_TLV_WRITE,
    VIRTIO_SND_CTL_ACCESS_TLV_COMMAND
};

struct virtio_snd_ctl_info {
    struct virtio_snd_info hdr;
    le32 role;
    le32 type;
    le32 access; /* 1 << VIRTIO_SND_CTL_ACCESS_XXX */
    le32 count;
    le32 index;
    u8 name[44];
    union {
        struct {
            le32 min;
            le32 max;
            le32 step;
        } integer;
        struct {
            le64 min;
            le64 max;
            le64 step;
        } integer64;
        struct {
            le32 items;
        } enumerated;
    } value;
};
```

The structure contains the following device-writable fields:

`role`
: indicates a role for the element. If the field value
  is not equal to UNDEFINED, then the least significant bit indicates the direction
  of data flow (VIRTIO_SND_D_*), and (`role` & 0xfffffffe) >> 1 is equal to
  one of the following values (VIRTIO_SND_CTL_ROLE_*):

  VOLUME
  : is for a volume control.

  MUTE
  : is for a mute switch.

  GAIN
  : is for a gain control.

`type`
: indicates the element value type (VIRTIO_SND_CTL_TYPE_*):

  BOOLEAN
  : This is a special case of the INTEGER type, which can take only
    two values: 0 (off) and 1 (on).

  INTEGER
  : 32-bit integer values.

  INTEGER64
  : 64-bit integer values.

  ENUMERATED
  : The value is represented by an array of ASCII strings.

  BYTES
  : 8-bit integer values.

  IEC958
  : This element is connected to the digital audio interface.
    The value is in the form of the virtio_snd_ctl_iec958 structure.

`access`
: indicates a bit mask describing access rights to the
  element (VIRTIO_SND_CTL_ACCESS_*):

  READ
  : It is possible to read the value.

  WRITE
  : It is possible to write (change) the value.

  VOLATILE
  : The value may be changed without a notification.

  INACTIVE
  : The element does actually nothing, but may be updated.

  TLV_READ
  : It is possible to read metadata.

  TLV_WRITE
  : It is possible to write (change) metadata.

  TLV_COMMAND
  : It is possible to execute a command for metadata.

`count`
: indicates the number of `type` members that represent
  the value of the element.

`index`
: indicates the index for an element with a non-unique `name`.

`name`
: indicates the name identifier string for the element.

`value`
: indicates some additional information about the value for
  certain types of elements:

  `integer`
  : —

  `integer64`
  : `min` and `max` indicate minimum and maximum
    element values. `step` indicates a fixed step size for changing the element
    value between minimum and maximum values. The special value 0 means that the step
    has variable size.

  `enumerated`
  : `items` indicates the number of items from which
    the element value can be selected.

To query an array of items for elements with the ENUMERATED type, an additional
VIRTIO_SND_R_CTL_ENUM_ITEMS control message is used. The request consists of the
virtio_snd_ctl_hdr structure. The response consists of the virtio_snd_hdr structure,
followed by an array of size `value.enumerated.items`, consisting of the following
structures:

```c
struct virtio_snd_ctl_enum_item {
    u8 item[64];
};
```

The structure contains the only device-writable field:

`item`
: indicates the name of an available element option.

(devicenormative:device-types-sound-device-device-operation-control-element-information)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Control Element Information

- The device MUST NOT set undefined `role`, `type` and
  `access` values.

- The device MUST set the `count` to a value other than zero. The maximum
  allowed value depends on the element type:

  BOOLEAN
  : 128

  INTEGER
  : 128

  INTEGER64
  : 64

  ENUMERATED
  : 128

  BYTES
  : 512

  IEC958
  : 1

- The device MUST set `name` and `item` fields to a non-empty
  0-terminated ASCII strings.

- The device MUST ensure that the combination (`name`, `index`)
  is unique for each available element.

#### Value

If the element has VIRTIO_SND_CTL_ACCESS_READ access right, then the driver
can issue VIRTIO_SND_R_CTL_READ request to the device to read the element's
value.

If the element has VIRTIO_SND_CTL_ACCESS_WRITE access right, then the driver
can issue VIRTIO_SND_R_CTL_WRITE request to the device to write the element's
value.

The following structure and layout definitions are used in read and write requests:

```c
struct virtio_snd_ctl_iec958 {
    u8 status[24];      /* AES/IEC958 channel status bits */
    u8 subcode[147];    /* AES/IEC958 subcode bits */
    u8 pad;             /* nothing */
    u8 dig_subframe[4]; /* AES/IEC958 subframe bits */
};

struct virtio_snd_ctl_value {
    union {
        le32 integer[128];
        le64 integer64[64];
        le32 enumerated[128];
        u8 bytes[512];
        struct virtio_snd_ctl_iec958 iec958;
    } value;
};
```

The element value structure consists of a single `value` union, which
contains the following fields:

`integer`
: specifies values for an element of type BOOLEAN or
  INTEGER.

`integer64`
: specifies values for an element of type INTEGER64.

`enumerated`
: specifies indexes of items for an element of type
  ENUMERATED.

`bytes`
: specifies values for an element of type BYTES.

`iec958`
: specifies a value for an element of type IEC958.

For all types, except for IEC958, the array contains `count` values
(the `count` is reported in the element information structure).

A read request consists of a (device-readable) virtio_snd_ctl_hdr structure
containing request, followed by (device-writable) virtio_snd_hdr and
virtio_snd_ctl_value structures, into which the status of the request and
the current value of the element will be written.

A write request consists of (device-readable) virtio_snd_ctl_hdr and
virtio_snd_ctl_value structures containing request and the new element value,
followed by (device-writable) virtio_snd_hdr structure, into which the status
of the request will be written.

(drivernormative:device-types-sound-device-device-operation-control-element-value)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Control Element Value

- The driver MUST NOT send READ request if the element does not have ACCESS_READ access right.

- The driver MUST NOT send WRITE request if the element does not have ACCESS_WRITE access right.

#### Metadata

Metadata can be used to provide additional (arbitrary) information about the
element (e.g. dB range).

If the element has VIRTIO_SND_CTL_ACCESS_TLV_READ access right, then the driver
can issue VIRTIO_SND_R_CTL_TLV_READ request to the device to read the element's
metadata.

If the element has VIRTIO_SND_CTL_ACCESS_TLV_WRITE access right, then the driver
can issue VIRTIO_SND_R_CTL_TLV_WRITE request to the device to write the element's
metadata.

If the element has VIRTIO_SND_CTL_ACCESS_TLV_COMMAND access right, then the driver
can issue VIRTIO_SND_R_CTL_TLV_COMMAND request to the device to execute a command
for element's metadata.

All information related to metadata is presented in the form of TLV (Type-Length-Value):

```c
struct virtio_snd_ctl_tlv {
    le32 type;
    le32 length;
    le32 value[];
};
```

The structure contains the following fields:

`type`
: specifies metadata type. ALSA defines several standard metadata
  types for control elements, details of which can be found in various ALSA documentation.
  Device implementers can also define their own types and formats.

`length`
: specifies the `value` length in bytes aligned to 4.

`value`
: contains metadata in form of an array of 4-byte integers.

A read request consists of a (device-readable) virtio_snd_ctl_hdr structure
containing request, followed by (device-writable) virtio_snd_hdr and
virtio_snd_ctl_tlv structures, into which the status of the request and
element's metadata will be written.

A write and command requests consist of (device-readable) virtio_snd_ctl_hdr and
virtio_snd_ctl_tlv structures containing request and element's metadata/command
content, followed by (device-writable) virtio_snd_hdr structure, into which the
status of the request will be written.

(devicenormative:device-types-sound-device-device-operation-control-element-metadata)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Control Element Metadata

- For a read request, if there is not enough space in the `value` field,
  the device SHOULD write as much as it can and successfully complete the request.

(drivernormative:device-types-sound-device-device-operation-control-element-metadata)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Control Element Metadata

- The driver MUST NOT send TLV_READ request if the element does not have
  ACCESS_TLV_READ access right.

- The driver MUST NOT send TLV_WRITE request if the element does not have
  ACCESS_TLV_WRITE access right.

- The driver MUST NOT send TLV_COMMAND request if the element does not have
  ACCESS_TLV_COMMAND access right.

- The driver MUST NOT submit the `value` field larger than 65536 bytes.

#### Notifications

The notification uses the following structure and layout definitions:

```c
enum {
    VIRTIO_SND_CTL_EVT_MASK_VALUE = 0,
    VIRTIO_SND_CTL_EVT_MASK_INFO,
    VIRTIO_SND_CTL_EVT_MASK_TLV
};

struct virtio_snd_ctl_event {
    struct virtio_snd_hdr hdr; /* .code = VIRTIO_SND_EVT_CTL_NOTIFY */
    le16 control_id;
    le16 mask; /* 1 << VIRTIO_SND_CTL_EVT_MASK_XXX */
};
```

The structure contains the following device-writable fields:

`control_id`
: indicates a control element identifier from 0 to
  `virtio_snd_config::controls` - 1.

`mask`
: indicates a bit mask describing the reason(s) for sending
  the notification (VIRTIO_SND_CTL_EVT_MASK_*):

  VALUE
  : means the element's value has changed.

  INFO
  : means the element's information has changed.

  TLV
  : means the element's metadata has changed.

(devicenormative:device-types-sound-device-device-operation-control-element-notifications)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Control Element Notifications

- The device MUST NOT set undefined `mask` values.

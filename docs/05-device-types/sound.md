(sec:device-types-sound-device)=
# 声音设备

virtio 声卡是一个虚拟音频设备，支持输入和输出 PCM 流。

设备通过控制请求进行管理，并可以通过专用队列发送各种通知。驱动可以使用基于消息的传输方式或共享内存来传输 PCM 帧。

本规范有一小部分复用了高清晰度音频规范（{ref}`HDA <intro:hda>`）中已有的布局和取值。这样可以提供相同的功能，并在以下两种情况下提供便利：

1. 实现通用的声音驱动；

2. 将声音驱动作为高清晰度音频子系统的一部分来实现。

(sec:device-types-sound-device-device-id)=
## 设备 ID

25

(sec:device-types-sound-device-virtqueues)=
## virtqueue

0
: controlq

1
: eventq

2
: txq

3
: rxq

控制队列用于从驱动向设备发送控制消息。

事件队列用于从设备向驱动发送通知。

tx 队列用于为输出流发送 PCM 帧。

rx 队列用于从输入流接收 PCM 帧。

(sec:device-types-sound-device-feature-bits)=
## 特性位

VIRTIO_SND_F_CTLS (0)
: 设备支持控制项。

(sec:device-types-sound-device-device-configuration-layout)=
## 设备配置布局

```c
struct virtio_snd_config {
    le32 jacks;
    le32 streams;
    le32 chmaps;
    le32 controls;
};
```

配置空间包含以下字段：

`jacks`
: （驱动只读）表明所有可用插孔的总数。

`streams`
: （驱动只读）表明所有可用 PCM 流的总数。

`chmaps`
: （驱动只读）表明所有可用声道映射的总数。

`controls`
: （驱动只读）表明所有可用控制项的总数，前提是协商了 VIRTIO_SND_F_CTLS。

## 设备初始化

1. 配置控制队列、事件队列、tx 队列和 rx 队列。

2. 读取 `jacks` 字段，并发送控制请求查询可用插孔的信息。

3. 读取 `streams` 字段，并发送控制请求查询可用 PCM 流的信息。

4. 读取 `chmaps` 字段，并发送控制请求查询可用声道映射的信息。

5. 若协商了 VIRTIO_SND_F_CTLS，读取 `controls` 字段，并发送控制请求查询可用控制项的信息。

6. 在事件队列中放入空缓冲区。

(drivernormative:device-types-sound-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

- 若未协商 VIRTIO_SND_F_CTLS，驱动**不得**读取 `controls` 字段。

- 驱动**必须**在事件队列中放入空缓冲区，每个缓冲区的大小至少为 struct virtio_snd_event 的大小。

- 驱动**不得**将设备可读缓冲区放入事件队列。

(sec:device-types-sound-device-device-operation)=
## 设备操作

所有控制消息都放入控制队列，所有通知都放入事件队列。它们使用以下布局结构和定义：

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

通用控制消息由请求部分和响应部分组成。

请求部分包含一个公共头部（或仅由该公共头部构成），该头部含有以下设备可读字段：

`code`
: 指明设备请求类型（VIRTIO_SND_R_*）。

响应部分包含一个公共头部（或仅由该公共头部构成），该头部含有以下设备可写字段：

`code`
: 表示设备请求的状态（VIRTIO_SND_S_*）。

状态字段可以取下列值：

- VIRTIO_SND_S_OK——成功。

- VIRTIO_SND_S_BAD_MSG——控制消息格式错误，或包含无效参数。

- VIRTIO_SND_S_NOT_SUPP——所请求的操作或参数不受支持。

- VIRTIO_SND_S_IO_ERR——发生了 I/O 错误。

请求部分之后可以跟随额外的设备可读载荷，响应部分之后也可以跟随额外的设备可写载荷。

事件通知包含以下设备可写字段：

`hdr`
: 指明事件类型（VIRTIO_SND_EVT_*）。

`data`
: 表示可选的事件数据。

对于参与音频数据交换的所有实体，设备使用下列数据流方向之一：

```c
enum {
    VIRTIO_SND_D_OUTPUT = 0,
    VIRTIO_SND_D_INPUT
};
```

(sec:device-types-sound-device-device-operation-item-information-request)=
### 条目信息请求

一种特殊的控制消息用于请求任意类型配置条目的信息。请求部分使用以下结构定义：

```c
struct virtio_snd_query_info {
    struct virtio_snd_hdr hdr;
    le32 start_id;
    le32 count;
    le32 size;
};
```

请求包含以下设备可读字段：

`hdr`
: 指明具体的条目请求类型（VIRTIO_SND_R_*_INFO）。

`start_id`
: 指明条目的起始标识符（可用标识符的范围受设备配置空间中给出的该类条目总数限制）。

`count`
: 指明要请求其信息的条目数量（该类条目的总数在设备配置空间中给出）。

`size`
: 指明存放单个条目信息的结构的大小（用于向后兼容）。

响应由 virtio_snd_hdr 结构（含请求状态码）及其后的设备可写条目信息结构组成。每个信息结构都以如下公共头部开始：

```c
struct virtio_snd_info {
    le32 hda_fn_nid;
};
```

该头部包含如下字段：

`hda_fn_nid`
: 表示功能组节点标识符（见 {ref}`HDA <intro:hda>` 第 7.1.2 节）。该字段可用于将不同类型的资源关联起来（例如将插孔与流关联、将声道映射与流关联）。

(drivernormative:device-types-sound-device-item-information-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：条目信息请求

- 驱动设置 `start_id` 和 `count` 时，**不得**使 `start_id` + `count` 大于设备配置空间中给出的该类条目总数。

- 驱动**必须**为响应提供大小为 sizeof(struct virtio_snd_hdr) + `count` * `size` 字节的缓冲区。

(sec:device-types-sound-device-device-operation-relationships-with-hda)=
### 与高清晰度音频规范的关系

高清晰度音频规范引入了编解码器（codec），将其作为实现部分功能的硬件的一部分。编解码器的体系结构和能力由特殊节点构成的树结构描述，其中每个节点或者是功能模块（function module），或者是功能组（function group），详见 {ref}`HDA <intro:hda>`。

virtio 声音规范假定设备中只实现了一个编解码器。功能模块节点由条目信息结构模拟，功能组节点则由每个信息结构中的 `hda_fn_nid` 字段模拟。

(sec:device-types-sound-device-device-operation-jack-control-messages)=
### 插孔控制消息

插孔控制请求包含一个公共头部（或仅由该公共头部构成），其布局结构如下：

```c
struct virtio_snd_jack_hdr {
    struct virtio_snd_hdr hdr;
    le32 jack_id;
};
```

该头部由以下设备可读字段组成：

`hdr`
: 指明请求类型（VIRTIO_SND_R_JACK_*）。

`jack_id`
: 指明插孔标识符，取值从 0 到 `jacks` - 1。

#### VIRTIO_SND_R_JACK_INFO

查询可用插孔的信息。

请求由 virtio_snd_query_info 结构组成（见 {ref}`sec:device-types-sound-device-device-operation-item-information-request`）。响应由 virtio_snd_hdr 结构以及随后的如下插孔信息结构组成：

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

该结构包含以下设备可写字段：

`features`
: 表示支持的特性位图：

  - VIRTIO_SND_JACK_F_REMAP——支持插孔重映射。

`hda_reg_defconf`
: 表示引脚默认配置值（见 {ref}`HDA <intro:hda>` 第 7.3.3.31 节）。

`hda_reg_caps`
: 表示引脚能力值（见 {ref}`HDA <intro:hda>` 第 7.3.4.9 节）。

`connected`
: 表示插孔当前的连接状态（1 为已连接，0 为未连接）。

(devicenormative:device-types-sound-device-device-operation-jack-information)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：插孔信息

- 设备**不得**设置未定义的特性值。

- 设备**必须**把 `padding` 各字节初始化为 0。

#### VIRTIO_SND_R_JACK_REMAP

若插孔信息中设置了 VIRTIO_SND_JACK_F_REMAP 特性位，驱动可以发送控制请求，修改指定插孔 ID 的关联编号（association）和/或序号（sequence）。

该请求使用以下结构和布局定义：

```c
struct virtio_snd_jack_remap {
    struct virtio_snd_jack_hdr hdr; /* .code = VIRTIO_SND_R_JACK_REMAP */
    le32 association;
    le32 sequence;
};
```

请求包含以下设备可读字段：

`association`
: 指明所选的关联编号。

`sequence`
: 指明所选的序号。

### 插孔通知

插孔通知由 virtio_snd_event 结构构成，该结构含有以下设备可写字段：

`hdr`
: 指明插孔事件类型：

  - VIRTIO_SND_EVT_JACK_CONNECTED——外部设备已连接到该插孔。

  - VIRTIO_SND_EVT_JACK_DISCONNECTED——外部设备已从该插孔断开。

`data`
: 指明插孔标识符，取值从 0 到 `jacks` - 1。

(sec:device-types-sound-device-device-operation-pcm-control-messages)=
### PCM 控制消息

PCM 控制请求包含一个公共头部（或仅由该公共头部构成），其布局结构如下：

```c
struct virtio_snd_pcm_hdr {
    struct virtio_snd_hdr hdr;
    le32 stream_id;
};
```

该头部由以下设备可读字段组成：

`hdr`
: 指明请求类型（VIRTIO_SND_R_PCM_*）。

`stream_id`
: 指明 PCM 流标识符，取值从 0 到 `streams` - 1。

#### PCM 命令生命周期

PCM 流的命令生命周期如下：

1. SET PARAMETERS（设置参数）

   驱动与设备协商流参数（格式、传输方式等）。

   可能的合法状态转移：设置参数、准备。

2. PREPARE（准备）

   设备准备该流（分配资源等）。

   可能的合法状态转移：设置参数、准备、启动、释放。

3. 仅限输出流：驱动传输数据以进行预缓冲。

4. START（启动）

   设备启动该流（解除静音、进入运行状态等）。

   可能的合法状态转移：停止。

5. 驱动向流传输数据，或从流接收数据。

6. STOP（停止）

   设备停止该流（静音、进入非运行状态等）。

   可能的合法状态转移：启动、释放。

7. RELEASE（释放）

   设备释放该流（释放资源等）。

   可能的合法状态转移：设置参数、准备。

#### VIRTIO_SND_R_PCM_INFO

查询可用流的信息。

请求由 virtio_snd_query_info 结构组成（见 {ref}`sec:device-types-sound-device-device-operation-item-information-request`）。响应由 virtio_snd_hdr 结构以及随后的如下流信息结构组成：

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

该结构包含以下设备可写字段：

`features`
: 表示支持特性的位图，这些特性可以通过设置流参数来协商：

  - VIRTIO_SND_PCM_F_SHMEM_HOST——支持与客户机共享主机内存；

  - VIRTIO_SND_PCM_F_SHMEM_GUEST——支持与主机共享客户机内存；

  - VIRTIO_SND_PCM_F_MSG_POLLING——支持基于消息的传输方式下的轮询模式；

  - VIRTIO_SND_PCM_F_EVT_SHMEM_PERIODS——支持共享内存传输方式下的周期到期通知；

  - VIRTIO_SND_PCM_F_EVT_XRUNS——支持欠载/溢出通知。

`formats`
: 表示支持的采样格式位图。

`rates`
: 表示支持的帧率位图。

`direction`
: 表示数据流方向（VIRTIO_SND_D_*）。

`channels_min`
: 表示支持的最小声道数。

`channels_max`
: 表示支持的最大声道数。

只支持交织（interleaved）样本。

(devicenormative:device-types-sound-device-device-operation-pcm-stream-information)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：流信息

- 设备**不得**设置未定义的特性、格式、帧率和方向值。

- 设备**必须**把 `padding` 各字节初始化为 0。

(sec:device-types-sound-device-device-operation-pcm-stream-parameters)=
#### VIRTIO_SND_R_PCM_SET_PARAMS

为指定流 ID 的流设置所选的流参数。

该请求使用以下结构和布局定义：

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

请求包含以下设备可读字段：

`buffer_bytes`
: 指明驱动所用硬件缓冲区的大小。

`period_bytes`
: 指明驱动所用硬件周期的大小。

`features`
: 指明所选特性的位图：

  - VIRTIO_SND_PCM_F_SHMEM_HOST——使用由主机分配的共享内存（目前仅为占位符，**不得**选用）；

  - VIRTIO_SND_PCM_F_SHMEM_GUEST——使用由客户机分配的共享内存（目前仅为占位符，**不得**选用）；

  - VIRTIO_SND_PCM_F_MSG_POLLING——抑制 tx 队列和 rx 队列的可用缓冲区通知（设备应轮询 virtqueue）；

  - VIRTIO_SND_PCM_F_EVT_SHMEM_PERIODS——为共享内存传输方式启用周期到期通知；

  - VIRTIO_SND_PCM_F_EVT_XRUNS——启用欠载/溢出通知。

`channels`
: 指明所选的声道数。

`format`
: 指明所选的采样格式（VIRTIO_SND_PCM_FMT_*）。

`rate`
: 指明所选的帧率（VIRTIO_SND_PCM_RATE_*）。

(devicenormative:device-types-sound-device-device-operation-pcm-stream-parameters)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：流参数

- 若设备具有中间缓冲区，其大小**必须**不小于指定的 `buffer_bytes` 值。

(drivernormative:device-types-sound-device-device-operation-pcm-stream-parameters)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：流参数

- `period_bytes` **必须**能整除 `buffer_bytes`，即 `buffer_bytes` % `period_bytes` == 0。

- 驱动**不得**设置未定义的特性、格式和帧率值。

- 驱动**不得**设置流配置中未指定的特性、格式和帧率。

- 驱动**不得**将 `channels` 值设为小于流配置中指定的 `channels_min` 值，或大于流配置中指定的 `channels_max` 值。

- 驱动**不得**同时设置 VIRTIO_SND_PCM_F_SHMEM_HOST 和 VIRTIO_SND_PCM_F_SHMEM_GUEST 位。

- 驱动**必须**将 `padding` 字节初始化为 0。

- 若未选用与共享内存相关的位，驱动**必须**使用 tx 队列和 rx 队列传输数据（见 {ref}`sec:device-types-sound-device-device-operation-pcm-io-messages`）。

#### VIRTIO_SND_R_PCM_PREPARE

准备具有指定流 ID 的流。

#### VIRTIO_SND_R_PCM_RELEASE

释放具有指定流 ID 的流。

(devicenormative:device-types-sound-device-device-operation-pcm-stream-release)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：流释放

- 设备**必须**完成指定流 ID 上所有待处理的 I/O 消息。

- 当指定流 ID 上仍有待处理的 I/O 消息时，设备**不得**完成该控制请求。

#### VIRTIO_SND_R_PCM_START

启动具有指定流 ID 的流。

#### VIRTIO_SND_R_PCM_STOP

停止具有指定流 ID 的流。

### PCM 通知

设备可以通过流信息结构中的特性位，声明对不同 PCM 事件的支持。要启用通知，驱动必须使用设置流参数请求协商这些特性（见 {numref}`{number} <sec:device-types-sound-device-device-operation-pcm-stream-parameters>`）。

PCM 流通知由 virtio_snd_event 结构构成，该结构含有以下设备可写字段：

`hdr`
: 指明 PCM 流事件类型：

  - VIRTIO_SND_EVT_PCM_PERIOD_ELAPSED——硬件缓冲区的一个周期已经结束，周期大小由 `period_bytes` 字段控制。

  - VIRTIO_SND_EVT_PCM_XRUN——输出流发生了下溢，或输入流发生了上溢。

`data`
: 指明 PCM 流标识符，取值从 0 到 `streams` - 1。

(sec:device-types-sound-device-device-operation-pcm-io-messages)=
### PCM I/O 消息

I/O 消息依次由头部、缓冲区和状态部分组成。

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

头部由如下设备可读字段组成：

`stream_id`
: 指明 PCM 流标识符，取值从 0 到 `streams` - 1。

状态部分由如下设备可写字段组成：

`status`
: 操作成功时为 VIRTIO_SND_S_OK，否则为 VIRTIO_SND_S_IO_ERR。

`latency_bytes`
: 表示设备当前的时延。

由于队列中的所有缓冲区（只有一个例外）的大小都应为 `period_bytes`，此类 I/O 请求的完成可以视为一次周期到期通知。

#### 输出流

对于输出流，头部之后是一个设备可读缓冲区，其中包含要写入设备的 PCM 帧。所有消息都放入 tx 队列。

(devicenormative:device-types-sound-device-device-operation-pcm-output-stream)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：输出流

- 缓冲区被完全消费之前，设备**不得**完成该 I/O 请求。

(drivernormative:device-types-sound-device-device-operation-pcm-output-stream)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：输出流

- 驱动**应当**在 tx 队列中放入大小为 `period_bytes` 的缓冲区。唯一的例外是流的末尾。

- 驱动**不得**将设备可写缓冲区放入 tx 队列。

#### 输入流

对于输入流，头部之后是一个设备可写缓冲区，设备向其中填入 PCM 帧。所有消息都放入 rx 队列。

已用描述符指明设备写入缓冲区的长度。应当注意，该长度值是 virtio_snd_pcm_status 结构的大小与所录制帧的大小之和。

(devicenormative:device-types-sound-device-device-operation-pcm-input-stream)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：输入流

- 缓冲区填满之前，设备**不得**完成该 I/O 请求，唯一的例外是流的末尾。

(drivernormative:device-types-sound-device-device-operation-pcm-input-stream)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：输入流

- 启动流之前，驱动**应当**在 rx 队列中放入大小为 `period_bytes` 的空缓冲区。

- 驱动**不得**将设备可读缓冲区放入 rx 队列。

(sec:device-types-sound-device-device-operation-channel-map-control-messages)=
### 声道映射控制消息

设备可以提供一个或多个声道映射，这些声道映射分配给同一功能组中数据流方向相同的所有流。

#### VIRTIO_SND_R_CHMAP_INFO

查询可用声道映射的信息。

请求由 virtio_snd_query_info 结构组成（见 {ref}`sec:device-types-sound-device-device-operation-item-information-request`）。响应由 virtio_snd_hdr 结构以及随后的如下声道映射信息结构组成：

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

该结构包含以下设备可写字段：

`direction`
: 表示数据流方向（VIRTIO_SND_D_*）。

`channels`
: 表示有效声道位置值的个数。

`positions`
: 表示各声道位置值（VIRTIO_SND_CHMAP_*）。

(devicenormative:device-types-sound-device-device-operation-channel-map-information)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：声道映射信息

- 设备**不得**设置未定义的方向取值。

- 设备**不得**将 channels 值设为大于 VIRTIO_SND_CHMAP_MAX_SIZE。

(sec:device-types-sound-device-device-operation-control-elements)=
### 控制项

控制项可用于设置音量、将音频信号静音或取消静音、切换虚拟声音设备的不同模式/状态等。虚拟音频控制项的设计以 ALSA 音频控制项为基础，并由其派生而来。

设备通过设置 VIRTIO_SND_F_CTLS 特性位表明支持音频控制项。若协商了 VIRTIO_SND_F_CTLS，则可以使用以下消息操作控制项。

控制请求包含一个公共头部（或仅由该公共头部构成），其布局结构如下：

```c
struct virtio_snd_ctl_hdr {
    struct virtio_snd_hdr hdr;
    le32 control_id;
};
```

该头部由以下设备可读字段组成：

`hdr`
: 指明请求类型（VIRTIO_SND_R_CTL_*）。

`control_id`
: 指明控制项标识符，取值从 0 到 `virtio_snd_config::controls` - 1。

#### 查询信息

VIRTIO_SND_R_CTL_INFO 控制消息用来查询可用控制项的基本信息。

请求由 virtio_snd_query_info 结构组成（见 {ref}`sec:device-types-sound-device-device-operation-item-information-request`）。响应由 virtio_snd_hdr 结构以及随后的如下控制项信息结构组成：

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

该结构包含以下设备可写字段：

`role`
: 表示该控制项的角色。若该字段的值不等于 UNDEFINED，则最低有效位表示数据流方向（VIRTIO_SND_D_*），且 (`role` & 0xfffffffe) >> 1 等于下列值之一（VIRTIO_SND_CTL_ROLE_*）：

  VOLUME
  : 音量控制。

  MUTE
  : 静音开关。

  GAIN
  : 增益控制。

`type`
: 表示控制项的值类型（VIRTIO_SND_CTL_TYPE_*）：

  BOOLEAN
  : INTEGER 类型的特例，只能取两个值：0（关）和 1（开）。

  INTEGER
  : 32 位整数值。

  INTEGER64
  : 64 位整数值。

  ENUMERATED
  : 值由 ASCII 字符串数组表示。

  BYTES
  : 8 位整数值。

  IEC958
  : 该控制项连接到数字音频接口。其值采用 virtio_snd_ctl_iec958 结构的形式。

`access`
: 表示描述该控制项访问权限的位掩码（VIRTIO_SND_CTL_ACCESS_*）：

  READ
  : 可以读取该值。

  WRITE
  : 可以写入（修改）该值。

  VOLATILE
  : 该值可能在没有通知的情况下变化。

  INACTIVE
  : 该控制项实际上不起作用，但可以被更新。

  TLV_READ
  : 可以读取元数据。

  TLV_WRITE
  : 可以写入（修改）元数据。

  TLV_COMMAND
  : 可以执行针对元数据的命令。

`count`
: 表示用于表示该控制项值的 `type` 成员的个数。

`index`
: 表示 `name` 不唯一的控制项的索引。

`name`
: 表示该控制项的名称标识字符串。

`value`
: 对于某些类型的控制项，给出关于其取值的附加信息：

  `integer`
  : —

  `integer64`
  : `min` 和 `max` 表示控制项的最小值和最大值。`step` 表示在最小值与最大值之间改变控制项取值时的固定步长。特殊值 0 表示步长可变。

  `enumerated`
  : `items` 表示可供选择控制项取值的条目数量。

要查询 ENUMERATED 类型控制项的条目数组，需使用额外的 VIRTIO_SND_R_CTL_ENUM_ITEMS 控制消息。请求由 virtio_snd_ctl_hdr 结构组成。响应由 virtio_snd_hdr 结构及其后一个大小为 `value.enumerated.items` 的数组组成，数组元素为以下结构：

```c
struct virtio_snd_ctl_enum_item {
    u8 item[64];
};
```

该结构只含一个设备可写字段：

`item`
: 表示一个可用选项的名称。

(devicenormative:device-types-sound-device-device-operation-control-element-information)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：控制项信息

- 设备**不得**设置未定义的 `role`、`type` 和 `access` 取值。

- 设备**必须**把 `count` 设为非零值。允许的最大值取决于控制项类型：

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

- 设备**必须**把 `name` 和 `item` 字段设为非空、以 0 结尾的 ASCII 字符串。

- 设备**必须**确保（`name`, `index`）组合对每个可用控制项都是唯一的。

#### 取值

若控制项具有 VIRTIO_SND_CTL_ACCESS_READ 访问权限，驱动可以向设备发出 VIRTIO_SND_R_CTL_READ 请求，读取该控制项的值。

若控制项具有 VIRTIO_SND_CTL_ACCESS_WRITE 访问权限，驱动可以向设备发出 VIRTIO_SND_R_CTL_WRITE 请求，写入该控制项的值。

读请求和写请求使用以下结构和布局定义：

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

控制项取值结构只含一个 `value` 联合体，其中包含以下字段：

`integer`
: 为 BOOLEAN 或 INTEGER 类型的控制项给出取值。

`integer64`
: 为 INTEGER64 类型的控制项给出取值。

`enumerated`
: 为 ENUMERATED 类型的控制项给出条目索引。

`bytes`
: 为 BYTES 类型的控制项给出取值。

`iec958`
: 为 IEC958 类型的控制项给出取值。

对于除 IEC958 以外的所有类型，数组包含 `count` 个值（`count` 在控制项信息结构中给出）。

读请求由包含请求的（设备可读）virtio_snd_ctl_hdr 结构，以及其后的（设备可写）virtio_snd_hdr 和 virtio_snd_ctl_value 结构组成；请求状态和控制项的当前值将写入后两个结构。

写请求由包含请求和新控制项值的（设备可读）virtio_snd_ctl_hdr 和 virtio_snd_ctl_value 结构，以及其后的（设备可写）virtio_snd_hdr 结构组成；请求状态将写入该结构。

(drivernormative:device-types-sound-device-device-operation-control-element-value)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：控制项取值

- 若控制项没有 ACCESS_READ 访问权限，驱动**不得**发送 READ 请求。

- 若控制项没有 ACCESS_WRITE 访问权限，驱动**不得**发送 WRITE 请求。

#### 元数据

元数据可用于提供关于控制项的附加（任意）信息，例如 dB 范围。

若控制项具有 VIRTIO_SND_CTL_ACCESS_TLV_READ 访问权限，驱动可以向设备发出 VIRTIO_SND_R_CTL_TLV_READ 请求，读取该控制项的元数据。

若控制项具有 VIRTIO_SND_CTL_ACCESS_TLV_WRITE 访问权限，驱动可以向设备发出 VIRTIO_SND_R_CTL_TLV_WRITE 请求，写入该控制项的元数据。

若控制项具有 VIRTIO_SND_CTL_ACCESS_TLV_COMMAND 访问权限，驱动可以向设备发出 VIRTIO_SND_R_CTL_TLV_COMMAND 请求，执行针对该控制项元数据的命令。

所有与元数据相关的信息都以 TLV（类型-长度-值）形式呈现：

```c
struct virtio_snd_ctl_tlv {
    le32 type;
    le32 length;
    le32 value[];
};
```

该结构包含以下字段：

`type`
: 指明元数据类型。ALSA 为控制项定义了若干标准元数据类型，详细信息可参阅各类 ALSA 文档。设备实现者也可以定义自己的类型和格式。

`length`
: 指明 `value` 的长度（以字节为单位，按 4 字节对齐）。

`value`
: 以 4 字节整数数组的形式存放元数据。

读请求由包含请求的（设备可读）virtio_snd_ctl_hdr 结构，以及其后的（设备可写）virtio_snd_hdr 和 virtio_snd_ctl_tlv 结构组成；请求状态和控制项的元数据将写入后两个结构。

写请求和命令请求由包含请求和控制项元数据/命令内容的（设备可读）virtio_snd_ctl_hdr 和 virtio_snd_ctl_tlv 结构，以及其后的（设备可写）virtio_snd_hdr 结构组成；请求状态将写入该结构。

(devicenormative:device-types-sound-device-device-operation-control-element-metadata)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：控制项元数据

- 对于读请求，若 `value` 字段空间不足，设备**应当**尽可能多地写入，并成功完成该请求。

(drivernormative:device-types-sound-device-device-operation-control-element-metadata)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：控制项元数据

- 若控制项没有 ACCESS_TLV_READ 访问权限，驱动**不得**发送 TLV_READ 请求。

- 若控制项没有 ACCESS_TLV_WRITE 访问权限，驱动**不得**发送 TLV_WRITE 请求。

- 若控制项没有 ACCESS_TLV_COMMAND 访问权限，驱动**不得**发送 TLV_COMMAND 请求。

- 驱动提交的 `value` 字段**不得**超过 65536 字节。

#### 通知

通知使用以下结构和布局定义：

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

该结构包含以下设备可写字段：

`control_id`
: 指明控制项标识符，取值从 0 到 `virtio_snd_config::controls` - 1。

`mask`
: 表示描述发送该通知的一个或多个原因的位掩码（VIRTIO_SND_CTL_EVT_MASK_*）：

  VALUE
  : 表示控制项的取值发生了变化。

  INFO
  : 表示控制项的信息发生了变化。

  TLV
  : 表示控制项的元数据发生了变化。

(devicenormative:device-types-sound-device-device-operation-control-element-notifications)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：控制项通知

- 设备**不得**设置未定义的 `mask` 取值。
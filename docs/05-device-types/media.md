(sec:device-types-media-device)=
# 媒体设备

virtio 媒体设备沿用 V4L2 的模型（以及结构体），可以用来虚拟化摄像头、编解码设备，或者 V4L2 支持的任何其他设备。V4L2 结构体和 ioctl 的完整定义见 [V4L2 UAPI 文档](https://www.kernel.org/doc/html/latest/userspace-api/media/index.html)。

V4L2 是一套 UAPI，让权限较低的实体（用户态）能够使用权限较高的实体（内核）暴露的视频硬件。virtio-media 把这套 API 封装进 virtio，使它成为面向 V4L2 所支持各类视频设备的虚拟化 API：设备扮演内核的角色，驱动扮演用户态的角色。

因此，设备要负责呈现一个行为与真实 V4L2 设备一致的虚拟设备，供驱动控制。

需要说明的是，virtio-media 并不要求两侧使用 V4L2 设备驱动，也不要求任何一侧运行 Linux。V4L2 在这里只作为传输协议使用，两侧可以各自把它转换成自己想要的模型。

(sec:device-types-media-device-device-id)=
## 设备 ID

48

(sec:device-types-media-device-virtqueues)=
## virtqueue

0
: commandq——用于驱动的命令，以及设备对这些命令的响应。

1
: eventq——用于设备发给驱动的事件。

(sec:device-types-media-device-feature-bits)=
## 特性位

无

(sec:device-types-media-device-device-configuration-layout)=
## 设备配置布局

视频设备的配置空间使用下面的布局：

```c
struct virtio_media_config {
    le32 device_caps;
    le32 device_type;
    le8 card[32];
};
```

`device_caps`
: （驱动只读）表示设备能力的标志位，含义同
  [struct v4l2_capability](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/vidioc-querycap.html#c.V4L.v4l2_capability)。
  它对应 *struct video_device* 中的 `device_caps` 字段。

`device_type`
: （驱动只读）告知驱动视频设备的类型，对应设备的
  `vfl_devnode_type` 字段。

`card`
: （驱动只读）设备名称，是以 NUL 结尾的 UTF-8 字符串，对应
  *struct v4l2_capability* 中的 `card` 字段。如果该字段的字符
  被全部占满，则不必带 NUL 终止符。

## 设备初始化

驱动按下面的步骤初始化设备：

1. 从配置布局中读取 `device_caps` 和 `device_type` 字段，以识别设备。

2. 设置 `commandq` 和 `eventq` virtqueue。

3. 可以打开一个会话（见第 {numref}`{number} <sec:device-types-media-device-device-operation-open-device>` 节）来使用设备，
   并发送 V4L2 ioctl，以获取设备的更多信息，例如支持哪些格式、
   有哪些控制项。

(sec:device-types-media-device-device-operation)=
## 设备操作

驱动把命令排入命令队列，由设备处理。各命令返回的错误都是标准的[Linux 内核错误码](https://www.kernel.org/doc/html/latest/userspace-api/media/gen-errors.html)。例如驱动发来的命令含非法选项，设备在处理之后会返回 *EINVAL*。

设备把事件排入事件队列，由驱动处理。

### 命令 virtqueue

#### 设备操作：命令头部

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

命令由命令头 *virtio_media_cmd_header* 构成，其中包含如下设备可读字段：

`cmd`
: 指明设备请求类型（VIRTIO_MEDIA_CMD_*）。

响应由响应头 *virtio_media_resp_header* 构成，其中包含如下设备可写字段：

`status`
: 表示设备请求的状态。

设备成功执行命令时，status 字段的值为 0；执行失败时，status 字段的值为某个标准 Linux 错误码。

(drivernormative:device-types-media-device-device-operation-command-virtqueue)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：命令 virtqueue：会话

会话机制实现了设备的复用，让多项彼此独立的工作可以同时进行。开始操作之前，驱动需要打开一个会话，这相当于打开 V4L2 设备的 */dev/videoX* 文件。每个会话都会分配一个唯一 ID，后续操作即通过它来进行。

(sec:device-types-media-device-device-operation-open-device)=
#### 设备操作：打开设备

**VIRTIO_MEDIA_CMD_OPEN** 用于创建新会话。

这相当于对 V4L2 设备节点调用 *open*。驱动用 *virtio_media_cmd_open* 发送打开请求。

```c
struct virtio_media_cmd_open {
    struct virtio_media_cmd_header hdr;
};
```

设备用 *virtio_media_resp_open* 回应 *VIRTIO_MEDIA_CMD_OPEN*。

```c
struct virtio_media_resp_open {
    struct virtio_media_resp_header hdr;
    le32 session_id;
    le32 __reserved;
};
```

`session_id`
: 标识当前会话，其他命令（主要是 ioctl）用它来指定操作对象。

(devicenormative:device-types-media-device-device-operation-open-device)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：打开设备

成功时，设备**必须**把 *virtio_media_resp_open* 中的 `session_id` 设为一个未被其他已打开会话使用的整数。

#### 设备操作：关闭设备

**VIRTIO_MEDIA_CMD_CLOSE** 用于关闭一个活动会话。

这相当于对先前打开的 V4L2 设备节点调用 *close*，与该会话关联的所有资源都会被释放。

该命令不需要设备回应。

```c
struct virtio_media_cmd_close {
    struct virtio_media_cmd_header hdr;
    le32 session_id;
    le32 __reserved;
};
```

`session_id`
: 标识要关闭的会话。

(drivernormative:device-types-media-device-device-operation-close-device)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设备操作：关闭设备

排入该命令之后，该会话 ID **不得**再被使用，直到通过后续的 *VIRTIO_MEDIA_CMD_OPEN* 调用重新取得。

#### 设备操作：V4L2 ioctl

**VIRTIO_MEDIA_CMD_IOCTL** 用于在已打开的会话上执行 ioctl。

该命令让设备在 *session_id* 指定的会话上执行某个 `VIDIOC_*` ioctl。

```c
struct virtio_media_cmd_ioctl {
    struct virtio_media_cmd_header hdr;
    le32 session_id;
    le32 code;
    /* Followed by the relevant ioctl command payload as defined in the macro */
};
```

`session_id`
: 标识要执行 ioctl 的会话。

`code`
: 指定要执行的 `VIDIOC_*` ioctl 的编号。

编号取自 [videodev2.h](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/videodev.html) 头文件。该文件定义了 ioctl 的编号、载荷类型和方向。编号即 `_IO*` 宏的第二个参数。

例如 *VIDIOC_G_FMT* 的定义如下：

```c
#define VIDIOC_G_FMT _IOWR('V',  4, struct v4l2_format)
```

可见它的 ioctl 编号是 *4*，载荷是 *struct v4l2_format*，方向是 *WR*（即载荷由驱动和设备双方写入）。ioctl 方向的更多说明见第 {numref}`{number} <sec:device-types-media-device-v4l2-ioctls-ioctls-payload>` 节。

载荷结构布局始终与该 V4L2 结构体在 64 位小端下的表示一致。

设备用 *virtio_media_resp_ioctl* 回应 *VIRTIO_MEDIA_CMD_IOCTL*。

```c
struct virtio_media_resp_ioctl {
    struct virtio_media_resp_header hdr;
    /* Followed by the ioctl response payload as defined in the macro */
};
```

(sec:device-types-media-device-v4l2-ioctls-ioctls-payload)=
##### ioctl 载荷

每个 ioctl 都有载荷，由 `_IO*` 宏的第三个参数定义。

在描述符链中，ioctl 载荷跟在命令结构之后、响应结构之后，或者两者之后，具体取决于方向：

- **_IOR** 对驱动只读，因此载荷跟在响应之后，位于描述符链
  设备可写的那一段。

- **_IOW** 对设备只读，因此载荷跟在命令之后，位于描述符链
  设备可读的那一段。

- **_IOWR** 设备和驱动都可写，因此载荷既跟在描述符链设备可读段的
  命令之后，也跟在设备可写段的响应之后。

对 *WR* 类 ioctl 可以做一处优化：载荷用两个描述符指向同一个缓冲区。这与 V4L2 ioctl 的行为一致——数据只传一次，内核既把它当输入，也把它当输出。

(devicenormative:device-types-media-device-device-operation-v4l2-ioctls)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：V4L2 ioctl

设备可写类 ioctl 成功时，设备**必须**始终把载荷写入描述符链中设备可写的那一段。

设备可写类 ioctl 失败时，设备可以写、也可以不写描述符链中设备可写的那一段载荷。某些错误下载荷仍可能被更新，这种情况下设备应当把更新后的载荷写回去。

(drivernormative:device-types-media-device-device-operation-v4l2-ioctls)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设备操作：V4L2 ioctl

大多数 V4L2 结构体在 32 位和 64 位版本下大小相同。若载荷结构布局的大小在 32 位和 64 位下不同，驱动**必须**把它们转换成 64 位小端表示。

如果出错后设备没有写载荷（即只返回了头部），驱动**必须**认为载荷没有被修改过。

(sec:device-types-media-device-v4l2-ioctls-pointers-in-v4l2-ioctls)=
##### ioctl 载荷中数据指针的处理

少数用作 ioctl 载荷的结构体里含有指针，指向该 ioctl 还需要的数据，主要是：

- [struct v4l2_buffer](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/buffer.html#struct-v4l2-buffer)
  的 `planes` 指针，其大小由 length 成员决定。

- [struct v4l2_ext_controls](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/vidioc-g-ext-ctrls.html#c.V4L.v4l2_ext_controls)
  的 `controls` 指针，其大小由 count 成员决定。

如果指针所指区域大小非零，那么主载荷之后紧接着就是所指数据，顺序与它们在结构体中出现的顺序一致。

(devicenormative:device-types-media-device-device-operation-pointers-in-v4l2-ioctls)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：ioctl 载荷中数据指针的处理

指针所指区域非零时，指针本身的取值被设备忽略，设备**必须**原样返回驱动最初传入的值。

(sec:device-types-media-device-v4l2-ioctls-userspace-memory)=
##### ioctl 载荷中用户态内存指针的处理

有几个指针比较特殊（用于 *SHARED_PAGES* 内存类型，见 {numref}`{number} <sec:device-types-media-device-device-operation-shared-pages>`），它们在原始 V4L2 规范里指向用户态内存：

- *struct v4l2_buffer* 和
  [struct v4l2_plane](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/buffer.html#struct-v4l2-plane)
  的 `m.userptr` 成员（严格说是 unsigned long，但被当作
  用户态地址使用）。

- *struct v4l2_ext_ctrl* 的 `ptr` 成员。

这些指针可能覆盖大片分散的内存，所需的描述符数量有可能超出 virtio 队列能提供的上限。因此只针对这类指针，改用一串 *struct virtio_media_sg_entry* 覆盖指针所需的全部内存，而不直接用描述符去映射所指内存。

```c
struct virtio_media_sg_entry {
	le64 start;
	le32 len;
	le32 __reserved;
};
```

对每个读方向的这类指针，设备按需读入若干 SG 表项，直到覆盖被指缓冲区的长度为止；该长度由其父结构体给出（缓冲区内存取 *struct v4l2_buffer* 或 *struct v4l2_plane* 的 `length` 成员，控制数据取 *struct v4l2_ext_control* 的 `size` 成员）。

设备从不需要修改 SG 表项列表，因此它只由驱动放在描述符链的设备可读段中，即使是 WR 类 ioctl，也不在设备可写段中重复出现。

##### 不支持的 ioctl

少数 ioctl 被其他更合适的机制替代。

- *VIDIOC_QUERYCAP* 改为读取配置区
  （见 {numref}`{number} <sec:device-types-media-device-device-configuration-layout>`）。

- *VIDIOC_DQBUF* 和 *VIDIOC_DQEVENT* 改为专用事件
  （见 {numref}`{number} <sec:device-types-media-device-device-operation-event-virtqueue>`）。

- *VIDIOC_G_JPEGCOMP* 和 *VIDIOC_S_JPEGCOMP* 已废弃，
  改由 JPEG 类控制项完成。

- *VIDIOC_LOG_STATUS* 只是驱动侧的操作，设备不应实现。

(devicenormative:device-types-media-device-device-operation-unsupported-ioctls)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：不支持的 ioctl

请求不受支持时，设备**必须**返回 *ENOTTY*，即未知 ioctl 对应的响应。

#### 设备操作：映射 MMAP 缓冲区

**VIRTIO_MEDIA_CMD_MMAP** 用于把 MMAP 缓冲区映射到驱动的地址空间。

共享内存区域 ID 0 用于配合 *VIRTIO_MEDIA_CMD_MMAP* 命令映射 MMAP 缓冲区。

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
: 标识被映射缓冲区所属的会话。

`flags`
: 映射用的标志位集合。若需要读写映射，可置起 `VIRTIO_MEDIA_MMAP_FLAG_RW`；
  不带该标志时，映射为只读。

`offset`
: 对应待映射平面的 *union v4l2_plane* 中的 `mem_offset` 字段。该字段
  可以通过 *VIDIOC_QUERYBUF* ioctl 取得。

设备用 *virtio_media_resp_mmap* 回应 *VIRTIO_MEDIA_CMD_MMAP*。

```c
struct virtio_media_resp_mmap {
    struct virtio_media_resp_header hdr;
    le64 driver_addr;
    le64 len;
};
```

`driver_addr`
: 映射起始处在 SHM 区域 ID 0 中的偏移。

`len`
: 映射长度，由缓冲区所属的 *struct v4l2_plane* 给出。

(devicenormative:device-types-media-device-device-operation-mapping-a-mmap-buffer)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：映射 MMAP 缓冲区

设备发出的 *virtio_media_resp_mmap* 响应中，*len* 参数**必须**始终等于缓冲区的长度。

#### 设备操作：解除 MMAP 缓冲区映射

**VIRTIO_MEDIA_CMD_MUNMAP** 用于解除先前用 `VIRTIO_MEDIA_CMD_MMAP` 建立的 MMAP 缓冲区映射。

```c
struct virtio_media_cmd_munmap {
    struct virtio_media_cmd_header hdr;
    le64 driver_addr;
};
```

`driver_addr`
: 先前由 *VIRTIO_MEDIA_CMD_MMAP* 返回的、缓冲区当初被映射到的
  SHM 区域 ID 0 中的偏移。

设备用 *virtio_media_resp_munmap* 回应 *VIRTIO_MEDIA_CMD_MUNMAP*。

```c
struct virtio_media_resp_munmap {
    struct virtio_media_resp_header hdr;
};
```

(devicenormative:device-types-media-device-device-operation-unmapping-a-mmap-buffer)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：解除 MMAP 缓冲区映射

即使驱动已经释放或关闭相关缓冲区或所属会话，设备也**必须**保证 *VIRTIO_MEDIA_CMD_MMAP* 建立的映射一直有效，直到调用 *VIRTIO_MEDIA_CMD_MUNMAP* 为止。

#### 设备操作：内存类型

V4L2 的三种内存类型（*MMAP*、*USERPTR* 和 *DMABUF*）的语义很容易对应到驱动和设备两侧的上下文。

```c
enum virtio_media_memory {
    VIRTIO_MEDIA_MMAP = V4L2_MEMORY_MMAP,
    VIRTIO_MEDIA_SHARED_PAGES = V4L2_MEMORY_USERPTR,
    VIRTIO_MEDIA_OBJECT = V4L2_MEMORY_DMABUF,
};
```

##### MMAP

*MMAP* 内存类型在语义上等价于常规 V4L2 中的 *V4L2_MEMORY_MMAP*。

在 virtio-media 中，*MMAP* 缓冲区由设备提供，就像常规 V4L2 中由内核提供一样。用户态可以用 mmap 和 munmap 把 *MMAP* 缓冲区映射到自己的地址空间；类似地，virtio-media 驱动把 *struct virtio_media_cmd_mmap* 和 *struct virtio_media_cmd_munmap* 命令排入 commandq，就能把设备缓冲区映射到驱动空间。

(sec:device-types-media-device-device-operation-shared-pages)=
##### SHARED_PAGES

*SHARED_PAGES* 内存类型在语义上等价于常规 V4L2 中的 *V4L2_MEMORY_USERPTR*。

在 virtio-media 中，*SHARED_PAGES* 缓冲区由驱动提供，使用客户机物理地址。该内存类型的 *struct v4l2_buffer* 和 *struct v4l2_plane* 实例后面跟着一串 *struct virtio_media_sg_entry*。更多说明见 {numref}`{number} <sec:device-types-media-device-v4l2-ioctls-userspace-memory>`。

(devicenormative:device-types-media-device-device-operation-shared-pages)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：共享页

设备**不得**改动驱动提供的指针取值，即 *struct v4l2_buffer* 和 *struct v4l2_plane* 的 `m.userptr` 成员**必须**按驱动提供的原值返回。

(sec:device-types-media-device-device-operation-virtio-object)=
##### VIRTIO_OBJECT

*VIRTIO_OBJECT* 内存类型在语义上等价于常规 V4L2 中的 *V4L2_MEMORY_DMABUF*。

在 virtio-media 中，*VIRTIO_OBJECT* 缓冲区由 virtio 对象提供，就像常规 V4L2 中由 *DMABUF* 提供一样。virtio 对象是 16 字节的 UUID，塞不进文件描述符的占位字段，因此按需要跟在各自所属的数据结构后面。例如在多平面缓冲区中，*struct v4l2_plane* 结构在内存布局上位于 *struct v4l2_buffer* 之后；再往后、即最后一个平面之后，内存中放的是一个 UUID 数组，第一个元素对应第一个平面，依此类推。

*SHARED_PAGES* 缓冲区的 SG 列表从不会被设备修改，virtio 对象的 UUID 则不同：它需要同时出现在描述符链的设备可读段和设备可写段中，以便设备按需更新。

以 *VIRTIO_MEDIA_MMAP* 内存类型分配的设备缓冲区，也可以通过 *VIDIOC_EXPBUF* ioctl 导出为 virtio 对象，供另一个 virtio 设备使用。*v4l2_exportbuffer* 里的 fd 占位字段意味着，紧接该结构之后要预留出存放 UUID 的空间。

(devicenormative:device-types-media-device-device-operation-virtio-object)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：Virtio 对象

设备**必须**保持 V4L2 结构中的 `fd` 占位字段不变。

(sec:device-types-media-device-device-operation-event-virtqueue)=
### 事件 virtqueue

事件是设备发给驱动的异步通知。在 virtio-media 中，事件取代了 *VIDIOC_DQBUF*、*VIDIOC_DQEVENT* 这两个 ioctl 以及轮询机制——这些在 virtio 之上实现起来并不现实。

#### 设备操作：事件头部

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
: 取值为某个 `VIRTIO_MEDIA_EVT_*`。

`session_id`
: 该事件所属会话的 ID。

#### 设备操作：设备侧错误

**VIRTIO_MEDIA_EVT_ERROR** 表示会话发生了不可恢复的错误。设备发出该事件后，即认为头部所指的会话已经失效，之后所有引用该会话的命令都返回错误。驱动收到该事件后停止使用该会话，并尽快关闭它。

```c
struct virtio_media_event_error {
    struct virtio_media_event_header hdr;
    le32 errno;
    le32 __reserved;
};
```

`errno`
: 描述错误类型的错误码。

(devicenormative:device-types-media-device-device-operation-device-side-error)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：设备侧错误

发出错误之后，在设备已认为该会话不存在的这段时间里，设备**不得**回收该会话 ID，除非驱动已显式关闭它。

(drivernormative:device-types-media-device-device-operation-device-side-error)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设备操作：设备侧错误

收到某个会话的错误事件后，驱动**必须**用 *VIRTIO_MEDIA_CMD_CLOSE* 命令显式关闭该会话。

(sec:device-types-media-device-device-operation-dequeue-buffer)=
#### 设备操作：出队缓冲区

**VIRTIO_MEDIA_EVT_DQBUF** 表示某个缓冲区已不再被设备使用，被归还给驱动。

每当一个先前排队（即通过 *VIDIOC_QBUF* ioctl）的缓冲区处理完毕，设备就在 eventq 上排入一个 *struct virtio_media_event_dqbuf* 事件，表示该缓冲区可以重新交给驱动使用。这相当于隐式执行了一次 *VIDIOC_DQBUF* ioctl。

```c
#define VIRTIO_MEDIA_MAX_PLANES 8

struct virtio_media_event_dqbuf {
    struct virtio_media_event_header hdr;
    struct v4l2_buffer buffer;
    struct v4l2_plane planes[VIRTIO_MEDIA_MAX_PLANES];
};
```

`buffer`
: 描述已出队缓冲区的 *struct v4l2_buffer*。

`planes`
: *struct v4l2_plane* 数组，含多平面缓冲区的平面信息。

注意，对于 `SHARED_PAGES` 缓冲区，用作事件载荷的 *struct v4l2_buffer* 后面不跟该缓冲区的 SG 表项：这块内存本来就是驱动在 *VIDIOC_QBUF* 时提交的，在这里再放一遍是多余的。

(drivernormative:device-types-media-device-device-operation-dequeue-buffer)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设备操作：出队缓冲区

*struct v4l2_buffer* 和 *struct v4l2_plane* 中的指针取值没有意义，驱动**必须**忽略。建议设备把它们置为 NULL，以免泄露设备地址。

#### 设备操作：发出事件

**VIRTIO_MEDIA_EVT_EVENT** 表示某个会话发出了 V4L2 事件。

每当驱动先前订阅过的事件（即通过 *VIDIOC_SUBSCRIBE_EVENT* ioctl）发生时，设备就在 eventq 上排入一个 *struct virtio_media_event_event* 事件。这相当于隐式执行了一次 *VIDIOC_DQEVENT* ioctl。

```c
struct virtio_media_event_event {
    struct virtio_media_event_header hdr;
    struct v4l2_event event;
};
```

`event`
: 描述所发生事件的 *struct v4l2_event*。
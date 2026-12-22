(sec:device-types-media-device)=
# 媒体设备

virtio 媒体设备沿用与 V4L2 相同的模型（以及结构体），可用于虚拟化摄像头、编解码设备或 V4L2 支持的任何其他设备。V4L2 结构体和 ioctl 的完整定义见 [V4L2 UAPI 文档](https://www.kernel.org/doc/html/latest/userspace-api/media/index.html)。

V4L2 是一套 UAPI，允许权限较低的实体（用户态）使用由权限较高的实体（内核）暴露的视频硬件。virtio-media 把这套 API 封装进 virtio，使其成为面向 V4L2 所支持的各类视频设备的虚拟化 API：其中设备扮演内核的角色，驱动扮演用户态的角色。

因此，设备负责呈现一个行为与真实 V4L2 设备一致、可由驱动控制的虚拟设备。

注意，virtio-media 并不要求任何一侧使用 V4L2 设备驱动或运行 Linux。V4L2 仅用作传输协议，双方均可自由地将其与自己希望使用的任何模型相互转换。

(sec:device-types-media-device-device-id)=
## 设备 ID

48

(sec:device-types-media-device-virtqueues)=
## virtqueue

- 0：commandq——用于驱动发出的命令，以及设备对这些命令的响应。
- 1：eventq——用于设备发给驱动的事件。

(sec:device-types-media-device-feature-bits)=
## 特性位

无

(sec:device-types-media-device-device-configuration-layout)=
## 设备配置布局

视频设备的配置空间采用以下布局：

```c
struct virtio_media_config {
    le32 device_caps;
    le32 device_type;
    le8 card[32];
};
```

`device_caps`
: （驱动只读）表示设备能力的标志位，与 [struct v4l2_capability](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/vidioc-querycap.html#c.V4L.v4l2_capability) 中使用的相同。它对应 *struct video_device* 中的 `device_caps` 字段。

`device_type`
: （驱动只读）告知驱动该视频设备的类型。它对应设备的 `vfl_devnode_type` 字段。

`card`
: （驱动只读）设备名称，为以 NUL 结尾的 UTF-8 字符串。它对应 *struct v4l2_capability* 中的 `card` 字段。如果该字段的所有字符都已被使用，则无需以 NUL 结尾。

## 设备初始化

驱动按以下步骤初始化设备：

1. 从配置布局中读取 `device_caps` 和 `device_type` 字段，以识别设备。

2. 设置 `commandq` 和 `eventq` 两个 virtqueue。

3. 可以打开一个会话（见第 {numref}`{number} <sec:device-types-media-device-device-operation-open-device>` 节）来使用设备，并发送 V4L2 ioctl 以获取有关设备的更多信息，例如所支持的格式或控制项。

(sec:device-types-media-device-device-operation)=
## 设备操作

驱动把命令排入命令队列，由设备处理。各命令返回的错误均为标准的 [Linux 内核错误码](https://www.kernel.org/doc/html/latest/userspace-api/media/gen-errors.html)。例如，如果驱动发送的命令包含无效选项，那么在设备尝试处理该命令之后，驱动将收到返回的 *EINVAL*。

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

命令由命令头部 *virtio_media_cmd_header* 构成，其中包含以下设备可读字段：

`cmd`
: 指定设备请求类型（VIRTIO_MEDIA_CMD_*）。

响应由响应头部 *virtio_media_resp_header* 构成，其中包含以下设备可写字段：

`status`
: 表示设备请求的状态。

设备成功执行命令时，status 字段的值为 0；反之，设备执行命令失败时，status 字段的值为某个标准 Linux 错误码。

(drivernormative:device-types-media-device-device-operation-command-virtqueue)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：命令 virtqueue：会话

会话是设备实现多路复用的方式，使多项不同的工作可以同时进行。开始操作之前，驱动需要打开一个会话，这相当于打开 V4L2 设备的 */dev/videoX* 文件。每个会话都会被分配一个唯一 ID，随后即可使用该 ID 对会话执行操作。

(sec:device-types-media-device-device-operation-open-device)=
#### 设备操作：打开设备

**VIRTIO_MEDIA_CMD_OPEN** 用于创建新会话的命令。

这相当于对 V4L2 设备节点调用 *open*。驱动使用 *virtio_media_cmd_open* 发送打开请求。

```c
struct virtio_media_cmd_open {
    struct virtio_media_cmd_header hdr;
};
```

设备以 *virtio_media_resp_open* 响应 *VIRTIO_MEDIA_CMD_OPEN*。

```c
struct virtio_media_resp_open {
    struct virtio_media_resp_header hdr;
    le32 session_id;
    le32 __reserved;
};
```

`session_id`
: 标识当前会话，其他命令（主要是 ioctl）会使用该 ID。

(devicenormative:device-types-media-device-device-operation-open-device)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：打开设备

成功时，设备**必须**将 *virtio_media_resp_open* 中的 `session_id` 设置为一个未被任何其他已打开会话使用的整数。

#### 设备操作：关闭设备

**VIRTIO_MEDIA_CMD_CLOSE** 用于关闭活动会话的命令。

这相当于对先前打开的 V4L2 设备节点调用 *close*。与该会话关联的所有资源都将被释放。

该命令不需要设备响应。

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

排入该命令之后，在通过后续的 *VIRTIO_MEDIA_CMD_OPEN* 调用再次获得该会话 ID 之前，**不得**再次使用该会话 ID。

#### 设备操作：V4L2 ioctl

**VIRTIO_MEDIA_CMD_IOCTL** 用于在已打开的会话上执行 ioctl 的命令。

该命令让设备在 *session_id* 所标识的会话上执行某个 `VIDIOC_*` ioctl。

```c
struct virtio_media_cmd_ioctl {
    struct virtio_media_cmd_header hdr;
    le32 session_id;
    le32 code;
    /* Followed by the relevant ioctl command payload as defined in the macro */
};
```

`session_id`
: 标识要在其上执行 ioctl 的会话。

`code`
: 指定要执行的 `VIDIOC_*` ioctl 的编号。

编号取自 [videodev2.h](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/videodev.html) 头文件。该文件定义了各 ioctl 的编号、载荷类型和方向。编号即 `_IO*` 宏的第二个参数。

例如，*VIDIOC_G_FMT* 的定义如下：

```c
#define VIDIOC_G_FMT _IOWR('V',  4, struct v4l2_format)
```

这表示它的 ioctl 编号为 *4*，载荷为 *struct v4l2_format*，方向为 *WR*（即载荷由驱动和设备双方写入）。有关 ioctl 方向的更多信息，见第 {numref}`{number} <sec:device-types-media-device-v4l2-ioctls-ioctls-payload>` 节。

载荷结构体的布局始终与相应 V4L2 结构体的 64 位小端表示一致。

设备以 *virtio_media_resp_ioctl* 响应 *VIRTIO_MEDIA_CMD_IOCTL*。

```c
struct virtio_media_resp_ioctl {
    struct virtio_media_resp_header hdr;
    /* Followed by the ioctl response payload as defined in the macro */
};
```

(sec:device-types-media-device-v4l2-ioctls-ioctls-payload)=
##### ioctl 载荷

每个 ioctl 都有载荷，载荷由 `_IO*` 宏的第三个参数定义。

在描述符链中，ioctl 的载荷跟在命令结构之后、响应结构之后，或者两者之后，具体取决于方向：

- **_IOR** 对驱动只读，即载荷跟在描述符链设备可写部分中的响应之后。
- **_IOW** 对设备只读，即载荷跟在描述符链设备可读部分中的命令之后。
- **_IOWR** 对设备和驱动均可写，即载荷必须既跟在描述符链设备可读部分中的命令之后，又跟在设备可写部分中的响应之后。

对于 *WR* 类 ioctl，一种可行的优化是使用两个都指向同一缓冲区的描述符来提供载荷。这模仿了 V4L2 ioctl 的行为：数据只传递一次，内核既把它用作输入，也把它用作输出。

(devicenormative:device-types-media-device-device-operation-v4l2-ioctls)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：V4L2 ioctl

设备可写的 ioctl 执行成功时，设备**必须**始终把载荷写入描述符链的设备可写部分。

设备可写的 ioctl 执行失败时，设备可以自行决定是否把载荷写入描述符链的设备可写部分。某些错误仍可能导致载荷被更新，这种情况下设备应写入更新后的载荷。

(drivernormative:device-types-media-device-device-operation-v4l2-ioctls)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设备操作：V4L2 ioctl

大多数 V4L2 结构体在 32 位和 64 位版本下的大小相同。如果载荷结构体布局的大小在 32 位和 64 位下不同，驱动**必须**将其转换为 64 位小端表示。

如果设备在出错后没有写入载荷（即只返回了头部），驱动**必须**假定载荷未被修改。

(sec:device-types-media-device-v4l2-ioctls-pointers-in-v4l2-ioctls)=
##### ioctl 载荷中数据指针的处理

少数用作 ioctl 载荷的结构体包含指针，指向该 ioctl 所需的其他数据，主要有：

- [struct v4l2_buffer](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/buffer.html#struct-v4l2-buffer) 的 `planes` 指针，其大小由 length 成员决定。
- [struct v4l2_ext_controls](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/vidioc-g-ext-ctrls.html#c.V4L.v4l2_ext_controls) 的 `controls` 指针，其大小由 count 成员决定。

如果所指区域的大小非零，则主载荷之后紧跟所指数据，顺序与它们在结构体中出现的顺序一致。

(devicenormative:device-types-media-device-device-operation-pointers-in-v4l2-ioctls)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：ioctl 载荷中数据指针的处理

当指针所指区域非零时，设备忽略该指针的值，并且**必须**返回驱动最初传入的值。

(sec:device-types-media-device-v4l2-ioctls-userspace-memory)=
##### ioctl 载荷中用户态内存指针的处理

有几个指针（用于 *SHARED_PAGES* 内存类型，见 {numref}`{number} <sec:device-types-media-device-device-operation-shared-pages>`）比较特殊，它们在原始 V4L2 规范中指向用户态内存。这些指针是：

- *struct v4l2_buffer* 和 [struct v4l2_plane](https://www.kernel.org/doc/html/latest/userspace-api/media/v4l/buffer.html#struct-v4l2-plane) 的 `m.userptr` 成员（严格来说是 unsigned long 类型，但被指定为用户态地址）。
- *struct v4l2_ext_ctrl* 的 `ptr` 成员。[^tn-ext-control]

这些指针可能覆盖大片分散的内存，所需描述符的数量有可能超出 virtio 队列所能提供的数量。因此，仅针对这些指针，改用一个覆盖该指针所需内存量的 *struct virtio_media_sg_entry* 列表，而不是用描述符直接映射所指内存。

```c
struct virtio_media_sg_entry {
	le64 start;
	le32 len;
	le32 __reserved;
};
```

对于每个需要读取的此类指针，设备读取所需数量的 SG 表项，以覆盖所指缓冲区的长度；该长度由其父结构体描述（对于缓冲区内存，为 *struct v4l2_buffer* 或 *struct v4l2_plane* 的 `length` 成员；对于控制数据，为 *struct v4l2_ext_control* 的 `size` 成员）。

由于设备从不需要修改 SG 表项列表，驱动只在描述符链的设备可读部分提供该列表，而不在设备可写部分重复提供，即使对于 WR 类 ioctl 也是如此。

##### 不支持的 ioctl

少数 ioctl 被其他更合适的机制取代。

- *VIDIOC_QUERYCAP* 由读取配置区域取代（见 {numref}`{number} <sec:device-types-media-device-device-configuration-layout>`）。
- *VIDIOC_DQBUF* 和 *VIDIOC_DQEVENT* 由专用事件取代（见 {numref}`{number} <sec:device-types-media-device-device-operation-event-virtqueue>`）。
- *VIDIOC_G_JPEGCOMP* 和 *VIDIOC_S_JPEGCOMP* 已弃用，由 JPEG 类控制项取代。
- *VIDIOC_LOG_STATUS* 是仅限驱动侧的操作，不得由设备实现。

(devicenormative:device-types-media-device-device-operation-unsupported-ioctls)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：不支持的 ioctl

当请求不受支持时，设备**必须**返回 *ENOTTY*，即未知 ioctl 所对应的响应。

#### 设备操作：映射 MMAP 缓冲区

**VIRTIO_MEDIA_CMD_MMAP** 用于把 MMAP 缓冲区映射到驱动地址空间的命令。

共享内存区域 ID 0 用于通过 *VIRTIO_MEDIA_CMD_MMAP* 命令映射 MMAP 缓冲区。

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
: 映射所用的标志位集合。如果需要读写映射，可以设置 `VIRTIO_MEDIA_MMAP_FLAG_RW`；不带该标志时，映射为只读。

`offset`
: 对应待映射平面的 *union v4l2_plane* 中的 `mem_offset` 字段。[^tn-plane]该字段可通过 *VIDIOC_QUERYBUF* ioctl 获得。

设备以 *virtio_media_resp_mmap* 响应 *VIRTIO_MEDIA_CMD_MMAP*。

```c
struct virtio_media_resp_mmap {
    struct virtio_media_resp_header hdr;
    le64 driver_addr;
    le64 len;
};
```

`driver_addr`
: 映射起始位置在 SHM 区域 ID 0 中的偏移。

`len`
: 映射的长度，由缓冲区所属的 *struct v4l2_plane* 指明。

(devicenormative:device-types-media-device-device-operation-mapping-a-mmap-buffer)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：映射 MMAP 缓冲区

在设备发送的 *virtio_media_resp_mmap* 响应中，*len* 参数**必须**始终等于缓冲区的长度。

#### 设备操作：解除 MMAP 缓冲区映射

**VIRTIO_MEDIA_CMD_MUNMAP** 解除先前使用 `VIRTIO_MEDIA_CMD_MMAP` 建立的 MMAP 缓冲区映射。

```c
struct virtio_media_cmd_munmap {
    struct virtio_media_cmd_header hdr;
    le64 driver_addr;
};
```

`driver_addr`
: 先前由 *VIRTIO_MEDIA_CMD_MMAP* 返回的 SHM 区域 ID 0 中的偏移，缓冲区先前即映射在该偏移处。

设备以 *virtio_media_resp_munmap* 响应 *VIRTIO_MEDIA_CMD_MUNMAP*。

```c
struct virtio_media_resp_munmap {
    struct virtio_media_resp_header hdr;
};
```

(devicenormative:device-types-media-device-device-operation-unmapping-a-mmap-buffer)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：解除 MMAP 缓冲区映射

设备**必须**使通过 *VIRTIO_MEDIA_CMD_MMAP* 建立的映射保持有效，直到调用 *VIRTIO_MEDIA_CMD_MUNMAP* 为止，即使这些映射所属的缓冲区或会话已被驱动释放或关闭。

#### 设备操作：内存类型

V4L2 三种内存类型（*MMAP*、*USERPTR* 和 *DMABUF*）的语义可以很容易地映射到驱动和设备两侧的上下文中。

```c
enum virtio_media_memory {
    VIRTIO_MEDIA_MMAP = V4L2_MEMORY_MMAP,
    VIRTIO_MEDIA_SHARED_PAGES = V4L2_MEMORY_USERPTR,
    VIRTIO_MEDIA_OBJECT = V4L2_MEMORY_DMABUF,
};
```

##### MMAP

*MMAP* 内存类型在语义上等价于常规 V4L2 中的 *V4L2_MEMORY_MMAP*。

在 virtio-media 中，*MMAP* 缓冲区由设备提供，正如在常规 V4L2 中由内核提供一样。与用户态可以使用 mmap 和 munmap 把 *MMAP* 缓冲区映射到自己的地址空间类似，virtio-media 驱动可以通过向 commandq 排入 *struct virtio_media_cmd_mmap* 和 *struct virtio_media_cmd_munmap* 命令，把设备缓冲区映射到驱动空间。

(sec:device-types-media-device-device-operation-shared-pages)=
##### SHARED_PAGES

*SHARED_PAGES* 内存类型在语义上等价于常规 V4L2 中的 *V4L2_MEMORY_USERPTR*。

在 virtio-media 中，*SHARED_PAGES* 缓冲区由驱动提供，并使用客户机物理地址。该内存类型的 *struct v4l2_buffer* 和 *struct v4l2_plane* 实例之后跟随一个 *struct virtio_media_sg_entry* 列表。更多信息见 {numref}`{number} <sec:device-types-media-device-v4l2-ioctls-userspace-memory>`。

(devicenormative:device-types-media-device-device-operation-shared-pages)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：共享页

设备**不得**改动驱动提供的指针值，即 *struct v4l2_buffer* 和 *struct v4l2_plane* 的 `m.userptr` 成员**必须**以驱动提供时的原值返回给驱动。

(sec:device-types-media-device-device-operation-virtio-object)=
##### VIRTIO_OBJECT

*VIRTIO_OBJECT* 内存类型在语义上等价于常规 V4L2 中的 *V4L2_MEMORY_DMABUF*。

在 virtio-media 中，*VIRTIO_OBJECT* 缓冲区由 virtio 对象提供，正如在常规 V4L2 中由 *DMABUF* 提供一样。virtio 对象是 16 字节的 UUID，无法放入文件描述符的占位字段，因此会根据需要跟在嵌入它们的数据结构之后。例如，在多平面缓冲区中，内存布局里的 *struct v4l2_plane* 结构位于 *struct v4l2_buffer* 之后；在最后一个平面之后，内存中是一个 UUID 数组，其第一个元素对应第一个平面，依此类推。

*SHARED_PAGES* 缓冲区的 SG 列表从不会被设备修改；与之不同，virtio 对象的 UUID 需要同时加入描述符链的设备可读部分和设备可写部分，以便设备在需要时更新它们。

以 *VIRTIO_MEDIA_MMAP* 内存类型由设备分配的缓冲区，也可以通过 *VIDIOC_EXPBUF* ioctl 导出为 virtio 对象，供另一个 virtio 设备使用。*v4l2_exportbuffer* 中的 fd 占位字段意味着需要紧接在该结构之后预留存放 UUID 的空间。

(devicenormative:device-types-media-device-device-operation-virtio-object)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：Virtio 对象

设备**必须**保持 V4L2 结构中的 `fd` 占位字段不变。

(sec:device-types-media-device-device-operation-event-virtqueue)=
### 事件 virtqueue

事件是发给驱动的异步通知。在 virtio-media 中，事件用于取代 *VIDIOC_DQBUF* 和 *VIDIOC_DQEVENT* 这两个 ioctl 以及轮询机制，这些机制在 virtio 之上实现起来并不现实。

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
: 取值为 `VIRTIO_MEDIA_EVT_*` 之一。

`session_id`
: 该事件所针对的会话的 ID。

#### 设备操作：设备侧错误

**VIRTIO_MEDIA_EVT_ERROR** 表示不可恢复的会话错误。发出该事件后，设备认为头部中所指的会话已失效，并对此后所有引用该会话的命令返回错误。驱动收到该事件后停止使用该会话，并且必须尽快将其关闭。

```c
struct virtio_media_event_error {
    struct virtio_media_event_header hdr;
    le32 errno;
    le32 __reserved;
};
```

`errno`
: 描述所发生错误类型的错误码。

(devicenormative:device-types-media-device-device-operation-device-side-error)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备操作：设备侧错误

发出错误信号之后，在设备认为该会话已不存在期间，设备**不得**回收该会话 ID，直到驱动显式关闭该会话为止。

(drivernormative:device-types-media-device-device-operation-device-side-error)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设备操作：设备侧错误

收到某个会话的错误事件后，驱动**必须**使用 *VIRTIO_MEDIA_CMD_CLOSE* 命令显式关闭该会话。

(sec:device-types-media-device-device-operation-dequeue-buffer)=
#### 设备操作：出队缓冲区

**VIRTIO_MEDIA_EVT_DQBUF** 表示某个缓冲区已不再被设备使用，并已归还给驱动。

每当一个先前排队（即通过 *VIDIOC_QBUF* ioctl）的缓冲区处理完毕，设备就在 eventq 上排入一个 *struct virtio_media_event_dqbuf* 事件，表示驱动可以再次使用该缓冲区。这类似于隐式执行了一次 *VIDIOC_DQBUF* ioctl。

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
: *struct v4l2_plane* 数组，包含多平面缓冲区的平面信息。

注意，对于 `SHARED_PAGES` 缓冲区，用作事件载荷的 *struct v4l2_buffer* 之后不跟随该缓冲区的 SG 表项：这块内存与驱动通过 *VIDIOC_QBUF* 提交的内存相同，在此重复提供是多余的。

(drivernormative:device-types-media-device-device-operation-dequeue-buffer)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设备操作：出队缓冲区

*struct v4l2_buffer* 和 *struct v4l2_plane* 中的指针值没有意义，驱动**必须**忽略这些值。建议设备将其设为 NULL，以免泄露潜在的设备地址。

#### 设备操作：发出事件

**VIRTIO_MEDIA_EVT_EVENT** 表示已为某个会话发出了一个 V4L2 事件。

每当驱动先前（即通过 *VIDIOC_SUBSCRIBE_EVENT* ioctl）订阅的事件发生时，设备就在 eventq 上排入一个 *struct virtio_media_event_event* 事件。这类似于隐式执行了一次 *VIDIOC_DQEVENT* ioctl。

```c
struct virtio_media_event_event {
    struct virtio_media_event_header hdr;
    struct v4l2_event event;
};
```

`event`
: 描述所发生事件的 *struct v4l2_event*。

[^tn-ext-control]: **译注**　原文此处写作 `struct v4l2_ext_ctrl`，下文说明控制数据长度时写作 `struct v4l2_ext_control`。V4L2 在 `linux/videodev2.h` 中定义的结构体名为后者。

[^tn-plane]: **译注**　原文此处写作 `union v4l2_plane`，本节其他地方写作 `struct v4l2_plane`。在 `linux/videodev2.h` 中，`v4l2_plane` 是结构体，`mem_offset` 是其中的联合体 `m` 的成员。

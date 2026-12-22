(sec:device-types-gpu-device)=
# GPU 设备

virtio-gpu 是一个基于 virtio 的图形适配器，可以工作在 2D 模式和 3D 模式下。3D 模式会把渲染操作卸载到主机 GPU 上，因此要求主机具备支持 3D 的 GPU。

在 2D 模式下，virtio-gpu 设备支持 ARGB 硬件光标和多个扫描输出（scanout，又称显示头，head）。

(sec:device-types-gpu-device-device-id)=
## 设备 ID

16

(sec:device-types-gpu-device-virtqueues)=
## virtqueue

- 0：controlq——用于发送控制命令的队列
- 1：cursorq——用于发送光标更新的队列

两个队列的格式相同。每个请求和每个响应都带有一个固定头部，其后是与具体命令相关的数据字段。独立的光标队列是光标命令（VIRTIO_GPU_CMD_UPDATE_CURSOR 和 VIRTIO_GPU_CMD_MOVE_CURSOR）的“快速通道”，使这些命令不会因控制队列中的耗时命令而延迟。

(sec:device-types-gpu-device-feature-bits)=
## 特性位

VIRTIO_GPU_F_VIRGL (0)
: 支持 virgl 3D 模式。

VIRTIO_GPU_F_EDID (1)
: 支持 EDID。

VIRTIO_GPU_F_RESOURCE_UUID (2)
: 支持为资源分配 UUID，以便导出给其他 virtio 设备。

VIRTIO_GPU_F_RESOURCE_BLOB (3)
: 支持创建和使用基于大小的 blob 资源。

VIRTIO_GPU_F_CONTEXT_INIT (4)
: 支持多种上下文类型和同步时间线。依赖 VIRTIO_GPU_F_VIRGL。

VIRTIO_GPU_F_BLOB_ALIGNMENT (5)
: 配置字段 `blob_alignment` 有效。依赖 VIRTIO_GPU_F_RESOURCE_BLOB。

(sec:device-types-gpu-device-device-configuration-layout)=
## 设备配置布局

GPU 设备配置使用以下布局结构和定义：

```c
#define VIRTIO_GPU_EVENT_DISPLAY (1 << 0)

struct virtio_gpu_config {
        le32 events_read;
        le32 events_clear;
        le32 num_scanouts;
        le32 num_capsets;
        le32 blob_alignment;
};
```

### 设备配置字段

`events_read`
: 向驱动通告待处理的事件。驱动**不得**写入该字段。

`events_clear`
: 清除设备中待处理的事件。向某一位写入 1 会清除 `events_read` 中的对应位，模拟“写 1 清除”行为。

`num_scanouts`
: 指定设备支持的最大扫描输出数量。最小值为 1，最大值为 16。

`num_capsets`
: 指定设备支持的最大能力集（capability set）数量。最小值为零。

`blob_alignment`
: 指定设备对资源 blob 要求的最小对齐值，以字节为单位。该值为 2 的幂。最小值为 1，最大值为 4294967296。[^tn-blob-alignment]

### 事件

VIRTIO_GPU_EVENT_DISPLAY
: 显示配置发生了变化。驱动**应当**使用 VIRTIO_GPU_CMD_GET_DISPLAY_INFO 命令从设备获取信息。如果协商了 EDID 支持（VIRTIO_GPU_F_EDID 特性位），设备还**应当**使用 VIRTIO_GPU_CMD_GET_EDID 命令获取更新后的 EDID blob。[^tn-edid]

(devicenormative:device-types-gpu-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：设备初始化

驱动**应当**使用 VIRTIO_GPU_CMD_GET_DISPLAY_INFO 命令从设备查询显示信息，并据此完成初始的扫描输出设置。[^tn-init-subject]如果协商了 EDID 支持（VIRTIO_GPU_F_EDID 特性位），设备还**应当**使用 VIRTIO_GPU_CMD_GET_EDID 命令获取 EDID 信息。[^tn-edid]如果没有可用的信息，或者所有显示器都被禁用，驱动**可以**选择使用后备配置，例如在显示器 0 上使用 1024x768。

驱动**应当**查询设备支持的所有共享内存区域。如果设备支持共享内存，区域的 `shmid`（见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-shared-memory-regions>`）**必须**是以下值之一：

```c
enum virtio_gpu_shm_id {
        VIRTIO_GPU_SHM_ID_UNDEFINED = 0,
        VIRTIO_GPU_SHM_ID_HOST_VISIBLE = 1,
};
```

ID 为 VIRTIO_GPU_SHM_ID_HOST_VISIBLE 的共享内存区域称为“主机可见内存区域”。如果主机可见内存区域可用，设备**必须**支持 VIRTIO_GPU_CMD_RESOURCE_MAP_BLOB 和 VIRTIO_GPU_CMD_RESOURCE_UNMAP_BLOB。

(sec:device-types-gpu-device-device-operation)=
## 设备操作

virtio-gpu 围绕主机私有的资源这一概念构建。除非支持共享内存区域，否则客户机必须通过 DMA 把数据传输到这些资源中。这是为了与未来的 3D 渲染对接而提出的设计要求。在无加速的 2D 模式下，只支持向资源进行 DMA 传输，不支持从资源向外进行 DMA 传输。

资源最初是简单的 2D 资源，由宽度、高度、格式以及一个标识符组成。随后，客户机必须为资源挂接后备存储，DMA 传输才能工作。这类似于真实 GPU 中的 GART。

### 设备操作：创建帧缓冲并配置扫描输出

- 使用 VIRTIO_GPU_CMD_RESOURCE_CREATE_2D 创建一个主机资源。
- 从客户机 RAM 中分配一块帧缓冲，并使用 VIRTIO_GPU_CMD_RESOURCE_ATTACH_BACKING 把它作为后备存储挂接到刚创建的资源上。由于支持分散列表，帧缓冲在客户机物理内存中不必连续。
- 使用 VIRTIO_GPU_CMD_SET_SCANOUT 把帧缓冲关联到某个显示器的扫描输出。

### 设备操作：更新帧缓冲并扫描输出

- 渲染到帧缓冲内存中。
- 使用 VIRTIO_GPU_CMD_TRANSFER_TO_HOST_2D 根据客户机内存更新主机资源。
- 使用 VIRTIO_GPU_CMD_RESOURCE_FLUSH 把更新后的资源刷新到显示器上。

### 设备操作：使用页面翻转

可以创建多个帧缓冲，使用 VIRTIO_GPU_CMD_SET_SCANOUT 和 VIRTIO_GPU_CMD_RESOURCE_FLUSH 在它们之间翻转，并使用 VIRTIO_GPU_CMD_TRANSFER_TO_HOST_2D 更新当前不可见的帧缓冲。

### 设备操作：多头配置

存在两个或更多显示器时，有以下几种不同的配置方式：

- 创建一个帧缓冲，并把它关联到所有显示器（镜像）。
- 为每个显示器各创建一个帧缓冲。
- 创建一个大的帧缓冲，并配置各扫描输出，使每个扫描输出显示该帧缓冲中不同的矩形区域。

(devicenormative:device-types-gpu-device-device-operation-device-operation-command-lifecycle-and-fencing)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作：命令生命周期与栅栏

设备**可以**异步处理 controlq 命令，在处理完成之前就把命令归还给驱动。如果驱动需要知道处理何时完成，可以在请求中设置 VIRTIO_GPU_FLAG_FENCE 标志。此时，设备**必须**在处理完成后才归还该命令。

注意：目前的 qemu 实现只在 3D 模式下（即把处理卸载到主机 GPU 时）才进行异步处理。

### 设备操作：配置鼠标光标

鼠标光标图像是一个普通资源，只是其大小必须为 64x64。驱动**必须**创建并填充该资源（使用常规的 VIRTIO_GPU_CMD_RESOURCE_CREATE_2D、VIRTIO_GPU_CMD_RESOURCE_ATTACH_BACKING 和 VIRTIO_GPU_CMD_TRANSFER_TO_HOST_2D 这几条 controlq 命令），并确保这些命令已经完成（使用 VIRTIO_GPU_FLAG_FENCE）。

随后，可以向 cursorq 发送 VIRTIO_GPU_CMD_UPDATE_CURSOR，以设置指针的形状和位置。如果只移动指针而不更新形状，则改用 VIRTIO_GPU_CMD_MOVE_CURSOR。

(sec:device-types-gpu-device-device-operation-device-operation-request-header)=
### 设备操作：请求头

virtqueue 上的所有请求和响应都有一个固定头部，使用以下布局结构和定义：

```c
enum virtio_gpu_ctrl_type {

        /* 2d commands */
        VIRTIO_GPU_CMD_GET_DISPLAY_INFO = 0x0100,
        VIRTIO_GPU_CMD_RESOURCE_CREATE_2D,
        VIRTIO_GPU_CMD_RESOURCE_UNREF,
        VIRTIO_GPU_CMD_SET_SCANOUT,
        VIRTIO_GPU_CMD_RESOURCE_FLUSH,
        VIRTIO_GPU_CMD_TRANSFER_TO_HOST_2D,
        VIRTIO_GPU_CMD_RESOURCE_ATTACH_BACKING,
        VIRTIO_GPU_CMD_RESOURCE_DETACH_BACKING,
        VIRTIO_GPU_CMD_GET_CAPSET_INFO,
        VIRTIO_GPU_CMD_GET_CAPSET,
        VIRTIO_GPU_CMD_GET_EDID,
        VIRTIO_GPU_CMD_RESOURCE_ASSIGN_UUID,
        VIRTIO_GPU_CMD_RESOURCE_CREATE_BLOB,
        VIRTIO_GPU_CMD_SET_SCANOUT_BLOB,

        /* 3d commands */
        VIRTIO_GPU_CMD_CTX_CREATE = 0x0200,
        VIRTIO_GPU_CMD_CTX_DESTROY,
        VIRTIO_GPU_CMD_CTX_ATTACH_RESOURCE,
        VIRTIO_GPU_CMD_CTX_DETACH_RESOURCE,
        VIRTIO_GPU_CMD_RESOURCE_CREATE_3D,
        VIRTIO_GPU_CMD_TRANSFER_TO_HOST_3D,
        VIRTIO_GPU_CMD_TRANSFER_FROM_HOST_3D,
        VIRTIO_GPU_CMD_SUBMIT_3D,
        VIRTIO_GPU_CMD_RESOURCE_MAP_BLOB,
        VIRTIO_GPU_CMD_RESOURCE_UNMAP_BLOB,

        /* cursor commands */
        VIRTIO_GPU_CMD_UPDATE_CURSOR = 0x0300,
        VIRTIO_GPU_CMD_MOVE_CURSOR,

        /* success responses */
        VIRTIO_GPU_RESP_OK_NODATA = 0x1100,
        VIRTIO_GPU_RESP_OK_DISPLAY_INFO,
        VIRTIO_GPU_RESP_OK_CAPSET_INFO,
        VIRTIO_GPU_RESP_OK_CAPSET,
        VIRTIO_GPU_RESP_OK_EDID,
        VIRTIO_GPU_RESP_OK_RESOURCE_UUID,
        VIRTIO_GPU_RESP_OK_MAP_INFO,

        /* error responses */
        VIRTIO_GPU_RESP_ERR_UNSPEC = 0x1200,
        VIRTIO_GPU_RESP_ERR_OUT_OF_MEMORY,
        VIRTIO_GPU_RESP_ERR_INVALID_SCANOUT_ID,
        VIRTIO_GPU_RESP_ERR_INVALID_RESOURCE_ID,
        VIRTIO_GPU_RESP_ERR_INVALID_CONTEXT_ID,
        VIRTIO_GPU_RESP_ERR_INVALID_PARAMETER,
};

#define VIRTIO_GPU_FLAG_FENCE (1 << 0)
#define VIRTIO_GPU_FLAG_INFO_RING_IDX (1 << 1)

struct virtio_gpu_ctrl_hdr {
        le32 type;
        le32 flags;
        le64 fence_id;
        le32 ctx_id;
        u8 ring_idx;
        u8 padding[3];
};
```

每个请求中的固定头部 `struct virtio_gpu_ctrl_hdr` 包含以下字段：

`type`
: 指定驱动请求的类型（`VIRTIO_GPU_CMD_*`）或设备响应的类型（`VIRTIO_GPU_RESP_*`）。

`flags`
: 请求/响应标志。

`fence_id`
: 如果驱动在请求的 `flags` 字段中设置了 VIRTIO_GPU_FLAG_FENCE 位，设备**必须**：

  - 在响应中设置 VIRTIO_GPU_FLAG_FENCE 位，

  - 把请求中 `fence_id` 字段的内容复制到响应中，并且

  - 仅在命令处理完成后才发送响应。

`ctx_id`
: 渲染上下文（仅在 3D 模式下使用）。

`ring_idx`
: 如果支持 VIRTIO_GPU_F_CONTEXT_INIT，驱动**可以**在请求的 `flags` 中设置 VIRTIO_GPU_FLAG_INFO_RING_IDX 位。在这种情况下：

  - `ring_idx` 表示上下文特定的环索引值。最小值为 0，最大值为 63（含两端）。

  - 如果设置了 VIRTIO_GPU_FLAG_FENCE，`fence_id` 充当由 `ctx_idx` 和环索引所定义的同步时间线上的序号。[^tn-ctx-id]

  - 如果设置了 VIRTIO_GPU_FLAG_FENCE，那么当与 `fence_id` 关联的命令完成时，设备**必须**为同一同步时间线上序号小于或等于 `fence_id` 的所有未完成命令发送响应。

成功时，如果没有载荷，设备返回 VIRTIO_GPU_RESP_OK_NODATA；否则，由 `type` 字段指明载荷的种类。

出错时，设备返回某个 VIRTIO_GPU_RESP_ERR_* 错误码。

(sec:device-types-gpu-device-device-operation-device-operation-controlq)=
### 设备操作：controlq

对于给出的任何坐标，0,0 表示左上角，x 越大越靠右，y 越大越靠下。

VIRTIO_GPU_CMD_GET_DISPLAY_INFO
: 获取当前的输出配置。无请求数据（仅有一个单独的 `struct virtio_gpu_ctrl_hdr`）。响应类型为 VIRTIO_GPU_RESP_OK_DISPLAY_INFO，响应数据为 `struct virtio_gpu_resp_display_info`。

  ```c
  #define VIRTIO_GPU_MAX_SCANOUTS 16

  struct virtio_gpu_rect {
          le32 x;
          le32 y;
          le32 width;
          le32 height;
  };

  struct virtio_gpu_resp_display_info {
          struct virtio_gpu_ctrl_hdr hdr;
          struct virtio_gpu_display_one {
                  struct virtio_gpu_rect r;
                  le32 enabled;
                  le32 flags;
          } pmodes[VIRTIO_GPU_MAX_SCANOUTS];
  };
  ```

  响应中包含各个扫描输出的信息列表。这些信息说明该扫描输出是否启用，以及它的首选位置和大小。

  大小（`width` 和 `height` 字段）类似于 EDID 显示信息中的面板原生分辨率，不同之处在于：在虚拟机场景下，当表示客户机显示的主机窗口改变大小时，该大小可能随之变化。

  位置（`x` 和 `y` 字段）描述各显示器的排列方式（例如，哪一个是左侧的显示器）。

  当用户启用了该显示器时，`enabled` 字段被置位。它大致相当于物理显示接口的连接状态。

VIRTIO_GPU_CMD_GET_EDID
: 获取指定扫描输出的 EDID 数据。请求数据为 `struct virtio_gpu_get_edid`。响应类型为 VIRTIO_GPU_RESP_OK_EDID，响应数据为 `struct virtio_gpu_resp_edid`。此功能是可选的，通过 VIRTIO_GPU_F_EDID 特性位协商。

  ```c
  struct virtio_gpu_get_edid {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 scanout;
          le32 padding;
  };

  struct virtio_gpu_resp_edid {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 size;
          le32 padding;
          u8 edid[1024];
  };
  ```

  响应中包含该扫描输出的 EDID 显示数据块（由 VESA 规定）。

VIRTIO_GPU_CMD_RESOURCE_CREATE_2D
: 在主机上创建 2D 资源。请求数据为 `struct virtio_gpu_resource_create_2d`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  enum virtio_gpu_formats {
          VIRTIO_GPU_FORMAT_B8G8R8A8_UNORM  = 1,
          VIRTIO_GPU_FORMAT_B8G8R8X8_UNORM  = 2,
          VIRTIO_GPU_FORMAT_A8R8G8B8_UNORM  = 3,
          VIRTIO_GPU_FORMAT_X8R8G8B8_UNORM  = 4,

          VIRTIO_GPU_FORMAT_R8G8B8A8_UNORM  = 67,
          VIRTIO_GPU_FORMAT_X8B8G8R8_UNORM  = 68,

          VIRTIO_GPU_FORMAT_A8B8G8R8_UNORM  = 121,
          VIRTIO_GPU_FORMAT_R8G8B8X8_UNORM  = 134,
  };

  struct virtio_gpu_resource_create_2d {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 resource_id;
          le32 format;
          le32 width;
          le32 height;
  };
  ```

  该命令按指定的宽度、高度和格式在主机上创建一个 2D 资源。资源 ID 由客户机生成。

VIRTIO_GPU_CMD_RESOURCE_UNREF
: 销毁资源。请求数据为 `struct virtio_gpu_resource_unref`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_resource_unref {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 resource_id;
          le32 padding;
  };
  ```

  该命令告知主机：客户机不再需要某个资源。

VIRTIO_GPU_CMD_SET_SCANOUT
: 为单个输出设置扫描输出参数。请求数据为 `struct virtio_gpu_set_scanout`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_set_scanout {
          struct virtio_gpu_ctrl_hdr hdr;
          struct virtio_gpu_rect r;
          le32 scanout_id;
          le32 resource_id;
  };
  ```

  该命令为单个扫描输出设置参数。resource_id 指定作为扫描输出来源的资源，同时还给出一个矩形。

  扫描输出矩形必须完全被底层资源覆盖。允许扫描输出相互重叠（甚至完全相同），典型用例是屏幕镜像。

  驱动可以使用 resource_id = 0 来禁用某个扫描输出。

VIRTIO_GPU_CMD_RESOURCE_FLUSH
: 刷新扫描输出资源。请求数据为 `struct virtio_gpu_resource_flush`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_resource_flush {
          struct virtio_gpu_ctrl_hdr hdr;
          struct virtio_gpu_rect r;
          le32 resource_id;
          le32 padding;
  };
  ```

  该命令把资源刷新到屏幕上。它接受一个矩形和一个资源 ID，并刷新正在使用该资源的所有扫描输出。

VIRTIO_GPU_CMD_TRANSFER_TO_HOST_2D
: 从客户机内存传输到主机资源。请求数据为 `struct virtio_gpu_transfer_to_host_2d`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_transfer_to_host_2d {
          struct virtio_gpu_ctrl_hdr hdr;
          struct virtio_gpu_rect r;
          le64 offset;
          le32 resource_id;
          le32 padding;
  };
  ```

  该命令接受一个资源 ID、资源内的目标偏移，以及一个要传输到该资源主机侧后备存储的矩形框。

VIRTIO_GPU_CMD_RESOURCE_ATTACH_BACKING
: 为资源分配后备页。请求数据为 `struct virtio_gpu_resource_attach_backing`，其后跟随若干 `struct virtio_gpu_mem_entry` 表项。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_resource_attach_backing {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 resource_id;
          le32 nr_entries;
  };

  struct virtio_gpu_mem_entry {
          le64 addr;
          le32 length;
          le32 padding;
  };
  ```

  该命令把一组客户机页分配为资源的后备存储。从此以后，针对该资源的传输操作都使用这些页。

VIRTIO_GPU_CMD_RESOURCE_DETACH_BACKING
: 解除资源的后备页。请求数据为 `struct virtio_gpu_resource_detach_backing`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_resource_detach_backing {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 resource_id;
          le32 padding;
  };
  ```

  该命令解除资源的所有后备页，用于客户机换出内存或销毁对象的情形。

VIRTIO_GPU_CMD_GET_CAPSET_INFO
: 获取与某个 `capset_index` 相关的信息，该索引**必须**小于设备配置中定义的 `num_capsets`。请求数据为 `struct virtio_gpu_get_capset_info`。响应类型为 VIRTIO_GPU_RESP_OK_CAPSET_INFO。

  成功时，`struct virtio_gpu_resp_capset_info` 包含指定的 `capset_idex` 所对应能力集的 `capset_id`、`capset_max_version` 和 `capset_max_size`。[^tn-capset-index]`capset_id` **必须**是以下值之一（取值见下面的代码清单）：

  - [VIRTIO_GPU_CAPSET_VIRGL](https://gitlab.freedesktop.org/virgl/virglrenderer/-/blob/master/src/virgl_hw.h#L526)——Virgl（Gallium OpenGL）协议的第一版。

  - [VIRTIO_GPU_CAPSET_VIRGL2](https://gitlab.freedesktop.org/virgl/virglrenderer/-/blob/master/src/virgl_hw.h#L550)——capset 修复之后的 Virgl（Gallium OpenGL）协议第二版。

  - [VIRTIO_GPU_CAPSET_GFXSTREAM](https://android.googlesource.com/device/generic/vulkan-cereal/+/refs/heads/master/protocols/)——gfxstream 的（大部分为）自动生成的 GLES 和 Vulkan 流式传输协议。

  - [VIRTIO_GPU_CAPSET_VENUS](https://gitlab.freedesktop.org/olv/venus-protocol)——Mesa 的（大部分为）自动生成的 Vulkan 协议。

  - [VIRTIO_GPU_CAPSET_CROSS_DOMAIN](https://chromium.googlesource.com/chromiumos/platform/crosvm/+/refs/heads/main/rutabaga_gfx/src/cross_domain/cross_domain_protocol.rs)——通过 Wayland 代理实现显示虚拟化的协议。

  ```c
  struct virtio_gpu_get_capset_info {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 capset_index;
          le32 padding;
  };

  #define VIRTIO_GPU_CAPSET_VIRGL 1
  #define VIRTIO_GPU_CAPSET_VIRGL2 2
  #define VIRTIO_GPU_CAPSET_GFXSTREAM 3
  #define VIRTIO_GPU_CAPSET_VENUS 4
  #define VIRTIO_GPU_CAPSET_CROSS_DOMAIN 5
  struct virtio_gpu_resp_capset_info {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 capset_id;
          le32 capset_max_version;
          le32 capset_max_size;
          le32 padding;
  };
  ```

VIRTIO_GPU_CMD_GET_CAPSET
: 获取与某个 `capset_id` 和 `capset_version` 相关联的能力集。请求数据为 `struct virtio_gpu_get_capset`。响应类型为 VIRTIO_GPU_RESP_OK_CAPSET。

  ```c
  struct virtio_gpu_get_capset {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 capset_id;
          le32 capset_version;
  };

  struct virtio_gpu_resp_capset {
          struct virtio_gpu_ctrl_hdr hdr;
          u8 capset_data[];
  };
  ```

VIRTIO_GPU_CMD_RESOURCE_ASSIGN_UUID
: 从资源创建一个导出对象。请求数据为 `struct virtio_gpu_resource_assign_uuid`。响应类型为 VIRTIO_GPU_RESP_OK_RESOURCE_UUID，响应数据为 `struct virtio_gpu_resp_resource_uuid`。此功能是可选的，通过 VIRTIO_GPU_F_RESOURCE_UUID 特性位协商。

  ```c
  struct virtio_gpu_resource_assign_uuid {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 resource_id;
          le32 padding;
  };

  struct virtio_gpu_resp_resource_uuid {
          struct virtio_gpu_ctrl_hdr hdr;
          u8 uuid[16];
  };
  ```

  响应中包含一个 UUID，用于标识从该主机私有资源创建的导出对象。注意，如果该资源挂接了后备存储，那么其他设备通过导出对象对主机私有资源所做的修改，在被传输到后备存储之前，在所挂接的后备存储中是不可见的。

VIRTIO_GPU_CMD_RESOURCE_CREATE_BLOB
: 创建一个 virtio-gpu blob 资源。请求数据为 `struct virtio_gpu_resource_create_blob`，其后跟随若干 `struct virtio_gpu_mem_entry` 表项。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。此功能是可选的，通过 VIRTIO_GPU_F_RESOURCE_BLOB 特性位协商。

  ```c
  #define VIRTIO_GPU_BLOB_MEM_GUEST             0x0001
  #define VIRTIO_GPU_BLOB_MEM_HOST3D            0x0002
  #define VIRTIO_GPU_BLOB_MEM_HOST3D_GUEST      0x0003

  #define VIRTIO_GPU_BLOB_FLAG_USE_MAPPABLE     0x0001
  #define VIRTIO_GPU_BLOB_FLAG_USE_SHAREABLE    0x0002
  #define VIRTIO_GPU_BLOB_FLAG_USE_CROSS_DEVICE 0x0004

  struct virtio_gpu_resource_create_blob {
         struct virtio_gpu_ctrl_hdr hdr;
         le32 resource_id;
         le32 blob_mem;
         le32 blob_flags;
         le32 nr_entries;
         le64 blob_id;
         le64 size;
  };
  ```

  blob 资源是以下内容的容器：

  - 一块客户机内存分配（称为“仅客户机 blob 资源”）。

  - 一块主机内存分配（称为“仅主机 blob 资源”）。

  - 一块客户机内存分配加一块主机内存分配（称为“默认 blob 资源”）。

  blob 资源的内存属性**必须**由 `blob_mem` 描述，且该值**必须**非零。

  对于默认 blob 资源和仅客户机 blob 资源，可以为资源分配 `nr_entries` 个客户机内存表项。对于默认 blob 资源（即 `blob_mem` 为 VIRTIO_GPU_BLOB_MEM_HOST3D_GUEST 时），这些内存表项用作主机内存的影子缓冲区。为便于支持换入和换出的驱动，`nr_entries` 可以为零，随后再使用 VIRTIO_GPU_CMD_RESOURCE_ATTACH_BACKING。VIRTIO_GPU_CMD_RESOURCE_DETACH_BACKING 可以用于取消内存表项的分配。

  只有在支持 VIRTIO_GPU_F_VIRGL 时，`blob_mem` 才能是 VIRTIO_GPU_BLOB_MEM_HOST3D 或 VIRTIO_GPU_BLOB_MEM_HOST3D_GUEST。无论是否支持 VIRTIO_GPU_F_VIRGL，VIRTIO_GPU_BLOB_MEM_GUEST 都有效。

  对于 VIRTIO_GPU_BLOB_MEM_HOST3D 和 VIRTIO_GPU_BLOB_MEM_HOST3D_GUEST，virtio-gpu 资源**必须**从 `blob_id` 所标识的渲染上下文本地对象创建。实际的分配通过 VIRTIO_GPU_CMD_SUBMIT_3D 完成。

  如果 blob 资源用于内存访问、在驱动实例之间共享和/或与其他设备共享，驱动**必须**告知设备。这通过 `blob_flags` 字段实现。

  如果设置了 VIRTIO_GPU_F_VIRGL，VIRTIO_GPU_CMD_TRANSFER_TO_HOST_3D 和 VIRTIO_GPU_CMD_TRANSFER_FROM_HOST_3D 都可以用来更新资源。对于驱动在 blob 资源上建立的图像/缓冲区视图，没有任何限制。

  如果已协商 VIRTIO_GPU_F_BLOB_ALIGNMENT，`size` 按设备配置中定义的 `blob_alignment` 对齐。

VIRTIO_GPU_CMD_SET_SCANOUT_BLOB
: 为 blob 资源设置扫描输出参数。请求数据为 `struct virtio_gpu_set_scanout_blob`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。此功能是可选的，通过 VIRTIO_GPU_F_RESOURCE_BLOB 特性位协商。

  ```c
  struct virtio_gpu_set_scanout_blob {
         struct virtio_gpu_ctrl_hdr hdr;
         struct virtio_gpu_rect r;
         le32 scanout_id;
         le32 resource_id;
         le32 width;
         le32 height;
         le32 format;
         le32 padding;
         le32 strides[4];
         le32 offsets[4];
  };
  ```

  矩形 `r` 表示 blob 资源中被显示的部分，其余字段是与该 blob 资源相关联的元数据。格式**必须**是 `enum virtio_gpu_formats` 中的某个值。格式**可以**是带有头部平面和数据平面的压缩格式。

(drivernormative:device-types-gpu-device-device-operation-device-operation-controlq)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：controlq

- 如果已协商 VIRTIO_GPU_F_BLOB_ALIGNMENT，那么在 VIRTIO_GPU_CMD_RESOURCE_CREATE_BLOB 请求中，`size` **必须**按设备配置中定义的 `blob_alignment` 对齐。

(sec:device-types-gpu-device-device-operation-device-operation-controlq-3d)=
### 设备操作：controlq（3D）

如果设置了 VIRTIO_GPU_F_VIRGL 特性位，设备支持以下命令。

VIRTIO_GPU_CMD_CTX_CREATE
: 创建一个用于提交不透明命令流的上下文。请求数据为 `struct virtio_gpu_ctx_create`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  #define VIRTIO_GPU_CONTEXT_INIT_CAPSET_ID_MASK 0x000000ff;
  struct virtio_gpu_ctx_create {
         struct virtio_gpu_ctrl_hdr hdr;
         le32 nlen;
         le32 context_init;
         char debug_name[64];
  };
  ```

  实现**必须**为 `hdr` 中给出的 `ctx_id` 创建一个上下文。为便于调试，驱动会提供 `debug_name` 及其长度 `nlen`。如果支持 VIRTIO_GPU_F_CONTEXT_INIT，`context_init` 的低 8 位**可以**包含与该上下文关联的 `capset_id`。在这种情况下，设备**必须**创建能够处理指定命令流的上下文。

  如果 `context_init` 的低 8 位为零，上下文的类型由设备决定。

VIRTIO_GPU_CMD_CTX_DESTROY
: —

VIRTIO_GPU_CMD_CTX_ATTACH_RESOURCE
: —

VIRTIO_GPU_CMD_CTX_DETACH_RESOURCE
: 管理 virtio-gpu 3D 上下文。

VIRTIO_GPU_CMD_RESOURCE_CREATE_3D
: 创建 virtio-gpu 3D 资源。

VIRTIO_GPU_CMD_TRANSFER_TO_HOST_3D
: —

VIRTIO_GPU_CMD_TRANSFER_FROM_HOST_3D
: 从 virtio-gpu 3D 资源传出数据，或向其传入数据。

VIRTIO_GPU_CMD_SUBMIT_3D
: 提交不透明的命令流。命令流的类型在创建上下文时确定。

VIRTIO_GPU_CMD_RESOURCE_MAP_BLOB
: 把仅主机 blob 资源映射到主机可见内存区域中的某个偏移处。请求数据为 `struct virtio_gpu_resource_map_blob`。驱动**不得**映射已经映射的 blob 资源。响应类型为 VIRTIO_GPU_RESP_OK_MAP_INFO。此功能是可选的，通过 VIRTIO_GPU_F_RESOURCE_BLOB 特性位协商，并需检查主机可见内存区域是否存在。

  ```c
  struct virtio_gpu_resource_map_blob {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 resource_id;
          le32 padding;
          le64 offset;
  };

  #define VIRTIO_GPU_MAP_CACHE_MASK      0x0f
  #define VIRTIO_GPU_MAP_CACHE_NONE      0x00
  #define VIRTIO_GPU_MAP_CACHE_CACHED    0x01
  #define VIRTIO_GPU_MAP_CACHE_UNCACHED  0x02
  #define VIRTIO_GPU_MAP_CACHE_WC        0x03
  struct virtio_gpu_resp_map_info {
          struct virtio_gpu_ctrl_hdr hdr;
          u32 map_info;
          u32 padding;
  };
  ```

  如果已协商 VIRTIO_GPU_F_BLOB_ALIGNMENT，`offset` 按设备配置中定义的 `blob_alignment` 对齐。

VIRTIO_GPU_CMD_RESOURCE_UNMAP_BLOB
: 解除仅主机 blob 资源在主机可见内存区域中的映射。请求数据为 `struct virtio_gpu_resource_unmap_blob`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。此功能是可选的，通过 VIRTIO_GPU_F_RESOURCE_BLOB 特性位协商，并需检查主机可见内存区域是否存在。

  ```c
  struct virtio_gpu_resource_unmap_blob {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 resource_id;
          le32 padding;
  };
  ```

(drivernormative:device-types-gpu-device-device-operation-device-operation-controlq-3d)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：controlq（3D）

- 如果已协商 VIRTIO_GPU_F_BLOB_ALIGNMENT，那么在 VIRTIO_GPU_CMD_RESOURCE_MAP_BLOB 请求中，`offset` **必须**按设备配置中定义的 `blob_alignment` 对齐。

(sec:device-types-gpu-device-device-operation-device-operation-cursorq)=
### 设备操作：cursorq

两条 cursorq 命令使用相同的命令结构体。

```c
struct virtio_gpu_cursor_pos {
        le32 scanout_id;
        le32 x;
        le32 y;
        le32 padding;
};

struct virtio_gpu_update_cursor {
        struct virtio_gpu_ctrl_hdr hdr;
        struct virtio_gpu_cursor_pos pos;
        le32 resource_id;
        le32 hot_x;
        le32 hot_y;
        le32 padding;
};
```

VIRTIO_GPU_CMD_UPDATE_CURSOR
: 更新光标。请求数据为 `struct virtio_gpu_update_cursor`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  完整的光标更新。光标将从指定的 `resource_id` 加载，并移动到 `pos`。驱动必须事先（使用控制队列命令）把光标传输到该资源中，并（使用栅栏）确保填充该资源的命令确实已经处理完毕。

VIRTIO_GPU_CMD_MOVE_CURSOR
: 移动光标。请求数据为 `struct virtio_gpu_update_cursor`。响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  把光标移动到 `pos` 指定的位置。其他字段不使用，设备会将其忽略。

(sec:device-types-gpu-device-vga-compatibility)=
## VGA 兼容性

仅适用于 PCI 总线上的 Virtio。GPU 设备可以具备 VGA 兼容性，也可以不具备。具备 VGA 兼容性时，PCI 类应为 DISPLAY_VGA，否则应为 DISPLAY_OTHER。

VGA 兼容性：PCI 区域 0 中是线性帧缓冲，并且提供标准 VGA 寄存器。配置扫描输出（VIRTIO_GPU_CMD_SET_SCANOUT）会使设备从 VGA 兼容模式切换到原生 virtio 模式。复位则会使设备切换回 VGA 兼容模式。

注意：qemu 的实现还在 PCI 区域 1 提供了 bochs dispi 接口的 I/O 端口和 MMIO BAR，因此与 qemu stdvga 完全兼容（见 qemu 源码树中的 [docs/specs/standard-vga.txt](https://git.qemu-project.org/?p=qemu.git;a=blob;f=docs/specs/standard-vga.txt;hb=HEAD)）。

[^tn-blob-alignment]: **译注**　原文给出的最大值为 4294967296，即 2 的 32 次方。`blob_alignment` 的类型为 `le32`，无法直接表示这个值。

[^tn-edid]: **译注**　原文在显示配置变化和设备初始化两处均写作由设备使用 `VIRTIO_GPU_CMD_GET_EDID` 获取 EDID。按下文的 controlq 命令说明，此命令由驱动发出，设备在响应中返回 EDID 数据。

[^tn-init-subject]: **译注**　原文将本节列入设备要求，第七章也将其列入设备一致性条款。这里查询显示信息和下文查询共享内存区域的要求均以驱动为主语。

[^tn-ctx-id]: **译注**　原文此处写作 `ctx_idx`，`struct virtio_gpu_ctrl_hdr` 中标识渲染上下文的字段为 `ctx_id`。

[^tn-capset-index]: **译注**　原文此处写作 `capset_idex`，上文的命令说明和下文的请求结构中均为 `capset_index`。紧接着的 `capset_id` 在英文发布版中因排版标记有误而显示为 `fieldcapset_id`。

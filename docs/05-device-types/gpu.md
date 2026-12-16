(sec:device-types-gpu-device)=
# GPU 设备

virtio-gpu 是一个基于 virtio 的图形适配器，既能工作在 2D 模式，也能工作在 3D 模式。3D 模式会把渲染操作卸载到主机的 GPU 上，因此要求主机具备支持 3D 的 GPU。

在 2D 模式下，virtio-gpu 设备支持 ARGB 硬件光标，也支持多个扫描输出（scanout，也叫显示头 head）。

(sec:device-types-gpu-device-device-id)=
## 设备 ID

16

(sec:device-types-gpu-device-virtqueues)=
## virtqueue

0
: controlq——用于发送控制命令的队列

1
: cursorq——用于发送光标更新的队列

两个队列的格式相同。每个请求和响应都带一个固定头部，后面跟与命令相关的数据字段。光标命令（VIRTIO_GPU_CMD_UPDATE_CURSOR 和 VIRTIO_GPU_CMD_MOVE_CURSOR）单独走 cursorq，相当于一条“快车道”，不会被 controlq 中耗时的命令拖住。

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

GPU 设备的配置使用下面的布局结构和定义：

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
: 向驱动通告待处理的事件。驱动**不得**写该字段。

`events_clear`
: 清除设备中待处理的事件。往某一位写 '1'，就会清掉 `events_read`
    中对应的位，行为与“写 1 清除”一致。

`num_scanouts`
: 设备支持的最大扫描输出数量。最小值为 1，最大值为 16。

`num_capsets`
: 设备支持的能力集（capability set）数量上限。最小值为零。

`blob_alignment`
: 设备对资源 blob 要求的最小对齐（字节），取值为 2 的幂。
    最小值为 1，最大值为 4294967296。

### 事件

VIRTIO_GPU_EVENT_DISPLAY
: 显示配置发生了变化。驱动**应当**用 VIRTIO_GPU_CMD_GET_DISPLAY_INFO
    命令从设备取回信息。如果协商了 EDID 支持（VIRTIO_GPU_F_EDID 特性位），
    设备还**应当**用 VIRTIO_GPU_CMD_GET_EDID 命令取回更新后的 EDID blob。

(devicenormative:device-types-gpu-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：设备初始化

驱动**应当**用 VIRTIO_GPU_CMD_GET_DISPLAY_INFO 命令查询设备的显示信息，并据此完成初始的扫描输出设置。如果协商了 EDID 支持（VIRTIO_GPU_F_EDID 特性位），设备还**应当**用 VIRTIO_GPU_CMD_GET_EDID 命令取回 EDID 信息。若取不到信息，或者所有显示都被禁用，驱动**可以**采用一个兜底配置，例如在 0 号显示上使用 1024x768。

驱动**应当**查询设备支持的所有共享内存区域。若设备支持共享内存，各区域的 `shmid`（见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-shared-memory-regions>`）**必须**是下列之一：

```c
enum virtio_gpu_shm_id {
        VIRTIO_GPU_SHM_ID_UNDEFINED = 0,
        VIRTIO_GPU_SHM_ID_HOST_VISIBLE = 1,
};
```

带 VIRTIO_GPU_SHM_ID_HOST_VISIBLE 的共享内存区域称为“主机可见内存区域”。如果主机可见内存区域可用，设备**必须**支持 VIRTIO_GPU_CMD_RESOURCE_MAP_BLOB 和 VIRTIO_GPU_CMD_RESOURCE_UNMAP_BLOB。

(sec:device-types-gpu-device-device-operation)=
## 设备操作

virtio-gpu 围绕“资源”这一概念构建，资源为宿主所私有。除非支持共享内存区域，否则客户机必须通过 DMA 把数据传到资源里。这是为了与将来的 3D 渲染对接而做的设计要求。在未加速的 2D 模式下，不支持从资源向外做 DMA 传输，只支持往资源里传。

资源初始是简单的 2D 资源，由宽、高、格式和一个标识符组成。客户机随后要为资源挂上后备存储，DMA 传输才能工作。这类似于真实 GPU 中的 GART。

### 设备操作：创建帧缓冲并配置扫描输出

- 用 VIRTIO_GPU_CMD_RESOURCE_CREATE_2D 创建一个主机资源。

- 从客户机 RAM 中分配一块帧缓冲，用
    VIRTIO_GPU_CMD_RESOURCE_ATTACH_BACKING 把它作为后备存储挂到刚
    创建的资源上。这里支持分散列表，因此帧缓冲在客户机物理内存中
    不必连续。

- 用 VIRTIO_GPU_CMD_SET_SCANOUT 把帧缓冲关联到某个显示的扫描输出。

### 设备操作：更新帧缓冲并扫描输出

- 在帧缓冲内存中完成渲染。

- 用 VIRTIO_GPU_CMD_TRANSFER_TO_HOST_2D 从客户机内存更新主机资源。

- 用 VIRTIO_GPU_CMD_RESOURCE_FLUSH 把更新后的资源刷到显示上。

### 设备操作：使用页面翻转

可以创建多个帧缓冲，用 VIRTIO_GPU_CMD_SET_SCANOUT 和 VIRTIO_GPU_CMD_RESOURCE_FLUSH 在它们之间翻转，同时用 VIRTIO_GPU_CMD_TRANSFER_TO_HOST_2D 更新那块当前不可见的帧缓冲。

### 设备操作：多头配置

有两个或更多显示时，配置方式可以不同：

- 只创建一个帧缓冲，关联到所有显示（镜像）。

- 为每个显示各创建一个帧缓冲。

- 创建一个大的帧缓冲，配置各扫描输出分别显示它的不同矩形区域。

(devicenormative:device-types-gpu-device-device-operation-device-operation-command-lifecycle-and-fencing)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作：命令生命周期与栅栏

设备**可以**异步处理 controlq 上的命令，在处理完成之前就把命令还给驱动。如果驱动需要知道处理何时结束，可以在请求中置起 VIRTIO_GPU_FLAG_FENCE 标志。这时设备**必须**在处理完成后才归还该命令。

注意：目前的 qemu 实现只在 3D 模式下（把处理卸载到主机 GPU 时）才做异步处理。

### 设备操作：配置鼠标光标

鼠标光标图像就是普通资源，只是大小必须是 64x64。驱动**必须**创建并填充该资源（使用常用的 VIRTIO_GPU_CMD_RESOURCE_CREATE_2D、VIRTIO_GPU_CMD_RESOURCE_ATTACH_BACKING 和 VIRTIO_GPU_CMD_TRANSFER_TO_HOST_2D 这些 controlq 命令），并确保它们已经完成（使用 VIRTIO_GPU_FLAG_FENCE）。

之后就可以向 cursorq 发送 VIRTIO_GPU_CMD_UPDATE_CURSOR，设置指针的形状和位置。若只想移动指针而不改形状，改用 VIRTIO_GPU_CMD_MOVE_CURSOR。

(sec:device-types-gpu-device-device-operation-device-operation-request-header)=
### 设备操作：请求头

virtqueue 上的所有请求和响应都有一个固定头部，使用下面的布局结构和定义：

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
: 指明驱动请求的类型（VIRTIO_GPU_CMD_*）或设备响应的类型
    （VIRTIO_GPU_RESP_*）。

`flags`
: 请求/响应的标志位。

`fence_id`
: 若驱动在请求的 `flags` 字段中置起 VIRTIO_GPU_FLAG_FENCE 位，
    设备**必须**：

  - 在响应中置起 VIRTIO_GPU_FLAG_FENCE 位，

  - 把请求中 `fence_id` 字段的内容复制到响应中，并且

  - 等命令处理完成后再发送响应。

`ctx_id`
: 渲染上下文（仅 3D 模式下使用）。

`ring_idx`
: 若支持 VIRTIO_GPU_F_CONTEXT_INIT，驱动**可以**在请求的 `flags` 中
    置起 VIRTIO_GPU_FLAG_INFO_RING_IDX 位。这时：

  - `ring_idx` 给出与上下文相关的环索引，最小值为 0，最大值为 63
       （含两端）。

  - 若置起了 VIRTIO_GPU_FLAG_FENCE，`fence_id` 就充当该同步时间线
       （由 `ctx_idx` 和环索引确定）上的序号。

  - 若置起了 VIRTIO_GPU_FLAG_FENCE，当与 `fence_id` 关联的命令完成时，
       设备**必须**在同一条同步时间线上，为所有序号小于或等于
       `fence_id` 的未完成命令发送响应。

成功时，如果没有载荷，设备返回 VIRTIO_GPU_RESP_OK_NODATA；否则由 `type` 字段指明载荷类型。

失败时，设备返回某个 VIRTIO_GPU_RESP_ERR_* 错误码。

(sec:device-types-gpu-device-device-operation-device-operation-controlq)=
### 设备操作：controlq

坐标一律以左上角为 0,0：x 增大向右，y 增大向下。

VIRTIO_GPU_CMD_GET_DISPLAY_INFO
: 取回当前的输出配置。没有请求数据（只有一个裸的 `struct virtio_gpu_ctrl_hdr`）。
    响应类型为 VIRTIO_GPU_RESP_OK_DISPLAY_INFO，响应数据为
    `struct virtio_gpu_resp_display_info`。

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

  响应中给出每个扫描输出的信息，包括该扫描输出是否启用，以及建议的
  位置和大小。

  大小（`width` 和 `height` 字段）类似 EDID 显示信息中的面板原生分辨率，
  区别在于虚拟机场景下，表示客户机显示的主机窗口被缩放时，这个大小会变化。

  位置（`x` 和 `y` 字段）描述各显示如何排列（比如哪一块是左边的显示）。

  用户启用显示时，`enabled` 字段被置起。它大致相当于物理显示接口的
  连接状态。

VIRTIO_GPU_CMD_GET_EDID
: 取回指定扫描输出的 EDID 数据。请求数据为 `struct virtio_gpu_get_edid`。
    响应类型为 VIRTIO_GPU_RESP_OK_EDID，响应数据为
    `struct virtio_gpu_resp_edid`。该支持是可选的，通过
    VIRTIO_GPU_F_EDID 特性位协商。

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

  响应中给出该扫描输出的 EDID 显示数据块（由 VESA 规定）。

VIRTIO_GPU_CMD_RESOURCE_CREATE_2D
: 在主机上创建 2D 资源。请求数据为
    `struct virtio_gpu_resource_create_2d`。响应类型为
    VIRTIO_GPU_RESP_OK_NODATA。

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

  该命令按指定的宽、高和格式在主机上创建一个 2D 资源。资源 ID 由客户机生成。

VIRTIO_GPU_CMD_RESOURCE_UNREF
: 销毁资源。请求数据为 `struct virtio_gpu_resource_unref`。
    响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_resource_unref {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 resource_id;
          le32 padding;
  };
  ```

  该命令告知主机：客户机不再需要这个资源。

VIRTIO_GPU_CMD_SET_SCANOUT
: 为单个输出设置扫描输出参数。请求数据为
    `struct virtio_gpu_set_scanout`。响应类型为
    VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_set_scanout {
          struct virtio_gpu_ctrl_hdr hdr;
          struct virtio_gpu_rect r;
          le32 scanout_id;
          le32 resource_id;
  };
  ```

  该命令为单个扫描输出设置参数。resource_id 是要从中扫描输出的资源，
  同时给出一个矩形。

  扫描输出矩形必须完全落在底层资源的范围内。允许扫描输出之间重叠
  （甚至完全相同），典型场景就是屏幕镜像。

  驱动可以用 resource_id = 0 来禁用某个扫描输出。

VIRTIO_GPU_CMD_RESOURCE_FLUSH
: 刷新扫描输出资源。请求数据为
    `struct virtio_gpu_resource_flush`。响应类型为
    VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_resource_flush {
          struct virtio_gpu_ctrl_hdr hdr;
          struct virtio_gpu_rect r;
          le32 resource_id;
          le32 padding;
  };
  ```

  该命令把资源刷到屏幕上。它接受一个矩形和一个资源 ID，并刷新所有正在
  使用该资源的扫描输出。

VIRTIO_GPU_CMD_TRANSFER_TO_HOST_2D
: 从客户机内存传输到主机资源。请求数据为
    `struct virtio_gpu_transfer_to_host_2d`。响应类型为
    VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_transfer_to_host_2d {
          struct virtio_gpu_ctrl_hdr hdr;
          struct virtio_gpu_rect r;
          le64 offset;
          le32 resource_id;
          le32 padding;
  };
  ```

  该命令接受一个资源 ID、资源内部的目标偏移，以及要传到该资源主机侧
  后备存储的一个框。

VIRTIO_GPU_CMD_RESOURCE_ATTACH_BACKING
: 为资源指定后备页。请求数据为
    `struct virtio_gpu_resource_attach_backing`，后面跟着若干
    `struct virtio_gpu_mem_entry` 表项。响应类型为
    VIRTIO_GPU_RESP_OK_NODATA。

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

  该命令把一组客户机页指定为该资源的后备存储。此后针对该资源的传输
  操作都使用这些页。

VIRTIO_GPU_CMD_RESOURCE_DETACH_BACKING
: 解除资源的后备页。请求数据为
    `struct virtio_gpu_resource_detach_backing`。响应类型为
    VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  struct virtio_gpu_resource_detach_backing {
          struct virtio_gpu_ctrl_hdr hdr;
          le32 resource_id;
          le32 padding;
  };
  ```

  该命令把资源上的后备页都解除掉，用于客户机换页或对象销毁的情形。

VIRTIO_GPU_CMD_GET_CAPSET_INFO
: 取得与某个 `capset_index` 相关的信息，该索引**必须**小于设备配置中
    定义的 `num_capsets`。请求数据为
    `struct virtio_gpu_get_capset_info`。响应类型为
    VIRTIO_GPU_RESP_OK_CAPSET_INFO。

    成功时，`struct virtio_gpu_resp_capset_info` 中给出指定
    capset_index 对应能力集的 `capset_id`、`capset_max_version`、
    `capset_max_size`。其中 capset_id **必须**是下列之一（取值见下面的定义）：

  - [VIRTIO_GPU_CAPSET_VIRGL](https://gitlab.freedesktop.org/virgl/virglrenderer/-/blob/master/src/virgl_hw.h#L526) ——
    	Virgl（Gallium OpenGL）协议的第一版。

  - [VIRTIO_GPU_CAPSET_VIRGL2](https://gitlab.freedesktop.org/virgl/virglrenderer/-/blob/master/src/virgl_hw.h#L550) ——
    	capset 修复之后的 Virgl（Gallium OpenGL）协议第二版。

  - [VIRTIO_GPU_CAPSET_GFXSTREAM](https://android.googlesource.com/device/generic/vulkan-cereal/+/refs/heads/master/protocols/) ——
    	gfxstream 的（基本）自动生成的 GLES 和 Vulkan 流式协议。

  - [VIRTIO_GPU_CAPSET_VENUS](https://gitlab.freedesktop.org/olv/venus-protocol) ——
    	Mesa 的（基本）自动生成的 Vulkan 协议。

  - [VIRTIO_GPU_CAPSET_CROSS_DOMAIN](https://chromium.googlesource.com/chromiumos/platform/crosvm/+/refs/heads/main/rutabaga_gfx/src/cross_domain/cross_domain_protocol.rs) ——
    	通过 Wayland 代理实现显示虚拟化的协议。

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
: 取得与某个 `capset_id` 和 `capset_version` 对应的能力集。
    请求数据为 `struct virtio_gpu_get_capset`。响应类型为
    VIRTIO_GPU_RESP_OK_CAPSET。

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
: 从资源创建一个可导出对象。请求数据为
    `struct virtio_gpu_resource_assign_uuid`。响应类型为
    VIRTIO_GPU_RESP_OK_RESOURCE_UUID，响应数据为
    `struct virtio_gpu_resp_resource_uuid`。该支持是可选的，通过
    VIRTIO_GPU_F_RESOURCE_UUID 特性位协商。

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

  响应中给出一个 UUID，用于标识由该宿主私有资源创建出的可导出对象。
  注意，如果该资源挂有后备存储，其他设备通过该导出对象对宿主私有资源
  所做的修改，要等这些数据被传回后备存储之后才能在后者中看到。

VIRTIO_GPU_CMD_RESOURCE_CREATE_BLOB
: 创建一个 virtio-gpu blob 资源。请求数据为
    `struct virtio_gpu_resource_create_blob`，后面跟着若干
    `struct virtio_gpu_mem_entry` 表项。响应类型为
    VIRTIO_GPU_RESP_OK_NODATA。该支持是可选的，通过
    VIRTIO_GPU_F_RESOURCE_BLOB 特性位协商。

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

  blob 资源是以下几类内存的容器：

  - 一块客户机内存分配（称为“仅客户机 blob 资源”）。

  - 一块主机内存分配（称为“仅主机 blob 资源”）。

  - 一块客户机内存加一块主机内存分配（称为“默认 blob 资源”）。

  blob 资源的内存属性**必须**由 `blob_mem` 描述，且该值**必须**非零。

  对默认 blob 资源和仅客户机 blob 资源，可以为资源指定 `nr_entries`
  个客户机内存表项。对默认 blob 资源（即 `blob_mem` 为
  VIRTIO_GPU_BLOB_MEM_HOST3D_GUEST 时），这些内存表项充当主机内存的
  影子缓冲区。为便于那些支持换入换出的驱动，`nr_entries` 也可以为零，
  随后再用 VIRTIO_GPU_CMD_RESOURCE_ATTACH_BACKING 挂上；
  VIRTIO_GPU_CMD_RESOURCE_DETACH_BACKING 可用来解除这些内存表项。

  只有在支持 VIRTIO_GPU_F_VIRGL 时，`blob_mem` 才能是
  VIRTIO_GPU_BLOB_MEM_HOST3D 或 VIRTIO_GPU_BLOB_MEM_HOST3D_GUEST。
  无论是否支持 VIRTIO_GPU_F_VIRGL，VIRTIO_GPU_BLOB_MEM_GUEST 都有效。

  对 VIRTIO_GPU_BLOB_MEM_HOST3D 和 VIRTIO_GPU_BLOB_MEM_HOST3D_GUEST，
  virtio-gpu 资源**必须**由 `blob_id` 所指的渲染上下文本地对象创建，
  实际分配通过 VIRTIO_GPU_CMD_SUBMIT_3D 完成。

  如果 blob 资源要用于内存访问、在驱动实例之间共享，或与其他设备共享，
  驱动**必须**告知设备，具体通过 `blob_flags` 字段。

  若置起了 VIRTIO_GPU_F_VIRGL，VIRTIO_GPU_CMD_TRANSFER_TO_HOST_3D 和
  VIRTIO_GPU_CMD_TRANSFER_FROM_HOST_3D 都可以用来更新资源。驱动对
  blob 资源持有的图像/缓冲区视图不受限制。

  若协商了 VIRTIO_GPU_F_BLOB_ALIGNMENT，`size` 要按设备配置中定义的
  `blob_alignment` 对齐。

VIRTIO_GPU_CMD_SET_SCANOUT_BLOB
: 为 blob 资源设置扫描输出参数。请求数据为
    `struct virtio_gpu_set_scanout_blob`。响应类型为
    VIRTIO_GPU_RESP_OK_NODATA。该支持是可选的，通过
    VIRTIO_GPU_F_RESOURCE_BLOB 特性位协商。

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

  矩形 `r` 表示 blob 资源中被显示的那一部分，其余字段是与该 blob 资源
  相关的元数据。format **必须**取 `enum virtio_gpu_formats` 中的某个值。
  格式**可以**是带头部平面和数据平面的压缩格式。

(drivernormative:device-types-gpu-device-device-operation-device-operation-controlq)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：controlq

- 若协商了 VIRTIO_GPU_F_BLOB_ALIGNMENT，在
  VIRTIO_GPU_CMD_RESOURCE_CREATE_BLOB 请求中，`size` **必须**按设备
  配置中定义的 `blob_alignment` 对齐。

(sec:device-types-gpu-device-device-operation-device-operation-controlq-3d)=
### 设备操作：controlq（3D）

若设置了 VIRTIO_GPU_F_VIRGL 特性位，设备就支持这些命令。

VIRTIO_GPU_CMD_CTX_CREATE
: 创建一个上下文，用于提交不透明的命令流。请求数据为
    `struct virtio_gpu_ctx_create`。响应类型为
    VIRTIO_GPU_RESP_OK_NODATA。

  ```c
  #define VIRTIO_GPU_CONTEXT_INIT_CAPSET_ID_MASK 0x000000ff;
  struct virtio_gpu_ctx_create {
         struct virtio_gpu_ctrl_hdr hdr;
         le32 nlen;
         le32 context_init;
         char debug_name[64];
  };
  ```

  实现**必须**为 `hdr` 中给出的 `ctx_id` 创建一个上下文。为便于调试，
  驱动还会提供 `debug_name` 及其长度 `nlen`。若支持
  VIRTIO_GPU_F_CONTEXT_INIT，`context_init` 的低 8 位**可以**存放与该
  上下文关联的 `capset_id`；这种情况下，设备**必须**创建能够处理指定
  命令流的上下文。

  若 `context_init` 的低 8 位为零，上下文类型由设备决定。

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
: 在 virtio-gpu 3D 资源与主机之间传输数据。

VIRTIO_GPU_CMD_SUBMIT_3D
: 提交一段不透明的命令流。命令流的类型在创建上下文时确定。

VIRTIO_GPU_CMD_RESOURCE_MAP_BLOB
: 把仅主机 blob 资源映射到主机可见内存区域中的某个偏移。请求数据为
    `struct virtio_gpu_resource_map_blob`。驱动**不得**映射已经映射过的
    blob 资源。响应类型为 VIRTIO_GPU_RESP_OK_MAP_INFO。该支持是可选的，
    通过 VIRTIO_GPU_F_RESOURCE_BLOB 特性位协商，并需确认主机可见内存
    区域存在。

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

  若协商了 VIRTIO_GPU_F_BLOB_ALIGNMENT，`offset` 要按设备配置中定义的
  `blob_alignment` 对齐。

VIRTIO_GPU_CMD_RESOURCE_UNMAP_BLOB
: 把仅主机 blob 资源从主机可见内存区域中解除映射。请求数据为
    `struct virtio_gpu_resource_unmap_blob`。响应类型为
    VIRTIO_GPU_RESP_OK_NODATA。该支持是可选的，通过
    VIRTIO_GPU_F_RESOURCE_BLOB 特性位协商，并需确认主机可见内存
    区域存在。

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

- 若协商了 VIRTIO_GPU_F_BLOB_ALIGNMENT，在
  VIRTIO_GPU_CMD_RESOURCE_MAP_BLOB 请求中，`offset` **必须**按设备配置
  中定义的 `blob_alignment` 对齐。

(sec:device-types-gpu-device-device-operation-device-operation-cursorq)=
### 设备操作：cursorq

两个光标命令使用同一个命令结构。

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
: 更新光标。请求数据为 `struct virtio_gpu_update_cursor`。
  响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  这是完整的光标更新：光标从指定的 `resource_id` 加载，并移动到 `pos`。
  驱动必须事先把光标传到该资源里（通过控制队列命令），并确保填充该资源
  的命令确实已处理完（借助栅栏）。

VIRTIO_GPU_CMD_MOVE_CURSOR
: 移动光标。请求数据为 `struct virtio_gpu_update_cursor`。
  响应类型为 VIRTIO_GPU_RESP_OK_NODATA。

  把光标移到 `pos` 给出的位置。其余字段不使用，设备会忽略。

(sec:device-types-gpu-device-vga-compatibility)=
## VGA 兼容性

仅适用于 PCI 总线上的 Virtio。GPU 设备可以带 VGA 兼容性，也可以不带。带 VGA 兼容性时，PCI 类应为 DISPLAY_VGA；否则为 DISPLAY_OTHER。

VGA 兼容性：PCI 区域 0 是线性帧缓冲，并提供标准的 VGA 寄存器。配置扫描输出（VIRTIO_GPU_CMD_SET_SCANOUT）会让设备从 VGA 兼容模式切换到原生 virtio 模式；执行复位则会切回 VGA 兼容模式。

注意：qemu 的实现还在 PCI 区域 1 提供了 bochs dispi 接口的 I/O 端口和 MMIO BAR，因此与 qemu 的 stdvga 完全兼容（见 qemu 源码树中的 [docs/specs/standard-vga.txt](https://git.qemu-project.org/?p=qemu.git;a=blob;f=docs/specs/standard-vga.txt;hb=HEAD)）。
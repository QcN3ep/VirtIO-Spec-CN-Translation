(sec:device-types-memory-device)=
# 内存设备

virtio 内存设备在客户机物理地址空间中提供并管理一块内存区域。该内存区域被划分为若干固定大小的内存块，每个内存块处于已插入（plugged）或已拔出（unplugged）状态。内存块一旦插入，即可像普通 RAM 一样使用。驱动选择要插入或拔出的内存块，并请求设备执行插入或拔出。

设备通过设置设备配置中的 `requested_size` 来请求驱动插入一定数量的内存，该值可能在运行时发生变化。驱动负责通过插入或拔出内存块来满足这一请求。一旦 `plugged_size` 大于或等于 `requested_size`，设备将拒绝插入内存块的请求。

设备管理的内存区域分为两部分：可用区域和不可用区域。不可用区域中的所有内存块均处于已拔出状态，插入这些内存块的请求将被拒绝。设备会扩大可用区域，使其能够容纳 `requested_size`。通常，可用区域大于设备的 `requested_size`，以便驱动在选择要插入的内存块时有一定的灵活性。

初次启动时以及系统复位之后，所有内存块均处于已拔出状态。在极端情况下，系统复位之后内存块仍可能处于已插入状态；驱动通常会在初始化期间、开始选择要插入的内存块之前，先请求拔出全部内存。

设备管理的内存区域不会通过其他固件/硬件接口（例如 x86 上的 e820）作为 RAM 暴露。驱动负责决定如何使用已插入的内存块。一种常见用法是把已插入的内存块作为系统 RAM 暴露给操作系统，供页分配器使用。

某些平台为系统 RAM 提供内存属性，这些属性通常通过特殊的 CPU 指令查询和修改。内存属性也可能在访问内存时被隐式地查询或修改。内存属性可以包括高级内存保护、访问与修改指示，或在虚拟化环境中相关的内存使用指示。[^fn1] 对于已插入的设备内存，设备所提供的属性及其语义，与同一配置下同类 RAM 所具有的属性及语义完全相同。

(sec:device-types-memory-device-device-id)=
## 设备 ID

24

(sec:device-types-memory-device-virtqueues)=
## virtqueue

- 0：guest-request

(sec:device-types-memory-device-feature-bits)=
## 特性位

VIRTIO_MEM_F_ACPI_PXM (0)
: 设备配置中的 `node_id` 字段有效，并且对应一个 ACPI PXM。

VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE (1)
: 不允许驱动访问已拔出的内存。[^fn2]

VIRTIO_MEM_F_PERSISTENT_SUSPEND (2)
: 驱动可以允许客户机进入挂起状态（深度睡眠、suspend-to-RAM）。

(sec:device-types-memory-device-device-configuration-layout)=
## 设备配置布局

该配置中的所有字段始终可用，并且对驱动只读。

```c
struct virtio_mem_config {
  le64 block_size;
  le16 node_id;
  le8 padding[6];
  le64 addr;
  le64 region_size;
  le64 usable_region_size;
  le64 plugged_size;
  le64 requested_size;
};
```

`block_size`
: 内存块的大小和对齐要求（字节）。不可更改。

`node_id`
: 没有 VIRTIO_MEM_F_ACPI_PXM 时没有含义。有 VIRTIO_MEM_F_ACPI_PXM 时，该字段有效，并且对应一个 ACPI PXM。不可更改。

`padding`
: 没有含义，保留供将来使用。

`addr`
: 设备管理的内存区域起始处的客户机物理地址（字节）。不可更改。

`region_size`
: 设备管理的内存区域的大小（字节）。不可更改。

`usable_region_size`
: 设备管理的内存区域中可用区域的大小。最多可增长到 `region_size`。只会因 VIRTIO_MEM_REQ_UNPLUG_ALL 请求而缩小。

`plugged_size`
: 设备管理的内存区域的可用区域内已插入内存的数量（字节）。

`requested_size`
: 所请求的、在设备管理的内存区域的可用区域内插入的内存数量。

(drivernormative:device-types-memory-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备配置布局

驱动**不得**写入设备配置字段。

驱动**必须**忽略 `padding` 的值。

没有 VIRTIO_MEM_F_ACPI_PXM 时，驱动**必须**忽略 `node_id` 的值。

(devicenormative:device-types-memory-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备配置布局

设备**可以**改变 `usable_region_size` 和 `requested_size`。

除系统复位期间之外，设备**不得**改变 `block_size`、`node_id`、`addr` 和 `region_size`。

设备**必须**改变 `plugged_size`，使其反映已插入内存块的大小。

设备**必须**将 `usable_region_size` 设置为 `requested_size` 或更大的值。

设备**必须**将 `block_size` 设置为 2 的幂。

设备**必须**将 `addr`、`region_size`、`usable_region_size`、`plugged_size` 和 `requested_size` 设置为 `block_size` 的整数倍。

设备**必须**将 `region_size` 设置为 0 或更大的值。

除处理 UNPLUG ALL 请求期间或系统复位期间之外，设备**不得**缩小 `usable_region_size`。

改变 `usable_region_size` 或 `requested_size` 时，设备**必须**发送配置更新通知，处理 UNPLUG ALL 请求期间除外。

改变 `plugged_size` 时，设备**不应当**发送配置更新通知。

即使没有任何变化，设备也**可以**发送配置更新通知。

(device-types-memory-device-device-initialization)=
## 设备初始化

初始化时，驱动首先发现设备的 virtqueue，然后读取设备配置。

如果驱动检测到设备仍有已插入的内存（设备配置中的 `plugged_size` 大于 0），驱动将尝试通过发出 STATE 请求来重新初始化，或者尝试在继续之前拔出全部内存。如果某些已插入的内存可能仍然有用（例如用于系统转储，或在卸载驱动后仍在使用的内存），则可能需要特殊处理。

(drivernormative:device-types-memory-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

如果设备提供了 VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE，并且驱动支持该特性，驱动**应当**接受该特性。

如果设备仍有已插入的内存，并且这些已插入的内存未被使用，驱动**应当**反复发出 UNPLUG ALL 请求，直到成功为止。

(devicenormative:device-types-memory-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备初始化

如果 VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE 未被接受，设备**可以**不再继续工作。

设备复位期间，设备**不得**改变内存块的状态。

设备复位期间，设备**不得**修改已插入内存块的内存或内存属性。

如果平台支持在有已插入内存块的情况下挂起（深度睡眠、suspend-to-RAM），设备**应当**提供 VIRTIO_MEM_F_PERSISTENT_SUSPEND。

(sec:device-types-memory-device-device-operation)=
## 设备操作

设备把自己希望驱动经由该设备消费的内存数量通知驱动。设备的这些调整大小请求通过设备配置中的 `requested_size` 传达。驱动将作出反应，请求插入或拔出特定的内存块，使 `plugged_size` 尽可能接近 `requested_size`。

驱动在 guest-request virtqueue 上向设备发送请求，通知设备，然后等待设备响应。请求有一个定义请求类型的公共头部，其后是请求专属数据。所有请求均为 24 字节长，布局如下：

```c
struct virtio_mem_req {
  le16 type;
  le16 padding[3];

  union {
    struct virtio_mem_req_plug plug;
    struct virtio_mem_req_unplug unplug;
    struct virtio_mem_req_state state;
  } u;
}
```

可能的请求类型有：

```c
#define VIRTIO_MEM_REQ_PLUG            0
#define VIRTIO_MEM_REQ_UNPLUG          1
#define VIRTIO_MEM_REQ_UNPLUG_ALL      2
#define VIRTIO_MEM_REQ_STATE           3
```

响应有一个定义响应类型的公共头部，其后是请求专属数据。所有响应均为 10 字节长，布局如下：

```c
struct virtio_mem_resp {
  le16 type;
  le16 padding[3];

  union {
    struct virtio_mem_resp_state state;
  } u;
}
```

一般而言，可能的响应类型有：

```c
#define VIRTIO_MEM_RESP_ACK            0
#define VIRTIO_MEM_RESP_NACK           1
#define VIRTIO_MEM_RESP_BUSY           2
#define VIRTIO_MEM_RESP_ERROR          3
```

(drivernormative:device-types-memory-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**不得**写入已拔出内存块的内存，也**不得**修改其内存属性。

对于 `usable_region_size` 之外的已拔出内存块，驱动**不得**读取其内存，也**不得**查询其内存属性。

对于 `usable_region_size` 之内的已拔出内存块，驱动**不得**通过 DMA 读取其内存或查询其内存属性。

如果未协商 VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE，驱动**不应当**通过 CPU 读取 `usable_region_size` 之内已拔出内存块的内存，也**不应当**通过 CPU 查询其内存属性。

如果已协商 VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE，驱动**不得**读取已拔出内存块的内存，也**不得**查询其内存属性。

在相应的内存或内存属性仍在使用期间，驱动**不得**请求拔出这些内存块。

驱动**应当**在插入内存块之后对其进行初始化，因为其内容是未定义的。

驱动**应当**通过插入或拔出内存块来响应设备的调整大小请求（设备配置中的 `requested_size` 发生变化）。

驱动**应当**只插入自己实际能够使用的内存块。

驱动调整后的内存大小**可以**与设备请求的大小（设备配置中的 `requested_size`）不同。例如，缩小内存时，驱动可能无法腾出任何已插入的内存块供拔出。增大内存时，驱动也可能因对齐限制等原因，无法利用重新插入的内存块。

如果未协商 VIRTIO_MEM_F_PERSISTENT_SUSPEND，驱动**不得**允许客户机进入挂起状态（深度睡眠、suspend-to-RAM）。

(devicenormative:device-types-memory-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

设备为设备内存提供的内存属性及其语义，**必须**与平台在同一配置下为同类 RAM 提供的完全相同。

设备**可以**随时修改已拔出内存块的内存，或将此类内存块的内存属性重置为平台默认值。

设备**不得**修改已插入内存块的内存或内存属性。

设备**必须**允许驱动读写已插入内存块的内存，并允许其查询和修改这些内存块的内存属性。

如果未协商 VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE，设备**必须**允许驱动通过 CPU 读取 `usable_region_size` 之内已拔出内存块的内存，并查询其内存属性。[^fn3]

设备**可以**在系统复位期间改变内存块的状态。

设备**应当**在系统复位期间拔出所有内存块。

如果已协商 VIRTIO_MEM_F_PERSISTENT_SUSPEND，设备在挂起时或从挂起状态（深度睡眠、suspend-to-RAM）唤醒时，**不得**改变内存块的状态。[^tn-suspend-state]

(sec:device-types-memory-device-device-operation-plug-request)=
### PLUG 请求

请求插入当前处于已拔出状态的若干连续内存块。

PLUG 请求中请求专属数据的格式如下：

```c
struct virtio_mem_req_plug {
  le64 addr;
  le16 nb_blocks;
  le16 padding[3];
}
```

`addr` 是第一个内存块的客户机物理地址，`nb_blocks` 是连续内存块的数量。

响应中没有定义请求专属数据。

(drivernormative:device-types-memory-device-device-operation-plug-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：PLUG 请求

驱动**必须**忽略响应中除响应类型之外的所有内容。

(devicenormative:device-types-memory-device-device-operation-plug-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：PLUG 请求

设备**必须**忽略请求中除请求类型和请求专属数据之外的所有内容。

设备**必须**忽略请求的请求专属数据中的 `padding`。

如果 `addr` 未按设备配置中的 `block_size` 对齐、`nb_blocks` 不大于 0，或者请求覆盖了设备管理的内存区域中可用区域之外的任何内存块，设备**必须**以 VIRTIO_MEM_RESP_ERROR 拒绝该请求。

如果请求所覆盖的任何内存块已处于插入状态，设备**必须**以 VIRTIO_MEM_RESP_ERROR 拒绝该请求。

如果请求当前无法处理，设备**可以**以 VIRTIO_MEM_RESP_BUSY 拒绝该请求。

如果所有内存块均已成功插入，设备**必须**以 VIRTIO_MEM_RESP_ACK 确认该请求。设备**必须**在设备配置的 `plugged_size` 中反映这一变化。

(sec:device-types-memory-device-device-operation-unplug-request)=
### UNPLUG 请求

请求拔出当前处于已插入状态的若干连续内存块。

UNPLUG 请求中请求专属数据的格式如下：

```c
struct virtio_mem_req_unplug {
  le64 addr;
  le16 nb_blocks;
  le16 padding[3];
}
```

`addr` 是第一个内存块的客户机物理地址，`nb_blocks` 是连续内存块的数量。

响应中没有定义请求专属数据。

(drivernormative:device-types-memory-device-device-operation-unplug-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：UNPLUG 请求

驱动**必须**忽略响应中除响应类型之外的所有内容。

(devicenormative:device-types-memory-device-device-operation-unplug-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：UNPLUG 请求

设备**必须**忽略请求中除请求类型和请求专属数据之外的所有内容。

设备**必须**忽略请求的请求专属数据中的 `padding`。

如果 `addr` 未按设备配置中的 `block_size` 对齐、`nb_blocks` 不大于 0，或者请求覆盖了设备管理的内存区域中可用区域之外的任何内存块，设备**必须**以 VIRTIO_MEM_RESP_ERROR 拒绝该请求。

如果请求所覆盖的任何内存块已处于拔出状态，设备**必须**以 VIRTIO_MEM_RESP_ERROR 拒绝该请求。

如果请求当前无法处理，设备**可以**以 VIRTIO_MEM_RESP_BUSY 拒绝该请求。

如果所有内存块均已成功拔出，设备**必须**以 VIRTIO_MEM_RESP_ACK 确认该请求。设备**必须**在设备配置的 `plugged_size` 中反映这一变化。

(sec:device-types-memory-device-device-operation-unplug-all-request)=
### UNPLUG ALL 请求

请求拔出设备当前已插入的所有内存块。如果请求成功，设备配置中的 `plugged_size` 将为 0，并且 `usable_region_size` 可能已经改变。

请求中没有定义请求专属数据，只有请求类型有意义。响应中也没有定义请求专属数据，只有响应类型有意义。

(drivernormative:device-types-memory-device-device-operation-unplug-all-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：UNPLUG 请求

驱动**必须**忽略响应中除响应类型之外的任何数据。

(devicenormative:device-types-memory-device-device-operation-unplug-all-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：UNPLUG 请求

设备**必须**忽略请求中除请求类型之外的任何数据。

设备**必须**忽略请求的请求专属数据中的 `padding`。

如果请求当前无法处理，设备**可以**以 VIRTIO_MEM_RESP_BUSY 拒绝该请求。

如果所有内存块均已成功拔出，设备**必须**以 VIRTIO_MEM_RESP_ACK 确认该请求。

如果以 VIRTIO_MEM_RESP_ACK 确认该请求，设备**必须**将 `plugged_size` 设置为 0。

在以 VIRTIO_MEM_RESP_ACK 响应之前，设备**可以**修改 `usable_region_size`。

(sec:device-types-memory-device-device-operation-state-request)=
### STATE 请求

请求查询若干连续内存块的状态（已插入、已拔出、混合）。

STATE 请求中请求专属数据的格式如下：

```c
struct virtio_mem_req_state {
  le64 addr;
  le16 nb_blocks;
  le16 padding[3];
};
```

`addr` 是第一个内存块的客户机物理地址，`nb_blocks` 是连续内存块的数量。

STATE 响应中请求专属数据的格式如下：

```c
struct virtio_mem_resp_state {
  le16 type;
};
```

其中 `type` 为以下三种状态类型之一：

```c
#define VIRTIO_MEM_STATE_PLUGGED        0
#define VIRTIO_MEM_STATE_UNPLUGGED      1
#define VIRTIO_MEM_STATE_MIXED          2
```

(drivernormative:device-types-memory-device-device-operation-state-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：STATE 请求

驱动**必须**忽略响应中除响应类型和请求专属数据之外的所有内容。

如果响应类型不是 VIRTIO_MEM_RESP_ACK，驱动**必须**忽略响应中的请求专属数据。

(devicenormative:device-types-memory-device-device-operation-state-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：STATE 请求

设备**必须**忽略请求中除请求类型和请求专属数据之外的所有内容。

设备**必须**忽略请求的请求专属数据中的 `padding`。

如果 `addr` 未按设备配置中的 `block_size` 对齐、`nb_blocks` 不大于 0，或者请求覆盖了设备管理的内存区域中可用区域之外的任何内存块，设备**必须**以 VIRTIO_MEM_RESP_ERROR 拒绝该请求。

设备**必须**以 VIRTIO_MEM_RESP_ACK 确认该请求，并提供这些内存块的状态。

如果所请求的内存块均已插入，设备**必须**将响应中的状态类型设置为 VIRTIO_MEM_STATE_PLUGGED。如果所请求的内存块均已拔出，设备**必须**将响应中的状态类型设置为 VIRTIO_MEM_STATE_UNPLUGGED。否则，设备**必须**将响应中的状态类型设置为 VIRTIO_MEM_STATE_MIXED。

[^fn1]: 例如，s390x 为每个 4 KiB 页提供存储键（storage key），并且视配置而定，还可能为每个 4 KiB 页提供存储属性。

[^fn2]: 在内存属性可能在访问内存时被隐式修改的平台上，设备应提供此特性。

[^fn3]: 这是为了便于简化内存转储。CPU 应先将此类内存复制到其他位置，再开始 DMA。

[^tn-suspend-state]: **译注**　原文此处写作 `MUST NOT not change`，存在双重否定。结合 `VIRTIO_MEM_F_PERSISTENT_SUSPEND` 的含义和上文的挂起条件，译文将第二个 `not` 视为重复，按“不得改变”理解。

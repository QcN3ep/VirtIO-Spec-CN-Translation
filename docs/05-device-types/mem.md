(sec:device-types-memory-device)=
# 内存设备

virtio 内存设备在客户机物理地址空间中提供并管理一块内存区域。这块区域被划分为若干固定大小的内存块，每块要么处于已插入（plugged）状态，要么处于已拔出（unplugged）状态。内存块一旦插入，就可以当普通 RAM 使用。驱动选择要插入或拔出的内存块，并请求设备执行。

设备通过在配置中设置 `requested_size` 来要求驱动插入一定数量的内存，这个值可以在运行期变化。具体怎么满足这个要求，由驱动决定。一旦 `plugged_size` 大于或等于 `requested_size`，设备就会拒绝后续的插入请求。

设备管理的这块内存区域分为两部分：可用区域和不可用区域。不可用区域中的内存块都处于已拔出状态，对它们的插入请求会被拒绝。设备会让可用区域增长到能容纳 `requested_size`。通常可用区域会比 `requested_size` 大一些，好让驱动在挑选插入哪些内存块时有一定余地。

初次启动以及系统复位之后，所有内存块都是已拔出状态。极端情况下，系统复位后仍可能有内存块处于已插入状态，驱动一般在初始化时先请求拔出全部内存，然后再开始挑选要插入的块。

设备管理的这块内存区域不会通过其他固件/硬件接口（例如 x86 上的 e820）作为 RAM 暴露出来。已插入的内存块怎么用，由驱动决定。常见做法是把它们当作系统 RAM 交给操作系统，供页分配器使用。

有些平台会为系统 RAM 提供内存属性，通常要用特殊的 CPU 指令去查询和修改，也可能在访问内存时被隐式地查询或修改。这些属性包括高级内存保护、访问与修改指示，以及在虚拟化环境中才用得上的内存用途指示等等。[^fn1] 对已插入的设备内存，设备在相同配置下提供的属性及其语义，与同类 RAM 完全一致。

(sec:device-types-memory-device-device-id)=
## 设备 ID

24

(sec:device-types-memory-device-virtqueues)=
## virtqueue

0
: guest-request

(sec:device-types-memory-device-feature-bits)=
## 特性位

VIRTIO_MEM_F_ACPI_PXM (0)
: 设备配置中的 `node_id` 字段有效，且对应一个 ACPI PXM。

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
: 内存块的字节大小，同时也是对齐要求。不可更改。

`node_id`
: 没有 VIRTIO_MEM_F_ACPI_PXM 时没有意义。有
  VIRTIO_MEM_F_ACPI_PXM 时，该字段有效，对应一个 ACPI PXM。
  不可更改。

`padding`
: 没有意义，保留备将来使用。

`addr`
: 设备管理的内存区域起始处的客户机物理地址（字节）。不可更改。

`region_size`
: 设备管理的内存区域大小（字节）。不可更改。

`usable_region_size`
: 可用设备内存区域的大小。最大可增长到 `region_size`。
  只有处理 VIRTIO_MEM_REQ_UNPLUG_ALL 请求时才会缩小。

`plugged_size`
: 可用设备内存区域内已插入内存的字节数。

`requested_size`
: 希望可用设备内存区域内插入的内存数量。

(drivernormative:device-types-memory-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备配置布局

驱动**不得**写设备配置字段。

驱动**必须**忽略 `padding` 的取值。

没有 VIRTIO_MEM_F_ACPI_PXM 时，驱动**必须**忽略 `node_id` 的取值。

(devicenormative:device-types-memory-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备配置布局

设备**可以**改变 `usable_region_size` 和 `requested_size`。

除系统复位期间之外，设备**不得**改变 `block_size`、`node_id`、`addr` 和 `region_size`。

设备**必须**更新 `plugged_size`，使其反映已插入内存块的大小。

设备**必须**把 `usable_region_size` 设为 `requested_size` 或更大。

设备**必须**把 `block_size` 设为 2 的幂。

设备**必须**把 `addr`、`region_size`、`usable_region_size`、`plugged_size`、`requested_size` 都设为 `block_size` 的整数倍。

设备**必须**把 `region_size` 设为 0 或更大。

除处理 UNPLUG ALL 请求期间或系统复位期间之外，设备**不得**缩小 `usable_region_size`。

改变 `usable_region_size` 或 `requested_size` 时，设备**必须**发送配置更新通知，处理 UNPLUG ALL 请求期间除外。

改变 `plugged_size` 时，设备**不应当**发送配置更新通知。

即使什么都没变，设备**可以**照发配置更新通知。

(device-types-memory-device-device-initialization)=
## 设备初始化

初始化时，驱动先发现设备的各个 virtqueue，再读取设备配置。

如果驱动发现设备还有内存处于已插入状态（配置中的 `plugged_size` 大于 0），它要么尝试通过发送 STATE 请求重新初始化，要么先拔出全部内存再继续。若某些已插入的内存可能还有用（例如系统转储、卸载驱动后仍在使用的内存），则需要特殊处理。

(drivernormative:device-types-memory-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

如果设备提供 VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE 且驱动支持，驱动**应当**接受该特性。

如果设备还有已插入的内存、且这些内存并未在用，驱动**应当**反复发送 UNPLUG ALL 请求，直到成功。

(devicenormative:device-types-memory-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备初始化

若 VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE 未被接受，设备**可以**无法继续工作。

设备复位期间，设备**不得**改变内存块的状态。

设备复位期间，设备**不得**修改已插入内存块的内容或内存属性。

如果平台支持在内存块已插入的情况下挂起（深度睡眠、suspend-to-RAM），设备**应当**提供 VIRTIO_MEM_F_PERSISTENT_SUSPEND。

(sec:device-types-memory-device-device-operation)=
## 设备操作

设备通过配置中的 `requested_size` 告诉驱动自己希望驱动经由设备消费多少内存。驱动对此作出反应，请求插入或拔出特定的内存块，让 `plugged_size` 尽量贴近 `requested_size`。

驱动在 guest-request virtqueue 上向设备发送请求，通知设备，然后等设备回应。请求有一个公共头部说明请求类型，后面跟着请求专属数据。所有请求都是 24 字节，布局如下：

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

响应也有公共头部说明响应类型，后面跟着请求专属数据。所有响应都是 10 字节，布局如下：

```c
struct virtio_mem_resp {
  le16 type;
  le16 padding[3];

  union {
    struct virtio_mem_resp_state state;
  } u;
}
```

一般意义上的响应类型有：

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

驱动**不得**写已拔出内存块的内存，也**不得**修改其内存属性。

对于 `usable_region_size` 之外的已拔出内存块，驱动**不得**读其内存，也**不得**查询其内存属性。

对于 `usable_region_size` 之内的已拔出内存块，驱动**不得**通过 DMA 读其内存或查询其内存属性。

若未协商 VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE，驱动**不应当**通过 CPU 读 `usable_region_size` 之内的已拔出内存块的内存，也**不应当**查询其内存属性。

若已协商 VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE，驱动**不得**读已拔出内存块的内存，也**不得**查询其内存属性。

如果某个内存块上的内存或其属性仍在使用中，驱动**不得**请求拔出该内存块。

驱动**应当**在插入内存块之后对其初始化，因为其内容未定义。

设备请求调整大小时（配置中的 `requested_size` 发生变化），驱动**应当**通过插入或拔出内存块作出响应。

驱动**应当**只插入自己确实用得上的内存块。

驱动**可以**达不到请求的大小（配置中的 `requested_size`）。例如它腾不出已插入的内存块来拔出，或者插入之后也无法使用这些内存块（比如对齐不合适）。

若未协商 VIRTIO_MEM_F_PERSISTENT_SUSPEND，驱动**不得**允许客户机进入挂起状态（深度睡眠、suspend-to-RAM）。

(devicenormative:device-types-memory-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

对同一配置下的同类 RAM，平台提供什么样的内存属性、语义如何，设备为设备内存提供的就必须完全一致。

设备**可以**随时修改已拔出内存块的内容，或把这些内存块的内存属性重置为平台默认值。

设备**不得**修改已插入内存块的内容或内存属性。

对于已插入的内存块，设备**必须**允许驱动读写其内存、查询并修改其内存属性。

若未协商 VIRTIO_MEM_F_UNPLUGGED_INACCESSIBLE，设备**必须**允许驱动通过 CPU 读取 `usable_region_size` 之内的已拔出内存块，并查询其内存属性。[^fn3]

设备**可以**在系统复位期间改变内存块的状态。

设备**应当**在系统复位期间拔出所有内存块。

若已协商 VIRTIO_MEM_F_PERSISTENT_SUSPEND，设备在挂起或从挂起状态（深度睡眠、suspend-to-RAM）唤醒时，**不得**改变内存块的状态。

(sec:device-types-memory-device-device-operation-plug-request)=
### PLUG 请求

请求插入若干连续的、当前处于已拔出状态的内存块。

PLUG 请求中请求专属数据的格式为：

```c
struct virtio_mem_req_plug {
  le64 addr;
  le16 nb_blocks;
  le16 padding[3];
}
```

`addr` 是第一个内存块的客户机物理地址。
`nb_blocks` 是连续内存块的数量。

响应中没有定义请求专属数据。

(drivernormative:device-types-memory-device-device-operation-plug-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：PLUG 请求

响应中除响应类型之外的内容，驱动**必须**忽略。

(devicenormative:device-types-memory-device-device-operation-plug-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：PLUG 请求

请求中除请求类型和请求专属数据之外的内容，设备**必须**忽略。

请求专属数据中的 `padding`，设备**必须**忽略。

出现下列情况时，设备**必须**以 VIRTIO_MEM_RESP_ERROR 拒绝请求：`addr` 未按配置中的 `block_size` 对齐；`nb_blocks` 不大于 0；请求覆盖了可用设备内存区域之外的内存块。

请求所覆盖的任何内存块只要已经处于插入状态，设备**必须**以 VIRTIO_MEM_RESP_ERROR 拒绝。

若请求当前无法处理，设备**可以**以 VIRTIO_MEM_RESP_BUSY 拒绝。

所有内存块都插入成功时，设备**必须**以 VIRTIO_MEM_RESP_ACK 确认。设备**必须**在配置的 `plugged_size` 中反映这一变化。

(sec:device-types-memory-device-device-operation-unplug-request)=
### UNPLUG 请求

请求拔出若干连续的、当前处于已插入状态的内存块。

UNPLUG 请求中请求专属数据的格式为：

```c
struct virtio_mem_req_unplug {
  le64 addr;
  le16 nb_blocks;
  le16 padding[3];
}
```

`addr` 是第一个内存块的客户机物理地址。
`nb_blocks` 是连续内存块的数量。

响应中没有定义请求专属数据。

(drivernormative:device-types-memory-device-device-operation-unplug-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：UNPLUG 请求

响应中除响应类型之外的内容，驱动**必须**忽略。

(devicenormative:device-types-memory-device-device-operation-unplug-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：UNPLUG 请求

请求中除请求类型和请求专属数据之外的内容，设备**必须**忽略。

请求专属数据中的 `padding`，设备**必须**忽略。

出现下列情况时，设备**必须**以 VIRTIO_MEM_RESP_ERROR 拒绝请求：`addr` 未按配置中的 `block_size` 对齐；`nb_blocks` 不大于 0；请求覆盖了可用设备内存区域之外的内存块。

请求所覆盖的任何内存块只要已经处于拔出状态，设备**必须**以 VIRTIO_MEM_RESP_ERROR 拒绝。

若请求当前无法处理，设备**可以**以 VIRTIO_MEM_RESP_BUSY 拒绝。

所有内存块都拔出成功时，设备**必须**以 VIRTIO_MEM_RESP_ACK 确认。设备**必须**在配置的 `plugged_size` 中反映这一变化。

(sec:device-types-memory-device-device-operation-unplug-all-request)=
### UNPLUG ALL 请求

请求把设备当前已插入的所有内存块全部拔出。成功之后，配置中的 `plugged_size` 为 0，`usable_region_size` 可能已经变化。

这种请求没有请求专属数据，只有请求类型有意义。响应也没有响应专属数据，只有响应类型有意义。

(drivernormative:device-types-memory-device-device-operation-unplug-all-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：UNPLUG 请求

响应中除响应类型之外的其他数据，驱动**必须**忽略。

(devicenormative:device-types-memory-device-device-operation-unplug-all-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：UNPLUG 请求

请求中除请求类型之外的其他数据，设备**必须**忽略。

请求专属数据中的 `padding`，设备**必须**忽略。

若请求当前无法处理，设备**可以**以 VIRTIO_MEM_RESP_BUSY 拒绝。

所有内存块都拔出成功时，设备**必须**以 VIRTIO_MEM_RESP_ACK 确认。

若以 VIRTIO_MEM_RESP_ACK 确认，设备**必须**把 `plugged_size` 置为 0。

在回以 VIRTIO_MEM_RESP_ACK 之前，设备**可以**修改 `usable_region_size`。

(sec:device-types-memory-device-device-operation-state-request)=
### STATE 请求

查询若干连续内存块的状态（已插入、已拔出、混合）。

STATE 请求中请求专属数据的格式为：

```c
struct virtio_mem_req_state {
  le64 addr;
  le16 nb_blocks;
  le16 padding[3];
};
```

`addr` 是第一个内存块的客户机物理地址。
`nb_blocks` 是连续内存块的数量。

STATE 响应中请求专属数据的格式为：

```c
struct virtio_mem_resp_state {
  le16 type;
};
```

其中 `type` 取三种状态类型之一：

```c
#define VIRTIO_MEM_STATE_PLUGGED        0
#define VIRTIO_MEM_STATE_UNPLUGGED      1
#define VIRTIO_MEM_STATE_MIXED          2
```

(drivernormative:device-types-memory-device-device-operation-state-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：STATE 请求

响应中除响应类型和请求专属数据之外的内容，驱动**必须**忽略。

若响应类型不是 VIRTIO_MEM_RESP_ACK，响应中的请求专属数据驱动**必须**忽略。

(devicenormative:device-types-memory-device-device-operation-state-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：STATE 请求

请求中除请求类型和请求专属数据之外的内容，设备**必须**忽略。

请求专属数据中的 `padding`，设备**必须**忽略。

出现下列情况时，设备**必须**以 VIRTIO_MEM_RESP_ERROR 拒绝请求：`addr` 未按配置中的 `block_size` 对齐；`nb_blocks` 不大于 0；请求覆盖了可用设备内存区域之外的内存块。

设备**必须**以 VIRTIO_MEM_RESP_ACK 确认，并给出这些内存块的状态。

若请求的所有内存块都已插入，设备**必须**把响应中的状态类型置为 VIRTIO_MEM_STATE_PLUGGED。若全部已拔出，**必须**置为 VIRTIO_MEM_STATE_UNPLUGGED。其余情况，设备**必须**把响应中的状态类型置为 VIRTIO_MEM_STATE_MIXED。

[^fn1]: 例如 s390x 为每个 4 KiB 页提供存储键（storage key），并且视配置而定，
    还可能为每个 4 KiB 页提供存储属性。

[^fn2]: 在那些内存属性可能在访问内存时被隐式修改的平台上，设备应当提供这一特性。

[^fn3]: 这样便于简化内存转储。CPU 应当先把这类内存复制到别处，再开始 DMA。
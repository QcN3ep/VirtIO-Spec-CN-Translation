(sec:device-types-iommu-device)=
# IOMMU 设备

virtio-iommu 设备管理来自一个或多个端点的直接内存访问（DMA）。它既可以充当物理 IOMMU 的代理，管理分配给客户机的设备，也可以作为虚拟 IOMMU，管理模拟设备和半虚拟化设备。

驱动首先通过平台相关的机制发现由 virtio-iommu 设备管理的端点，然后发送请求，为这些端点创建虚拟地址空间以及虚拟地址到物理地址的映射。在最简单的形式下，virtio-iommu 支持四种请求：

1. 创建一个域，并把一个端点挂接到该域。

     `attach(endpoint = 0x8, domain = 1)`

2. 为一段客户机虚拟地址与客户机物理地址建立映射。

     `map(domain = 1, virt_start = 0x1000, virt_end = 0x1fff, phys = 0xa000, flags = READ)`

     现在，端点 0x8（例如 BDF 为 00:01.0 的硬件 PCI 端点）可以读取地址 0x1000-0x1fff。这些访问由 IOMMU 翻译为系统物理地址。

3. 移除该映射。

     `unmap(domain = 1, virt_start = 0x1000, virt_end = 0x1fff)`

     此后，端点 0x8 对地址 0x1000-0x1fff 的任何访问都会被拒绝。

4. 解除设备的挂接，并移除该域。

     `detach(endpoint = 0x8, domain = 1)`

(sec:device-types-iommu-device-device-id)=
## 设备 ID

23

(sec:device-types-iommu-device-virtqueues)=
## virtqueue

- 0：requestq
- 1：eventq

(sec:device-types-iommu-device-feature-bits)=
## 特性位

VIRTIO_IOMMU_F_INPUT_RANGE (0)
: 可用的虚拟地址范围在 `input_range` 中给出。

VIRTIO_IOMMU_F_DOMAIN_RANGE (1)
: 支持的域数量在 `domain_range` 中给出。

VIRTIO_IOMMU_F_MAP_UNMAP (2)
: 可以使用 map 和 unmap 请求。[^fn1]

VIRTIO_IOMMU_F_BYPASS (3)
: 未挂接到任何域的端点处于旁路模式。

VIRTIO_IOMMU_F_PROBE (4)
: 可以使用 PROBE 请求。

VIRTIO_IOMMU_F_MMIO (5)
: 可以使用 VIRTIO_IOMMU_MAP_F_MMIO 标志。

VIRTIO_IOMMU_F_BYPASS_CONFIG (6)
: struct virtio_iommu_config 的 `bypass` 字段决定未挂接到任何域的端点是否处于旁路模式。VIRTIO_IOMMU_ATTACH_F_BYPASS 标志决定已挂接到域的端点是否处于旁路模式。

(drivernormative:device-types-iommu-device-feature-bits)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：特性位

对于 VIRTIO_IOMMU_F_INPUT_RANGE、VIRTIO_IOMMU_F_DOMAIN_RANGE 和 VIRTIO_IOMMU_F_PROBE 特性位，只要设备提供了其中任何一个，驱动都**应当**接受。

(devicenormative:device-types-iommu-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：特性位

设备**应当**提供 VIRTIO_IOMMU_F_MAP_UNMAP 特性位。

VIRTIO_IOMMU_F_BYPASS_CONFIG 特性取代 VIRTIO_IOMMU_F_BYPASS。新设备**不应当**提供 VIRTIO_IOMMU_F_BYPASS。设备**不应当**同时提供 VIRTIO_IOMMU_F_BYPASS 和 VIRTIO_IOMMU_F_BYPASS_CONFIG。

(sec:device-types-iommu-device-device-configuration-layout)=
## 设备配置布局

`page_size_mask` 字段总是存在。其余字段是否存在，均取决于 {numref}`{number} <sec:device-types-iommu-device-feature-bits>` 中所述的特性位。

```c
struct virtio_iommu_config {
  le64 page_size_mask;
  struct virtio_iommu_range_64 {
    le64 start;
    le64 end;
  } input_range;
  struct virtio_iommu_range_32 {
    le32 start;
    le32 end;
  } domain_range;
  le32 probe_size;
  u8 bypass;
  u8 reserved[3];
};
```

(drivernormative:device-types-iommu-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备配置布局

协商了 VIRTIO_IOMMU_F_BYPASS_CONFIG 特性时，驱动**可以**写入 `bypass`。驱动**不得**写入其他任何设备配置字段。

驱动**不得**向 `bypass` 写入 0 和 1 以外的值。驱动**应当**忽略 `bypass` 的第 1-7 位。

(devicenormative:device-types-iommu-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备配置布局

设备**必须**在 `page_size_mask` 中至少设置一位，用以描述页粒度。设备**可以**在 `page_size_mask` 中设置多位。

如果设备提供 VIRTIO_IOMMU_F_BYPASS_CONFIG 特性，它**可以**把 `bypass` 字段初始化为 1。`bypass` 字段在设备复位时**不应当**改变，但在系统复位时**应当**恢复为初始值。

设备**不得**在 `bypass` 中呈现 0 和 1 以外的值。

(sec:device-types-iommu-device-device-initialization)=
## 设备初始化

设备复位时，所有端点都未挂接到任何域。

未来的设备可能会在 MAP/UNMAP 之外支持更多工作模式。驱动会验证设备是否设置了 VIRTIO_IOMMU_F_MAP_UNMAP，若未设置，则妥善地以失败告终。

(drivernormative:device-types-iommu-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

如果驱动无法发送 VIRTIO_IOMMU_T_MAP 和 VIRTIO_IOMMU_T_UNMAP 请求，就**不得**协商 VIRTIO_IOMMU_F_MAP_UNMAP。

如果协商了 VIRTIO_IOMMU_F_PROBE 特性，驱动**应当**在把每个端点挂接到域之前，为该端点发送一条 VIRTIO_IOMMU_T_PROBE 请求。

(sec:device-types-iommu-device-device-operations)=
## 设备操作

驱动在请求 virtqueue 上发送请求并通知设备，然后等待设备在已用环中归还该请求，并附带状态。所有请求都分为两部分：一部分设备可读，另一部分设备可写。

```c
struct virtio_iommu_req_head {
  u8   type;
  u8   reserved[3];
};

struct virtio_iommu_req_tail {
  u8   status;
  u8   reserved[3];
};
```

`type` 可以取以下值之一：

```c
#define VIRTIO_IOMMU_T_ATTACH     1
#define VIRTIO_IOMMU_T_DETACH     2
#define VIRTIO_IOMMU_T_MAP        3
#define VIRTIO_IOMMU_T_UNMAP      4
#define VIRTIO_IOMMU_T_PROBE      5
```

这里定义几个通用状态码。

```c
/* All good! Carry on. */
#define VIRTIO_IOMMU_S_OK         0
/* Virtio communication error */
#define VIRTIO_IOMMU_S_IOERR      1
/* Unsupported request */
#define VIRTIO_IOMMU_S_UNSUPP     2
/* Internal device error */
#define VIRTIO_IOMMU_S_DEVERR     3
/* Invalid parameters */
#define VIRTIO_IOMMU_S_INVAL      4
/* Out-of-range parameters */
#define VIRTIO_IOMMU_S_RANGE      5
/* Entry not found */
#define VIRTIO_IOMMU_S_NOENT      6
/* Bad address */
#define VIRTIO_IOMMU_S_FAULT      7
/* Insufficient resources */
#define VIRTIO_IOMMU_S_NOMEM      8
```

设备无法解析请求时，就无法设置 `status`。例如，请求的长度小于该类型请求所需的长度，设备因而无法定位请求的尾部 `tail`。在这种情况下，设备直接归还缓冲区，不向其中写入任何内容。

某些请求字段的取值范围限制在设备配置中给出：

- `page_size_mask` 是所有可映射页大小的位掩码。其中置位的最低有效位定义 IOMMU 映射的页粒度。

    IOMMU 支持的最小页粒度是一个字节。如果 `page_size_mask` 的第 0 位置位，驱动每次映射一个字节也是合法的。

    `page_size_mask` 中的其他位是提示，描述 IOMMU 设备能够高效处理的更大页大小。例如，设备使用页表树保存映射时，也许可以用中间层页表中的少数几个叶子表项描述大映射，而不必在树的最后一级使用大量表项。按大页大小对齐建立映射可以提升性能，因为所需的页表项和 TLB 项更少。

- 如果提供了 VIRTIO_IOMMU_F_DOMAIN_RANGE 特性，`domain_range` 描述 `domain` 字段支持的取值。如果未提供该特性，任何 `domain` 取值都有效。
- 如果提供了 VIRTIO_IOMMU_F_INPUT_RANGE 特性，`input_range` 给出 IOMMU 能够翻译的虚拟地址范围。任何针对该范围之外虚拟地址的映射请求都会失败。

    如果未提供该特性，虚拟映射可覆盖整个 64 位地址空间（`start = 0, end = 0xffffffff ffffffff`）。

满足以下任一条件时，端点处于旁路模式：

- 设备提供了 VIRTIO_IOMMU_F_BYPASS_CONFIG 特性，且满足下列条件之一：

  - 配置字段 `bypass` 为 1，且该端点未挂接到任何域。即使驱动未接受 VIRTIO_IOMMU_F_BYPASS_CONFIG 特性，只要设备将 `bypass` 初始化为 1，这一条件仍然适用。

  - 该端点挂接到了一个带 VIRTIO_IOMMU_ATTACH_F_BYPASS 标志的域。

- 设备与驱动协商了 VIRTIO_IOMMU_F_BYPASS 特性，且该端点未挂接到任何域。

处于旁路模式的端点发出的所有访问都被允许，并由 IOMMU 按恒等函数翻译。

(drivernormative:device-types-iommu-device-device-operations)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**应当**把 struct virtio_iommu_req_head 的 `reserved` 字段置零，并且**必须**忽略 struct virtio_iommu_req_tail 的 `reserved` 字段。

设备使用了某个缓冲区却没有写入它（即已用长度为零）时，驱动**应当**将其视为请求失败。

如果协商了 VIRTIO_IOMMU_F_INPUT_RANGE 特性，驱动**不得**发送 `virt_start` 小于 `input_range.start` 或 `virt_end` 大于 `input_range.end` 的请求。

如果协商了 VIRTIO_IOMMU_F_DOMAIN_RANGE 特性，驱动**不得**发送 `domain` 小于 `domain_range.start` 或大于 `domain_range.end` 的请求。

(devicenormative:device-types-iommu-device-device-operations)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

请求成功时，设备**应当**把 `status` 设为 VIRTIO_IOMMU_S_OK。

如果无法识别请求的 `type`，设备**不应当**写入缓冲区，并且**应当**把已用长度设为零。

设备**必须**忽略 struct virtio_iommu_req_head 的 `reserved` 字段，并且**应当**把 struct virtio_iommu_req_tail 的 `reserved` 字段置零。

对于未挂接到任何域、也不处于旁路模式的端点，设备**不应当**允许其访问客户机物理地址空间。

(sec:device-types-iommu-device-device-operations-attach-request)=
### ATTACH 请求

```c
struct virtio_iommu_req_attach {
  struct virtio_iommu_req_head head;
  le32 domain;
  le32 endpoint;
  le32 flags;
  u8   reserved[4];
  struct virtio_iommu_req_tail tail;
};

#define VIRTIO_IOMMU_ATTACH_F_BYPASS  (1 << 0)
```

把一个端点挂接到某个域。`domain` 在 virtio-iommu 设备内唯一标识一个域。如果该域在设备中不存在，则创建该域。`endpoint` 标识符的语义与平台相关，但须遵循以下规则：

- 从 virtio-iommu 的角度看，端点 ID 唯一标识一个端点。DMA 事务不由同一个 virtio-iommu 设备翻译的多个端点，可以具有相同的端点 ID；DMA 事务可能由同一个 virtio-iommu 设备翻译的端点，具有各不相同的端点 ID。
- 在某些平台上，可能无法把两个端点完全隔离。例如在常规 PCI 总线上，端点可以窥探同一总线上其他端点的 DMA 事务。这类限制需要以平台相关的方式告知。

多个端点可以挂接到同一个域。一个端点同一时间只能挂接到一个域。挂接到不同域的端点彼此隔离。

协商了 VIRTIO_IOMMU_F_BYPASS_CONFIG 时，驱动可以设置 VIRTIO_IOMMU_ATTACH_F_BYPASS 标志来创建旁路域。挂接到该域的端点处于旁路模式。

(drivernormative:device-types-iommu-device-device-operations-attach-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：ATTACH 请求

驱动**应当**把 `reserved` 置零。

驱动**应当**确保无法彼此隔离的端点挂接到同一个域。

如果该域已存在且是旁路域，驱动**应当**设置 VIRTIO_IOMMU_ATTACH_F_BYPASS 标志。如果该域已存在且不是旁路域，驱动**不应当**设置 VIRTIO_IOMMU_ATTACH_F_BYPASS 标志。

(devicenormative:device-types-iommu-device-device-operations-attach-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：ATTACH 请求

如果 ATTACH 请求的 `reserved` 字段不为零，设备**必须**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_INVAL。

如果设备无法识别 `flags` 中的某一位，它**必须**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_INVAL。

如果 `endpoint` 标识的端点不存在，设备**必须**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_NOENT。

如果已有另一个端点挂接到 `domain` 标识的域，设备**可以**把 `endpoint` 标识的端点挂接到该域。如果设备无法这样做，它**必须**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_UNSUPP。

如果该域已存在，而 VIRTIO_IOMMU_ATTACH_F_BYPASS 标志与该域不一致，设备**应当**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_INVAL。

如果 `endpoint` 标识的端点已挂接到另一个域，设备**应当**先解除它与那个域的挂接，再把它挂接到 `domain` 标识的域。这种情况下，设备的行为**应当**如同驱动先针对该 `endpoint` 发出一条 DETACH 请求，再发出这条 ATTACH 请求。如果设备无法做到这一点，它**必须**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_UNSUPP。

如果该端点的属性（通过 PROBE 请求获得）与已挂接到所请求域的其他端点的属性相容，设备**应当**挂接该端点；否则，设备**应当**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_UNSUPP。

未拒绝该请求的设备**必须**挂接该端点。

### DETACH 请求

```c
struct virtio_iommu_req_detach {
  struct virtio_iommu_req_head head;
  le32 domain;
  le32 endpoint;
  u8   reserved[8];
  struct virtio_iommu_req_tail tail;
};
```

解除端点与某个域的挂接。该请求完成后，该端点无法再访问该域中的任何映射。不过，该端点此后可能处于旁路模式，从而能够访问客户机物理地址空间。

所有端点都成功解除与某个域的挂接之后，该域即不复存在，驱动可以把它的 ID 重新用于另一个域。

(drivernormative:device-types-iommu-device-device-operations-detach-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：DETACH 请求

驱动**应当**把 `reserved` 置零。

(devicenormative:device-types-iommu-device-device-operations-detach-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：DETACH 请求

设备**必须**忽略 `reserved`。

如果 `endpoint` 标识的端点不存在，设备**必须**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_NOENT。

如果 `domain` 标识的域不存在，或者 `endpoint` 标识的端点未挂接到该域，设备**可以**把请求的 `status` 设为 VIRTIO_IOMMU_S_INVAL。

设备**必须**确保端点在解除与某个域的挂接之后，无法再访问该域中的任何映射。

(sec:device-types-iommu-device-device-operations-map-request)=
### MAP 请求

```c
struct virtio_iommu_req_map {
  struct virtio_iommu_req_head head;
  le32  domain;
  le64  virt_start;
  le64  virt_end;
  le64  phys_start;
  le32  flags;
  struct virtio_iommu_req_tail tail;
};

/* Read access is allowed */
#define VIRTIO_IOMMU_MAP_F_READ   (1 << 0)
/* Write access is allowed */
#define VIRTIO_IOMMU_MAP_F_WRITE  (1 << 1)
/* Accesses are to memory-mapped I/O device */
#define VIRTIO_IOMMU_MAP_F_MMIO   (1 << 2)
```

把一段虚拟地址连续的范围映射到一段大小相同、物理地址连续的范围。请求成功后，挂接到该域的所有端点都能访问 `[virt_start; virt_end]`（含两端）范围内的内存。例如，如果端点访问地址 `VA` ∈ `[virt_start; virt_end]`，设备（或物理 IOMMU）按 `PA = VA - virt_start + phys_start` 翻译该地址。如果访问参数与 `flags` 相符（例如访问为写操作，而 `flags` 为 VIRTIO_IOMMU_MAP_F_READ | VIRTIO_IOMMU_MAP_F_WRITE），IOMMU 就允许该访问到达 `PA`。

`virt_start` 和 `virt_end` 定义的范围应位于 `input_range` 规定的界限之内。令 `phys_end = phys_start + virt_end - virt_start`，则 `phys_start` 和 `phys_end` 定义的范围应位于客户机物理地址空间之内。这既包括上下限，也包括主机为自身使用而从客户机物理地址中划出的任何部分。客户机物理地址边界由主机以平台相关的方式设定。

`flags` 是否可用以及允许哪些组合，取决于底层 IOMMU 体系结构。VIRTIO_IOMMU_MAP_F_READ 和 VIRTIO_IOMMU_MAP_F_WRITE 通常都会实现，不过有时 WRITE 隐含 READ。此外，“WRITE 而非 READ”之类的组合可能不受支持。

VIRTIO_IOMMU_MAP_F_MMIO 标志是一种内存类型，而不是保护标志。只有协商了 VIRTIO_IOMMU_F_MMIO 特性时，它才可用。对该映射的访问不会被推测执行、缓冲、缓存、拆分为多次访问，也不会与其他访问合并。例如，在没有可用的 VIRTIO_IOMMU_RESV_MEM_T_MSI 区域时，可以用它来映射消息信号中断（MSI）的门铃。端点通过向另一个外设（即 IRQ 芯片）执行直接内存写入来触发中断。

只有协商了 VIRTIO_IOMMU_F_MAP_UNMAP 时，此请求才可用。

(drivernormative:device-types-iommu-device-device-operations-map-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：MAP 请求

驱动**应当**把 `flags` 中未定义的位设为零。

驱动**不应当**在旁路域上发送 MAP 请求。

`virt_end` **必须**严格大于 `virt_start`。[^tn-one-byte-map]

当物理范围对应内存映射的设备寄存器时，驱动**应当**设置 VIRTIO_IOMMU_MAP_F_MMIO 标志。物理范围**应当**只具有一种内存类型：要么是普通内存，要么是内存映射 I/O。

如果驱动打算允许挂接到该域的端点执行读访问，它**必须**设置 VIRTIO_IOMMU_MAP_F_READ 标志。

如果未协商 VIRTIO_IOMMU_F_MMIO 特性，驱动**不得**使用 VIRTIO_IOMMU_MAP_F_MMIO 标志。

(devicenormative:device-types-iommu-device-device-operations-map-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：MAP 请求

如果 `virt_start`、`phys_start` 或（`virt_end` + 1）未按页粒度对齐，设备**应当**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_RANGE。

如果所请求的范围内已经存在映射，设备**应当**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_INVAL。

如果设备无法识别 `flags` 中的某一位，它**必须**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_INVAL。

如果 `domain` 不存在，设备**应当**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_NOENT。

如果该域是旁路域，设备**应当**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_INVAL。

对于映射时未设置 VIRTIO_IOMMU_MAP_F_WRITE 标志的范围，设备**不得**允许写入。不过，如果底层体系结构不支持只写映射，那么对于映射时设置了 VIRTIO_IOMMU_MAP_F_WRITE 但未设置 VIRTIO_IOMMU_MAP_F_READ 的范围，设备**可以**允许读取。

(sec:device-types-iommu-device-device-operations-unmap-request)=
### UNMAP 请求

```c
struct virtio_iommu_req_unmap {
  struct virtio_iommu_req_head head;
  le32  domain;
  le64  virt_start;
  le64  virt_end;
  u8    reserved[4];
  struct virtio_iommu_req_tail tail;
};
```

解除用 VIRTIO_IOMMU_T_MAP 映射的一段地址范围。这里把“一个映射”定义为由单条 MAP 请求创建的一块虚拟区域。`[virt_start; virt_end]`（含两端）范围覆盖的所有映射都会被移除。

解除映射的语义在 {numref}`{number} <drivernormative:device-types-iommu-device-device-operations-unmap-request>` 和 {numref}`{number} <devicenormative:device-types-iommu-device-device-operations-unmap-request>` 中规定，并由下面的请求序列加以说明，这里假定每个示例序列都从空白地址空间开始。这里定义两个伪代码函数：`map(virt_start, virt_end) -> mapping` 和 `unmap(virt_start, virt_end)`。

```text
(1) unmap(virt_start=0,
          virt_end=4)            -> succeeds, doesn't unmap anything

(2) a = map(virt_start=0,
            virt_end=9);
    unmap(0, 9)                  -> succeeds, unmaps a

(3) a = map(0, 4);
    b = map(5, 9);
    unmap(0, 9)                  -> succeeds, unmaps a and b

(4) a = map(0, 9);
    unmap(0, 4)                  -> fails, doesn't unmap anything

(5) a = map(0, 4);
    b = map(5, 9);
    unmap(0, 4)                  -> succeeds, unmaps a

(6) a = map(0, 4);
    unmap(0, 9)                  -> succeeds, unmaps a

(7) a = map(0, 4);
    b = map(10, 14);
    unmap(0, 14)                 -> succeeds, unmaps a and b
```

如示例 (4) 所示，不支持只移除一个映射的一部分。

只有协商了 VIRTIO_IOMMU_F_MAP_UNMAP 时，此请求才可用。

(drivernormative:device-types-iommu-device-device-operations-unmap-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：UNMAP 请求

驱动**应当**把 `reserved` 字段置零。

由 `virt_start` 和 `virt_end` 定义的范围**应当**覆盖一个或多个由 MAP 请求创建的连续映射。该范围**可以**延伸到未映射的虚拟地址。

范围的第一个地址**必须**是某个映射的第一个地址，或者位于任何映射之外。范围的最后一个地址**必须**是某个映射的最后一个地址，或者位于任何映射之外。

驱动**不应当**在旁路域上发送 UNMAP 请求。

(devicenormative:device-types-iommu-device-device-operations-unmap-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：UNMAP 请求

如果 UNMAP 请求的 `reserved` 字段不为零，设备**可以**把请求的 `status` 设为 VIRTIO_IOMMU_S_INVAL，在这种情况下，设备**可以**仍然执行 UNMAP 操作。

如果 `domain` 不存在，设备**应当**把请求的 `status` 设为 VIRTIO_IOMMU_S_NOENT。

如果该域是旁路域，设备**应当**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_INVAL。

如果受该范围影响的某个映射没有被该范围完整覆盖（即该 UNMAP 请求会把该映射拆开），设备**应当**把请求的 `status` 设为 VIRTIO_IOMMU_S_RANGE，并且**不应当**移除任何映射。

如果该范围的一部分或全部未被现有映射覆盖，设备**应当**移除受该范围影响的所有映射，并把请求的 `status` 设为 VIRTIO_IOMMU_S_OK。

(sec:device-types-iommu-device-device-operations-probe-request)=
### PROBE 请求

如果存在 VIRTIO_IOMMU_F_PROBE 特性位，驱动会为 virtio-iommu 设备管理的每个端点发送一条 VIRTIO_IOMMU_T_PROBE 请求。该探测在把端点挂接到域之前进行。

```c
struct virtio_iommu_req_probe {
  struct virtio_iommu_req_head head;
  /* Device-readable */
  le32  endpoint;
  u8    reserved[64];

  /* Device-writable */
  u8    properties[probe_size];
  struct virtio_iommu_req_tail tail;
};
```

`endpoint`
: 含义与 ATTACH 和 DETACH 请求中的相同。

`reserved`
: 用作填充，使未来的扩展可以在设备可读部分增加字段。

`properties`
: 包含该 `endpoint` 的属性列表，由设备填写。`properties` 字段的长度为 `probe_size` 字节。每个属性都由一个 struct virtio_iommu_probe_property 头部描述，头部之后可以跟一个大小为 `length` 的值。

  ```c
  struct virtio_iommu_probe_property {
    le16 {
      type      : 12;
      reserved  : 4;
    };
    le16  length;
  };
  ```

驱动为 PROBE 请求分配一个缓冲区，其大小足以容纳 `probe_size` 字节的 `properties`。驱动写入 `endpoint`，并把该缓冲区加入请求队列。设备用该端点的属性列表填充 `properties` 字段。

驱动先读取 `type`，再读取 `length`，以此解析第一个属性。如果驱动能识别 `type`，就读取并处理该属性的其余部分。随后驱动读取下一个属性，它位于第一个属性起始处之后（`length` + 4）字节处，依此类推。驱动逐个解析所有属性，直到遇到空属性（`type` 为 0）或到达 `properties` 的末尾。

可用的属性类型见第 {numref}`{number} <sec:device-types-iommu-device-device-operations-probe-properties>` 节。

(drivernormative:device-types-iommu-device-device-operations-probe-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：PROBE 请求

`properties` 的大小**必须**为 `probe_size` 字节。

驱动**应当**把 PROBE 请求的 `reserved` 字段置零。

如果驱动无法识别某个属性的 `type`，它**应当**忽略该属性。

驱动**不应当**根据 `type` 推断属性长度。

对于 `reserved` 字段不为零的属性，驱动**必须**忽略。

如果驱动忽略了某个属性，它**应当**继续解析列表。

(devicenormative:device-types-iommu-device-device-operations-probe-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：PROBE 请求

设备**必须**忽略 PROBE 请求的 `reserved` 字段。

如果 `endpoint` 标识的端点不存在，设备**应当**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_NOENT。

如果设备未提供 VIRTIO_IOMMU_F_PROBE 特性，而驱动发送了 VIRTIO_IOMMU_T_PROBE 请求，设备**不应当**写入缓冲区，并且**应当**把已用长度设为零。

设备**应当**把属性的 `reserved` 字段置零。

设备**必须**把属性的大小（不含 struct virtio_iommu_probe_property 头部，以字节计）写入 `length`。

两个属性前后相邻时，设备**必须**把第二个属性放在第一个属性起始处之后恰好（`length` + 4）字节处。

如果 `properties` 列表小于 `probe_size`，设备**不应当**写入任何属性。设备**应当**拒绝该请求，并把 `status` 设为 VIRTIO_IOMMU_S_INVAL。

如果设备没有用属性填满全部 `probe_size` 字节，它**应当**用零填充 `properties` 中剩余的字节。

(sec:device-types-iommu-device-device-operations-probe-properties)=
### PROBE 属性

```c
#define VIRTIO_IOMMU_PROBE_T_RESV_MEM   1
```

(sec:device-types-iommu-device-device-operations-probe-properties-resvmem)=
#### 属性 RESV_MEM

RESV_MEM 属性描述一块保留的虚拟内存。设备可以用它描述驱动不能使用的、或具有特殊用途的虚拟地址范围。

```c
struct virtio_iommu_probe_resv_mem {
  struct virtio_iommu_probe_property head;
  u8    subtype;
  u8    reserved[3];
  le64  start;
  le64  end;
};
```

`start` 和 `end` 字段描述保留虚拟地址的范围。`subtype` 可以取以下值之一：

VIRTIO_IOMMU_RESV_MEM_T_RESERVED (0)
: 这些虚拟地址不能用于 MAP 请求。该区域由设备保留，例如平台需要自行建立 DMA 映射的情况。

VIRTIO_IOMMU_RESV_MEM_T_MSI (1)
: 该区域是消息信号中断（MSI）的门铃。它与 VIRTIO_IOMMU_RESV_MEM_T_RESERVED 类似，驱动不能映射该属性所描述的虚拟地址。

  此外，它还提供有关 MSI 门铃的信息。如果端点没有 VIRTIO_IOMMU_RESV_MEM_T_MSI 属性，驱动会为 MSI 控制器的门铃建立一个 MMIO 映射。

(drivernormative:device-types-iommu-device-device-operations-probe-properties-resvmem)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：属性 RESV_MEM

对于 VIRTIO_IOMMU_RESV_MEM_T_RESERVED 或 VIRTIO_IOMMU_RESV_MEM_T_MSI 属性所描述的任何虚拟地址，驱动**不应当**映射。

驱动**必须**忽略 `reserved`。

对于无法识别的 `subtype`，驱动**应当**按 VIRTIO_IOMMU_RESV_MEM_T_RESERVED 对待。

(devicenormative:device-types-iommu-device-device-operations-probe-properties-resvmem)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：属性 RESV_MEM

设备**应当**把 `reserved` 置零。

对于每个端点，设备**不应当**呈现多于一个 VIRTIO_IOMMU_RESV_MEM_T_MSI 属性。

对于同一个端点，设备**不应当**呈现多个彼此重叠的 RESV_MEM 属性。

设备**应当**拒绝与 RESV_MEM 区域重叠的 MAP 请求。

对于端点对 RESV_MEM 区域的访问，设备**不应当**允许其影响该端点和驱动以外的任何组件。

(sev:device-types-iommu-device-device-operations-fault-reporting)=
### 故障报告

设备可以在事件 virtqueue 上报告翻译故障和其他重要的异步事件。驱动先在该队列中填入设备可写的缓冲区。设备需要报告事件时，填写一个缓冲区并通知驱动。驱动处理该报告，然后向 virtqueue 加入一个新的缓冲区。

如果没有可用的缓冲区，设备可以等待某个缓冲区被处理，也可以丢弃该事件。

```c
struct virtio_iommu_fault {
  u8    reason;
  u8    reserved[3];
  le32  flags;
  le32  endpoint;
  le32  reserved1;
  le64  address;
};

#define VIRTIO_IOMMU_FAULT_F_READ     (1 << 0)
#define VIRTIO_IOMMU_FAULT_F_WRITE    (1 << 1)
#define VIRTIO_IOMMU_FAULT_F_ADDRESS  (1 << 8)
```

`reason`
: 本次报告的原因，可能取以下值：

  VIRTIO_IOMMU_FAULT_R_UNKNOWN (0)
  : 发生了内部错误，或者发生了无法用以下原因描述的错误。

  VIRTIO_IOMMU_FAULT_R_DOMAIN (1)
  : 端点在未挂接到任何域的情况下试图访问 `address`。

  VIRTIO_IOMMU_FAULT_R_MAPPING (2)
  : 端点试图访问 `address`，而该地址在域中未映射，或者不具有正确的保护标志。

`flags`
: 有关故障上下文的信息。

`endpoint`
: 引发故障的端点。

`reserved` 和 `reserved1`
: 应为零。

`address`
: 如果设置了 VIRTIO_IOMMU_FAULT_F_ADDRESS，则为引发故障的地址。

当故障由物理 IOMMU 报告时，故障原因可能与原始故障报告中的原因不完全一致。设备会尽力找出最接近的匹配。

如果设备遇到的内部错误并非由某个特定端点引起，驱动除了打印该故障并停止使用设备之外，不太可能采取其他措施，因此在事件队列上报告此类故障并无用处。这种情况下，建议使用 DEVICE_NEEDS_RESET 状态位。

(drivernormative:device-types-iommu-device-device-operations-fault-reporting)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：故障报告

如果 `reserved` 字段不为零，驱动**必须**忽略该故障报告。

驱动**必须**忽略 `reserved1`。

驱动**必须**忽略未定义的 `flags`。

如果驱动无法识别 `reason`，它**应当**按 VIRTIO_IOMMU_FAULT_R_UNKNOWN 处理该故障。

(devicenormative:device-types-iommu-device-device-operations-fault-reporting)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：故障报告

设备**应当**把 `reserved` 和 `reserved1` 置零。

设备**应当**把未定义的 `flags` 置零。

设备**应当**在 `endpoint` 中写入有效的端点 ID。

无论 `reason` 是什么，设备在任何故障报告中都**可以**省略设置 VIRTIO_IOMMU_FAULT_F_ADDRESS 和写入 `address`。

如果缓冲区太小，无法容纳故障报告，设备**不应当**使用多个缓冲区来描述该报告。设备**可以**退而使用能放入该缓冲区的旧版故障报告格式。

例如，如果设备实现的是本规范的较新版本，其故障报告包含更多字段，就会出现这种情况。

[^fn1]: 未来的扩展可能会增加不同的工作模式。目前只支持 VIRTIO_IOMMU_F_MAP_UNMAP。

[^tn-one-byte-map]: **译注**　原文在此要求 `virt_end` 严格大于 `virt_start`，但上文又允许在 `page_size_mask` 的第 0 位置位时一次映射一个字节。由于映射范围包含两个端点，映射一个字节时两个端点应当相等。

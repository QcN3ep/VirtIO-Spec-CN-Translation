(sec:device-types-iommu-device)=
# IOMMU 设备

virtio-iommu 设备管理来自一个或多个端点的直接内存访问（DMA）。它既可以充当物理 IOMMU 的代理，管理分配给客户机的设备，也可以作为虚拟 IOMMU，管理模拟设备和半虚拟化设备。

驱动先用平台相关的手段发现由 virtio-iommu 设备管理的端点，然后发送请求，为这些端点创建虚拟地址空间以及虚实地址映射。最简单的形式下，virtio-iommu 支持四种请求：

1. 创建一个域，并把端点挂到该域上。

     `attach(endpoint = 0x8, domain = 1)`

2. 在客户机虚拟地址与客户机物理地址之间建立一段范围的映射。

     `map(domain = 1, virt_start = 0x1000, virt_end = 0x1fff, phys = 0xa000, flags = READ)`

     例如 BDF 为 00:01.0 的硬件 PCI 端点 0x8，从现在起就可以读
     0x1000–0x1fff 这些地址。这些访问由 IOMMU 翻译成系统物理地址。

3. 删除该映射。

     `unmap(domain = 1, virt_start = 0x1000, virt_end = 0x1fff)`

     此后端点 0x8 对 0x1000–0x1fff 的任何访问都会被拒绝。

4. 摘下设备并删除该域。

     `detach(endpoint = 0x8, domain = 1)`

(sec:device-types-iommu-device-device-id)=
## 设备 ID

23

(sec:device-types-iommu-device-virtqueues)=
## virtqueue

0
: requestq

1
: eventq

(sec:device-types-iommu-device-feature-bits)=
## 特性位

VIRTIO_IOMMU_F_INPUT_RANGE (0)
: 可用的虚拟地址范围在 `input_range` 中给出。

VIRTIO_IOMMU_F_DOMAIN_RANGE (1)
: 支持的域数量在 `domain_range` 中给出。

VIRTIO_IOMMU_F_MAP_UNMAP (2)
: 提供 map 和 unmap 请求。[^fn1]

VIRTIO_IOMMU_F_BYPASS (3)
: 未挂到任何域上的端点处于旁路模式。

VIRTIO_IOMMU_F_PROBE (4)
: 提供 PROBE 请求。

VIRTIO_IOMMU_F_MMIO (5)
: 提供 VIRTIO_IOMMU_MAP_F_MMIO 标志。

VIRTIO_IOMMU_F_BYPASS_CONFIG (6)
: struct virtio_iommu_config 的 `bypass` 字段决定未挂到任何域上的
    端点是否处于旁路模式。标志 VIRTIO_IOMMU_ATTACH_F_BYPASS 决定
    已挂到域上的端点是否处于旁路模式。

(drivernormative:device-types-iommu-device-feature-bits)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：特性位

如果设备提供 VIRTIO_IOMMU_F_INPUT_RANGE、VIRTIO_IOMMU_F_DOMAIN_RANGE 和 VIRTIO_IOMMU_F_PROBE 这几个特性位，驱动**应当**接受。

(devicenormative:device-types-iommu-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：特性位

设备**应当**提供特性位 VIRTIO_IOMMU_F_MAP_UNMAP。

VIRTIO_IOMMU_F_BYPASS_CONFIG 特性取代 VIRTIO_IOMMU_F_BYPASS。新设备**不应当**提供 VIRTIO_IOMMU_F_BYPASS；设备也**不应当**同时提供 VIRTIO_IOMMU_F_BYPASS 和 VIRTIO_IOMMU_F_BYPASS_CONFIG。

(sec:device-types-iommu-device-device-configuration-layout)=
## 设备配置布局

`page_size_mask` 字段总是存在，其余字段是否可用都取决于 {numref}`{number} <sec:device-types-iommu-device-feature-bits>` 中所述的特性位。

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

协商了 VIRTIO_IOMMU_F_BYPASS_CONFIG 特性时，驱动**可以**写 `bypass`。驱动**不得**写其他任何设备配置字段。

驱动写入 `bypass` 的值**不得**是 0 或 1 之外的值。驱动**应当**忽略 `bypass` 的第 1–7 位。

(devicenormative:device-types-iommu-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备配置布局

设备**必须**在 `page_size_mask` 中至少置起一位，用以描述页粒度。设备**可以**在 `page_size_mask` 中置起多位。

如果设备提供 VIRTIO_IOMMU_F_BYPASS_CONFIG 特性，**可以**把 `bypass` 字段初始化为 1。`bypass` 字段在设备复位时**不应当**变化，但在系统复位时**应当**恢复为初始值。

设备**不得**在 `bypass` 中呈现 0 或 1 之外的值。

(sec:device-types-iommu-device-device-initialization)=
## 设备初始化

设备复位时，各端点都没有挂在任何域上。

将来的设备可能会在 MAP/UNMAP 之外支持更多工作模式。驱动要确认设备置起了 VIRTIO_IOMMU_F_MAP_UNMAP；若没有，就优雅地失败。

(drivernormative:device-types-iommu-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

如果驱动发不了 VIRTIO_IOMMU_T_MAP 和 VIRTIO_IOMMU_T_UNMAP 请求，就**不得**协商 VIRTIO_IOMMU_F_MAP_UNMAP。

如果协商了 VIRTIO_IOMMU_F_PROBE 特性，驱动**应当**在把端点挂到域上之前，为每个端点发送一条 VIRTIO_IOMMU_T_PROBE 请求。

(sec:device-types-iommu-device-device-operations)=
## 设备操作

驱动在 request virtqueue 上发送请求，通知设备，然后等设备在已用环中带状态归还该请求。所有请求都分成两部分：一部分设备可读，一部分设备可写。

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

类型可以取：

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

设备解析请求失败时，例如请求相对其类型来说太小、设备找不到 tail 部分，它就没法设置 `status`。这种情况下，设备不写缓冲区，直接把缓冲区归还。

某些请求字段的范围限制在设备配置中给出：

- `page_size_mask` 含所有可映射页大小的位掩码。其中置起的最低位
    定义 IOMMU 映射的页粒度。

    IOMMU 支持的最小页粒度是一个字节。若 `page_size_mask` 的第 0 位置起，
    驱动一次映射一个字节是合法的。

    `page_size_mask` 中的其他位是提示，描述 IOMMU 设备能高效处理的大页
    尺寸。例如设备用页表树保存映射时，可以用中间层的少数几个叶子表项
    描述大映射，而不必在树的最后一层堆上大量表项。按大页对齐建立映射
    可以提升性能，因为需要的页表项和 TLB 项更少。

- 如果提供了 VIRTIO_IOMMU_F_DOMAIN_RANGE 特性，`domain_range` 描述
    `domain` 字段支持的取值。未提供该特性时，任何 `domain` 取值都有效。

- 如果提供了 VIRTIO_IOMMU_F_INPUT_RANGE 特性，`input_range` 给出 IOMMU
    能够翻译的虚拟地址范围。任何指向该范围之外的虚拟地址的映射请求都会失败。

    未提供该特性时，虚拟映射覆盖整个 64 位地址空间
    （`start = 0, end = 0xffffffff ffffffff`）。

满足下列条件之一时，端点处于旁路模式：

- 提供了 VIRTIO_IOMMU_F_BYPASS_CONFIG 特性，并且：

  - 配置字段 `bypass` 为 1，且该端点未挂到任何域上。即使驱动不接受
            VIRTIO_IOMMU_F_BYPASS_CONFIG 特性、而设备把 `bypass` 字段初始化为 1，
            这一条同样适用。

            或者

  - 该端点通过 VIRTIO_IOMMU_ATTACH_F_BYPASS 挂到了某个域上。

    或者

- 协商了 VIRTIO_IOMMU_F_BYPASS 特性，且该端点未挂到任何域上。

旁路模式下的端点，其所有访问都被允许，并由 IOMMU 按恒等函数翻译。

(drivernormative:device-types-iommu-device-device-operations)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**应当**把 struct virtio_iommu_req_head 的 `reserved` 字段置零，并**必须**忽略 struct virtio_iommu_req_tail 的 `reserved` 字段。

设备使用某个缓冲区却没有写入它（即已用长度为零）时，驱动**应当**把它理解为请求失败。

如果协商了 VIRTIO_IOMMU_F_INPUT_RANGE 特性，驱动**不得**发送 `virt_start` 小于 `input_range.start`、或 `virt_end` 大于 `input_range.end` 的请求。

如果协商了 VIRTIO_IOMMU_F_DOMAIN_RANGE 特性，驱动**不得**发送 `domain` 小于 `domain_range.start`、或大于 `domain_range.end` 的请求。

(devicenormative:device-types-iommu-device-device-operations)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

请求成功时，设备**应当**把 `status` 置为 VIRTIO_IOMMU_S_OK。

若请求 `type` 无法识别，设备**不应当**写缓冲区，并**应当**把已用长度置为零。

设备**必须**忽略 struct virtio_iommu_req_head 的 `reserved` 字段，并**应当**把 struct virtio_iommu_req_tail 的 `reserved` 字段置零。

设备**不应当**让未挂到域上、也不处于旁路模式的端点访问客户机物理地址空间。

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

把一个端点挂到某个域上。`domain` 在 virtio-iommu 设备内唯一标识一个域。若该域在设备中不存在，则创建它。`endpoint` 标识符的语义与平台相关，但适用以下规则：

- 从 virtio-iommu 的角度看，端点 ID 唯一标识一个端点。若多个端点的
    DMA 事务不由同一个 virtio-iommu 设备翻译，它们可以有相同的端点 ID；
    DMA 事务可能由同一个 virtio-iommu 设备翻译的端点，其端点 ID 各不相同。

- 有些平台上无法把两个端点完全隔离。例如在常规 PCI 总线上，端点可以
   窥探同一总线上其他端点的 DMA 事务。这类限制需要用平台相关的方式告知。

多个端点可以挂到同一个域上。一个端点同一时间只能挂在一个域上。挂在不同域上的端点彼此隔离。

协商了 VIRTIO_IOMMU_F_BYPASS_CONFIG 后，驱动可以置起 VIRTIO_IOMMU_ATTACH_F_BYPASS 标志，创建一个旁路域。挂在该域上的端点处于旁路模式。

(drivernormative:device-types-iommu-device-device-operations-attach-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：ATTACH 请求

驱动**应当**把 `reserved` 置零。

驱动**应当**保证无法相互隔离的端点挂在同一个域上。

如果该域已存在且是旁路域，驱动**应当**置起 VIRTIO_IOMMU_ATTACH_F_BYPASS 标志；如果该域已存在且不是旁路域，驱动**不应当**置起该标志。

(devicenormative:device-types-iommu-device-device-operations-attach-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：ATTACH 请求

如果 ATTACH 请求的 `reserved` 字段不为零，设备**必须**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_INVAL。

如果设备不认识 `flags` 中的某一位，**必须**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_INVAL。

如果 `endpoint` 所指的端点不存在，设备**必须**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_NOENT。

如果已有另一个端点挂在 `domain` 所指的域上，设备**可以**把 `endpoint` 所指的端点挂到该域上；若不行，设备**必须**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_UNSUPP。

如果该域已存在，而 VIRTIO_IOMMU_ATTACH_F_BYPASS 标志与该域不一致，设备**应当**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_INVAL。

如果 `endpoint` 所指的端点已经挂在另一个域上，设备**应当**先把它从那个域上摘下，再挂到 `domain` 所指的域上。这种情况下，设备**应当**表现得像驱动先发了一条针对该 `endpoint` 的 DETACH 请求、随后再发 ATTACH 请求。若做不到，设备**必须**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_UNSUPP。

如果该端点的属性（由 PROBE 请求取得）与已挂在目标域上的其他端点的属性相容，设备**应当**把它挂上；否则设备**应当**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_UNSUPP。

未拒绝该请求的设备**必须**完成端点挂接。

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

把端点从某个域上摘下。该请求完成之后，该端点就无法再访问该域中的任何映射；不过它此时可能处于旁路模式，从而能访问客户机物理地址空间。

所有端点都成功从某个域上摘下之后，该域即不复存在，其 ID 可由驱动用于其他域。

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

如果 `endpoint` 所指的端点不存在，设备**必须**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_NOENT。

如果 `domain` 所指的域不存在，或者 `endpoint` 所指的端点并未挂在该域上，设备**可以**把请求 `status` 置为 VIRTIO_IOMMU_S_INVAL。

设备**必须**保证端点从某个域上摘下之后，无法再访问该域中的任何映射。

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

把一段虚拟上连续的地址映射到大小相同、物理上也连续的一段地址。请求成功之后，挂在该域上的所有端点都能访问 `[virt_start; virt_end]`（含两端）范围内的内存。例如端点访问 `VA` ∈ `[virt_start; virt_end]` 中的某个地址，设备（或物理 IOMMU）就按 `PA = VA - virt_start + phys_start` 进行翻译。如果访问参数与 `flags` 相符（例如访问是写，而 `flags` 为 VIRTIO_IOMMU_MAP_F_READ | VIRTIO_IOMMU_MAP_F_WRITE），IOMMU 就允许该访问落到 `PA`。

`virt_start` 与 `virt_end` 定义的范围应当落在 `input_range` 规定的界限之内。令 `phys_end = phys_start + virt_end - virt_start`，则 `phys_start` 与 phys_end 定义的范围应当落在客户机物理地址空间之内，这包括上下界，也包括主机为自用而划走的客户机物理地址。客户机物理地址边界由主机以平台相关的方式设定。

`flags` 是否可用、允许哪些组合，取决于底层 IOMMU 体系结构。VIRTIO_IOMMU_MAP_F_READ 和 VIRTIO_IOMMU_MAP_F_WRITE 一般都会实现，不过有时 READ 可以由 WRITE 隐含。“只写不读”这类组合则可能不被支持。

VIRTIO_IOMMU_MAP_F_MMIO 标志是一种内存类型，而不是保护标志。只有协商了 VIRTIO_IOMMU_F_MMIO 特性它才可用。对这段映射的访问不会被推测执行、缓冲、缓存、拆成多次访问，也不会与其他访问合并。例如在没有 VIRTIO_IOMMU_RESV_MEM_T_MSI 区域可用时，可以用它来映射消息信号中断（MSI）的门铃。端点通过直接向另一个外设（IRQ 芯片）写内存来触发中断。

只有协商了 VIRTIO_IOMMU_F_MAP_UNMAP，才有这个请求。

(drivernormative:device-types-iommu-device-device-operations-map-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：MAP 请求

驱动**应当**把未定义的 `flags` 位设为零。

驱动**不应当**在旁路域上发送 MAP 请求。

`virt_end` **必须**严格大于 `virt_start`。

当物理范围对应内存映射的设备寄存器时，驱动**应当**置起 VIRTIO_IOMMU_MAP_F_MMIO 标志。物理范围**应当**只有一种内存类型：普通内存，或者内存映射 I/O。

如果驱动打算允许挂在该域上的端点进行读访问，就**必须**置起 VIRTIO_IOMMU_MAP_F_READ 标志。

如果未协商 VIRTIO_IOMMU_F_MMIO 特性，驱动**不得**使用 VIRTIO_IOMMU_MAP_F_MMIO 标志。

(devicenormative:device-types-iommu-device-device-operations-map-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：MAP 请求

如果 `virt_start`、`phys_start` 或（`virt_end` + 1）未按页粒度对齐，设备**应当**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_RANGE。

如果请求范围内已经存在映射，设备**应当**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_INVAL。

如果设备不认识 `flags` 中的某一位，**必须**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_INVAL。

如果 `domain` 不存在，设备**应当**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_NOENT。

如果该域是旁路域，设备**应当**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_INVAL。

设备**不得**允许对未置 VIRTIO_IOMMU_MAP_F_WRITE 标志的映射范围执行写入。不过，如果底层体系结构不支持只写映射，设备**可以**允许对置了 VIRTIO_IOMMU_MAP_F_WRITE 但未置 VIRTIO_IOMMU_MAP_F_READ 的映射范围执行读取。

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

解除由 VIRTIO_IOMMU_T_MAP 建立的一段映射。这里把“一个映射”定义为由单条 MAP 请求创建的一块虚拟区域。`[virt_start; virt_end]`（含两端）覆盖到的所有映射都会被移除。

解除映射的语义见 {numref}`{number} <drivernormative:device-types-iommu-device-device-operations-unmap-request>` 和 {numref}`{number} <devicenormative:device-types-iommu-device-device-operations-unmap-request>`，下面的请求序列可以说明这些语义。假定每个示例都从空白地址空间开始。这里定义两个伪代码函数 `map(virt_start, virt_end) -> mapping` 和 `unmap(virt_start, virt_end)`。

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

如示例（4）所示，不支持只解除一个映射的一部分。

只有协商了 VIRTIO_IOMMU_F_MAP_UNMAP，才有这个请求。

(drivernormative:device-types-iommu-device-device-operations-unmap-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：UNMAP 请求

驱动**应当**把 `reserved` 字段置零。

`virt_start` 和 `virt_end` 定义的范围，**应当**覆盖一个或多个由 MAP 请求创建的连续映射。该范围**可以**溢到未映射的虚拟地址上。

范围的第一个地址**必须**是某个映射的第一个地址，或者落在任何映射之外；范围的最后一个地址**必须**是某个映射的最后一个地址，或者落在任何映射之外。

驱动**不应当**在旁路域上发送 UNMAP 请求。

(devicenormative:device-types-iommu-device-device-operations-unmap-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：UNMAP 请求

如果 UNMAP 请求的 `reserved` 字段不为零，设备**可以**把请求 `status` 置为 VIRTIO_IOMMU_S_INVAL，此时设备**可以**仍然执行 UNMAP 操作。

如果 `domain` 不存在，设备**应当**把请求 `status` 置为 VIRTIO_IOMMU_S_NOENT。

如果该域是旁路域，设备**应当**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_INVAL。

如果某条受该范围影响的映射没有被该范围完整覆盖（即该 UNMAP 请求会把这个映射切开），设备**应当**把请求 `status` 置为 VIRTIO_IOMMU_S_RANGE，且**不应当**移除任何映射。

如果该范围的一部分或全部没有落在任何现有映射上，设备**应当**移除受该范围影响的所有映射，并把请求 `status` 置为 VIRTIO_IOMMU_S_OK。

(sec:device-types-iommu-device-device-operations-probe-request)=
### PROBE 请求

如果存在 VIRTIO_IOMMU_F_PROBE 特性位，驱动要为 virtio-iommu 设备管理的每个端点发送一条 VIRTIO_IOMMU_T_PROBE 请求。这一探查在把端点挂到域上之前进行。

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
: 含义与 ATTACH、DETACH 请求中相同。

`reserved`
: 用作填充，以便将来的扩展在设备可读部分增加字段。

`properties`
: 存放该端点的一组属性，由设备填写。`properties` 字段的长度为
    `probe_size` 字节。每个属性都以 struct virtio_iommu_probe_property
    头部开始，后面可以跟一个大小为 `length` 的值。

  ```c
  struct virtio_iommu_probe_property {
    le16 {
      type      : 12;
      reserved  : 4;
    };
    le16  length;
  };
  ```

驱动为 PROBE 请求分配一个缓冲区，足够容纳 `probe_size` 字节的 `properties`。驱动写入 `endpoint`，把缓冲区加入请求队列。设备用该端点的一组属性填好 `properties` 字段。

驱动先读 `type`、再读 `length`，从而解析出第一个属性。若认识 `type`，就读取并处理该属性的其余部分。然后读取下一个属性，它位于第一个属性起始处之后（`length` + 4）字节，依此类推。驱动解析所有属性，直到遇到空属性（`type` 为 0）或 `properties` 的末尾。

可用的属性类型见第 {numref}`{number} <sec:device-types-iommu-device-device-operations-probe-properties>` 节。

(drivernormative:device-types-iommu-device-device-operations-probe-request)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：PROBE 请求

`properties` 的大小**必须**为 `probe_size` 字节。

驱动**应当**把 PROBE 请求的 `reserved` 字段置零。

若驱动不认识某个属性的 `type`，**应当**忽略该属性。

驱动**不应当**从 `type` 推断属性长度。

对于 `reserved` 字段不为零的属性，驱动**必须**忽略。

若驱动忽略了某个属性，**应当**继续解析列表。

(devicenormative:device-types-iommu-device-device-operations-probe-request)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：PROBE 请求

设备**必须**忽略 PROBE 请求的 `reserved` 字段。

如果 `endpoint` 所指的端点不存在，设备**应当**拒绝该请求，并把 `status` 置为 VIRTIO_IOMMU_S_NOENT。

如果设备未提供 VIRTIO_IOMMU_F_PROBE 特性、而驱动发来了 VIRTIO_IOMMU_T_PROBE 请求，设备**不应当**写缓冲区，并**应当**把已用长度置为零。

设备**应当**把属性的 `reserved` 字段置零。

设备**必须**把属性去掉 struct virtio_iommu_probe_property 头部之后的字节数写入 `length`。

两个属性相邻时，设备**必须**让第二个属性正好位于第一个属性起始处之后（`length` + 4）字节。

如果 `properties` 列表比 `probe_size` 小，设备**不应当**写入任何属性，而**应当**拒绝该请求并把 `status` 置为 VIRTIO_IOMMU_S_INVAL。

如果设备没有用属性填满全部 `probe_size` 字节，**应当**把 `properties` 中剩余的字节填零。

(sec:device-types-iommu-device-device-operations-probe-properties)=
### PROBE 属性

```c
#define VIRTIO_IOMMU_PROBE_T_RESV_MEM   1
```

(sec:device-types-iommu-device-device-operations-probe-properties-resvmem)=
#### 属性 RESV_MEM

RESV_MEM 属性描述一块保留的虚拟内存，设备可以用它来说明驱动不能使用、或者比较特殊的虚拟地址范围。

```c
struct virtio_iommu_probe_resv_mem {
  struct virtio_iommu_probe_property head;
  u8    subtype;
  u8    reserved[3];
  le64  start;
  le64  end;
};
```

`start` 和 `end` 两个字段描述保留虚拟地址的范围。`subtype` 可以取：

VIRTIO_IOMMU_RESV_MEM_T_RESERVED (0)
: 这些虚拟地址不能用在 MAP 请求中。该区域由设备保留，例如平台
      需要自己建立 DMA 映射时就会这样。

VIRTIO_IOMMU_RESV_MEM_T_MSI (1)
: 该区域是消息信号中断（MSI）的门铃。它与
      VIRTIO_IOMMU_RESV_MEM_T_RESERVED 类似，驱动不能映射该属性描述的
      虚拟地址。

      除此之外，它还提供 MSI 门铃的信息。如果端点没有
      VIRTIO_IOMMU_RESV_MEM_T_MSI 属性，驱动就为 MSI 控制器的门铃
      建立一个 MMIO 映射。

(drivernormative:device-types-iommu-device-device-operations-probe-properties-resvmem)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：属性 RESV_MEM

由 VIRTIO_IOMMU_RESV_MEM_T_RESERVED 或 VIRTIO_IOMMU_RESV_MEM_T_MSI 属性描述的虚拟地址，驱动**不应当**映射。

驱动**必须**忽略 `reserved`。

对于不认识的 `subtype`，驱动**应当**按 VIRTIO_IOMMU_RESV_MEM_T_RESERVED 对待。

(devicenormative:device-types-iommu-device-device-operations-probe-properties-resvmem)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：属性 RESV_MEM

设备**应当**把 `reserved` 置零。

对同一个端点，设备**不应当**给出多于一个 VIRTIO_IOMMU_RESV_MEM_T_MSI 属性。

对同一个端点，设备**不应当**给出多个彼此重叠的 RESV_MEM 属性。

对于与某个 RESV_MEM 区域重叠的 MAP 请求，设备**应当**拒绝。

设备**不应当**让端点对 RESV_MEM 区域的访问影响到该端点和驱动之外的任何组件。

(sev:device-types-iommu-device-device-operations-fault-reporting)=
### 故障报告

设备可以在 event virtqueue 上报告翻译故障和其他重要的异步事件。驱动先在这条队列中放入设备可写缓冲区。设备需要报告事件时，填好一个缓冲区并通知驱动；驱动消费该报告，再向 virtqueue 中加入新缓冲区。

如果没有可用缓冲区，设备既可以等一个缓冲区被消费，也可以丢弃该事件。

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
  : 发生了内部错误，或者无法用下列原因描述的
            错误。

  VIRTIO_IOMMU_FAULT_R_DOMAIN (1)
  : 端点试图访问 `address`，但它没有挂在
            任何域上。

  VIRTIO_IOMMU_FAULT_R_MAPPING (2)
  : 端点试图访问 `address`，而该地址在域中
            没有映射，或者保护标志不正确。

`flags`
: 关于故障上下文的信息。

`endpoint`
: 造成故障的端点。

`reserved` 和 `reserved1`
: 应当为零。

`address`
: 若置起了 VIRTIO_IOMMU_FAULT_F_ADDRESS，则为造成故障的地址。

当故障由物理 IOMMU 报告时，故障原因可能无法与原报告的完全相同。设备会尽力找到最接近的匹配。

如果设备遇到的内部错误并非由某个特定端点引起，驱动除了打印故障并停止使用设备之外，大概也做不了什么，所以把这种故障放到事件队列上报告没什么用。这种情况下建议改用 DEVICE_NEEDS_RESET 状态位。

(drivernormative:device-types-iommu-device-device-operations-fault-reporting)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：故障报告

若 `reserved` 字段不为零，驱动**必须**忽略该故障报告。

驱动**必须**忽略 `reserved1`。

驱动**必须**忽略未定义的 `flags`。

若驱动不认识 `reason`，**应当**按 VIRTIO_IOMMU_FAULT_R_UNKNOWN 处理该故障。

(devicenormative:device-types-iommu-device-device-operations-fault-reporting)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：故障报告

设备**应当**把 `reserved` 和 `reserved1` 置零。

设备**应当**把未定义的 `flags` 置零。

设备**应当**在 `endpoint` 中写入有效的端点 ID。

无论 `reason` 是什么，设备**可以**在任何故障报告中都不置 VIRTIO_IOMMU_FAULT_F_ADDRESS、也不写 `address`。

如果缓冲区太小、放不下该故障报告，设备**不应当**用多个缓冲区来描述它，而**可以**退回使用能放进缓冲区的旧版故障报告格式。

例如设备实现了本规范的较新版本，其故障报告含更多字段时，就会出现这种情况。

[^fn1]: 将来的扩展可能增加不同的工作模式。目前只支持
      VIRTIO_IOMMU_F_MAP_UNMAP。
(sec:virtio-transport-options-virtio-over-pci-bus)=
# PCI 总线上的 Virtio

Virtio 设备通常实现为 PCI 设备。

Virtio 设备可以实现为任何一种 PCI 设备：常规 PCI 设备或 PCI Express 设备。为确保设计满足最新的规范要求，请参阅 PCI-SIG 主页 <http://www.pcisig.com>，了解已批准的变更。

(devicenormative:virtio-transport-options-virtio-over-pci-bus)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：PCI 总线上的 Virtio

使用 PCI 总线传输的 Virtio 设备，**必须**向客户机暴露一个满足相应 PCI 规范要求的接口，即分别满足 {ref}`[PCI] <intro:pci>` 和 {ref}`[PCIe] <intro:pcie>`。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery)=
## PCI 设备发现

凡是 PCI 厂商 ID 为 0x1AF4、PCI 设备 ID 落在 0x1000 到 0x107F（含两端）之间的 PCI 设备，都是 virtio 设备。具体取值表示设备支持哪一类 virtio 设备：PCI 设备 ID 由 Virtio 设备 ID 加上 0x1040 得到，见第 {numref}`{number} <sec:device-types>` 章。此外，设备**可以**按设备类型使用过渡 PCI 设备 ID 区间 0x1000 到 0x103F。

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：PCI 设备发现

设备的 PCI 厂商 ID **必须**是 0x1AF4。PCI 设备 ID **必须**等于第 {numref}`{number} <sec:device-types>` 章所列的 Virtio 设备 ID 加上 0x1040，或者等于下表中与设备类型对应的过渡 PCI 设备 ID：

::::{list-table}
:header-rows: 1

* - 过渡 PCI 设备 ID
  - Virtio 设备
* - 0x1000
  - 网络设备
* - 0x1001
  - 块设备
* - 0x1002
  - 内存气球（传统）
* - 0x1003
  - 控制台
* - 0x1004
  - SCSI 主机
* - 0x1005
  - 熵源
* - 0x1009
  - 9P 传输
::::

例如，Virtio 设备 ID 为 1 的网络设备，其 PCI 设备 ID 为 0x1041，或者过渡 PCI 设备 ID 为 0x1000。

PCI 子系统厂商 ID 和 PCI 子系统设备 ID **可以**反映所在环境的 PCI 厂商 ID 和设备 ID（供驱动参考）。

非过渡设备的 PCI 设备 ID **应当**落在 0x1040 到 0x107f 之间，PCI 修订 ID **应当**为 1 或更大，PCI 子系统设备 ID **应当**为 0x40 或更大。

这是为了降低传统驱动试图驱动该设备的可能性。

(drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：PCI 设备发现

驱动**必须**匹配 PCI 厂商 ID 为 0x1AF4、PCI 设备 ID 在 0x1040 到 0x107f 之间的设备；该设备 ID 由 Virtio 设备 ID 加 0x1040 得到，见第 {numref}`{number} <sec:device-types>` 章。对于第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery>` 节所列设备类型，其驱动**必须**匹配 PCI 厂商 ID 为 0x1AF4、过渡 PCI 设备 ID 为第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery>` 节所列值的设备。

驱动**必须**匹配任意 PCI 修订 ID；**可以**匹配任意 PCI 子系统厂商 ID 和任意 PCI 子系统设备 ID。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery-legacy-interfaces-a-note-on-pci-device-discovery)=
### 传统接口：关于 PCI 设备发现的说明

过渡设备的 PCI 修订 ID **必须**为 0。过渡设备的 PCI 子系统设备 ID **必须**与 Virtio 设备 ID 一致，见第 {numref}`{number} <sec:device-types>` 章。过渡设备的过渡 PCI 设备 ID **必须**落在 0x1000 到 0x103f 之间。

这是为了与传统驱动相匹配。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout)=
## PCI 设备布局

设备的配置通过 I/O 区域和/或内存区域完成（经由 PCI 配置空间访问的方式见 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-pci-configuration-access-capability>`），具体由“Virtio 结构 PCI 能力”规定。

设备配置区域中含有不同宽度的字段。所有 64 位、32 位和 16 位字段都是小端序。64 位字段应视为两个 32 位字段，低 32 位在前，高 32 位在后。

(drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：PCI 设备布局

访问设备配置时，驱动**必须**对 8 位宽字段用 8 位访问，对 16 位宽字段用 16 位宽且对齐的访问，对 32 位和 64 位宽字段用 32 位宽且对齐的访问。对于 64 位字段，驱动**可以**分别独立访问其高、低 32 位部分。

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：PCI 设备布局

对于 64 位的设备配置字段，设备**必须**允许驱动分别独立访问其高、低 32 位部分。

(sec:virtio-transport-options-virtio-over-pci-bus-virtio-structure-pci-capabilities)=
## Virtio 结构 PCI 能力

virtio 设备的配置布局由若干结构组成：

- 通用配置

- 通知

- ISR 状态

- 设备特定配置（可选）

- PCI 配置访问

每个结构既可以由属于该 PCI 功能（function）的基址寄存器（BAR）映射，也可以通过 PCI 配置空间中特殊的 VIRTIO_PCI_CAP_PCI_CFG 字段访问。

每个结构的位置由一个厂商专属 PCI 能力指明，该能力挂在设备 PCI 配置空间的能力链表上。这种 virtio 结构能力采用小端格式；除非另有说明，所有字段对驱动都是只读的：

```c
struct virtio_pci_cap {
        u8 cap_vndr;    /* Generic PCI field: PCI_CAP_ID_VNDR */
        u8 cap_next;    /* Generic PCI field: next ptr. */
        u8 cap_len;     /* Generic PCI field: capability length */
        u8 cfg_type;    /* Identifies the structure. */
        u8 bar;         /* Where to find it. */
        u8 id;          /* Multiple capabilities of the same type */
        u8 padding[2];  /* Pad to full dword. */
        le32 offset;    /* Offset within bar. */
        le32 length;    /* Length of the structure, in bytes. */
};
```

根据 `cfg_type` 的不同，该结构后面可以跟有额外数据，见下文。

各字段的含义如下：

`cap_vndr`
: 0x09；标识厂商专属能力。

`cap_next`
: 指向 PCI 配置空间能力链表中下一个能力。

`cap_len`
: 该能力结构的长度，包含整个 `struct virtio_pci_cap` 以及额外数据（如果有）。该长度**可以**包含填充，或驱动不使用的字段。

`cfg_type`
: 标识结构类型，取值见下表：

  ```c
  /* Common configuration */
  #define VIRTIO_PCI_CAP_COMMON_CFG        1
  /* Notifications */
  #define VIRTIO_PCI_CAP_NOTIFY_CFG        2
  /* ISR Status */
  #define VIRTIO_PCI_CAP_ISR_CFG           3
  /* Device specific configuration */
  #define VIRTIO_PCI_CAP_DEVICE_CFG        4
  /* PCI configuration access */
  #define VIRTIO_PCI_CAP_PCI_CFG           5
  /* Shared memory region */
  #define VIRTIO_PCI_CAP_SHARED_MEMORY_CFG 8
  /* Vendor-specific data */
  #define VIRTIO_PCI_CAP_VENDOR_CFG        9
  ```

  其他取值保留供将来使用。

  下文分别详细说明各个结构。

  对于任一类型，设备**可以**提供多个该类型的结构，从而向驱动暴露多套接口。能力在能力链表中的先后顺序表示设备建议的优先顺序。设备可以规定用 `id` 字段覆盖这种排序机制。

  ::::{note}
  例如，在某些虚拟机监控器（hypervisor）上，使用 I/O 访问发送通知比使用内存访问更快。此时设备会提供两个 `cfg_type` 为 VIRTIO_PCI_CAP_NOTIFY_CFG 的能力：第一个指向 I/O BAR，第二个指向内存 BAR。这种情况下，驱动在 I/O 资源可用时使用 I/O BAR，在 I/O 资源不可用时回退到内存 BAR。
  ::::

`bar`
: 取值 0x0 到 0x5 指定一个属于该功能的基址寄存器（BAR），这些 BAR 位于 PCI 配置空间中从 10h 开始的位置，用于把结构映射到内存空间或 I/O 空间。BAR 可以是 32 位或 64 位，可以映射内存空间，也可以映射 I/O 空间。

  其他取值保留供将来使用。

`id`
: 某些设备类型用它来唯一标识同一类型的多个能力。如果设备类型没有规定该字段的含义，其内容未定义。

`offset`
: 表示结构相对于该 BAR 所关联基址的起始位置。`offset` 的对齐要求在下文各结构对应的小节中说明。

`length`
: 表示结构的长度。

  `length` **可以**包含填充、驱动不使用的字段，或将来扩展的部分。

  ::::{note}
  例如，将来的设备可能呈现大小达数 MB 的大型结构。由于当前的设备使用的结构都不超过 4 KB，驱动**可以**把映射的结构大小限制为例如 4 KB（即忽略结构中前 4 KB 之后的部分），从而在不损失功能、不浪费资源的前提下向前兼容这类设备。
  ::::

对于需要超过 4 GiB 的偏移或长度的能力，还定义了该类型的一个变体 `struct virtio_pci_cap64`：

```c
struct virtio_pci_cap64 {
        struct virtio_pci_cap cap;
        le32 offset_hi;
        le32 length_hi;
};
```

由于 `cap.length` 和 `cap.offset` 字段只有 32 位，新增的 `offset_hi` 和 `length_hi` 字段提供 `cap.bar` 所指定 BAR 内 64 位偏移和长度的高 32 位。

(drivernormative:virtio-transport-options-virtio-over-pci-bus-virtio-structure-pci-capabilities)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：Virtio 结构 PCI 能力

对于 `cfg_type` 取保留值的厂商专属能力结构，驱动**必须**忽略。

对每种 virtio 结构类型，驱动**应当**使用它能支持的第一个实例。

驱动**必须**接受大于此处规定大小的 `cap_len` 值。

对于 `bar` 取保留值的厂商专属能力结构，驱动**必须**忽略。

驱动**应当**只映射配置结构中足以支持设备运行的那一部分。即使 `length` 的值远大于预期，驱动也**必须**能处理这种情况。不过，驱动**可以**检查 `length` 是否足以支持设备运行。

驱动**不得**写入能力结构中的任何字段，唯一的例外是 `cap_type` 为 VIRTIO_PCI_CAP_PCI_CFG 的能力结构中的可写字段（详见第 {numref}`{number} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-pci-configuration-access-capability>` 节）。[^tn-pci-cap-type]

(devicenormative:virtio-transport-options-virtio-over-pci-bus-virtio-structure-pci-capabilities)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：Virtio 结构 PCI 能力

设备在计算 `cap_len` 时**必须**计入所有额外数据的长度。若有额外数据，计算范围从 `cap_vndr` 字段的起始处一直到额外数据字段的末尾。设备**可以**在此范围之外向任何结构追加额外数据或填充。

如果设备提供多个同类型结构，设备**应当**按从最优（在前）到最差（在后）的顺序排列。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout)=
### 通用配置结构布局

通用配置结构位于 VIRTIO_PCI_CAP_COMMON_CFG 能力中的 `bar` 和 `offset` 处，布局如下。

```c
struct virtio_pci_common_cfg {
        /* About the whole device. */
        le32 device_feature_select;     /* read-write */
        le32 device_feature;            /* read-only for driver */
        le32 driver_feature_select;     /* read-write */
        le32 driver_feature;            /* read-write */
        le16 config_msix_vector;        /* read-write */
        le16 num_queues;                /* read-only for driver */
        u8 device_status;               /* read-write */
        u8 config_generation;           /* read-only for driver */

        /* About a specific virtqueue. */
        le16 queue_select;              /* read-write */
        le16 queue_size;                /* read-write */
        le16 queue_msix_vector;         /* read-write */
        le16 queue_enable;              /* read-write */
        le16 queue_notify_off;          /* read-only for driver */
        le64 queue_desc;                /* read-write */
        le64 queue_driver;              /* read-write */
        le64 queue_device;              /* read-write */
        le16 queue_notif_config_data;   /* read-only for driver */
        le16 queue_reset;               /* read-write */

        /* About the administration virtqueue. */
        le16 admin_queue_index;         /* read-only for driver */
        le16 admin_queue_num;         /* read-only for driver */
};
```

`device_feature_select`
: 驱动用它选择 `device_feature` 显示哪些特性位。值为 0x0 时选择特性位 0 到 31，0x1 选择特性位 32 到 63，依此类推。

`device_feature`
: 设备用它报告自己向驱动提供了哪些特性位：驱动通过写 `device_feature_select` 来选择呈现哪些特性位。

`driver_feature_select`
: 驱动用它选择 `driver_feature` 显示哪些特性位。值为 0x0 时选择特性位 0 到 31，0x1 选择特性位 32 到 63，依此类推。

`driver_feature`
: 驱动写入该字段，以接受设备提供的特性位。驱动特性位由 `driver_feature_select` 选择。

`config_msix_vector`
: 由驱动设置为配置变更通知所用的 MSI-X 向量。

`num_queues`
: 设备在此指定所支持的 virtqueue 的最大数量。若支持管理 virtqueue，该数量不包括管理 virtqueue。

`device_status`
: 驱动在此写入设备状态（见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-status-field>`）。向该字段写入 0 会复位设备。

`config_generation`
: 配置原子性值。每当配置发生明显变化时，设备都会改变该值。

`queue_select`
: 队列选择。驱动用它选择后续字段所指的 virtqueue。

`queue_size`
: 队列大小。复位时表示设备支持的最大队列大小。驱动可以修改该值以减少内存需求。值为 0 表示该队列不可用。

`queue_msix_vector`
: 由驱动设置为 virtqueue 通知所用的 MSI-X 向量。

`queue_enable`
: 驱动用它选择性地阻止设备执行来自该 virtqueue 的请求。1 表示启用，0 表示禁用。

`queue_notify_off`
: 驱动读取该字段，以计算该 virtqueue 相对于通知结构起始处的偏移。

  ::::{note}
  该值不是以字节为单位的偏移。参见下文 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-notification-capability>`。
  ::::

`queue_desc`
: 驱动在此写入描述符区域的物理地址。见第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues>` 节。

`queue_driver`
: 驱动在此写入驱动区域的物理地址。见第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues>` 节。

`queue_device`
: 驱动在此写入设备区域的物理地址。见第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues>` 节。

`queue_notif_config_data`
: 只有协商了 VIRTIO_F_NOTIF_CONFIG_DATA，该字段才存在。驱动向设备发送可用缓冲区通知时将使用该值。见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-available-buffer-notifications>` 节。

  ::::{note}
  该字段使设备可以灵活决定在可用缓冲区通知中如何指代 virtqueue。在最简单的情况下，设备可以把 `queue_notif_config_data` 设为 virtqueue 索引。有些设备可能更适合提供其他值，例如内部 virtqueue 标识符，或与 virtqueue 索引相关的内部偏移。
  ::::

  ::::{note}
  该字段以前称为 `queue_notify_data`。
  ::::

`queue_reset`
: 驱动用它选择性地复位队列。只有协商了 VIRTIO_F_RING_RESET，该字段才存在（见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`）。

`admin_queue_index`
: 设备用它报告第一个管理 virtqueue 的索引。只有协商了 VIRTIO_F_ADMIN_VQ，该字段才有效。

`admin_queue_num`
: 设备用它报告所支持的管理 virtqueue 的数量。索引在 `admin_queue_index` 到 (`admin_queue_index` + `admin_queue_num` - 1)（含两端）之间的 virtqueue 用作管理 virtqueue。值为 0 表示不支持管理 virtqueue。只有协商了 VIRTIO_F_ADMIN_VQ，该字段才有效。[^tn-admin-queue-count]

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：通用配置结构布局

`offset` **必须**按 4 字节对齐。

设备**必须**至少提供一个通用配置能力。

对于驱动写入的任意 `device_feature_select` 值，设备都**必须**在 `device_feature` 中从第 `device_feature_select` × 32 位起呈现自己提供的特性位。

::::{note}
这意味着对于 0 和 1 以外的任何 `device_feature_select`，设备都将呈现 0，因为此处定义的特性位都不超过 63。[^tn-pci-feature-select]
::::

对于驱动写入的任意 `driver_feature_select` 值，设备都**必须**在 `driver_feature` 中从第 `driver_feature_select` × 32 位起呈现驱动写入的所有合法特性位。合法特性位是指属于对应 `device_feature` 位子集的那些位。设备**可以**呈现驱动写入的非法位。

::::{note}
这意味着设备可以忽略对自己从未提供的特性位的写入，读取时直接呈现 0；也可以直接镜像驱动写入的内容（但在驱动设置 FEATURES_OK 时，设备仍须检查这些位）。
::::

::::{note}
按照 {numref}`{number} <drivernormative:general-initialization-and-device-operation-device-initialization>` 的规定，驱动本来就不应写入非法位，此处只是试图处理这种情况。
::::

驱动读取某个设备特定配置值后，若该值自上次读取设备特定配置的任何部分以来发生过变化，设备**必须**呈现已改变的 `config_generation`。

::::{note}
由于 `config_generation` 是 8 位值，每次配置变更时简单地将其加一，可能因回绕而违反这一要求。更好的做法是在配置变化时设置一个内部标志；驱动读取设备特定配置时，若该标志已设置，就将 `config_generation` 加一并清除该标志。
::::

向 `device_status` 写入 0 时，设备**必须**复位，并在复位完成后在 `device_status` 中呈现 0。

复位时，设备**必须**在 `queue_enable` 中呈现 0。

若已协商 VIRTIO_F_RING_RESET，复位时设备**必须**在 `queue_reset` 中呈现 0。

若已协商 VIRTIO_F_RING_RESET，在 virtqueue 通过 `queue_enable` 启用之后，设备**必须**在 `queue_reset` 中呈现 0。

向 `queue_reset` 写入 1 时，设备**必须**复位该队列。只要队列复位仍在进行，设备就**必须**持续在 `queue_reset` 中呈现 1。队列复位完成后，设备**必须**在 `queue_reset` 和 `queue_enable` 中都呈现 0（见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`）。

当前 `queue_select` 对应的 virtqueue 不可用时，设备**必须**在 `queue_size` 中呈现 0。

若未协商 VIRTIO_F_RING_PACKED，设备在 `queue_size` 中呈现的值**必须**是 0 或 2 的幂。

若已协商 VIRTIO_F_ADMIN_VQ，`admin_queue_index` **必须**大于或等于 `num_queues`，且 `admin_queue_num` **必须**小于或等于 0x10000 - `admin_queue_index`。这样，所有有效的管理 virtqueue 的索引都能用 16 位表示，且排在所有其他 virtqueue 的索引之后。

(drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：通用配置结构布局

驱动**不得**写 `device_feature`、`num_queues`、`config_generation`、`queue_notify_off` 或 `queue_notif_config_data`。

若已协商 VIRTIO_F_RING_PACKED，驱动**不得**向 `queue_size` 写入 0。若未协商 VIRTIO_F_RING_PACKED，驱动**不得**向 `queue_size` 写入非 2 的幂的值。

在用 `queue_enable` 启用 virtqueue 之前，驱动**必须**先把其他 virtqueue 字段配置好。

向 `device_status` 写入 0 之后，驱动**必须**等到读取 `device_status` 返回 0，才能重新初始化设备。

驱动**不得**向 `queue_enable` 写入 0。

若已协商 VIRTIO_F_RING_RESET，驱动向 `queue_reset` 写入 1 以复位队列后，在从 `queue_reset` 读回 0 之前，驱动**不得**认为队列复位已完成。在确认其他 virtqueue 字段都已正确设置之后，驱动**可以**向 `queue_enable` 写入 1 来重新启用该队列。驱动**可以**把驱动可写的队列配置值设为与队列复位前所用值不同的值（见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`）。

若已协商 VIRTIO_F_ADMIN_VQ，且驱动要配置管理 virtqueue，驱动**必须**使用 `admin_queue_index` 到 `admin_queue_index` + `admin_queue_num` - 1（含两端）范围内的索引。驱动配置的管理 virtqueue 数量**可以**少于设备支持的数量。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-notification-capability)=
### 通知结构布局

通知位置由 VIRTIO_PCI_CAP_NOTIFY_CFG 能力给出。该能力后面紧接着一个附加字段，如下：

```c
struct virtio_pci_notify_cap {
        struct virtio_pci_cap cap;
        le32 notify_off_multiplier; /* Multiplier for queue_notify_off. */
};
```

把 `notify_off_multiplier` 与 `queue_notify_off` 结合起来，就能算出某个 virtqueue 在 BAR 内的队列通知地址：

```c
        cap.offset + queue_notify_off * notify_off_multiplier
```

其中 `cap.offset` 和 `notify_off_multiplier` 取自上面的通知能力结构，`queue_notify_off` 取自通用配置结构。

::::{note}
例如 `notifier_off_multiplier` 为 0 时，设备对所有队列使用同一个队列通知地址。[^tn-pci-multiplier-name]
::::

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-notification-capability)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：通知能力

设备**必须**至少提供一个通知能力。

对于不提供 VIRTIO_F_NOTIFICATION_DATA 的设备：

`cap.offset` **必须**按 2 字节对齐。

设备给出的 `notify_off_multiplier` **必须**是 2 的偶数次幂，或者为 0。[^tn-pci-even-power]

设备给出的 `cap.length` **必须**至少为 2，并且**必须**足够大，能在所有可能的配置下容纳所有受支持队列的队列通知偏移。

对所有队列，设备给出的 `cap.length` **必须**满足：

```c
cap.length >= queue_notify_off * notify_off_multiplier + 2
```

对于提供 VIRTIO_F_NOTIFICATION_DATA 的设备：

设备给出的 `notify_off_multiplier` **必须**是 2 的幂且为 4 的倍数，或者为 0。

`cap.offset` **必须**按 4 字节对齐。

设备给出的 `cap.length` **必须**至少为 4，并且**必须**足够大，能在所有可能的配置下容纳所有受支持队列的队列通知偏移。

对所有队列，设备给出的 `cap.length` **必须**满足：

```c
cap.length >= queue_notify_off * notify_off_multiplier + 4
```

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-isr-status-capability)=
### ISR 状态能力

VIRTIO_PCI_CAP_ISR_CFG 能力至少指向一个字节，其中存放 8 位的 ISR 状态字段，用于处理 INT\#x 中断。

`ISR status` 的 `offset` 没有对齐要求。

ISR 中的位让驱动可以区分设备特定配置变更中断和普通的 virtqueue 中断：

::::{list-table}
:header-rows: 1

* - 位
  - 0
  - 1
  - 2 到 31[^tn-isr-reserved]
* - 用途
  - 队列中断
  - 设备配置中断
  - 保留
::::

为了省去一次额外的访问，只要读取该寄存器，就会将其复位为 0，并使设备撤销中断。

这样，驱动读取 ISR 状态即可使设备撤销中断。

其具体用法见第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-used-buffer-notifications>` 节和第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-notification-of-device-configuration-changes>` 节。

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-isr-status-capability)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：ISR 状态能力

设备**必须**至少提供一个 VIRTIO_PCI_CAP_ISR_CFG 能力。

在向驱动发送设备配置变更通知之前，设备**必须**在 `ISR status` 中设置设备配置中断位。

若 MSI-X 能力被禁用，设备在向驱动发送 virtqueue 通知之前，**必须**在 `ISR status` 中设置队列中断位。

若 MSI-X 能力被禁用，设备**必须**把设备 PCI 配置头中 PCI 状态寄存器的中断状态位，设为设备 `ISR status` 中所有位的逻辑或。之后，除非中断被屏蔽，设备按照标准 PCI 规则 {ref}`[PCI] <intro:pci>` 断言/撤销 INT\#x 中断。

驱动读取时，设备**必须**把 `ISR status` 复位为 0。

(drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-isr-status-capability)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：ISR 状态能力

若 MSI-X 能力已启用，驱动在检测到队列中断时**不应当**访问 `ISR status`。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-device-specific-configuration)=
### 设备特定配置

凡是有设备特定配置的设备类型，设备**必须**至少提供一个 VIRTIO_PCI_CAP_DEVICE_CFG 能力。

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-device-specific-configuration)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备特定配置

设备特定配置的 `offset` **必须**按 4 字节对齐。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-shared-memory-capability)=
### 共享内存能力

在 PCI 传输上，共享内存区域 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-shared-memory-regions>` 以一系列 VIRTIO_PCI_CAP_SHARED_MEMORY_CFG 能力的形式枚举，一个区域对应一个能力。

该能力由 `struct virtio_pci_cap64` 定义，并借助 `cap.id` 让一个设备可以有多个共享内存区域。`cap.id` 中的标识符不表示优先顺序，只用于唯一标识一个区域。

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-shared-memory-capability)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：共享内存能力

由 `cap.offset`、`offset_hi` 以及 `cap.length`、`length_hi` 组合定义的区域，**必须**包含在 `cap.bar` 指定的 BAR 之内。

对同一个设备实例，`cap.id` **必须**唯一。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-vendor-data-capability)=
### 厂商数据能力

可选的厂商数据能力使设备能够向驱动提供厂商专属数据，用于调试和/或上报，既不会相互冲突，也不会与标准功能冲突。

该能力是对 {ref}`[PCI] <intro:pci>` 规定的标准子系统 ID、子系统厂商 ID 字段（位于 PCI 配置空间头部偏移 0x2C 和 0x2E）的补充，而不是替代。[^tn-subsystem-offsets]

在 PCI 传输上，厂商数据能力以 VIRTIO_PCI_CAP_VENDOR_CFG 能力的形式枚举。

该能力的结构如下：

```c
struct virtio_pci_vndr_data {
        u8 cap_vndr;    /* Generic PCI field: PCI_CAP_ID_VNDR */
        u8 cap_next;    /* Generic PCI field: next ptr. */
        u8 cap_len;     /* Generic PCI field: capability length */
        u8 cfg_type;    /* Identifies the structure. */
        u16 vendor_id;  /* Identifies the vendor-specific format. */
	/* For Vendor Definition */
	/* Pads structure to a multiple of 4 bytes */
	/* Reads must not have side effects */
};
```

其中 `vendor_id` 是 PCI-SIG 分配的厂商 ID，定义见 {ref}`[PCI] <intro:pci>`。

注意，该能力的大小必须是 4 的倍数。

为了使通用驱动能够安全地访问该能力，对该能力的读取**不得**产生任何副作用。

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-vendor-data-capability)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：厂商数据能力

设备呈现的 `vendor_id` 可以既不等于 PCI 厂商 ID，也不等于 PCI 子系统厂商 ID。

设备可以呈现多个厂商数据能力，其 `vendor_id` 值可以相同，也可以不同。

`vendor_id` **不得**等于 0x1AF4。

厂商数据能力的长度**必须**是 4 字节的倍数。

驱动读取厂商数据能力时**不得**产生任何副作用。

(drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-vendor-data-capability)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：厂商数据能力

除调试和上报之外，驱动**不应当**使用厂商数据能力。

在解读厂商数据能力或向其写入之前，驱动**必须**先校验 `vendor_id`。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-pci-configuration-access-capability)=
### PCI 配置访问能力

VIRTIO_PCI_CAP_PCI_CFG 能力提供了另一种（很可能并非最优的）方式，用于访问通用配置、通知、ISR 和设备特定配置区域。

该能力后面紧接着一个附加字段，如下：

```c
struct virtio_pci_cfg_cap {
        struct virtio_pci_cap cap;
        u8 pci_cfg_data[4]; /* Data for BAR access. */
};
```

`cap.bar`、`cap.length`、`cap.offset` 和 `pci_cfg_data` 这几个字段对驱动是可读写的（RW）。

要访问设备的某个区域，驱动按如下方式写入该能力结构（即写入 PCI 配置空间）：

- 驱动通过写入 `cap.bar` 设置要访问的 BAR。

- 驱动通过向 `cap.length` 写入 1、2 或 4 设置访问的大小。

- 驱动通过写入 `cap.offset` 设置 BAR 内的偏移。

此时，`pci_cfg_data` 将提供一个大小为 `cap.length` 的窗口，指向给定 `cap.bar` 中偏移 `cap.offset` 处。

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-pci-configuration-access-capability)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：PCI 配置访问能力

设备**必须**至少提供一个 VIRTIO_PCI_CAP_PCI_CFG 能力。

一旦检测到驱动对 `pci_cfg_data` 的写访问，设备**必须**使用 `pci_cfg_data` 的前 `cap.length` 个字节，在 `cap.bar` 所选 BAR 的偏移 `cap.offset` 处执行一次写访问。

一旦检测到驱动对 `pci_cfg_data` 的读访问，设备**必须**在 `cap.bar` 所选 BAR 的偏移 `cap.offset` 处执行一次长度为 `cap.length` 的读访问，并把前 `cap.length` 个字节存入 `pci_cfg_data`。

(drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-pci-configuration-access-capability)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：PCI 配置访问能力

驱动**不得**写入不是 `cap.length` 整数倍的 `cap.offset`（即所有访问都**必须**对齐）。

除非 `cap.bar`、`cap.length` 和 `cap.offset` 所指的 `cap.length` 个字节位于另一个类型不为 `VIRTIO_PCI_CAP_PCI_CFG` 的 Virtio 结构 PCI 能力所指定的 BAR 范围之内，否则驱动**不得**读写 `pci_cfg_data`。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-legacy-interfaces-a-note-on-pci-device-layout)=
### 传统接口：关于 PCI 设备布局的说明

过渡设备**必须**把一部分配置寄存器放在 PCI 设备第一个 I/O 区域 BAR0 中的传统配置结构里，详见下文。使用传统接口时，过渡驱动**必须**使用 PCI 设备第一个 I/O 区域 BAR0 中的传统配置结构，详见下文。

使用传统接口时，驱动**可以**以任意宽度访问设备特定配置区域，而过渡设备**必须**给驱动呈现与“自然”访问方式相同的结果（即对 32 位字段使用 32 位访问，依此类推）。

注意，之所以能做到这一点，是因为 virtio 通用配置结构虽然是 PCI（即小端）字节序，但使用传统接口时，设备特定配置区域按客户机本机字节序编码（在存在这种区别的平台上）。

通过传统接口使用时，virtio 通用配置结构如下：

::::{list-table}
:header-rows: 1

* - 位
  - 32
  - 32
  - 32
  - 16
  - 16
  - 16
  - 8
  - 8
* - 读 / 写
  - R
  - R+W
  - R+W
  - R
  - R+W
  - R+W
  - R+W
  - R
* - 用途
  - 设备特性位 0:31
  - 驱动特性位 0:31
  - 队列地址
  - `queue_size`
  - `queue_select`
  - 队列通知
  - 设备状态
  - ISR 状态
::::

如果设备启用了 MSI-X，头部后面紧接着还有两个字段：

::::{list-table}
:header-rows: 1

* - 位
  - 16
  - 16
* - 读/写
  - R+W
  - R+W
* - 用途（MSI-X）
  - `config_msix_vector`
  - `queue_msix_vector`
::::

注意：启用 MSI-X 能力时，设备特定配置从 virtio 通用配置结构的字节偏移 24 处开始；未启用 MSI-X 能力时，设备特定配置从 virtio 头部的字节偏移 20 处开始。也就是说，一旦在设备上启用 MSI-X，其他字段的位置就会移动；如果再次关闭 MSI-X，它们又会移回原处！

设备特定配置空间（如果有）紧接在这些通用头部之后：

::::{list-table}
:header-rows: 1

* - 位
  - 设备特定
  - ...
* - 读 / 写
  - 设备特定
  -
* - 用途
  - 设备特定
  -
::::

通过传统接口访问设备特定配置空间时，过渡驱动**必须**在紧接通用头部之后的偏移处访问设备特定配置空间。

使用传统接口时，过渡设备**必须**把设备特定配置空间（如果有）放在紧接通用头部之后的偏移处。

注意，通过传统接口只能访问特性位 0 到 31。通过传统接口使用时，过渡设备**必须**假定特性位 32 到 63 未得到驱动确认。

由于传统设备没有 `config_generation` 字段，变通办法参见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-device-configuration-space-legacy-interface-device-configuration-space>`。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-non-transitional-device-with-legacy-driver-a-note-on-pci-device-layout)=
### 非过渡设备与传统驱动：关于 PCI 设备布局的说明

所有已知的传统驱动都会检查 PCI 修订 ID，或者检查设备 ID 和厂商 ID，因此不会试图驱动非过渡设备。

有缺陷的传统驱动可能会错误地试图驱动非过渡设备。如果需要支持这类驱动（而不是修复该缺陷），建议采用以下方式检测并处理它们。

::::{note}
目前尚未发现生产环境中使用这类有缺陷的驱动。
::::

(drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-non-transitional-device-with-legacy-driver)=
(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-non-transitional-device-with-legacy-driver)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：非过渡设备与传统驱动

若已知某个平台上曾有传统驱动支持某种传统设备，且该设备与非过渡设备的 PCI 修订 ID、设备 ID 和厂商 ID 均相同，则非过渡设备**应当**采取以下步骤，以便该驱动在尝试驱动非过渡设备失败时能妥善退出：

1. 在 BAR0 中提供一个 I/O BAR，并且

2. 对 BAR0 偏移 18（对应传统布局中的设备状态寄存器）处的单字节零写入作出响应：在所有 BAR 上呈现零，并忽略写入。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation)=
## PCI 特定的初始化与设备操作

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization)=
### 设备初始化

本节说明设备初始化过程中执行的 PCI 特定步骤。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-virtio-device-configuration-layout-detection)=
#### Virtio 设备配置布局探测

作为设备初始化的前提，驱动扫描 PCI 能力链表，按照 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-virtio-structure-pci-capabilities>` 所述，利用 Virtio 结构 PCI 能力探测 virtio 配置布局。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-virtio-device-configuration-layout-detection-legacy-interface-a-note-on-device-layout-detection)=
##### 传统接口：关于设备布局探测的说明

传统驱动跳过设备布局探测这一步，无条件地假定传统设备配置空间位于 I/O 空间的 BAR0 中。

传统设备的能力链表中没有 Virtio PCI 能力。

因此：

过渡设备**必须**在 BAR0 的 I/O 空间中暴露传统接口。

过渡驱动**必须**在能力链表中查找 Virtio PCI 能力。如果找不到，驱动**必须**假定这是传统设备，并通过传统接口使用它。

非过渡驱动**必须**在能力链表中查找 Virtio PCI 能力。如果找不到，驱动**必须**假定这是传统设备，并妥善终止初始化。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-msi-x-vector-configuration)=
#### MSI-X 向量配置

当设备存在 MSI-X 能力并（通过标准 PCI 配置空间）启用时，`config_msix_vector` 和 `queue_msix_vector` 用于把配置变更中断和队列中断映射到 MSI-X 向量。此时不使用 ISR 状态。

向 `config_msix_vector`/`queue_msix_vector` 写入合法的 MSI-X 表项编号（0 到 0x7FF），会把由配置变更事件/所选队列事件触发的中断分别映射到对应的 MSI-X 向量。要禁用某一事件类型的中断，驱动写入特殊值 NO_VECTOR 来解除该事件的映射：

```c
/* Vector value used to disable MSI for queue */
#define VIRTIO_MSI_NO_VECTOR            0xffff
```

注意，把事件映射到向量可能需要设备分配内部资源，因此可能失败。

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-msi-x-vector-configuration)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：MSI-X 向量配置

具有 MSI-X 能力的设备**应当**支持至少 2 个、至多 0x800 个 MSI-X 向量。设备**必须**按照 {ref}`[PCI] <intro:pci>` 的规定，在 MSI-X 能力的 `Table Size` 中报告所支持的向量数。设备**应当**把报告的 MSI-X Table Size 字段限制为可能有益于系统性能的值。

::::{note}
例如，预计不会以高频率发送中断的设备，可以只指定 2 个 MSI-X 向量。
::::

设备**必须**支持把任意事件类型映射到 0 到 MSI-X `Table Size` 之间的任意合法向量。设备**必须**支持解除任意事件类型的映射。

读 `config_msix_vector`/`queue_msix_vector` 时，设备**必须**返回该事件所映射的向量（未映射则为 NO_VECTOR）。复位时，设备**必须**使所有队列事件和配置变更事件都处于未映射状态。

除非设备确实不可能满足映射请求，否则设备**不应当**导致事件到向量的映射失败。设备**必须**通过在读取相应的 `config_msix_vector`/`queue_msix_vector` 字段时返回 NO_VECTOR 值来报告映射失败。

(drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-msi-x-vector-configuration)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：MSI-X 向量配置

驱动**必须**支持 MSI-X Table Size 为 0 到 0x7FF 的任意设备。对于只支持一个 MSI-X 向量（MSI-X Table Size = 0）的设备，驱动**可以**退回使用 INT\#x 中断。

驱动**可以**把 Table Size 理解为设备给出的、关于建议使用多少个 MSI-X 向量的提示。

驱动**不得**试图把事件映射到设备 MSI-X 表所支持范围之外的向量，范围以 MSI-X 能力中的 `Table Size` 为准。

把事件映射到向量之后，驱动**必须**读取向量字段的值来确认映射成功：成功时返回之前写入的值，失败时返回 NO_VECTOR。如果发现映射失败，驱动**可以**用更少的向量重试、禁用 MSI-X，或者报告设备故障。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-virtqueue-configuration)=
#### virtqueue 配置

由于设备可以有零个或多个用于批量数据传输的 virtqueue[^fn1]，驱动需要在设备特定配置过程中配置这些 virtqueue。

对于设备的每个 virtqueue，驱动通常按如下步骤操作：

1. 把 virtqueue 索引写入 `queue_select`。

2. 从 `queue_size` 读取 virtqueue 大小，该值决定 virtqueue 有多大（见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues>`）。如果该字段为 0，则该 virtqueue 不存在。

3. 可选：选择一个更小的 virtqueue 大小，并将其写入 `queue_size`。

4. 在连续的物理内存中为该 virtqueue 分配描述符表、可用环和已用环，并将其清零。

5. 可选：如果设备存在 MSI-X 能力且已启用，选择一个向量，用于请求由 virtqueue 事件触发的中断。把该向量对应的 MSI-X 表项编号写入 `queue_msix_vector`。读取 `queue_msix_vector`：成功时返回之前写入的值，失败时返回 NO_VECTOR 值。[^tn-pci-queue-setup]

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-virtqueue-configuration-legacy-interface-a-note-on-virtqueue-configuration)=
##### 传统接口：关于 virtqueue 配置的说明

使用传统接口时，队列布局遵循 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout>`，对齐值为 4096。驱动把物理地址除以 4096 后写入队列地址字段[^fn2]。当时没有协商队列大小的机制。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-available-buffer-notifications)=
### 可用缓冲区通知

未协商 VIRTIO_F_NOTIFICATION_DATA 时，驱动仅向该 virtqueue 的队列通知地址写入 16 位通知值，以此向设备发送可用缓冲区通知。通知值取决于是否协商了 VIRTIO_F_NOTIF_CONFIG_DATA。

如果协商了 VIRTIO_F_NOTIFICATION_DATA，驱动把下面这个 32 位值写入队列通知地址，向设备发送可用缓冲区通知：

```{literalinclude} ../code/notifications-data-le.c
:language: c
```

- 未协商 VIRTIO_F_NOTIF_CONFIG_DATA 时，`vq_index` 取 virtqueue 索引。

- 协商了 VIRTIO_F_NOTIFICATION_DATA 时，`vq_notif_config_data` 取 `queue_notif_config_data`。[^tn-pci-notif-features]

各字段的含义见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`。

队列通知地址的计算方法见 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-notification-capability>`。

(drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-available-buffer-notifications)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：可用缓冲区通知

未协商 VIRTIO_F_NOTIFICATION_DATA 时，驱动发出的通知**必须**是 16 位通知。

协商了 VIRTIO_F_NOTIFICATION_DATA 时，驱动发出的通知**必须**是 32 位通知。

未协商 VIRTIO_F_NOTIF_CONFIG_DATA 时：

- 若未协商 VIRTIO_F_NOTIFICATION_DATA，驱动**必须**把通知值设为 virtqueue 索引。

- 若协商了 VIRTIO_F_NOTIFICATION_DATA，驱动**必须**把 `vq_index` 设为 virtqueue 索引。

协商了 VIRTIO_F_NOTIF_CONFIG_DATA 时：

- 若未协商 VIRTIO_F_NOTIFICATION_DATA，驱动**必须**把通知值设为 `queue_notif_config_data`。

- 若协商了 VIRTIO_F_NOTIFICATION_DATA，驱动**必须**把 `vq_notify_config_data` 设为 `queue_notif_config_data` 的值。[^tn-pci-notif-field]

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-used-buffer-notifications)=
### 已用缓冲区通知

如果某个 virtqueue 需要发送已用缓冲区通知，设备通常按如下方式操作：

- 若 MSI-X 能力被禁用：

  1. 设置设备 ISR 状态字段的低位。

  2. 为设备发送相应的 PCI 中断。

- 若 MSI-X 能力已启用：

  1. 若 `queue_msix_vector` 不是 NO_VECTOR，则为设备请求相应的 MSI-X 中断消息，由 `queue_msix_vector` 设置 MSI-X 表项编号。

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-used-buffer-notifications)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：已用缓冲区通知

若 MSI-X 能力已启用，而某个 virtqueue 的 `queue_msix_vector` 为 NO_VECTOR，设备**不得**为该 virtqueue 投递中断。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-notification-of-device-configuration-changes)=
### 设备配置变更通知

某些 virtio PCI 设备可以改变设备配置状态，这反映在设备特定配置区域中。此时：

- 若 MSI-X 能力被禁用：

  1. 设置设备 ISR 状态字段的次低位。

  2. 为设备发送相应的 PCI 中断。

- 若 MSI-X 能力已启用：

  1. 若 `config_msix_vector` 不是 NO_VECTOR，则为设备请求相应的 MSI-X 中断消息，由 `config_msix_vector` 设置 MSI-X 表项编号。

同一次中断**可以**同时表示一个或多个 virtqueue 已被使用，以及配置空间已发生变化。

(devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-notification-of-device-configuration-changes)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备配置变更通知

若 MSI-X 能力已启用，而 `config_msix_vector` 为 NO_VECTOR，设备**不得**为设备配置空间的变化投递中断。

(drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-notification-of-device-configuration-changes)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备配置变更通知

驱动**必须**能处理同一次中断既用于表示设备配置空间变化、又用于表示一个或多个 virtqueue 已被使用的情况。

(sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-driver-handling-interrupts)=
### 驱动处理中断

驱动的中断处理程序通常会：

- 若 MSI-X 能力被禁用：

  - 读取 ISR 状态字段，这会将其复位为零。

  - 若低位已设置：检查设备的所有 virtqueue，查看是否有需要驱动处理的新进展。

  - 若次低位已设置：重新检查配置空间，查看发生了哪些变化。

- 若 MSI-X 能力已启用：

  - 检查该设备上所有映射到此 MSI-X 向量的 virtqueue，查看是否有需要驱动处理的新进展。

  - 若该 MSI-X 向量等于 `config_msix_vector`，重新检查配置空间，查看发生了哪些变化。

[^fn1]: 例如，最简单的网络设备有两个 virtqueue。

[^fn2]: 这里的 4096 基于 x86 的页大小，但它也足够大，可以确保 virtqueue 的各个部分位于不同的缓存行上。

[^tn-pci-cap-type]: **译注**　原文此处写作 `cap_type`，上文 `struct virtio_pci_cap` 中标识结构类型的字段名为 `cfg_type`。

[^tn-admin-queue-count]: **译注**　原文仅在协商了 VIRTIO_F_ADMIN_VQ 时才将 `admin_queue_num` 定义为有效字段。按第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-administration-virtqueues>` 节，协商该特性后，所属设备会暴露一个或多个管理 virtqueue。原文未说明此字段何时可取 0。

[^tn-pci-feature-select]: **译注**　第 {numref}`{number} <sec:device-types-network-device-feature-bits>` 节已为网络设备定义了特性位 64 至 70。`device_feature_select` 为 2 时选择第 64 至 95 位。若设备提供了上述任一特性，`device_feature` 的值就不为 0。

[^tn-pci-multiplier-name]: **译注**　原文此处写作 `notifier_off_multiplier`，上文的通知能力结构和地址计算公式中均为 `notify_off_multiplier`。

[^tn-pci-even-power]: **译注**　原文“an even power of 2”有歧义。若指指数为偶数，非零取值为 1、4、16、64 等。若指幂的值为偶数，非零取值为 2、4、8、16 等。按前一种读法，若 `queue_notify_off` 和 `notify_off_multiplier` 均为 1，即使 `cap.offset` 已按 2 字节对齐，算出的通知偏移量仍为奇数。

[^tn-isr-reserved]: **译注**　原表将第 2 至 31 位列为保留位，但本节定义的 ISR 状态字段只有 8 位。除去第 0、1 位，剩余的只有第 2 至 7 位。

[^tn-subsystem-offsets]: **译注**　按 {ref}`[PCI] <intro:pci>` 的标准配置空间头部布局，偏移 0x2C 处是子系统厂商 ID，偏移 0x2E 处是子系统 ID。原文列举两个字段的顺序与偏移量的顺序相反。

[^tn-pci-queue-setup]: **译注**　原文的典型流程到此为止，未列出向 `queue_desc`、`queue_driver` 和 `queue_device` 写入地址以及通过 `queue_enable` 启用队列的步骤。第 {numref}`{number} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout>` 节要求驱动在启用队列之前配置好其他 virtqueue 字段。

[^tn-pci-notif-features]: **译注**　原文这两项判断使用了不同的特性名。若协商了 VIRTIO_F_NOTIFICATION_DATA，却未协商 VIRTIO_F_NOTIF_CONFIG_DATA，两项条件会同时成立。按上面的代码和第 {numref}`{number} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-available-buffer-notifications>` 节的驱动要求，VIRTIO_F_NOTIFICATION_DATA 决定通知的宽度，VIRTIO_F_NOTIF_CONFIG_DATA 决定使用队列索引还是设备提供的通知配置数据。

[^tn-pci-notif-field]: **译注**　原文此处写作 `vq_notify_config_data`，上文 32 位通知值中对应的字段名为 `vq_notif_config_data`。

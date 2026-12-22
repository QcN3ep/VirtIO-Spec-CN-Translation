(sec:basic-facilities-of-a-virtio-device-device-parts)=
# 设备部件

设备部件表示设备状态，其中既有驱动特性这类设备基本设施对应的部件，也有传输方式特定和设备类型特定的部件。在内存中，每个设备部件由头部 `struct virtio_dev_part_hdr` 与其后 `value` 字段中的设备部件数据组成。驱动可以通过管理命令获取和设置这些设备部件。

```c
struct virtio_dev_part_hdr {
        le16 part_type;
        u8 flags;
        u8 reserved;
        union {
                struct {
                        le32 offset;
                        le32 reserved;
                } pci_common_cfg;
                struct  {
                        le16 index;
                        u8 reserved[6];
                } vq_index;
                u8 device_type_raw[8];
        } selector;
        le32 length;
};

#define VIRTIO_DEV_PART_F_OPTIONAL 0

struct virtio_dev_part {
        struct virtio_dev_part_hdr hdr;
        u8 value[];
};
```

每个设备部件由固定大小的 `hdr` 与随后 `value` 字段中的可选部件数据组成。设备部件分为两类，由 `part_type` 标识。通用设备部件与设备类型无关，取值范围为 `0x0000 - 0x01FF`。通用设备部件列于 {numref}`table:basic-facilities-of-a-virtio-device-device-parts-common-device-parts`。`0x0200 - 0x05FF` 范围内的设备部件则与具体设备类型相关，例如网络设备或控制台设备。各 `part_type` 取值的含义如下所列：

0x0000 - 0x01FF
: - 通用部件 - 用于描述设备中与设备类型无关的部分

0x0200 - 0x05FF
: - 设备类型特定部件 - 用于表示设备类型特定的部分

0x0600 - 0xFFFF
: - 保留

有些设备部件是可选的，设备没有它们也能正常工作。例如，这类部件可以提升性能：即使没有它们，设备也能正确工作，只是速度更慢。再如，可选部件可用于校验：设备本身能够推导出该部件的内容，而该部件有助于检测驱动或用户的错误。这类设备部件通过将 `flags` 的第 0 位（VIRTIO_DEV_PART_F_OPTIONAL）置位来标记为可选。

`reserved` 为保留字段，置零。

`length` 表示 `value` 的长度，以字节为单位。设备部件的长度取决于部件本身，并单独描述。设备部件数据位于 `value` 中，其格式由 `part_type` 决定。

`selector` 进一步指定具体部件。它仅用于某些 `part_type` 取值。

`selector.pci_common_cfg.offset` 是字段在 {ref}`sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout` 中的偏移。仅在 `part_type` 为 VIRTIO_DEV_PART_PCI_COMMON_CFG 时有效，否则为保留字段，置零。

`selector.vq_index.index` 是 virtqueue 的索引。仅当 `part_type` 为 VIRTIO_DEV_PART_VQ_CFG 或 VIRTIO_DEV_PART_VQ_NOTIFY_CFG 时有效。

`selector.device_type_raw` 仅当 `part_type` 对应设备特定范围时适用。`selector.device_type_raw` 的格式因设备类型而异。

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts)=
## 通用设备部件

通用部件与设备类型无关。各部件的 `part_type` 和 `value` 说明如下：

::::{list-table} 通用设备部件
:name: table:basic-facilities-of-a-virtio-device-device-parts-common-device-parts
:header-rows: 1

* - 类型
  - 名称
  - 描述
* - 0x100
  - VIRTIO_DEV_PART_DEV_FEATURES
  - 设备特性，见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-dev-features>`
* - 0x101
  - VIRTIO_DEV_PART_DRV_FEATURES
  - 驱动特性，见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-drv-features>`
* - 0x102
  - VIRTIO_DEV_PART_PCI_COMMON_CFG
  - PCI 通用配置，见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-pci-common-cfg>`
* - 0x103
  - VIRTIO_DEV_PART_DEVICE_STATUS
  - 设备状态，见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-device-status>`
* - 0x104
  - VIRTIO_DEV_PART_VQ_CFG
  - Virtqueue 配置，见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-vq-cfg>`
* - 0x105
  - VIRTIO_DEV_PART_VQ_NOTIFY_CFG
  - Virtqueue 通知配置，见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-vq-notify-cfg>`
* - 0x106 - 0x2FF
  - \-
  - 为未来保留的通用设备部件范围[^tn-part-range]
::::

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-dev-features)=
### VIRTIO_DEV_PART_DEV_FEATURES

VIRTIO_DEV_PART_DEV_FEATURES 的 `part_type` 为 0x100。该字段表示设备提供的特性。`value` 采用 `struct virtio_dev_part_features` 的格式。`feature_bits` 采用 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-feature-bits>` 中所列的格式。`length` 是 `struct virtio_dev_part_features` 的长度。

若存在 VIRTIO_DEV_PART_DEV_FEATURES 设备部件，则获取或设置命令中恰好包含它的一个实例。

VIRTIO_DEV_PART_DEV_FEATURES 部件是可选的，其 `flags` 的第 0 位（VIRTIO_DEV_PART_F_OPTIONAL）已置位。

```c
struct virtio_dev_part_features {
        le64 feature_bits[];
};
```

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-drv-features)=
### VIRTIO_DEV_PART_DRV_FEATURES

VIRTIO_DEV_PART_DRV_FEATURES 的 `part_type` 为 0x101。该字段表示驱动设置的特性。`value` 采用 `struct virtio_dev_part_features` 的格式。`feature_bits` 采用 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-feature-bits>` 中所列的格式。`length` 是 `struct virtio_dev_part_features` 的长度。

若存在 VIRTIO_DEV_PART_DEV_FEATURES 设备部件，则获取或设置命令中恰好包含它的一个实例。[^tn-driver-features]

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-pci-common-cfg)=
### VIRTIO_DEV_PART_PCI_COMMON_CFG

VIRTIO_DEV_PART_PCI_COMMON_CFG 的 `part_type` 为 0x102。该部件指通用设备配置中的各字段。`offset` 是通用配置布局中单个字段的字节偏移，该布局由 `struct virtio_pci_common_cfg` 描述。`value` 的格式取决于 `offset`，例如 `cfg_offset = 18`[^tn-cfg-offset] 时，`value` 采用 `num_queues` 的格式。`length` 表示 `value` 的字节长度，该 `value` 对应偏移为 `offset` 的单个结构字段。

获取或设置命令中可以存在一个或多个 VIRTIO_DEV_PART_PCI_COMMON_CFG 部件。每个这样的部件对应一个唯一的 `offset`。

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-device-status)=
### VIRTIO_DEV_PART_DEVICE_STATUS

VIRTIO_DEV_PART_DEVICE_STATUS 的 `part_type` 为 0x103。该字段表示设备状态，如 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-status-field>` 中所列。`value` 采用 `struct virtio_pci_common_cfg` 中 `device_status` 的格式。

若存在 VIRTIO_DEV_PART_DEV_FEATURES 设备部件，则获取或设置命令中恰好包含它的一个实例。[^tn-device-status]

该部件在获取或设置命令中只能出现一个。

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-vq-cfg)=
### VIRTIO_DEV_PART_VQ_CFG

VIRTIO_DEV_PART_VQ_CFG 的 `part_type` 为 0x104。`value` 采用 `struct virtio_dev_part_vq_cfg` 的格式。`length` 是 `struct virtio_dev_part_vq_cfg` 的长度。

```c
struct virtio_dev_part_vq_cfg {
        le16 queue_size;
        le16 vector;
        le16 enabled;
        le16 reserved;
        le64 queue_desc;
        le64 queue_driver;
        le64 queue_device;
};
```

用于 PCI 传输方式时，`queue_size`、`vector`、`queue_desc`、`queue_driver` 和 `queue_device` 对应于 `struct virtio_pci_common_cfg` 中的各字段。

获取和设置命令中可以存在一个或多个 VIRTIO_DEV_PART_VQ_CFG 设备部件实例。每个这样的设备部件对应一个由 `vq_index.index` 标识的唯一 virtqueue。

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-vq-notify-cfg)=
### VIRTIO_DEV_PART_VQ_NOTIFY_CFG

VIRTIO_DEV_PART_VQ_NOTIFY_CFG 的 `part_type` 为 0x105。`value` 采用 `struct virtio_dev_part_vq_notify_data` 的格式。`length` 是 `struct virtio_dev_part_vq_notify_data` 的长度。

```c
struct virtio_dev_part_vq_notify_data {
        le16 queue_notify_off;
        le16 queue_notif_config_data;
        u8 reserved[4];
};
```

`queue_notify_off` 和 `queue_notif_config_data` 分别对应 {ref}`sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout` 中描述的 `struct virtio_pci_common_cfg` 的字段。

获取和设置命令中可以存在一个或多个 VIRTIO_DEV_PART_VQ_NOTIFY_CFG 设备部件实例。每个这样的设备部件对应一个由 `vq_index.index` 标识的唯一 virtqueue。

`reserved` 为保留字段，置零。

## 前提假设

对于 SR-IOV 组类型，某些虚拟机监控器（hypervisor）不允许驱动直接访问 PCI 配置空间和 MSI-X 表空间。这类虚拟机监控器不借助这些设备部件，就能查询并保存这些字段，因此本版本规范的设备部件不包含它们。未来的设备部件扩展可能会将它们作为新的设备部件纳入。

[^tn-part-range]: **译注**　原文将通用部件的范围定为 `0x0000–0x01FF`，将设备类型特定部件的范围定为 `0x0200–0x05FF`。表中为通用部件保留的范围却延伸至 `0x2FF`，两类范围在 `0x0200–0x02FF` 重叠。

[^tn-driver-features]: **译注**　原文此处写作 `VIRTIO_DEV_PART_DEV_FEATURES`，与本小节的驱动特性部件 `VIRTIO_DEV_PART_DRV_FEATURES` 不符。

[^tn-cfg-offset]: **译注**　原文示例写作 `cfg_offset`，本节的字段说明和 `struct virtio_dev_part_hdr` 中对应的字段名均为 `offset`。

[^tn-device-status]: **译注**　原文此处写作 `VIRTIO_DEV_PART_DEV_FEATURES`，与本小节的设备状态部件 `VIRTIO_DEV_PART_DEVICE_STATUS` 不符。

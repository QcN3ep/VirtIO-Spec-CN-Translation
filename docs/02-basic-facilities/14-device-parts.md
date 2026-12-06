(sec:basic-facilities-of-a-virtio-device-device-parts)=
# Device parts

Device parts represent the device state, with parts for basic
device facilities such as driver features, as well as transport specific
and device type specific parts. In memory, each device part consists
of a header `struct virtio_dev_part_hdr` followed by
the device part data in `value`. The driver can get and set
these device parts using administration commands.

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

Each device part consists of a fixed size `hdr` followed by optional
part data in field `value`. The device parts are divided into
two categories and identified by `part_type`. The common device parts are
independent of the device type and, are in the range `0x0000 - 0x01FF`. Common
device parts are listed in
{numref}`table:basic-facilities-of-a-virtio-device-device-parts-common-device-parts`
The device parts in the range `0x0200 - 0x05FF` are specific to a device type
such as a network or console device.
The device part is identified by the `part_type` field as listed:

0x0000 - 0x01FF
: - common part - used to describe a part of the device that
                           is independent of the device type

0x0200 - 0x05FF
: - device type specific part - used to indicate parts
                           that are device type specific

0x0600 - 0xFFFF
: - reserved

Some device parts are optional, the device can function without them.
For example, such parts can help improve performance, with the device working
slower, yet still correctly, even without the parts. In another example,
optional parts can be used for validation, with the device being able to deduce
the part itself, the part being helpful to detect driver or user errors.
Such device parts are marked optional by setting bit 0
(VIRTIO_DEV_PART_F_OPTIONAL) in the `flags`.

`reserved` is reserved and set to zero.

`length` indicates the length of the `value` in bytes. The length
of the device part depends on the device part itself and is described separately.
The device part data is in `value` and is `part_type` specific.

`selector` further specifies the part. It is only used for some
`part_type` values.

`selector.pci_common_cfg.offset` is the offset of the
field in the {ref}`sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout`. It is valid only when the `part_type` is set to VIRTIO_DEV_PART_PCI_COMMON_CFG,
otherwise it is reserved and set to 0.

`selector.vq_index.index` is the index of the virtqueue. It is valid
only when the `part_type` is VIRTIO_DEV_PART_VQ_CFG or
VIRTIO_DEV_PART_VQ_NOTIFY_CFG.

`selector.device_type_raw` is applicable only when the `part_type`
corresponds to a device-specific range. The format of
`selector.device_type_raw` is device type specific.

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts)=
## Common device parts

Common parts are independent of the device type.
`part_type` and `value` for each part are documented as follows:

::::{list-table} Common device parts
:name: table:basic-facilities-of-a-virtio-device-device-parts-common-device-parts
:header-rows: 1

* - Type
  - Name
  - Description
* - 0x100
  - VIRTIO_DEV_PART_DEV_FEATURES
  - Device features, see {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-dev-features>`
* - 0x101
  - VIRTIO_DEV_PART_DRV_FEATURES
  - Driver features, {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-drv-features>`
* - 0x102
  - VIRTIO_DEV_PART_PCI_COMMON_CFG
  - PCI common configuration, see {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-pci-common-cfg>`
* - 0x103
  - VIRTIO_DEV_PART_DEVICE_STATUS
  - Device status, see {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-device-status>`
* - 0x104
  - VIRTIO_DEV_PART_VQ_CFG
  - Virtqueue configuration, see {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-vq-cfg>`
* - 0x105
  - VIRTIO_DEV_PART_VQ_NOTIFY_CFG
  - Virtqueue notification configuration, see {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-vq-notify-cfg>`
* - 0x106 - 0x2FF
  - -
  - Common device parts range reserved for future
::::

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-dev-features)=
### VIRTIO_DEV_PART_DEV_FEATURES

For VIRTIO_DEV_PART_DEV_FEATURES, `part_type` is set to 0x100.
The VIRTIO_DEV_PART_DEV_FEATURES field indicates features offered by the device.
`value` is in the format of `struct virtio_dev_part_features`.
`feature_bits` is in the format listed in
{numref}`{number} <sec:basic-facilities-of-a-virtio-device-feature-bits>`.
`length` is the length of the `struct virtio_dev_part_features`.

If the VIRTIO_DEV_PART_DEV_FEATURES device part is present, there is exactly
one instance of it in the get or set commands.

The VIRTIO_DEV_PART_DEV_FEATURES part is optional for which
the VIRTIO_DEV_PART_F_OPTIONAL (bit 0) `flags` is set.

```c
struct virtio_dev_part_features {
        le64 feature_bits[];
};
```

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-drv-features)=
### VIRTIO_DEV_PART_DRV_FEATURES

For VIRTIO_DEV_PART_DRV_FEATURES, `part_type` is set to 0x101.
The VIRTIO_DEV_PART_DRV_FEATURES field indicates features set by the driver.
`value` is in the format of `struct virtio_dev_part_features`.
`feature_bits` is in the format listed in
{numref}`{number} <sec:basic-facilities-of-a-virtio-device-feature-bits>`.
`length` is the length of the `struct virtio_dev_part_features`.

If the VIRTIO_DEV_PART_DEV_FEATURES device part present, there is exactly
one instance of it in the get or set commands.

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-pci-common-cfg)=
### VIRTIO_DEV_PART_PCI_COMMON_CFG

For VIRTIO_DEV_PART_PCI_COMMON_CFG, `part_type` is set to 0x102.
VIRTIO_DEV_PART_PCI_COMMON_CFG refers to the common device configuration
fields. `offset` refers to the
byte offset of single field in the common configuration layout described in
`struct virtio_pci_common_cfg`. `value` is in the format depending on
the `offset`, for example when `cfg_offset = 18`, `value`
is in the format of `num_queues`. `length` is the length of
`value` in bytes of a single structure field whose offset is `offset`.

One or multiple VIRTIO_DEV_PART_PCI_COMMON_CFG parts may exist in the
get or set commands; each such part corresponds to a unique `offset`.

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-device-status)=
### VIRTIO_DEV_PART_DEVICE_STATUS

For VIRTIO_DEV_PART_DEVICE_STATUS, `part_type` is set to 0x103.
The VIRTIO_DEV_PART_DEVICE_STATUS field indicates the device status as listed in
{numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-status-field>`.
`value` is in the format `device_status` of
`struct virtio_pci_common_cfg`.

If the VIRTIO_DEV_PART_DEV_FEATURES device part is present, there is exactly
one instance of it in the get or set commands.

There is exactly one part may exist in the get or set
commands.

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-vq-cfg)=
### VIRTIO_DEV_PART_VQ_CFG

For VIRTIO_DEV_PART_VQ_CFG, `part_type` is set to 0x104.
`value` is in the format `struct virtio_dev_part_vq_cfg`.
`length` is the length of `struct virtio_dev_part_vq_cfg`.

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

`queue_size`, `vector`, `queue_desc`,
`queue_driver` and `queue_device` correspond to the
fields of `struct virtio_pci_common_cfg` when used for PCI transport.

One or multiple instances of the device part VIRTIO_DEV_PART_VQ_CFG may exist in
the get and set commands. Each such device part corresponds to a unique virtqueue identified
by the `vq_index.index`.

(sec:basic-facilities-of-a-virtio-device-device-parts-common-device-parts-virtio-dev-part-vq-notify-cfg)=
### VIRTIO_DEV_PART_VQ_NOTIFY_CFG

For VIRTIO_DEV_PART_VQ_NOTIFY_CFG, `part_type` is set to 0x105.
`value` is in the format `struct virtio_dev_part_vq_notify_data`.
`length` is the length of `struct virtio_dev_part_vq_notify_data`.

```c
struct virtio_dev_part_vq_notify_data {
        le16 queue_notify_off;
        le16 queue_notif_config_data;
        u8 reserved[4];
};
```

`queue_notify_off` and `queue_notif_config_data` corresponds to the
fields in `struct virtio_pci_common_cfg` described in the
{ref}`sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout`.

One or multiple instance of the device part VIRTIO_DEV_PART_VQ_NOTIFY_CFG may exist
in the get and set commands, each such device part corresponds to a unique
virtqueue identified by the `vq_index.index`.

`reserved` is reserved and set to 0.

## Assumptions

For the SR-IOV group type, some hypervisors do not allow the driver to access
the PCI configuration space and the MSI-X Table space directly. Such hypervisors
query and save these fields without the need for this device parts.
Therefore, this version of the specification does not have it in the device parts. A future
extension of the device part may further include them as new device part.

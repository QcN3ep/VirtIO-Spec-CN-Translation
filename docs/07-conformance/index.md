(sec:conformance)=
# 一致性

本章列出各一致性目标及其对应的条款。实现者可将这些条款作为检查清单，逐项核对自己的实现。[^tn-numbering]

(sec:conformance-conformance-targets)=
## 一致性目标

本规范的一致性目标是驱动和设备。

驱动
: 驱动**必须**满足以下四项一致性条款：

  - 条款 1（驱动通用要求），见第 {numref}`{number} <sec:conformance-driver-conformance>` 节。

  - 条款 2 至 4 中与传输方式对应的一项，见第 {numref}`{number} <sec:conformance-driver-conformance-pci-driver-conformance>`、{numref}`{number} <sec:conformance-driver-conformance-mmio-driver-conformance>` 或 {numref}`{number} <sec:conformance-driver-conformance-channel-i-o-driver-conformance>` 节。

  - 条款 5 至 27 中与设备类型对应的一项，见第 {numref}`{number} <sec:conformance-driver-conformance-network-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-block-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-console-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-entropy-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-traditional-memory-balloon-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-scsi-host-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-gpu-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-input-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-crypto-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-socket-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-file-system-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-rpmb-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-iommu-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-sound-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-memory-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-i2c-adapter-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-scmi-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-gpio-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-pmem-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-can-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-spi-controller-driver-conformance>`、
    {numref}`{number} <sec:conformance-driver-conformance-media-driver-conformance>` 或
    {numref}`{number} <sec:conformance-driver-conformance-rtc-driver-conformance>` 节。

  - 条款 55（传统接口），见第 {numref}`{number} <sec:conformance-legacy-interface-transitional-device-and-transitional-driver-conformance>` 节。

设备
: 设备**必须**满足以下四项一致性条款：

  - 条款 28（设备通用要求），见第 {numref}`{number} <sec:conformance-device-conformance>` 节。

  - 条款 29 至 31 中与传输方式对应的一项，见第 {numref}`{number} <sec:conformance-device-conformance-pci-device-conformance>`、{numref}`{number} <sec:conformance-device-conformance-mmio-device-conformance>` 或 {numref}`{number} <sec:conformance-device-conformance-channel-i-o-device-conformance>` 节。

  - 条款 32 至 54 中与设备类型对应的一项，见第 {numref}`{number} <sec:conformance-device-conformance-network-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-block-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-console-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-entropy-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-traditional-memory-balloon-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-scsi-host-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-gpu-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-input-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-crypto-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-socket-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-file-system-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-rpmb-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-iommu-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-sound-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-memory-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-i2c-adapter-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-scmi-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-gpio-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-pmem-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-can-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-spi-controller-device-conformance>`、
    {numref}`{number} <sec:conformance-device-conformance-media-device-conformance>` 或
    {numref}`{number} <sec:conformance-device-conformance-rtc-device-conformance>` 节。

  - 条款 55（传统接口），见第 {numref}`{number} <sec:conformance-legacy-interface-transitional-device-and-transitional-driver-conformance>` 节。

(sec:conformance-driver-conformance)=
## 条款 1：驱动一致性

驱动**必须**满足以下规范性要求：[^tn-common]

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-device-status-field>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-feature-bits>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-device-reset>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-device-configuration-space>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-reset>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-message-framing>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-available-ring>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues-available-buffer-notification-suppression>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-updating-idx>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-notifying-the-device>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues-the-virtqueue-descriptor-table>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues-scatter-gather-support>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues-supplying-buffers-to-the-device-updating-flags>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues-supplying-buffers-to-the-device-sending-available-buffer-notifications>`

- {numref}`{number} {name} <drivernormative:general-initialization-and-device-operation-device-initialization>`

- {numref}`{number} {name} <drivernormative:general-initialization-and-device-operation-device-cleanup>`

- {numref}`{number} {name} <drivernormative:reserved-feature-bits>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects>`

- {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts>`

(sec:conformance-driver-conformance-pci-driver-conformance)=
### 条款 2：PCI 驱动一致性

PCI 驱动**必须**满足以下规范性要求：[^tn-pci]

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-virtio-structure-pci-capabilities>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-isr-status-capability>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-pci-configuration-access-capability>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-msi-x-vector-configuration>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-notification-of-device-configuration-changes>`

(sec:conformance-driver-conformance-mmio-driver-conformance)=
### 条款 3：MMIO 驱动一致性

MMIO 驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-notifications-from-the-device>`

(sec:conformance-driver-conformance-channel-i-o-driver-conformance)=
### 条款 4：通道 I/O 驱动一致性

通道 I/O 驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-basic-concepts>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices>`

(sec:conformance-driver-conformance-network-driver-conformance)=
### 条款 5：网络驱动一致性

网络驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-configuration-layout>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-packet-transmission>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-setting-up-receive-buffers>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-processing-of-incoming-packets>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-control-virtqueue-packet-receive-filtering>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-control-virtqueue-gratuitous-packet-sending>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration-setting-offloads-state>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-control-virtqueue-inner-header-hash>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-control-virtqueue-device-statistics>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-control-virtqueue-rss-context>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-flow-filter>`

- {numref}`{number} {name} <drivernormative:device-types-network-device-device-operation-ipsec-operation>`

(sec:conformance-driver-conformance-block-driver-conformance)=
### 条款 6：块设备驱动一致性

块设备驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-block-device-device-initialization>`

- {numref}`{number} {name} <drivernormative:device-types-block-device-device-operation>`

(sec:conformance-driver-conformance-console-driver-conformance)=
### 条款 7：控制台驱动一致性

控制台驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-console-device-device-operation>`

- {numref}`{number} {name} <drivernormative:device-types-console-device-device-operation-multiport-device-operation>`

(sec:conformance-driver-conformance-entropy-driver-conformance)=
### 条款 8：熵驱动一致性

熵驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-entropy-device-device-operation>`

(sec:conformance-driver-conformance-traditional-memory-balloon-driver-conformance)=
### 条款 9：传统内存气球驱动一致性

传统内存气球驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-feature-bits>`

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-device-operation>`

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-device-operation-memory-statistics>`

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-device-operation-free-page-hinting>`

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-device-operation-page-poison>`

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-device-operation-free-page-reporting>`

(sec:conformance-driver-conformance-scsi-host-driver-conformance)=
### 条款 10：SCSI 主机驱动一致性

SCSI 主机驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-scsi-host-device-device-configuration-layout>`

- {numref}`{number} {name} <drivernormative:device-types-scsi-host-device-device-operation-device-operation-request-queues>`

- {numref}`{number} {name} <drivernormative:device-types-scsi-host-device-device-operation-device-operation-eventq>`

(sec:conformance-driver-conformance-gpu-driver-conformance)=
### 条款 11：GPU 驱动一致性

GPU 驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-gpu-device-device-operation-device-operation-controlq>`

- {numref}`{number} {name} <drivernormative:device-types-gpu-device-device-operation-device-operation-controlq-3d>`

(sec:conformance-driver-conformance-input-driver-conformance)=
### 条款 12：输入驱动一致性

输入驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-input-device-device-initialization>`

- {numref}`{number} {name} <drivernormative:device-types-input-device-device-operation>`

(sec:conformance-driver-conformance-crypto-driver-conformance)=
### 条款 13：加密驱动一致性

加密驱动**必须**满足以下规范性要求：[^tn-akcipher]

- {numref}`{number} {name} <drivernormative:device-types-crypto-device-device-configuration-layout>`

- {numref}`{number} {name} <drivernormative:device-types-crypto-device-device-initialization>`

- {numref}`{number} {name} <drivernormative:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-create-session>`

- {numref}`{number} {name} <drivernormative:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-destroy-session>`

- {numref}`{number} {name} <drivernormative:device-types-crypto-device-device-operation-hash-service-operation>`

- {numref}`{number} {name} <drivernormative:device-types-crypto-device-device-operation-mac-service-operation>`

- {numref}`{number} {name} <drivernormative:device-types-crypto-device-device-operation-symmetric-algorithms-operation>`

- {numref}`{number} {name} <drivernormative:device-types-crypto-device-device-operation-aead-service-operation>`

- {numref}`{number} {name} <drivernormative:device-types-crypto-device-device-operation-ipsec-service-operation>`

(sec:conformance-driver-conformance-socket-driver-conformance)=
### 条款 14：Socket 驱动一致性

Socket 驱动**必须**满足以下规范性要求：[^tn-socket-flow]

- {numref}`{number} {name} <drivernormative:device-types-socket-device-feature-bits>`

- {numref}`{number} {name} <drivernormative:device-types-socket-device-device-operation-buffer-space-management>`

- {numref}`{number} {name} <drivernormative:device-types-socket-device-device-operation-receive-and-transmit>`

- {numref}`{number} {name} <drivernormative:device-types-socket-device-device-operation-device-events>`

(sec:conformance-driver-conformance-file-system-driver-conformance)=
### 条款 15：文件系统驱动一致性

文件系统驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-file-system-device-device-configuration-layout>`

- {numref}`{number} {name} <drivernormative:device-types-file-system-device-device-operation-device-operation-high-priority-queue>`

- {numref}`{number} {name} <drivernormative:device-types-file-system-device-device-operation-device-operation-notification-queue>`

- {numref}`{number} {name} <drivernormative:device-types-file-system-device-device-operation-device-operation-dax-window>`

(sec:conformance-driver-conformance-rpmb-driver-conformance)=
### 条款 16：RPMB 驱动一致性

RPMB 驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-rpmb-device-device-operation>`

(sec:conformance-driver-conformance-iommu-driver-conformance)=
### 条款 17：IOMMU 驱动一致性

IOMMU 驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-feature-bits>`

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-device-configuration-layout>`

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-device-initialization>`

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-device-operations>`

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-device-operations-attach-request>`

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-device-operations-detach-request>`

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-device-operations-map-request>`

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-device-operations-unmap-request>`

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-device-operations-probe-request>`

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-device-operations-probe-properties-resvmem>`

- {numref}`{number} {name} <drivernormative:device-types-iommu-device-device-operations-fault-reporting>`

(sec:conformance-driver-conformance-sound-driver-conformance)=
### 条款 18：声音驱动一致性

声音驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-initialization>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-item-information-request>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-operation-pcm-stream-parameters>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-operation-pcm-output-stream>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-operation-pcm-input-stream>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-operation-control-element-value>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-operation-control-element-metadata>`

(sec:conformance-driver-conformance-memory-driver-conformance)=
### 条款 19：内存驱动一致性

内存驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-configuration-layout>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-initialization>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-operation>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-operation-plug-request>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-operation-unplug-request>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-operation-unplug-all-request>`[^tn-unplug-all]

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-operation-state-request>`

(sec:conformance-driver-conformance-i2c-adapter-driver-conformance)=
### 条款 20：I2C 适配器驱动一致性

I2C 适配器驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-i2c-adapter-device-device-operation>`

(sec:conformance-driver-conformance-scmi-driver-conformance)=
### 条款 21：SCMI 驱动一致性

SCMI 驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-scmi-device-device-operation-cmdq-operation>`

- {numref}`{number} {name} <drivernormative:device-types-scmi-device-device-operation-setting-up-eventq-buffers>`

(sec:conformance-driver-conformance-gpio-driver-conformance)=
### 条款 22：GPIO 驱动一致性

通用输入/输出（GPIO）驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-gpio-device-requestq-operation>`

- {numref}`{number} {name} <drivernormative:device-types-gpio-device-eventq-operation>`

(sec:conformance-driver-conformance-pmem-driver-conformance)=
### 条款 23：PMEM 驱动一致性

PMEM 驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-pmem-device-device-initialization>`

(sec:conformance-driver-conformance-can-driver-conformance)=
### 条款 24：CAN 驱动一致性

CAN 驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-can-device-device-operation-initialization>`

(sec:conformance-driver-conformance-spi-controller-driver-conformance)=
### 条款 25：SPI 控制器驱动一致性

SPI 控制器驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-spi-controller-device-device-operation>`

(sec:conformance-driver-conformance-media-driver-conformance)=
### 条款 26：媒体驱动一致性

媒体驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-media-device-device-operation-command-virtqueue>`

- {numref}`{number} {name} <drivernormative:device-types-media-device-device-operation-close-device>`

- {numref}`{number} {name} <drivernormative:device-types-media-device-device-operation-v4l2-ioctls>`

- {numref}`{number} {name} <drivernormative:device-types-media-device-device-operation-device-side-error>`

- {numref}`{number} {name} <drivernormative:device-types-media-device-device-operation-dequeue-buffer>`

(sec:conformance-driver-conformance-rtc-driver-conformance)=
### 条款 27：RTC 驱动一致性

RTC 驱动**必须**满足以下规范性要求：

- {numref}`{number} {name} <drivernormative:device-types-rtc-device-device-operation>`

- {numref}`{number} {name} <drivernormative:device-types-rtc-device-device-operation-control-requests>`

- {numref}`{number} {name} <drivernormative:device-types-rtc-device-device-operation-read-requests>`

- {numref}`{number} {name} <drivernormative:device-types-rtc-device-device-operation-alarm-operation-alarm-control-requests>`

- {numref}`{number} {name} <drivernormative:device-types-rtc-device-device-operation-alarm-operation-alarm-notifications>`

(sec:conformance-device-conformance)=
## 条款 28：设备一致性

设备**必须**满足以下规范性要求：[^tn-common]

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-device-status-field>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-feature-bits>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-device-reset>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-device-configuration-space>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-reset>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-message-framing>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-virtqueues-available-buffer-notification-suppression>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-packed-virtqueues>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-packed-virtqueues-the-virtqueue-descriptor-table>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-packed-virtqueues-scatter-gather-support>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-shared-memory-regions>`

- {numref}`{number} {name} <devicenormative:reserved-feature-bits>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects>`

- {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts>`

(sec:conformance-device-conformance-pci-device-conformance)=
### 条款 29：PCI 设备一致性

PCI 设备**必须**满足以下规范性要求：[^tn-pci]

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-virtio-structure-pci-capabilities>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-notification-capability>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-isr-status-capability>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-device-specific-configuration>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-shared-memory-capability>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-pci-configuration-access-capability>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-non-transitional-device-with-legacy-driver>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-msi-x-vector-configuration>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-used-buffer-notifications>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-notification-of-device-configuration-changes>`

(sec:conformance-device-conformance-mmio-device-conformance)=
### 条款 30：MMIO 设备一致性

MMIO 设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout>`

(sec:conformance-device-conformance-channel-i-o-device-conformance)=
### 条款 31：通道 I/O 设备一致性

通道 I/O 设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-basic-concepts>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices>`

(sec:conformance-device-conformance-network-device-conformance)=
### 条款 32：网络设备一致性

网络设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-configuration-layout>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-packet-transmission>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-setting-up-receive-buffers>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-processing-of-incoming-packets>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-control-virtqueue-packet-receive-filtering>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-control-virtqueue-vlan-filtering>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-control-virtqueue-gratuitous-packet-sending>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-rss-processing>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-control-virtqueue-inner-header-hash>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-control-virtqueue-device-statistics>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-control-virtqueue-rss-context>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-flow-filter>`

- {numref}`{number} {name} <devicenormative:device-types-network-device-device-operation-ipsec-operation>`

(sec:conformance-device-conformance-block-device-conformance)=
### 条款 33：块设备一致性

块设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-block-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-block-device-device-operation>`

(sec:conformance-device-conformance-console-device-conformance)=
### 条款 34：控制台设备一致性

控制台设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-console-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-console-device-device-operation-multiport-device-operation>`

(sec:conformance-device-conformance-entropy-device-conformance)=
### 条款 35：熵设备一致性

熵设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-entropy-device-device-operation>`

(sec:conformance-device-conformance-traditional-memory-balloon-device-conformance)=
### 条款 36：传统内存气球设备一致性

传统内存气球设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-feature-bits>`

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-device-operation>`

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-device-operation-memory-statistics>`

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-device-operation-free-page-hinting>`

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-device-operation-page-poison>`

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-device-operation-free-page-reporting>`

(sec:conformance-device-conformance-scsi-host-device-conformance)=
### 条款 37：SCSI 主机设备一致性

SCSI 主机设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-scsi-host-device-device-configuration-layout>`

- {numref}`{number} {name} <devicenormative:device-types-scsi-host-device-device-initialization>`[^tn-init-subject]

- {numref}`{number} {name} <devicenormative:device-types-scsi-host-device-device-operation-device-operation-request-queues>`

- {numref}`{number} {name} <devicenormative:device-types-scsi-host-device-device-operation-device-operation-eventq>`

(sec:conformance-device-conformance-gpu-device-conformance)=
### 条款 38：GPU 设备一致性

GPU 设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-gpu-device-device-initialization>`[^tn-init-subject]

- {numref}`{number} {name} <devicenormative:device-types-gpu-device-device-operation-device-operation-command-lifecycle-and-fencing>`

(sec:conformance-device-conformance-input-device-conformance)=
### 条款 39：输入设备一致性

输入设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-input-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-input-device-device-operation>`

(sec:conformance-device-conformance-crypto-device-conformance)=
### 条款 40：加密设备一致性

加密设备**必须**满足以下规范性要求：[^tn-akcipher]

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-configuration-layout>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-create-session>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-destroy-session>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-hash-service-operation>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-mac-service-operation>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-symmetric-algorithms-operation>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-aead-service-operation>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-ipsec-service-operation>`

(sec:conformance-device-conformance-socket-device-conformance)=
### 条款 41：Socket 设备一致性

Socket 设备**必须**满足以下规范性要求：[^tn-socket-flow]

- {numref}`{number} {name} <devicenormative:device-types-socket-device-feature-bits>`

- {numref}`{number} {name} <devicenormative:device-types-socket-device-device-operation-buffer-space-management>`

- {numref}`{number} {name} <devicenormative:device-types-socket-device-device-operation-receive-and-transmit>`

(sec:conformance-device-conformance-file-system-device-conformance)=
### 条款 42：文件系统设备一致性

文件系统设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-file-system-device-device-configuration-layout>`

- {numref}`{number} {name} <devicenormative:device-types-file-system-device-device-operation-device-operation-high-priority-queue>`

- {numref}`{number} {name} <devicenormative:device-types-file-system-device-device-operation-device-operation-dax-window>`

(sec:conformance-device-conformance-rpmb-device-conformance)=
### 条款 43：RPMB 设备一致性

RPMB 设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation-device-operation-program-key>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation-device-operation-get-write-counter>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation-device-operation-data-write>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation-device-operation-data-read>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation-device-operation-result-read>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation>`

(sec:conformance-device-conformance-iommu-device-conformance)=
### 条款 44：IOMMU 设备一致性

IOMMU 设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-iommu-device-feature-bits>`

- {numref}`{number} {name} <devicenormative:device-types-iommu-device-device-configuration-layout>`

- {numref}`{number} {name} <devicenormative:device-types-iommu-device-device-operations>`

- {numref}`{number} {name} <devicenormative:device-types-iommu-device-device-operations-attach-request>`

- {numref}`{number} {name} <devicenormative:device-types-iommu-device-device-operations-detach-request>`

- {numref}`{number} {name} <devicenormative:device-types-iommu-device-device-operations-map-request>`

- {numref}`{number} {name} <devicenormative:device-types-iommu-device-device-operations-unmap-request>`

- {numref}`{number} {name} <devicenormative:device-types-iommu-device-device-operations-probe-request>`

- {numref}`{number} {name} <devicenormative:device-types-iommu-device-device-operations-probe-properties-resvmem>`

- {numref}`{number} {name} <devicenormative:device-types-iommu-device-device-operations-fault-reporting>`

(sec:conformance-device-conformance-sound-device-conformance)=
### 条款 45：声音设备一致性

声音设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-sound-device-device-operation-jack-information>`

- {numref}`{number} {name} <devicenormative:device-types-sound-device-device-operation-pcm-stream-information>`

- {numref}`{number} {name} <devicenormative:device-types-sound-device-device-operation-pcm-stream-parameters>`

- {numref}`{number} {name} <devicenormative:device-types-sound-device-device-operation-pcm-stream-release>`

- {numref}`{number} {name} <devicenormative:device-types-sound-device-device-operation-pcm-output-stream>`

- {numref}`{number} {name} <devicenormative:device-types-sound-device-device-operation-pcm-input-stream>`

- {numref}`{number} {name} <devicenormative:device-types-sound-device-device-operation-channel-map-information>`

- {numref}`{number} {name} <devicenormative:device-types-sound-device-device-operation-control-element-information>`

- {numref}`{number} {name} <devicenormative:device-types-sound-device-device-operation-control-element-metadata>`

- {numref}`{number} {name} <devicenormative:device-types-sound-device-device-operation-control-element-notifications>`

(sec:conformance-device-conformance-memory-device-conformance)=
### 条款 46：内存设备一致性

内存设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-configuration-layout>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-operation>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-operation-plug-request>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-operation-unplug-request>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-operation-unplug-all-request>`[^tn-unplug-all]

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-operation-state-request>`

(sec:conformance-device-conformance-i2c-adapter-device-conformance)=
### 条款 47：I2C 适配器设备一致性

I2C 适配器设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-i2c-adapter-device-device-operation>`

(sec:conformance-device-conformance-scmi-device-conformance)=
### 条款 48：SCMI 设备一致性

SCMI 设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-scmi-device-feature-bits>`

- {numref}`{number} {name} <devicenormative:device-types-scmi-device-device-operation-cmdq-operation>`

- {numref}`{number} {name} <devicenormative:device-types-scmi-device-device-operation-eventq-operation>`

- {numref}`{number} {name} <devicenormative:device-types-scmi-device-device-operation-shared-memory-operation>`

(sec:conformance-device-conformance-gpio-device-conformance)=
### 条款 49：GPIO 设备一致性

通用输入/输出（GPIO）设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-gpio-device-requestq-operation>`

- {numref}`{number} {name} <devicenormative:device-types-gpio-device-eventq-operation>`

(sec:conformance-device-conformance-pmem-device-conformance)=
### 条款 50：PMEM 设备一致性

PMEM 设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-pmem-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-pmem-device-device-operation-virtqueue-flush>`

- {numref}`{number} {name} <devicenormative:device-types-pmem-device-device-operation-virtqueue-return>`

(sec:conformance-device-conformance-can-device-conformance)=
### 条款 51：CAN 设备一致性

CAN 设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-can-device-device-operation-can-message-transmission>`

(sec:conformance-device-conformance-spi-controller-device-conformance)=
### 条款 52：SPI 控制器设备一致性

SPI 控制器设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-spi-controller-device-device-operation>`

(sec:conformance-device-conformance-media-device-conformance)=
### 条款 53：媒体设备一致性

媒体设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-media-device-device-operation-open-device>`

- {numref}`{number} {name} <devicenormative:device-types-media-device-device-operation-v4l2-ioctls>`

- {numref}`{number} {name} <devicenormative:device-types-media-device-device-operation-pointers-in-v4l2-ioctls>`

- {numref}`{number} {name} <devicenormative:device-types-media-device-device-operation-unsupported-ioctls>`

- {numref}`{number} {name} <devicenormative:device-types-media-device-device-operation-mapping-a-mmap-buffer>`

- {numref}`{number} {name} <devicenormative:device-types-media-device-device-operation-unmapping-a-mmap-buffer>`

- {numref}`{number} {name} <devicenormative:device-types-media-device-device-operation-shared-pages>`

- {numref}`{number} {name} <devicenormative:device-types-media-device-device-operation-virtio-object>`

- {numref}`{number} {name} <devicenormative:device-types-media-device-device-operation-device-side-error>`

(sec:conformance-device-conformance-rtc-device-conformance)=
### 条款 54：RTC 设备一致性

RTC 设备**必须**满足以下规范性要求：

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-feature-bits>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation-control-requests>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation-read-requests>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation-alarm-operation>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation-alarm-operation-alarm-control-requests>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation-alarm-operation-alarm-notifications>`

(sec:conformance-legacy-interface-transitional-device-and-transitional-driver-conformance)=
## 条款 55：过渡设备与过渡驱动的一致性（传统接口）

符合本规范的实现**必须**是过渡实现或非过渡实现，见第 {numref}`{number} <intro:legacy-interface-terminology>` 节。

实现**可以**支持传统接口，包括与传统驱动或传统设备互操作。要提供这项**可选**功能，过渡设备和过渡驱动需满足传统接口的全部 MUST 或 REQUIRED（即**必须**）级别要求。

过渡实现使用传统接口时的要求见下列各节。各节标题均含“传统接口”字样。[^tn-legacy]

- 第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-feature-bits-legacy-interface-a-note-on-feature-bits>` 节

- 第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-configuration-space-legacy-interface-a-note-on-configuration-space-endian-ness>` 节

- 第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-configuration-space-legacy-interface-device-configuration-space>` 节

- 第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout>` 节

- 第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-endianness>` 节

- 第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing-legacy-interface-message-framing>` 节

- 第 {numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface>` 节

- 第 {numref}`{number} <drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface>` 节

- 第 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization-legacy-interface-device-initialization>` 节

- 第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery-legacy-interfaces-a-note-on-pci-device-discovery>` 节

- 第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-legacy-interfaces-a-note-on-pci-device-layout>` 节

- 第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-virtio-device-configuration-layout-detection-legacy-interface-a-note-on-device-layout-detection>` 节

- 第 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-virtqueue-configuration-legacy-interface-a-note-on-virtqueue-configuration>` 节

- 第 {numref}`{number} <sec:virtio-transport-options-virtio-over-mmio-legacy-interface>` 节

- 第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision-legacy-interfaces-a-note-on-setting-the-virtio-revision>` 节

- 第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue-legacy-interface-a-note-on-configuring-a-virtqueue>` 节

- 第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-legacy-interfaces-a-note-on-host-guest-notification>` 节

- 第 {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-legacy-interfaces-a-note-on-setting-up-indicators>` 节

- 第 {numref}`{number} <sec:device-types-network-device-feature-bits-legacy-interface-feature-bits>` 节

- 第 {numref}`{number} <sec:device-types-network-device-device-configuration-layout-legacy-interface-device-configuration-layout>` 节

- 第 {numref}`{number} <sec:device-types-network-device-device-operation-legacy-interface-device-operation>` 节

- 第 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering-legacy-interface-setting-mac-address-filtering>` 节

- 第 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-vlan-filtering-legacy-interface-vlan-filtering>` 节

- 第 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode-legacy-interface-automatic-receive-steering-in-multiqueue-mode>` 节

- 第 {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration-setting-offloads-state-legacy-interface-setting-offloads-state>` 节

- 第 {numref}`{number} <sec:device-types-block-device-feature-bits-legacy-interface-feature-bits>` 节

- 第 {numref}`{number} <sec:device-types-block-device-device-configuration-layout-legacy-interface-device-configuration-layout>` 节

- 第 {numref}`{number} <sec:device-types-block-device-device-initialization-legacy-interface-device-initialization>` 节

- 第 {numref}`{number} <sec:device-types-block-device-device-operation-legacy-interface-device-operation>` 节

- 第 {numref}`{number} <sec:device-types-console-device-device-configuration-layout-legacy-interface-device-configuration-layout>` 节

- 第 {numref}`{number} <sec:device-types-console-device-device-operation-legacy-interface-device-operation>` 节

- 第 {numref}`{number} <sec:device-types-memory-balloon-device-feature-bits-legacy-interface-feature-bits>` 节

- 第 {numref}`{number} <sec:device-types-memory-balloon-device-device-operation-legacy-interface-device-operation>` 节

- 第 {numref}`{number} <sec:device-types-memory-balloon-device-device-operation-memory-statistics-legacy-interface-memory-statistics>` 节

- 第 {numref}`{number} <sec:device-types-scsi-host-device-device-configuration-layout-legacy-interface-device-configuration-layout>` 节

- 第 {numref}`{number} <sec:device-types-scsi-host-device-device-operation-legacy-interface-device-operation>` 节

- 第 {numref}`{number} <sec:device-types-scsi-host-device-device-operation-device-operation-request-queues-legacy-interface-device-operation-request-queues>` 节

- 第 {numref}`{number} <sec:device-types-scsi-host-device-device-operation-device-operation-controlq-legacy-interface-device-operation-controlq>` 节

- 第 {numref}`{number} <sec:device-types-scsi-host-device-device-operation-device-operation-eventq-legacy-interface-device-operation-eventq>` 节

- 第 {numref}`{number} <sec:reserved-feature-bits-legacy-interface-reserved-feature-bits>` 节

[^tn-numbering]: **译注**　英文版第 {numref}`{number} <sec:conformance-conformance-targets>` 节按节号引用条款，如“Clause 7.2”指第 {numref}`{number} <sec:conformance-driver-conformance>` 节的条款 1。译本同时标出条款号和节号。英文版中，PCI、传统内存气球和 SCSI 主机的部分标题跳过了中间层级，因而相应的节号与译本不同。例如，英文版第 5.6.6.1.2 节对应译本第 {numref}`{number} <drivernormative:device-types-scsi-host-device-device-operation-device-operation-request-queues>` 节。

[^tn-common]: **译注**　原文的条款 1 和 28 未列出以下各节，其中均有强制性要求。

    - 重新启用 virtqueue（驱动见第 {numref}`{number} <drivernormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-re-enable>` 节，设备见第 {numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset-virtqueue-re-enable>` 节）
    - 组管理命令的通用要求（驱动见第 {numref}`{number} <drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands>` 节，设备见第 {numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands>` 节）
    - 管理 virtqueue（驱动见第 {numref}`{number} <drivernormative:basic-facilities-of-a-virtio-device-administration-virtqueues>` 节，设备见第 {numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-administration-virtqueues>` 节）
    - 设备挂起（驱动见第 {numref}`{number} <drivernormative:general-initialization-and-device-operation-device-suspend>` 节，设备见第 {numref}`{number} <devicenormative:general-initialization-and-device-operation-device-suspend>` 节）

[^tn-pci]: **译注**　关于 PCI 厂商数据能力，原文的条款 2 未列出第 {numref}`{number} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-vendor-data-capability>` 节的驱动要求，条款 29 也未列出第 {numref}`{number} <devicenormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-vendor-data-capability>` 节的设备要求。条款 2 还未列出第 {numref}`{number} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-available-buffer-notifications>` 节对驱动发送可用缓冲区通知的要求。

[^tn-akcipher]: **译注**　原文的条款 13 和 40 未列出 AKCIPHER 服务操作的要求。驱动要求见第 {numref}`{number} <drivernormative:device-types-crypto-device-device-operation-akcipher-service-operation>` 节，设备要求见第 {numref}`{number} <devicenormative:device-types-crypto-device-device-operation-akcipher-service-operation>` 节。

[^tn-socket-flow]: **译注**　原文的条款 14 和 41 未列出 Socket 设备的 virtqueue 流控要求。驱动要求见第 {numref}`{number} <drivernormative:device-types-socket-device-device-operation-virtqueue-flow-control>` 节，设备要求见第 {numref}`{number} <devicenormative:device-types-socket-device-device-operation-virtqueue-flow-control>` 节。

[^tn-unplug-all]: **译注**　条款 19 和 46 中各有两项标为“UNPLUG 请求”，后一项均对应第 {numref}`{number} <sec:device-types-memory-device-device-operation-unplug-all-request>` 节的 `UNPLUG ALL` 请求。原文在该节的驱动要求和设备要求标题中都写作“UNPLUG request”，漏了“ALL”。

[^tn-init-subject]: **译注**　原文将 SCSI 主机和 GPU 的初始化要求分别列入设备条款 37 和 38。第 {numref}`{number} <devicenormative:device-types-scsi-host-device-device-initialization>` 节的三项要求均以驱动为主语，第 {numref}`{number} <devicenormative:device-types-gpu-device-device-initialization>` 节中查询显示信息和共享内存区域的要求也以驱动为主语。

[^tn-legacy]: **译注**　原文的条款 55 未列出以下六节，其中均有针对过渡驱动或过渡设备的强制性要求。

    - 未协商 `VIRTIO_F_ANY_LAYOUT` 时的分帧要求，分别见网络设备（第 {numref}`{number} <sec:device-types-network-device-legacy-interface-framing-requirements>` 节）、块设备（第 {numref}`{number} <sec:device-types-block-device-legacy-interface-framing-requirements>` 节）、控制台设备（第 {numref}`{number} <sec:device-types-console-device-legacy-interface-framing-requirements>` 节）和 SCSI 主机设备（第 {numref}`{number} <sec:device-types-scsi-host-device-legacy-interface-framing-requirements>` 节）。
    - 传统内存气球设备的字节序要求，分别见设备配置布局（第 {numref}`{number} <sec:device-types-memory-balloon-device-device-configuration-layout-legacy-interface-device-configuration-layout>` 节）和空闲页提示（第 {numref}`{number} <sec:device-types-memory-balloon-device-device-operation-free-page-hinting-legacy-interface-free-page-hinting>` 节）。

    原文也未列出第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring-legacy-interface-the-virtqueue-used-ring>` 节。该节说明了使用传统接口时如何处理已用环表项中的 `len`，未提出强制性要求。

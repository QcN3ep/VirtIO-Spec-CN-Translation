(sec:conformance)=
# Conformance

This chapter lists the conformance targets and clauses for each; this
also forms a useful checklist which authors are asked to consult for their
implementations!

(sec:conformance-conformance-targets)=
## Conformance Targets

Conformance targets:

Driver
: A driver MUST conform to four conformance clauses:

  - Clause {numref}`{number} <sec:conformance-driver-conformance>`.

  - One of clauses {numref}`{number} <sec:conformance-driver-conformance-pci-driver-conformance>`, {numref}`{number} <sec:conformance-driver-conformance-mmio-driver-conformance>` or {numref}`{number} <sec:conformance-driver-conformance-channel-i-o-driver-conformance>`.

  - One of clauses
    {numref}`{number} <sec:conformance-driver-conformance-network-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-block-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-console-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-entropy-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-traditional-memory-balloon-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-scsi-host-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-gpu-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-input-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-crypto-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-socket-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-file-system-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-rpmb-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-iommu-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-sound-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-memory-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-i2c-adapter-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-scmi-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-gpio-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-pmem-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-can-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-spi-controller-driver-conformance>`,
    {numref}`{number} <sec:conformance-driver-conformance-media-driver-conformance>` or
    {numref}`{number} <sec:conformance-driver-conformance-rtc-driver-conformance>`.

  - Clause {numref}`{number} <sec:conformance-legacy-interface-transitional-device-and-transitional-driver-conformance>`.

Device
: A device MUST conform to four conformance clauses:

  - Clause {numref}`{number} <sec:conformance-device-conformance>`.

  - One of clauses {numref}`{number} <sec:conformance-device-conformance-pci-device-conformance>`, {numref}`{number} <sec:conformance-device-conformance-mmio-device-conformance>` or {numref}`{number} <sec:conformance-device-conformance-channel-i-o-device-conformance>`.

  - One of clauses
    {numref}`{number} <sec:conformance-device-conformance-network-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-block-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-console-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-entropy-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-traditional-memory-balloon-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-scsi-host-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-gpu-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-input-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-crypto-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-socket-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-file-system-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-rpmb-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-iommu-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-sound-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-memory-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-i2c-adapter-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-scmi-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-gpio-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-pmem-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-can-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-spi-controller-device-conformance>`,
    {numref}`{number} <sec:conformance-device-conformance-media-device-conformance>` or
    {numref}`{number} <sec:conformance-device-conformance-rtc-device-conformance>`.

  - Clause {numref}`{number} <sec:conformance-legacy-interface-transitional-device-and-transitional-driver-conformance>`.

(sec:conformance-driver-conformance)=
## Clause 1: Driver Conformance

A driver MUST conform to the following normative statements:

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
### Clause 2: PCI Driver Conformance

A PCI driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-virtio-structure-pci-capabilities>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-common-configuration-structure-layout>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-isr-status-capability>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-pci-configuration-access-capability>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-msi-x-vector-configuration>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-notification-of-device-configuration-changes>`

(sec:conformance-driver-conformance-mmio-driver-conformance)=
### Clause 3: MMIO Driver Conformance

An MMIO driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-notifications-from-the-device>`

(sec:conformance-driver-conformance-channel-i-o-driver-conformance)=
### Clause 4: Channel I/O Driver Conformance

A Channel I/O driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-basic-concepts>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification>`

- {numref}`{number} {name} <drivernormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices>`

(sec:conformance-driver-conformance-network-driver-conformance)=
### Clause 5: Network Driver Conformance

A network driver MUST conform to the following normative statements:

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
### Clause 6: Block Driver Conformance

A block driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-block-device-device-initialization>`

- {numref}`{number} {name} <drivernormative:device-types-block-device-device-operation>`

(sec:conformance-driver-conformance-console-driver-conformance)=
### Clause 7: Console Driver Conformance

A console driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-console-device-device-operation>`

- {numref}`{number} {name} <drivernormative:device-types-console-device-device-operation-multiport-device-operation>`

(sec:conformance-driver-conformance-entropy-driver-conformance)=
### Clause 8: Entropy Driver Conformance

An entropy driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-entropy-device-device-operation>`

(sec:conformance-driver-conformance-traditional-memory-balloon-driver-conformance)=
### Clause 9: Traditional Memory Balloon Driver Conformance

A traditional memory balloon driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-feature-bits>`

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-device-operation>`

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-device-operation-memory-statistics>`

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-device-operation-free-page-hinting>`

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-device-operation-page-poison>`

- {numref}`{number} {name} <drivernormative:device-types-memory-balloon-device-device-operation-free-page-reporting>`

(sec:conformance-driver-conformance-scsi-host-driver-conformance)=
### Clause 10: SCSI Host Driver Conformance

An SCSI host driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-scsi-host-device-device-configuration-layout>`

- {numref}`{number} {name} <drivernormative:device-types-scsi-host-device-device-operation-device-operation-request-queues>`

- {numref}`{number} {name} <drivernormative:device-types-scsi-host-device-device-operation-device-operation-eventq>`

(sec:conformance-driver-conformance-gpu-driver-conformance)=
### Clause 11: GPU Driver Conformance

A GPU Driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-gpu-device-device-operation-device-operation-controlq>`

- {numref}`{number} {name} <drivernormative:device-types-gpu-device-device-operation-device-operation-controlq-3d>`

(sec:conformance-driver-conformance-input-driver-conformance)=
### Clause 12: Input Driver Conformance

An input driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-input-device-device-initialization>`

- {numref}`{number} {name} <drivernormative:device-types-input-device-device-operation>`

(sec:conformance-driver-conformance-crypto-driver-conformance)=
### Clause 13: Crypto Driver Conformance

A Crypto driver MUST conform to the following normative statements:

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
### Clause 14: Socket Driver Conformance

A socket driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-socket-device-feature-bits>`

- {numref}`{number} {name} <drivernormative:device-types-socket-device-device-operation-buffer-space-management>`

- {numref}`{number} {name} <drivernormative:device-types-socket-device-device-operation-receive-and-transmit>`

- {numref}`{number} {name} <drivernormative:device-types-socket-device-device-operation-device-events>`

(sec:conformance-driver-conformance-file-system-driver-conformance)=
### Clause 15: File System Driver Conformance

A file system driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-file-system-device-device-configuration-layout>`

- {numref}`{number} {name} <drivernormative:device-types-file-system-device-device-operation-device-operation-high-priority-queue>`

- {numref}`{number} {name} <drivernormative:device-types-file-system-device-device-operation-device-operation-notification-queue>`

- {numref}`{number} {name} <drivernormative:device-types-file-system-device-device-operation-device-operation-dax-window>`

(sec:conformance-driver-conformance-rpmb-driver-conformance)=
### Clause 16: RPMB Driver Conformance

A RPMB driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-rpmb-device-device-operation>`

(sec:conformance-driver-conformance-iommu-driver-conformance)=
### Clause 17: IOMMU Driver Conformance

An IOMMU driver MUST conform to the following normative statements:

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
### Clause 18: Sound Driver Conformance

A sound driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-initialization>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-item-information-request>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-operation-pcm-stream-parameters>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-operation-pcm-output-stream>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-operation-pcm-input-stream>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-operation-control-element-value>`

- {numref}`{number} {name} <drivernormative:device-types-sound-device-device-operation-control-element-metadata>`

(sec:conformance-driver-conformance-memory-driver-conformance)=
### Clause 19: Memory Driver Conformance

A memory driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-configuration-layout>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-initialization>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-operation>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-operation-plug-request>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-operation-unplug-request>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-operation-unplug-all-request>`

- {numref}`{number} {name} <drivernormative:device-types-memory-device-device-operation-state-request>`

(sec:conformance-driver-conformance-i2c-adapter-driver-conformance)=
### Clause 20: I2C Adapter Driver Conformance

An I2C Adapter driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-i2c-adapter-device-device-operation>`

(sec:conformance-driver-conformance-scmi-driver-conformance)=
### Clause 21: SCMI Driver Conformance

An SCMI driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-scmi-device-device-operation-cmdq-operation>`

- {numref}`{number} {name} <drivernormative:device-types-scmi-device-device-operation-setting-up-eventq-buffers>`

(sec:conformance-driver-conformance-gpio-driver-conformance)=
### Clause 22: GPIO Driver Conformance

A General Purpose Input/Output (GPIO) driver MUST conform to the following
normative statements:

- {numref}`{number} {name} <drivernormative:device-types-gpio-device-requestq-operation>`

- {numref}`{number} {name} <drivernormative:device-types-gpio-device-eventq-operation>`

(sec:conformance-driver-conformance-pmem-driver-conformance)=
### Clause 23: PMEM Driver Conformance

A PMEM driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-pmem-device-device-initialization>`

(sec:conformance-driver-conformance-can-driver-conformance)=
### Clause 24: CAN Driver Conformance

A CAN driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-can-device-device-operation-initialization>`

(sec:conformance-driver-conformance-spi-controller-driver-conformance)=
### Clause 25: SPI Controller Driver Conformance

An SPI Controller driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-spi-controller-device-device-operation>`

(sec:conformance-driver-conformance-media-driver-conformance)=
### Clause 26: Media Driver Conformance

A Media driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-media-device-device-operation-command-virtqueue>`

- {numref}`{number} {name} <drivernormative:device-types-media-device-device-operation-close-device>`

- {numref}`{number} {name} <drivernormative:device-types-media-device-device-operation-v4l2-ioctls>`

- {numref}`{number} {name} <drivernormative:device-types-media-device-device-operation-device-side-error>`

- {numref}`{number} {name} <drivernormative:device-types-media-device-device-operation-dequeue-buffer>`

(sec:conformance-driver-conformance-rtc-driver-conformance)=
### Clause 27: RTC Driver Conformance

An RTC driver MUST conform to the following normative statements:

- {numref}`{number} {name} <drivernormative:device-types-rtc-device-device-operation>`

- {numref}`{number} {name} <drivernormative:device-types-rtc-device-device-operation-control-requests>`

- {numref}`{number} {name} <drivernormative:device-types-rtc-device-device-operation-read-requests>`

- {numref}`{number} {name} <drivernormative:device-types-rtc-device-device-operation-alarm-operation-alarm-control-requests>`

- {numref}`{number} {name} <drivernormative:device-types-rtc-device-device-operation-alarm-operation-alarm-notifications>`

(sec:conformance-device-conformance)=
## Clause 28: Device Conformance

A device MUST conform to the following normative statements:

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
### Clause 29: PCI Device Conformance

A PCI device MUST conform to the following normative statements:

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
### Clause 30: MMIO Device Conformance

An MMIO device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout>`

(sec:conformance-device-conformance-channel-i-o-device-conformance)=
### Clause 31: Channel I/O Device Conformance

A Channel I/O device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-basic-concepts>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-communicating-status-information>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-setting-up-two-stage-queue-indicators>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-notification-via-adapter-i-o-interrupts>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-guest-host-notification>`

- {numref}`{number} {name} <devicenormative:virtio-transport-options-virtio-over-channel-i-o-device-operation-resetting-devices>`

(sec:conformance-device-conformance-network-device-conformance)=
### Clause 32: Network Device Conformance

A network device MUST conform to the following normative statements:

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
### Clause 33: Block Device Conformance

A block device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-block-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-block-device-device-operation>`

(sec:conformance-device-conformance-console-device-conformance)=
### Clause 34: Console Device Conformance

A console device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-console-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-console-device-device-operation-multiport-device-operation>`

(sec:conformance-device-conformance-entropy-device-conformance)=
### Clause 35: Entropy Device Conformance

An entropy device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-entropy-device-device-operation>`

(sec:conformance-device-conformance-traditional-memory-balloon-device-conformance)=
### Clause 36: Traditional Memory Balloon Device Conformance

A traditional memory balloon device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-feature-bits>`

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-device-operation>`

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-device-operation-memory-statistics>`

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-device-operation-free-page-hinting>`

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-device-operation-page-poison>`

- {numref}`{number} {name} <devicenormative:device-types-memory-balloon-device-device-operation-free-page-reporting>`

(sec:conformance-device-conformance-scsi-host-device-conformance)=
### Clause 37: SCSI Host Device Conformance

An SCSI host device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-scsi-host-device-device-configuration-layout>`

- {numref}`{number} {name} <devicenormative:device-types-scsi-host-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-scsi-host-device-device-operation-device-operation-request-queues>`

- {numref}`{number} {name} <devicenormative:device-types-scsi-host-device-device-operation-device-operation-eventq>`

(sec:conformance-device-conformance-gpu-device-conformance)=
### Clause 38: GPU Device Conformance

A GPU device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-gpu-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-gpu-device-device-operation-device-operation-command-lifecycle-and-fencing>`

(sec:conformance-device-conformance-input-device-conformance)=
### Clause 39: Input Device Conformance

An input device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-input-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-input-device-device-operation>`

(sec:conformance-device-conformance-crypto-device-conformance)=
### Clause 40: Crypto Device Conformance

A Crypto device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-configuration-layout>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-create-session>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-destroy-session>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-hash-service-operation>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-mac-service-operation>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-symmetric-algorithms-operation>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-aead-service-operation>`

- {numref}`{number} {name} <devicenormative:device-types-crypto-device-device-operation-ipsec-service-operation>`

(sec:conformance-device-conformance-socket-device-conformance)=
### Clause 41: Socket Device Conformance

A socket device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-socket-device-feature-bits>`

- {numref}`{number} {name} <devicenormative:device-types-socket-device-device-operation-buffer-space-management>`

- {numref}`{number} {name} <devicenormative:device-types-socket-device-device-operation-receive-and-transmit>`

(sec:conformance-device-conformance-file-system-device-conformance)=
### Clause 42: File System Device Conformance

A file system device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-file-system-device-device-configuration-layout>`

- {numref}`{number} {name} <devicenormative:device-types-file-system-device-device-operation-device-operation-high-priority-queue>`

- {numref}`{number} {name} <devicenormative:device-types-file-system-device-device-operation-device-operation-dax-window>`

(sec:conformance-device-conformance-rpmb-device-conformance)=
### Clause 43: RPMB Device Conformance

An RPMB device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation-device-operation-program-key>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation-device-operation-get-write-counter>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation-device-operation-data-write>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation-device-operation-data-read>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation-device-operation-result-read>`

- {numref}`{number} {name} <devicenormative:device-types-rpmb-device-device-operation>`

(sec:conformance-device-conformance-iommu-device-conformance)=
### Clause 44: IOMMU Device Conformance

An IOMMU device MUST conform to the following normative statements:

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
### Clause 45: Sound Device Conformance

A sound device MUST conform to the following normative statements:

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
### Clause 46: Memory Device Conformance

A memory device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-configuration-layout>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-operation>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-operation-plug-request>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-operation-unplug-request>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-operation-unplug-all-request>`

- {numref}`{number} {name} <devicenormative:device-types-memory-device-device-operation-state-request>`

(sec:conformance-device-conformance-i2c-adapter-device-conformance)=
### Clause 47: I2C Adapter Device Conformance

An I2C Adapter device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-i2c-adapter-device-device-operation>`

(sec:conformance-device-conformance-scmi-device-conformance)=
### Clause 48: SCMI Device Conformance

An SCMI device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-scmi-device-feature-bits>`

- {numref}`{number} {name} <devicenormative:device-types-scmi-device-device-operation-cmdq-operation>`

- {numref}`{number} {name} <devicenormative:device-types-scmi-device-device-operation-eventq-operation>`

- {numref}`{number} {name} <devicenormative:device-types-scmi-device-device-operation-shared-memory-operation>`

(sec:conformance-device-conformance-gpio-device-conformance)=
### Clause 49: GPIO Device Conformance

A General Purpose Input/Output (GPIO) device MUST conform to the following
normative statements:

- {numref}`{number} {name} <devicenormative:device-types-gpio-device-requestq-operation>`

- {numref}`{number} {name} <devicenormative:device-types-gpio-device-eventq-operation>`

(sec:conformance-device-conformance-pmem-device-conformance)=
### Clause 50: PMEM Device Conformance

A PMEM device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-pmem-device-device-initialization>`

- {numref}`{number} {name} <devicenormative:device-types-pmem-device-device-operation-virtqueue-flush>`

- {numref}`{number} {name} <devicenormative:device-types-pmem-device-device-operation-virtqueue-return>`

(sec:conformance-device-conformance-can-device-conformance)=
### Clause 51: CAN Device Conformance

A CAN device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-can-device-device-operation-can-message-transmission>`

(sec:conformance-device-conformance-spi-controller-device-conformance)=
### Clause 52: SPI Controller Device Conformance

An SPI Controller device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-spi-controller-device-device-operation>`

(sec:conformance-device-conformance-media-device-conformance)=
### Clause 53: Media Device Conformance

A Media device MUST conform to the following normative statements:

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
### Clause 54: RTC Device Conformance

An RTC device MUST conform to the following normative statements:

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-feature-bits>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation-control-requests>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation-read-requests>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation-alarm-operation>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation-alarm-operation-alarm-control-requests>`

- {numref}`{number} {name} <devicenormative:device-types-rtc-device-device-operation-alarm-operation-alarm-notifications>`

(sec:conformance-legacy-interface-transitional-device-and-transitional-driver-conformance)=
## Clause 55: Legacy Interface: Transitional Device and Transitional Driver Conformance

A conformant implementation MUST be either transitional or
non-transitional, see {numref}`{number} <intro:legacy-interface-terminology>`.

An implementation MAY choose to implement OPTIONAL support for the
legacy interface, including support for legacy drivers
or devices, by conforming to all of the MUST or
REQUIRED level requirements for the legacy interface
for the transitional devices and drivers.

The requirements for the legacy interface for transitional implementations
are located in sections named “Legacy Interface” listed below:

- Section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-feature-bits-legacy-interface-a-note-on-feature-bits>`

- Section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-configuration-space-legacy-interface-a-note-on-configuration-space-endian-ness>`

- Section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-configuration-space-legacy-interface-device-configuration-space>`

- Section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout>`

- Section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-endianness>`

- Section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing-legacy-interface-message-framing>`

- Section {numref}`{number} {name} <devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface>`

- Section {numref}`{number} {name} <drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface>`

- Section {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization-legacy-interface-device-initialization>`

- Section {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery-legacy-interfaces-a-note-on-pci-device-discovery>`

- Section {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-legacy-interfaces-a-note-on-pci-device-layout>`

- Section {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-virtio-device-configuration-layout-detection-legacy-interface-a-note-on-device-layout-detection>`

- Section {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-device-initialization-virtqueue-configuration-legacy-interface-a-note-on-virtqueue-configuration>`

- Section {numref}`{number} <sec:virtio-transport-options-virtio-over-mmio-legacy-interface>`

- Section {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-the-virtio-revision-legacy-interfaces-a-note-on-setting-the-virtio-revision>`

- Section {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-configuring-a-virtqueue-legacy-interface-a-note-on-configuring-a-virtqueue>`

- Section {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-operation-host-guest-notification-legacy-interfaces-a-note-on-host-guest-notification>`

- Section {numref}`{number} <sec:virtio-transport-options-virtio-over-channel-i-o-device-initialization-setting-up-indicators-legacy-interfaces-a-note-on-setting-up-indicators>`

- Section {numref}`{number} <sec:device-types-network-device-feature-bits-legacy-interface-feature-bits>`

- Section {numref}`{number} <sec:device-types-network-device-device-configuration-layout-legacy-interface-device-configuration-layout>`

- Section {numref}`{number} <sec:device-types-network-device-device-operation-legacy-interface-device-operation>`

- Section {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering-legacy-interface-setting-mac-address-filtering>`

- Section {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-vlan-filtering-legacy-interface-vlan-filtering>`

- Section {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode-legacy-interface-automatic-receive-steering-in-multiqueue-mode>`

- Section {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration-setting-offloads-state-legacy-interface-setting-offloads-state>`

- Section {numref}`{number} <sec:device-types-block-device-feature-bits-legacy-interface-feature-bits>`

- Section {numref}`{number} <sec:device-types-block-device-device-configuration-layout-legacy-interface-device-configuration-layout>`

- Section {numref}`{number} <sec:device-types-block-device-device-initialization-legacy-interface-device-initialization>`

- Section {numref}`{number} <sec:device-types-block-device-device-operation-legacy-interface-device-operation>`

- Section {numref}`{number} <sec:device-types-console-device-device-configuration-layout-legacy-interface-device-configuration-layout>`

- Section {numref}`{number} <sec:device-types-console-device-device-operation-legacy-interface-device-operation>`

- Section {numref}`{number} <sec:device-types-memory-balloon-device-feature-bits-legacy-interface-feature-bits>`

- Section {numref}`{number} <sec:device-types-memory-balloon-device-device-operation-legacy-interface-device-operation>`

- Section {numref}`{number} <sec:device-types-memory-balloon-device-device-operation-memory-statistics-legacy-interface-memory-statistics>`

- Section {numref}`{number} <sec:device-types-scsi-host-device-device-configuration-layout-legacy-interface-device-configuration-layout>`

- Section {numref}`{number} <sec:device-types-scsi-host-device-device-operation-legacy-interface-device-operation>`

- Section {numref}`{number} <sec:device-types-scsi-host-device-device-operation-device-operation-request-queues-legacy-interface-device-operation-request-queues>`

- Section {numref}`{number} <sec:device-types-scsi-host-device-device-operation-device-operation-controlq-legacy-interface-device-operation-controlq>`

- Section {numref}`{number} <sec:device-types-scsi-host-device-device-operation-device-operation-eventq-legacy-interface-device-operation-eventq>`

- Section {numref}`{number} <sec:reserved-feature-bits-legacy-interface-reserved-feature-bits>`

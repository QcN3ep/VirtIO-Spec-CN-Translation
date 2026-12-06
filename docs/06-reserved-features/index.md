(sec:reserved-feature-bits)=
# Reserved Feature Bits

Currently these device-independent feature bits are defined:

VIRTIO_F_INDIRECT_DESC (28)
: Negotiating this feature indicates
    that the driver can use descriptors with the VIRTQ_DESC_F_INDIRECT
    flag set, as described in {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors>` and {numref}`{number} {name} <sec:packed-virtqueues-indirect-flag-scatter-gather-support>`.

VIRTIO_F_EVENT_IDX(29)
: This feature enables the `used_event`
    and the `avail_event` fields as described in
  {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression>`, {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring>` and {numref}`{number} <sec:packed-virtqueues-driver-and-device-event-suppression>`.

VIRTIO_F_VERSION_1(32)
: This indicates compliance with this
      specification, giving a simple way to detect legacy devices or drivers.

VIRTIO_F_ACCESS_PLATFORM(33)
: This feature indicates that
    the device can be used on a platform where device access to data
    in memory is limited and/or translated. E.g. this is the case if the device can be located
    behind an IOMMU that translates bus addresses from the device into physical
    addresses in memory, if the device can be limited to only access
    certain memory addresses or if special commands such as
    a cache flush can be needed to synchronise data in memory with
    the device. Whether accesses are actually limited or translated
    is described by platform-specific means.
    If this feature bit is set to 0, then the device
    has same access to memory addresses supplied to it as the
    driver has.
    In particular, the device will always use physical addresses
    matching addresses used by the driver (typically meaning
    physical addresses used by the CPU)
    and not translated further, and can access any address supplied to it by
    the driver. When clear, this overrides any platform-specific description of
    whether device access is limited or translated in any way, e.g.
    whether an IOMMU may be present.

VIRTIO_F_RING_PACKED(34)
: This feature indicates
    support for the packed virtqueue layout as described in
    {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-packed-virtqueues>`.

VIRTIO_F_IN_ORDER(35)
: This feature indicates
    that all buffers are used by the device in the same
    order in which they have been made available.

VIRTIO_F_ORDER_PLATFORM(36)
: This feature indicates
    that memory accesses by the driver and the device are ordered
    in a way described by the platform.

    If this feature bit is negotiated, the ordering in effect for any
    memory accesses by the driver that need to be ordered in a specific way
    with respect to accesses by the device is the one suitable for devices
    described by the platform. This implies that the driver needs to use
    memory barriers suitable for devices described by the platform; e.g.
    for the PCI transport in the case of hardware PCI devices.

    If this feature bit is not negotiated, then the device
    and driver are assumed to be implemented in software, that is
    they can be assumed to run on identical CPUs
    in an SMP configuration.
    Thus a weaker form of memory barriers is sufficient
    to yield better performance.

VIRTIO_F_SR_IOV(37)
: This feature indicates that
    the device supports Single Root I/O Virtualization.
    Currently only PCI devices support this feature.

VIRTIO_F_NOTIFICATION_DATA(38)
: This feature indicates
    that the driver passes extra data (besides identifying the virtqueue)
    in its device notifications.
    See {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`.

VIRTIO_F_NOTIF_CONFIG_DATA(39)
: This feature indicates that the driver
    uses the data provided by the device as a virtqueue identifier in available
    buffer notifications.
    As mentioned in section {numref}`{number} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`, when the
    driver is required to send an available buffer notification to the device, it
    sends the virtqueue index to be notified. The method of delivering
    notifications is transport specific.
    With the PCI transport, the device can optionally provide a per-virtqueue value
    for the driver to use in driver notifications, instead of the virtqueue index.
    Some devices may benefit from this flexibility by providing, for example,
    an internal virtqueue identifier, or an internal offset related to the
    virtqueue index.

    This feature indicates the availability of such value. The definition of the
    data to be provided in driver notification and the delivery method is
    transport specific.
    For more details about driver notifications over PCI see {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-specific-initialization-and-device-operation-available-buffer-notifications>`.

VIRTIO_F_RING_RESET(40)
: This feature indicates
    that the driver can reset a queue individually.
    See {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`.

VIRTIO_F_ADMIN_VQ(41)
: This feature indicates that the device exposes one or more
    administration virtqueues.
    At the moment this feature is only supported for devices using
    {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-pci-bus>`
  	  as the transport and is reserved for future use for
  	  devices using other transports (see
  	  {numref}`{number} <drivernormative:basic-facilities-of-a-virtio-device-feature-bits>`
  	and
  	{numref}`{number} <devicenormative:basic-facilities-of-a-virtio-device-feature-bits>` for
  	handling features reserved for future use.

VIRTIO_F_SUSPEND(43)
: This feature indicates that the driver can
     suspend the device by set the SUSPEND bit to 1.
     See {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-status-field>`.

(drivernormative:reserved-feature-bits)=
```{rst-class} virtio-normative virtio-driver-normative
```
## Driver Requirements: Reserved Feature Bits

A driver MUST accept VIRTIO_F_VERSION_1 if it is offered.  A driver
MAY fail to operate further if VIRTIO_F_VERSION_1 is not offered.

A driver SHOULD accept VIRTIO_F_ACCESS_PLATFORM if it is offered, and it MUST
then either disable the IOMMU or configure the IOMMU to translate bus addresses
passed to the device into physical addresses in memory.  If
VIRTIO_F_ACCESS_PLATFORM is not offered, then a driver MUST pass only physical
addresses to the device.

A driver SHOULD accept VIRTIO_F_RING_PACKED if it is offered.

A driver SHOULD accept VIRTIO_F_ORDER_PLATFORM if it is offered.
If VIRTIO_F_ORDER_PLATFORM has been negotiated, a driver MUST use
the barriers suitable for hardware devices.

If VIRTIO_F_SR_IOV has been negotiated, a driver MAY enable
virtual functions through the device's PCI SR-IOV capability
structure.  A driver MUST NOT negotiate VIRTIO_F_SR_IOV if
the device does not have a PCI SR-IOV capability structure
or is not a PCI device.  A driver MUST negotiate
VIRTIO_F_SR_IOV and complete the feature negotiation
(including checking the FEATURES_OK `device status`
bit) before enabling virtual functions through the device's
PCI SR-IOV capability structure.  After once successfully
negotiating VIRTIO_F_SR_IOV, the driver MAY enable virtual
functions through the device's PCI SR-IOV capability
structure even if the device or the system has been fully
or partially reset, and even without re-negotiating
VIRTIO_F_SR_IOV after the reset.

A driver SHOULD accept VIRTIO_F_NOTIF_CONFIG_DATA if it is offered.

(devicenormative:reserved-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
## Device Requirements: Reserved Feature Bits

A device MUST offer VIRTIO_F_VERSION_1.  A device MAY fail to operate further
if VIRTIO_F_VERSION_1 is not accepted.

A device SHOULD offer VIRTIO_F_ACCESS_PLATFORM if its access to
memory is through bus addresses distinct from and translated
by the platform to physical addresses used by the driver, and/or
if it can only access certain memory addresses with said access
specified and/or granted by the platform.
A device MAY fail to operate further if VIRTIO_F_ACCESS_PLATFORM is not
accepted.

If VIRTIO_F_IN_ORDER has been negotiated, a device MUST use
buffers in the same order in which they have been available.

A device MAY fail to operate further if
VIRTIO_F_ORDER_PLATFORM is offered but not accepted.
A device MAY operate in a slower emulation mode if
VIRTIO_F_ORDER_PLATFORM is offered but not accepted.

It is RECOMMENDED that an add-in card based PCI device
offers both VIRTIO_F_ACCESS_PLATFORM and
VIRTIO_F_ORDER_PLATFORM for maximum portability.

A device SHOULD offer VIRTIO_F_SR_IOV if it is a PCI device
and presents a PCI SR-IOV capability structure, otherwise
it MUST NOT offer VIRTIO_F_SR_IOV.

(sec:reserved-feature-bits-legacy-interface-reserved-feature-bits)=
## Legacy Interface: Reserved Feature Bits

Transitional devices MAY offer the following:

VIRTIO_F_NOTIFY_ON_EMPTY (24)
: If this feature
    has been negotiated by driver, the device MUST issue
    a used buffer notification if the device runs
    out of available descriptors on a virtqueue, even though
    notifications are suppressed using the VIRTQ_AVAIL_F_NO_INTERRUPT
    flag or the `used_event` field.

  ::::{note}
  An example of a driver using this feature is the legacy
    networking driver: it doesn't need to know every time a packet
    is transmitted, but it does need to free the transmitted
    packets a finite time after they are transmitted. It can avoid
    using a timer if the device notifies it when all the packets
    are transmitted.
  ::::

Transitional devices MUST offer, and if offered by the device
transitional drivers MUST accept the following:

VIRTIO_F_ANY_LAYOUT (27)
: This feature indicates that the device
    accepts arbitrary descriptor layouts, as described in Section
    {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing-legacy-interface-message-framing>`.

UNUSED (30)
: Bit 30 is used by qemu's implementation to check
    for experimental early versions of virtio which did not perform
    correct feature negotiation, and SHOULD NOT be negotiated.

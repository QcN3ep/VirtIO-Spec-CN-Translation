(sec:virtio-transport-options-virtio-over-mmio)=
# Virtio Over MMIO

Virtual environments without PCI support (a common situation in
embedded devices models) might use simple memory mapped device
(“virtio-mmio”) instead of the PCI device.

The memory mapped virtio device behaviour is based on the PCI
device specification. Therefore most operations including device
initialization, queues configuration and buffer transfers are
nearly identical. Existing differences are described in the
following sections.

(sec:virtio-transport-options-virtio-over-mmio-mmio-device-discovery)=
## MMIO Device Discovery

Unlike PCI, MMIO provides no generic device discovery mechanism.  For each
device, the guest OS will need to know the location of the registers
and interrupt(s) used.  The suggested binding for systems using
flattened device trees is shown in this example:

```dts
// EXAMPLE: virtio_block device taking 512 bytes at 0x1e000, interrupt 42.
virtio_block@1e000 {
        compatible = "virtio,mmio";
        reg = <0x1e000 0x200>;
        interrupts = <42>;
}
```

(sec:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout)=
## MMIO Device Register Layout

MMIO virtio devices provide a set of memory mapped control
registers followed by a device-specific configuration space,
described in the table {numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout`.

All register values are organized as Little Endian.

(tab:virtio-trasport-options-virtio-over-mmio-mmio-device-register-layout)=
::::{list-table} MMIO Device Register Layout
:name: tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout
:header-rows: 1

* - Name
  - Offset from base
  - Direction
  - Function / Description
* - `MagicValue`
  - `0x000`
  - R
  - **Magic value**

        0x74726976
        (a Little Endian equivalent of the “virt” string).
* - `Version`
  - `0x004`
  - R
  - **Device version number**

        0x2.

    ::::{note}
    Legacy devices (see {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-mmio-legacy-interface>`) used 0x1.
    ::::
* - `DeviceID`
  - `0x008`
  - R
  - **Virtio Subsystem Device ID**

        See {numref}`{number} {name} <sec:device-types>` for possible values.
        Value zero (0x0) is used to
        define a system memory map with placeholder devices at static,
        well known addresses, assigning functions to them depending
        on user's needs.
* - `VendorID`
  - `0x00c`
  - R
  - **Virtio Subsystem Vendor ID**
* - `DeviceFeatures`
  - `0x010`
  - R
  - **Flags representing features the device supports**

        Reading from this register returns 32 consecutive flag bits,
        the least significant bit depending on the last value written to
        `DeviceFeaturesSel`. Access to this register returns
        bits `DeviceFeaturesSel`*32 to (`DeviceFeaturesSel`*32)+31, eg.
        feature bits 0 to 31 if `DeviceFeaturesSel` is set to 0 and
        features bits 32 to 63 if `DeviceFeaturesSel` is set to 1.
        Also see {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-feature-bits>`.
* - `DeviceFeaturesSel`
  - `0x014`
  - W
  - **Device (host) features word selection.**

        Writing to this register selects a set of 32 device feature bits
        accessible by reading from `DeviceFeatures`.
* - `DriverFeatures`
  - `0x020`
  - W
  - **Flags representing device features understood and activated by the driver**

        Writing to this register sets 32 consecutive flag bits, the least significant
        bit depending on the last value written to `DriverFeaturesSel`.
         Access to this register sets bits `DriverFeaturesSel`*32
        to (`DriverFeaturesSel`*32)+31, eg. feature bits 0 to 31 if
        `DriverFeaturesSel` is set to 0 and features bits 32 to 63 if
        `DriverFeaturesSel` is set to 1. Also see {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-feature-bits>`.
* - `DriverFeaturesSel`
  - `0x024`
  - W
  - **Activated (guest) features word selection**

        Writing to this register selects a set of 32 activated feature
        bits accessible by writing to `DriverFeatures`.
* - `QueueSel`
  - `0x030`
  - W
  - **Virtqueue index**

        Writing to this register selects the virtqueue that the
        following operations on `QueueSizeMax`,
        `QueueSize`, `QueueReady`,
        `QueueDescLow`, `QueueDescHigh`, `QueueDriverlLow`, `QueueDriverHigh`,
        `QueueDeviceLow`, `QueueDeviceHigh` and `QueueReset` apply to.
* - `QueueSizeMax`
  - `0x034`
  - R
  - **Maximum virtqueue size**

        Reading from the register returns the maximum size (number of
        elements) of the queue the device is ready to process or
        zero (0x0) if the queue is not available. This applies to the
        queue selected by writing to `QueueSel`.

    ::::{note}
    `QueueSizeMax` was previously known as `QueueNumMax`.
    ::::
* - `QueueSize`
  - `0x038`
  - W
  - **Virtqueue size**

        Queue size is the number of elements in the queue.
        Writing to this register notifies the device what size of the
        queue the driver will use. This applies to the queue selected by
        writing to `QueueSel`.

    ::::{note}
    `QueueSize` was previously known as `QueueNum`.
    ::::
* - `QueueReady`
  - `0x044`
  - RW
  - **Virtqueue ready bit**

        Writing one (0x1) to this register notifies the device that it can
        execute requests from this virtqueue. Reading from this register
        returns the last value written to it. Both read and write
        accesses apply to the queue selected by writing to `QueueSel`.
* - `QueueNotify`
  - `0x050`
  - W
  - **Queue notifier**

        Writing a value to this register notifies the device that
        there are new buffers to process in a queue.

        When VIRTIO_F_NOTIFICATION_DATA has not been negotiated,
        the value written is the queue index.

        When VIRTIO_F_NOTIFICATION_DATA has been negotiated,
        the `Notification data` value has the following format:

    ```{literalinclude} ../code/notifications-le.c
    :language: c
    ```

        See {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`
        for the definition of the components.
* - `InterruptStatus`
  - `0x60`
  - R
  - **Interrupt status**

        Reading from this register returns a bit mask of events that
        caused the device interrupt to be asserted.
        The following events are possible:

    Used Buffer Notification
    \: - bit 0 - the interrupt was asserted
              because the device has used a buffer
              in at least one of the active virtqueues.

    Configuration Change Notification
    \: - bit 1 - the interrupt was
              asserted because the configuration of the device has changed.
* - `InterruptACK`
  - `0x064`
  - W
  - **Interrupt acknowledge**

        Writing a value with bits set as defined in `InterruptStatus`
        to this register notifies the device that events causing
        the interrupt have been handled.
* - `Status`
  - `0x070`
  - RW
  - **Device status**

        Reading from this register returns the current device status
        flags.
        Writing non-zero values to this register sets the status flags,
        indicating the driver progress. Writing zero (0x0) to this
        register triggers a device reset.
        See also p. {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization>`.
* - `QueueDescLow`

     `QueueDescHigh`
  - `0x080`

     `0x084`
  - W
  - **Virtqueue's Descriptor Area 64 bit long physical address**

        Writing to these two registers (lower 32 bits of the address
        to `QueueDescLow`, higher 32 bits to `QueueDescHigh`) notifies
        the device about location of the Descriptor Area of the queue
        selected by writing to `QueueSel` register.
* - `QueueDriverLow`

     `QueueDriverHigh`
  - `0x090`

     `0x094`
  - W
  - **Virtqueue's Driver Area 64 bit long physical address**

        Writing to these two registers (lower 32 bits of the address
        to `QueueDriverLow`, higher 32 bits to `QueueDriverHigh`) notifies
        the device about location of the Driver Area of the queue
        selected by writing to `QueueSel`.
* - `QueueDeviceLow`

     `QueueDeviceHigh`
  - `0x0a0`

     `0x0a4`
  - W
  - **Virtqueue's Device Area 64 bit long physical address**

        Writing to these two registers (lower 32 bits of the address
        to `QueueDeviceLow`, higher 32 bits to `QueueDeviceHigh`) notifies
        the device about location of the Device Area of the queue
        selected by writing to `QueueSel`.
* - `SHMSel`
  - `0x0ac`
  - W
  - **Shared memory id**

        Writing to this register selects the shared memory region {numref}`{number} <sec:basic-facilities-of-a-virtio-device-shared-memory-regions>`
        following operations on `SHMLenLow`, `SHMLenHigh`,
        `SHMBaseLow` and `SHMBaseHigh` apply to.
* - `SHMLenLow`

     `SHMLenHigh`
  - `0x0b0`

     `0x0b4`
  - R
  - **Shared memory region 64 bit long length**

        These registers return the length of the shared memory
        region in bytes, as defined by the device for the region selected by
        the `SHMSel` register.  The lower 32 bits of the length
        are read from `SHMLenLow` and the higher 32 bits from
        `SHMLenHigh`.  Reading from a non-existent
        region (i.e. where the ID written to `SHMSel` is unused)
        results in a length of -1.
* - `SHMBaseLow`

     `SHMBaseHigh`
  - `0x0b8`

     `0x0bc`
  - R
  - **Shared memory region 64 bit long physical address**

        The driver reads these registers to discover the base address
        of the region in physical address space.  This address is
        chosen by the device (or other part of the VMM).
        The lower 32 bits of the address are read from `SHMBaseLow`
        with the higher 32 bits from `SHMBaseHigh`.  Reading
        from a non-existent region (i.e. where the ID written to
        `SHMSel` is unused) results in a base address of
        0xffffffffffffffff.
* - `QueueReset`
  - `0x0c0`
  - RW
  - **Virtqueue reset bit**

        If VIRTIO_F_RING_RESET has been negotiated, writing one (0x1) to this
        register selectively resets the queue. Both read and write accesses
        apply to the queue selected by writing to `QueueSel`.
* - `ConfigGeneration`
  - `0x0fc`
  - R
  - **Configuration atomicity value**

        Reading from this register returns a value describing a version of the device-specific configuration space (see `Config`).
        The driver can then access the configuration space and, when finished, read `ConfigGeneration` again.
        If no part of the configuration space has changed between these two `ConfigGeneration` reads, the returned values are identical.
        If the values are different, the configuration space accesses were not atomic and the driver has to perform the operations again.
        See also {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-configuration-space>`.
* - `Config`
  - `0x100+`
  - RW
  - **Configuration space**

        Device-specific configuration space starts at the offset 0x100
        and is accessed with byte alignment. Its meaning and size
        depend on the device and the driver.
::::

(devicenormative:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: MMIO Device Register Layout

The device MUST return 0x74726976 in `MagicValue`.

The device MUST return value 0x2 in `Version`.

The device MUST present each event by setting the corresponding bit in `InterruptStatus` from the
moment it takes place, until the driver acknowledges the interrupt
by writing a corresponding bit mask to the `InterruptACK` register.  Bits which
do not represent events which took place MUST be zero.

Upon reset, the device MUST clear all bits in `InterruptStatus` and ready bits in the
`QueueReady` register for all queues in the device.

The device MUST change value returned in `ConfigGeneration` if there is any risk of a
driver seeing an inconsistent configuration state.

The device MUST NOT access virtqueue contents when `QueueReady` is zero (0x0).

If VIRTIO_F_RING_RESET has been negotiated, the device MUST present a 0 in
`QueueReset` on reset.

If VIRTIO_F_RING_RESET has been negotiated, The device MUST present a 0 in
`QueueReset` after the virtqueue is enabled with `QueueReady`.

The device MUST reset the queue when 1 is written to `QueueReset`. The
device MUST continue to present 1 in `QueueReset` as long as the queue reset
is ongoing. The device MUST present 0 in both `QueueReset` and `QueueReady`
when queue reset has completed.
(see {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`).

(drivernormative:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: MMIO Device Register Layout

The driver MUST NOT access memory locations not described in the
table {numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout`
(or, in case of the configuration space, described in the device specification),
MUST NOT write to the read-only registers (direction R) and
MUST NOT read from the write-only registers (direction W).

The driver MUST only use 32 bit wide and aligned reads and writes to access the control registers
described in table {numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout`.
For the device-specific configuration space, the driver MUST use 8 bit wide accesses for
8 bit wide fields, 16 bit wide and aligned accesses for 16 bit wide fields and 32 bit wide and
aligned accesses for 32 and 64 bit wide fields.

The driver MUST ignore a device with `MagicValue` which is not 0x74726976,
although it MAY report an error.

The driver MUST ignore a device with `Version` which is not 0x2,
although it MAY report an error.

The driver MUST ignore a device with `DeviceID` 0x0,
but MUST NOT report any error.

Before reading from `DeviceFeatures`, the driver MUST write a value to `DeviceFeaturesSel`.

Before writing to the `DriverFeatures` register, the driver MUST write a value to the `DriverFeaturesSel` register.

The driver MUST write a value to `QueueSize` which is less than
or equal to the value presented by the device in `QueueSizeMax`.

When `QueueReady` is not zero, the driver MUST NOT access
`QueueSize`, `QueueDescLow`, `QueueDescHigh`,
`QueueDriverLow`, `QueueDriverHigh`, `QueueDeviceLow`, `QueueDeviceHigh`.

To stop using the queue the driver MUST write zero (0x0) to this
`QueueReady` and MUST read the value back to ensure
synchronization.

The driver MUST ignore undefined bits in `InterruptStatus`.

The driver MUST write a value with a bit mask describing events it handled into `InterruptACK` when
it finishes handling an interrupt and MUST NOT set any of the undefined bits in the value.

If VIRTIO_F_RING_RESET has been negotiated, after the driver writes 1 to
`QueueReset` to reset the queue, the driver MUST NOT consider queue
reset to be complete until it reads back 0 in `QueueReset`. The driver
MAY re-enable the queue by writing 1 to `QueueReady` after ensuring
that other virtqueue fields have been set up correctly. The driver MAY set
driver-writeable queue configuration values to different values than those
that were used before the queue reset.
(see {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`).

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation)=
## MMIO-specific Initialization And Device Operation

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization)=
### Device Initialization

(drivernormative:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Device Initialization

The driver MUST start the device initialization by reading and
checking values from `MagicValue` and `Version`.
If both values are valid, it MUST read `DeviceID`
and if its value is zero (0x0) MUST abort initialization and
MUST NOT access any other register.

Drivers not expecting shared memory MUST NOT use the shared
memory registers.

Further initialization MUST follow the procedure described in
{numref}`{number} {name} <sec:general-initialization-and-device-operation-device-initialization>`.

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-virtqueue-configuration)=
### Virtqueue Configuration

The driver will typically initialize the virtqueue in the following way:

1. Select the queue by writing its index to `QueueSel`.

2. Check if the queue is not already in use: read `QueueReady`,
      and expect a returned value of zero (0x0).

3. Read maximum queue size (number of elements) from
      `QueueSizeMax`. If the returned value is zero (0x0) the
      queue is not available.

4. Allocate and zero the queue memory, making sure the memory
      is physically contiguous.

5. Notify the device about the queue size by writing the size to
      `QueueSize`.

6. Write physical addresses of the queue's Descriptor Area,
      Driver Area and Device Area to (respectively) the
      `QueueDescLow`/`QueueDescHigh`,
      `QueueDriverLow`/`QueueDriverHigh` and
      `QueueDeviceLow`/`QueueDeviceHigh` register pairs.

7. Write 0x1 to `QueueReady`.

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-available-buffer-notifications)=
### Available Buffer Notifications

When VIRTIO_F_NOTIFICATION_DATA has not been negotiated,
the driver sends an available buffer notification to the device by writing
the 16-bit virtqueue index
of the queue to be notified to `QueueNotify`.

When VIRTIO_F_NOTIFICATION_DATA has been negotiated,
the driver sends an available buffer notification to the device by writing
the following 32-bit value to `QueueNotify`:

```{literalinclude} ../code/notifications-le.c
:language: c
```

See {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`
for the definition of the components.

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-notifications-from-the-device)=
### Notifications From The Device

The memory mapped virtio device is using a single, dedicated
interrupt signal, which is asserted when at least one of the
bits described in the description of `InterruptStatus`
is set. This is how the device sends a used buffer notification
or a configuration change notification to the device.

(drivernormative:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-notifications-from-the-device)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Notifications From The Device

After receiving an interrupt, the driver MUST read
`InterruptStatus` to check what caused the interrupt (see the
register description).  The used buffer notification bit being set
SHOULD be interpreted as a used buffer notification for each active
virtqueue.  After the interrupt is handled, the driver MUST acknowledge
it by writing a bit mask corresponding to the handled events to the
InterruptACK register.

(sec:virtio-transport-options-virtio-over-mmio-legacy-interface)=
## Legacy interface

The legacy MMIO transport used page-based addressing, resulting
in a slightly different control register layout, the device
initialization and the virtqueue configuration procedure.

Table {numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-legacy-register-layout`
presents control registers layout, omitting
descriptions of registers which did not change their function
nor behaviour:

(tab:virtio-trasport-options-virtio-over-mmio-mmio-device-legacy-register-layout)=
::::{list-table} MMIO Device Legacy Register Layout
:name: tab:virtio-transport-options-virtio-over-mmio-mmio-device-legacy-register-layout
:header-rows: 1

* - Name
  - Offset from base
  - Direction
  - Function / Description
* - `MagicValue`
  - `0x000`
  - R
  - **Magic value**
* - `Version`
  - `0x004`
  - R
  - **Device version number**

     Legacy device returns value 0x1.
* - `DeviceID`
  - `0x008`
  - R
  - **Virtio Subsystem Device ID**
* - `VendorID`
  - `0x00c`
  - R
  - **Virtio Subsystem Vendor ID**
* - `HostFeatures`
  - `0x010`
  - R
  - **Flags representing features the device supports**
* - `HostFeaturesSel`
  - `0x014`
  - W
  - **Device (host) features word selection.**
* - `GuestFeatures`
  - `0x020`
  - W
  - **Flags representing device features understood and activated by the driver**
* - `GuestFeaturesSel`
  - `0x024`
  - W
  - **Activated (guest) features word selection**
* - `GuestPageSize`
  - `0x028`
  - W
  - **Guest page size**

        The driver writes the guest page size in bytes to the
        register during initialization, before any queues are used.
        This value should be a power of 2 and is used by the device to
        calculate the Guest address of the first queue page
        (see QueuePFN).
* - `QueueSel`
  - `0x030`
  - W
  - **Virtqueue index**

        Writing to this register selects the virtqueue that the
        following operations on the `QueueSizeMax`,
        `QueueSize`, `QueueAlign`
        and `QueuePFN` registers apply to.
* - `QueueSizeMax`
  - `0x034`
  - R
  - **Maximum virtqueue size**

        Reading from the register returns the maximum size of the queue
        the device is ready to process or zero (0x0) if the queue is not
        available. This applies to the queue selected by writing to
        `QueueSel` and is allowed only when `QueuePFN` is set to zero
        (0x0), so when the queue is not actively used.

    ::::{note}
    `QueueSizeMax` was previously known as `QueueNumMax`.
    ::::
* - `QueueSize`
  - `0x038`
  - W
  - **Virtqueue size**

        Queue size is the number of elements in the queue.
        Writing to this register notifies the device what size of the
        queue the driver will use. This applies to the queue selected by
        writing to `QueueSel`.

    ::::{note}
    `QueueSize` was previously known as `QueueNum`.
    ::::
* - `QueueAlign`
  - `0x03c`
  - W
  - **Used Ring alignment in the virtqueue**

        Writing to this register notifies the device about alignment
        boundary of the Used Ring in bytes. This value should be a power
        of 2 and applies to the queue selected by writing to `QueueSel`.
* - `QueuePFN`
  - `0x040`
  - RW
  - **Guest physical page number of the virtqueue**

        Writing to this register notifies the device about location of the
        virtqueue in the Guest's physical address space. This value
        is the index number of a page starting with the queue
        Descriptor Table. Value zero (0x0) means physical address zero
        (0x00000000) and is illegal. When the driver stops using the
        queue it writes zero (0x0) to this register.
        Reading from this register returns the currently used page
        number of the queue, therefore a value other than zero (0x0)
        means that the queue is in use.
        Both read and write accesses apply to the queue selected by
        writing to `QueueSel`.
* - `QueueNotify`
  - `0x050`
  - W
  - **Queue notifier**
* - `InterruptStatus`
  - `0x60`
  - R
  - **Interrupt status**
* - `InterruptACK`
  - `0x064`
  - W
  - **Interrupt acknowledge**
* - `Status`
  - `0x070`
  - RW
  - **Device status**

        Reading from this register returns the current device status
        flags.
        Writing non-zero values to this register sets the status flags,
        indicating the OS/driver progress. Writing zero (0x0) to this
        register triggers a device reset. The device
        sets `QueuePFN` to zero (0x0) for all queues in the device.
        Also see {numref}`{number} {name} <sec:general-initialization-and-device-operation-device-initialization>`.
* - `Config`
  - `0x100+`
  - RW
  - **Configuration space**
::::

The virtqueue page size is defined by writing to `GuestPageSize`,
as written by the guest. The driver does this before the
virtqueues are configured.

The virtqueue layout follows
p. {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout>`,
with the alignment defined in `QueueAlign`.

The virtqueue is configured as follows:

1. Select the queue by writing its index to `QueueSel`.

2. Check if the queue is not already in use: read `QueuePFN`,
      expecting a returned value of zero (0x0).

3. Read maximum queue size (number of elements) from
      `QueueSizeMax`. If the returned value is zero (0x0) the
      queue is not available.

4. Allocate and zero the queue pages in contiguous virtual
      memory, aligning the Used Ring to an optimal boundary (usually
      page size). The driver should choose a queue size smaller than or
      equal to `QueueSizeMax`.

5. Notify the device about the queue size by writing the size to
      `QueueSize`.

6. Notify the device about the used alignment by writing its value
      in bytes to `QueueAlign`.

7. Write the physical number of the first page of the queue to
      the `QueuePFN` register.

Notification mechanisms did not change.

(sec:virtio-transport-options-virtio-over-mmio-features-reserved-for-future-use)=
## Features reserved for future use

Devices and drivers utilizing Virtio Over MMIO
do not support the following features:

- VIRTIO_F_ADMIN_VQ

These features are reserved for future use.

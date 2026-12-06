(sec:basic-facilities-of-a-virtio-device-device-configuration-space)=
# Device Configuration Space

Device configuration space is generally used for rarely-changing or
initialization-time parameters.  Where configuration fields are
optional, their existence is indicated by feature bits: Future
versions of this specification will likely extend the device
configuration space by adding extra fields at the tail.

::::{note}
The device configuration space uses the little-endian format
for multi-byte fields.
::::

Each transport also provides a generation count for the device configuration
space, which will change whenever there is a possibility that two
accesses to the device configuration space can see different versions of that
space.

(drivernormative:basic-facilities-of-a-virtio-device-device-configuration-space)=
```{rst-class} virtio-normative virtio-driver-normative
```
## Driver Requirements: Device Configuration Space

Drivers MUST NOT assume reads from
fields greater than 32 bits wide are atomic, nor are reads from
multiple fields: drivers SHOULD read device configuration space fields like so:

```c
u32 before, after;
do {
        before = get_config_generation(device);
        // read config entry/entries.
        after = get_config_generation(device);
} while (after != before);
```

For optional configuration space fields, the driver MUST check that the
corresponding feature is offered before accessing that part of the configuration
space.

::::{note}
See section {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>` for details on feature negotiation.
::::

Drivers MUST
NOT limit structure size and device configuration space size.  Instead,
drivers SHOULD only check that device configuration space is *large enough* to
contain the fields necessary for device operation.

::::{note}
For example, if the specification states that device configuration
space 'includes a single 8-bit field' drivers should understand this to mean that
the device configuration space might also include an arbitrary amount of
tail padding, and accept any device configuration space size equal to or
greater than the specified 8-bit size.
::::

(devicenormative:basic-facilities-of-a-virtio-device-device-configuration-space)=
```{rst-class} virtio-normative virtio-device-normative
```
## Device Requirements: Device Configuration Space

The device MUST allow reading of any device-specific configuration
field before FEATURES_OK is set by the driver.  This includes fields which are
conditional on feature bits, as long as those feature bits are offered
by the device.

(sec:basic-facilities-of-a-virtio-device-device-configuration-space-legacy-interface-a-note-on-configuration-space-endian-ness)=
## Legacy Interface: A Note on Device Configuration Space endian-ness

Note that for legacy interfaces, device configuration space is generally the
guest's native endian, rather than PCI's little-endian.
The correct endian-ness is documented for each device.

(sec:basic-facilities-of-a-virtio-device-device-configuration-space-legacy-interface-device-configuration-space)=
## Legacy Interface: Device Configuration Space

Legacy devices did not have a configuration generation field, thus are
susceptible to race conditions if configuration is updated.  This
affects the block `capacity` (see {numref}`{number} <sec:device-types-block-device-device-configuration-layout>`) and
network `mac` (see {numref}`{number} <sec:device-types-network-device-device-configuration-layout>`) fields;
when using the legacy interface, drivers SHOULD
read these fields multiple times until two reads generate a consistent
result.

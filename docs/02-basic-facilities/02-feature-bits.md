(sec:basic-facilities-of-a-virtio-device-feature-bits)=
# Feature Bits

Each virtio device offers all the features it understands.  During
device initialization, the driver reads this and tells the device the
subset that it accepts.  The only way to renegotiate is to reset
the device.

This allows for forwards and backwards compatibility: if the device is
enhanced with a new feature bit, older drivers will not write that
feature bit back to the device.  Similarly, if a driver is enhanced with a feature
that the device doesn't support, it see the new feature is not offered.

Feature bits are allocated as follows:

0 to 23, 41, 42 and 50 to 127
: Feature bits for the specific device type

24 to 40, and 43
: Feature bits reserved for extensions to the queue and
    feature negotiation mechanisms, see {numref}`{number} <sec:reserved-feature-bits>`

44 to 49, and 128 and above
: Feature bits reserved for future extensions.

::::{note}
For example, feature bit 0 for a network device (i.e.
Device ID 1) indicates that the device supports checksumming of
packets.
::::

In particular, new fields in the device configuration space are
indicated by offering a new feature bit.

To keep the feature negotiation mechanism extensible, it is
important that devices do not offer any feature bits that
they would not be able to handle if the driver accepted them
(even though drivers are not supposed to accept any unspecified,
reserved, or unsupported features even if offered, according to
the specification.) Likewise, it is important that drivers do
not accept feature bits they do not know how to handle (even
though devices are not supposed to offer any unspecified,
reserved, or unsupported features in the first place,
according to the specification.) The preferred
way for handling reserved and unexpected features is that the
driver ignores them.

In particular, this is
especially important for features limited to specific transports,
as enabling these for more transports in future versions of the
specification is highly likely to require changing the behaviour
from drivers and devices.  Drivers and devices supporting
multiple transports need to carefully maintain per-transport
lists of allowed features.

(drivernormative:basic-facilities-of-a-virtio-device-feature-bits)=
```{rst-class} virtio-normative virtio-driver-normative
```
## Driver Requirements: Feature Bits

The driver MUST NOT accept a feature which the device did not offer,
and MUST NOT accept a feature which requires another feature which was
not accepted.

The driver MUST validate the feature bits offered by the device.
The driver MUST ignore and MUST NOT accept any feature bit that is

- not described in this specification,

- marked as reserved,

- not supported for the specific transport,

- not defined for the device type.

The driver SHOULD go into backwards compatibility mode
if the device does not offer a feature it understands, otherwise MUST
set the FAILED `device status` bit and cease initialization.

By contrast, the driver MUST NOT fail solely because a feature
it does not understand has been offered by the device.

(devicenormative:basic-facilities-of-a-virtio-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
## Device Requirements: Feature Bits

The device MUST NOT offer a feature which requires another feature
which was not offered.  The device SHOULD accept any valid subset
of features the driver accepts, otherwise it MUST fail to set the
FEATURES_OK `device status` bit when the driver writes it.

The device MUST NOT offer feature bits corresponding to features
it would not support if accepted by the driver (even if the
driver is prohibited from accepting the feature bits by the
specification); for the sake of clarity, this refers to feature
bits not described in this specification, reserved feature bits
and feature bits reserved or not supported for the specific
transport or the specific device type, but this does not preclude
devices written to a future version of this specification from
offering such feature bits should such a specification have a
provision for devices to support the corresponding features.

If a device has successfully negotiated a set of features
at least once (by accepting the FEATURES_OK `device status` bit during device initialization), then it SHOULD
NOT fail re-negotiation of the same set of features after
a device or system reset.  Failure to do so would interfere
with resuming from suspend and error recovery.

(sec:basic-facilities-of-a-virtio-device-feature-bits-legacy-interface-a-note-on-feature-bits)=
## Legacy Interface: A Note on Feature Bits

Transitional Drivers MUST detect Legacy Devices by detecting that
the feature bit VIRTIO_F_VERSION_1 is not offered.
Transitional devices MUST detect Legacy drivers by detecting that
VIRTIO_F_VERSION_1 has not been acknowledged by the driver.

In this case device is used through the legacy interface.

Legacy interface support is OPTIONAL.
Thus, both transitional and non-transitional devices and
drivers are compliant with this specification.

Requirements pertaining to transitional devices and drivers
is contained in sections named 'Legacy Interface' like this one.

When device is used through the legacy interface, transitional
devices and transitional drivers MUST operate according to the
requirements documented within these legacy interface sections.
Specification text within these sections generally does not apply
to non-transitional devices.

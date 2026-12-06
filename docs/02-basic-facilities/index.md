(sec:basic-facilities-of-a-virtio-device)=
# Basic Facilities of a Virtio Device

A virtio device is discovered and identified by a bus-specific method
(see the bus specific sections: {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-pci-bus>`,
{numref}`{number} {name} <sec:virtio-transport-options-virtio-over-mmio>` and {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-channel-i-o>`).  Each
device consists of the following parts:

- Device status field

- Feature bits

- Notifications

- Device Configuration space

- One or more virtqueues

```{toctree}
:maxdepth: 1

01-device-status
02-feature-bits
03-notifications
04-device-reset
05-device-config
06-virtqueues
07-split-virtqueues
08-packed-virtqueues
09-driver-notifications
10-shared-memory
11-exporting-objects
12-device-groups
13-admin-virtqueues
14-device-parts
```

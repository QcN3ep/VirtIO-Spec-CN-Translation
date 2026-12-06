(sec:device-types-network-device)=
# Network Device

The virtio network device is a virtual network interface controller.
It consists of a virtual Ethernet link which connects the device
to the Ethernet network. The device has transmit and receive
queues. The driver adds empty buffers to the receive virtqueue.
The device receives incoming packets from the link; the device
places these incoming packets in the receive virtqueue buffers.
The driver adds outgoing packets to the transmit virtqueue. The device
removes these packets from the transmit virtqueue and sends them to
the link. The device may have a control virtqueue. The driver
uses the control virtqueue to dynamically manipulate various
features of the initialized device.

(sec:device-types-network-device-device-id)=
## Device ID

 1

(sec:device-types-network-device-virtqueues)=
## Virtqueues

0
: receiveq1

1
: transmitq1

...
: —

2(N-1)
: receiveqN

2(N-1)+1
: transmitqN

2N
: controlq

 N=1 if neither VIRTIO_NET_F_MQ nor VIRTIO_NET_F_RSS are negotiated, otherwise N is set by
 `max_virtqueue_pairs`.

controlq is optional; it only exists if VIRTIO_NET_F_CTRL_VQ is
negotiated.

(sec:device-types-network-device-feature-bits)=
## Feature bits

VIRTIO_NET_F_CSUM (0)
: Device handles packets with partial checksum offload.

VIRTIO_NET_F_GUEST_CSUM (1)
: Driver handles packets with partial checksum.

VIRTIO_NET_F_CTRL_GUEST_OFFLOADS (2)
: Control channel offloads
          reconfiguration support.

VIRTIO_NET_F_MTU(3)
: Device maximum MTU reporting is supported. If
      offered by the device, device advises driver about the value of
      its maximum MTU. If negotiated, the driver uses `mtu` as
      the maximum MTU value.

VIRTIO_NET_F_MAC (5)
: Device has given MAC address.

VIRTIO_NET_F_GUEST_TSO4 (7)
: Driver can receive TSOv4.

VIRTIO_NET_F_GUEST_TSO6 (8)
: Driver can receive TSOv6.

VIRTIO_NET_F_GUEST_ECN (9)
: Driver can receive TSO with ECN.

VIRTIO_NET_F_GUEST_UFO (10)
: Driver can receive UFO.

VIRTIO_NET_F_HOST_TSO4 (11)
: Device can receive TSOv4.

VIRTIO_NET_F_HOST_TSO6 (12)
: Device can receive TSOv6.

VIRTIO_NET_F_HOST_ECN (13)
: Device can receive TSO with ECN.

VIRTIO_NET_F_HOST_UFO (14)
: Device can receive UFO.

VIRTIO_NET_F_MRG_RXBUF (15)
: Driver can merge receive buffers.

VIRTIO_NET_F_STATUS (16)
: Configuration status field is
      available.

VIRTIO_NET_F_CTRL_VQ (17)
: Control channel is available.

VIRTIO_NET_F_CTRL_RX (18)
: Control channel RX mode support.

VIRTIO_NET_F_CTRL_VLAN (19)
: Control channel VLAN filtering.

VIRTIO_NET_F_CTRL_RX_EXTRA (20)
: Control channel RX extra mode support.

VIRTIO_NET_F_GUEST_ANNOUNCE(21)
: Driver can send gratuitous
      packets.

VIRTIO_NET_F_MQ(22)
: Device supports multiqueue with automatic
      receive steering.

VIRTIO_NET_F_CTRL_MAC_ADDR(23)
: Set MAC address through control
      channel.

VIRTIO_NET_F_DEVICE_STATS(50)
: Device can provide device-level statistics
      to the driver through the control virtqueue.

VIRTIO_NET_F_HASH_TUNNEL(51)
: Device supports inner header hash for encapsulated packets.

VIRTIO_NET_F_VQ_NOTF_COAL(52)
: Device supports virtqueue notification coalescing.

VIRTIO_NET_F_NOTF_COAL(53)
: Device supports notifications coalescing.

VIRTIO_NET_F_GUEST_USO4 (54)
: Driver can receive USOv4 packets.

VIRTIO_NET_F_GUEST_USO6 (55)
: Driver can receive USOv6 packets.

VIRTIO_NET_F_HOST_USO (56)
: Device can receive USO packets. Unlike UFO
   (fragmenting the packet) the USO splits large UDP packet
   to several segments when each of these smaller packets has UDP header.

VIRTIO_NET_F_HASH_REPORT(57)
: Device can report per-packet hash
      value and a type of calculated hash.

VIRTIO_NET_F_GUEST_HDRLEN(59)
: Driver can provide the exact `hdr_len`
      value. Device benefits from knowing the exact header length.

VIRTIO_NET_F_RSS(60)
: Device supports RSS (receive-side scaling)
      with Toeplitz hash calculation and configurable hash
      parameters for receive steering.

VIRTIO_NET_F_RSC_EXT(61)
: Device can process duplicated ACKs
      and report number of coalesced segments and duplicated ACKs.

VIRTIO_NET_F_STANDBY(62)
: Device may act as a standby for a primary
      device with the same MAC address.

VIRTIO_NET_F_SPEED_DUPLEX(63)
: Device reports speed and duplex.

VIRTIO_NET_F_RSS_CONTEXT(64)
: Device supports multiple RSS contexts.

VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO (65)
: Driver can receive GSO packets
    carried by a UDP tunnel.

VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM (66)
: Driver handles packets
    carried by a UDP tunnel with partial csum for the outer header.

VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO (67)
: Device can receive GSO packets
    carried by a UDP tunnel.

VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM (68)
: Device handles packets
    carried by a UDP tunnel with partial csum for the outer header.

VIRTIO_NET_F_OUT_NET_HEADER(69)
: Driver can provide the start of
   `outer_nh_offset` value. Device gains advantage by not reading packet
    to calculate outer network header offset.

VIRTIO_NET_F_IPSEC(70)
: Device supports inline IPsec processing.
   `struct virtio_net_hdr` size expands upto field `sturct ipsec_resource_hdr`
   when VIRTIO_NET_F_IPSEC is negotiated. When a device offers IPsec feature, it SHOULD
   also offer the VIRTIO_NET_F_OUT_NET_HEADER feature.

(sec:device-types-network-device-feature-bits-feature-bit-requirements)=
### Feature bit requirements

Some networking feature bits require other networking feature bits
(see {numref}`{number} <drivernormative:basic-facilities-of-a-virtio-device-feature-bits>`):

VIRTIO_NET_F_GUEST_TSO4
: Requires VIRTIO_NET_F_GUEST_CSUM.

VIRTIO_NET_F_GUEST_TSO6
: Requires VIRTIO_NET_F_GUEST_CSUM.

VIRTIO_NET_F_GUEST_ECN
: Requires VIRTIO_NET_F_GUEST_TSO4 or VIRTIO_NET_F_GUEST_TSO6.

VIRTIO_NET_F_GUEST_UFO
: Requires VIRTIO_NET_F_GUEST_CSUM.

VIRTIO_NET_F_GUEST_USO4
: Requires VIRTIO_NET_F_GUEST_CSUM.

VIRTIO_NET_F_GUEST_USO6
: Requires VIRTIO_NET_F_GUEST_CSUM.

VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO
: Requires VIRTIO_NET_F_GUEST_TSO4, VIRTIO_NET_F_GUEST_TSO6,
     VIRTIO_NET_F_GUEST_USO4 and VIRTIO_NET_F_GUEST_USO6.

VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM
: Requires VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO

VIRTIO_NET_F_HOST_TSO4
: Requires VIRTIO_NET_F_CSUM.

VIRTIO_NET_F_HOST_TSO6
: Requires VIRTIO_NET_F_CSUM.

VIRTIO_NET_F_HOST_ECN
: Requires VIRTIO_NET_F_HOST_TSO4 or VIRTIO_NET_F_HOST_TSO6.

VIRTIO_NET_F_HOST_UFO
: Requires VIRTIO_NET_F_CSUM.

VIRTIO_NET_F_HOST_USO
: Requires VIRTIO_NET_F_CSUM.

VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO
: Requires VIRTIO_NET_F_HOST_TSO4, VIRTIO_NET_F_HOST_TSO6
     and VIRTIO_NET_F_HOST_USO.

VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM
: Requires VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO

VIRTIO_NET_F_CTRL_RX
: Requires VIRTIO_NET_F_CTRL_VQ.

VIRTIO_NET_F_CTRL_VLAN
: Requires VIRTIO_NET_F_CTRL_VQ.

VIRTIO_NET_F_GUEST_ANNOUNCE
: Requires VIRTIO_NET_F_CTRL_VQ.

VIRTIO_NET_F_MQ
: Requires VIRTIO_NET_F_CTRL_VQ.

VIRTIO_NET_F_CTRL_MAC_ADDR
: Requires VIRTIO_NET_F_CTRL_VQ.

VIRTIO_NET_F_NOTF_COAL
: Requires VIRTIO_NET_F_CTRL_VQ.

VIRTIO_NET_F_RSC_EXT
: Requires VIRTIO_NET_F_HOST_TSO4 or VIRTIO_NET_F_HOST_TSO6.

VIRTIO_NET_F_RSS
: Requires VIRTIO_NET_F_CTRL_VQ.

VIRTIO_NET_F_VQ_NOTF_COAL
: Requires VIRTIO_NET_F_CTRL_VQ.

VIRTIO_NET_F_HASH_TUNNEL
: Requires VIRTIO_NET_F_CTRL_VQ along with VIRTIO_NET_F_RSS or VIRTIO_NET_F_HASH_REPORT.

VIRTIO_NET_F_RSS_CONTEXT
: Requires VIRTIO_NET_F_CTRL_VQ and VIRTIO_NET_F_RSS.

::::{note}
The dependency between UDP_TUNNEL_GSO_CSUM and UDP_TUNNEL_GSO is intentionally
in the opposite direction with respect to the plain GSO features and the plain
checksum offload because UDP tunnel checksum offload gives very little gain
for non GSO packets and is quite complex to implement in H/W.
::::

(sec:device-types-network-device-feature-bits-legacy-interface-feature-bits)=
### Legacy Interface: Feature bits

VIRTIO_NET_F_GSO (6)
: Device handles packets with any GSO type. This was supposed to indicate segmentation offload support, but
  upon further investigation it became clear that multiple bits were needed.

VIRTIO_NET_F_GUEST_RSC4 (41)
: Device coalesces TCPIP v4 packets. This was implemented by hypervisor patch for certification
  purposes and current Windows driver depends on it. It will not function if virtio-net device reports this feature.

VIRTIO_NET_F_GUEST_RSC6 (42)
: Device coalesces TCPIP v6 packets. Similar to VIRTIO_NET_F_GUEST_RSC4.

(sec:device-types-network-device-device-configuration-layout)=
(sec:device-types-block-device-feature-bits-device-configuration-layout)=
## Device configuration layout

The network device has the following device configuration layout.
All of the device configuration fields are read-only for the driver.

```c
struct virtio_net_config {
        u8 mac[6];
        le16 status;
        le16 max_virtqueue_pairs;
        le16 mtu;
        le32 speed;
        u8 duplex;
        u8 rss_max_key_size;
        le16 rss_max_indirection_table_length;
        le32 supported_hash_types;
        le32 supported_tunnel_types;
};
```

The `mac` address field always exists (although it is only
valid if VIRTIO_NET_F_MAC is set).

The `status` only exists if VIRTIO_NET_F_STATUS is set.
Two bits are currently defined for the status field: VIRTIO_NET_S_LINK_UP
and VIRTIO_NET_S_ANNOUNCE.

```c
#define VIRTIO_NET_S_LINK_UP     1
#define VIRTIO_NET_S_ANNOUNCE    2
```

The following field, `max_virtqueue_pairs` only exists if
VIRTIO_NET_F_MQ or VIRTIO_NET_F_RSS is set. This field specifies the maximum number
of each of transmit and receive virtqueues (receiveq1... receiveqN
and transmitq1... transmitqN respectively) that can be configured once at least one of these features
is negotiated.

The following field, `mtu` only exists if VIRTIO_NET_F_MTU
is set. This field specifies the maximum MTU for the driver to
use.

The following two fields, `speed` and `duplex`, only
exist if VIRTIO_NET_F_SPEED_DUPLEX is set.

`speed` contains the device speed, in units of 1 MBit per
second, 0 to 0x7fffffff, or 0xffffffff for unknown speed.

`duplex` has the values of 0x01 for full duplex, 0x00 for
half duplex and 0xff for unknown duplex state.

Both `speed` and `duplex` can change, thus the driver
is expected to re-read these values after receiving a
configuration change notification.

The following field, `rss_max_key_size` only exists if VIRTIO_NET_F_RSS or VIRTIO_NET_F_HASH_REPORT is set.
It specifies the maximum supported length of RSS key in bytes.

The following field, `rss_max_indirection_table_length` only exists if VIRTIO_NET_F_RSS is set.
It specifies the maximum number of 16-bit entries in RSS indirection table.

The next field, `supported_hash_types` only exists if the device supports hash calculation,
i.e. if VIRTIO_NET_F_RSS or VIRTIO_NET_F_HASH_REPORT is set.

Field `supported_hash_types` contains the bitmask of supported hash types.
See {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-supported-enabled-hash-types>` for details of supported hash types.

Field `supported_tunnel_types` only exists if the device supports inner header hash, i.e. if VIRTIO_NET_F_HASH_TUNNEL is set.

Field `supported_tunnel_types` contains the bitmask of encapsulation types supported by the device for inner header hash.
Encapsulation types are defined in {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-encapsulation-types-supported-enabled-for-inner-header-hash>`.

(devicenormative:device-types-network-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device configuration layout

The device MUST set `max_virtqueue_pairs` to between 1 and 0x8000 inclusive,
if it offers VIRTIO_NET_F_MQ.

The device MUST set `mtu` to between 68 and 65535 inclusive,
if it offers VIRTIO_NET_F_MTU.

The device SHOULD set `mtu` to at least 1280, if it offers
VIRTIO_NET_F_MTU.

The device MUST NOT modify `mtu` once it has been set.

The device MUST NOT pass received packets that exceed `mtu` (plus low
level ethernet header length) size with `gso_type` NONE or ECN
after VIRTIO_NET_F_MTU has been successfully negotiated.

The device MUST forward transmitted packets of up to `mtu` (plus low
level ethernet header length) size with `gso_type` NONE or ECN, and do
so without fragmentation, after VIRTIO_NET_F_MTU has been successfully
negotiated.

The device MUST set `rss_max_key_size` to at least 40, if it offers
VIRTIO_NET_F_RSS or VIRTIO_NET_F_HASH_REPORT.

The device MUST set `rss_max_indirection_table_length` to at least 128, if it offers
VIRTIO_NET_F_RSS.

If the driver negotiates the VIRTIO_NET_F_STANDBY feature, the device MAY act
as a standby device for a primary device with the same MAC address.

If VIRTIO_NET_F_SPEED_DUPLEX has been negotiated, `speed`
MUST contain the device speed, in units of 1 MBit per second, 0 to
0x7ffffffff, or 0xfffffffff for unknown.

If VIRTIO_NET_F_SPEED_DUPLEX has been negotiated, `duplex`
MUST have the values of 0x00 for full duplex, 0x01 for half
duplex, or 0xff for unknown.

If VIRTIO_NET_F_SPEED_DUPLEX and VIRTIO_NET_F_STATUS have both
been negotiated, the device SHOULD NOT change the `speed` and
`duplex` fields as long as VIRTIO_NET_S_LINK_UP is set in
the `status`.

The device SHOULD NOT offer VIRTIO_NET_F_HASH_REPORT if it
does not offer VIRTIO_NET_F_CTRL_VQ.

The device SHOULD NOT offer VIRTIO_NET_F_CTRL_RX_EXTRA if it
does not offer VIRTIO_NET_F_CTRL_VQ.

(drivernormative:device-types-network-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device configuration layout

The driver MUST NOT write to any of the device configuration fields.

A driver SHOULD negotiate VIRTIO_NET_F_MAC if the device offers it.
If the driver negotiates the VIRTIO_NET_F_MAC feature, the driver MUST set
the physical address of the NIC to `mac`.  Otherwise, it SHOULD
use a locally-administered MAC address (see {ref}`IEEE 802 <intro:ieee-802>`,
“9.2 48-bit universal LAN MAC addresses”).

If the driver does not negotiate the VIRTIO_NET_F_STATUS feature, it SHOULD
assume the link is active, otherwise it SHOULD read the link status from
the bottom bit of `status`.

A driver SHOULD negotiate VIRTIO_NET_F_MTU if the device offers it.

If the driver negotiates VIRTIO_NET_F_MTU, it MUST supply enough receive
buffers to receive at least one receive packet of size `mtu` (plus low
level ethernet header length) with `gso_type` NONE or ECN.

If the driver negotiates VIRTIO_NET_F_MTU, it MUST NOT transmit packets of
size exceeding the value of `mtu` (plus low level ethernet header length)
with `gso_type` NONE or ECN.

A driver SHOULD negotiate the VIRTIO_NET_F_STANDBY feature if the device offers it.

If VIRTIO_NET_F_SPEED_DUPLEX has been negotiated,
the driver MUST treat any value of `speed` above
0x7fffffff as well as any value of `duplex` not
matching 0x00 or 0x01 as an unknown value.

If VIRTIO_NET_F_SPEED_DUPLEX has been negotiated, the driver
SHOULD re-read `speed` and `duplex` after a
configuration change notification.

A driver SHOULD NOT negotiate VIRTIO_NET_F_HASH_REPORT if it
does not negotiate VIRTIO_NET_F_CTRL_VQ.

A driver SHOULD NOT negotiate VIRTIO_NET_F_CTRL_RX_EXTRA if it
does not negotiate VIRTIO_NET_F_CTRL_VQ.

(sec:device-types-network-device-device-configuration-layout-legacy-interface-device-configuration-layout)=
(sec:device-types-block-device-feature-bits-device-configuration-layout-legacy-interface-device-configuration-layout)=
### Legacy Interface: Device configuration layout

When using the legacy interface, transitional devices and drivers
MUST format `status` and
`max_virtqueue_pairs` in struct virtio_net_config
according to the native endian of the guest rather than
(necessarily when not using the legacy interface) little-endian.

When using the legacy interface, `mac` is driver-writable
which provided a way for drivers to update the MAC without
negotiating VIRTIO_NET_F_CTRL_MAC_ADDR.

(sec:device-types-network-device-device-initialization)=
## Device Initialization

A driver would perform a typical initialization routine like so:

1. Identify and initialize the receive and
     transmission virtqueues, up to N of each kind. If
     VIRTIO_NET_F_MQ feature bit is negotiated,
     N=`max_virtqueue_pairs`, otherwise identify N=1.

2. If the VIRTIO_NET_F_CTRL_VQ feature bit is negotiated,
     identify the control virtqueue.

3. Fill the receive queues with buffers: see {numref}`{number} <sec:device-types-network-device-device-operation-setting-up-receive-buffers>`.

4. Even with VIRTIO_NET_F_MQ, only receiveq1, transmitq1 and
     controlq are used by default.  The driver would send the
     VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET command specifying the
     number of the transmit and receive queues to use.

5. If the VIRTIO_NET_F_MAC feature bit is set, the configuration
     space `mac` entry indicates the “physical” address of the
     device, otherwise the driver would typically generate a random
     local MAC address.

6. If the VIRTIO_NET_F_STATUS feature bit is negotiated, the link
     status comes from the bottom bit of `status`.
     Otherwise, the driver assumes it's active.

7. A performant driver would indicate that it will generate checksumless
     packets by negotiating the VIRTIO_NET_F_CSUM feature.

8. If that feature is negotiated, a driver can use TCP segmentation or UDP
     segmentation/fragmentation offload by negotiating the VIRTIO_NET_F_HOST_TSO4 (IPv4
     TCP), VIRTIO_NET_F_HOST_TSO6 (IPv6 TCP), VIRTIO_NET_F_HOST_UFO
     (UDP fragmentation) and VIRTIO_NET_F_HOST_USO (UDP segmentation) features.

9. If the VIRTIO_NET_F_HOST_TSO6, VIRTIO_NET_F_HOST_TSO4 and VIRTIO_NET_F_HOST_USO
     segmentation features are negotiated, a driver can
     use TCP segmentation or UDP segmentation on top of UDP encapsulation
     offload, when the outer header does not require checksumming - e.g.
     the outer UDP checksum is zero - by negotiating the
     VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO feature.
     GSO over UDP tunnels packets carry two sets of headers: the outer ones
     and the inner ones. The outer transport protocol is UDP, the inner
     could be either TCP or UDP. Only a single level of encapsulation
     offload is supported.

10. If VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO is negotiated, a driver can
      additionally use TCP segmentation or UDP segmentation on top of UDP
      encapsulation with the outer header requiring checksum offload,
      negotiating the VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM feature.

11. The converse features are also available: a driver can save
      the virtual device some work by negotiating these features.For example, a network packet transported between two guests on
    the same system might not need checksumming at all, nor segmentation,
    if both guests are amenable.
       The VIRTIO_NET_F_GUEST_CSUM feature indicates that partially
      checksummed packets can be received, and if it can do that then
      the VIRTIO_NET_F_GUEST_TSO4, VIRTIO_NET_F_GUEST_TSO6,
      VIRTIO_NET_F_GUEST_UFO, VIRTIO_NET_F_GUEST_ECN, VIRTIO_NET_F_GUEST_USO4,
      VIRTIO_NET_F_GUEST_USO6 VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO and
      VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM are the input equivalents of
      the features described above.
      See {numref}`{number} {name} <sec:device-types-network-device-device-operation-setting-up-receive-buffers>` and
    {numref}`{number} {name} <sec:device-types-network-device-device-operation-processing-of-incoming-packets>` below.

A truly minimal driver would only accept VIRTIO_NET_F_MAC and ignore
everything else.

(sec:device-types-network-device-device-and-driver-capabilities)=
## Device and driver capabilities

The network device has the following capabilities.

::::{list-table}
:header-rows: 1

* - Identifier
  - Name
  - Description
* - 0x0800
  - {ref}`VIRTIO_NET_FF_RESOURCE_CAP <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-resource-cap>`
  - Flow filter resource capability
* - 0x0801
  - {ref}`VIRTIO_NET_FF_SELECTOR_CAP <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap>`
  - Flow filter classifier capability
* - 0x0802
  - {ref}`VIRTIO_NET_FF_ACTION_CAP <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-action-cap>`
  - Flow filter action capability
* - 0x0803
  - {ref}`VIRTIO_NET_IPSEC_RESOURCE_CAP <par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-resource-cap>`
  - IPsec resource capability
* - 0x0804
  - {ref}`VIRTIO_NET_IPSEC_SA_CAP <par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap>`
  - IPsec Security Association(SA) capability
::::

(sec:device-types-network-device-device-resource-objects)=
## Device resource objects

The network device has the following resource objects.

::::{list-table}
:header-rows: 1

* - type
  - Name
  - Description
* - 0x0200
  - {ref}`VIRTIO_NET_RESOURCE_OBJ_FF_GROUP <par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-group>`
  - Flow filter group resource object
* - 0x0201
  - {ref}`VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER <par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-classifier>`
  - Flow filter mask object
* - 0x0202
  - {ref}`VIRTIO_NET_RESOURCE_OBJ_FF_RULE <par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-rule>`
  - Flow filter rule object
* - 0x0203
  - {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>`
  - IPsec outbound SA resource object
* - 0x0204
  - {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-inbound-sa>`
  - IPsec inbound SA resource object
::::

(sec:device-types-network-device-device-parts)=
## Device parts

Network device parts represent the configuration done by the driver using control
virtqueue commands. Network device part is in the format of
`struct virtio_dev_part`.

::::{list-table}
:header-rows: 1

* - Type
  - Name
  - Description
* - 0x200
  - VIRTIO_NET_DEV_PART_CVQ_CFG_PART
  - Represents device configuration done through a control virtqueue command, see {numref}`{number} <sec:device-types-network-device-device-parts-virtio-net-dev-part-cvq-cfg-part>`
* - 0x201 - 0x5FF
  - -
  - reserved for future
::::

(sec:device-types-network-device-device-parts-virtio-net-dev-part-cvq-cfg-part)=
### VIRTIO_NET_DEV_PART_CVQ_CFG_PART

For VIRTIO_NET_DEV_PART_CVQ_CFG_PART, `part_type` is set to 0x200. The
VIRTIO_NET_DEV_PART_CVQ_CFG_PART part indicates configuration performed by the
driver using a control virtqueue command.

```c
struct virtio_net_dev_part_cvq_selector {
        u8 class;
        u8 command;
        u8 reserved[6];
};
```

There is one device part of type VIRTIO_NET_DEV_PART_CVQ_CFG_PART for each
individual configuration. Each part is identified by a unique selector value.
The selector, `device_type_raw`, is in the format
`struct virtio_net_dev_part_cvq_selector`.

The selector consists of two fields: `class` and `command`. These
fields correspond to the `class` and `command` defined in
`struct virtio_net_ctrl`, as described in the relevant sections of
{numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue>`.

The value corresponding to each part’s selector follows the same format as the
respective `command-specific-data` described in the relevant sections of
{numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue>`.

For example, when the `class` is VIRTIO_NET_CTRL_MAC, the `command`
can be either VIRTIO_NET_CTRL_MAC_TABLE_SET or VIRTIO_NET_CTRL_MAC_ADDR_SET;
when `command` is set to VIRTIO_NET_CTRL_MAC_TABLE_SET, `value`
is in the format of `struct virtio_net_ctrl_mac`.

Supported selectors are listed in the table:

::::{list-table}
:header-rows: 1

* - Class selector
  - Command selector
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_PROMISC
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_ALLMULTI
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_ALLUNI
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_NOMULTI
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_NOUNI
* - VIRTIO_NET_CTRL_RX
  - VIRTIO_NET_CTRL_RX_NOBCAST
* - VIRTIO_NET_CTRL_MAC
  - VIRTIO_NET_CTRL_MAC_TABLE_SET
* - VIRTIO_NET_CTRL_MAC
  - VIRTIO_NET_CTRL_MAC_ADDR_SET
* - VIRTIO_NET_CTRL_VLAN
  - VIRTIO_NET_CTRL_VLAN_ADD
* - VIRTIO_NET_CTRL_ANNOUNCE
  - VIRTIO_NET_CTRL_ANNOUNCE_ACK
* - VIRTIO_NET_CTRL_MQ
  - VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET
* - VIRTIO_NET_CTRL_MQ
  - VIRTIO_NET_CTRL_MQ_RSS_CONFIG
* - VIRTIO_NET_CTRL_MQ
  - VIRTIO_NET_CTRL_MQ_HASH_CONFIG
::::

For command selector VIRTIO_NET_CTRL_VLAN_ADD, device part consists of a whole
VLAN table.

`reserved` is reserved and set to zero.

(sec:device-types-network-device-device-operation)=
## Device Operation

Packets are transmitted by placing them in the
transmitq1... transmitqN, and buffers for incoming packets are
placed in the receiveq1... receiveqN. In each case, the packet
itself is preceded by a header:

```c
struct virtio_net_hdr {
#define VIRTIO_NET_HDR_F_NEEDS_CSUM    1
#define VIRTIO_NET_HDR_F_DATA_VALID    2
#define VIRTIO_NET_HDR_F_RSC_INFO      4
#define VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 8
#define VIRTIO_NET_HDR_F_SECURITY      16
#define VIRTIO_NET_HDR_F_SECURITY_ERR  32
#define VIRTIO_NET_HDR_F_SECURITY_SA_SOFT_EXPIRY_WARN 64
        u8 flags;
#define VIRTIO_NET_HDR_GSO_NONE        0
#define VIRTIO_NET_HDR_GSO_TCPV4       1
#define VIRTIO_NET_HDR_GSO_UDP         3
#define VIRTIO_NET_HDR_GSO_TCPV6       4
#define VIRTIO_NET_HDR_GSO_UDP_L4      5
#define VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 0x20
#define VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 0x40
#define VIRTIO_NET_HDR_GSO_ECN      0x80
        u8 gso_type;
        le16 hdr_len;
        le16 gso_size;
        le16 csum_start;
        le16 csum_offset;
        le16 num_buffers;
        le32 hash_value;        (Only if VIRTIO_NET_F_HASH_REPORT negotiated)
        le16 hash_report;       (Only if VIRTIO_NET_F_HASH_REPORT negotiated)
        le16 padding_reserved;  (Only if VIRTIO_NET_F_HASH_REPORT negotiated)
        le16 outer_th_offset    (Only if VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO or VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO negotiated)
        le16 inner_nh_offset;   (Only if VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO or VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO negotiated)
        le16 outer_nh_offset;   /* Only if VIRTIO_NET_F_OUT_NET_HEADER negotiated */
        /* Only if VIRTIO_NET_F_OUT_NET_HEADER or VIRTIO_NET_F_IPSEC negotiated */
        union {
                u8 padding_reserved_2[6];
                struct ipsec_resource_hdr {
                        le32 resource_id;
                        le16 resource_type;
                } ipsec_resource_hdr;
        };
};
```

The controlq is used to control various device features described further in
section {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue>`.

(sec:device-types-network-device-device-operation-legacy-interface-device-operation)=
### Legacy Interface: Device Operation

When using the legacy interface, transitional devices and drivers
MUST format the fields in `struct virtio_net_hdr`
according to the native endian of the guest rather than
(necessarily when not using the legacy interface) little-endian.

The legacy driver only presented `num_buffers` in the `struct virtio_net_hdr`
when VIRTIO_NET_F_MRG_RXBUF was negotiated; without that feature the
structure was 2 bytes shorter.

When using the legacy interface, the driver SHOULD ignore the
used length for the transmit queues
and the controlq queue.

::::{note}
Historically, some devices put
the total descriptor length there, even though no data was
actually written.
::::

(sec:device-types-network-device-device-operation-packet-transmission)=
### Packet Transmission

Transmitting a single packet is simple, but varies depending on
the different features the driver negotiated.

1. The driver can send a completely checksummed packet.  In this case,
     `flags` will be zero, and `gso_type` will be VIRTIO_NET_HDR_GSO_NONE.

2. When VIRTIO_NET_F_OUT_NET_HEADER is negotiated, the driver MAY optionally provide
      the `outer_nh_offset` value. A nonzero value of `outer_nh_offset` indicates
      a valid outer network header with in the packet, and specifies the offset in bytes from
      the beginning of the packet. Otherwise `outer_nh_offset` MUST not be used.

3. If the driver negotiated VIRTIO_NET_F_CSUM, it can skip
     checksumming the packet:

   - `flags` has the VIRTIO_NET_HDR_F_NEEDS_CSUM set,

   - `csum_start` is set to the offset within the packet to begin checksumming,
         and

   - `csum_offset` indicates how many bytes after the csum_start the
         new (16 bit ones' complement) checksum is placed by the device.

   - The TCP checksum field in the packet is set to the sum
         of the TCP pseudo header, so that replacing it by the ones'
         complement checksum of the TCP header and body will give the
         correct result.

   ::::{note}
   For example, consider a partially checksummed TCP (IPv4) packet.
   It will have a 14 byte ethernet header and 20 byte IP header
   followed by the TCP header (with the TCP checksum field 16 bytes
   into that header). `csum_start` will be 14+20 = 34 (the TCP
   checksum includes the header), and `csum_offset` will be 16.
   If the given packet has the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the
   VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit set,
   the above checksum fields refer to the inner header checksum, see
   the example below.
   ::::

4. If the driver negotiated
     VIRTIO_NET_F_HOST_TSO4, TSO6, USO or UFO, and the packet requires
     TCP segmentation, UDP segmentation or fragmentation, then `gso_type`
     is set to VIRTIO_NET_HDR_GSO_TCPV4, TCPV6, UDP_L4 or UDP.
     (Otherwise, it is set to VIRTIO_NET_HDR_GSO_NONE). In this
     case, packets larger than 1514 bytes can be transmitted: the
     metadata indicates how to replicate the packet header to cut it
     into smaller packets. The other gso fields are set:

   - If the VIRTIO_NET_F_GUEST_HDRLEN feature has been negotiated,
         `hdr_len` indicates the header length that needs to be replicated
         for each packet. It's the number of bytes from the beginning of the packet
         to the beginning of the transport payload.
         If the `gso_type` has the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or
         VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit set, `hdr_len` accounts for
         all the headers up to and including the inner transport.
         Otherwise, if the VIRTIO_NET_F_GUEST_HDRLEN feature has not been negotiated,
         `hdr_len` is a hint to the device as to how much of the header
         needs to be kept to copy into each packet, usually set to the
         length of the headers, including the transport header[^fn1].

     ::::{note}
     Some devices benefit from knowledge of the exact header length.
     ::::

   - `gso_size` is the maximum size of each packet beyond that
         header (ie. MSS).

   - If the driver negotiated the VIRTIO_NET_F_HOST_ECN feature,
         the VIRTIO_NET_HDR_GSO_ECN bit in `gso_type`
         indicates that the TCP packet has the ECN bit set[^fn2].

5. If the driver negotiated the VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO feature and the
     `gso_type` has the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or
     VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit set, the GSO protocol is encapsulated
     in a UDP tunnel.
     If the outer UDP header requires checksumming, the driver must have
     additionally negotiated the VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM feature
     and offloaded the outer checksum accordingly, otherwise
     the outer UDP header must not require checksum validation, i.e. the outer
     UDP checksum must be positive zero (0x0) as defined in UDP RFC 768.
     The other tunnel-related fields indicate how to replicate the packet
     headers to cut it into smaller packets:

   - `outer_th_offset` field indicates the outer transport header within
           the packet. This field differs from `csum_start` as the latter
           points to the inner transport header within the packet.

   - `inner_nh_offset` field indicates the inner network header within
           the packet.

   ::::{note}
   For example, consider a partially checksummed TCP (IPv4) packet carried over a
   Geneve UDP tunnel (again IPv4) with no tunnel options. The
   only relevant variable related to the tunnel type is the tunnel header length.
   The packet will have a 14 byte outer ethernet header, 20 byte outer IP header
   followed by the 8 byte UDP header (with a 0 checksum value), 8 byte Geneve header,
   14 byte inner ethernet header, 20 byte inner IP header
   and the TCP header (with the TCP checksum field 16 bytes
   into that header). `csum_start` will be 14+20+8+8+14+20 = 84 (the TCP
   checksum includes the header), `csum_offset` will be 16.
   `inner_nh_offset` will be 14+20+8+8+14 = 62, `outer_th_offset` will be
   14+20+8 = 42 and `gso_type` will be
   VIRTIO_NET_HDR_GSO_TCPV4 | VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 = 0x21
   ::::

6. If the driver negotiated the VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM feature,
     the transmitted packet is a GSO one encapsulated in a UDP tunnel, and
     the outer UDP header requires checksumming, the driver can skip checksumming
     the outer header:

   - `flags` has the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM set,

   - The outer UDP checksum field in the packet is set to the sum
         of the UDP pseudo header, so that replacing it by the ones'
         complement checksum of the outer UDP header and payload will give the
         correct result.

7. `num_buffers` is set to zero.  This field is unused on transmitted packets.

8. The header and packet are added as one output descriptor to the
     transmitq, and the device is notified of the new entry
     (see {numref}`{number} {name} <sec:device-types-network-device-device-initialization>`).

(drivernormative:device-types-network-device-device-operation-packet-transmission)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Packet Transmission

For the transmit packet buffer, the driver MUST use the size of the
structure `struct virtio_net_hdr` same as the receive packet buffer.

The driver MUST set `num_buffers` to zero.

If VIRTIO_NET_F_CSUM is not negotiated, the driver MUST set
`flags` to zero and SHOULD supply a fully checksummed
packet to the device.

If the VIRTIO_NET_F_OUT_NET_HEADER feature has been negotiated,
the driver MAY set `outer_nh_offset` to nonzero value to indicate
the start of the outer network header offset, if the packet contains a
valid network header. Otherwise, `outer_nh_offset` is not used.

If VIRTIO_NET_F_HOST_TSO4 is negotiated, the driver MAY set
`gso_type` to VIRTIO_NET_HDR_GSO_TCPV4 to request TCPv4
segmentation, otherwise the driver MUST NOT set
`gso_type` to VIRTIO_NET_HDR_GSO_TCPV4.

If VIRTIO_NET_F_HOST_TSO6 is negotiated, the driver MAY set
`gso_type` to VIRTIO_NET_HDR_GSO_TCPV6 to request TCPv6
segmentation, otherwise the driver MUST NOT set
`gso_type` to VIRTIO_NET_HDR_GSO_TCPV6.

If VIRTIO_NET_F_HOST_UFO is negotiated, the driver MAY set
`gso_type` to VIRTIO_NET_HDR_GSO_UDP to request UDP
fragmentation, otherwise the driver MUST NOT set
`gso_type` to VIRTIO_NET_HDR_GSO_UDP.

If VIRTIO_NET_F_HOST_USO is negotiated, the driver MAY set
`gso_type` to VIRTIO_NET_HDR_GSO_UDP_L4 to request UDP
segmentation, otherwise the driver MUST NOT set
`gso_type` to VIRTIO_NET_HDR_GSO_UDP_L4.

The driver SHOULD NOT send to the device TCP packets requiring segmentation offload
which have the Explicit Congestion Notification bit set, unless the
VIRTIO_NET_F_HOST_ECN feature is negotiated, in which case the
driver MUST set the VIRTIO_NET_HDR_GSO_ECN bit in
`gso_type`.

If VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO is negotiated, the driver MAY set
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit
in `gso_type` according to the inner network header protocol type
to request GSO packets over UDPv4 or UDPv6 tunnel segmentation,
otherwise the driver MUST NOT set either the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit
in `gso_type`.

When requesting GSO segmentation over UDP tunnel, the driver MUST SET the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit if the inner network header is IPv4, i.e. the
packet is a TCPv4 GSO one, otherwise, if the inner network header is IPv6, the driver
MUST SET the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit.

The driver MUST NOT send to the device GSO packets over UDP tunnel
requiring segmentation and outer UDP checksum offload, unless both the
VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO and VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM features
are negotiated, in which case the driver MUST set either the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6
bit in the `gso_type` and the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit in
the `flags`.

If VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM is not negotiated, the driver MUST not set
the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit in the `flags` and
MUST NOT send to the device GSO packets over UDP tunnel
requiring segmentation and outer UDP checksum offload.

The driver MUST NOT set the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit together with VIRTIO_NET_HDR_GSO_UDP, as the
latter is deprecated in favor of UDP_L4 and no new feature will support it.

The driver MUST NOT set the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit and the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit together.

The driver MUST NOT set the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit `flags`
without setting either the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or
the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit in `gso_type`.

If the VIRTIO_NET_F_CSUM feature has been negotiated, the
driver MAY set the VIRTIO_NET_HDR_F_NEEDS_CSUM bit in
`flags`, if so:

1. the driver MUST validate the packet checksum at
   	offset `csum_offset` from `csum_start` as well as all
   	preceding offsets;

   ::::{note}
   If `gso_type` differs from VIRTIO_NET_HDR_GSO_NONE and the
   VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6
   bit are not set in `gso_type`, `csum_offset`
   points to the only transport header present in the packet, and there are no
   additional preceding checksums validated by VIRTIO_NET_HDR_F_NEEDS_CSUM.
   ::::

2. the driver MUST set the packet checksum stored in the
   	buffer to the TCP/UDP pseudo header;

3. the driver MUST set `csum_start` and
   	`csum_offset` such that calculating a ones'
   	complement checksum from `csum_start` up until the end of
   	the packet and storing the result at offset `csum_offset`
   	from  `csum_start` will result in a fully checksummed
   	packet;

If none of the VIRTIO_NET_F_HOST_TSO4, TSO6, USO or UFO options have
been negotiated, the driver MUST set `gso_type` to
VIRTIO_NET_HDR_GSO_NONE.

If `gso_type` differs from VIRTIO_NET_HDR_GSO_NONE, then
the driver MUST also set the VIRTIO_NET_HDR_F_NEEDS_CSUM bit in
`flags` and MUST set `gso_size` to indicate the
desired MSS.

If one of the VIRTIO_NET_F_HOST_TSO4, TSO6, USO or UFO options have
been negotiated:

- If the VIRTIO_NET_F_GUEST_HDRLEN feature has been negotiated,
  	and `gso_type` differs from VIRTIO_NET_HDR_GSO_NONE,
  	the driver MUST set `hdr_len` to a value equal to the length
  	of the headers, including the transport header. If `gso_type`
  	has the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the
  	VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit set, `hdr_len` includes
  	the inner transport header.

- If the VIRTIO_NET_F_GUEST_HDRLEN feature has not been negotiated,
  	or `gso_type` is VIRTIO_NET_HDR_GSO_NONE,
  	the driver SHOULD set `hdr_len` to a value
  	not less than the length of the headers, including the transport
  	header.

If the VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO option has been negotiated, the
driver MAY set the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit in `gso_type`, if so:

- the driver MUST set `outer_th_offset` to the outer UDP header
    offset and `inner_nh_offset` to the inner network header offset.
    The `csum_start` and `csum_offset` fields point respectively
    to the inner transport header and inner transport checksum field.

If the VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM feature has been negotiated,
and the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit in `gso_type` are set,
the driver MAY set the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit in
`flags`, if so the driver MUST set the packet outer UDP header checksum
to the outer UDP pseudo header checksum.

::::{note}
calculating a ones' complement checksum from `outer_th_offset`
up until the end of the packet and storing the result at offset 6
from `outer_th_offset` will result in a fully checksummed outer UDP packet;
::::

If the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit in `gso_type` are set
and the VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM feature has not
been negotiated, the
outer UDP header MUST NOT require checksum validation. That is, the
outer UDP checksum value MUST be 0 or the validated complete checksum
for such header.

::::{note}
The valid complete checksum of the outer UDP header of individual segments
can be computed by the driver prior to segmentation only if the GSO packet
size is a multiple of `gso_size`, because then all segments
have the same size and thus all data included in the outer UDP
checksum is the same for every segment. These pre-computed segment
length and checksum fields are different from those of the GSO
packet.
In this scenario the outer UDP header of the GSO packet must carry the
segmented UDP packet length.
::::

If the VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO option has not
been negotiated, the driver MUST NOT set either the VIRTIO_NET_HDR_F_GSO_UDP_TUNNEL_IPV4
bit or the VIRTIO_NET_HDR_F_GSO_UDP_TUNNEL_IPV6 in `gso_type`.

If the VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO_CSUM option has not been negotiated,
the driver MUST NOT set the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit
in `flags`.

The driver SHOULD accept the VIRTIO_NET_F_GUEST_HDRLEN feature if it has
been offered, and if it's able to provide the exact header length.

The driver MUST NOT set the VIRTIO_NET_HDR_F_DATA_VALID and
VIRTIO_NET_HDR_F_RSC_INFO bits in `flags`.

The driver MUST NOT set the VIRTIO_NET_HDR_F_DATA_VALID bit in `flags`
together with the VIRTIO_NET_HDR_F_GSO_UDP_TUNNEL_IPV4 bit or the
VIRTIO_NET_HDR_F_GSO_UDP_TUNNEL_IPV6 bit in `gso_type`.

If the device supports {ref}`IPsec Operation <sec:device-types-network-device-device-operation-ipsec-operation>`,
the driver may set VIRTIO_NET_HDR_F_SECURITY bit in `flags`, if so:

1. the driver MUST create IPsec Outbound resource object
   {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>`

2. the driver MUST set `resource_id` to a valid IPsec outbound
         resource object ID.

(devicenormative:device-types-network-device-device-operation-packet-transmission)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Packet Transmission

The device MUST ignore `flag` bits that it does not recognize.

If VIRTIO_NET_HDR_F_NEEDS_CSUM bit in `flags` is not set, the
device MUST NOT use the `csum_start` and `csum_offset`.

If the VIRTIO_NET_F_OUT_NET_HEADER feature has been negotiated,
and `outer_nh_offset` is nonzero, the device MAY use `outer_nh_offset`
as the outer network header offset. Otherwise, device MUST NOT use
the `outer_nh_offset`.

If one of the VIRTIO_NET_F_HOST_TSO4, TSO6, USO or UFO options have
been negotiated:

- If the VIRTIO_NET_F_GUEST_HDRLEN feature has been negotiated,
  	and `gso_type` differs from VIRTIO_NET_HDR_GSO_NONE,
  	the device MAY use `hdr_len` as the transport header size.

  ::::{note}
  Caution should be taken by the implementation so as to prevent
  	a malicious driver from attacking the device by setting an incorrect hdr_len.
  ::::

- If the VIRTIO_NET_F_GUEST_HDRLEN feature has not been negotiated,
  	or `gso_type` is VIRTIO_NET_HDR_GSO_NONE,
  	the device MAY use `hdr_len` only as a hint about the
  	transport header size.
  	The device MUST NOT rely on `hdr_len` to be correct.

  ::::{note}
  This is due to various bugs in implementations.
  ::::

If both the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit and
the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit in in `gso_type` are set,
the device MUST NOT accept the packet.

If the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit and the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6
bit in `gso_type` are not set, the device MUST NOT use the
`outer_th_offset` and `inner_nh_offset`.

If either the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or
the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit in `gso_type` are set, and any of
the following is true:

- the VIRTIO_NET_HDR_F_NEEDS_CSUM is not set in `flags`

- the VIRTIO_NET_HDR_F_DATA_VALID is set in `flags`

- the `gso_type` excluding the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4
  bit and the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit is VIRTIO_NET_HDR_GSO_NONE

the device MUST NOT accept the packet.

If the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit in `flags` is set,
and both the bits VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 and
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 in `gso_type` are not set,
the device MOST NOT accept the packet.

If VIRTIO_NET_HDR_F_NEEDS_CSUM is not set, the device MUST NOT
rely on the packet checksum being correct.

If VIRTIO_NET_HDR_F_SECURITY bit in `flags` is not set, the
device MUST NOT use the `resource_id` and `resource_type`.

(sec:device-types-network-device-device-operation-packet-transmission-packet-transmission-interrupt)=
#### Packet Transmission Interrupt

Often a driver will suppress transmission virtqueue interrupts
and check for used packets in the transmit path of following
packets.

The normal behavior in this interrupt handler is to retrieve
used buffers from the virtqueue and free the corresponding
headers and packets.

(sec:device-types-network-device-device-operation-setting-up-receive-buffers)=
### Setting Up Receive Buffers

It is generally a good idea to keep the receive virtqueue as
fully populated as possible: if it runs out, network performance
will suffer.

If the VIRTIO_NET_F_GUEST_TSO4, VIRTIO_NET_F_GUEST_TSO6,
VIRTIO_NET_F_GUEST_UFO, VIRTIO_NET_F_GUEST_USO4 or VIRTIO_NET_F_GUEST_USO6
features are used, the maximum incoming packet
will be 65589 bytes long (14 bytes of Ethernet header, plus 40 bytes of
the IPv6 header, plus 65535 bytes of maximum IPv6 payload including any
extension header), otherwise 1514 bytes.
When VIRTIO_NET_F_HASH_REPORT is not negotiated, the required receive buffer
size is either 65601 or 1526 bytes accounting for 12 bytes of
`struct virtio_net_hdr` followed by receive packet.
When VIRTIO_NET_F_HASH_REPORT is negotiated, the required receive buffer
size is either 65609 or 1534 bytes accounting for 20 bytes of
`struct virtio_net_hdr` followed by receive packet.

(drivernormative:device-types-network-device-device-operation-setting-up-receive-buffers)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Setting Up Receive Buffers

- If VIRTIO_NET_F_MRG_RXBUF is not negotiated:

  - If VIRTIO_NET_F_GUEST_TSO4, VIRTIO_NET_F_GUEST_TSO6, VIRTIO_NET_F_GUEST_UFO,
    	VIRTIO_NET_F_GUEST_USO4 or VIRTIO_NET_F_GUEST_USO6 are negotiated, the driver SHOULD populate
          the receive queue(s) with buffers of at least 65609 bytes if
          VIRTIO_NET_F_HASH_REPORT is negotiated, and of at least 65601 bytes if not.

  - Otherwise, the driver SHOULD populate the receive queue(s)
          with buffers of at least 1534 bytes if VIRTIO_NET_F_HASH_REPORT
          is negotiated, and of at least 1526 bytes if not.

- If VIRTIO_NET_F_MRG_RXBUF is negotiated, each buffer MUST be at
  least size of `struct virtio_net_hdr`,
  i.e. 20 bytes if VIRTIO_NET_F_HASH_REPORT is negotiated, and 12 bytes if not.

::::{note}
Obviously each buffer can be split across multiple descriptor elements.
::::

When calculating the size of `struct virtio_net_hdr`, the driver
MUST consider all the fields inclusive up to `padding_reserved_2`,
i.e. 32 bytes if VIRTIO_NET_F_OUT_NET_HEADER or VIRTIO_NET_F_IPSEC is negotiated or up to `inner_nh_offset`
i.e. 24 bytes if VIRTIO_NET_F_HOST_UDP_TUNNEL_GSO is negotiated or up to `padding_reserved`
i.e. 20 bytes if VIRTIO_NET_F_HASH_REPORT is negotiated, and 12 bytes if not.

If VIRTIO_NET_F_MQ is negotiated, each of receiveq1... receiveqN
that will be used SHOULD be populated with receive buffers.

(devicenormative:device-types-network-device-device-operation-setting-up-receive-buffers)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Setting Up Receive Buffers

The device MUST set `num_buffers` to the number of descriptors used to
hold the incoming packet.

The device MUST use only a single descriptor if VIRTIO_NET_F_MRG_RXBUF
was not negotiated.

::::{note}
This means that `num_buffers` will always be 1
if VIRTIO_NET_F_MRG_RXBUF is not negotiated.
::::

(sec:device-types-network-device-device-operation-processing-of-incoming-packets)=
(sec:device-types-network-device-device-operation-processing-of-packets)=
### Processing of Incoming Packets

When a packet is copied into a buffer in the receiveq, the
optimal path is to disable further used buffer notifications for the
receiveq and process packets until no more are found, then re-enable
them.

Processing incoming packets involves:

1. `num_buffers` indicates how many descriptors
     this packet is spread over (including this one): this will
     always be 1 if VIRTIO_NET_F_MRG_RXBUF was not negotiated.
     This allows receipt of large packets without having to allocate large
     buffers: a packet that does not fit in a single buffer can flow
     over to the next buffer, and so on. In this case, there will be
     at least `num_buffers` used buffers in the virtqueue, and the device
     chains them together to form a single packet in a way similar to
     how it would store it in a single buffer spread over multiple
     descriptors.
     The other buffers will not begin with a `struct virtio_net_hdr`.

2. If
     `num_buffers` is one, then the entire packet will be
     contained within this buffer, immediately following the struct
     virtio_net_hdr.

3. If the VIRTIO_NET_F_GUEST_CSUM feature was negotiated, the
     VIRTIO_NET_HDR_F_DATA_VALID bit in `flags` can be
     set: if so, device has validated the packet checksum.
     If the VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM feature has been negotiated,
     and the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit is set in `flags`,
     both the outer UDP checksum and the inner transport checksum
     have been validated, otherwise only one level of checksums (the outer one
     in case of tunnels) has been validated.

4. If the VIRTIO_NET_F_OUT_NET_HEADER has been negotiated, and if the packet
     contains a valid network header, `outer_nh_offset` MAY be set to nonzero
     value to indicate the outer network header offset in packet.

Additionally, VIRTIO_NET_F_GUEST_CSUM, TSO4, TSO6, UDP, UDP_TUNNEL
and ECN features enable receive checksum, large receive offload and ECN
support which are the input equivalents of the transmit checksum,
transmit segmentation offloading and ECN features, as described
in {numref}`{number} <sec:device-types-network-device-device-operation-packet-transmission>`:

1. If the VIRTIO_NET_F_GUEST_TSO4, TSO6, UFO, USO4 or USO6 options were
     negotiated, then `gso_type` MAY be something other than
     VIRTIO_NET_HDR_GSO_NONE, and `gso_size` field indicates the
     desired MSS (see Packet Transmission point 2).

2. If the VIRTIO_NET_F_RSC_EXT option was negotiated (this
     implies one of VIRTIO_NET_F_GUEST_TSO4, TSO6), the
     device processes also duplicated ACK segments, reports
     number of coalesced TCP segments in `csum_start` field and
     number of duplicated ACK segments in `csum_offset` field
     and sets bit VIRTIO_NET_HDR_F_RSC_INFO in `flags`.

3. If the VIRTIO_NET_F_GUEST_CSUM feature was negotiated, the
     VIRTIO_NET_HDR_F_NEEDS_CSUM bit in `flags` can be
     set: if so, the packet checksum at offset `csum_offset`
     from `csum_start` and any preceding checksums
     have been validated.  The checksum on the packet is incomplete and
     if bit VIRTIO_NET_HDR_F_RSC_INFO is not set in `flags`,
     then `csum_start` and `csum_offset` indicate how to calculate it
     (see Packet Transmission point 1).

   ::::{note}
   If `gso_type` differs from VIRTIO_NET_HDR_GSO_NONE and the
   VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6
   bit are not set, `csum_offset`
   points to the only transport header present in the packet, and there are no
   additional preceding checksums validated by VIRTIO_NET_HDR_F_NEEDS_CSUM.
   ::::

4. If the VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO option was negotiated and
     `gso_type` is not VIRTIO_NET_HDR_GSO_NONE, the
     VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6
     bit MAY be set. In such case the `outer_th_offset` and
     `inner_nh_offset` fields indicate the corresponding
     headers information.

5. If the VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM feature was
   negotiated, and
     the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6
     are set in `gso_type`, the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit in the
     `flags` can be set: if so, the outer UDP checksum has been validated
     and the UDP header checksum at offset 6 from from `outer_th_offset`
     is set to the outer UDP pseudo header checksum.

   ::::{note}
   If the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6
   bit are set in `gso_type`, the `csum_start` field refers to
   the inner transport header offset (see Packet Transmission point 1).
   If the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit in `flags` is set both
   the inner and the outer header checksums have been validated by
   VIRTIO_NET_HDR_F_NEEDS_CSUM, otherwise only the inner transport header
   checksum has been validated.
   ::::

If applicable, the device calculates per-packet hash for incoming packets as
defined in {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets>`.

If applicable, the device reports hash information for incoming packets as
defined in {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-reporting-for-incoming-packets>`.

(devicenormative:device-types-network-device-device-operation-processing-of-incoming-packets)=
(devicenormative:device-types-network-device-device-operation-processing-of-packets)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Processing of Incoming Packets

If VIRTIO_NET_F_MRG_RXBUF has not been negotiated, the device MUST set
`num_buffers` to 1.

If VIRTIO_NET_F_MRG_RXBUF has been negotiated, the device MUST set
`num_buffers` to indicate the number of buffers
the packet (including the header) is spread over.

If a receive packet is spread over multiple buffers, the device
MUST use all buffers but the last (i.e. the first `num_buffers` -
1 buffers) completely up to the full length of each buffer
supplied by the driver.

The device MUST use all buffers used by a single receive
packet together, such that at least `num_buffers` are
observed by driver as used.

If VIRTIO_NET_F_GUEST_CSUM is not negotiated, the device MUST set
`flags` to zero and SHOULD supply a fully checksummed
packet to the driver.

If VIRTIO_NET_F_GUEST_TSO4 is not negotiated, the device MUST NOT set
`gso_type` to VIRTIO_NET_HDR_GSO_TCPV4.

If VIRTIO_NET_F_GUEST_UDP is not negotiated, the device MUST NOT set
`gso_type` to VIRTIO_NET_HDR_GSO_UDP.

If VIRTIO_NET_F_GUEST_TSO6 is not negotiated, the device MUST NOT set
`gso_type` to VIRTIO_NET_HDR_GSO_TCPV6.

If none of VIRTIO_NET_F_GUEST_USO4 or VIRTIO_NET_F_GUEST_USO6 have been negotiated,
the device MUST NOT set `gso_type` to VIRTIO_NET_HDR_GSO_UDP_L4.

If VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO is not negotiated, the device MUST NOT set
either the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit in `gso_type`.

If VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM is not negotiated the device MUST NOT set
the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit in `flags`.

The device SHOULD NOT send to the driver TCP packets requiring segmentation offload
which have the Explicit Congestion Notification bit set, unless the
VIRTIO_NET_F_GUEST_ECN feature is negotiated, in which case the
device MUST set the VIRTIO_NET_HDR_GSO_ECN bit in
`gso_type`.

If VIRTIO_NET_F_OUT_NET_HEADER has been negotiated, the device MAY
set the `outer_nh_offset` to nonzero value to indicate outer network header offset,
if packet contains a valid network header. Otherwise, the device MUST not
use `outer_nh_offset`.

If the VIRTIO_NET_F_GUEST_CSUM feature has been negotiated, the
device MAY set the VIRTIO_NET_HDR_F_NEEDS_CSUM bit in
`flags`, if so:

1. the device MUST validate the packet checksum at
   	offset `csum_offset` from `csum_start` as well as all
   	preceding offsets;

2. the device MUST set the packet checksum stored in the
   	receive buffer to the TCP/UDP pseudo header;

3. the device MUST set `csum_start` and
   	`csum_offset` such that calculating a ones'
   	complement checksum from `csum_start` up until the
   	end of the packet and storing the result at offset
   	`csum_offset` from  `csum_start` will result in a
   	fully checksummed packet;

The device MUST NOT send to the driver GSO packets encapsulated in UDP
tunnel and requiring segmentation offload, unless the
VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO is negotiated, in which case the device MUST set
the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6
bit in `gso_type` according to the inner network header protocol type,
MUST set the `outer_th_offset` and `inner_nh_offset` fields
to the corresponding header information, and the outer UDP header MUST NOT
require checksum offload.

If the VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM feature has not been negotiated,
the device MUST NOT send the driver GSO packets encapsulated in UDP
tunnel and requiring segmentation and outer checksum offload.

If none of the VIRTIO_NET_F_GUEST_TSO4, TSO6, UFO, USO4 or USO6 options have
been negotiated, the device MUST set `gso_type` to
VIRTIO_NET_HDR_GSO_NONE.

If `gso_type` differs from VIRTIO_NET_HDR_GSO_NONE, then
the device MUST also set the VIRTIO_NET_HDR_F_NEEDS_CSUM bit in
`flags` MUST set `gso_size` to indicate the desired MSS.
If VIRTIO_NET_F_RSC_EXT was negotiated, the device MUST also
set VIRTIO_NET_HDR_F_RSC_INFO bit in `flags`,
set `csum_start` to number of coalesced TCP segments and
set `csum_offset` to number of received duplicated ACK segments.

If VIRTIO_NET_F_RSC_EXT was not negotiated, the device MUST
not set VIRTIO_NET_HDR_F_RSC_INFO bit in `flags`.

If one of the VIRTIO_NET_F_GUEST_TSO4, TSO6, UFO, USO4 or USO6 options have
been negotiated, the device SHOULD set `hdr_len` to a value
not less than the length of the headers, including the transport
header. If `gso_type` has the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit
or the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit set, the referenced transport
header is the inner one.

If the VIRTIO_NET_F_GUEST_CSUM feature has been negotiated, the
device MAY set the VIRTIO_NET_HDR_F_DATA_VALID bit in
`flags`, if so, the device MUST validate the packet
checksum. If the VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM feature has
been negotiated, and the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit set in
`flags`, both the outer UDP checksum and the inner transport
checksum have been validated.
Otherwise level of checksum is validated: in case of multiple
encapsulated protocols the outermost one.

If either the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit in `gso_type` are set,
the device MUST NOT set the VIRTIO_NET_HDR_F_DATA_VALID bit in
`flags`.

If the VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM feature has been negotiated
and either the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit is set or the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit is set in `gso_type`, the
device MAY set the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit in
`flags`, if so the device MUST set the packet outer UDP checksum
stored in the receive buffer to the outer UDP pseudo header.

Otherwise, the VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM feature has been
negotiated, either the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit is set or the
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit is set in `gso_type`,
and the bit VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM is not set in
`flags`, the device MUST either provide a zero outer UDP header
checksum or a fully checksummed outer UDP header.

The device MUST set the VIRTIO_NET_HDR_F_SECURITY bit in the `flags`
if the packet goes through the IPsec processing. Otherwise, this bit MUST
be cleared. The device MUST set or clear this bit regardless of setting
VIRTIO_NET_HDR_F_SECURITY_ERR or VIRTIO_NET_HDR_F_SECURITY_SA_SOFT_EXPIRY_WARN bit.

The device MUST set the VIRTIO_NET_HDR_F_SECURITY_ERR bit in the `flags`
if any error is encountered during IPsec processing. Otherwise, this bit MUST be cleared.
The device MUST set or clear this bit regardless of setting
VIRTIO_NET_HDR_F_SECURITY_SA_SOFT_EXPIRY_WARN bit.

The device MUST set the VIRTIO_NET_HDR_F_SECURITY_SA_SOFT_EXPIRY_WARN bit in the `flags`
if the SA associated with `resource_id` reaches the SA lifetime soft limits configured in
the `struct virtio_crypto_ipsec_lifetime`.
See {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>`.

(drivernormative:device-types-network-device-device-operation-processing-of-incoming-packets)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Processing of Incoming Packets

The driver MUST ignore `flag` bits that it does not recognize.

If VIRTIO_NET_F_OUT_NET_HEADER has been negotiated, and if `outer_nh_offset`
is nonzero, the driver MAY use `outer_nh_offset` as outer network header
offset. Otherwise, the driver MUST not use the `outer_nh_offset`.

If VIRTIO_NET_HDR_F_NEEDS_CSUM bit in `flags` is not set or
if VIRTIO_NET_HDR_F_RSC_INFO bit `flags` is set, the
driver MUST NOT use the `csum_start` and `csum_offset`.

If one of the VIRTIO_NET_F_GUEST_TSO4, TSO6, UFO, USO4 or USO6 options have
been negotiated, the driver MAY use `hdr_len` only as a hint about the
transport header size.
The driver MUST NOT rely on `hdr_len` to be correct.

::::{note}
This is due to various bugs in implementations.
::::

If neither VIRTIO_NET_HDR_F_NEEDS_CSUM nor
VIRTIO_NET_HDR_F_DATA_VALID is set, the driver MUST NOT
rely on the packet checksum being correct.

If both the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit and
the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit in in `gso_type` are set,
the driver MUST NOT accept the packet.

If the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6
bit in `gso_type` are not set, the driver MUST NOT use the
`outer_th_offset` and `inner_nh_offset`.

If either the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 bit or
the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit in `gso_type` are set, and any of
the following is true:

- the VIRTIO_NET_HDR_F_NEEDS_CSUM bit is not set in `flags`

- the VIRTIO_NET_HDR_F_DATA_VALID bit is set in `flags`

- the `gso_type` excluding the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4
  bit and the VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 bit is VIRTIO_NET_HDR_GSO_NONE

the driver MUST NOT accept the packet.

If the VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM bit and the VIRTIO_NET_HDR_F_NEEDS_CSUM
bit in `flags` are set,
and both the bits VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV4 and
VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV6 in `gso_type` are not set,
the driver MOST NOT accept the packet.

When VIRTIO_NET_HDR_F_SECURITY and VIRTIO_NET_HDR_F_SECURITY_ERR bits are set in the `flags`,
it indicates that the device experienced a processing error on the IPsec packet.
It need not be an 'error packet'. For example, a particular SA was not offloaded or
SA has reached the SA lifetime hard limits configured in the `struct virtio_crypto_ipsec_lifetime`.
So vnet_hdr will have both bits set.

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets)=
#### Hash calculation for incoming packets

A device attempts to calculate a per-packet hash in the following cases:

- The feature VIRTIO_NET_F_RSS was negotiated. The device uses the hash to determine the receive virtqueue to place incoming packets.

- The feature VIRTIO_NET_F_HASH_REPORT was negotiated. The device reports the hash value and the hash type with the packet.

If the feature VIRTIO_NET_F_RSS was negotiated:

- The device uses `hash_types` of the virtio_net_rss_config structure as 'Enabled hash types' bitmask.

- If additionally the feature VIRTIO_NET_F_HASH_TUNNEL was negotiated, the device uses `enabled_tunnel_types` of the
        virtnet_hash_tunnel structure as 'Encapsulation types enabled for inner header hash' bitmask.

- The device uses a key as defined in `hash_key_data` and `hash_key_length` of the virtio_net_rss_config structure (see
  {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-setting-rss-parameters>`).

If the feature VIRTIO_NET_F_RSS was not negotiated:

- The device uses `hash_types` of the virtio_net_hash_config structure as 'Enabled hash types' bitmask.

- If additionally the feature VIRTIO_NET_F_HASH_TUNNEL was negotiated, the device uses `enabled_tunnel_types` of the
        virtnet_hash_tunnel structure as 'Encapsulation types enabled for inner header hash' bitmask.

- The device uses a key as defined in `hash_key_data` and `hash_key_length` of the virtio_net_hash_config structure (see
  {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode-hash-calculation>`).

Note that if the device offers VIRTIO_NET_F_HASH_REPORT, even if it supports only one pair of virtqueues, it MUST support
at least one of commands of VIRTIO_NET_CTRL_MQ class to configure reported hash parameters:

- If the device offers VIRTIO_NET_F_RSS, it MUST support VIRTIO_NET_CTRL_MQ_RSS_CONFIG command per
   {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-setting-rss-parameters>`.

- Otherwise the device MUST support VIRTIO_NET_CTRL_MQ_HASH_CONFIG command per
   {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode-hash-calculation>`.

The per-packet hash calculation can depend on the IP packet type. See
{ref}`[IP] <intro:ip>`, {ref}`[UDP] <intro:udp>` and {ref}`[TCP] <intro:tcp>`.

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-supported-enabled-hash-types)=
##### Supported/enabled hash types

Hash types applicable for IPv4 packets:

```c
#define VIRTIO_NET_HASH_TYPE_IPv4              (1 << 0)
#define VIRTIO_NET_HASH_TYPE_TCPv4             (1 << 1)
#define VIRTIO_NET_HASH_TYPE_UDPv4             (1 << 2)
```

Hash types applicable for IPv6 packets without extension headers

```c
#define VIRTIO_NET_HASH_TYPE_IPv6              (1 << 3)
#define VIRTIO_NET_HASH_TYPE_TCPv6             (1 << 4)
#define VIRTIO_NET_HASH_TYPE_UDPv6             (1 << 5)
```

Hash types applicable for IPv6 packets with extension headers

```c
#define VIRTIO_NET_HASH_TYPE_IP_EX             (1 << 6)
#define VIRTIO_NET_HASH_TYPE_TCP_EX            (1 << 7)
#define VIRTIO_NET_HASH_TYPE_UDP_EX            (1 << 8)
```

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-ipv4-packets)=
##### IPv4 packets

The device calculates the hash on IPv4 packets according to 'Enabled hash types' bitmask as follows:

- If VIRTIO_NET_HASH_TYPE_TCPv4 is set and the packet has
  a TCP header, the hash is calculated over the following fields:

  - Source IP address

  - Destination IP address

  - Source TCP port

  - Destination TCP port

- Else if VIRTIO_NET_HASH_TYPE_UDPv4 is set and the
  packet has a UDP header, the hash is calculated over the following fields:

  - Source IP address

  - Destination IP address

  - Source UDP port

  - Destination UDP port

- Else if VIRTIO_NET_HASH_TYPE_IPv4 is set, the hash is
  calculated over the following fields:

  - Source IP address

  - Destination IP address

- Else the device does not calculate the hash

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-ipv6-packets-without-extension-header)=
##### IPv6 packets without extension header

The device calculates the hash on IPv6 packets without extension
headers according to 'Enabled hash types' bitmask as follows:

- If VIRTIO_NET_HASH_TYPE_TCPv6 is set and the packet has
  a TCPv6 header, the hash is calculated over the following fields:

  - Source IPv6 address

  - Destination IPv6 address

  - Source TCP port

  - Destination TCP port

- Else if VIRTIO_NET_HASH_TYPE_UDPv6 is set and the
  packet has a UDPv6 header, the hash is calculated over the following fields:

  - Source IPv6 address

  - Destination IPv6 address

  - Source UDP port

  - Destination UDP port

- Else if VIRTIO_NET_HASH_TYPE_IPv6 is set, the hash is
  calculated over the following fields:

  - Source IPv6 address

  - Destination IPv6 address

- Else the device does not calculate the hash

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-ipv6-packets-with-extension-header)=
##### IPv6 packets with extension header

The device calculates the hash on IPv6 packets with extension
headers according to 'Enabled hash types' bitmask as follows:

- If VIRTIO_NET_HASH_TYPE_TCP_EX is set and the packet
  has a TCPv6 header, the hash is calculated over the following fields:

  - Home address from the home address option in the IPv6 destination options header. If the extension header is not present, use the Source IPv6 address.

  - IPv6 address that is contained in the Routing-Header-Type-2 from the associated extension header. If the extension header is not present, use the Destination IPv6 address.

  - Source TCP port

  - Destination TCP port

- Else if VIRTIO_NET_HASH_TYPE_UDP_EX is set and the
  packet has a UDPv6 header, the hash is calculated over the following fields:

  - Home address from the home address option in the IPv6 destination options header. If the extension header is not present, use the Source IPv6 address.

  - IPv6 address that is contained in the Routing-Header-Type-2 from the associated extension header. If the extension header is not present, use the Destination IPv6 address.

  - Source UDP port

  - Destination UDP port

- Else if VIRTIO_NET_HASH_TYPE_IP_EX is set, the hash is
  calculated over the following fields:

  - Home address from the home address option in the IPv6 destination options header. If the extension header is not present, use the Source IPv6 address.

  - IPv6 address that is contained in the Routing-Header-Type-2 from the associated extension header. If the extension header is not present, use the Destination IPv6 address.

- Else skip IPv6 extension headers and calculate the hash as
  defined for an IPv6 packet without extension headers
  (see {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-ipv6-packets-without-extension-header>`).

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-inner-header-hash)=
#### Inner Header Hash

If VIRTIO_NET_F_HASH_TUNNEL has been negotiated, the driver can send the command
VIRTIO_NET_CTRL_HASH_TUNNEL_SET to configure the calculation of the inner header hash.

```c
struct virtnet_hash_tunnel {
    le32 enabled_tunnel_types;
};

#define VIRTIO_NET_CTRL_HASH_TUNNEL 7
 #define VIRTIO_NET_CTRL_HASH_TUNNEL_SET 0
```

Field `enabled_tunnel_types` contains the bitmask of encapsulation types enabled for inner header hash.
See {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-encapsulation-types-supported-enabled-for-inner-header-hash>`.

The class VIRTIO_NET_CTRL_HASH_TUNNEL has one command:
VIRTIO_NET_CTRL_HASH_TUNNEL_SET sets `enabled_tunnel_types` for the device using the
virtnet_hash_tunnel structure, which is read-only for the device.

Inner header hash is disabled by VIRTIO_NET_CTRL_HASH_TUNNEL_SET with `enabled_tunnel_types` set to 0.

Initially (before the driver sends any VIRTIO_NET_CTRL_HASH_TUNNEL_SET command) all
encapsulation types are disabled for inner header hash.

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-encapsulated-packet)=
##### Encapsulated packet

Multiple tunneling protocols allow encapsulating an inner, payload packet in an outer, encapsulated packet.
The encapsulated packet thus contains an outer header and an inner header, and the device calculates the
hash over either the inner header or the outer header.

If VIRTIO_NET_F_HASH_TUNNEL is negotiated and a received encapsulated packet's outer header matches one of the
encapsulation types enabled in `enabled_tunnel_types`, then the device uses the inner header for hash
calculations (only a single level of encapsulation is currently supported).

If VIRTIO_NET_F_HASH_TUNNEL is negotiated and a received packet's (outer) header does not match any encapsulation
types enabled in `enabled_tunnel_types`, then the device uses the outer header for hash calculations.

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-encapsulation-types-supported-enabled-for-inner-header-hash)=
##### Encapsulation types supported/enabled for inner header hash

Encapsulation types applicable for inner header hash:

```c
#define VIRTIO_NET_HASH_TUNNEL_TYPE_GRE_2784    (1 << 0) /* [RFC2784] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_GRE_2890    (1 << 1) /* [RFC2890] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_GRE_7676    (1 << 2) /* [RFC7676] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_GRE_UDP     (1 << 3) /* [GRE-in-UDP] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_VXLAN       (1 << 4) /* [VXLAN] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_VXLAN_GPE   (1 << 5) /* [VXLAN-GPE] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_GENEVE      (1 << 6) /* [GENEVE] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_IPIP        (1 << 7) /* [IPIP] */
#define VIRTIO_NET_HASH_TUNNEL_TYPE_NVGRE       (1 << 8) /* [NVGRE] */
```

##### Advice

Example uses of the inner header hash:

- Legacy tunneling protocols, lacking the outer header entropy, can use RSS with the inner header hash to
        distribute flows with identical outer but different inner headers across various queues, improving performance.

- Identify an inner flow distributed across multiple outer tunnels.

As using the inner header hash completely discards the outer header entropy, care must be taken
if the inner header is controlled by an adversary, as the adversary can then intentionally create
configurations with insufficient entropy.

Besides disabling the inner header hash, mitigations would depend on how the hash is used. When the hash
use is limited to the RSS queue selection, the inner header hash may have quality of service (QoS) limitations.

(devicenormative:device-types-network-device-device-operation-control-virtqueue-inner-header-hash)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Inner Header Hash

If the (outer) header of the received packet does not match any encapsulation types enabled
in `enabled_tunnel_types`, the device MUST calculate the hash on the outer header.

If the device receives any bits in `enabled_tunnel_types` which are not set in `supported_tunnel_types`,
it SHOULD respond to the VIRTIO_NET_CTRL_HASH_TUNNEL_SET command with VIRTIO_NET_ERR.

If the driver sets `enabled_tunnel_types` to 0 through VIRTIO_NET_CTRL_HASH_TUNNEL_SET or upon the device reset,
the device MUST disable the inner header hash for all encapsulation types.

(drivernormative:device-types-network-device-device-operation-control-virtqueue-inner-header-hash)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Inner Header Hash

The driver MUST have negotiated the VIRTIO_NET_F_HASH_TUNNEL feature when issuing the VIRTIO_NET_CTRL_HASH_TUNNEL_SET command.

The driver MUST NOT set any bits in `enabled_tunnel_types` which are not set in `supported_tunnel_types`.

The driver MUST ignore bits in `supported_tunnel_types` which are not documented in this specification.

(sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-reporting-for-incoming-packets)=
#### Hash reporting for incoming packets

If VIRTIO_NET_F_HASH_REPORT was negotiated and
 the device has calculated the hash for the packet, the device fills `hash_report` with the report type of calculated hash
and `hash_value` with the value of calculated hash.

If VIRTIO_NET_F_HASH_REPORT was negotiated but due to any reason the
hash was not calculated, the device sets `hash_report` to VIRTIO_NET_HASH_REPORT_NONE.

Possible values that the device can report in `hash_report` are defined below.
They correspond to supported hash types defined in
{numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-supported-enabled-hash-types>`
as follows:

VIRTIO_NET_HASH_TYPE_XXX = 1 << (VIRTIO_NET_HASH_REPORT_XXX - 1)

```c
#define VIRTIO_NET_HASH_REPORT_NONE            0
#define VIRTIO_NET_HASH_REPORT_IPv4            1
#define VIRTIO_NET_HASH_REPORT_TCPv4           2
#define VIRTIO_NET_HASH_REPORT_UDPv4           3
#define VIRTIO_NET_HASH_REPORT_IPv6            4
#define VIRTIO_NET_HASH_REPORT_TCPv6           5
#define VIRTIO_NET_HASH_REPORT_UDPv6           6
#define VIRTIO_NET_HASH_REPORT_IPv6_EX         7
#define VIRTIO_NET_HASH_REPORT_TCPv6_EX        8
#define VIRTIO_NET_HASH_REPORT_UDPv6_EX        9
```

(sec:device-types-network-device-device-operation-control-virtqueue)=
### Control Virtqueue

The driver uses the control virtqueue (if VIRTIO_NET_F_CTRL_VQ is
negotiated) to send commands to manipulate various features of
the device which would not easily map into the configuration
space.

All commands are of the following form:

```c
struct virtio_net_ctrl {
        u8 class;
        u8 command;
        u8 command-specific-data[];
        u8 ack;
        u8 command-specific-result[];
};

/* ack values */
#define VIRTIO_NET_OK     0
#define VIRTIO_NET_ERR    1
```

The `class`, `command` and command-specific-data are set by the
driver, and the device sets the `ack` byte and optionally
`command-specific-result`. There is little the driver can
do except issue a diagnostic if `ack` is not VIRTIO_NET_OK.

The command VIRTIO_NET_CTRL_STATS_QUERY and VIRTIO_NET_CTRL_STATS_GET contain
`command-specific-result`.

(sec:device-types-network-device-device-operation-control-virtqueue-packet-receive-filtering)=
(sec:device-types-network-device-device-operation-control-virtqueue-setting-promiscuous-mode)=
#### Packet Receive Filtering

If the VIRTIO_NET_F_CTRL_RX and VIRTIO_NET_F_CTRL_RX_EXTRA
features are negotiated, the driver can send control commands for
promiscuous mode, multicast, unicast and broadcast receiving.

::::{note}
In general, these commands are best-effort: unwanted
packets could still arrive.
::::

```c
#define VIRTIO_NET_CTRL_RX    0
 #define VIRTIO_NET_CTRL_RX_PROMISC      0
 #define VIRTIO_NET_CTRL_RX_ALLMULTI     1
 #define VIRTIO_NET_CTRL_RX_ALLUNI       2
 #define VIRTIO_NET_CTRL_RX_NOMULTI      3
 #define VIRTIO_NET_CTRL_RX_NOUNI        4
 #define VIRTIO_NET_CTRL_RX_NOBCAST      5
```

(devicenormative:device-types-network-device-device-operation-control-virtqueue-packet-receive-filtering)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Packet Receive Filtering

If the VIRTIO_NET_F_CTRL_RX feature has been negotiated,
the device MUST support the following VIRTIO_NET_CTRL_RX class
commands:

- VIRTIO_NET_CTRL_RX_PROMISC turns promiscuous mode on and
  off. The command-specific-data is one byte containing 0 (off) or
  1 (on). If promiscuous mode is on, the device SHOULD receive all
  incoming packets.
  This SHOULD take effect even if one of the other modes set by
  a VIRTIO_NET_CTRL_RX class command is on.

- VIRTIO_NET_CTRL_RX_ALLMULTI turns all-multicast receive on and
  off. The command-specific-data is one byte containing 0 (off) or
  1 (on). When all-multicast receive is on the device SHOULD allow
  all incoming multicast packets.

If the VIRTIO_NET_F_CTRL_RX_EXTRA feature has been negotiated,
the device MUST support the following VIRTIO_NET_CTRL_RX class
commands:

- VIRTIO_NET_CTRL_RX_ALLUNI turns all-unicast receive on and
  off. The command-specific-data is one byte containing 0 (off) or
  1 (on). When all-unicast receive is on the device SHOULD allow
  all incoming unicast packets.

- VIRTIO_NET_CTRL_RX_NOMULTI suppresses multicast receive.
  The command-specific-data is one byte containing 0 (multicast
  receive allowed) or 1 (multicast receive suppressed).
  When multicast receive is suppressed, the device SHOULD NOT
  send multicast packets to the driver.
  This SHOULD take effect even if VIRTIO_NET_CTRL_RX_ALLMULTI is on.
  This filter SHOULD NOT apply to broadcast packets.

- VIRTIO_NET_CTRL_RX_NOUNI suppresses unicast receive.
  The command-specific-data is one byte containing 0 (unicast
  receive allowed) or 1 (unicast receive suppressed).
  When unicast receive is suppressed, the device SHOULD NOT
  send unicast packets to the driver.
  This SHOULD take effect even if VIRTIO_NET_CTRL_RX_ALLUNI is on.

- VIRTIO_NET_CTRL_RX_NOBCAST suppresses broadcast receive.
  The command-specific-data is one byte containing 0 (broadcast
  receive allowed) or 1 (broadcast receive suppressed).
  When broadcast receive is suppressed, the device SHOULD NOT
  send broadcast packets to the driver.
  This SHOULD take effect even if VIRTIO_NET_CTRL_RX_ALLMULTI is on.

(drivernormative:device-types-network-device-device-operation-control-virtqueue-packet-receive-filtering)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Packet Receive Filtering

If the VIRTIO_NET_F_CTRL_RX feature has not been negotiated,
the driver MUST NOT issue commands VIRTIO_NET_CTRL_RX_PROMISC or
VIRTIO_NET_CTRL_RX_ALLMULTI.

If the VIRTIO_NET_F_CTRL_RX_EXTRA feature has not been negotiated,
the driver MUST NOT issue commands
 VIRTIO_NET_CTRL_RX_ALLUNI,
 VIRTIO_NET_CTRL_RX_NOMULTI,
 VIRTIO_NET_CTRL_RX_NOUNI or
 VIRTIO_NET_CTRL_RX_NOBCAST.

(sec:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering)=
#### Setting MAC Address Filtering

If the VIRTIO_NET_F_CTRL_RX feature is negotiated, the driver can
send control commands for MAC address filtering.

```c
struct virtio_net_ctrl_mac {
        le32 entries;
        u8 macs[entries][6];
};

#define VIRTIO_NET_CTRL_MAC    1
 #define VIRTIO_NET_CTRL_MAC_TABLE_SET        0
 #define VIRTIO_NET_CTRL_MAC_ADDR_SET         1
```

The device can filter incoming packets by any number of destination
MAC addresses[^fn3]. This table is set using the class
VIRTIO_NET_CTRL_MAC and the command VIRTIO_NET_CTRL_MAC_TABLE_SET. The
command-specific-data is two variable length tables of 6-byte MAC
addresses (as described in struct virtio_net_ctrl_mac). The first table contains unicast addresses, and the second
contains multicast addresses.

The VIRTIO_NET_CTRL_MAC_ADDR_SET command is used to set the
default MAC address which rx filtering
accepts (and if VIRTIO_NET_F_MAC has been negotiated,
this will be reflected in `mac` in config space).

The command-specific-data for VIRTIO_NET_CTRL_MAC_ADDR_SET is
the 6-byte MAC address.

(devicenormative:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Setting MAC Address Filtering

The device MUST have an empty MAC filtering table on reset.

The device MUST update the MAC filtering table before it consumes
the VIRTIO_NET_CTRL_MAC_TABLE_SET command.

The device MUST update `mac` in config space before it consumes
the VIRTIO_NET_CTRL_MAC_ADDR_SET command, if VIRTIO_NET_F_MAC has
been negotiated.

The device SHOULD drop incoming packets which have a destination MAC which
matches neither the `mac` (or that set with VIRTIO_NET_CTRL_MAC_ADDR_SET)
nor the MAC filtering table.

(drivernormative:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Setting MAC Address Filtering

If VIRTIO_NET_F_CTRL_RX has not been negotiated,
the driver MUST NOT issue VIRTIO_NET_CTRL_MAC class commands.

If VIRTIO_NET_F_CTRL_RX has been negotiated,
the driver SHOULD issue VIRTIO_NET_CTRL_MAC_ADDR_SET
to set the default mac if it is different from `mac`.

The driver MUST follow the VIRTIO_NET_CTRL_MAC_TABLE_SET command
by a le32 number, followed by that number of non-multicast
MAC addresses, followed by another le32 number, followed by
that number of multicast addresses.  Either number MAY be 0.

(sec:device-types-network-device-device-operation-control-virtqueue-setting-mac-address-filtering-legacy-interface-setting-mac-address-filtering)=
##### Legacy Interface: Setting MAC Address Filtering

When using the legacy interface, transitional devices and drivers
MUST format `entries` in struct virtio_net_ctrl_mac
according to the native endian of the guest rather than
(necessarily when not using the legacy interface) little-endian.

Legacy drivers that didn't negotiate VIRTIO_NET_F_CTRL_MAC_ADDR
changed `mac` in config space when NIC is accepting
incoming packets. These drivers always wrote the mac value from
first to last byte, therefore after detecting such drivers,
a transitional device MAY defer MAC update, or MAY defer
processing incoming packets until driver writes the last byte
of `mac` in the config space.

(sec:device-types-network-device-device-operation-control-virtqueue-vlan-filtering)=
#### VLAN Filtering

If the driver negotiates the VIRTIO_NET_F_CTRL_VLAN feature, it
can control a VLAN filter table in the device. The VLAN filter
table applies only to VLAN tagged packets.

When VIRTIO_NET_F_CTRL_VLAN is negotiated, the device starts with
an empty VLAN filter table.

::::{note}
Similar to the MAC address based filtering, the VLAN filtering
is also best-effort: unwanted packets could still arrive.
::::

```c
#define VIRTIO_NET_CTRL_VLAN       2
 #define VIRTIO_NET_CTRL_VLAN_ADD             0
 #define VIRTIO_NET_CTRL_VLAN_DEL             1
```

Both the VIRTIO_NET_CTRL_VLAN_ADD and VIRTIO_NET_CTRL_VLAN_DEL
command take a little-endian 16-bit VLAN id as the command-specific-data.

VIRTIO_NET_CTRL_VLAN_ADD command adds the specified VLAN to the
VLAN filter table.

VIRTIO_NET_CTRL_VLAN_DEL command removes the specified VLAN from
the VLAN filter table.

(devicenormative:device-types-network-device-device-operation-control-virtqueue-vlan-filtering)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: VLAN Filtering

When VIRTIO_NET_F_CTRL_VLAN is not negotiated, the device MUST
accept all VLAN tagged packets.

When VIRTIO_NET_F_CTRL_VLAN is negotiated, the device MUST
accept all VLAN tagged packets whose VLAN tag is present in
the VLAN filter table and SHOULD drop all VLAN tagged packets
whose VLAN tag is absent in the VLAN filter table.

(sec:device-types-network-device-device-operation-control-virtqueue-vlan-filtering-legacy-interface-vlan-filtering)=
##### Legacy Interface: VLAN Filtering

When using the legacy interface, transitional devices and drivers
MUST format the VLAN id
according to the native endian of the guest rather than
(necessarily when not using the legacy interface) little-endian.

(sec:device-types-network-device-device-operation-control-virtqueue-gratuitous-packet-sending)=
#### Gratuitous Packet Sending

If the driver negotiates the VIRTIO_NET_F_GUEST_ANNOUNCE (depends
on VIRTIO_NET_F_CTRL_VQ), the device can ask the driver to send gratuitous
packets; this is usually done after the guest has been physically
migrated, and needs to announce its presence on the new network
links. (As hypervisor does not have the knowledge of guest
network configuration (eg. tagged vlan) it is simplest to prod
the guest in this way).

```c
#define VIRTIO_NET_CTRL_ANNOUNCE       3
 #define VIRTIO_NET_CTRL_ANNOUNCE_ACK             0
```

The driver checks VIRTIO_NET_S_ANNOUNCE bit in the device configuration `status` field
when it notices the changes of device configuration. The
command VIRTIO_NET_CTRL_ANNOUNCE_ACK is used to indicate that
driver has received the notification and device clears the
VIRTIO_NET_S_ANNOUNCE bit in `status`.

Processing this notification involves:

1. Sending the gratuitous packets (eg. ARP) or marking there are pending
     gratuitous packets to be sent and letting deferred routine to
     send them.

2. Sending VIRTIO_NET_CTRL_ANNOUNCE_ACK command through control
     vq.

(drivernormative:device-types-network-device-device-operation-control-virtqueue-gratuitous-packet-sending)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Gratuitous Packet Sending

If the driver negotiates VIRTIO_NET_F_GUEST_ANNOUNCE, it SHOULD notify
network peers of its new location after it sees the VIRTIO_NET_S_ANNOUNCE bit
in `status`.  The driver MUST send a command on the command queue
with class VIRTIO_NET_CTRL_ANNOUNCE and command VIRTIO_NET_CTRL_ANNOUNCE_ACK.

(devicenormative:device-types-network-device-device-operation-control-virtqueue-gratuitous-packet-sending)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Gratuitous Packet Sending

If VIRTIO_NET_F_GUEST_ANNOUNCE is negotiated, the device MUST clear the
VIRTIO_NET_S_ANNOUNCE bit in `status` upon receipt of a command buffer
with class VIRTIO_NET_CTRL_ANNOUNCE and command VIRTIO_NET_CTRL_ANNOUNCE_ACK
before marking the buffer as used.

(sec:device-types-network-device-device-operation-control-virtqueue-device-operation-in-multiqueue-mode)=
#### Device operation in multiqueue mode

This specification defines the following modes that a device MAY implement for operation with multiple transmit/receive virtqueues:

- Automatic receive steering as defined in {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode>`.
   If a device supports this mode, it offers the VIRTIO_NET_F_MQ feature bit.

- Receive-side scaling as defined in {numref}`{number} <devicenormative:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-rss-processing>`.
   If a device supports this mode, it offers the VIRTIO_NET_F_RSS feature bit.

A device MAY support one of these features or both. The driver MAY negotiate any set of these features that the device supports.

Multiqueue is disabled by default.

The driver enables multiqueue by sending a command using `class` VIRTIO_NET_CTRL_MQ. The `command` selects the mode of multiqueue operation, as follows:

```c
#define VIRTIO_NET_CTRL_MQ    4
 #define VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET        0 (for automatic receive steering)
 #define VIRTIO_NET_CTRL_MQ_RSS_CONFIG          1 (for configurable receive steering)
 #define VIRTIO_NET_CTRL_MQ_HASH_CONFIG         2 (for configurable hash calculation)
```

If more than one multiqueue mode is negotiated, the resulting device configuration is defined by the last command sent by the driver.

(sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode)=
#### Automatic receive steering in multiqueue mode

If the driver negotiates the VIRTIO_NET_F_MQ feature bit (depends on VIRTIO_NET_F_CTRL_VQ), it MAY transmit outgoing packets on one
of the multiple transmitq1... transmitqN and ask the device to
queue incoming packets into one of the multiple receiveq1... receiveqN
depending on the packet flow.

The driver enables multiqueue by
sending the VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET command, specifying
the number of the transmit and receive queues to be used up to
`max_virtqueue_pairs`; subsequently,
transmitq1... transmitqn and receiveq1... receiveqn where
n=`virtqueue_pairs` MAY be used.

```c
struct virtio_net_ctrl_mq_pairs_set {
       le16 virtqueue_pairs;
};
#define VIRTIO_NET_CTRL_MQ_VQ_PAIRS_MIN        1
#define VIRTIO_NET_CTRL_MQ_VQ_PAIRS_MAX        0x8000
```

When multiqueue is enabled by VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET command, the device MUST use automatic receive steering
based on packet flow. Programming of the receive steering
classificator is implicit. After the driver transmitted a packet of a
flow on transmitqX, the device SHOULD cause incoming packets for that flow to
be steered to receiveqX. For uni-directional protocols, or where
no packets have been transmitted yet, the device MAY steer a packet
to a random queue out of the specified receiveq1... receiveqn.

Multiqueue is disabled by VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET with `virtqueue_pairs` to 1 (this is
the default) and waiting for the device to use the command buffer.

(drivernormative:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Automatic receive steering in multiqueue mode

The driver MUST configure the virtqueues before enabling them with the
VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET command.

The driver MUST NOT request a `virtqueue_pairs` of 0 or
greater than `max_virtqueue_pairs` in the device configuration space.

The driver MUST queue packets only on any transmitq1 before the
VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET command.

The driver MUST NOT queue packets on transmit queues greater than
`virtqueue_pairs` once it has placed the VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET command in the available ring.

(devicenormative:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Automatic receive steering in multiqueue mode

After initialization of reset, the device MUST queue packets only on receiveq1.

The device MUST NOT queue packets on receive queues greater than
`virtqueue_pairs` once it has placed the
VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET command in a used buffer.

If the destination receive queue is being reset (See {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`),
the device SHOULD re-select another random queue. If all receive queues are
being reset, the device MUST drop the packet.

(sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode-legacy-interface-automatic-receive-steering-in-multiqueue-mode)=
##### Legacy Interface: Automatic receive steering in multiqueue mode

When using the legacy interface, transitional devices and drivers
MUST format `virtqueue_pairs`
according to the native endian of the guest rather than
(necessarily when not using the legacy interface) little-endian.

(sec:device-types-network-device-device-operation-control-virtqueue-automatic-receive-steering-in-multiqueue-mode-hash-calculation)=
##### Hash calculation

If VIRTIO_NET_F_HASH_REPORT was negotiated and the device uses automatic receive steering,
the device MUST support a command to configure hash calculation parameters.

The driver provides parameters for hash calculation as follows:

`class` VIRTIO_NET_CTRL_MQ, `command` VIRTIO_NET_CTRL_MQ_HASH_CONFIG.

The `command-specific-data` has following format:

```c
struct virtio_net_hash_config {
    le32 hash_types;
    le16 reserved[4];
    u8 hash_key_length;
    u8 hash_key_data[hash_key_length];
};
```

Field `hash_types` contains a bitmask of allowed hash types as
defined in
{numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-supported-enabled-hash-types>`.
Initially the device has all hash types disabled and reports only VIRTIO_NET_HASH_REPORT_NONE.

Field `reserved` MUST contain zeroes. It is defined to make the structure to match the layout of virtio_net_rss_config structure,
defined in {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss>`.

Fields `hash_key_length` and `hash_key_data` define the key to be used in hash calculation.

(sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss)=
#### Receive-side scaling (RSS)

A device offers the feature VIRTIO_NET_F_RSS if it supports RSS receive steering with Toeplitz hash calculation and configurable parameters.

A driver queries RSS capabilities of the device by reading device configuration as defined in {numref}`{number} <sec:device-types-network-device-device-configuration-layout>`

(sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-setting-rss-parameters)=
##### Setting RSS parameters

Driver sends a VIRTIO_NET_CTRL_MQ_RSS_CONFIG command using the following format for `command-specific-data`:

```c
struct rss_rq_id {
   le16 vq_index_1_16: 15; /* Bits 1 to 16 of the virtqueue index */
   le16 reserved: 1; /* Set to zero */
};

struct virtio_net_rss_config {
    le32 hash_types;
    le16 indirection_table_mask;
    struct rss_rq_id unclassified_queue;
    struct rss_rq_id indirection_table[indirection_table_length];
    le16 max_tx_vq;
    u8 hash_key_length;
    u8 hash_key_data[hash_key_length];
};
```

Field `hash_types` contains a bitmask of allowed hash types as
defined in
{numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets-supported-enabled-hash-types>`.

Field `indirection_table_mask` is a mask to be applied to
the calculated hash to produce an index in the
`indirection_table` array.
Number of entries in `indirection_table` is (`indirection_table_mask` + 1).

`rss_rq_id` is a receive virtqueue id. `vq_index_1_16`
consists of bits 1 to 16 of a virtqueue index. For example, a
`vq_index_1_16` value of 3 corresponds to virtqueue index 6,
which maps to receiveq4.

Field `unclassified_queue` specifies the receive virtqueue id in which to
place unclassified packets.

Field `indirection_table` is an array of receive virtqueues ids.

A driver sets `max_tx_vq` to inform a device how many transmit virtqueues it may use (transmitq1... transmitq `max_tx_vq`).

Fields `hash_key_length` and `hash_key_data` define the key to be used in hash calculation.

(drivernormative:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Setting RSS parameters

A driver MUST NOT send the VIRTIO_NET_CTRL_MQ_RSS_CONFIG command if the feature VIRTIO_NET_F_RSS has not been negotiated.

A driver MUST fill the `indirection_table` array only with
enabled receive virtqueues ids.

The number of entries in `indirection_table` (`indirection_table_mask` + 1) MUST be a power of two.

A driver MUST use `indirection_table_mask` values that are less than `rss_max_indirection_table_length` reported by a device.

A driver MUST NOT set any VIRTIO_NET_HASH_TYPE_ flags that are not supported by a device.

(devicenormative:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss-rss-processing)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: RSS processing

The device MUST determine the destination queue for a network packet as follows:

- Calculate the hash of the packet as defined in {numref}`{number} <sec:device-types-network-device-device-operation-processing-of-incoming-packets-hash-calculation-for-incoming-packets>`.

- If the device did not calculate the hash for the specific packet, the device directs the packet to the receiveq specified by `unclassified_queue` of virtio_net_rss_config structure.

- Apply `indirection_table_mask` to the calculated hash
  and use the result as the index in the indirection table to get
  the destination receive virtqueue id.

- If the destination receive queue is being reset (See {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`), the device MUST drop the packet.

(sec:device-types-network-device-device-operation-control-virtqueue-rss-context)=
#### RSS Context

An RSS context consists of configurable parameters specified by {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-receive-side-scaling-rss>`.

The RSS configuration supported by VIRTIO_NET_F_RSS is considered the default RSS configuration.

The device offers the feature VIRTIO_NET_F_RSS_CONTEXT if it supports one or multiple RSS contexts
(excluding the default RSS configuration) and configurable parameters.

(sec:device-types-network-device-device-operation-control-virtqueue-rss-context-querying-rss-context-capability)=
##### Querying RSS Context Capability

```c
#define VIRTNET_RSS_CTX_CTRL 9
 #define VIRTNET_RSS_CTX_CTRL_CAP_GET  0
 #define VIRTNET_RSS_CTX_CTRL_ADD      1
 #define VIRTNET_RSS_CTX_CTRL_MOD      2
 #define VIRTNET_RSS_CTX_CTRL_DEL      3

struct virtnet_rss_ctx_cap {
    le16 max_rss_contexts;
}
```

Field `max_rss_contexts` specifies the maximum number of RSS contexts {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue-rss-context>` supported by the device.

The driver queries the RSS context capability of the device by sending the command VIRTNET_RSS_CTX_CTRL_CAP_GET
with the structure virtnet_rss_ctx_cap.

For the command VIRTNET_RSS_CTX_CTRL_CAP_GET, the structure virtnet_rss_ctx_cap is write-only for the device.

(sec:device-types-network-device-device-operation-control-virtqueue-rss-context-setting-rss-context-parameters)=
##### Setting RSS Context Parameters

```c
struct virtnet_rss_ctx_add_modify {
    le16 rss_ctx_id;
    u8 reserved[6];
    struct virtio_net_rss_config rss;
};

struct virtnet_rss_ctx_del {
    le16 rss_ctx_id;
};
```

RSS context parameters:

- `rss_ctx_id`: ID of the specific RSS context.

- `rss`: RSS context parameters of the specific RSS context whose id is `rss_ctx_id`.

`reserved` is reserved and it is ignored by the device.

If the feature VIRTIO_NET_F_RSS_CONTEXT has been negotiated, the driver can send the following
VIRTNET_RSS_CTX_CTRL class commands:

1. VIRTNET_RSS_CTX_CTRL_ADD: use the structure virtnet_rss_ctx_add_modify to
          add an RSS context configured as `rss` and id as `rss_ctx_id` for the device.

2. VIRTNET_RSS_CTX_CTRL_MOD: use the structure virtnet_rss_ctx_add_modify to
          configure parameters of the RSS context whose id is `rss_ctx_id` as `rss` for the device.

3. VIRTNET_RSS_CTX_CTRL_DEL: use the structure virtnet_rss_ctx_del to delete
          the RSS context whose id is `rss_ctx_id` for the device.

For commands VIRTNET_RSS_CTX_CTRL_ADD and VIRTNET_RSS_CTX_CTRL_MOD, the structure virtnet_rss_ctx_add_modify is read-only for the device.
For the command VIRTNET_RSS_CTX_CTRL_DEL, the structure virtnet_rss_ctx_del is read-only for the device.

(devicenormative:device-types-network-device-device-operation-control-virtqueue-rss-context)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: RSS Context

The device MUST set `max_rss_contexts` to at least 1 if it offers VIRTIO_NET_F_RSS_CONTEXT.

Upon reset, the device MUST clear all previously configured RSS contexts.

(drivernormative:device-types-network-device-device-operation-control-virtqueue-rss-context)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: RSS Context

The driver MUST have negotiated the VIRTIO_NET_F_RSS_CONTEXT feature when issuing the VIRTNET_RSS_CTX_CTRL class commands.

The driver MUST set `rss_ctx_id` to between 1 and `max_rss_contexts` inclusive.

The driver MUST NOT send the command VIRTIO_NET_CTRL_MQ_VQ_PAIRS_SET when the device has successfully configured at least one RSS context.

(sec:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration)=
#### Offloads State Configuration

If the VIRTIO_NET_F_CTRL_GUEST_OFFLOADS feature is negotiated, the driver can
send control commands for dynamic offloads state configuration.

(sec:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration-setting-offloads-state)=
##### Setting Offloads State

To configure the offloads, the following layout structure and
definitions are used:

```c
le64 offloads;

#define VIRTIO_NET_F_GUEST_CSUM       1
#define VIRTIO_NET_F_GUEST_TSO4       7
#define VIRTIO_NET_F_GUEST_TSO6       8
#define VIRTIO_NET_F_GUEST_ECN        9
#define VIRTIO_NET_F_GUEST_UFO        10
#define VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO  46
#define VIRTIO_NET_F_GUEST_UDP_TUNNEL_GSO_CSUM 47
#define VIRTIO_NET_F_GUEST_USO4       54
#define VIRTIO_NET_F_GUEST_USO6       55

#define VIRTIO_NET_CTRL_GUEST_OFFLOADS       5
 #define VIRTIO_NET_CTRL_GUEST_OFFLOADS_SET   0
```

The class VIRTIO_NET_CTRL_GUEST_OFFLOADS has one command:
VIRTIO_NET_CTRL_GUEST_OFFLOADS_SET applies the new offloads configuration.

le64 value passed as command data is a bitmask, bits set define
offloads to be enabled, bits cleared - offloads to be disabled.

There is a corresponding device feature for each offload. Upon feature
negotiation corresponding offload gets enabled to preserve backward
compatibility.

(drivernormative:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration-setting-offloads-state)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Setting Offloads State

A driver MUST NOT enable an offload for which the appropriate feature
has not been negotiated.

(sec:device-types-network-device-device-operation-control-virtqueue-offloads-state-configuration-setting-offloads-state-legacy-interface-setting-offloads-state)=
##### Legacy Interface: Setting Offloads State

When using the legacy interface, transitional devices and drivers
MUST format `offloads`
according to the native endian of the guest rather than
(necessarily when not using the legacy interface) little-endian.

(sec:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing)=
#### Notifications Coalescing

If the VIRTIO_NET_F_NOTF_COAL feature is negotiated, the driver can
send commands VIRTIO_NET_CTRL_NOTF_COAL_TX_SET and VIRTIO_NET_CTRL_NOTF_COAL_RX_SET
for notification coalescing.

If the VIRTIO_NET_F_VQ_NOTF_COAL feature is negotiated, the driver can
send commands VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET and VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET
for virtqueue notification coalescing.

```c
struct virtio_net_ctrl_coal {
    le32 max_packets;
    le32 max_usecs;
};

struct virtio_net_ctrl_coal_vq {
    le16 vq_index;
    le16 reserved;
    struct virtio_net_ctrl_coal coal;
};

#define VIRTIO_NET_CTRL_NOTF_COAL 6
 #define VIRTIO_NET_CTRL_NOTF_COAL_TX_SET  0
 #define VIRTIO_NET_CTRL_NOTF_COAL_RX_SET 1
 #define VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET 2
 #define VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET 3
```

Coalescing parameters:

- `vq_index`: The virtqueue index of an enabled transmit or receive virtqueue.

- `max_usecs` for RX: Maximum number of microseconds to delay a RX notification.

- `max_usecs` for TX: Maximum number of microseconds to delay a TX notification.

- `max_packets` for RX: Maximum number of packets to receive before a RX notification.

- `max_packets` for TX: Maximum number of packets to send before a TX notification.

`reserved` is reserved and it is ignored by the device.

Read/Write attributes for coalescing parameters:

- For commands VIRTIO_NET_CTRL_NOTF_COAL_TX_SET and VIRTIO_NET_CTRL_NOTF_COAL_RX_SET, the structure virtio_net_ctrl_coal is write-only for the driver.

- For the command VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET, the structure virtio_net_ctrl_coal_vq is write-only for the driver.

- For the command VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET, `vq_index` and `reserved` are write-only
        for the driver, and the structure virtio_net_ctrl_coal is read-only for the driver.

The class VIRTIO_NET_CTRL_NOTF_COAL has the following commands:

1. VIRTIO_NET_CTRL_NOTF_COAL_TX_SET: use the structure virtio_net_ctrl_coal to set the `max_usecs` and `max_packets` parameters for all transmit virtqueues.

2. VIRTIO_NET_CTRL_NOTF_COAL_RX_SET: use the structure virtio_net_ctrl_coal to set the `max_usecs` and `max_packets` parameters for all receive virtqueues.

3. VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET: use the structure virtio_net_ctrl_coal_vq to set the `max_usecs` and `max_packets` parameters
                                           for an enabled transmit/receive virtqueue whose index is `vq_index`.

4. VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET: use the structure virtio_net_ctrl_coal_vq to get the `max_usecs` and `max_packets` parameters
                                           for an enabled transmit/receive virtqueue whose index is `vq_index`.

The device may generate notifications more or less frequently than specified by set commands of the VIRTIO_NET_CTRL_NOTF_COAL class.

If coalescing parameters are being set, the device applies the last coalescing parameters set for a
virtqueue, regardless of the command used to set the parameters. Use the following command sequence
with two pairs of virtqueues as an example:
Each of the following commands sets `max_usecs` and `max_packets` parameters for virtqueues.

- Command1: VIRTIO_NET_CTRL_NOTF_COAL_RX_SET sets coalescing parameters for virtqueues having index 0 and index 2. Virtqueues having index 1 and index 3 retain their previous parameters.

- Command2: VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET with `vq_index` = 0 sets coalescing parameters for virtqueue having index 0. Virtqueue having index 2 retains the parameters from command1.

- Command3: VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET with `vq_index` = 0, the device responds with coalescing parameters of vq_index 0 set by command2.

- Command4: VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET with `vq_index` = 1 sets coalescing parameters for virtqueue having index 1. Virtqueue having index 3 retains its previous parameters.

- Command5: VIRTIO_NET_CTRL_NOTF_COAL_TX_SET sets coalescing parameters for virtqueues having index 1 and index 3, and overrides the parameters set by command4.

- Command6: VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET with `vq_index` = 1, the device responds with coalescing parameters of index 1 set by command5.

(sec:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing-operation)=
##### Operation

The device sends a used buffer notification once the notification conditions are met and if the notifications are not suppressed as explained in {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression>`.

When the device has non-zero `max_usecs` and non-zero `max_packets`, it starts counting microseconds and packets upon receiving/sending a packet.
The device counts packets and microseconds for each receive virtqueue and transmit virtqueue separately.
In this case, the notification conditions are met when `max_usecs` microseconds elapse, or upon sending/receiving `max_packets` packets, whichever happens first.
Afterwards, the device waits for the next packet and starts counting packets and microseconds again.

When the device has `max_usecs` = 0 or `max_packets` = 0, the notification conditions are met after every packet received/sent.

(sec:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing-rx-example)=
##### RX Example

If, for example:

- `max_usecs` = 10.

- `max_packets` = 15.

then each receive virtqueue of a device will operate as follows:

- The device will count packets received on each virtqueue until it accumulates 15, or until 10 microseconds elapsed since the first one was received.

- If the notifications are not suppressed by the driver, the device will send an used buffer notification, otherwise, the device will not send an used buffer notification as long as the notifications are suppressed.

(sec:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing-tx-example)=
##### TX Example

If, for example:

- `max_usecs` = 10.

- `max_packets` = 15.

then each transmit virtqueue of a device will operate as follows:

- The device will count packets sent on each virtqueue until it accumulates 15, or until 10 microseconds elapsed since the first one was sent.

- If the notifications are not suppressed by the driver, the device will send an used buffer notification, otherwise, the device will not send an used buffer notification as long as the notifications are suppressed.

(sec:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing-notifications-when-coalescing-parameters-change)=
##### Notifications When Coalescing Parameters Change

When the coalescing parameters of a device change, the device needs to check if the new notification conditions are met and send a used buffer notification if so.

For example, `max_packets` = 15 for a device with a single transmit virtqueue: if the device sends 10 packets and afterwards receives a
VIRTIO_NET_CTRL_NOTF_COAL_TX_SET command with `max_packets` = 8, then the notification condition is immediately considered to be met;
the device needs to immediately send a used buffer notification, if the notifications are not suppressed by the driver.

(drivernormative:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Notifications Coalescing

The driver MUST set `vq_index` to the virtqueue index of an enabled transmit or receive virtqueue.

The driver MUST have negotiated the VIRTIO_NET_F_NOTF_COAL feature when issuing commands VIRTIO_NET_CTRL_NOTF_COAL_TX_SET and VIRTIO_NET_CTRL_NOTF_COAL_RX_SET.

The driver MUST have negotiated the VIRTIO_NET_F_VQ_NOTF_COAL feature when issuing commands VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET and VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET.

The driver MUST ignore the values of coalescing parameters received from the VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET command if the device responds with VIRTIO_NET_ERR.

(devicenormative:device-types-network-device-device-operation-control-virtqueue-notifications-coalescing)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Notifications Coalescing

The device MUST ignore `reserved`.

The device SHOULD respond to VIRTIO_NET_CTRL_NOTF_COAL_TX_SET and VIRTIO_NET_CTRL_NOTF_COAL_RX_SET commands with VIRTIO_NET_ERR if it was not able to change the parameters.

The device MUST respond to the VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET command with VIRTIO_NET_ERR if it was not able to change the parameters.

The device MUST respond to VIRTIO_NET_CTRL_NOTF_COAL_VQ_SET and VIRTIO_NET_CTRL_NOTF_COAL_VQ_GET commands with
VIRTIO_NET_ERR if the designated virtqueue is not an enabled transmit or receive virtqueue.

Upon disabling and re-enabling a transmit virtqueue, the device MUST set the coalescing parameters of the virtqueue
to those configured through the VIRTIO_NET_CTRL_NOTF_COAL_TX_SET command, or, if the driver did not set any TX coalescing parameters, to 0.

Upon disabling and re-enabling a receive virtqueue, the device MUST set the coalescing parameters of the virtqueue
to those configured through the VIRTIO_NET_CTRL_NOTF_COAL_RX_SET command, or, if the driver did not set any RX coalescing parameters, to 0.

The behavior of the device in response to set commands of the VIRTIO_NET_CTRL_NOTF_COAL class is best-effort:
the device MAY generate notifications more or less frequently than specified.

A device SHOULD NOT send used buffer notifications to the driver if the notifications are suppressed, even if the notification conditions are met.

Upon reset, a device MUST initialize all coalescing parameters to 0.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics)=
#### Device Statistics

If the VIRTIO_NET_F_DEVICE_STATS feature is negotiated, the driver can obtain
device statistics from the device by using the following command.

Different types of virtqueues have different statistics. The statistics of the
receiveq are different from those of the transmitq.

The statistics of a certain type of virtqueue are also divided into multiple types
because different types require different features. This enables the expansion
of new statistics.

In one command, the driver can obtain the statistics of one or multiple virtqueues.
Additionally, the driver can obtain multiple type statistics of each virtqueue.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-query-statistic-capabilities)=
##### Query Statistic Capabilities

```c
#define VIRTIO_NET_CTRL_STATS         8
#define VIRTIO_NET_CTRL_STATS_QUERY   0
#define VIRTIO_NET_CTRL_STATS_GET     1

struct virtio_net_stats_capabilities {

#define VIRTIO_NET_STATS_TYPE_CVQ       (1 << 32)

#define VIRTIO_NET_STATS_TYPE_RX_BASIC  (1 << 0)
#define VIRTIO_NET_STATS_TYPE_RX_CSUM   (1 << 1)
#define VIRTIO_NET_STATS_TYPE_RX_GSO    (1 << 2)
#define VIRTIO_NET_STATS_TYPE_RX_SPEED  (1 << 3)

#define VIRTIO_NET_STATS_TYPE_TX_BASIC  (1 << 16)
#define VIRTIO_NET_STATS_TYPE_TX_CSUM   (1 << 17)
#define VIRTIO_NET_STATS_TYPE_TX_GSO    (1 << 18)
#define VIRTIO_NET_STATS_TYPE_TX_SPEED  (1 << 19)

    le64 supported_stats_types[1];
}
```

To obtain device statistic capability, use the VIRTIO_NET_CTRL_STATS_QUERY
command. When the command completes successfully, `command-specific-result`
is in the format of `struct virtio_net_stats_capabilities`.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-get-statistics)=
##### Get Statistics

```c
struct virtio_net_ctrl_queue_stats {
       struct {
           le16 vq_index;
           le16 reserved[3];
           le64 types_bitmap[1];
       } stats[];
};

struct virtio_net_stats_reply_hdr {
#define VIRTIO_NET_STATS_TYPE_REPLY_CVQ       32

#define VIRTIO_NET_STATS_TYPE_REPLY_RX_BASIC  0
#define VIRTIO_NET_STATS_TYPE_REPLY_RX_CSUM   1
#define VIRTIO_NET_STATS_TYPE_REPLY_RX_GSO    2
#define VIRTIO_NET_STATS_TYPE_REPLY_RX_SPEED  3

#define VIRTIO_NET_STATS_TYPE_REPLY_TX_BASIC  16
#define VIRTIO_NET_STATS_TYPE_REPLY_TX_CSUM   17
#define VIRTIO_NET_STATS_TYPE_REPLY_TX_GSO    18
#define VIRTIO_NET_STATS_TYPE_REPLY_TX_SPEED  19
    u8 type;
    u8 reserved;
    le16 vq_index;
    le16 reserved1;
    le16 size;
}
```

To obtain device statistics, use the VIRTIO_NET_CTRL_STATS_GET command with the
`command-specific-data` which is in the format of
`struct virtio_net_ctrl_queue_stats`. When the command completes
successfully, `command-specific-result` contains multiple statistic
results, each statistic result has the `struct virtio_net_stats_reply_hdr`
as the header.

The fields of the `struct virtio_net_ctrl_queue_stats`:

vq_index
: The index of the virtqueue to obtain the statistics.

types_bitmap
: This is a bitmask of the types of statistics to be obtained. Therefore, a
          `stats` inside `struct virtio_net_ctrl_queue_stats` may
          indicate multiple statistic replies for the virtqueue.

The fields of the `struct virtio_net_stats_reply_hdr`:

type
: The type of the reply statistic.

vq_index
: The virtqueue index of the reply statistic.

size
: The number of bytes for the statistics entry including size of `struct virtio_net_stats_reply_hdr`.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-controlq-statistics)=
##### Controlq Statistics

The structure corresponding to the controlq statistics is
`struct virtio_net_stats_cvq`. The corresponding type is
VIRTIO_NET_STATS_TYPE_CVQ. This is for the controlq.

```c
struct virtio_net_stats_cvq {
    struct virtio_net_stats_reply_hdr hdr;

    le64 command_num;
    le64 ok_num;
};
```

command_num
: The number of commands received by the device including the current command.

ok_num
: The number of commands completed successfully by the device including the current command.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-receiveq-basic-statistics)=
##### Receiveq Basic Statistics

The structure corresponding to the receiveq basic statistics is
`struct virtio_net_stats_rx_basic`. The corresponding type is
VIRTIO_NET_STATS_TYPE_RX_BASIC. This is for the receiveq.

Receiveq basic statistics do not require any feature. As long as the device supports
VIRTIO_NET_F_DEVICE_STATS, the following are the receiveq basic statistics.

```c
struct virtio_net_stats_rx_basic {
    struct virtio_net_stats_reply_hdr hdr;

    le64 rx_notifications;

    le64 rx_packets;
    le64 rx_bytes;

    le64 rx_interrupts;

    le64 rx_drops;
    le64 rx_drop_overruns;
};
```

The packets described below were all presented on the specified virtqueue.

rx_notifications
: The number of driver notifications received by the device for this
          receiveq.

rx_packets
: This is the number of packets passed to the driver by the device.

rx_bytes
: This is the bytes of packets passed to the driver by the device.

rx_interrupts
: The number of interrupts generated by the device for this receiveq.

rx_drops
: This is the number of packets dropped by the device. The count includes
          all types of packets dropped by the device.

rx_drop_overruns
: This is the number of packets dropped by the device when no more
          descriptors were available.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-transmitq-basic-statistics)=
##### Transmitq Basic Statistics

The structure corresponding to the transmitq basic statistics is
`struct virtio_net_stats_tx_basic`. The corresponding type is
VIRTIO_NET_STATS_TYPE_TX_BASIC. This is for the transmitq.

Transmitq basic statistics do not require any feature. As long as the device supports
VIRTIO_NET_F_DEVICE_STATS, the following are the transmitq basic statistics.

```c
struct virtio_net_stats_tx_basic {
    struct virtio_net_stats_reply_hdr hdr;

    le64 tx_notifications;

    le64 tx_packets;
    le64 tx_bytes;

    le64 tx_interrupts;

    le64 tx_drops;
    le64 tx_drop_malformed;
};
```

The packets described below are all for a specific virtqueue.

tx_notifications
: The number of driver notifications received by the device for this
          transmitq.

tx_packets
: This is the number of packets sent by the device (not the packets
          got from the driver).

tx_bytes
: This is the number of bytes sent by the device for all the sent packets
          (not the bytes sent got from the driver).

tx_interrupts
: The number of interrupts generated by the device for this transmitq.

tx_drops
: The number of packets dropped by the device. The count includes all
          types of packets dropped by the device.

tx_drop_malformed
: The number of packets dropped by the device, when the descriptors are
          malformed. For example, the buffer is too short.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-receiveq-csum-statistics)=
##### Receiveq CSUM Statistics

The structure corresponding to the receiveq checksum statistics is
`struct virtio_net_stats_rx_csum`. The corresponding type is
VIRTIO_NET_STATS_TYPE_RX_CSUM. This is for the receiveq.

Only after the VIRTIO_NET_F_GUEST_CSUM is negotiated, the receiveq checksum
statistics can be obtained.

```c
struct virtio_net_stats_rx_csum {
    struct virtio_net_stats_reply_hdr hdr;

    le64 rx_csum_valid;
    le64 rx_needs_csum;
    le64 rx_csum_none;
    le64 rx_csum_bad;
};
```

The packets described below were all presented on the specified virtqueue.

rx_csum_valid
: The number of packets with VIRTIO_NET_HDR_F_DATA_VALID.

rx_needs_csum
: The number of packets with VIRTIO_NET_HDR_F_NEEDS_CSUM.

rx_csum_none
: The number of packets without hardware checksum. The packet here refers
          to the non-TCP/UDP packet that the device cannot recognize.

rx_csum_bad
: The number of packets with checksum mismatch.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-transmitq-csum-statistics)=
##### Transmitq CSUM Statistics

The structure corresponding to the transmitq checksum statistics is
`struct virtio_net_stats_tx_csum`. The corresponding type is
VIRTIO_NET_STATS_TYPE_TX_CSUM. This is for the transmitq.

Only after the VIRTIO_NET_F_CSUM is negotiated, the transmitq checksum
statistics can be obtained.

The following are the transmitq checksum statistics:

```c
struct virtio_net_stats_tx_csum {
    struct virtio_net_stats_reply_hdr hdr;

    le64 tx_csum_none;
    le64 tx_needs_csum;
};
```

The packets described below are all for a specific virtqueue.

tx_csum_none
: The number of packets which do not require hardware checksum.

tx_needs_csum
: The number of packets which require checksum calculation by the device.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-receiveq-gso-statistics)=
##### Receiveq GSO Statistics

The structure corresponding to the receivq GSO statistics is
`struct virtio_net_stats_rx_gso`. The corresponding type is
VIRTIO_NET_STATS_TYPE_RX_GSO. This is for the receiveq.

If one or more of the VIRTIO_NET_F_GUEST_TSO4, VIRTIO_NET_F_GUEST_TSO6
have been negotiated, the receiveq GSO statistics can be obtained.

GSO packets refer to packets passed by the device to the driver where
`gso_type` is not VIRTIO_NET_HDR_GSO_NONE.

```c
struct virtio_net_stats_rx_gso {
    struct virtio_net_stats_reply_hdr hdr;

    le64 rx_gso_packets;
    le64 rx_gso_bytes;
    le64 rx_gso_packets_coalesced;
    le64 rx_gso_bytes_coalesced;
};
```

The packets described below were all presented on the specified virtqueue.

rx_gso_packets
: The number of the GSO packets received by the device.

rx_gso_bytes
: The bytes of the GSO packets received by the device.
          This includes the header size of the GSO packet.

rx_gso_packets_coalesced
: The number of the GSO packets coalesced by the device.

rx_gso_bytes_coalesced
: The bytes of the GSO packets coalesced by the device.
          This includes the header size of the GSO packet.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-transmitq-gso-statistics)=
##### Transmitq GSO Statistics

The structure corresponding to the transmitq GSO statistics is
`struct virtio_net_stats_tx_gso`. The corresponding type is
VIRTIO_NET_STATS_TYPE_TX_GSO. This is for the transmitq.

If one or more of the VIRTIO_NET_F_HOST_TSO4, VIRTIO_NET_F_HOST_TSO6,
VIRTIO_NET_F_HOST_USO options have been negotiated, the transmitq GSO statistics
can be obtained.

GSO packets refer to packets passed by the driver to the device where
`gso_type` is not VIRTIO_NET_HDR_GSO_NONE.
See more {numref}`{number} <sec:device-types-network-device-device-operation-packet-transmission>`.

```c
struct virtio_net_stats_tx_gso {
    struct virtio_net_stats_reply_hdr hdr;

    le64 tx_gso_packets;
    le64 tx_gso_bytes;
    le64 tx_gso_segments;
    le64 tx_gso_segments_bytes;
    le64 tx_gso_packets_noseg;
    le64 tx_gso_bytes_noseg;
};
```

The packets described below are all for a specific virtqueue.

tx_gso_packets
: The number of the GSO packets sent by the device.

tx_gso_bytes
: The bytes of the GSO packets sent by the device.

tx_gso_segments
: The number of segments prepared from GSO packets.

tx_gso_segments_bytes
: The bytes of segments prepared from GSO packets.

tx_gso_packets_noseg
: The number of the GSO packets without segmentation.

tx_gso_bytes_noseg
: The bytes of the GSO packets without segmentation.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-receiveq-speed-statistics)=
##### Receiveq Speed Statistics

The structure corresponding to the receiveq speed statistics is
`struct virtio_net_stats_rx_speed`. The corresponding type is
VIRTIO_NET_STATS_TYPE_RX_SPEED. This is for the receiveq.

The device has the allowance for the speed. If VIRTIO_NET_F_SPEED_DUPLEX has
been negotiated, the driver can get this by `speed`. When the received
packets bitrate exceeds the `speed`, some packets may be dropped by the
device.

```c
struct virtio_net_stats_rx_speed {
    struct virtio_net_stats_reply_hdr hdr;

    le64 rx_packets_allowance_exceeded;
    le64 rx_bytes_allowance_exceeded;
};
```

The packets described below were all presented on the specified virtqueue.

rx_packets_allowance_exceeded
: The number of the packets dropped by the device due to the received
          packets bitrate exceeding the `speed`.

rx_bytes_allowance_exceeded
: The bytes of the packets dropped by the device due to the received
          packets bitrate exceeding the `speed`.

(sec:device-types-network-device-device-operation-control-virtqueue-device-statistics-transmitq-speed-statistics)=
##### Transmitq Speed Statistics

The structure corresponding to the transmitq speed statistics is
`struct virtio_net_stats_tx_speed`. The corresponding type is
VIRTIO_NET_STATS_TYPE_TX_SPEED. This is for the transmitq.

The device has the allowance for the speed. If VIRTIO_NET_F_SPEED_DUPLEX has
been negotiated, the driver can get this by `speed`. When the transmit
packets bitrate exceeds the `speed`, some packets may be dropped by the
device.

```c
struct virtio_net_stats_tx_speed {
    struct virtio_net_stats_reply_hdr hdr;

    le64 tx_packets_allowance_exceeded;
    le64 tx_bytes_allowance_exceeded;
};
```

The packets described below were all presented on the specified virtqueue.

tx_packets_allowance_exceeded
: The number of the packets dropped by the device due to the transmit packets
          bitrate exceeding the `speed`.

tx_bytes_allowance_exceeded
: The bytes of the packets dropped by the device due to the transmit packets
          bitrate exceeding the `speed`.

(devicenormative:device-types-network-device-device-operation-control-virtqueue-device-statistics)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Device Statistics

When the VIRTIO_NET_F_DEVICE_STATS feature is negotiated, the device MUST reply
to the command VIRTIO_NET_CTRL_STATS_QUERY with the
`struct virtio_net_stats_capabilities`. `supported_stats_types`
includes all the statistic types supported by the device.

If `struct virtio_net_ctrl_queue_stats` is incorrect (such as the
following), the device MUST set `ack` to VIRTIO_NET_ERR. Even if there is
only one error, the device MUST fail the entire command.

- `vq_index` exceeds the queue range.

- `types_bitmap` contains unknown types.

- One or more of the bits present in `types_bitmap` is not valid
          for the specified virtqueue.

- The feature corresponding to the specified `types_bitmap` was
          not negotiated.

The device MUST set the actual size of the bytes occupied by the reply to the
`size` of the `hdr`. And the device MUST set the `type` and
the `vq_index` of the statistic header.

The `command-specific-result` buffer allocated by the driver may be
smaller or bigger than all the statistics specified by
`struct virtio_net_ctrl_queue_stats`. The device MUST fill up only upto
the valid bytes.

The statistics counter replied by the device MUST wrap around to zero by the
device on the overflow.

(drivernormative:device-types-network-device-device-operation-control-virtqueue-device-statistics)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Device Statistics

The types contained in the `types_bitmap` MUST be queried from the device
via command VIRTIO_NET_CTRL_STATS_QUERY.

`types_bitmap` in `struct virtio_net_ctrl_queue_stats` MUST be valid to the
vq specified by `vq_index`.

The `command-specific-result` buffer allocated by the driver MUST have
enough capacity to store all the statistics reply headers defined in
`struct virtio_net_ctrl_queue_stats`. If the
`command-specific-result` buffer is fully utilized by the device but some
replies are missed, it is possible that some statistics may exceed the capacity
of the driver's records. In such cases, the driver should allocate additional
space for the `command-specific-result` buffer.

(sec:device-types-network-device-device-operation-flow-filter)=
### Flow filter

A network device can support one or more flow filter rules. Each flow filter rule
is applied by matching a packet and then taking an action, such as directing the packet
to a specific receiveq or dropping the packet. An example of a match is
matching on specific source and destination IP addresses.

A flow filter rule is a device resource object that consists of a key,
a processing priority, and an action to either direct a packet to a
receive queue or drop the packet.

Each rule uses a classifier. The key is matched against the packet using
a classifier, defining which fields in the packet are matched.
A classifier resource object consists of one or more field selectors, each with
a type that specifies the header fields to be matched against, and a mask.
The mask can match whole fields or parts of a field in a header. Each
rule resource object depends on the classifier resource object.

When a packet is received, relevant fields are extracted
(in the same way) from both the packet and the key according to the
classifier. The resulting field contents are then compared -
if they are identical the rule action is taken, if they are not, the rule is ignored.

Multiple flow filter rules are part of a group. The rule resource object
depends on the group. Each rule within a
group has a rule priority, and each group also has a group priority. For a
packet, a group with the highest priority is selected first. Within a group,
rules are applied from highest to lowest priority, until one of the rules
matches the packet and an action is taken. If all the rules within a group
are ignored, the group with the next highest priority is selected, and so on.

The device and the driver indicates flow filter resource limits using the capability
{numref}`{number} <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-resource-cap>` specifying the limits on the number of flow filter rule,
group and classifier resource objects. The capability {numref}`{number} <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap>` specifies which selectors the device supports.
The driver indicates the selectors it is using by setting the flow
filter selector capability, prior to adding any resource objects.

The capability {numref}`{number} <par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-action-cap>` specifies which actions the device supports.

The driver controls the flow filter rule, classifier and group resource objects using
administration commands described in
{numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects>`.

(sec:sec-device-types-network-device-device-operation-flow-filter-packet-processing-order)=
#### Packet processing order

Note that flow filter rules are applied after MAC/VLAN filtering. Flow filter
rules take precedence over steering: if a flow filter rule results in an action,
the steering configuration does not apply. The steering configuration only applies
to packets for which no flow filter rule action was performed. For example,
incoming packets can be processed in the following order:

- apply steering configuration received using control virtqueue commands
        VIRTIO_NET_CTRL_RX, VIRTIO_NET_CTRL_MAC and VIRTIO_NET_CTRL_VLAN.

- apply flow filter rules if any.

- if no filter rule applied, apply steering configuration received using command
        VIRTIO_NET_CTRL_MQ_RSS_CONFIG or as per automatic receive steering.

Some incoming packet processing examples:

- If the packet is dropped by the flow filter rule, RSS
        steering is ignored for the packet.

- If the packet is directed to a specific receiveq using flow filter rule,
        the RSS steering is ignored for the packet.

- If a packet is dropped due to the VIRTIO_NET_CTRL_MAC configuration,
        both flow filter rules and the RSS steering are ignored for the packet.

- If a packet does not match any flow filter rules,
        the RSS steering is used to select the receiveq for the packet (if enabled).

- If there are two flow filter groups configured as group_A and group_B
        with respective group priorities as 4, and 5; flow filter rules of
        group_B are applied first having highest group priority, if there is a match,
        the flow filter rules of group_A are ignored; if there is no match for
        the flow filter rules in group_B, the flow filter rules of next level group_A are applied.

(par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities)=
#### Device and driver capabilities

(par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-resource-cap)=
##### VIRTIO_NET_FF_RESOURCE_CAP

The capability VIRTIO_NET_FF_RESOURCE_CAP indicates the flow filter resource limits.
`cap_specific_data` is in the format
`struct virtio_net_ff_cap_data`.

```c
struct virtio_net_ff_cap_data {
        le32 groups_limit;
        le32 classifiers_limit;
        le32 rules_limit;
        le32 rules_per_group_limit;
        u8 last_rule_priority;
        u8 selectors_per_classifier_limit;
        u8 reserved[2];
};
```

`groups_limit`, and `classifiers_limit` represent the maximum
number of flow filter groups and classifiers, respectively, that the driver can create.
 `rules_limit` is the maximum number of
flow fiilter rules that the driver can create across all the groups.
`rules_per_group_limit` is the maximum number of flow filter rules that the driver
can create for each flow filter group.

`last_rule_priority` is the highest priority that can be assigned to a
flow filter rule.

`selectors_per_classifier_limit` is the maximum number of selectors
that a classifier can have.

`reserved` is reserved and set to zero.

(par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap)=
##### VIRTIO_NET_FF_SELECTOR_CAP

The capability VIRTIO_NET_FF_SELECTOR_CAP lists the supported selectors and the
supported packet header fields for each selector.
`cap_specific_data` is in the format `struct virtio_net_ff_cap_mask_data`.

(lst:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap-virtio-net-ff-selector)=
```c
struct virtio_net_ff_selector {
        u8 type;
        u8 flags;
        u8 reserved[2];
        u8 length;
        u8 reserved1[3];
        u8 mask[];
};

struct virtio_net_ff_cap_mask_data {
        u8 count;
        u8 reserved[7];
        struct virtio_net_ff_selector selectors[];
};

#define VIRTIO_NET_FF_MASK_F_PARTIAL_MASK (1 << 0)
```

`count` indicates number of valid entries in the `selectors` array.
`selectors[]` is an array of supported selectors. Within each array entry:
`type` specifies the type of the packet header, as defined in table
{numref}`table:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap-flow-filter-selector-types`. `mask` specifies which fields of the
packet header can be matched in a flow filter rule.

Each `type` is also listed in table
{numref}`table:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap-flow-filter-selector-types`. `mask` is a byte array
in network byte order. For example, when `type` is VIRTIO_NET_FF_MASK_TYPE_IPV6,
the `mask` is in the format {ref}`IPv6 Header Format <intro:ipv6-header-format>`.

If partial masking is not set, then all bits in each field have to be either all 0s
to ignore this field or all 1s to match on this field. If partial masking is set,
then any combination of bits can bit set to match on these bits.
For example, when a selector `type` is VIRTIO_NET_FF_MASK_TYPE_ETH, if
`mask[0-12]` are zero and `mask[13-14]` are 0xff (all 1s), it
indicates that matching is only supported for `EtherType` of
`Ethernet MAC frame`, matching is not supported for
`Destination Address` and `Source Address`.

The entries in the array `selectors` are ordered by
`type`, with each `type` value only appearing once.

`length` is the length of a dynamic array `mask` in bytes.
`reserved` and `reserved1` are reserved and set to zero.

::::{list-table} Flow filter selector types
:name: table:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap-flow-filter-selector-types
:header-rows: 1

* - Type
  - Name
  - Description
* - 0x0
  - -
  - Reserved
* - 0x1
  - VIRTIO_NET_FF_MASK_TYPE_ETH
  - 14 bytes of frame header starting from destination address described in {ref}`IEEE 802.3-2022 <intro:ieee-802-3-2022>`
* - 0x2
  - VIRTIO_NET_FF_MASK_TYPE_IPV4
  - 20 bytes of {ref}`IPv4: Internet Header Format <intro:internet-header-format>`
* - 0x3
  - VIRTIO_NET_FF_MASK_TYPE_IPV6
  - 40 bytes of {ref}`IPv6 Header Format <intro:ipv6-header-format>`
* - 0x4
  - VIRTIO_NET_FF_MASK_TYPE_TCP
  - 20 bytes of {ref}`TCP Header Format <intro:tcp-header-format>`
* - 0x5
  - VIRTIO_NET_FF_MASK_TYPE_UDP
  - 8 bytes of UDP header described in {ref}`UDP <intro:udp>`
* - 0x6
  - VIRTIO_NET_FF_MASK_TYPE_ESP
  - 8 bytes of ESP header
* - 0x7 - 0xFF
  -
  - Reserved for future
::::

When VIRTIO_NET_FF_MASK_F_PARTIAL_MASK (bit 0) is set, it indicates that
partial masking is supported for all the fields of the selector identified by `type`.

For the selector `type` VIRTIO_NET_FF_MASK_TYPE_IPV4, if a partial mask is unsupported,
then matching on an individual bit of `Flags` in the
`IPv4: Internet Header Format` is unsupported. `Flags` has to match as a whole
if it is supported.

For the selector `type` VIRTIO_NET_FF_MASK_TYPE_IPV4, `mask` includes fields
up to the `Destination Address`; that is, `Options` and
`Padding` are excluded.

For the selector `type` VIRTIO_NET_FF_MASK_TYPE_IPV6, the `Next Header` field
of the `mask` corresponds to the `Next Header` in the packet
when `IPv6 Extension Headers` are not present. When the packet includes
one or more `IPv6 Extension Headers`, the `Next Header` field of
the `mask` corresponds to the `Next Header` of the last
`IPv6 Extension Header` in the packet.

For the selector `type` VIRTIO_NET_FF_MASK_TYPE_TCP, `Control bits`
are treated as individual fields for matching; that is, matching individual
`Control bits` does not depend on the partial mask support.

(par:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-action-cap)=
##### VIRTIO_NET_FF_ACTION_CAP

The capability VIRTIO_NET_FF_ACTION_CAP lists the supported actions in a rule.
`cap_specific_data` is in the format `struct virtio_net_ff_cap_actions`.

```c
struct virtio_net_ff_actions {
        u8 count;
        u8 reserved[7];
        u8 actions[];
};
```

`actions` is an array listing all possible actions.
The entries in the array are ordered from the smallest to the largest,
with each supported value appearing exactly once. Each entry can have the
following values:

::::{list-table} Flow filter rule actions
:name: table:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-action-cap-flow-filter-rule-actions
:header-rows: 1

* - Action
  - Name
  - Description
* - 0x0
  - -
  - reserved
* - 0x1
  - VIRTIO_NET_FF_ACTION_DROP
  - Matching packet will be dropped by the device
* - 0x2
  - VIRTIO_NET_FF_ACTION_DIRECT_RX_VQ
  - Matching packet will be directed to a receive queue
* - 0x3
  - VIRTIO_NET_FF_ACTION_IPSEC
  - Matching packet will undergo IPsec processing
* - 0x4
  - VIRTIO_NET_FF_ACTION_IPSEC_RECIRCULATE
  - Matching packet will first undergo IPsec processing, followed by the flow filter rules again
* - 0x5 - 0xFF
  -
  - Reserved for future
::::

(par:device-types-network-device-device-operation-flow-filter-resource-objects)=
#### Resource objects

(par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-group)=
##### VIRTIO_NET_RESOURCE_OBJ_FF_GROUP

A flow filter group contains between 0 and `rules_limit` rules, as specified by the
capability VIRTIO_NET_FF_RESOURCE_CAP. For the flow filter group object both
`resource_obj_specific_data` and
`resource_obj_specific_result` are in the format
`struct virtio_net_resource_obj_ff_group`.

```c
struct virtio_net_resource_obj_ff_group {
        le16 group_priority;
};
```

`group_priority` specifies the priority for the group. Each group has a
distinct priority. For each incoming packet, the device tries to apply rules
from groups from higher `group_priority` value to lower, until either a
rule matches the packet or all groups have been tried.

(par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-classifier)=
##### VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER

A classifier is used to match a flow filter key against a packet. The
classifier defines the desired packet fields to match, and is represented by
the VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER device resource object.

For the flow filter classifier object both `resource_obj_specific_data` and
`resource_obj_specific_result` are in the format
`struct virtio_net_resource_obj_ff_classifier`.

```c
struct virtio_net_resource_obj_ff_classifier {
        u8 count;
        u8 reserved[7];
        struct virtio_net_ff_selector selectors[];
};
```

A classifier is an array of `selectors`. The number of selectors in the
array is indicated by `count`. The selector has a type that specifies
the header fields to be matched against, and a mask.
See {ref}`Listing <lst:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-selector-cap-virtio-net-ff-selector>`
for details about selectors.

The first selector is always VIRTIO_NET_FF_MASK_TYPE_ETH. When there are multiple
selectors, a second selector can be either VIRTIO_NET_FF_MASK_TYPE_IPV4
or VIRTIO_NET_FF_MASK_TYPE_IPV6. If the third selector exists, it can be set to
VIRTIO_NET_FF_MASK_TYPE_UDP, VIRTIO_NET_FF_MASK_TYPE_TCP and VIRTIO_NET_FF_MASK_TYPE_ESP.
For example, to match a Ethernet IPv6 UDP packet,
`selectors[0].type` is set to VIRTIO_NET_FF_MASK_TYPE_ETH, `selectors[1].type`
is set to VIRTIO_NET_FF_MASK_TYPE_IPV6 and `selectors[2].type` is
set to VIRTIO_NET_FF_MASK_TYPE_UDP; accordingly, `selectors[0].mask[0-13]` is
for Ethernet header fields, `selectors[1].mask[0-39]` is set for IPV6 header
and `selectors[2].mask[0-7]` is set for UDP header.

When there are multiple selectors, the type of the (N+1){sup}`th` selector
affects the mask of the (N){sup}`th` selector. If
`count` is 2 or more, all the mask bits within `selectors[0]`
corresponding to `EtherType` of an Ethernet header are set.

If `count` is more than 2:

- if `selector[1].type` is, VIRTIO_NET_FF_MASK_TYPE_IPV4, then, all the mask bits within
  `selector[1]` for `Protocol` is set.

- if `selector[1].type` is, VIRTIO_NET_FF_MASK_TYPE_IPV6, then, all the mask bits within
  `selector[1]` for `Next Header` is set.

If for a given packet header field, a subset of bits of a field is to be matched,
and if the partial mask is supported, the flow filter
mask object can specify a mask which has fewer bits set than the packet header
field size. For example, a partial mask for the Ethernet header source mac
address can be of 1-bit for multicast detection instead of 48-bits.

(par:device-types-network-device-device-operation-flow-filter-resource-objects-virtio-net-resource-obj-ff-rule)=
##### VIRTIO_NET_RESOURCE_OBJ_FF_RULE

Each flow filter rule resource object comprises a key, a priority, and an action.
For the flow filter rule object,
`resource_obj_specific_data` and
`resource_obj_specific_result` are in the format
`struct virtio_net_resource_obj_ff_rule`.

```c
struct virtio_net_resource_obj_ff_rule {
        le32 group_id;
        le32 classifier_id;
        u8 rule_priority;
        u8 key_length; /* length of key in bytes */
        u8 action;
        u8 reserved;
        le16 vq_index;
        u8 reserved1[2];
        u8 keys[][];
};
```

`group_id` is the resource object ID of the flow filter group to which
this rule belongs. `classifier_id` is the resource object ID of the
classifier used to match a packet against the `key`.

`rule_priority` denotes the priority of the rule within the group
specified by the `group_id`.
Rules within the group are applied from the highest to the lowest priority
until a rule matches the packet and an
action is taken. Rules with the same priority can be applied in any order.

`reserved` and `reserved1` are reserved and set to 0.

`keys[][]` is an array of keys to match against packets, using
the classifier specified by `classifier_id`. Each entry (key) comprises
a byte array, and they are located one immediately after another.
The size (number of entries) of the array is exactly the same as that of
`selectors` in the classifier, or in other words, `count`
in the classifier.

`key_length` specifies the total length of `keys` in bytes.
In other words, it equals the sum total of `length` of all
selectors in `selectors` in the classifier specified by
`classifier_id`.

For example, if a classifier object's `selectors[0].type` is
VIRTIO_NET_FF_MASK_TYPE_ETH and `selectors[1].type` is
VIRTIO_NET_FF_MASK_TYPE_IPV6,
then selectors[0].length is 14 and selectors[1].length is 40.
Accordingly, the `key_length` is set to 54.
This setting indicates that the `key` array's length is 54 bytes
comprising a first byte array of 14 bytes for the
Ethernet MAC header in bytes 0-13, immediately followed by 40 bytes for the
IPv6 header in bytes 14-53.

When there are multiple selectors in the classifier object, the key bytes
for (N){sup}`th` selector are set so that
(N+1){sup}`th` selector can be matched.

If `count` is 2 or more, key bytes of `EtherType`
are set according to {ref}`IEEE 802 Ethertypes <intro:ieee-802-ethertypes>`
for VIRTIO_NET_FF_MASK_TYPE_IPV4 or VIRTIO_NET_FF_MASK_TYPE_IPV6 respectively.

If `count` is more than 2, when `selector[1].type` is
VIRTIO_NET_FF_MASK_TYPE_IPV4 or VIRTIO_NET_FF_MASK_TYPE_IPV6, key
bytes of `Protocol` or `Next Header` is set as per
`Protocol Numbers` defined {ref}`IANA Protocol Numbers <intro:iana-protocol-numbers>`
respectively.

`action` is the action to take when a packet matches the
`key` using the `classifier_id`. Supported actions are described in
{numref}`table:device-types-network-device-device-operation-flow-filter-device-and-driver-capabilities-virtio-net-ff-action-cap-flow-filter-rule-actions`.

`vq_index` specifies a receive virtqueue. When the `action` is set
to VIRTIO_NET_FF_ACTION_DIRECT_RX_VQ, and the packet matches the `key`,
the matching packet is directed to this virtqueue.

Note that at most one action is ever taken for a given packet. If a rule is
applied and an action is taken, the action of other rules is not taken.

(devicenormative:device-types-network-device-device-operation-flow-filter)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Flow filter

When the device supports flow filter operations,

- the device MUST set VIRTIO_NET_FF_RESOURCE_CAP, VIRTIO_NET_FF_SELECTOR_CAP
  and VIRTIO_NET_FF_ACTION_CAP capability in the `supported_caps` in the
  command VIRTIO_ADMIN_CMD_CAP_SUPPORT_QUERY.

- the device MUST support the administration commands
  VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE,
  VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY, VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY,
  VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY for the resource types
  VIRTIO_NET_RESOURCE_OBJ_FF_GROUP, VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER and
  VIRTIO_NET_RESOURCE_OBJ_FF_RULE.

When any of the VIRTIO_NET_FF_RESOURCE_CAP, VIRTIO_NET_FF_SELECTOR_CAP, or
VIRTIO_NET_FF_ACTION_CAP capability is disabled, the device SHOULD set
`status` to VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE for the commands
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE,
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY, VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY,
and VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY. These commands apply to the resource
`type` of VIRTIO_NET_RESOURCE_OBJ_FF_GROUP, VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER, and
VIRTIO_NET_RESOURCE_OBJ_FF_RULE.

The device SHOULD set `status` to VIRTIO_ADMIN_STATUS_EINVAL for the
command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE when the resource `type`
is VIRTIO_NET_RESOURCE_OBJ_FF_GROUP, if a flow filter group already exists
with the supplied `group_priority`.

The device SHOULD set `status` to VIRTIO_ADMIN_STATUS_ENOSPC for the
command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE when the resource `type`
is VIRTIO_NET_RESOURCE_OBJ_FF_GROUP, if the number of flow filter group
objects in the device exceeds the lower of the configured driver
capabilities `groups_limit` and `rules_per_group_limit`.

The device SHOULD set `status` to VIRTIO_ADMIN_STATUS_ENOSPC for the
command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE when the resource `type` is
VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER, if the number of flow filter selector
objects in the device exceeds the configured driver capability
`classifiers_limit`.

The device SHOULD set `status` to VIRTIO_ADMIN_STATUS_EBUSY for the
command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY for a flow filter group when
the flow filter group has one or more flow filter rules depending on it.

The device SHOULD set `status` to VIRTIO_ADMIN_STATUS_EBUSY for the
command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY for a flow filter classifier when
the flow filter classifier has one or more flow filter rules depending on it.

The device SHOULD fail the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE for the
flow filter rule resource object if,

- `vq_index` is not a valid receive virtqueue index for
  the VIRTIO_NET_FF_ACTION_DIRECT_RX_VQ action,

- `priority` is greater than or equal to
        `last_rule_priority`,

- `id` is greater than or equal to `rules_limit` or
        greater than or equal to `rules_per_group_limit`, whichever is lower,

- the length of `keys` and the length of all the mask bytes of
        `selectors[].mask` as referred by `classifier_id` differs,

- the supplied `action` is not supported in the capability VIRTIO_NET_FF_ACTION_CAP.

When the flow filter directs a packet to the virtqueue identified by
`vq_index` and if the receive virtqueue is reset, the device
MUST drop such packets.

Upon applying a flow filter rule to a packet, the device MUST STOP any further
application of rules and cease applying any other steering configurations.

For multiple flow filter groups, the device MUST apply the rules from
the group with the highest priority. If any rule from this group is applied,
the device MUST ignore the remaining groups. If none of the rules from the
highest priority group match, the device MUST apply the rules from
the group with the next highest priority, until either a rule matches or
all groups have been attempted.

The device MUST apply the rules within the group from the highest to the
lowest priority until a rule matches the packet, and the device MUST take
the action. If an action is taken, the device MUST not take any other
action for this packet.

The device MAY apply the rules with the same `rule_priority` in any
order within the group.

The device MUST process incoming packets in the following order:

- apply the steering configuration received using control virtqueue
        commands VIRTIO_NET_CTRL_RX, VIRTIO_NET_CTRL_MAC, and
        VIRTIO_NET_CTRL_VLAN.

- apply flow filter rules if any.

- if no filter rule is applied, apply the steering configuration
        received using the command VIRTIO_NET_CTRL_MQ_RSS_CONFIG
        or according to automatic receive steering.

When processing an incoming packet, if the packet is dropped at any stage, the device
MUST skip further processing.

When the device drops the packet due to the configuration done using the control
virtqueue commands VIRTIO_NET_CTRL_RX or VIRTIO_NET_CTRL_MAC or VIRTIO_NET_CTRL_VLAN,
the device MUST skip flow filter rules for this packet.

When the device performs flow filter match operations and if the operation
result did not have any match in all the groups, the receive packet processing
continues to next level, i.e. to apply configuration done using
VIRTIO_NET_CTRL_MQ_RSS_CONFIG command.

The device MUST support the creation of flow filter classifier objects
using the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE with `flags`
set to VIRTIO_NET_FF_MASK_F_PARTIAL_MASK;
this support is required even if all the bits of the masks are set for
a field in `selectors`, provided that partial masking is supported
for the selectors.

(drivernormative:device-types-network-device-device-operation-flow-filter)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Flow filter

The driver MUST enable VIRTIO_NET_FF_RESOURCE_CAP, VIRTIO_NET_FF_SELECTOR_CAP,
and VIRTIO_NET_FF_ACTION_CAP capabilities to use flow filter.

The driver SHOULD NOT remove a flow filter group using the command
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY when one or more flow filter rules
depend on that group. The driver SHOULD only destroy the group after
all the associated rules have been destroyed.

The driver SHOULD NOT remove a flow filter classifier using the command
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY when one or more flow filter rules
depend on the classifier. The driver SHOULD only destroy the classifier
after all the associated rules have been destroyed.

The driver SHOULD NOT add multiple flow filter rules with the same
`rule_priority` within a flow filter group, as these rules MAY match
the same packet. The driver SHOULD assign different `rule_priority`
values to different flow filter rules if multiple rules may match a single
packet.

For the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE, when creating a resource
of `type` VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER, the driver MUST set:

- `selectors[0].type` to VIRTIO_NET_FF_MASK_TYPE_ETH.

- `selectors[1].type` to VIRTIO_NET_FF_MASK_TYPE_IPV4 or
        VIRTIO_NET_FF_MASK_TYPE_IPV6 when `count` is more than 1,

- `selectors[2].type` VIRTIO_NET_FF_MASK_TYPE_UDP or
        VIRTIO_NET_FF_MASK_TYPE_TCP when `count` is more than 2.

For the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE, when creating a resource
of `type` VIRTIO_NET_RESOURCE_OBJ_FF_CLASSIFIER, the driver MUST set:

- `selectors[0].mask` bytes to all 1s for the `EtherType`
         when `count` is 2 or more.

- `selectors[1].mask` bytes to all 1s for `Protocol` or `Next Header`
         when `selector[1].type` is VIRTIO_NET_FF_MASK_TYPE_IPV4 or VIRTIO_NET_FF_MASK_TYPE_IPV6,
         and when `count` is more than 2.

For the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE, the resource `type`
VIRTIO_NET_RESOURCE_OBJ_FF_RULE, if the corresponding classifier object's
`count` is 2 or more, the driver MUST SET the `keys` bytes of
`EtherType` in accordance with
{ref}`IEEE 802 Ethertypes <intro:ieee-802-ethertypes>`
for either VIRTIO_NET_FF_MASK_TYPE_IPV4 or VIRTIO_NET_FF_MASK_TYPE_IPV6.

For the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE, when creating a resource of
`type` VIRTIO_NET_RESOURCE_OBJ_FF_RULE, if the corresponding classifier
object's `count` is more than 2, and the `selector[1].type` is either
VIRTIO_NET_FF_MASK_TYPE_IPV4 or VIRTIO_NET_FF_MASK_TYPE_IPV6, the driver MUST
set the `keys` bytes for the `Protocol` or `Next Header`
according to {ref}`IANA Protocol Numbers <intro:iana-protocol-numbers>` respectively.

The driver SHOULD set all the bits for a field in the mask of a selector in both the
capability and the classifier object, unless the VIRTIO_NET_FF_MASK_F_PARTIAL_MASK
is enabled.

(sec:device-types-network-device-device-operation-ipsec-operation)=
### IPsec Operation

A network device can support the processing of IPsec operations when
VIRTIO_NET_F_IPSEC feature is negotiated. In addition to standard packet
processing, the IPsec protocol processing is also handled by the network device.
This occurs both pre-transmit and post-receive, providing inline IPsec capabilities.

IPsec Inbound processing: In receive path the device performs decryption,
authentication, integrity checking and remove additional headers, including
tunnel header if in tunnel mode, as well as the ESP/AH header from the packet
(See {ref}`[IPSEC] <intro:ipsec>`). The resulting packet contains only the plain data.

IPsec Outbound processing: In transmit path the device performs encryption,
attach ICV, update/add IP header and add ESP/AH header/trailer to the packet
and transmit.

(par:device-types-network-device-device-operation-ipsec-operation-packet-processing-order)=
#### Packet processing order

If an IPsec action rule, either VIRTIO_NET_FF_ACTION_IPSEC or VIRTIO_NET_FF_ACTION_IPSEC_RECIRCULATE,
is matched during flow filter processing, IPsec processing is applied on the packet.
In the case of VIRTIO_NET_FF_ACTION_IPSEC_RECIRCULATE, the packet goes through IPsec processing and
is then recirculated only once to avoid the infinite loops in the device. When a packet is
recirculated, it undergoes flow filters processing again with the updated packet content.

See {numref}`{number} <sec:device-types-network-device-device-operation-flow-filter>`
for details about flow filter.

Note that there is a small race condition where a SA object might be destroyed
while a recieve packet is still inflight. The driver SHOULD handle this situation
appropriately.

(par:device-types-network-device-device-operation-ipsec-operation-device-and-driver-capabilities)=
#### Device and driver capabilities

The device and the driver indicate IPsec SA resource limits using the capability
{ref}`VIRTIO_NET_IPSEC_RESOURCE_CAP <par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-resource-cap>`
The {ref}`VIRTIO_NET_IPSEC_SA_CAP <par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap>`
capability specifies which IPsec protocol capabilities the device supports. The driver indicates
the IPsec parameters by setting the IPsec SA capability prior to adding any resource objects.

(par:device-types-network-device-device-operation-ipsec-operation-resource-objects)=
#### Resource objects

The driver controls the IPsec SA resource object using administration commands described in
{numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects>`.

The IPsec SA resource object contains necessary parameters for packet
encryption and decryption. These include the SPI, tunnel headers, IPsec mode,
IPsec options, and data specific to cipher and authentication.

See {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>`.

See {ref}`VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-inbound-sa>`.

(devicenormative:device-types-network-device-device-operation-ipsec-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: IPsec Operation

When the device supports IPsec operations,

- the device MUST set VIRTIO_NET_IPSEC_RESOURCE_CAP, VIRTIO_NET_IPSEC_SA_CAP
  capability in the `supported_caps` in the command VIRTIO_ADMIN_CMD_CAP_SUPPORT_QUERY.

- the device MUST support the administration commands
  VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE,
  VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY, VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY,
  VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY for the resource types
  VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA and VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA.

When any of the VIRTIO_NET_IPSEC_RESOURCE_CAP or VIRTIO_NET_IPSEC_SA_CAP
capability is disabled, the device MUST set `status` to
VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE for the commands
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE,
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY, VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY,
and VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY for the resource types
VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA and VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA.

The device MUST set `status` to VIRTIO_ADMIN_STATUS_EEXIT for the
command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE when the resource `type`
is VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA or VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA,
if the object already exists with the supplied `id`.

The device MUST fail the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE for the
VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA object if,

- `id` is greater than or equal to `outb_sa_limit`.

- the supplied SA parameters, such as mode, options, cipher and authentication
        algorithms are not supported in the capabitlity VIRTIO_NET_IPSEC_SA_CAP.

The device MUST fail the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE for the
VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA object if,

- `id` is greater than or equal to `inb_sa_limit`.

- the supplied SA parameters, such as mode, options, cipher and authentication
        algorithms are not supported in the capabitlity VIRTIO_NET_IPSEC_SA_CAP.

The device SHOULD maintain a table for subsequent lookups to inbound/outbound data
with the corresponding SA based on the supplied `id`.

The device MUST allow recreating the resource objects using the command
VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE which was previously destroyed using
the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY respectively without
undergoing a device reset.

The device MAY fail the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE with
the `status` set to VIRTIO_ADMIN_STATUS_EINVAL for the
VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTB_SA or VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INB_SA
commands if the resource object with the same `spi` already exists.

On device reset, the device MUST destroy all the resource objects which have been created.

(drivernormative:device-types-network-device-device-operation-ipsec-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: IPsec Operation

The driver MUST query the capabilities using VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY
to discover the capability types the device offers.

The driver MUST get VIRTIO_NET_IPSEC_RESOURCE_CAP and VIRTIO_NET_IPSEC_SA_CAP
if listed in VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY command result, using
VIRTION_ADMIN_CMD_DEVICE_CAP_GET to discover the capabilities the device is
able to offer.
The driver MUST set VIRTIO_NET_IPSEC_RESOURCE_CAP and VIRTIO_NET_IPSEC_SA_CAP
using VIRTIO_ADMIN_CMD_DEVICE_CAP_SET to indicate the device which capability
the driver uses.

For the command VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE, when creating a resource
VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA, the driver MUST set all the parameters
in `struct virtio_crypto_resource_obj_ipsec_sa` with relevant values.
And when create a resource object VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA,
the driver MUST set all the parameters except
`struct virtio_crypto_ipsec_tunnel_param`.

The driver SHOULD NOT add multiple inbound SA objects with the same `spi`.

In the outbound data path, the driver MUST ensure that packets do
not exceed the PMTU prior to transmission to the device.
(Refer to {ref}`[IPSEC] <intro:ipsec>` for a detailed description of PMTU)

(sec:device-types-network-device-legacy-interface-framing-requirements)=
### Legacy Interface: Framing Requirements

When using legacy interfaces, transitional drivers which have not
negotiated VIRTIO_F_ANY_LAYOUT MUST use a single descriptor for the
`struct virtio_net_hdr` on both transmit and receive, with the
network data in the following descriptors.

Additionally, when using the control virtqueue (see {numref}`{number} <sec:device-types-network-device-device-operation-control-virtqueue>`)
, transitional drivers which have not
negotiated VIRTIO_F_ANY_LAYOUT MUST:

- for all commands, use a single 2-byte descriptor including the first two
  fields: `class` and `command`

- for all commands except VIRTIO_NET_CTRL_MAC_TABLE_SET
  use a single descriptor including command-specific-data
  with no padding.

- for the VIRTIO_NET_CTRL_MAC_TABLE_SET command use exactly
  two descriptors including command-specific-data with no padding:
  the first of these descriptors MUST include the
  virtio_net_ctrl_mac table structure for the unicast addresses with no padding,
  the second of these descriptors MUST include the
  virtio_net_ctrl_mac table structure for the multicast addresses
  with no padding.

- for all commands, use a single 1-byte descriptor for the
  `ack` field

See {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing>`.

[^fn1]: Due to various bugs in implementations, this field is not useful
    as a guarantee of the transport header size.

[^fn2]: This case is not handled by some older hardware, so is called out
    specifically in the protocol.

[^fn3]: Since there are no guarantees, it can use a hash filter or
    silently switch to allmulti or promiscuous mode if it is given too
    many addresses.

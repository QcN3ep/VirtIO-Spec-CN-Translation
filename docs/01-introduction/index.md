# Introduction

This document describes the specifications of the “virtio” family of
devices. These devices are found in virtual environments, yet by
design they look like physical devices to the guest
within the virtual machine - and this
document treats them as such. This similarity allows the guest to use standard
drivers and discovery mechanisms.

The purpose of virtio and this specification is that virtual
environments and guests should have a straightforward, efficient,
standard and extensible mechanism for virtual devices, rather
than boutique per-environment or per-OS mechanisms.

Straightforward:
: Virtio devices use normal bus mechanisms of
    interrupts and DMA which should be familiar to any device driver
    author. There is no exotic page-flipping or COW mechanism: it's just
    a normal device.[^fn1]

Efficient:
: Virtio devices consist of rings of descriptors
    for both input and output, which are neatly laid out to avoid cache
    effects from both driver and device writing to the same cache
    lines.

Standard:
: Virtio makes no assumptions about the environment in which
    it operates, beyond supporting the bus to which device is attached.
    In this specification, virtio
    devices are implemented over MMIO, Channel I/O and PCI bus transports
  [^fn2], earlier drafts
    have been implemented on other buses not included here.

Extensible:
: Virtio devices contain feature bits which are
    acknowledged by the guest operating system during device setup.
    This allows forwards and backwards compatibility: the device
    offers all the features it knows about, and the driver
    acknowledges those it understands and wishes to use.

(sec:normative-references)=
## Normative References

::::{list-table}

* - (intro:rfc2119)=
    **[RFC2119]**
  - Bradner S., “Key words for use in RFCs to Indicate Requirement
    Levels”, BCP 14, RFC 2119, March 1997.

    <http://www.ietf.org/rfc/rfc2119.txt>
* - (intro:rfc4122)=
    **[RFC4122]**
  - Leach, P., Mealling, M., and R. Salz, “A Universally Unique
    IDentifier (UUID) URN Namespace”, RFC 4122, DOI 10.17487/RFC4122,
    July 2005.

    <http://www.ietf.org/rfc/rfc4122.txt>
* - (intro:s390-pop)=
    **[S390 PoP]**
  - z/Architecture Principles of Operation, IBM Publication SA22-7832,

    <https://www.ibm.com/docs/en/SSQ2R2_15.0.0/com.ibm.tpf.toolkit.hlasm.doc/dz9zr006.pdf>, and any future revisions
* - (intro:s390-common-i-o)=
    **[S390
    Common I/O]**
  - ESA/390 Common I/O-Device and Self-Description, IBM Publication SA22-7204,

    <https://www.ibm.com/resources/publications/OutputPubsDetails?PubID=SA22720401>, and any future revisions
* - (intro:pci)=
    **[PCI]**
  - Conventional PCI Specifications,

    <http://www.pcisig.com/specifications/conventional/>,
    	PCI-SIG
* - (intro:pcie)=
    **[PCIe]**
  - PCI Express Specifications

    <http://www.pcisig.com/specifications/pciexpress/>,
    	PCI-SIG
* - (intro:ieee-802)=
    **[IEEE 802]**
  - IEEE Standard for Local and Metropolitan Area Networks: Overview and Architecture,

    <http://www.ieee802.org/>,
    	IEEE
* - (intro:ieee-802-3-2022)=
    **[IEEE 802.3-2022]**
  - IEEE Standard for Ethernet,

    <https://doi.org/10.1109/IEEESTD.2022.9844436>,
    	IEEE 802.3-2022
* - (intro:ieee-802-ethertypes)=
    **[IEEE 802 Ethertypes]**
  - IEEE 802 Ethertypes,

    <https://www.iana.org/assignments/ieee-802-numbers/ieee-802-numbers.xhtml>,
    	IANA
* - (intro:iana-protocol-numbers)=
    **[IANA Protocol Numbers]**
  - IANA Protocol Numbers,

    <https://www.iana.org/assignments/protocol-numbers>,
    	IANA
* - (intro:sam)=
    **[SAM]**
  - SCSI Architectural Model,

    <http://www.t10.org/cgi-bin/ac.pl?t=f&f=sam4r05.pdf>
* - (intro:scsi-mmc)=
    **[SCSI MMC]**
  - SCSI Multimedia Commands,

    <http://www.t10.org/cgi-bin/ac.pl?t=f&f=mmc6r00.pdf>
* - (intro:fuse)=
    **[FUSE]**
  - Linux FUSE interface,

    <https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/tree/include/uapi/linux/fuse.h>
* - (intro:errno)=
    **[errno]**
  - Linux error names and numbers,

    <https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/tree/include/uapi/asm-generic/errno-base.h>
* - (intro:emmc)=
    **[eMMC]**
  - eMMC Electrical Standard (5.1), JESD84-B51,

    <http://www.jedec.org/sites/default/files/docs/JESD84-B51.pdf>
* - (intro:hda)=
    **[HDA]**
  - High Definition Audio Specification,

    <https://www.intel.com/content/dam/www/public/us/en/documents/product-specifications/high-definition-audio-specification.pdf>
* - (intro:i2c)=
    **[I2C]**
  - I2C-bus specification and user manual,

    <https://www.nxp.com/docs/en/user-guide/UM10204.pdf>
* - (intro:scmi)=
    **[SCMI]**
  - Arm System Control and Management Interface, DEN0056,

    <https://developer.arm.com/docs/den0056/c>, version C and any future revisions
* - (intro:rfc3447)=
    **[RFC3447]**
  - J. Jonsson.,“Public-Key Cryptography Standards (PKCS) \#1: RSA Cryptography”, February 2003.

    <https://www.ietf.org/rfc/rfc3447.txt>
* - (intro:nist)=
    **[FIPS186-3]**
  - National Institute of Standards and Technology (NIST), FIPS Publication 180-3: Secure Hash Standard, October 2008.

    <https://csrc.nist.gov/csrc/media/publications/fips/186/3/archive/2009-06-25/documents/fips_186-3.pdf>
* - (intro:rfc5915)=
    **[RFC5915]**
  - “Elliptic Curve Private Key Structure”, June 2010.

    <https://www.rfc-editor.org/rfc/rfc5915>
* - (intro:rfc6025)=
    **[RFC6025]**
  - C.Wallace., “ASN.1 Translation”, October 2010.

    <https://www.ietf.org/rfc/rfc6025.txt>
* - (intro:rfc3279)=
    **[RFC3279]**
  - W.Polk., “Algorithms and Identifiers for the Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile”, April 2002.

    <https://www.ietf.org/rfc/rfc3279.txt>
* - (intro:sec1)=
    **[SEC1]**
  - Standards for Efficient Cryptography Group(SECG), “SEC1: Elliptic Cureve Cryptography”, Version 1.0, September 2000.

    <https://www.secg.org/sec1-v2.pdf>
* - (intro:rfc2784)=
    **[RFC2784]**
  - Generic Routing Encapsulation. This protocol is only specified for IPv4 and used as either the payload or delivery protocol.

    <https://datatracker.ietf.org/doc/rfc2784/>
* - (intro:rfc2890)=
    **[RFC2890]**
  - Key and Sequence Number Extensions to {ref}`GRE <intro:rfc2784>`. This protocol describes extensions by which two fields, Key and
        Sequence Number, can be optionally carried in the {ref}`GRE <intro:rfc2784>` Header.

    <https://www.rfc-editor.org/rfc/rfc2890>
* - (intro:rfc7676)=
    **[RFC7676]**
  - IPv6 Support for Generic Routing Encapsulation (GRE). This protocol is specified for IPv6 and used as either the payload or
        delivery protocol. Note that this does not change the GRE header format or any behaviors specified by RFC 2784 or RFC 2890.

    <https://datatracker.ietf.org/doc/rfc7676/>
* - (intro:rfc8086)=
    **[GRE-in-UDP]**
  - GRE-in-UDP Encapsulation. This specifies a method of encapsulating network protocol packets within GRE and UDP headers.
        This protocol is specified for IPv4 and IPv6, and used as either the payload or delivery protocol.

    <https://www.rfc-editor.org/rfc/rfc8086>
* - (intro:vxlan)=
    **[VXLAN]**
  - Virtual eXtensible Local Area Network.

    <https://datatracker.ietf.org/doc/rfc7348/>
* - (intro:vxlan-gpe)=
    **[VXLAN-GPE]**
  - Generic Protocol Extension for VXLAN. This protocol describes extending Virtual eXtensible Local Area Network (VXLAN) via changes to the VXLAN header.

    <https://www.ietf.org/archive/id/draft-ietf-nvo3-vxlan-gpe-12.txt>
* - (intro:geneve)=
    **[GENEVE]**
  - Generic Network Virtualization Encapsulation.

    <https://datatracker.ietf.org/doc/rfc8926/>
* - (intro:ipip)=
    **[IPIP]**
  - IP Encapsulation within IP.

    <https://www.rfc-editor.org/rfc/rfc2003>
* - (intro:nvgre)=
    **[NVGRE]**
  - NVGRE: Network Virtualization Using Generic Routing Encapsulation

    <https://www.rfc-editor.org/rfc/rfc7637.html>
* - (intro:ip)=
    **[IP]**
  - INTERNET PROTOCOL

    <https://www.rfc-editor.org/rfc/rfc791>
* - (intro:internet-header-format)=
    **[Internet Header Format]**
  - Internet Header Format

    <https://datatracker.ietf.org/doc/html/rfc791#section-3.1>
* - (intro:ipv6-header-format)=
    **[IPv6 Header Format]**
  - IPv6 Header Format

    <https://www.rfc-editor.org/rfc/rfc8200#section-3>
* - (intro:udp)=
    **[UDP]**
  - User Datagram Protocol

    <https://www.rfc-editor.org/rfc/rfc768>
* - (intro:tcp)=
    **[TCP]**
  - TRANSMISSION CONTROL PROTOCOL

    <https://www.rfc-editor.org/rfc/rfc793>
* - (intro:tcp-header-format)=
    **[TCP Header Format]**
  - TCP Header Format

    <https://www.rfc-editor.org/rfc/rfc9293#name-header-format>
* - (intro:ipsec)=
    **[IPSEC]**
  - IPsec Protocol

    <https://www.rfc-editor.org/rfc/rfc4301>
* - (intro:esp)=
    **[ESP]**
  - IPsec ESP

    <https://www.rfc-editor.org/rfc/rfc4303>
* - (intro:esn)=
    **[ESN]**
  - IPsec ESN

    <https://www.rfc-editor.org/rfc/rfc4304>
* - (intro:udp-encapsulation)=
    **[UDP Encapsulation]**
  - IPsec UDP Encapsulation

    <https://www.rfc-editor.org/rfc/rfc3948>
* - (intro:can)=
    **[CAN]**
  - ISO 11898-1:2015 Road vehicles -- Controller area network (CAN) -- Part 1: Data link layer and physical signalling
* - (intro:rfc8174)=
    **[RFC8174]**
  - Leiba, B., "Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words", BCP
        14, RFC 8174, DOI 10.17487/RFC8174, May 2017

    <http://www.ietf.org/rfc/rfc8174.txt>
* - (intro:epoch)=
    **[EPOCH]**
  - POSIX.1-2024, Base Definitions, Seconds Since the Epoch

    <https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/V1_chap04.html#tag_04_19>
* - (intro:utc-sls)=
    **[UTC-SLS]**
  - UTC with Smoothed Leap Seconds (UTC-SLS)

    <https://www.cl.cam.ac.uk/~mgk25/time/utc-sls/>
::::

## Non-Normative References

::::{list-table}

* - (intro:virtio-pci-draft)=
    **[Virtio PCI Draft]**
  - Virtio PCI Draft Specification

    <http://ozlabs.org/~rusty/virtio-spec/virtio-0.9.5.pdf>
::::

(terminology)=
## Terminology

The key words “MUST”, “MUST NOT”, “REQUIRED”, “SHALL”, “SHALL NOT”,
“SHOULD”, “SHOULD NOT”, “RECOMMENDED”, “NOT RECOMMENDED”, “MAY”, and
“OPTIONAL” in this document are to be interpreted as described in
{ref}`[RFC2119] <intro:rfc2119>` and {ref}`[RFC8174] <intro:rfc8174>` when,
and only when, they appear in all capitals, as shown here.

(intro:legacy-interface-terminology)=
### Legacy Interface: Terminology

Specification drafts preceding version 1.0 of this specification
(e.g. see {ref}`[Virtio PCI Draft] <intro:virtio-pci-draft>`)
defined a similar, but different
interface between the driver and the device.
Since these are widely deployed, this specification
accommodates OPTIONAL features to simplify transition
from these earlier draft interfaces.

Specifically devices and drivers MAY support:

Legacy Interface
: is an interface specified by an earlier draft of this specification
          (before 1.0)

Legacy Device
: is a device implemented before this specification was released,
          and implementing a legacy interface on the host side

Legacy Driver
: is a driver implemented before this specification was released,
          and implementing a legacy interface on the guest side

Legacy devices and legacy drivers are not compliant with this
specification.

To simplify transition from these earlier draft interfaces,
a device MAY implement:

Transitional Device
: a device supporting both drivers conforming to this
          specification, and allowing legacy drivers.

Similarly, a driver MAY implement:

Transitional Driver
: a driver supporting both devices conforming to this
          specification, and legacy devices.

::::{note}
Legacy interfaces are not required; ie. don't implement them unless you
  have a need for backwards compatibility!
::::

Devices or drivers with no legacy compatibility are referred to as
non-transitional devices and drivers, respectively.

(sec:transition-from-earlier-specification-drafts)=
### Transition from earlier specification drafts

For devices and drivers already implementing the legacy
interface, some changes will have to be made to support this
specification.

In this case, it might be beneficial for the reader to focus on
sections tagged "Legacy Interface" in the section title.
These highlight the changes made since the earlier drafts.

(sec:structure-specifications)=
## Structure Specifications

Many device and driver in-memory structure layouts are documented using
the C struct syntax. All structures are assumed to be without additional
padding. To stress this, cases where common C compilers are known to insert
extra padding within structures are tagged using the GNU C
__attribute__((packed))  syntax.

For the integer data types used in the structure definitions, the following
conventions are used:

u8, u16, u32, u64
: An unsigned integer of the specified length in bits.

le16, le32, le64
: An unsigned integer of the specified length in bits,
  in little-endian byte order.

be16, be32, be64
: An unsigned integer of the specified length in bits,
  in big-endian byte order.

Some of the fields to be defined in this specification don't
start or don't end on a byte boundary. Such fields are called bit-fields.
A set of bit-fields is always a sub-division of an integer typed field.

Bit-fields within integer fields are always listed in order,
from the least significant to the most significant bit.  The
bit-fields are considered unsigned integers of the specified
width with the next in significance relationship of the bits
preserved.

For example:

```c
struct S {
        be16 {
                A : 15;
                B : 1;
        } x;
        be16 y;
};
```

documents the value A stored in the low 15 bit of `x` and
the value B stored in the high bit of `x`, the 16-bit
integer `x` in turn stored using the big-endian byte order
at the beginning of the structure S,
and being followed immediately by an unsigned integer `y`
stored in big-endian byte order at an offset of 2 bytes (16 bits)
from the beginning of the structure.

Note that this notation somewhat resembles the C bitfield syntax but
should not be naively converted to a bitfield notation for portable
code: it matches the way bitfields are packed by C compilers on
little-endian architectures but not the way bitfields are packed by C
compilers on big-endian architectures.

Assuming that CPU_TO_BE16 converts a 16-bit integer from a native
CPU to the big-endian byte order, the following is the equivalent
portable C code to generate a value to be stored into `x`:

```c
CPU_TO_BE16(B << 15 | A)
```

(sec:constant-specifications)=
## Constant Specifications

In many cases, numeric values used in the interface between the device
and the driver are documented using the C \#define and /* */
comment syntax. Multiple related values are grouped together with
a common name as a prefix, using _ as a separator.
Using _XXX as a suffix refers to all values in a group.
For example:

```c
/* Field Fld value A description */
#define VIRTIO_FLD_A        (1 << 0)
/* Field Fld value B description */
#define VIRTIO_FLD_B        (1 << 1)
```

documents two numeric values for a field `Fld`, with
`Fld` having value 1 referring to `A` and `Fld`
having value 2 referring to `B`.
Note that `<<` refers to the shift-left operation.

Further, in this case VIRTIO_FLD_A and VIRTIO_FLD_B
refer to values 1 and 2 of Fld respectively. Further, VIRTIO_FLD_XXX refers to
either VIRTIO_FLD_A or VIRTIO_FLD_B.

[^fn1]: This lack of page-sharing implies that the implementation of the
    device (e.g. the hypervisor or host) needs full access to the
    guest memory. Communication with untrusted parties (i.e.
    inter-guest communication) requires copying.

[^fn2]: The Linux implementation further separates the virtio
    transport code from the specific virtio drivers: these drivers are shared
    between different transports.

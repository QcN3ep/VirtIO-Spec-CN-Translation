# 引言

本文档描述了“virtio”系列设备的规范。这些设备出现于虚拟化环境中，但其设计使它们在虚拟机内的客户机眼中呈现为物理设备——本文档亦据此将其作为物理设备对待。正是这种相似性，使得客户机可以使用标准的驱动和发现机制。

virtio 及本规范的目的，在于让虚拟环境和客户机拥有一套直接、高效、标准且可扩展的虚拟设备机制，而不是每个环境或每个操作系统各自定制的小众机制。

简单直接：
: Virtio 设备使用中断与 DMA 等常规总线机制，任何设备驱动开发者都应熟悉这些机制。这里没有特殊的页切换或写时复制（COW）机制，virtio 设备就是一个普通设备。[^fn1]

高效：
: Virtio 设备由分别用于输入和输出的描述符环构成，其布局经过精心设计，以避免驱动与设备写入同一缓存行所带来的缓存副作用。

标准：
: Virtio 对其运行的环境不作任何假设，仅要求支持设备所附着的总线。在本规范中，virtio 设备通过 MMIO、Channel I/O 和 PCI 总线传输方式实现[^fn2]，早期草案版本还曾在本规范未涵盖的其他总线上得到实现。

可扩展：
: Virtio 设备包含特性位，由客户机操作系统在设备设置期间予以确认。这带来了向前与向后兼容性：设备提供其所知的一切特性，驱动则确认其中它理解并希望使用的特性。

(sec:normative-references)=
## 规范性引用

::::{list-table}
:class: reference-list

* - (intro:rfc2119)=
    **[RFC2119]**
  - Bradner S.，“RFCs 中用于指示要求等级的关键词”（Key words for use in RFCs to Indicate Requirement Levels），BCP 14，RFC 2119，1997 年 3 月。

    <http://www.ietf.org/rfc/rfc2119.txt>
* - (intro:rfc4122)=
    **[RFC4122]**
  - Leach, P.、Mealling, M. 和 R. Salz，“通用唯一标识符（UUID）URN 命名空间”（A Universally Unique IDentifier (UUID) URN Namespace），RFC 4122，DOI 10.17487/RFC4122，2005 年 7 月。

    <http://www.ietf.org/rfc/rfc4122.txt>
* - (intro:s390-pop)=
    **[S390 PoP]**
  - 《z/Architecture 操作原理》（z/Architecture Principles of Operation），IBM 出版物 SA22-7832，

    <https://www.ibm.com/docs/en/SSQ2R2_15.0.0/com.ibm.tpf.toolkit.hlasm.doc/dz9zr006.pdf>，及任何后续修订版本
* - (intro:s390-common-i-o)=
    **[S390 Common I/O]**
  - 《ESA/390 通用 I/O 设备与自描述》（ESA/390 Common I/O-Device and Self-Description），IBM 出版物 SA22-7204，

    <https://www.ibm.com/resources/publications/OutputPubsDetails?PubID=SA22720401>，及任何后续修订版本
* - (intro:pci)=
    **[PCI]**
  - 《常规 PCI 规范》（Conventional PCI Specifications），

    <http://www.pcisig.com/specifications/conventional/>，PCI-SIG
* - (intro:pcie)=
    **[PCIe]**
  - 《PCI Express 规范》（PCI Express Specifications）

    <http://www.pcisig.com/specifications/pciexpress/>，PCI-SIG
* - (intro:ieee-802)=
    **[IEEE 802]**
  - 《IEEE 局域网与城域网标准：概览与架构》（IEEE Standard for Local and Metropolitan Area Networks: Overview and Architecture），

    <http://www.ieee802.org/>，IEEE
* - (intro:ieee-802-3-2022)=
    **[IEEE 802.3-2022]**
  - 《IEEE 以太网标准》（IEEE Standard for Ethernet），

    <https://doi.org/10.1109/IEEESTD.2022.9844436>，IEEE 802.3-2022
* - (intro:ieee-802-ethertypes)=
    **[IEEE 802 Ethertypes]**
  - IEEE 802 Ethertypes（以太网类型编号），

    <https://www.iana.org/assignments/ieee-802-numbers/ieee-802-numbers.xhtml>，IANA
* - (intro:iana-protocol-numbers)=
    **[IANA Protocol Numbers]**
  - IANA 协议编号（Protocol Numbers），

    <https://www.iana.org/assignments/protocol-numbers>，IANA
* - (intro:sam)=
    **[SAM]**
  - 《SCSI 体系结构模型》（SCSI Architectural Model），

    <http://www.t10.org/cgi-bin/ac.pl?t=f&f=sam4r05.pdf>
* - (intro:scsi-mmc)=
    **[SCSI MMC]**
  - 《SCSI 多媒体命令》（SCSI Multimedia Commands），

    <http://www.t10.org/cgi-bin/ac.pl?t=f&f=mmc6r00.pdf>
* - (intro:fuse)=
    **[FUSE]**
  - Linux FUSE 接口，

    <https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/tree/include/uapi/linux/fuse.h>
* - (intro:errno)=
    **[errno]**
  - Linux 错误名称与编号，

    <https://git.kernel.org/pub/scm/linux/kernel/git/torvalds/linux.git/tree/include/uapi/asm-generic/errno-base.h>
* - (intro:emmc)=
    **[eMMC]**
  - 《eMMC 电气标准（5.1）》（eMMC Electrical Standard (5.1)），JESD84-B51，

    <http://www.jedec.org/sites/default/files/docs/JESD84-B51.pdf>
* - (intro:hda)=
    **[HDA]**
  - 《高清晰度音频规范》（High Definition Audio Specification），

    <https://www.intel.com/content/dam/www/public/us/en/documents/product-specifications/high-definition-audio-specification.pdf>
* - (intro:i2c)=
    **[I2C]**
  - 《I2C 总线规范与用户手册》（I2C-bus specification and user manual），

    <https://www.nxp.com/docs/en/user-guide/UM10204.pdf>
* - (intro:scmi)=
    **[SCMI]**
  - 《Arm 系统控制与管理接口》（Arm System Control and Management Interface），DEN0056，

    <https://developer.arm.com/docs/den0056/c>，C 版及任何后续修订版本
* - (intro:rfc3447)=
    **[RFC3447]**
  - J. Jonsson，“公钥密码标准（PKCS）\#1：RSA 密码学”（Public-Key Cryptography Standards (PKCS) \#1: RSA Cryptography），2003 年 2 月。

    <https://www.ietf.org/rfc/rfc3447.txt>
* - (intro:nist)=
    **[FIPS186-3]**
  - 美国国家标准与技术研究院（NIST），FIPS 出版物 180-3：《安全散列标准》（Secure Hash Standard），2008 年 10 月。[^tn-fips]

    <https://csrc.nist.gov/csrc/media/publications/fips/186/3/archive/2009-06-25/documents/fips_186-3.pdf>
* - (intro:rfc5915)=
    **[RFC5915]**
  - 《椭圆曲线私钥结构》（Elliptic Curve Private Key Structure），2010 年 6 月。

    <https://www.rfc-editor.org/rfc/rfc5915>
* - (intro:rfc6025)=
    **[RFC6025]**
  - C. Wallace，《ASN.1 语法转换》（ASN.1 Translation），2010 年 10 月。

    <https://www.ietf.org/rfc/rfc6025.txt>
* - (intro:rfc3279)=
    **[RFC3279]**
  - W. Polk，《互联网 X.509 公钥基础设施证书与证书撤销列表（CRL）应用规范中的算法与标识符》（Algorithms and Identifiers for the Internet X.509 Public Key Infrastructure Certificate and Certificate Revocation List (CRL) Profile），2002 年 4 月。

    <https://www.ietf.org/rfc/rfc3279.txt>
* - (intro:sec1)=
    **[SEC1]**
  - 高效密码学标准组织（SECG），“SEC1：椭圆曲线密码学”（SEC1: Elliptic Cureve Cryptography），第 1.0 版，2000 年 9 月。[^tn-sec1]

    <https://www.secg.org/sec1-v2.pdf>
* - (intro:rfc2784)=
    **[RFC2784]**
  - 通用路由封装（Generic Routing Encapsulation）。该文档仅规定了 IPv4 作为载荷协议或投递协议时的 GRE 封装方式。

    <https://datatracker.ietf.org/doc/rfc2784/>
* - (intro:rfc2890)=
    **[RFC2890]**
  - {ref}`GRE <intro:rfc2784>` 的键值与序列号扩展（Key and Sequence Number Extensions to GRE）。这些扩展允许在 {ref}`GRE <intro:rfc2784>` 头部中按需携带键值（Key）和序列号（Sequence Number）字段。

    <https://www.rfc-editor.org/rfc/rfc2890>
* - (intro:rfc7676)=
    **[RFC7676]**
  - 通用路由封装（GRE）的 IPv6 支持（IPv6 Support for Generic Routing Encapsulation）。该文档规定了 IPv6 作为载荷协议或投递协议时的 GRE 封装方式。注意，这并不改变 GRE 头部格式，也不改变 RFC 2784 或 RFC 2890 所规定的任何行为。

    <https://datatracker.ietf.org/doc/rfc7676/>
* - (intro:rfc8086)=
    **[GRE-in-UDP]**
  - GRE-in-UDP 封装（GRE-in-UDP Encapsulation）。该文档规定了如何使用 GRE 和 UDP 头部封装网络协议报文。IPv4 和 IPv6 均可用作载荷协议或投递协议。

    <https://www.rfc-editor.org/rfc/rfc8086>
* - (intro:vxlan)=
    **[VXLAN]**
  - 虚拟可扩展局域网（Virtual eXtensible Local Area Network）。

    <https://datatracker.ietf.org/doc/rfc7348/>
* - (intro:vxlan-gpe)=
    **[VXLAN-GPE]**
  - VXLAN 通用协议扩展（Generic Protocol Extension for VXLAN）。该协议描述了通过修改 VXLAN 头部来扩展虚拟可扩展局域网（VXLAN）。

    <https://www.ietf.org/archive/id/draft-ietf-nvo3-vxlan-gpe-12.txt>
* - (intro:geneve)=
    **[GENEVE]**
  - 通用网络虚拟化封装（Generic Network Virtualization Encapsulation）。

    <https://datatracker.ietf.org/doc/rfc8926/>
* - (intro:ipip)=
    **[IPIP]**
  - 在 IP 中封装 IP（IP Encapsulation within IP）。

    <https://www.rfc-editor.org/rfc/rfc2003>
* - (intro:nvgre)=
    **[NVGRE]**
  - NVGRE：使用通用路由封装进行网络虚拟化（NVGRE: Network Virtualization Using Generic Routing Encapsulation）

    <https://www.rfc-editor.org/rfc/rfc7637.html>
* - (intro:ip)=
    **[IP]**
  - 网际协议（INTERNET PROTOCOL）

    <https://www.rfc-editor.org/rfc/rfc791>
* - (intro:internet-header-format)=
    **[Internet Header Format]**
  - 网际协议头部格式（Internet Header Format）

    <https://datatracker.ietf.org/doc/html/rfc791#section-3.1>
* - (intro:ipv6-header-format)=
    **[IPv6 Header Format]**
  - IPv6 头部格式（IPv6 Header Format）

    <https://www.rfc-editor.org/rfc/rfc8200#section-3>
* - (intro:udp)=
    **[UDP]**
  - 用户数据报协议（User Datagram Protocol）

    <https://www.rfc-editor.org/rfc/rfc768>
* - (intro:tcp)=
    **[TCP]**
  - 传输控制协议（TRANSMISSION CONTROL PROTOCOL）

    <https://www.rfc-editor.org/rfc/rfc793>
* - (intro:tcp-header-format)=
    **[TCP Header Format]**
  - TCP 头部格式（TCP Header Format）

    <https://www.rfc-editor.org/rfc/rfc9293#name-header-format>
* - (intro:ipsec)=
    **[IPSEC]**
  - IPsec 协议

    <https://www.rfc-editor.org/rfc/rfc4301>
* - (intro:esp)=
    **[ESP]**
  - IPsec ESP（封装安全载荷）

    <https://www.rfc-editor.org/rfc/rfc4303>
* - (intro:esn)=
    **[ESN]**
  - IPsec ESN（扩展序列号）

    <https://www.rfc-editor.org/rfc/rfc4304>
* - (intro:udp-encapsulation)=
    **[UDP Encapsulation]**
  - IPsec UDP 封装

    <https://www.rfc-editor.org/rfc/rfc3948>
* - (intro:can)=
    **[CAN]**
  - ISO 11898-1:2015 道路车辆——控制器局域网（CAN）——第 1 部分：数据链路层与物理信令（Road vehicles -- Controller area network (CAN) -- Part 1: Data link layer and physical signalling）
* - (intro:rfc8174)=
    **[RFC8174]**
  - Leiba, B.，“RFC 2119 关键词中大写与小写的歧义”（Ambiguity of Uppercase vs Lowercase in RFC 2119 Key Words），BCP 14，RFC 8174，DOI 10.17487/RFC8174，2017 年 5 月

    <http://www.ietf.org/rfc/rfc8174.txt>
* - (intro:epoch)=
    **[EPOCH]**
  - POSIX.1-2024，基础定义（Base Definitions），自 Epoch（纪元）起的秒数

    <https://pubs.opengroup.org/onlinepubs/9799919799/basedefs/V1_chap04.html#tag_04_19>
* - (intro:utc-sls)=
    **[UTC-SLS]**
  - 带平滑闰秒的协调世界时（UTC with Smoothed Leap Seconds，UTC-SLS）

    <https://www.cl.cam.ac.uk/~mgk25/time/utc-sls/>
::::

## 非规范性引用

::::{list-table}
:class: reference-list

* - (intro:virtio-pci-draft)=
    **[Virtio PCI Draft]**
  - 《Virtio PCI 草案规范》（Virtio PCI Draft Specification）

    <http://ozlabs.org/~rusty/virtio-spec/virtio-0.9.5.pdf>
::::

(terminology)=
## 术语

本文档中的关键词“MUST”（**必须**）、“MUST NOT”（**不得**）、“REQUIRED”（**必须**）、“SHALL”（**必须**）、“SHALL NOT”（**不得**）、“SHOULD”（**应当**）、“SHOULD NOT”（**不应当**）、“RECOMMENDED”（**应当**）、“NOT RECOMMENDED”（**不应当**）、“MAY”（**可以**）及“OPTIONAL”（**可选**），当且仅当它们以全大写形式出现（如此处所示）时，应按照 {ref}`[RFC2119] <intro:rfc2119>` 和 {ref}`[RFC8174] <intro:rfc8174>` 中的描述进行解释。

(intro:legacy-interface-terminology)=
### 传统接口：术语

早于本规范 1.0 版的规范草案（例如参见 {ref}`[Virtio PCI Draft] <intro:virtio-pci-draft>`）定义了相似但不同的驱动与设备间接口。由于这些草案接口已被广泛部署，本规范设置了**可选**特性，以简化从这些早期草案接口的过渡。

具体而言，设备与驱动**可以**支持：

传统接口（Legacy Interface）
: 由本规范早期草案（1.0 版之前）所规定的接口

传统设备（Legacy Device）
: 在本规范发布之前实现、且在主机侧实现传统接口的设备

传统驱动（Legacy Driver）
: 在本规范发布之前实现、且在客户机侧实现传统接口的驱动

传统设备与传统驱动并不符合本规范。

为简化从这些早期草案接口的过渡，设备**可以**实现：

过渡设备（Transitional Device）
: 既支持符合本规范的驱动、又允许传统驱动的设备。

类似地，驱动**可以**实现：

过渡驱动（Transitional Driver）
: 既支持符合本规范的设备、又支持传统设备的驱动。

::::{note}
传统接口并非必需；也就是说，除非确有向后兼容的需求，否则不要实现它们！
::::

不具备传统兼容性的设备或驱动分别称为非过渡设备（non-transitional device）与非过渡驱动（non-transitional driver）。

(sec:transition-from-earlier-specification-drafts)=
### 从早期规范草案过渡

对于已经实现传统接口的设备与驱动，需要作出一些更改才能支持本规范。

在这种情况下，读者不妨重点关注标题中标有“传统接口”（Legacy Interface）的小节，这些小节着重说明了自早期草案以来所做的变更。

(sec:structure-specifications)=
## 结构体规范说明

许多设备与驱动的内存结构布局采用 C 语言的 `struct` 语法进行描述。所有结构体均假定不含额外的填充。为强调这一点，对于已知常见 C 编译器会在结构体内插入额外填充的情形，均以 GNU C 的 `__attribute__((packed))` 语法加以标注。

对于结构体定义中使用的整数数据类型，采用以下约定：

`u8`, `u16`, `u32`, `u64`
: 指定位宽（比特数）的无符号整数。

`le16`, `le32`, `le64`
: 指定位宽（比特数）的无符号整数，采用小端字节序。

`be16`, `be32`, `be64`
: 指定位宽（比特数）的无符号整数，采用大端字节序。

本规范定义的某些字段的起始位置或结束位置不在字节边界上。此类字段称为位域（bit-field）。一组位域总是由同一个整型字段细分而成。

整型字段内的位域始终按从最低有效位到最高有效位的顺序列出。每个位域都视为指定位宽的无符号整数，位域内各比特之间的相对位权关系保持不变。

例如：

```c
struct S {
        be16 {
                A : 15;
                B : 1;
        } x;
        be16 y;
};
```

在上例中，`A` 存储在 `x` 的低 15 位，`B` 存储在 `x` 的最高位。16 位整数 `x` 以大端字节序存储在结构体 `S` 的起始处。无符号整数 `y` 紧随其后，同样以大端字节序存储，距结构体起始处的偏移量为 2 字节（16 比特）。

请注意，这种写法与 C 位域语法颇为相似，但不应想当然地将其转换为可移植代码中的位域写法：它与 C 编译器在小端架构上打包位域的方式一致，但与 C 编译器在大端架构上打包位域的方式不一致。

假设 `CPU_TO_BE16` 将一个 16 位整数从 CPU 原生字节序转换为大端字节序，则以下等价的可移植 C 代码用于生成要存入 `x` 的值：

```c
CPU_TO_BE16(B << 15 | A)
```

(sec:constant-specifications)=
## 常量规范说明

设备与驱动之间的接口所使用的数值通常用 C 语言的 `#define` 指令和 `/* */` 注释来描述。多个相关取值以共同的名称为前缀，用 `_` 作为分隔符。后缀 `_XXX` 表示该组中的全部取值。以下面的定义为例。

```c
/* Field Fld value A description */
#define VIRTIO_FLD_A        (1 << 0)
/* Field Fld value B description */
#define VIRTIO_FLD_B        (1 << 1)
```

上述定义给出了字段 `Fld` 的两个取值。取值为 1 时表示 `A`，取值为 2 时表示 `B`。其中，`<<` 表示左移运算。

在本例中，`VIRTIO_FLD_A` 和 `VIRTIO_FLD_B` 分别表示字段 `Fld` 的取值 1 和 2。`VIRTIO_FLD_XXX` 指 `VIRTIO_FLD_A` 或 `VIRTIO_FLD_B` 中的任一个。

[^fn1]: 这种缺乏页共享的设计意味着，设备的实现方（例如虚拟机监控器（hypervisor）或主机）需要对客户机内存的完全访问权限。与不可信方之间的通信（即客户机之间的通信）需要经由拷贝完成。

[^fn2]: Linux 实现进一步将 virtio 传输层代码与具体的 virtio 驱动分离：这些驱动可在不同的传输方式之间共享。

[^tn-fips]: **译注**　原文的引用标签和链接指向 FIPS 186-3《数字签名标准》，文献描述则对应 FIPS 180-3《安全散列标准》。

[^tn-sec1]: **译注**　原文将英文标题中的“Curve”拼作“Cureve”。原文标注的是 1.0 版（2000 年 9 月），所附链接指向 2.0 版（2009 年 5 月 21 日）。

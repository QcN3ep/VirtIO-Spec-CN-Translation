# Virtual I/O Device (VIRTIO) 1.4 非官方简体中文译本

```{image} _static/oasis.png
:alt: OASIS Open
:height: 48px
```

**Virtual I/O Device (VIRTIO) Version 1.4 — Committee Specification 01（2026 年 4 月 8 日）**

::::{admonition} 非规范性译本免责声明 / Disclaimer Notice
:class: important

本文档译本由 VIRTIO 1.4 简体中文社区翻译组作为面向全球社区的信息服务提供。本文档是官方文件《Virtual I/O Device (VIRTIO) Version 1.4》（官方地址：https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html ，Copyright © OASIS Open 2023）的非官方、非规范性译本。本译本在知悉并同意遵守[《OASIS 翻译政策》](https://www.oasis-open.org/policies-guidelines/translation/)（OASIS Translation Policy）所规定条款的前提下发布。OASIS 与 VIRTIO 1.4 简体中文社区翻译组均不对本译本中包含的任何错误承担责任。

This translated document is provided by the VIRTIO 1.4 Simplified Chinese Community Translation Team as an informational service to the global community. This is an unofficial, non-normative translation of the official document, Virtual I/O Device (VIRTIO) Version 1.4, located at https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html, Copyright © OASIS Open 2023. This translation is published with acknowledgement of and in agreement with terms specified in the [OASIS Translation Policy](https://www.oasis-open.org/policies-guidelines/translation/). Neither OASIS nor the VIRTIO 1.4 Simplified Chinese Community Translation Team assume responsibility for any errors contained herein.

The VIRTIO 1.4 Simplified Chinese Community Translation Team have translated Virtual I/O Device (VIRTIO) Version 1.4 into Simplified Chinese as a service to the community. This translation is publicly accessible at https://qcn3ep.github.io/VirtIO-Spec-CN-Translation/. The VIRTIO 1.4 Simplified Chinese Community Translation Team have read the OASIS Translation Policy and agreed to its terms. We also agree to the redistribution terms of the OASIS copyright notice. We acknowledge that this translation may be republished by OASIS or other entities if it is done in compliance with the terms of the notice and that OASIS may rescind our right to publish or distribute the derivative work if OASIS finds that it leads to confusion regarding the original document’s status or integrity. The VIRTIO 1.4 Simplified Chinese Community Translation Team acknowledges that the copyright of any translations of OASIS copyrighted documents are owned by OASIS.
::::

```{rubric} This stage:
```

<https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/tex/> (Authoritative)  
<https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.pdf>  
<https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html>

```{rubric} Previous stage:
```

<https://docs.oasis-open.org/virtio/virtio/v1.2/csd01/tex/> (Authoritative)  
<https://docs.oasis-open.org/virtio/virtio/v1.2/csd01/virtio-v1.2-csd01.pdf>  
<https://docs.oasis-open.org/virtio/virtio/v1.2/csd01/virtio-v1.2-csd01.html>

```{rubric} Latest stage:
```

<https://docs.oasis-open.org/virtio/virtio/v1.4/virtio-v1.4.pdf>  
<https://docs.oasis-open.org/virtio/virtio/v1.4/virtio-v1.4.html>

```{rubric} Technical Committee:
```

[OASIS Virtual I/O Device (VIRTIO) TC](https://groups.oasis-open.org/communities/tc-community-home2?CommunityKey=b3f5efa5-0e12-4320-873b-018dc7d3f25c)

(sec:chair)=
```{rubric} Chairs:
```

Michael S. Tsirkin ([mst@redhat.com](mailto:mst@redhat.com)), [Red Hat](https://www.redhat.com/)  
Cornelia Huck ([cohuck@redhat.com](mailto:cohuck@redhat.com)), [Red Hat](https://www.redhat.com/)  
Matias Ezequiel Vara Larsen ([mvaralar@redhat.com](mailto:mvaralar@redhat.com)), [Red Hat](https://www.redhat.com/)

```{rubric} Editors:
```

Michael S. Tsirkin ([mst@redhat.com](mailto:mst@redhat.com)), [Red Hat](https://www.redhat.com/)  
Cornelia Huck ([cohuck@redhat.com](mailto:cohuck@redhat.com)), [Red Hat](https://www.redhat.com/)  
Parav Pandit ([parav@nvidia.com](mailto:parav@nvidia.com)), [Nvidia](https://www.nvidia.com/)

```{rubric} Additional artifacts:
```

This prose specification is one component of a Work Product that also includes:

- Example Driver Listing: <https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/listings/>

```{rubric} Related work:
```

This specification replaces or supersedes:

- Virtual I/O Device (VIRTIO) Version 1.2. Edited by Michael S. Tsirkin and Cornelia Huck. Latest stage: <https://docs.oasis-open.org/virtio/virtio/v1.2/virtio-v1.2.html>
- Virtual I/O Device (VIRTIO) Version 1.1. Edited by Michael S. Tsirkin and Cornelia Huck. Latest stage: <https://docs.oasis-open.org/virtio/virtio/v1.1/virtio-v1.1.html>
- Virtual I/O Device (VIRTIO) Version 1.0. Edited by Rusty Russell, Michael S. Tsirkin, Cornelia Huck, and Pawel Moll. Latest stage: <https://docs.oasis-open.org/virtio/virtio/v1.0/virtio-v1.0.html>
- Virtio PCI Card Specification Version 0.9.5: <http://ozlabs.org/~rusty/virtio-spec/virtio-0.9.5.pdf>

```{rubric} Abstract:
```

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

```{rubric} Status:
```

This document was last revised or approved by the Virtual I/O Device
(VIRTIO) TC on the above date. The level of approval is also listed above. Check the “Latest stage” location noted above for possible later revisions of this document.
Any other numbered Versions and other
technical work produced by the Technical Committee (TC) are
listed at
<https://groups.oasis-open.org/communities/tc-community-home2?CommunityKey=b3f5efa5-0e12-4320-873b-018dc7d3f25c>.

Technical Committee members should send comments on this
specification to the Technical Committee’s email list. Others
should send comments to the Technical Committee by using the
“[Send A Comment](https://www.oasis-open.org/committees/comments/form.php?wg_abbrev=virtio)” button on the Technical Committee’s web page at
<https://www.oasis-open.org/committees/virtio/>.

This specification is provided under the
[Non-Assertion](https://www.oasis-open.org/policies-guidelines/ipr/#Non-Assertion-Mode) Mode of the
[OASIS IPR Policy](https://www.oasis-open.org/policies-guidelines/ipr/), the
mode chosen when the Technical Committee was established. For information on
whether any patents have been disclosed that may be essential to implementing
this specification, and any offers of patent licensing terms, please refer to
the Intellectual Property Rights page in the TC's GitHub repository
(<https://github.com/oasis-tcs/virtio-admin/blob/master/IPR.md>).

Note that any machine-readable content
([Computer Language Definitions](https://www.oasis-open.org/policies-guidelines/tc-process-2017-05-26/#wpComponentsCompLang)) declared Normative for this Work
Product is provided in separate plain text files. In the event of
a discrepancy between any such plain text file and display
content in the Work Product's prose narrative document(s), the
content in the separate plain text file prevails.

```{rubric} Citation format:
```

When referencing this specification the following citation format should be used:

**[VIRTIO-v1.4]**  
*Virtual I/O Device (VIRTIO) Version 1.4*. Edited by Michael S. Tsirkin, Cornelia Huck and Parav Pandit. 8 April 2026. OASIS Committee Specification 01. <https://docs.oasis-open.org/virtio/virtio/v1.4/cs01/virtio-v1.4-cs01.html>. Latest stage: <https://docs.oasis-open.org/virtio/virtio/v1.4/virtio-v1.4.html>.

```{rubric} Notices
```

Copyright © OASIS Open 2023. All Rights Reserved.

All capitalized terms in the following text have the meanings assigned
to them in the OASIS Intellectual Property Rights Policy (the "OASIS
IPR Policy"). The full [Policy](https://www.oasis-open.org/policies-guidelines/ipr/) may be found at the OASIS website.

This document and translations of it may be copied and furnished to
others, and derivative works that comment on or otherwise explain it
or assist in its implementation may be prepared, copied, published,
and distributed, in whole or in part, without restriction of any kind,
provided that the above copyright notice and this section are included
on all such copies and derivative works. However, this document itself
may not be modified in any way, including by removing the copyright
notice or references to OASIS, except as needed for the purpose of
developing any document or deliverable produced by an OASIS Technical
Committee (in which case the rules applicable to copyrights, as set
forth in the OASIS IPR Policy, must be followed) or as required to
translate it into languages other than English.

The limited permissions granted above are perpetual and will not be
revoked by OASIS or its successors or assigns.

This document and the information contained herein is provided on an
"AS IS" basis and OASIS DISCLAIMS ALL WARRANTIES, EXPRESS OR IMPLIED,
INCLUDING BUT NOT LIMITED TO ANY WARRANTY THAT THE USE OF THE
INFORMATION HEREIN WILL NOT INFRINGE ANY OWNERSHIP RIGHTS OR ANY
IMPLIED WARRANTIES OF MERCHANTABILITY OR FITNESS FOR A PARTICULAR
PURPOSE. OASIS AND ITS MEMBERS WILL NOT BE LIABLE FOR ANY DIRECT,
INDIRECT, SPECIAL OR CONSEQUENTIAL DAMAGES ARISING OUT OF ANY USE
OF THIS DOCUMENT OR ANY PART THEREOF.

As stated in the OASIS IPR Policy, the following three paragraphs
in brackets apply to OASIS Standards Final Deliverable documents
(Committee Specifications, OASIS Standards, or Approved Errata).

[OASIS requests that any OASIS Party or any other party that believes
it has patent claims that would necessarily be infringed by
implementations of this OASIS Committee Specification or OASIS
Standard, to notify OASIS TC Administrator and provide an indication
of its willingness to grant patent licenses to such patent claims in a
manner consistent with the IPR Mode of the OASIS Technical Committee
that produced this specification.]

[OASIS invites any party to contact the OASIS TC Administrator if it is
aware of a claim of ownership of any patent claims that would
necessarily be infringed by implementations of this specification by a
patent holder that is not willing to provide a license to such patent
claims in a manner consistent with the IPR Mode of the OASIS Technical
Committee that produced this specification. OASIS may include such
claims on its website, but disclaims any obligation to do so.]

[OASIS takes no position regarding the validity or scope of any
intellectual property or other rights that might be claimed to pertain
to the implementation or use of the technology described in this
document or the extent to which any license under such rights might or
might not be available; neither does it represent that it has made any
effort to identify any such rights. Information on OASIS' procedures
with respect to rights in any document or deliverable produced by an
OASIS Technical Committee can be found on the OASIS website. Copies of
claims of rights made available for publication and any assurances of
licenses to be made available, or the result of an attempt made to
obtain a general license or permission for the use of such proprietary
rights by implementers or users of this OASIS Committee Specification
or OASIS Standard, can be obtained from the OASIS TC Administrator.
OASIS makes no representation that any information or list of
intellectual property rights will at any time be complete, or that any
claims in such list are, in fact, Essential Claims.]

The name "OASIS" is a trademark of [OASIS](https://www.oasis-open.org/), the owner and developer of
this specification, and should be used only to refer to the
organization and its official outputs. OASIS welcomes reference to,
and implementation and use of, specifications, while reserving the
right to enforce its marks against misleading uses. Please see
<https://www.oasis-open.org/policies-guidelines/trademark/> for above guidance.

```{toctree}
:maxdepth: 2
:numbered: 5
:hidden:
:caption: 规范正文

01-introduction/index
02-basic-facilities/index
03-general-init/index
04-transports/index
05-device-types/index
06-reserved-features/index
07-conformance/index
```

```{only} html
```{toctree}
:maxdepth: 2
:hidden:
:caption: 附录

appendices/a-headerfile
appendices/b-newdevice
appendices/c-newtransport
appendices/d-acknowledgements
appendices/e-changelog
```
```

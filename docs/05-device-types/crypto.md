(sec:device-types-crypto-device)=
# 加密设备

virtio 加密设备既是虚拟密码设备，也是虚拟密码加速器。virtio 加密设备提供以下密码服务：CIPHER、MAC、HASH、AEAD、AKCIPHER 和 IPSEC。virtio 加密设备有一个控制队列和至少一个数据队列。加密操作请求放入数据队列，由设备处理。有些加密操作请求只在会话上下文中有效。控制队列的作用是承载控制操作请求，会话管理即通过控制操作请求实现。加密设备可以提供管理命令接口，用于配置 IPsec 服务的能力和资源。

(sec:device-types-crypto-device-device-id)=
## 设备 ID

20

(sec:device-types-crypto-device-virtqueues)=
## virtqueue

- 0：dataq1
- ...
- N-1：dataqN
- N：controlq

N 由 `max_dataqueues` 决定。

(sec:device-types-crypto-device-feature-bits)=
## 特性位

- VIRTIO_CRYPTO_F_REVISION_1 (0) 修订版 1。修订版 1 有特定的请求格式和一些其他增强（这些增强带来了一些额外要求）。
- VIRTIO_CRYPTO_F_CIPHER_STATELESS_MODE (1) CIPHER 服务支持无状态模式请求。
- VIRTIO_CRYPTO_F_HASH_STATELESS_MODE (2) HASH 服务支持无状态模式请求。
- VIRTIO_CRYPTO_F_MAC_STATELESS_MODE (3) MAC 服务支持无状态模式请求。
- VIRTIO_CRYPTO_F_AEAD_STATELESS_MODE (4) AEAD 服务支持无状态模式请求。
- VIRTIO_CRYPTO_F_AKCIPHER_STATELESS_MODE (5) AKCIPHER 服务支持无状态模式请求。

(sec:device-types-crypto-device-feature-bit-requirements)=
### 特性位之间的依赖

有些加密特性位依赖其他加密特性位（见 {numref}`{number} <drivernormative:basic-facilities-of-a-virtio-device-feature-bits>`）：

VIRTIO_CRYPTO_F_CIPHER_STATELESS_MODE
: 依赖 VIRTIO_CRYPTO_F_REVISION_1。

VIRTIO_CRYPTO_F_HASH_STATELESS_MODE
: 依赖 VIRTIO_CRYPTO_F_REVISION_1。

VIRTIO_CRYPTO_F_MAC_STATELESS_MODE
: 依赖 VIRTIO_CRYPTO_F_REVISION_1。

VIRTIO_CRYPTO_F_AEAD_STATELESS_MODE
: 依赖 VIRTIO_CRYPTO_F_REVISION_1。

VIRTIO_CRYPTO_F_AKCIPHER_STATELESS_MODE
: 依赖 VIRTIO_CRYPTO_F_REVISION_1。

(sec:device-types-crypto-device-supported-crypto-services)=
## 支持的密码服务

定义了以下密码服务：

```c
/* CIPHER (Symmetric Key Cipher) service */
#define VIRTIO_CRYPTO_SERVICE_CIPHER 0
/* HASH service */
#define VIRTIO_CRYPTO_SERVICE_HASH   1
/* MAC (Message Authentication Codes) service */
#define VIRTIO_CRYPTO_SERVICE_MAC    2
/* AEAD (Authenticated Encryption with Associated Data) service */
#define VIRTIO_CRYPTO_SERVICE_AEAD   3
/* AKCIPHER (Asymmetric Key Cipher) service */
#define VIRTIO_CRYPTO_SERVICE_AKCIPHER 4
/* IPSEC service */
#define VIRTIO_CRYPTO_SERVICE_IPSEC  5
```

上述常量用作位号，表示设备提供了哪些密码服务，见 {numref}`{number} <sec:device-types-crypto-device-device-configuration-layout>`。

(sec:device-types-crypto-device-supported-crypto-services-cipher-services)=
### CIPHER 服务

定义了以下 CIPHER 算法：

```c
#define VIRTIO_CRYPTO_NO_CIPHER                 0
#define VIRTIO_CRYPTO_CIPHER_ARC4               1
#define VIRTIO_CRYPTO_CIPHER_AES_ECB            2
#define VIRTIO_CRYPTO_CIPHER_AES_CBC            3
#define VIRTIO_CRYPTO_CIPHER_AES_CTR            4
#define VIRTIO_CRYPTO_CIPHER_DES_ECB            5
#define VIRTIO_CRYPTO_CIPHER_DES_CBC            6
#define VIRTIO_CRYPTO_CIPHER_3DES_ECB           7
#define VIRTIO_CRYPTO_CIPHER_3DES_CBC           8
#define VIRTIO_CRYPTO_CIPHER_3DES_CTR           9
#define VIRTIO_CRYPTO_CIPHER_KASUMI_F8          10
#define VIRTIO_CRYPTO_CIPHER_SNOW3G_UEA2        11
#define VIRTIO_CRYPTO_CIPHER_AES_F8             12
#define VIRTIO_CRYPTO_CIPHER_AES_XTS            13
#define VIRTIO_CRYPTO_CIPHER_ZUC_EEA3           14
```

上述常量有两种用法：

1. 作为位号，用于告知驱动设备支持哪些 CIPHER 算法，见 {numref}`{number} <sec:device-types-crypto-device-device-configuration-layout>`。

2. 作为取值，用于在（CIPHER 类型的）加密操作请求中指定算法，见 {numref}`{number} <sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation>`。

(sec:device-types-crypto-device-supported-crypto-services-hash-services)=
### HASH 服务

定义了以下 HASH 算法：

```c
#define VIRTIO_CRYPTO_NO_HASH            0
#define VIRTIO_CRYPTO_HASH_MD5           1
#define VIRTIO_CRYPTO_HASH_SHA1          2
#define VIRTIO_CRYPTO_HASH_SHA_224       3
#define VIRTIO_CRYPTO_HASH_SHA_256       4
#define VIRTIO_CRYPTO_HASH_SHA_384       5
#define VIRTIO_CRYPTO_HASH_SHA_512       6
#define VIRTIO_CRYPTO_HASH_SHA3_224      7
#define VIRTIO_CRYPTO_HASH_SHA3_256      8
#define VIRTIO_CRYPTO_HASH_SHA3_384      9
#define VIRTIO_CRYPTO_HASH_SHA3_512      10
#define VIRTIO_CRYPTO_HASH_SHA3_SHAKE128      11
#define VIRTIO_CRYPTO_HASH_SHA3_SHAKE256      12
```

上述常量有两种用法：

1. 作为位号，用于告知驱动设备支持哪些 HASH 算法，见 {numref}`{number} <sec:device-types-crypto-device-device-configuration-layout>`。

2. 作为取值，用于在（HASH 类型的）加密操作请求中指定算法，见 {numref}`{number} <sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation>`。

(sec:device-types-crypto-device-supported-crypto-services-mac-services)=
### MAC 服务

定义了以下 MAC 算法：

```c
#define VIRTIO_CRYPTO_NO_MAC                       0
#define VIRTIO_CRYPTO_MAC_HMAC_MD5                 1
#define VIRTIO_CRYPTO_MAC_HMAC_SHA1                2
#define VIRTIO_CRYPTO_MAC_HMAC_SHA_224             3
#define VIRTIO_CRYPTO_MAC_HMAC_SHA_256             4
#define VIRTIO_CRYPTO_MAC_HMAC_SHA_384             5
#define VIRTIO_CRYPTO_MAC_HMAC_SHA_512             6
#define VIRTIO_CRYPTO_MAC_CMAC_3DES                25
#define VIRTIO_CRYPTO_MAC_CMAC_AES                 26
#define VIRTIO_CRYPTO_MAC_KASUMI_F9                27
#define VIRTIO_CRYPTO_MAC_SNOW3G_UIA2              28
#define VIRTIO_CRYPTO_MAC_GMAC_AES                 41
#define VIRTIO_CRYPTO_MAC_GMAC_TWOFISH             42
#define VIRTIO_CRYPTO_MAC_CBCMAC_AES               49
#define VIRTIO_CRYPTO_MAC_CBCMAC_KASUMI_F9         50
#define VIRTIO_CRYPTO_MAC_XCBC_AES                 53
#define VIRTIO_CRYPTO_MAC_ZUC_EIA3                 54
```

上述常量有两种用法：

1. 作为位号，用于告知驱动设备支持哪些 MAC 算法，见 {numref}`{number} <sec:device-types-crypto-device-device-configuration-layout>`。

2. 作为取值，用于在（MAC 类型的）加密操作请求中指定算法，见 {numref}`{number} <sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation>`。

(sec:device-types-crypto-device-supported-crypto-services-aead-services)=
### AEAD 服务

定义了以下 AEAD 算法：

```c
#define VIRTIO_CRYPTO_NO_AEAD     0
#define VIRTIO_CRYPTO_AEAD_GCM    1
#define VIRTIO_CRYPTO_AEAD_CCM    2
#define VIRTIO_CRYPTO_AEAD_CHACHA20_POLY1305  3
```

上述常量有两种用法：

1. 作为位号，用于告知驱动设备支持哪些 AEAD 算法，见 {numref}`{number} <sec:device-types-crypto-device-device-configuration-layout>`。

2. 作为取值，用于在（AEAD 类型的）加密操作请求中指定算法，见 {numref}`{number} <sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation>`。

(sec:device-types-crypto-device-supported-crypto-services-akcipher-services)=
### AKCIPHER 服务

定义了以下 AKCIPHER 算法：

```c
#define VIRTIO_CRYPTO_NO_AKCIPHER 0
#define VIRTIO_CRYPTO_AKCIPHER_RSA   1
#define VIRTIO_CRYPTO_AKCIPHER_ECDSA 2
```

上述常量有两种用法：

1. 作为位号，用于告知驱动设备支持哪些 AKCIPHER 算法，见 {numref}`{number} <sec:device-types-crypto-device-device-configuration-layout>`。

2. 作为取值，用于在非对称加密操作请求中指定算法，见 {numref}`{number} <sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation>`。

(sec:device-types-crypto-device-device-configuration-layout)=
## 设备配置布局

加密设备的配置使用下面的布局结构：

```c
struct virtio_crypto_config {
    le32 status;
    le32 max_dataqueues;
    le32 crypto_services;
    /* Detailed algorithms mask */
    le32 cipher_algo_l;
    le32 cipher_algo_h;
    le32 hash_algo;
    le32 mac_algo_l;
    le32 mac_algo_h;
    le32 aead_algo;
    /* Maximum length of cipher key in bytes */
    le32 max_cipher_key_len;
    /* Maximum length of authenticated key in bytes */
    le32 max_auth_key_len;
    le32 akcipher_algo;
    /* Maximum size of each crypto request's content in bytes */
    le64 max_size;
};
```

- 目前只定义了一个 `status` 位：VIRTIO_CRYPTO_S_HW_READY 置位表示设备已准备好处理请求。该位对驱动只读。

  ```c
  #define VIRTIO_CRYPTO_S_HW_READY  (1 << 0)
  ```

`max_dataqueues`
: 设备可配置的数据 virtqueue 的最大数量。驱动**可以**只使用一个数据队列，也可以使用多个数据队列以获得更好的性能。

`crypto_services`
: 提供的密码服务，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services>`。

`cipher_algo_l`
: CIPHER 算法位 0–31，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-cipher-services>`。

`cipher_algo_h`
: CIPHER 算法位 32–63，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-cipher-services>`。

`hash_algo`
: HASH 算法位，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-hash-services>`。

`mac_algo_l`
: MAC 算法位 0–31，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-mac-services>`。

`mac_algo_h`
: MAC 算法位 32–63，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-mac-services>`。

`aead_algo`
: AEAD 算法位，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-aead-services>`。

`max_cipher_key_len`
: 设备支持的加密密钥最大长度。

`max_auth_key_len`
: 设备支持的认证密钥最大长度。

`akcipher_algo`
: AKCIPHER 算法位 0–31，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-akcipher-services>`。

`max_size`
: 设备所支持的、每个加密请求内容中数据操作的变长参数的最大大小。

::::{note}
除另有明确说明外，所有长度和大小都以字节计。
::::

(devicenormative:device-types-crypto-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备配置布局

- 设备**必须**把 `max_dataqueues` 设为 1 到 65535 之间（含两端）。
- 设备**必须**用有效的标志设置 `status`，**不得**设置未定义的标志。
- `status` 设置为 VIRTIO_CRYPTO_S_HW_READY 之后，设备**必须**接受并处理请求。
- 设备**必须**根据自己提供的密码服务设置 `crypto_services`。
- 对于 `crypto_services` 中通告的每项服务，设备**必须**设置相应的详细算法掩码。设备**不得**设置未定义的算法位。
- 设备**必须**设置 `max_size`，以表明设备支持的最大加密请求大小。
- 如果设备支持 CIPHER 服务，设备**必须**设置 `max_cipher_key_len`，以表明加密密钥的最大长度。
- 如果设备支持 MAC 服务，设备**必须**设置 `max_auth_key_len`，以表明认证密钥的最大长度。

(drivernormative:device-types-crypto-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备配置布局

- 驱动**必须**读取 `status` 的最低位，检查 VIRTIO_CRYPTO_S_HW_READY 是否置位；设备复位后，驱动**必须**重新读取。
- 如果 VIRTIO_CRYPTO_S_HW_READY 未置位，驱动**不得**向设备发送任何请求。
- 驱动**必须**读取 `max_dataqueues` 字段，以了解设备支持的数据队列数量。
- 驱动**必须**读取 `crypto_services` 字段，以了解设备能提供哪些服务。
- 驱动**应当**忽略未定义的算法位。
- 驱动**必须**依据 `crypto_services` 字段读取各算法的详细字段。
- 驱动**应当**读取 `max_size`，以了解设备对加密请求内容中数据操作的变长参数所支持的最大大小，并**必须**保证每个加密请求内容的大小不超过 `max_size`，否则请求会失败，驱动**必须**复位设备。
- 驱动**应当**读取 `max_cipher_key_len`，以了解设备支持的加密密钥最大长度，并**必须**保证 `key_len`（CIPHER 服务或 AEAD 服务）不超过设备配置中的 `max_cipher_key_len`，否则请求会失败。
- 驱动**应当**读取 `max_auth_key_len`，以了解设备支持的认证密钥最大长度，并**必须**保证 `auth_key_len`（MAC 服务）不超过设备配置中的 `max_auth_key_len`，否则请求会失败。

(sec:device-types-crypto-device-device-initialization)=
## 设备初始化

(drivernormative:device-types-crypto-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

- 驱动**必须**配置并初始化所有 virtqueue。
- 驱动**必须**从 `crypto_services` 的各个位读出设备支持哪些密码服务。
- 驱动**必须**依据 `crypto_services` 字段读出设备支持哪些算法。

(sec:device-types-crypto-device-device-and-driver-capabilities)=
## 设备与驱动能力

加密设备具有以下能力。

::::{list-table}
:header-rows: 1

* - 标识符
  - 名称
  - 说明
* - 0x0800
  - {ref}`VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP <par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-resource-cap>`
  - IPsec 资源能力
* - 0x0801
  - {ref}`VIRTIO_CRYPTO_IPSEC_SA_CAP <par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap>`
  - IPsec 安全关联（SA）能力
::::

(sec:device-types-crypto-device-device-resource-objects)=
## 设备资源对象

加密设备具有以下资源对象。

::::{list-table}
:header-rows: 1

* - 类型
  - 名称
  - 说明
* - 0x0200
  - {ref}`VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>`
  - IPsec 出方向 SA 资源对象
* - 0x0201
  - {ref}`VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-inbound-sa>`
  - IPsec 入方向 SA 资源对象
::::

(sec:device-types-crypto-device-device-operation)=
## 设备操作

virtio 加密设备的操作由放入 virtqueue 的请求驱动。请求由特定于队列类型的头部（其中指明了操作等信息）和特定于操作的载荷组成。

如果协商了 VIRTIO_CRYPTO_F_REVISION_1，设备可以同时支持会话模式（见 {numref}`{number} <sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation>`）和无状态模式的操作请求。无状态模式下，所有操作参数都随每个请求一起给出；会话模式下，部分或全部操作参数在会话内管理。无状态模式按服务分别由特性位 0–4 控制。如果某项服务协商了无状态模式，该服务既接受会话模式请求，也接受无状态请求；否则，无状态模式请求会被拒绝（通过操作状态告知）。

(sec:device-types-crypto-device-device-operation-operation-status)=
### 操作状态

设备**必须**在操作（无论是会话操作还是服务操作）结果中返回一个状态码。合法的操作状态如下：

```c
enum VIRTIO_CRYPTO_STATUS {
    VIRTIO_CRYPTO_OK = 0,
    VIRTIO_CRYPTO_ERR = 1,
    VIRTIO_CRYPTO_BADMSG = 2,
    VIRTIO_CRYPTO_NOTSUPP = 3,
    VIRTIO_CRYPTO_INVSESS = 4,
    VIRTIO_CRYPTO_NOSPC = 5,
    VIRTIO_CRYPTO_KEY_REJECTED = 6,
    VIRTIO_CRYPTO_IPSEC_SA_SOFT_EXPIRY = 7,
    VIRTIO_CRYPTO_MAX
};
```

- VIRTIO_CRYPTO_OK：成功。
- VIRTIO_CRYPTO_BADMSG：认证失败（仅用于 AEAD 解密）。
- VIRTIO_CRYPTO_NOTSUPP：操作或算法不受支持。
- VIRTIO_CRYPTO_INVSESS：执行加密操作时会话 ID 无效。
- VIRTIO_CRYPTO_NOSPC：没有空闲的会话 ID（仅在协商了 VIRTIO_CRYPTO_F_REVISION_1 特性位时）。
- VIRTIO_CRYPTO_KEY_REJECTED：签名验证失败（仅用于 AKCIPHER 验证）。
- VIRTIO_CRYPTO_IPSEC_SA_SOFT_EXPIRY：已达到 IPsec SA 生命周期的软上限。出现 VIRTIO_CRYPTO_IPSEC_SA_SOFT_EXPIRY 时，请求已成功完成，但已达到其中一个或全部软上限。该状态仅适用于 IPsec 服务操作。
- VIRTIO_CRYPTO_ERR：发生了上文未提及的任何失败。

(sec:device-types-crypto-device-device-operation-control-virtqueue)=
### 控制 virtqueue

驱动用控制 virtqueue 向设备发送控制命令，例如会话操作（见 {numref}`{number} <sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation>`）。

controlq 的头部形式如下：[^tn-opcode]

```c
#define VIRTIO_CRYPTO_OPCODE(service, op)   (((service) << 8) | (op))

struct virtio_crypto_ctrl_header {
#define VIRTIO_CRYPTO_CIPHER_CREATE_SESSION \
       VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_CIPHER, 0x02)
#define VIRTIO_CRYPTO_CIPHER_DESTROY_SESSION \
       VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_CIPHER, 0x03)
#define VIRTIO_CRYPTO_HASH_CREATE_SESSION \
       VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_HASH, 0x02)
#define VIRTIO_CRYPTO_HASH_DESTROY_SESSION \
       VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_HASH, 0x03)
#define VIRTIO_CRYPTO_MAC_CREATE_SESSION \
       VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_MAC, 0x02)
#define VIRTIO_CRYPTO_MAC_DESTROY_SESSION \
       VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_MAC, 0x03)
#define VIRTIO_CRYPTO_AEAD_CREATE_SESSION \
       VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_AEAD, 0x02)
#define VIRTIO_CRYPTO_AEAD_DESTROY_SESSION \
       VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_AEAD, 0x03)
#define VIRTIO_CRYPTO_AKCIPHER_CREATE_SESSION \
       VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_AKCIPHER, 0x04)
#define VIRTIO_CRYPTO_AKCIPHER_DESTROY_SESSION \
       VIRTIO_CRYPTO_OPCDE(VIRTIO_CRYPTO_SERVICE_AKCIPHER, 0x05)
    le32 opcode;
    /* algo should be service-specific algorithms */
    le32 algo;
    le32 flag;
    le32 reserved;
};
```

controlq 请求由四部分组成：

```c
struct virtio_crypto_op_ctrl_req {
    /* Device read only portion */

    struct virtio_crypto_ctrl_header header;

#define VIRTIO_CRYPTO_CTRLQ_OP_SPEC_HDR_LEGACY 56
    /* fixed length fields, opcode specific */
    u8 op_flf[flf_len];

    /* variable length fields, opcode specific */
    u8 op_vlf[vlf_len];

    /* Device write only portion */

    /* op result or completion status */
    u8 op_outcome[outcome_len];
};
```

`header` 是通用头部（见上文）。

`op_flf` 是与 `header` 中 opcode 对应的定长参数。

`flf_len` 取决于 VIRTIO_CRYPTO_F_REVISION_1 特性位（见下文）。

`op_vlf` 是与 `header` 中 opcode 对应的变长参数。

`vlf_len` 是所用具体结构的大小。

::::{note}
销毁会话操作和 HASH 会话创建操作的 `vlf_len` 为 0。
::::

- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_CIPHER_CREATE_SESSION，那么协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_sym_create_session_flf，未协商时该结构填充到 56 字节；`op_vlf` 为 struct virtio_crypto_sym_create_session_vlf。
- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_HASH_CREATE_SESSION，那么协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_hash_create_session_flf，未协商时该结构填充到 56 字节。
- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_MAC_CREATE_SESSION，那么协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_mac_create_session_flf，未协商时该结构填充到 56 字节；`op_vlf` 为 struct virtio_crypto_mac_create_session_vlf。
- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_AEAD_CREATE_SESSION，那么协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_aead_create_session_flf，未协商时该结构填充到 56 字节；`op_vlf` 为 struct virtio_crypto_aead_create_session_vlf。
- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_AKCIPHER_CREATE_SESSION，那么协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_akcipher_create_session_flf，未协商时该结构填充到 56 字节；`op_vlf` 为 struct virtio_crypto_akcipher_create_session_vlf。
- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_CIPHER_DESTROY_SESSION、VIRTIO_CRYPTO_HASH_DESTROY_SESSION、VIRTIO_CRYPTO_MAC_DESTROY_SESSION 或 VIRTIO_CRYPTO_AEAD_DESTROY_SESSION，那么协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_destroy_session_flf，未协商时该结构填充到 56 字节。

`op_outcome` 存放操作结果：销毁会话时必须是 struct virtio_crypto_destroy_session_input，创建会话时必须是 struct virtio_crypto_create_session_input。

`outcome_len` 是所用结构的大小。

(sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation)=
#### 会话操作

会话是一个句柄，描述要应用于若干缓冲区的密码参数。

以下结构存放由设备设置的会话创建结果：

```c
struct virtio_crypto_create_session_input {
    le64 session_id;
    le32 status;
    le32 padding;
};
```

销毁会话的请求包含以下信息：

```c
struct virtio_crypto_destroy_session_flf {
    /* Device read only portion */
    le64  session_id;
};

struct virtio_crypto_destroy_session_input {
    /* Device write only portion */
    u8  status;
};
```

(sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-hash-session)=
##### 会话操作：HASH 会话

HASH 会话请求的定长参数如下：

```c
struct virtio_crypto_hash_create_session_flf {
    /* Device read only portion */

    /* See VIRTIO_CRYPTO_HASH_* above */
    le32 algo;
    /* hash result length */
    le32 hash_result_len;
};
```

(sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-mac-session)=
##### 会话操作：MAC 会话

MAC 会话请求的定长和变长参数如下：

```c
struct virtio_crypto_mac_create_session_flf {
    /* Device read only portion */

    /* See VIRTIO_CRYPTO_MAC_* above */
    le32 algo;
    /* hash result length */
    le32 hash_result_len;
    /* length of authenticated key */
    le32 auth_key_len;
    le32 padding;
};

struct virtio_crypto_mac_create_session_vlf {
    /* Device read only portion */

    /* The authenticated key */
    u8 auth_key[auth_key_len];
};
```

`auth_key` 的长度由 struct virtio_crypto_mac_create_session_flf 中的 `auth_key_len` 给出。

(sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-symmetric-algorithms-session)=
##### 会话操作：对称算法会话

对称会话请求既可以是 CIPHER 算法请求，也可以是链式算法（将 CIPHER 与 HASH/MAC 链接起来）请求。

CIPHER 会话请求的定长和变长参数如下：

```c
struct virtio_crypto_cipher_session_flf {
    /* Device read only portion */

    /* See VIRTIO_CRYPTO_CIPHER* above */
    le32 algo;
    /* length of key */
    le32 key_len;
#define VIRTIO_CRYPTO_OP_ENCRYPT  1
#define VIRTIO_CRYPTO_OP_DECRYPT  2
    /* encryption or decryption */
    le32 op;
    le32 padding;
};

struct virtio_crypto_cipher_session_vlf {
    /* Device read only portion */

    /* The cipher key */
    u8 cipher_key[key_len];
};
```

`cipher_key` 的长度由 struct virtio_crypto_cipher_session_flf 中的 `key_len` 给出。

链式会话请求的定长和变长参数如下：

```c
struct virtio_crypto_alg_chain_session_flf {
    /* Device read only portion */

#define VIRTIO_CRYPTO_SYM_ALG_CHAIN_ORDER_HASH_THEN_CIPHER  1
#define VIRTIO_CRYPTO_SYM_ALG_CHAIN_ORDER_CIPHER_THEN_HASH  2
    le32 alg_chain_order;
/* Plain hash */
#define VIRTIO_CRYPTO_SYM_HASH_MODE_PLAIN    1
/* Authenticated hash (mac) */
#define VIRTIO_CRYPTO_SYM_HASH_MODE_AUTH     2
/* Nested hash */
#define VIRTIO_CRYPTO_SYM_HASH_MODE_NESTED   3
    le32 hash_mode;
    struct virtio_crypto_cipher_session_flf cipher_hdr;

#define VIRTIO_CRYPTO_ALG_CHAIN_SESS_OP_SPEC_HDR_SIZE  16
    /* fixed length fields, algo specific */
    u8 algo_flf[VIRTIO_CRYPTO_ALG_CHAIN_SESS_OP_SPEC_HDR_SIZE];

    /* length of the additional authenticated data (AAD) in bytes */
    le32 aad_len;
    le32 padding;
};

struct virtio_crypto_alg_chain_session_vlf {
    /* Device read only portion */

    /* The cipher key */
    u8 cipher_key[key_len];
    /* The authenticated key */
    u8 auth_key[auth_key_len];
};
```

`hash_mode` 决定 `algo_flf` 使用哪种类型。

`algo_flf` 固定为 16 字节，**必须**包含下列结构之一，或者本身就是下列结构之一：

- struct virtio_crypto_hash_create_session_flf
- struct virtio_crypto_mac_create_session_flf

`algo_flf` 中未使用部分的数据（如果有）会被忽略。

`cipher_key` 的长度由 `cipher_hdr` 中的 `key_len` 给出。

`auth_key` 的长度由 struct virtio_crypto_mac_create_session_flf 中的 `auth_key_len` 给出。

对称会话请求的定长参数如下：

```c
struct virtio_crypto_sym_create_session_flf {
    /* Device read only portion */

#define VIRTIO_CRYPTO_SYM_SESS_OP_SPEC_HDR_SIZE  48
    /* fixed length fields, opcode specific */
    u8 op_flf[VIRTIO_CRYPTO_SYM_SESS_OP_SPEC_HDR_SIZE];

/* No operation */
#define VIRTIO_CRYPTO_SYM_OP_NONE  0
/* Cipher only operation on the data */
#define VIRTIO_CRYPTO_SYM_OP_CIPHER  1
/* Chain any cipher with any hash or mac operation. The order
   depends on the value of alg_chain_order param */
#define VIRTIO_CRYPTO_SYM_OP_ALGORITHM_CHAINING  2
    le32 op_type;
    le32 padding;
};
```

`op_flf` 固定为 48 字节，**必须**包含下列结构之一，或者本身就是下列结构之一：

- struct virtio_crypto_cipher_session_flf
- struct virtio_crypto_alg_chain_session_flf

`op_flf` 中未使用部分的数据（如果有）会被忽略。

`op_type` 决定 `op_flf` 使用哪种类型。

对称会话请求的变长参数如下：

```c
struct virtio_crypto_sym_create_session_vlf {
    /* Device read only portion */
    /* variable length fields, opcode specific */
    u8 op_vlf[vlf_len];
};
```

`op_vlf` **必须**包含下列结构之一，或者本身就是下列结构之一：

- struct virtio_crypto_cipher_session_vlf
- struct virtio_crypto_alg_chain_session_vlf

`op_vlf` 使用哪种类型，由 struct virtio_crypto_sym_create_session_flf 中的 `op_type` 决定。

`vlf_len` 是所用具体结构的大小。

(sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-aead-session)=
##### 会话操作：AEAD 会话

AEAD 会话请求的定长和变长参数如下：

```c
struct virtio_crypto_aead_create_session_flf {
    /* Device read only portion */

    /* See VIRTIO_CRYPTO_AEAD_* above */
    le32 algo;
    /* length of key */
    le32 key_len;
    /* Authentication tag length */
    le32 tag_len;
    /* The length of the additional authenticated data (AAD) in bytes */
    le32 aad_len;
    /* encryption or decryption, See above VIRTIO_CRYPTO_OP_* */
    le32 op;
    le32 padding;
};

struct virtio_crypto_aead_create_session_vlf {
    /* Device read only portion */
    u8 key[key_len];
};
```

`key` 的长度由 struct virtio_crypto_aead_create_session_flf 中的 `key_len` 给出。

(sec:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-akcipher-session)=
##### 会话操作：AKCIPHER 会话

由于非对称密钥算法较为复杂，不同算法需要不同的参数。以下数据结构用作补充参数，用于描述非对称算法会话。

对于 RSA 算法，附加参数如下：

```c
struct virtio_crypto_rsa_session_para {
#define VIRTIO_CRYPTO_RSA_RAW_PADDING   0
#define VIRTIO_CRYPTO_RSA_PKCS1_PADDING 1
    le32 padding_algo;

#define VIRTIO_CRYPTO_RSA_NO_HASH   0
#define VIRTIO_CRYPTO_RSA_MD2       1
#define VIRTIO_CRYPTO_RSA_MD3       2
#define VIRTIO_CRYPTO_RSA_MD4       3
#define VIRTIO_CRYPTO_RSA_MD5       4
#define VIRTIO_CRYPTO_RSA_SHA1      5
#define VIRTIO_CRYPTO_RSA_SHA256    6
#define VIRTIO_CRYPTO_RSA_SHA384    7
#define VIRTIO_CRYPTO_RSA_SHA512    8
#define VIRTIO_CRYPTO_RSA_SHA224    9
    le32 hash_algo;
};
```

`padding_algo` 指定 RSA 会话使用的填充方式。

- 如果指定 VIRTIO_CRYPTO_RSA_RAW_PADDING，那么 1) `hash_algo` 被忽略；2) 密文和明文**必须**用前导零填充；3) 使用 VIRTIO_CRYPTO_RSA_RAW_PADDING 的 RSA 会话**不得**用于验证和签名操作。
- 如果指定 VIRTIO_CRYPTO_RSA_PKCS1_PADDING，则使用 EMSA-PKCS1-v1_5 填充方式（见 {ref}`PKCS#1 <intro:rfc3447>`）；`hash_algo` 指定在验证和签名时如何计算传给 RSA 会话的数据的摘要。它只影响填充算法，在加密和解密时被忽略。

ECDSA 等 ECC 算法不能使用自定义曲线，只能使用下列已知曲线（见 {ref}`NIST 推荐曲线 <intro:nist>`）。

```c
#define VIRTIO_CRYPTO_CURVE_UNKNOWN   0
#define VIRTIO_CRYPTO_CURVE_NIST_P192 1
#define VIRTIO_CRYPTO_CURVE_NIST_P224 2
#define VIRTIO_CRYPTO_CURVE_NIST_P256 3
#define VIRTIO_CRYPTO_CURVE_NIST_P384 4
#define VIRTIO_CRYPTO_CURVE_NIST_P521 5
```

对于 ECDSA 算法，附加参数如下：

```c
struct virtio_crypto_ecdsa_session_para {
    /* See VIRTIO_CRYPTO_CURVE_* above */
    le32 curve_id;
};
```

AKCIPHER 会话请求的定长和变长参数如下：

```c
struct virtio_crypto_akcipher_create_session_flf {
    /* Device read only portion */

    /* See VIRTIO_CRYPTO_AKCIPHER_* above */
    le32 algo;
#define VIRTIO_CRYPTO_AKCIPHER_KEY_TYPE_PUBLIC 1
#define VIRTIO_CRYPTO_AKCIPHER_KEY_TYPE_PRIVATE 2
    le32 key_type;
    /* length of key */
    le32 key_len;

#define VIRTIO_CRYPTO_AKCIPHER_SESS_ALGO_SPEC_HDR_SIZE 44
    u8 algo_flf[VIRTIO_CRYPTO_AKCIPHER_SESS_ALGO_SPEC_HDR_SIZE];
};

struct virtio_crypto_akcipher_create_session_vlf {
    /* Device read only portion */
    u8 key[key_len];
};
```

`algo` 决定 `algo_flf` 使用哪种类型。`algo_flf` 固定为 44 字节，**必须**包含下列结构之一，或者本身就是下列结构之一：

- struct virtio_crypto_rsa_session_para
- struct virtio_crypto_ecdsa_session_para

`key` 的长度由 struct virtio_crypto_akcipher_create_session_flf 中的 `key_len` 给出。

对于 RSA 算法，密钥需要按照 {ref}`PKCS#1 <intro:rfc3447>` 编码：私钥用 RSAPrivateKey 结构描述，公钥用 RSAPublicKey 结构描述。这些 ASN.1 结构采用 DER 编码规则编码（见 {ref}`rfc6025 <intro:rfc6025>`）。[^tn-rsa-names]

```c
RSAPrivateKey ::= SEQUENCE {
    version          INTEGER,
    modulus          INTEGER,
    publicExponent   INTEGER,
    privateExponent  INTEGER,
    prime1           INTEGER,
    prime2           INTEGER,
    exponent1        INTEGER,
    exponent1        INTEGER,
    coefficient      INTEGER,
    otherPrimeInfos  OtherPrimeInfos OPTIONAL
}

OtherPrimeInfos ::= SEQUENCE SIZE(1...MAX) OF OtherPrimeInfo

OtherPrimeINfo ::= SEQUENCE {
    prime           INTEGER,
    exponent        INTEGER,
    coefficient     INTEGER
}

RSAPublicKey ::= SEQUENCE {
    modulus         INTEGER,
    publicExponent  INTEGER
}
```

对于 ECDSA 算法，私钥按照 {ref}`RFC5915 <intro:rfc5915>` 编码：ECDSA 算法的私钥用 ASN.1 结构 ECPrivateKey 描述，并采用 DER 编码规则编码（见 {ref}`rfc6025 <intro:rfc6025>`）。[^tn-ec-sequence]

```c
ECPrivateKey ::= SEQUNCE {
    version         INTEGER,
    privateKey      OCTET STRING,
    parameters [0]  ECParameters {{ NamedCurve }} OPTIONAL,
    publicKey  [1]  BIT STRING OPTIONAL
}
```

ECDSA 算法的公钥按照 {ref}`SEC1 <intro:sec1>` 编码，用 ASN.1 结构 ECPoint 描述。使用 ECDSA 公钥初始化会话时，ECPoint 采用 DER 编码，`key` 只包含 ECPoint 的值部分，即省略 OCTET STRING 的头部（见 {ref}`rfc6025 <intro:rfc6025>`）。

```c
ECPoint ::= OCTET STRING
```

`key` 的长度由 struct virtio_crypto_akcipher_create_session_flf 中的 `key_len` 给出。

(drivernormative:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-create-session)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：会话操作：创建会话

- 驱动**必须**按服务类型设置 `opcode` 字段：CIPHER、HASH、MAC、AEAD 或 AKCIPHER。
- 驱动**必须**依次设置控制通用头、特定于 opcode 的头部、特定于 opcode 的附加参数和特定于 opcode 的结果缓冲区。见 {numref}`{number} <sec:device-types-crypto-device-device-operation-control-virtqueue>`。
- 驱动**必须**把 `reversed` 字段置零。[^tn-reserved]

(devicenormative:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-create-session)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：会话操作：创建会话

- 设备**必须**根据控制通用头中的 `opcode`，使用相应的特定于 opcode 的结构。
- 设备**必须**按所用的结构提取附加参数。
- 完成会话创建后，设备**必须**把 `status` 字段设置为 enum VIRTIO_CRYPTO_STATUS 中的某个值：

  - 会话创建成功时为 VIRTIO_CRYPTO_OK。

  - 所请求的算法或操作不受支持时为 VIRTIO_CRYPTO_NOTSUPP。

  - 没有空闲会话 ID 时为 VIRTIO_CRYPTO_NOSPC（仅在协商了 VIRTIO_CRYPTO_F_REVISION_1 特性位时）。

  - 发生上文未提及的失败时为 VIRTIO_CRYPTO_ERR。

- 设备**必须**仅在 status 设置为 VIRTIO_CRYPTO_OK 时，才把 `session_id` 字段设置为唯一的会话标识符。

(drivernormative:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-destroy-session)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：会话操作：销毁会话

- 驱动**必须**按服务类型设置 `opcode` 字段：CIPHER、HASH、MAC、AEAD 或 AKCIPHER。
- 驱动**必须**把 `session_id` 设为创建会话时设备分配的有效值。

(devicenormative:device-types-crypto-device-device-operation-control-virtqueue-session-operation-session-operation-destroy-session)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：会话操作：销毁会话

- 设备**必须**把 `status` 字段置为 enum VIRTIO_CRYPTO_STATUS 中的某个值：

  - 会话创建成功时为 VIRTIO_CRYPTO_OK。

  - 出现任何失败时为 VIRTIO_CRYPTO_ERR。

(sec:device-types-crypto-device-device-operation-data-virtqueue)=
### 数据 virtqueue

驱动使用数据 virtqueue 向设备发送加密操作请求，并完成加密操作。

dataq 的头部如下：

```c
struct virtio_crypto_op_header {
#define VIRTIO_CRYPTO_CIPHER_ENCRYPT \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_CIPHER, 0x00)
#define VIRTIO_CRYPTO_CIPHER_DECRYPT \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_CIPHER, 0x01)
#define VIRTIO_CRYPTO_HASH \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_HASH, 0x00)
#define VIRTIO_CRYPTO_MAC \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_MAC, 0x00)
#define VIRTIO_CRYPTO_AEAD_ENCRYPT \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_AEAD, 0x00)
#define VIRTIO_CRYPTO_AEAD_DECRYPT \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_AEAD, 0x01)
#define VIRTIO_CRYPTO_AKCIPHER_ENCRYPT \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_AKCIPHER, 0x00)
#define VIRTIO_CRYPTO_AKCIPHER_DECRYPT \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_AKCIPHER, 0x01)
#define VIRTIO_CRYPTO_AKCIPHER_SIGN \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_AKCIPHER, 0x02)
#define VIRTIO_CRYPTO_AKCIPHER_VERIFY \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_AKCIPHER, 0x03)
#define VIRTIO_CRYPTO_IPSEC_OUTBOUND \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_IPSEC, 0x00)
#define VIRTIO_CRYPTO_IPSEC_INBOUND \
    VIRTIO_CRYPTO_OPCODE(VIRTIO_CRYPTO_SERVICE_IPSEC, 0x01)
    le32 opcode;
    /* algo should be service-specific algorithms */
    le32 algo;
    le64 session_id;
#define VIRTIO_CRYPTO_FLAG_SESSION_MODE 1
    /* control flag to control the request */
    le32 flag;
    le32 padding;
};
```

::::{note}
如果未协商 VIRTIO_CRYPTO_F_REVISION_1，`flag` 被忽略。

如果协商了 VIRTIO_CRYPTO_F_REVISION_1 但未协商 VIRTIO_CRYPTO_F_\<SERVICE\>_STATELESS_MODE，那么当 `flag` 中未设置 VIRTIO_CRYPTO_FLAG_SESSION_MODE 时，设备**应当**拒绝 \<SERVICE\> 请求。

对于 VIRTIO_CRYPTO_IPSEC_OUTBOUND 和 VIRTIO_CRYPTO_IPSEC_INBOUND 这两个 opcode，`algo` 被忽略。

对于 VIRTIO_CRYPTO_IPSEC_OUTBOUND，`session_id` **必须**设为用 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA 资源类型创建的某个资源对象的 `id`。

对于 VIRTIO_CRYPTO_IPSEC_INBOUND，`session_id` **必须**设为用 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA 资源类型创建的某个资源对象的 `id`。
::::

dataq 请求由四部分组成：

```c
struct virtio_crypto_op_data_req {
    /* Device read only portion */

    struct virtio_crypto_op_header header;

#define VIRTIO_CRYPTO_DATAQ_OP_SPEC_HDR_LEGACY 48
    /* fixed length fields, opcode specific */
    u8 op_flf[flf_len];

    /* Device read && write portion */
    /* variable length fields, opcode specific */
    u8 op_vlf[vlf_len];

    /* Device write only portion */
    struct virtio_crypto_inhdr inhdr;
};
```

`header` 是通用头部（见上文）。

`op_flf` 是与 `header` 中 opcode 对应的头部。

`flf_len` 取决于 VIRTIO_CRYPTO_F_REVISION_1 特性位（见下文）。

`op_vlf` 是与 `header` 中 opcode 对应的参数。

`vlf_len` 是所用具体结构的大小。

- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_CIPHER_ENCRYPT 或 VIRTIO_CRYPTO_CIPHER_DECRYPT，那么：

  - 若协商了 VIRTIO_CRYPTO_F_CIPHER_STATELESS_MODE，`op_flf` 为 struct virtio_crypto_sym_data_flf_stateless，`op_vlf` 为 struct virtio_crypto_sym_data_vlf_stateless。

  - 若未协商 VIRTIO_CRYPTO_F_CIPHER_STATELESS_MODE，则协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_sym_data_flf，未协商时该结构填充到 48 字节；`op_vlf` 为 struct virtio_crypto_sym_data_vlf。

- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_HASH，那么：

  - 若协商了 VIRTIO_CRYPTO_F_HASH_STATELESS_MODE，`op_flf` 为 struct virtio_crypto_hash_data_flf_stateless，`op_vlf` 为 struct virtio_crypto_hash_data_vlf_stateless。

  - 若未协商 VIRTIO_CRYPTO_F_HASH_STATELESS_MODE，则协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_hash_data_flf，未协商时该结构填充到 48 字节；`op_vlf` 为 struct virtio_crypto_hash_data_vlf。

- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_MAC，那么：

  - 若协商了 VIRTIO_CRYPTO_F_MAC_STATELESS_MODE，`op_flf` 为 struct virtio_crypto_mac_data_flf_stateless，`op_vlf` 为 struct virtio_crypto_mac_data_vlf_stateless。

  - 若未协商 VIRTIO_CRYPTO_F_MAC_STATELESS_MODE，则协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_mac_data_flf，未协商时该结构填充到 48 字节；`op_vlf` 为 struct virtio_crypto_mac_data_vlf。

- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_AEAD_ENCRYPT 或 VIRTIO_CRYPTO_AEAD_DECRYPT，那么：

  - 若协商了 VIRTIO_CRYPTO_F_AEAD_STATELESS_MODE，`op_flf` 为 struct virtio_crypto_aead_data_flf_stateless，`op_vlf` 为 struct virtio_crypto_aead_data_vlf_stateless。

  - 若未协商 VIRTIO_CRYPTO_F_AEAD_STATELESS_MODE，则协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_aead_data_flf，未协商时该结构填充到 48 字节；`op_vlf` 为 struct virtio_crypto_aead_data_vlf。

- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_AKCIPHER_ENCRYPT、VIRTIO_CRYPTO_AKCIPHER_DECRYPT、VIRTIO_CRYPTO_AKCIPHER_SIGN 或 VIRTIO_CRYPTO_AKCIPHER_VERIFY，那么：

  - 若协商了 VIRTIO_CRYPTO_F_AKCIPHER_STATELESS_MODE，`op_flf` 为 struct virtio_crypto_akcipher_data_flf_statless，`op_vlf` 为 struct virtio_crypto_akcipher_data_vlf_stateless。[^tn-stateless]

  - 若未协商 VIRTIO_CRYPTO_F_AKCIPHER_STATELESS_MODE，则协商了 VIRTIO_CRYPTO_F_REVISION_1 时 `op_flf` 为 struct virtio_crypto_akcipher_data_flf，未协商时该结构填充到 48 字节；`op_vlf` 为 struct virtio_crypto_akcipher_data_vlf。

- 如果 `header` 中的 opcode 是 VIRTIO_CRYPTO_IPSEC_OUTBOUND 或 VIRTIO_CRYPTO_IPSEC_INBOUND，那么：

  - `op_flf` 为 struct virtio_crypto_ipsec_data_flf，`op_vlf` 为 struct virtio_crypto_ipsec_data_vlf。仅适用于会话模式。

`inhdr` 是统一的输入头部，用于返回操作状态，定义如下：

```c
struct virtio_crypto_inhdr {
    u8 status;
};
```

(sec:device-types-crypto-device-device-operation-hash-service-operation)=
### HASH 服务操作

会话模式的 HASH 服务请求如下：

```c
struct virtio_crypto_hash_data_flf {
    /* length of source data */
    le32 src_data_len;
    /* hash result length */
    le32 hash_result_len;
};

struct virtio_crypto_hash_data_vlf {
    /* Device read only portion */
    /* Source data */
    u8 src_data[src_data_len];

    /* Device write only portion */
    /* Hash result data */
    u8 hash_result[hash_result_len];
};
```

每个数据请求都用 virtio_crypto_hash_data_flf 结构和 virtio_crypto_hash_data_vlf 结构存放执行 HASH 操作所需的信息。

`src_data` 是待处理的源数据，`src_data_len` 是源数据的长度。`hash_result` 是结果数据，`hash_result_len` 是其长度。

无状态模式的 HASH 服务请求如下：

```c
struct virtio_crypto_hash_data_flf_stateless {
    struct {
        /* See VIRTIO_CRYPTO_HASH_* above */
        le32 algo;
    } sess_para;

    /* length of source data */
    le32 src_data_len;
    /* hash result length */
    le32 hash_result_len;
    le32 reserved;
};
struct virtio_crypto_hash_data_vlf_stateless {
    /* Device read only portion */
    /* Source data */
    u8 src_data[src_data_len];

    /* Device write only portion */
    /* Hash result data */
    u8 hash_result[hash_result_len];
};
```

(drivernormative:device-types-crypto-device-device-operation-hash-service-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：HASH 服务操作

- 如果驱动使用会话模式，那么驱动**必须**把 struct virtio_crypto_op_header 中的 `session_id` 设为创建会话时设备分配的有效值。
- 如果协商了 VIRTIO_CRYPTO_F_HASH_STATELESS_MODE 特性位：1) 驱动使用无状态模式时，**必须**把 struct virtio_crypto_op_header 中的 `flag` 字段置零，并**必须**设置 struct virtio_crypto_hash_data_flf_stateless.sess_para 中的各字段；2) 驱动使用会话模式时，**必须**把 struct virtio_crypto_op_header 中的 `flag` 字段置为 VIRTIO_CRYPTO_FLAG_SESSION_MODE。
- 驱动**必须**把 struct virtio_crypto_op_header 中的 `opcode` 置为 VIRTIO_CRYPTO_HASH。

(devicenormative:device-types-crypto-device-device-operation-hash-service-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：HASH 服务操作

- 设备**必须**依据数据通用头中的 `opcode` 使用对应的结构。
- 如果协商了 VIRTIO_CRYPTO_F_HASH_STATELESS_MODE 特性位，设备**必须**解析 struct virtio_crypto_op_header 中的 `flag` 字段，以判断驱动使用的是哪种模式。
- HASH 操作成功时，设备**必须**把结果写入 hash_result[]。
- 设备**必须**把 struct virtio_crypto_inhdr 中的 `status` 置为 enum VIRTIO_CRYPTO_STATUS 中的某个值：

  - 操作成功时为 VIRTIO_CRYPTO_OK。

  - 所请求的算法或操作不受支持时为 VIRTIO_CRYPTO_NOTSUPP。

  - 会话模式下会话 ID 无效时为 VIRTIO_CRYPTO_INVSESS。

  - 发生上文未提及的失败时为 VIRTIO_CRYPTO_ERR。

(sec:device-types-crypto-device-device-operation-mac-service-operation)=
### MAC 服务操作

会话模式的 MAC 服务请求如下：

```c
struct virtio_crypto_mac_data_flf {
    struct virtio_crypto_hash_data_flf hdr;
};

struct virtio_crypto_mac_data_vlf {
    /* Device read only portion */
    /* Source data */
    u8 src_data[src_data_len];

    /* Device write only portion */
    /* Hash result data */
    u8 hash_result[hash_result_len];
};
```

每个请求都用 virtio_crypto_mac_data_flf 结构和 virtio_crypto_mac_data_vlf 结构存放执行 MAC 操作所需的信息。

`src_data` 是待处理的源数据，`src_data_len` 是源数据的长度。`hash_result` 是结果数据，`hash_result_len` 是其长度。

无状态模式的 MAC 服务请求如下：

```c
struct virtio_crypto_mac_data_flf_stateless {
    struct {
        /* See VIRTIO_CRYPTO_MAC_* above */
        le32 algo;
        /* length of authenticated key */
        le32 auth_key_len;
    } sess_para;

    /* length of source data */
    le32 src_data_len;
    /* hash result length */
    le32 hash_result_len;
};

struct virtio_crypto_mac_data_vlf_stateless {
    /* Device read only portion */
    /* The authenticated key */
    u8 auth_key[auth_key_len];
    /* Source data */
    u8 src_data[src_data_len];

    /* Device write only portion */
    /* Hash result data */
    u8 hash_result[hash_result_len];
};
```

`auth_key` 是处理过程中使用的认证密钥，`auth_key_len` 是该密钥的长度。

(drivernormative:device-types-crypto-device-device-operation-mac-service-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：MAC 服务操作

- 如果驱动使用会话模式，那么驱动**必须**把 struct virtio_crypto_op_header 中的 `session_id` 设为创建会话时设备分配的有效值。
- 如果协商了 VIRTIO_CRYPTO_F_MAC_STATELESS_MODE 特性位：1) 驱动使用无状态模式时，**必须**把 struct virtio_crypto_op_header 中的 `flag` 字段置零，并**必须**设置 struct virtio_crypto_mac_data_flf_stateless.sess_para 中的各字段；2) 驱动使用会话模式时，**必须**把 struct virtio_crypto_op_header 中的 `flag` 字段置为 VIRTIO_CRYPTO_FLAG_SESSION_MODE。
- 驱动**必须**把 struct virtio_crypto_op_header 中的 `opcode` 置为 VIRTIO_CRYPTO_MAC。

(devicenormative:device-types-crypto-device-device-operation-mac-service-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：MAC 服务操作

- 如果协商了 VIRTIO_CRYPTO_F_MAC_STATELESS_MODE 特性位，设备**必须**解析 struct virtio_crypto_op_header 中的 `flag` 字段，以判断驱动使用的是哪种模式。
- MAC 操作成功时，设备**必须**把结果写入 hash_result[]。
- 设备**必须**把 struct virtio_crypto_inhdr 中的 `status` 置为 enum VIRTIO_CRYPTO_STATUS 中的某个值：

  - 操作成功时为 VIRTIO_CRYPTO_OK。

  - 所请求的算法或操作不受支持时为 VIRTIO_CRYPTO_NOTSUPP。

  - 会话模式下会话 ID 无效时为 VIRTIO_CRYPTO_INVSESS。

  - 发生上文未提及的失败时为 VIRTIO_CRYPTO_ERR。

(sec:device-types-crypto-device-device-operation-symmetric-algorithms-operation)=
### 对称算法操作

会话模式的 CIPHER 服务请求如下：

```c
struct virtio_crypto_cipher_data_flf {
    /*
     * Byte Length of valid IV/Counter data pointed to by the below iv data.
     *
     * For block ciphers in CBC or F8 mode, or for Kasumi in F8 mode, or for
     *   SNOW3G in UEA2 mode, this is the length of the IV (which
     *   must be the same as the block length of the cipher).
     * For block ciphers in CTR mode, this is the length of the counter
     *   (which must be the same as the block length of the cipher).
     */
    le32 iv_len;
    /* length of source data */
    le32 src_data_len;
    /* length of destination data */
    le32 dst_data_len;
    le32 padding;
};

struct virtio_crypto_cipher_data_vlf {
    /* Device read only portion */

    /*
     * Initialization Vector or Counter data.
     *
     * For block ciphers in CBC or F8 mode, or for Kasumi in F8 mode, or for
     *   SNOW3G in UEA2 mode, this is the Initialization Vector (IV)
     *   value.
     * For block ciphers in CTR mode, this is the counter.
     * For AES-XTS, this is the 128bit tweak, i, from IEEE Std 1619-2007.
     *
     * The IV/Counter will be updated after every partial cryptographic
     * operation.
     */
    u8 iv[iv_len];
    /* Source data */
    u8 src_data[src_data_len];

    /* Device write only portion */
    /* Destination data */
    u8 dst_data[dst_data_len];
};
```

会话模式的算法链式请求如下：

```c
struct virtio_crypto_alg_chain_data_flf {
    le32 iv_len;
    /* Length of source data */
    le32 src_data_len;
    /* Length of destination data */
    le32 dst_data_len;
    /* Starting point for cipher processing in source data */
    le32 cipher_start_src_offset;
    /* Length of the source data that the cipher will be computed on */
    le32 len_to_cipher;
    /* Starting point for hash processing in source data */
    le32 hash_start_src_offset;
    /* Length of the source data that the hash will be computed on */
    le32 len_to_hash;
    /* Length of the additional auth data */
    le32 aad_len;
    /* Length of the hash result */
    le32 hash_result_len;
    le32 reserved;
};

struct virtio_crypto_alg_chain_data_vlf {
    /* Device read only portion */

    /* Initialization Vector or Counter data */
    u8 iv[iv_len];
    /* Source data */
    u8 src_data[src_data_len];
    /* Additional authenticated data if exists */
    u8 aad[aad_len];

    /* Device write only portion */

    /* Destination data */
    u8 dst_data[dst_data_len];
    /* Hash result data */
    u8 hash_result[hash_result_len];
};
```

会话模式的对称算法请求如下：

```c
struct virtio_crypto_sym_data_flf {
    /* Device read only portion */

#define VIRTIO_CRYPTO_SYM_DATA_REQ_HDR_SIZE    40
    u8 op_type_flf[VIRTIO_CRYPTO_SYM_DATA_REQ_HDR_SIZE];

    /* See above VIRTIO_CRYPTO_SYM_OP_* */
    le32 op_type;
    le32 padding;
};

struct virtio_crypto_sym_data_vlf {
    u8 op_type_vlf[sym_para_len];
};
```

每个请求都用 virtio_crypto_sym_data_flf 结构和 virtio_crypto_sym_data_flf 结构存放执行 CIPHER 操作所需的信息。

`op_type_flf` 是与 `op_type` 对应的头部，**必须**以下列结构之一开头，或者本身就是其中之一：

- struct virtio_crypto_cipher_data_flf
- struct virtio_crypto_alg_chain_data_flf

`op_type_flf` 的长度固定为 40 字节，未使用部分的数据（如果有）会被忽略。

`op_type_vlf` 是与 `op_type` 对应的参数，**必须**以下列结构之一开头，或者本身就是其中之一：

- struct virtio_crypto_cipher_data_vlf
- struct virtio_crypto_alg_chain_data_vlf

`sym_para_len` 是所用具体结构的大小。

无状态模式的 CIPHER 服务请求如下：

```c
struct virtio_crypto_cipher_data_flf_stateless {
    struct {
        /* See VIRTIO_CRYPTO_CIPHER* above */
        le32 algo;
        /* length of key */
        le32 key_len;

        /* See VIRTIO_CRYPTO_OP_* above */
        le32 op;
    } sess_para;

    /*
     * Byte Length of valid IV/Counter data pointed to by the below iv data.
     */
    le32 iv_len;
    /* length of source data */
    le32 src_data_len;
    /* length of destination data */
    le32 dst_data_len;
};

struct virtio_crypto_cipher_data_vlf_stateless {
    /* Device read only portion */

    /* The cipher key */
    u8 cipher_key[key_len];

    /* Initialization Vector or Counter data. */
    u8 iv[iv_len];
    /* Source data */
    u8 src_data[src_data_len];

    /* Device write only portion */
    /* Destination data */
    u8 dst_data[dst_data_len];
};
```

无状态模式的算法链式请求如下：

```c
struct virtio_crypto_alg_chain_data_flf_stateless {
    struct {
        /* See VIRTIO_CRYPTO_SYM_ALG_CHAIN_ORDER_* above */
        le32 alg_chain_order;
        /* length of the additional authenticated data in bytes */
        le32 aad_len;

        struct {
            /* See VIRTIO_CRYPTO_CIPHER* above */
            le32 algo;
            /* length of key */
            le32 key_len;
            /* See VIRTIO_CRYPTO_OP_* above */
            le32 op;
        } cipher;

        struct {
            /* See VIRTIO_CRYPTO_HASH_* or VIRTIO_CRYPTO_MAC_* above */
            le32 algo;
            /* length of authenticated key */
            le32 auth_key_len;
            /* See VIRTIO_CRYPTO_SYM_HASH_MODE_* above */
            le32 hash_mode;
        } hash;
    } sess_para;

    le32 iv_len;
    /* Length of source data */
    le32 src_data_len;
    /* Length of destination data */
    le32 dst_data_len;
    /* Starting point for cipher processing in source data */
    le32 cipher_start_src_offset;
    /* Length of the source data that the cipher will be computed on */
    le32 len_to_cipher;
    /* Starting point for hash processing in source data */
    le32 hash_start_src_offset;
    /* Length of the source data that the hash will be computed on */
    le32 len_to_hash;
    /* Length of the additional auth data */
    le32 aad_len;
    /* Length of the hash result */
    le32 hash_result_len;
    le32 reserved;
};

struct virtio_crypto_alg_chain_data_vlf_stateless {
    /* Device read only portion */

    /* The cipher key */
    u8 cipher_key[key_len];
    /* The auth key */
    u8 auth_key[auth_key_len];
    /* Initialization Vector or Counter data */
    u8 iv[iv_len];
    /* Additional authenticated data if exists */
    u8 aad[aad_len];
    /* Source data */
    u8 src_data[src_data_len];

    /* Device write only portion */

    /* Destination data */
    u8 dst_data[dst_data_len];
    /* Hash result data */
    u8 hash_result[hash_result_len];
};
```

无状态模式的对称算法请求如下：

```c
struct virtio_crypto_sym_data_flf_stateless {
    /* Device read only portion */
#define VIRTIO_CRYPTO_SYM_DATE_REQ_HDR_STATELESS_SIZE    72
    u8 op_type_flf[VIRTIO_CRYPTO_SYM_DATE_REQ_HDR_STATELESS_SIZE];

    /* Device write only portion */
    /* See above VIRTIO_CRYPTO_SYM_OP_* */
    le32 op_type;
};

struct virtio_crypto_sym_data_vlf_stateless {
    u8 op_type_vlf[sym_para_len];
};
```

`op_type_flf` 是与 `op_type` 对应的头部，**必须**以下列结构之一开头，或者本身就是其中之一：

- struct virtio_crypto_cipher_data_flf_stateless
- struct virtio_crypto_alg_chain_data_flf_stateless

`op_type_flf` 的长度固定为 72 字节，未使用部分的数据（如果有）会被忽略。

`op_type_vlf` 是与 `op_type` 对应的参数，**必须**以下列结构之一开头，或者本身就是其中之一：

- struct virtio_crypto_cipher_data_vlf_stateless
- struct virtio_crypto_alg_chain_data_vlf_stateless

`sym_para_len` 是所用具体结构的大小。

(drivernormative:device-types-crypto-device-device-operation-symmetric-algorithms-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：对称算法操作

- 如果驱动使用会话模式，那么驱动**必须**把 struct virtio_crypto_op_header 中的 `session_id` 设为创建会话时设备分配的有效值。
- 如果协商了 VIRTIO_CRYPTO_F_CIPHER_STATELESS_MODE 特性位：1) 驱动使用无状态模式时，**必须**把 struct virtio_crypto_op_header 中的 `flag` 字段置零，并**必须**设置 struct virtio_crypto_cipher_data_flf_stateless.sess_para 或 struct virtio_crypto_alg_chain_data_flf_stateless.sess_para 中的各字段；2) 驱动使用会话模式时，**必须**把 struct virtio_crypto_op_header 中的 `flag` 字段置为 VIRTIO_CRYPTO_FLAG_SESSION_MODE。
- 驱动**必须**把 struct virtio_crypto_op_header 中的 `opcode` 字段置为 VIRTIO_CRYPTO_CIPHER_ENCRYPT 或 VIRTIO_CRYPTO_CIPHER_DECRYPT。
- 如果请求基于 VIRTIO_CRYPTO_SYM_OP_CIPHER，驱动**必须**在 struct virtio_crypto_sym_data_flf 中给出 struct virtio_crypto_cipher_data_flf 的各字段，并在 struct virtio_crypto_sym_data_vlf 中给出 struct virtio_crypto_cipher_data_vlf 的各字段。
- 如果请求是 VIRTIO_CRYPTO_SYM_OP_ALGORITHM_CHAINING 类型，驱动**必须**在 struct virtio_crypto_sym_data_flf 中给出 struct virtio_crypto_alg_chain_data_flf 的各字段，并在 struct virtio_crypto_sym_data_vlf 中给出 struct virtio_crypto_alg_chain_data_vlf 的各字段。

(devicenormative:device-types-crypto-device-device-operation-symmetric-algorithms-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：对称算法操作

- 如果协商了 VIRTIO_CRYPTO_F_CIPHER_STATELESS_MODE 特性位，设备**必须**解析 struct virtio_crypto_op_header 中的 `flag` 字段，以判断驱动使用的是哪种模式。
- 设备**必须**依据通用头中的 `opcode` 字段解析 virtio_crypto_sym_data_req。
- 如果请求基于 VIRTIO_CRYPTO_SYM_OP_CIPHER，设备**必须**解析 struct virtio_crypto_sym_data_flf 中的 struct virtio_crypto_cipher_data_flf 各字段，以及 struct virtio_crypto_sym_data_vlf 中的 struct virtio_crypto_cipher_data_vlf 各字段。
- 如果请求是 VIRTIO_CRYPTO_SYM_OP_ALGORITHM_CHAINING 类型，设备**必须**解析 struct virtio_crypto_sym_data_flf 中的 struct virtio_crypto_alg_chain_data_flf 各字段，以及 struct virtio_crypto_sym_data_vlf 中的 struct virtio_crypto_alg_chain_data_vlf 各字段。
- 在纯 CIPHER 模式和算法链式模式下，设备都**必须**把密码操作的结果写入 dst_data[]。
- 在纯算法链式模式下解析附加认证数据之前，设备**必须**检查 `para`.`add_len` 是否大于 0。[^tn-aad-len]
- 如果请求是 VIRTIO_CRYPTO_SYM_OP_ALGORITHM_CHAINING 类型，设备**必须**把 HASH/MAC 操作的结果写入 hash_result[]。
- 设备**必须**把 struct virtio_crypto_inhdr 中的 `status` 字段置为 enum VIRTIO_CRYPTO_STATUS 中的某个值：

  - 操作成功时为 VIRTIO_CRYPTO_OK。

  - 所请求的算法或操作不受支持时为 VIRTIO_CRYPTO_NOTSUPP。

  - 会话模式下会话 ID 无效时为 VIRTIO_CRYPTO_INVSESS。

  - 发生上文未提及的失败时为 VIRTIO_CRYPTO_ERR。

(sec:device-types-crypto-device-device-operation-aead-service-operation)=
### AEAD 服务操作

会话模式的对称算法请求如下：

```c
struct virtio_crypto_aead_data_flf {
    /*
     * Byte Length of valid IV data.
     *
     * For GCM mode, this is either 12 (for 96-bit IVs) or 16, in which
     *   case iv points to J0.
     * For CCM mode, this is the length of the nonce, which can be in the
     *   range 7 to 13 inclusive.
     */
    le32 iv_len;
    /* length of additional auth data */
    le32 aad_len;
    /* length of source data */
    le32 src_data_len;
    /* length of dst data, this should be at least src_data_len + tag_len */
    le32 dst_data_len;
    /* Authentication tag length */
    le32 tag_len;
    le32 reserved;
};

struct virtio_crypto_aead_data_vlf {
    /* Device read only portion */

    /*
     * Initialization Vector data.
     *
     * For GCM mode, this is either the IV (if the length is 96 bits) or J0
     *   (for other sizes), where J0 is as defined by NIST SP800-38D.
     *   Regardless of the IV length, a full 16 bytes needs to be allocated.
     * For CCM mode, the first byte is reserved, and the nonce should be
     *   written starting at &iv[1] (to allow space for the implementation
     *   to write in the flags in the first byte).  Note that a full 16 bytes
     *   should be allocated, even though the iv_len field will have
     *   a value less than this.
     *
     * The IV will be updated after every partial cryptographic operation.
     */
    u8 iv[iv_len];
    /* Source data */
    u8 src_data[src_data_len];
    /* Additional authenticated data if exists */
    u8 aad[aad_len];

    /* Device write only portion */
    /* Pointer to output data */
    u8 dst_data[dst_data_len];
};
```

每个请求都用 virtio_crypto_aead_data_flf 结构和 virtio_crypto_aead_data_flf 结构存放执行 AEAD 操作所需的信息。

无状态模式的 AEAD 服务请求如下：

```c
struct virtio_crypto_aead_data_flf_stateless {
    struct {
        /* See VIRTIO_CRYPTO_AEAD_* above */
        le32 algo;
        /* length of key */
        le32 key_len;
        /* encrypt or decrypt, See above VIRTIO_CRYPTO_OP_* */
        le32 op;
    } sess_para;

    /* Byte Length of valid IV data. */
    le32 iv_len;
    /* Authentication tag length */
    le32 tag_len;
    /* length of additional auth data */
    le32 aad_len;
    /* length of source data */
    le32 src_data_len;
    /* length of dst data, this should be at least src_data_len + tag_len */
    le32 dst_data_len;
};

struct virtio_crypto_aead_data_vlf_stateless {
    /* Device read only portion */

    /* The cipher key */
    u8 key[key_len];
    /* Initialization Vector data. */
    u8 iv[iv_len];
    /* Source data */
    u8 src_data[src_data_len];
    /* Additional authenticated data if exists */
    u8 aad[aad_len];

    /* Device write only portion */
    /* Pointer to output data */
    u8 dst_data[dst_data_len];
};
```

(drivernormative:device-types-crypto-device-device-operation-aead-service-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：AEAD 服务操作

- 如果驱动使用会话模式，那么驱动**必须**把 struct virtio_crypto_op_header 中的 `session_id` 设为创建会话时设备分配的有效值。
- 如果协商了 VIRTIO_CRYPTO_F_AEAD_STATELESS_MODE 特性位：1) 驱动使用无状态模式时，**必须**把 struct virtio_crypto_op_header 中的 `flag` 字段置零，并**必须**设置 struct virtio_crypto_aead_data_flf_stateless.sess_para 中的各字段；2) 驱动使用会话模式时，**必须**把 struct virtio_crypto_op_header 中的 `flag` 字段置为 VIRTIO_CRYPTO_FLAG_SESSION_MODE。
- 驱动**必须**把 struct virtio_crypto_op_header 中的 `opcode` 字段置为 VIRTIO_CRYPTO_AEAD_ENCRYPT 或 VIRTIO_CRYPTO_AEAD_DECRYPT。

(devicenormative:device-types-crypto-device-device-operation-aead-service-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：AEAD 服务操作

- 如果协商了 VIRTIO_CRYPTO_F_AEAD_STATELESS_MODE 特性位，设备**必须**依据通用头中的 `opcode` 字段解析 virtio_crypto_aead_data_vlf_stateless。
- 设备**必须**把密码操作的结果写入 dst_data[]。
- 设备**必须**把认证标签写入 dst_data[] 中加密结果之后的偏移处。
- 设备**必须**把 struct virtio_crypto_inhdr 中的 `status` 字段置为 enum VIRTIO_CRYPTO_STATUS 中的某个值：
- 当 `opcode` 字段为 VIRTIO_CRYPTO_AEAD_DECRYPT 时，设备**必须**完成验证，并把验证结果返回给驱动。

  - 操作成功时为 VIRTIO_CRYPTO_OK。

  - 所请求的算法或操作不受支持时为 VIRTIO_CRYPTO_NOTSUPP。

  - 验证结果不正确时为 VIRTIO_CRYPTO_BADMSG。

  - 会话模式下会话 ID 无效时为 VIRTIO_CRYPTO_INVSESS。

  - 发生上文未提及的失败时为 VIRTIO_CRYPTO_ERR。

(sec:device-types-crypto-device-device-operation-akcipher-service-operation)=
### AKCIPHER 服务操作

会话模式的 AKCIPHER 请求如下：

```c
struct virtio_crypto_akcipher_data_flf {
    /* length of source data */
    le32 src_data_len;
    /* length of dst data */
    le32 dst_data_len;
};

struct virtio_crypto_akcipher_data_vlf {
    /* Device read only portion */
    /* Source data */
    u8 src_data[src_data_len];

    /* Device write only portion */
    /* Pointer to output data */
    u8 dst_data[dst_data_len];
};
```

每个数据请求都用 virtio_crypto_akcipher_flf 结构和 virtio_crypto_akcipher_data_vlf 结构存放执行 AKCIPHER 操作所需的信息。[^tn-flf-names]

对于加密、解密和签名：`src_data` 是待处理的源数据。注意，对于签名操作，src_data 存放的是待签名数据，它通常是某些数据的摘要，而不是数据本身。`src_data_len` 是源数据的长度。`dst_result` 是结果数据，`dst_data_len` 是其长度。[^tn-dst-data]注意，结果的长度并不总是恰好等于 dst_data_len，驱动需要检查设备实际写入了多少字节，并据此计算结果的实际长度。

对于验证：`src_data_len` 表示签名的长度，`dst_data_len` 表示被签名数据的长度，被签名数据通常是某些数据的摘要。`src_data` 由签名和被签名数据拼接而成：src_data 中地址较低的部分存放签名，地址较高的部分存放被签名数据。验证时 `dst_data` 总是为空。

不同算法的签名格式不同。对于 RSA 算法，结果取决于 `virtio_crypto_rsa_session_para` 结构中 `padding_algo` 字段指定的填充算法。

对于 ECDSA 算法，签名由以下 ASN.1 结构构成（见 {ref}`RFC3279 <intro:rfc3279>`），并且**必须**采用 DER 编码（见 {ref}`rfc6025 <intro:rfc6025>`）。

```c
Ecdsa-Sig-Value ::= SEQUENCE {
    r INTEGER,
    s INTEGER
}
```

无状态模式的 AKCIPHER 服务请求如下：[^tn-crypto-prefix]

```c
struct virtio_crypto_akcipher_data_flf_stateless {
    struct {
        /* See VIRTIO_CYRPTO_AKCIPHER* above */
        le32 algo;
        /* See VIRTIO_CRYPTO_AKCIPHER_KEY_TYPE_* above */
        le32 key_type;
        /* length of key */
        le32 key_len;

        /* algothrim specific parameters described above */
        union {
            struct virtio_crypto_rsa_session_para rsa;
            struct virtio_crypto_ecdsa_session_para ecdsa;
        } u;
    } sess_para;

    /* length of source data */
    le32 src_data_len;
    /* length of destination data */
    le32 dst_data_len;
};

struct virtio_crypto_akcipher_data_vlf_stateless {
    /* Device read only portion */
    u8 akcipher_key[key_len];

    /* Source data */
    u8 src_data[src_data_len];

    /* Device write only portion */
    u8 dst_data[dst_data_len];
};
```

无状态模式下，密钥和签名的格式以及 src_data 和 dst_data 的含义，均与会话模式相同。

(drivernormative:device-types-crypto-device-device-operation-akcipher-service-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：AKCIPHER 服务操作

- 如果驱动使用会话模式，那么驱动**必须**把 struct virtio_crypto_op_header 中的 `session_id` 设为创建会话时设备分配的有效值。
- 如果协商了 VIRTIO_CRYPTO_F_AKCIPHER_STATELESS_MODE 特性位：1) 驱动使用无状态模式时，**必须**把 struct virtio_crypto_op_header 中的 `flag` 字段置零，并**必须**设置 `struct virtio_crypto_akcipher_flf_stateless.sess_para` 中的各字段；2) 驱动使用会话模式时，**必须**把 struct virtio_crypto_op_header 中的 `flag` 字段置为 VIRTIO_CRYPTO_FLAG_SESSION_MODE。[^tn-flf-names]
- 驱动**必须**把 struct virtio_crypto_op_header 中的 `opcode` 字段置为下列之一：VIRTIO_CRYPTO_AKCIPHER_ENCRYPT、VIRTIO_CRYPTO_AKCIPHER_DESTROY_SESSION、VIRTIO_CRYPTO_AKCIPHER_SIGN、VIRTIO_CRYPTO_AKCIPHER_VERIFY。[^tn-akcipher-opcode]

(devicenormative:device-types-crypto-device-device-operation-akcipher-service-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：AKCIPHER 服务操作

- 如果协商了 VIRTIO_CRYPTO_F_AKCIPHER_STATELESS_MODE 特性位，设备**必须**依据通用头中的 `opcode` 字段解析 virtio_crypto_akcipher_data_vlf_stateless。
- 设备**必须**把密码操作的结果写入 dst_data[]。
- 设备**必须**把 struct virtio_crypto_inhdr 中的 `status` 字段置为 enum VIRTIO_CRYPTO_STATUS 中的某个值：

  - 操作成功时为 VIRTIO_CRYPTO_OK。

  - 所请求的算法或操作不受支持时为 VIRTIO_CRYPTO_NOTSUPP。

  - 验证结果不正确时为 VIRTIO_CRYPTO_BADMSG。

  - 会话模式下会话 ID 无效时为 VIRTIO_CRYPTO_INVSESS。

  - 签名验证失败时为 VIRTIO_CRYPTO_KEY_REJECTED。

  - 发生上文未提及的失败时为 VIRTIO_CRYPTO_ERR。

(sec:device-types-crypto-device-device-operation-ipsec-service-operation)=
### IPSEC 服务操作

加密设备可以支持处理 IPsec 协议操作。除标准的密码处理之外，加密设备还以旁路（lookaside）操作的方式处理 IPsec 协议操作。

IPsec 入方向处理：设备对给定报文执行解密、认证和完整性检查，并移除附加头部（在隧道模式下包括隧道头部）以及 ESP/AH 头部（见 {ref}`IPSEC <intro:ipsec>` RFC）。处理得到的报文只包含明文数据。

驱动可以通过以下方式请求 IPsec 入方向处理：

- 使用 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA 命令创建入方向 SA。
- 将 struct virtio_crypto_op_data_req 中的 `opcode` 设置为 VIRTIO_CRYPTO_IPSEC_INBOUND。

IPsec 出方向处理：设备执行加密、附加 ICV、更新/添加 IP 头部，并添加 ESP/AH 头部/尾部。处理得到的报文包含加密数据以及 IPsec 头部和尾部。

驱动可以通过以下方式请求 IPsec 出方向处理：

- 使用 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA 命令创建出方向 SA。
- 将 struct virtio_crypto_op_data_req 中的 `opcode` 设置为 VIRTIO_CRYPTO_IPSEC_OUTBOUND。

加密设备可以支持多个 IPsec SA，从而同时管理多条安全连接。IPsec SA 的相关信息见 {numref}`{number} <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects>`。

设备与驱动使用 VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP 能力表明 IPsec SA 的资源限额，该能力规定了 IPsec 出方向和入方向 SA 资源对象的数量上限。VIRTIO_CRYPTO_IPSEC_SA_CAP 能力规定了设备支持的 IPsec 协议能力。驱动在添加任何资源对象之前，通过设置 VIRTIO_CRYPTO_IPSEC_SA_CAP 能力来表明所用的 IPsec 参数。

驱动使用 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects>` 中所述的管理命令控制 IPsec SA 资源对象。

(par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities)=
#### 设备与驱动能力

(par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-resource-cap)=
##### VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP

VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP 能力表明 IPsec SA 的资源限额。`cap_specific_data` 的格式为 `struct virtio_crypto_ipsec_resource_cap`。

```c
struct virtio_crypto_ipsec_resource_cap {
        le32 inb_sa_limit;
        le32 outb_sa_limit;
};
```

`inb_sa_limit` 和 `outb_sa_limit` 分别表示设备能够创建的、可用于 IPsec 入方向与出方向处理的安全关联（SA）数量上限。

(par:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap)=
##### VIRTIO_CRYPTO_IPSEC_SA_CAP

VIRTIO_CRYPTO_IPSEC_SA_CAP 能力列出支持的 IPsec 模式，以及每种 IPsec 模式所支持的加密算法、认证算法和防重放窗口大小。`cap_specific_data` 的格式为 `struct virtio_crypto_ipsec_sa_cap_data`。

(lst:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap-virtio-crypto-ipsec-mode-cap)=
```c
struct virtio_crypto_ipsec_mode_cap {
        u8 mode;
        u8 reserved[3];
        le32 max_replay_win_sz;
        le32 options;
        le32 reserved1;
        le64 cipher_algo;
        le64 hmac_algo;
        le32 aead_algo;
        le32 max_cipher_key_len;
        le32 max_auth_key_len;
};

struct virtio_crypto_ipsec_sa_cap_data {
        u8 count;
        u8 reserved[7];
        struct virtio_crypto_ipsec_mode_cap cap_mode[];
};
```

`count` 表示 `mode` 数组中有效表项的数量。`cap_mode[]` 是支持的 IPsec 模式数组。每个数组元素中：

`mode` 指定 IPsec 模式，定义见 {numref}`table:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap-ipsec-modes`。`max_replay_win_sz` 指定设备支持的最大防重放窗口大小。该字段仅适用于入方向操作。

`options` 的每一位表示设备支持的一种 IPsec 协议选项，定义见 {numref}`table:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap-ipsec-options`。

`cipher_algo` 是 CIPHER 算法掩码，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-cipher-services>`。

`hmac_algo` 是 HMAC 算法掩码，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-mac-services>`。

`aead_algo` 是 AEAD 算法掩码，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-aead-services>`。

`max_cipher_key_len` 是设备支持的加密密钥最大长度。

`max_auth_key_len` 是设备支持的认证密钥最大长度。

::::{list-table} IPsec 模式
:name: table:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap-ipsec-modes
:header-rows: 1

* - 类型
  - 名称
  - 说明
* - 0x0
  - \-
  - 保留
* - 0x1
  - VIRTIO_CRYPTO_IPSEC_MODE_ESP_TUNNEL
  - 隧道模式下的 IPsec ESP 协议
* - 0x2
  - VIRTIO_CRYPTO_IPSEC_MODE_ESP_TRANSPORT
  - 传输模式下的 IPsec ESP 协议
* - 0x3
  - VIRTIO_CRYPTO_IPSEC_MODE_AH_TUNNEL
  - 隧道模式下的 IPsec AH 协议
* - 0x4
  - VIRTIO_CRYPTO_IPSEC_MODE_AH_TRANSPORT
  - 传输模式下的 IPsec AH 协议
::::

有关 ESP/AH IPsec 处理中隧道模式和传输模式的更多信息，见 {ref}`IPSEC <intro:ipsec>`。

::::{list-table} IPsec 选项
:name: table:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap-ipsec-options
:header-rows: 1

* - 位号
  - 名称
  - 说明
* - 0
  - VIRTIO_CRYPTO_IPSEC_ESN
  - 表示是否支持扩展序列号，见 {ref}`ESN <intro:esn>`
* - 1
  - VIRTIO_CRYPTO_IPSEC_UDP_ENCAP
  - 表示是否支持 UDP 封装，见 {ref}`UDP 封装 <intro:udp-encapsulation>`，仅适用于 ESP IPsec 处理
* - 2
  - VIRTIO_CRYPTO_IPSEC_COPY_DSCP
  - 表示是否支持复制 DSCP，见 {ref}`IPSEC <intro:ipsec>`
* - 3
  - VIRTIO_CRYPTO_IPSEC_DEC_TTL
  - 表示是否支持递减生存时间，见 {ref}`IPSEC <intro:ipsec>`
* - 4
  - VIRTIO_CRYPTO_IPSEC_COPY_DF
  - 表示是否支持复制 Don't Fragment 位，见 {ref}`IPSEC <intro:ipsec>`
* - 5
  - VIRTIO_CRYPTO_IPSEC_ECN
  - 表示是否支持复制显式拥塞通知，见 {ref}`IPSEC <intro:ipsec>`
* - 6
  - VIRTIO_CRYPTO_IPSEC_SA_LIFETIME
  - 表示是否支持 SA 生命周期特性，见 {ref}`IPSEC <intro:ipsec>`
::::

(par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects)=
#### 资源对象

(par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa)=
##### VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA

驱动可以拥有 0 到 `outb_sa_limit` 个出方向 SA，`outb_sa_limit` 由 VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP 能力规定。对于 IPsec 出方向 SA 资源对象，`resource_obj_specific_data` 的格式为 `struct virtio_crypto_resource_obj_ipsec_sa_256b_key`。

```c
struct in_addr {
        le32 s_addr;
};

struct in6_addr {
        u8 s6_u8[16];
};

struct virtio_crypto_ipsec_tunnel_param {
        /* Tunnel type: IPv4 or IPv6 */
        u8 type;
        u8 reserved[3];
        union {
                /* IPv4 tunnel header parameters */
                struct {
                        /* IPv4 source address */
                        struct in_addr src_ip;
                        /* IPv4 destination address */
                        struct in_addr dst_ip;
                        /* IPv4 Differentiated Services Code Point */
                        u8 dscp;
                        /* IPv4 Don't Fragment bit */
                        u8 df;
                        /* IPv4 Time To Live */
                        u8 ttl;
                        u8 reserved1;
                } ipv4;
                /* IPv6 tunnel header parameters */
                struct {
                        /* IPv6 source address */
                        struct in6_addr src_addr;
                        /* IPv6 destination address */
                        struct in6_addr dst_addr;
                        /* IPv6 flow label */
                        le32 flabel;
                        /* IPv6 hop limit */
                        u8 hlimit;
                        /* IPv6 Differentiated Services Code Point */
                        u8 dscp;
                        u8 reserved2[2];
                } ipv6;
        };
};

struct virtio_crypto_ipsec_lifetime {
        le64 packets_soft_limit;
        le64 bytes_soft_limit;
        le64 packets_hard_limit;
        le64 bytes_hard_limit;
};

struct virtio_crypto_resource_obj_ipsec_sa_256b_key {
        u8 mode;
        u8 direction;
        u8 reserved[2];
        le32 obj_id;
        le32 spi;
        le32 salt;
        le64 options;
        struct virtio_crypto_ipsec_tunnel_param param;
        le16 udp_sport;
        le16 udp_dport;
        le32 replay_win_sz;
        le64 cipher_algo;
        struct {
            le16 length;
            le16 reserved1;
            u8 data[32];
        } cipher_key;
        le64 auth_algo;
        struct {
            le16 length;
            le16 reserved2;
            u8 data[32];
        } auth_key;
        struct virtio_crypto_ipsec_lifetime life;
}
```

`mode` 指定 IPsec SA 的模式，见 {numref}`table:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap-ipsec-modes`。

`direction` 指定 IPsec SA 的方向。`obj_id` 指定该 SA 的对象 ID，可用于检索与该 IPsec SA 关联的、由驱动定义的数据。`spi` 是安全参数索引（SPI），用于唯一标识该 IPsec SA。`salt` 是密码操作中使用的 32 位盐值（salt）。

`options` 指定配置该 IPsec SA 的选项，见 {numref}`table:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-ipsec-sa-cap-ipsec-options`。

`param` 指定 IPsec 隧道模式的参数。`udp_sport` 是 UDP 封装的源端口。`udp_dport` 是 UDP 封装的目的端口。`replay_win_sz` 是防重放窗口大小，用于启用对序列号重放攻击的处理；窗口大小为 0 时禁用重放检查。

`cipher_algo` 是加密算法标识符，见 {numref}`{number} <sec:device-types-crypto-device-supported-crypto-services-cipher-services>`。`cipher_key` 指定加密密钥及其长度。`auth_algo` 是认证算法标识符。`auth_key` 指定认证密钥数据及其长度。`life` 配置 IPsec SA 的软生命周期和硬生命周期。IPsec SA 的生命周期规定了可处理的最大报文数或字节数。一旦达到任一硬上限，IPsec 操作就开始失败。当 SA 接近其硬生命周期上限时，软上限会产生告警状态。

::::{list-table} IPsec 方向
:name: table:device-types-crypto-device-device-operation-ipsec-service-operation-device-and-driver-capabilities-virtio-crypto-resource-obj-ipsec-outbound-sa-ipsec-direction
:header-rows: 1

* - 类型
  - 名称
  - 说明
* - 0x0
  - \-
  - 保留
* - 0x1
  - VIRTIO_CRYPTO_IPSEC_DIR_OUTBOUND
  - IPsec 出方向
* - 0x2
  - VIRTIO_CRYPTO_IPSEC_DIR_INBOUND
  - IPsec 入方向
::::

(par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-inbound-sa)=
##### VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA

驱动可以拥有 0 到 `inb_sa_limit` 个入方向 SA，`inb_sa_limit` 由 VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP 能力规定。对于 IPsec 入方向 SA 资源对象，`resource_obj_specific_data` 的格式为 `struct virtio_crypto_resource_obj_ipsec_sa`。[^tn-sa-type]

(par:device-types-crypto-device-device-operation-ipsec-service-operation-data-processing)=
#### 数据处理

IPsec 处理的数据请求如下：

```c
struct virtio_crypto_ipsec_data_flf {
        /* length of source data, full IP/IPsec packet */
        le32 src_data_len;
        /* length of dst data */
        le32 dst_data_len;
};

struct virtio_crypto_ipsec_data_vlf {
        /* Device read only portion */
        /* Source data */
        u8 src_data[src_data_len];

        /* Device write only portion */
        /* Pointer to output data */
        u8 dst_data[dst_data_len];
};
```

每个数据请求都用 virtio_crypto_ipsec_data_flf 结构和 virtio_crypto_ipsec_data_vlf 结构存放执行 IPSEC 操作所需的信息。

对于 IPsec 加密：`src_data` 是待处理的完整 IP 报文。`src_data_len` 是源数据的长度。`dst_result` 是处理得到的 ESP 加密报文，`dst_data_len` 是其长度。[^tn-dst-data]请注意，dst_data_len **必须**包含额外头部和尾部的长度。

对于 IPsec 解密：`src_data` 是待处理的 IPsec 报文。`src_data_len` 是源数据的长度。`dst_result` 是处理得到的明文 IP 报文，`dst_data_len` 是其长度。[^tn-dst-data]

(devicenormative:device-types-crypto-device-device-operation-ipsec-service-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：IPsec 服务操作

当设备支持 IPsec 操作时：

- 设备**必须**在 VIRTIO_ADMIN_CMD_CAP_SUPPORT_QUERY 命令的 `supported_caps` 中设置 VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP、VIRTIO_CRYPTO_IPSEC_SA_CAP 能力。[^tn-cap-query]
- 对资源类型 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA 和 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA，设备**必须**支持管理命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY。

当 VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP 或 VIRTIO_CRYPTO_IPSEC_SA_CAP 能力中的任何一个被禁用时，对于资源类型 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA 和 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA，设备**必须**对 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY 和 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 这些命令把 `status` 置为 VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE。[^tn-qualifier]

当资源 `type` 为 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA 或 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA、且所给 `id` 对应的对象已存在时，设备**必须**把 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令的 `status` 置为 VIRTIO_ADMIN_STATUS_EEXIST。[^tn-eexist]

对于 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA 对象，出现下列情况时，设备**必须**使 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令失败，并把 `status` 置为 VIRTIO_ADMIN_STATUS_EINVAL：

- `id` 大于或等于 `outb_sa_limit`。
- 所给的 SA 参数（例如模式、选项、加密和认证算法）在 VIRTIO_CRYPTO_IPSEC_SA_CAP 能力中不受支持。

对于 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA 对象，出现下列情况时，设备**必须**使 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令失败，并把 `status` 置为 VIRTIO_ADMIN_STATUS_EINVAL：

- `id` 大于或等于 `inb_sa_limit`。
- 所给的 SA 参数（例如模式、选项、加密和认证算法）在 VIRTIO_CRYPTO_IPSEC_SA_CAP 能力中不受支持。

设备**应当**维护一张表，以便后续根据所给的 `id` 查找相应的 SA，进行入方向/出方向数据处理。

对于此前用 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 销毁的资源对象，设备**必须**允许使用 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 重新创建，且无需经过设备复位。

如果具有相同 `spi` 的资源对象已经存在，设备**可以**使 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA 或 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA 命令的 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 失败，并把 `status` 置为 VIRTIO_ADMIN_STATUS_EINVAL。

设备复位时，设备**必须**销毁所有已创建的资源对象。

设备**必须**把 IPsec 操作的结果写入 `dst_data[]`。设备**必须**把 struct virtio_crypto_inhdr 中的 `status` 字段置为 enum VIRTIO_CRYPTO_STATUS 中的某个值：

- 操作成功时为 VIRTIO_CRYPTO_OK。
- 所请求的算法或操作不受支持时为 VIRTIO_CRYPTO_NOTSUPP。
- IPsec 解密时完整性检查失败时为 VIRTIO_CRYPTO_BADMSG。
- 会话 ID 无效时为 VIRTIO_CRYPTO_INVSESS。
- 发生上文未提及的失败时为 VIRTIO_CRYPTO_ERR。
- IPsec SA 达到 `struct virtio_crypto_ipsec_lifetime` 中配置的 SA 软上限时为 VIRTIO_CRYPTO_IPSEC_SA_SOFT_EXPIRY。

(drivernormative:device-types-crypto-device-device-operation-ipsec-service-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：IPsec 服务操作

驱动**必须**使用 VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY 查询能力，以发现设备提供哪些能力类型。

如果 VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP 和 VIRTIO_CRYPTO_IPSEC_SA_CAP 出现在 VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY 命令的结果中，驱动**必须**使用 VIRTION_ADMIN_CMD_DEVICE_CAP_GET 获取它们，以了解设备能够提供哪些能力。[^tn-cap-get]驱动**必须**使用 VIRTIO_ADMIN_CMD_DEVICE_CAP_SET 设置 VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP 和 VIRTIO_CRYPTO_IPSEC_SA_CAP，以便向设备表明自己使用哪些能力。[^tn-cap-set]

对于 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令，创建 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA 资源时，驱动**必须**把 `struct virtio_crypto_resource_obj_ipsec_sa` 中的所有参数都设置为相应的值。[^tn-sa-type]创建 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA 资源对象时，驱动**必须**设置除 `struct virtio_crypto_ipsec_tunnel_param` 之外的所有参数。

驱动**必须**把 struct virtio_crypto_op_header 中的 `session_id` 设为有效的 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_OUTBOUND_SA 或 VIRTIO_CRYPTO_RESOURCE_OBJ_IPSEC_INBOUND_SA `id`。驱动**必须**把 struct virtio_crypto_op_header 中的 `opcode` 字段置为 VIRTIO_CRYPTO_IPSEC_OUTBOUND 或 VIRTIO_CRYPTO_IPSEC_INBOUND 之一。

[^tn-opcode]: **译注**　原文在定义 `VIRTIO_CRYPTO_AKCIPHER_DESTROY_SESSION` 时写作 `VIRTIO_CRYPTO_OPCDE`，同一段代码开头定义的宏名为 `VIRTIO_CRYPTO_OPCODE`。

[^tn-rsa-names]: **译注**　原文的 `RSAPrivateKey` 中连续两次列出 `exponent1`。下方引用的类型名为 `OtherPrimeInfo`，定义时则写作 `OtherPrimeINfo`。

[^tn-ec-sequence]: **译注**　原文将下方 `ECPrivateKey` 定义中的 `SEQUENCE` 拼作 `SEQUNCE`。

[^tn-reserved]: **译注**　原文此处写作 `reversed`，控制头 `struct virtio_crypto_ctrl_header` 中的字段名为 `reserved`。

[^tn-stateless]: **译注**　原文此处写作 `virtio_crypto_akcipher_data_flf_statless`，下文定义的结构体名为 `virtio_crypto_akcipher_data_flf_stateless`。

[^tn-aad-len]: **译注**　原文此处写作 `para.add_len`。上文的算法链式请求结构中，表示附加认证数据长度的字段名为 `aad_len`。

[^tn-flf-names]: **译注**　原文在会话模式的说明和无状态模式的驱动要求中都漏写了 `_data`。代码中定义的结构体名分别为 `virtio_crypto_akcipher_data_flf` 和 `virtio_crypto_akcipher_data_flf_stateless`。

[^tn-dst-data]: **译注**　原文在 AKCIPHER 和 IPsec 的数据请求说明中均写作 `dst_result`，相应请求结构中存放结果的数组名均为 `dst_data`。

[^tn-crypto-prefix]: **译注**　下方代码的原文注释写作 `VIRTIO_CYRPTO_AKCIPHER*`，上文的宏名以 `VIRTIO_CRYPTO_AKCIPHER` 开头。

[^tn-akcipher-opcode]: **译注**　原文此处列出的是控制 virtqueue 中用于销毁会话的 `VIRTIO_CRYPTO_AKCIPHER_DESTROY_SESSION`。上文数据 virtqueue 的 AKCIPHER 操作列表在相同位置列出的是 `VIRTIO_CRYPTO_AKCIPHER_DECRYPT`。

[^tn-sa-type]: **译注**　原文写作 `struct virtio_crypto_resource_obj_ipsec_sa`，第 {numref}`{number} <par:device-types-crypto-device-device-operation-ipsec-service-operation-resource-objects-virtio-crypto-resource-obj-ipsec-outbound-sa>` 节中定义的结构体名为 `struct virtio_crypto_resource_obj_ipsec_sa_256b_key`。

[^tn-cap-query]: **译注**　原文写作 `VIRTIO_ADMIN_CMD_CAP_SUPPORT_QUERY`。第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>` 节中，返回 `supported_caps` 位图的命令为 `VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY`。

[^tn-qualifier]: **译注**　原文在此使用 `status` 字段。第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands>` 节将 `VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE` 列为 `status_qualifier` 的取值。

[^tn-eexist]: **译注**　第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects>` 节在相同情况下也使用了 `VIRTIO_ADMIN_STATUS_EEXIST`，但第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands>` 节中的 `status` 表未单独列出该状态及其数值。

[^tn-cap-get]: **译注**　原文写作 `VIRTION_ADMIN_CMD_DEVICE_CAP_GET`，第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>` 节中的命令名为 `VIRTIO_ADMIN_CMD_DEVICE_CAP_GET`。

[^tn-cap-set]: **译注**　原文写作 `VIRTIO_ADMIN_CMD_DEVICE_CAP_SET`。第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>` 节中，设置驱动能力的命令为 `VIRTIO_ADMIN_CMD_DRIVER_CAP_SET`。
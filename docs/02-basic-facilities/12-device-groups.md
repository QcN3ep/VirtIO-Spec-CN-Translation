(sec:basic-facilities-of-a-virtio-device-device-groups)=
# 设备组

有时，让一个设备控制一组其他设备（该组偶尔也可能包含该设备自身）会很有用。所属设备本身不是该组的成员（Self 组类型这一特殊情况除外）。此类情形下使用的术语如下：

设备组
: 或简称组，包含零个或多个设备。

所属设备
: 或简称所有者，即控制该组的设备。

成员设备
: 组内的设备。除 Self 组类型（`Self group type`）外，所属设备本身不是该组的成员。

成员标识符
: 每个成员的标识符在组内唯一。驱动使用该标识符，通过所属设备寻址相应成员。

组类型标识符
: 指明组中有哪类成员设备、如何解释成员标识符，以及所属设备可以施加何种控制。一个给定的所属设备可以控制多个不同类型的组，但对给定类型只能控制一个组，因此类型与所属设备共同标识一个组。[^fn1]

::::{note}
每个设备只有一个驱动，因此就本节而言，“驱动”通常含义明确，指的是所属设备的驱动。若存在歧义，则“所属驱动”指所属设备的驱动，“成员驱动”指成员设备的驱动。
::::

目前规定了以下组类型及其标识符：

Self 组类型（0x0）
: 此设备组包含所属设备自身，不包含其他设备。此组的组类型标识符为 0x0，成员标识符取值为 0x0。

SR-IOV 组类型（0x1）
: 此设备组以一个 PCI 单根 I/O 虚拟化（SR-IOV）物理功能（PF）设备作为所属设备，并将其所有 SR-IOV 虚拟功能（VF）作为成员（参见 {ref}`[PCIe] <intro:pcie>`）。

  PF 设备本身不是该组的成员。

  此组的组类型标识符为 0x1。

  此组的成员标识符取值可以从 0x1 到所属设备 SR-IOV 扩展能力中规定的 `NumVFs`，且等于成员设备的 SR-IOV VF 编号；仅当所属设备 SR-IOV 扩展能力内 SR-IOV 控制寄存器中的 `VF Enable` 位已置位时，该组才存在（参见 {ref}`[PCIe] <intro:pcie>`）。

  此组类型的所属设备和成员设备都使用 Virtio PCI 传输方式（参见 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus>`）。

(sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands)=
## 组管理命令

驱动向组的所属设备发送组管理命令，以控制该组的成员设备。例如，在成员设备的驱动初始化该设备之前，就可以通过此机制配置该设备。[^fn2]

所有组管理命令都具有以下形式：

```c
struct virtio_admin_cmd {
        /* Device-readable part */
        le16 opcode;
        /*
         * 0       - Self
         * 1       - SR-IOV
         * 2-65535 - reserved
         */
        le16 group_type;
        /* unused, reserved for future extensions */
        u8 reserved1[12];
        le64 group_member_id;
        le64 command_specific_data[];

        /* Device-writable part */
        le16 status;
        le16 status_qualifier;
        /* unused, reserved for future extensions */
        u8 reserved2[4];
        u8 command_specific_result[];
};
```

对于所有命令，驱动设置 `opcode`、`group_type`，以及必要时的 `group_member_id` 和 `command_specific_data`；所属设备设置 `status`，以及必要时的 `status_qualifier` 和 `command_specific_result`。

通常，未使用的设备可读字段由驱动置零，设备忽略这些字段；未使用的设备可写字段由设备置零，驱动忽略这些字段。

`opcode` 指定命令。`opcode` 的有效值见下表：

::::{list-table}
:header-rows: 1

* - opcode
  - 名称
  - 命令描述
* - 0x0000
  - VIRTIO_ADMIN_CMD_LIST_QUERY
  - 向驱动提供此组类型所支持的命令列表
* - 0x0001
  - VIRTIO_ADMIN_CMD_LIST_USE
  - 向设备提供此组类型所使用的命令列表
* - 0x0002
  - {ref}`VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-common-cfg-write>`
  - 写入传统通用配置结构
* - 0x0003
  - {ref}`VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-common-cfg-read>`
  - 读取传统通用配置结构
* - 0x0004
  - {ref}`VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-dev-cfg-write>`
  - 写入传统设备配置结构
* - 0x0005
  - {ref}`VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-dev-cfg-read>`
  - 读取传统设备配置结构
* - 0x0006
  - {ref}`VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-notify-info>`
  - 查询通知区域信息
* - 0x0007
  - {ref}`VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-cap-id-list-query>`
  - 查询所支持的设备能力位图
* - 0x0008
  - {ref}`VIRTIO_ADMIN_CMD_DEVICE_CAP_GET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-device-cap-get>`
  - 获取设备能力
* - 0x0009
  - {ref}`VIRTIO_ADMIN_CMD_DRIVER_CAP_SET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-driver-cap-set>`
  - 设置驱动能力
* - 0x000a
  - {ref}`VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-create>`
  - 创建设备资源对象
* - 0x000c[^tn-resource-opcodes]
  - {ref}`VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-modify>`
  - 修改设备资源对象
* - 0x000b[^tn-resource-opcodes]
  - {ref}`VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-query>`
  - 查询设备资源对象
* - 0x000d
  - {ref}`VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-destroy>`
  - 销毁设备资源对象
* - 0x000e
  - {ref}`VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-metadata-get>`
  - 获取设备部件的元数据
* - 0x000f
  - {ref}`VIRTIO_ADMIN_CMD_DEV_PARTS_GET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-get>`
  - 获取设备部件
* - 0x0010
  - {ref}`VIRTIO_ADMIN_CMD_DEV_PARTS_SET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-set>`
  - 设置设备部件
* - 0x0011
  - {ref}`VIRTIO_ADMIN_CMD_DEV_MODE_SET <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-mode-set>`
  - 停止或恢复设备
* - 0x0013 - 0x7FFF[^tn-opcode-gap]
  - \-
  - 使用 `struct virtio_admin_cmd` 的命令
* - 0x8000 - 0xFFFF
  - \-
  - 保留供未来命令使用（可能使用不同的结构）
::::

`group_type` 指定组类型标识符。`group_member_id` 指定组内的成员标识符。组类型标识符与成员标识符的定义参见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups>` 节。

`status` 在抽象层面描述命令结果以及可能的失败原因，适合转发给应用程序。`status_qualifier` 则在 virtio 特有的底层描述失败情况，适合用于调试。下表描述了可能的 `status` 值；为简化常见实现，这些值有意与常见的 {ref}`Linux 错误名称与编号 <intro:errno>` 保持一致：

::::{list-table}
:header-rows: 1

* - 状态（十进制）
  - 名称
  - 描述
* - 00
  - VIRTIO_ADMIN_STATUS_OK
  - 成功完成
* - 06
  - VIRTIO_ADMIN_STATUS_ENXIO
  - 无此能力或资源
* - 11
  - VIRTIO_ADMIN_STATUS_EAGAIN
  - 请重试
* - 12
  - VIRTIO_ADMIN_STATUS_ENOMEM
  - 资源不足
* - 16
  - VIRTIO_ADMIN_STATUS_EBUSY
  - 设备忙
* - 22
  - VIRTIO_ADMIN_STATUS_EINVAL
  - 无效命令
* - 28
  - VIRTIO_ADMIN_STATUS_ENOSPC
  - 设备上的资源已耗尽
* - 其他
  - \-
  - 组管理命令错误
::::

若 `status` 为 VIRTIO_ADMIN_STATUS_OK，则 `status_qualifier` 为保留字段，由设备置零。

下表描述了可能的 `status_qualifier` 值：

::::{list-table}
:header-rows: 1

* - 状态
  - 名称
  - 描述
* - 0x00
  - VIRTIO_ADMIN_STATUS_Q_OK
  - 与 VIRTIO_ADMIN_STATUS_OK 一起使用
* - 0x01
  - VIRTIO_ADMIN_STATUS_Q_INVALID_COMMAND
  - 命令错误：无附加信息
* - 0x02
  - VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE
  - 不支持或无效的 `opcode`
* - 0x03
  - VIRTIO_ADMIN_STATUS_Q_INVALID_FIELD
  - `command_specific_data` 中存在不支持或无效的字段
* - 0x04
  - VIRTIO_ADMIN_STATUS_Q_INVALID_GROUP
  - 不支持或无效的 `group_type`
* - 0x05
  - VIRTIO_ADMIN_STATUS_Q_INVALID_MEMBER
  - 不支持或无效的 `group_member_id`
* - 0x06
  - VIRTIO_ADMIN_STATUS_Q_NORESOURCE
  - 内部资源不足：可以重试
* - 0x07
  - VIRTIO_ADMIN_STATUS_Q_TRYAGAIN
  - 命令阻塞时间过长：应重试
* - 0x08-0xFFFF
  - \-
  - 保留供将来使用
::::

每个命令使用不同的 `command_specific_data` 和 `command_specific_result` 结构，二者的长度取决于这些结构，其说明或单独给出，或隐含在结构描述之中。

在向设备发送任何组管理命令之前，驱动需要告知设备它将要使用哪些命令。最初（复位之后），假定只使用两个命令：VIRTIO_ADMIN_CMD_LIST_QUERY 和 VIRTIO_ADMIN_CMD_LIST_USE。

在向设备发送针对特定组任一成员的其他任何命令之前，驱动通过 VIRTIO_ADMIN_CMD_LIST_QUERY 查询所支持的命令，并通过 VIRTIO_ADMIN_CMD_LIST_USE 发送其能够使用的命令。

VIRTIO_ADMIN_CMD_LIST_QUERY 和 VIRTIO_ADMIN_CMD_LIST_USE 这两个命令都使用以下结构来描述命令操作码。[^tn-cmd-list-comment]

```c
struct virtio_admin_cmd_list {
       /* Indicates which of the below fields were returned
       le64 device_admin_cmd_opcodes[];
};
```

此结构是一个由小端序 64 位值组成的数组，若支持某个特定命令操作码，则对应位已置位。因此，`device_admin_cmd_opcodes[0]` 是数组中第一个 64 位值，对应操作码 0 到 63；`device_admin_cmd_opcodes[1]` 是第二个 64 位值，对应操作码 64 到 127，依此类推。例如，大小为 2 的数组中 `device_admin_cmd_opcodes[0]` 为 0x3、`device_admin_cmd_opcodes[1]` 为 0x1，表示仅支持操作码 0、1 和 64。

数组的长度取决于所支持的操作码，足以容纳每个受支持的操作码所对应的位。将支持的最大操作码加一，除以 64 并向上取整，即可得出数组所需的 64 位元素个数。换算成字节后，对于 VIRTIO_ADMIN_CMD_LIST_QUERY 和 VIRTIO_ADMIN_CMD_LIST_USE，`command_specific_result` 与 `command_specific_data` 的长度分别为 `DIV_ROUND_UP(max_cmd, 64) * 8`，其中 DIV_ROUND_UP 为向上取整的整数除法，`max_cmd` 为最大的可用命令操作码。[^tn-bitmap-size]

数组也可以更大，额外包含任意数量的全零条目。

相应地，在 VIRTIO_ADMIN_CMD_LIST_QUERY 返回的 `device_admin_cmd_opcodes[0]` 中，对应操作码 0（VIRTIO_ADMIN_CMD_LIST_QUERY）和 1（VIRTIO_ADMIN_CMD_LIST_USE）的位 0 和位 1 始终已置位。

对于命令 VIRTIO_ADMIN_CMD_LIST_QUERY，`opcode` 设置为 0x0。`group_member_id` 未使用，由驱动置零。[^tn-group-member]此命令没有命令特定数据。命令成功时，设备在 `command_specific_result` 中以 `struct virtio_admin_cmd_list` 格式返回结果，描述 `group_type` 所指定组类型支持的组管理命令列表。

对于命令 VIRTIO_ADMIN_CMD_LIST_USE，`opcode` 设置为 0x1。`group_member_id` 未使用，由驱动置零。[^tn-group-member] `command_specific_data` 采用 `struct virtio_admin_cmd_list` 格式，描述驱动将对 `group_type` 所指定组类型使用的组管理命令列表。

此命令没有命令特定结果。

驱动通过 VIRTIO_ADMIN_CMD_LIST_QUERY 命令查询对该组有效的命令列表，并在发送针对组内任一成员的任何命令之前完成该查询。

随后，驱动向设备发送 VIRTIO_ADMIN_CMD_LIST_USE 命令，启用其中部分操作码；该命令携带 VIRTIO_ADMIN_CMD_LIST_QUERY 所返回列表的一个子集，即驱动既理解又会使用的那些命令。

如果设备支持驱动所使用的命令列表，则以状态 VIRTIO_ADMIN_STATUS_OK 完成该命令。如果设备不支持该命令列表（例如，驱动无法使用某些必需的命令），则以状态 VIRTIO_ADMIN_STATUS_INVALID_FIELD 完成该命令。[^tn-invalid-field]

注：假定驱动在不熟悉某个命令操作码的用法时，不会在 device_admin_cmd_opcodes 中设置对应的位，因为设备的命令操作码之间可能存在依赖关系。

假定组内所有成员都支持并使用相同的命令列表。不过，对于支持多种组类型的所属设备，不同组类型所支持的命令列表可能不同。

(sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface)=
### 传统接口

在某些系统中，有必要让传统驱动与不直接支持传统接口的设备配合使用。在这类场景中，组的所属设备可以为成员设备提供传统接口功能。所属设备的驱动随后可以代表成员设备的传统驱动，访问该成员设备的传统接口。

例如，对于 SR-IOV 组类型，成员设备（VF）无法像传统 PCI 驱动所期望的那样在 BAR0 的 I/O BAR 中呈现传统接口。如果传统驱动运行在虚拟机内，运行该虚拟机的虚拟机监控器可以呈现一个在 BAR0 中带有 I/O BAR 的虚拟设备。虚拟机监控器拦截传统驱动对该 I/O BAR 的访问，并使用组管理命令将其转发给组的所属设备（PF）。

以下命令支持此类传统接口功能：

1. VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE

2. VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ

3. VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE

4. VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ

这些命令目前仅针对 SR-IOV 组类型定义，其效果通常等同于通过 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-layout-legacy-interfaces-a-note-on-pci-device-layout>` 节所列传统接口访问成员设备，只是无条件假定采用小端序格式。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-common-cfg-write)=
#### VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE

此命令的效果与通过传统接口写入 virtio 通用配置结构相同。`command_specific_data` 采用 `struct virtio_admin_cmd_legacy_common_cfg_wr_data` 格式，描述要执行的访问。

```c
struct virtio_admin_cmd_legacy_common_cfg_wr_data {
        u8 offset; /* Starting byte offset within the common configuration structure to write */
        u8 reserved[7];
        u8 data[];
};
```

对于命令 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE，`opcode` 设置为 0x2。`group_member_id` 指明要访问的成员设备。`offset` 指写入操作在 virtio 通用配置结构内的偏移，不包括设备特定配置。要写入的数据长度就是 `data` 的长度。

`offset` 的值与 `data` 的长度不受长度或对齐方面的限制，唯一的要求是由此产生的访问指向单个字段，并且完全位于 virtio 通用配置结构之内（不包括设备特定配置）。

此命令没有命令特定结果。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-common-cfg-read)=
#### VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ

此命令的效果与通过传统接口读取 virtio 通用配置结构相同。`command_specific_data` 采用 `struct virtio_admin_cmd_legacy_common_cfg_rd_data` 格式，描述要执行的访问。

```c
struct virtio_admin_cmd_legacy_common_cfg_rd_data {
        u8 offset; /* Starting byte offset within the common configuration structure to read */
};
```

对于命令 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ，`opcode` 设置为 0x3。`group_member_id` 指明要访问的成员设备。`offset` 指读取操作在 virtio 通用配置结构内的偏移，不包括设备特定配置。

```c
struct virtio_admin_cmd_legacy_common_cfg_rd_result {
        u8 data[];
};
```

`offset` 的值与 `data` 的长度不受长度或对齐方面的限制，唯一的要求是由此产生的访问指向单个字段，并且完全位于 virtio 通用配置结构之内（不包括设备特定配置）。

命令成功完成时，`command_specific_result` 采用设备返回的 `struct virtio_admin_cmd_legacy_common_cfg_rd_result` 格式。读取的数据长度就是 `data` 的长度。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-dev-cfg-write)=
#### VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE

此命令的效果与通过传统接口写入 virtio 设备特定配置相同。`command_specific_data` 采用 `struct virtio_admin_cmd_legacy_dev_reg_wr_data` 格式，描述要执行的访问。

```c
struct virtio_admin_cmd_legacy_dev_reg_wr_data {
        u8 offset; /* Starting byte offset within the device-specific configuration to write */
        u8 reserved[7];
        u8 data[];
};
```

对于命令 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE，`opcode` 设置为 0x4。`group_member_id` 指明要访问的成员设备。`offset` 指写入操作在 virtio 设备特定配置内的偏移。要写入的数据长度就是 `data` 的长度。

`offset` 的值与 `data` 的长度不受长度或对齐方面的限制，唯一的要求是由此产生的访问指向单个字段，并且完全位于设备特定配置之内。

此命令没有命令特定结果。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-dev-cfg-read)=
#### VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ

此命令的效果与通过传统接口读取 virtio 设备特定配置相同。`command_specific_data` 采用 `struct virtio_admin_cmd_legacy_common_cfg_rd_data` 格式，描述要执行的访问。

```c
struct virtio_admin_cmd_legacy_dev_cfg_rd_data {
        u8 offset; /* Starting byte offset within the device-specific configuration to read */
};
```

对于命令 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ，`opcode` 设置为 0x5。`group_member_id` 指明要访问的成员设备。`offset` 指读取操作在 virtio 设备特定配置内的偏移。

```c
struct virtio_admin_cmd_legacy_dev_reg_rd_result {
        u8 data[];
};
```

`offset` 的值与 `data` 的长度不受长度或对齐方面的限制，唯一的要求是由此产生的访问指向单个字段，并且完全位于设备特定配置之内。

命令成功完成时，`command_specific_result` 采用设备返回的 `struct virtio_admin_cmd_legacy_dev_reg_rd_result` 格式。

读取的数据长度就是 `data` 的长度。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface-virtio-admin-cmd-legacy-notify-info)=
#### VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO

所属设备的驱动可以通过执行 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE（`offset` 与 `Queue Notify` 匹配，`data` 包含要通知的 16 位 virtqueue 索引），向使用传统接口操作的成员设备发送驱动通知。

然而，由于 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE 也用于慢速路径配置，所属设备可以提供一种单独的专用机制，用于向成员设备发送此类驱动通知。对于 SR-IOV 组类型，可选命令 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 通过向驱动返回一个或多个可用于发送此类驱动通知的地址来满足这一需求。返回的通知地址可以位于设备内存（PCI BAR 或 VF BAR）中。

采用这种替代方式时，驱动将要通知的 16 位 virtqueue 索引按小端序写入 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 命令返回的通知地址，即可发送驱动通知。

通过通知地址发送的任何驱动通知，其效果与使用 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE 命令（`offset` 与 `Queue Notify` 匹配）发送的通知相同。

此命令仅针对 SR-IOV 组类型定义。

对于命令 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO，`opcode` 设置为 0x6。`group_member_id` 指明要访问的成员设备。此命令不使用 `command_specific_data`。

若设备支持 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 命令，组的所属设备就在 SR-IOV 扩展能力中将 VF BAR0 硬连线为零。

```c
struct virtio_pci_legacy_notify_info {
        u8 flags;  /* 0 = end of list, 1 = owner device, 2 = member device */
        u8 bar;    /* BAR of the member or the owner device */
        u8 padding[6];
        le64 offset; /* Offset within bar. */
};

struct virtio_admin_cmd_legacy_notify_info_result {
        struct virtio_pci_legacy_notify_info entries[4];
};
```

`flags` 值为 0x1 表示通知地址属于所属设备，值 0x2 表示通知地址属于成员设备，值 0x0 表示 `entries` 中从该条目开始的所有条目均为无效条目。`flags` 的所有其他值均为保留值。

`bar` 值 0x1 到 0x5 分别指定 BAR1 到 BAR5：`flags` 为 0x1 时，该 BAR 由设备 PCI 头部中的基地址寄存器指定；`flags` 为 0x2 时，该 BAR 由设备 SR-IOV 扩展能力中的 VF BARn 寄存器指定。

`offset` 表示相对于 `bar` 所指示 BAR 的通知地址偏移。该值按 2 字节对齐。

命令成功完成时，`command_specific_result` 采用 `struct virtio_admin_cmd_legacy_notify_info_result` 格式。设备最多可以提供 4 个条目，每个条目带有不同的通知地址。[^tn-notify-count]此时，驱动可以使用其中任意一个条目。条目的顺序是给驱动的偏好提示：预期驱动优先使用数组中排在前面的条目，而非靠后的条目，并忽略任何无效条目、列表结束条目（如果存在）以及列表结束之后的任何条目。

(devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：传统接口

对于 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE、VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ、VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE 和 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ 命令，设备**必须**要么全部支持，要么全部不支持。

对于 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE、VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ、VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE 和 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ 命令，设备**必须**按小端序分别解码（写命令）和编码（读命令）`data` 的值。

对于 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE 和 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ 命令，若 `offset` 的值与 `data` 的长度未指向单个字段，或未完全位于 virtio 通用配置（不包括设备特定配置）之内，设备**必须**使该命令失败。

对于 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE 和 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ 命令，若 `offset` 的值与 `data` 的长度未指向单个字段，或未完全位于 virtio 设备特定配置之内，设备**必须**使该命令失败。

命令 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE **必须**与通过传统接口写入 virtio 通用配置结构具有相同的效果。

命令 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ **必须**与通过传统接口读取 virtio 通用配置结构具有相同的效果。

命令 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE **必须**与通过传统接口写入 virtio 设备特定配置具有相同的效果。

命令 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ **必须**与通过传统接口读取 virtio 设备特定配置具有相同的效果。

对于 SR-IOV 组类型，若所属设备支持 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ、VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE、VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ、VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE 和 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 命令：

- 所属设备与成员设备**应当**遵循 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery>` 节中记载的非过渡设备的 PCI Revision ID 与 Subsystem Device ID 规则。

- 所属设备**应当**遵循 {numref}`{number} <sec:virtio-transport-options-virtio-over-pci-bus-pci-device-discovery>` 节中记载的非过渡设备的 PCI Device ID 规则。

- 设备在 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 命令结果所提供的任一通知地址上收到的任何驱动通知，其效果**必须**与设备通过 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE 命令在与 `Queue Notify` 匹配的偏移 `offset` 处收到的通知相同。

如果设备支持 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 命令：

- 设备还**必须**支持全部 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE、VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ、VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE 和 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ 命令。

- 在 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 的命令结果中，最后一个 `struct virtio_pci_legacy_notify_info` 条目的 `flags` **必须**为零。[^tn-notify-count]

- 在 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 的命令结果中，有效条目的 `bar` **必须**指向未硬连线为零的 BAR。

- 在 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 的命令结果中，有效条目的 `offset` **必须**按 2 字节对齐。

- 设备**可以**支持 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO，其条目属于所属设备、成员设备或两者。

- 对于 SR-IOV 组类型，组的所属设备**必须**在 SR-IOV 扩展能力中将 VF BAR0 硬连线为零。

(drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-legacy-interface)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：传统接口

对于 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE、VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ、VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE 和 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ 命令，驱动**必须**按小端序分别编码（写命令）和解码（读命令）`data` 的值。

对于 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_WRITE 和 VIRTIO_ADMIN_CMD_LEGACY_COMMON_CFG_READ 命令，驱动**应当**设置 `offset` 的值和 `data` 的长度，使其指向 virtio 通用配置结构内（不包括设备特定配置）的单个字段。

对于 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_WRITE 和 VIRTIO_ADMIN_CMD_LEGACY_DEV_CFG_READ 命令，驱动**应当**设置 `offset` 的值和 `data` 的长度，使其指向设备特定配置内的单个字段。

如果支持 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 命令，驱动**应当**使用通知地址向设备发送所有驱动通知。

如果在 VIRTIO_ADMIN_CMD_LEGACY_NOTIFY_INFO 返回的 `struct virtio_admin_cmd_legacy_notify_info_result` 中，某个 `struct virtio_pci_legacy_notify_info` 条目的 `flags` 值为 0x0，驱动**必须**忽略该条目及其后的所有 `entries`。此外，对于所有其他条目，驱动**必须**验证：

- `flags` 为 0x1 或 0x2

- `bar` 对应所属设备或成员设备的有效 BAR（取决于 `flags`）

- `offset` 按 2 字节对齐，并且对应于 `bar`（取决于 `flags`）所指定 BAR 内的地址

任何不满足这些约束的条目，驱动都**必须**忽略。

(sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities)=
### 设备与驱动能力

设备与驱动能力分成若干结构化分组，每个分组对应特定的设备功能及其关联的资源对象。设备通过管理命令（使用“Self 组类型”）公布其支持的功能和资源对象限额。每个能力都有一个唯一的 ID。驱动同样通过管理命令（也使用“Self 组类型”）报告其打算使用的功能和资源对象限额。在执行任何与能力相关的操作之前，驱动先将这些能力告知设备。只要设备层面没有与该能力关联的未完成操作，驱动可以在任何时候设置该能力。

设备以位图形式向驱动呈现所支持的能力 ID。驱动使用管理命令来获知所支持能力的位图。

一个能力由一个或多个字段组成，每个字段可以是限额数值、位图或条目数组。数组字段的结构取决于具体的数组和能力类型。对于每个位图字段，驱动设置自己需要的位，且只能从设备在位图中给出的位里选。对于每个限额数值字段，驱动将其设为期望值，该值小于或等于设备所呈现的值。类似地，对于数组字段，驱动设置所需的能力条目，但只能从设备已呈现的能力条目中选择。

能力所需的任何新字段，预计都会追加到结构末尾，以保证设备与驱动之间向前和向后兼容。此外，为了不让单个能力无限膨胀，新功能预计通过新增能力来实现，而不是扩展现有能力。

能力按其 ID 分为两个范围，如下所列：

::::{list-table} 能力 ID
:name: table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-capability-ids
:header-rows: 1

* - ID
  - 描述
* - 0x0000-0x07ff
  - 适用于所有设备类型的通用能力
* - 0x0800-0x0fff
  - 设备类型特定能力
* - 0x1000 - 0xFFFF
  - 保留供将来使用
::::

通用能力如下所列：

::::{list-table} 通用能力 ID
:name: table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-common-capability-ids
:header-rows: 1

* - ID
  - 名称
  - 描述
* - 0x0000
  - {ref}`VIRTIO_DEV_PARTS_CAP <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-virtio-dev-parts-cap>`
  - 设备部件能力
* - 0x0001-0x07ff
  - \-
  - 适用于所有设备类型的通用能力
::::

设备类型特定能力在各设备类型的设备与驱动能力（`Device and driver capabilities`）部分分别描述。

设备与驱动能力命令目前针对 Self 组类型定义：

1. VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY

2. VIRTIO_ADMIN_CMD_DEVICE_CAP_GET

3. VIRTIO_ADMIN_CMD_DRIVER_CAP_SET

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-cap-id-list-query)=
#### VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY

此命令查询 {numref}`table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-capability-ids` 中所列的能力 ID 位图。

对于命令 VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY，`opcode` 设置为 0x7。`group_member_id` 置零。

此命令没有命令特定数据。

```c
struct virtio_admin_cmd_query_cap_id_result {
        le64 supported_caps[];
};
```

命令成功完成时，`command_specific_result` 采用 `struct virtio_admin_cmd_query_cap_id_result` 格式。

`supported_caps` 是一个由小端序 64 位值组成的数组，若支持某个特定能力，则对应位已置位。因此，`supported_caps[0]` 是数组中第一个 64 位值，对应能力 ID 0 到 63；`supported_caps[1]` 是第二个 64 位值，对应能力 ID 64 到 127，依此类推。例如，大小为 2 的数组中 `supported_caps[0]` 为 0x3、`supported_caps[1]` 为 0x1，表示仅支持能力 ID 0、1 和 64。

数组的长度取决于所支持的能力，足以容纳每个受支持的能力 ID 所对应的位。将支持的最大能力 ID 加一，除以 64 并向上取整，即可得出数组所需的 64 位元素个数。换算成字节后，对于 VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY，`command_specific_result` 的长度为 `DIV_ROUND_UP(max_cap_id, 64) * 8`，其中 DIV_ROUND_UP 为向上取整的整数除法，`max_cap_id` 为最大的可用能力 ID。[^tn-bitmap-size]

数组也可以更大，额外包含任意数量的全零条目。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-device-cap-get)=
#### VIRTIO_ADMIN_CMD_DEVICE_CAP_GET

此命令获取 ID 为 `id` 的设备能力。

对于命令 VIRTIO_ADMIN_CMD_DEVICE_CAP_GET，`opcode` 设置为 0x8。`group_member_id` 置零。

`command_specific_data` 采用 `struct virtio_admin_cmd_cap_get_data` 格式。

```c
struct virtio_admin_cmd_cap_get_data {
        le16 id;
        u8 reserved[6];
};
```

`id` 指 {numref}`table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-capability-ids` 中所列的能力 ID。`reserved` 保留供将来使用，置零。

```c
struct virtio_admin_cmd_cap_get_result {
        u8 cap_specific_data[];
};
```

命令成功完成时，`command_specific_result` 采用设备返回的 `struct virtio_admin_cmd_cap_get_result` 格式。每个能力使用不同的能力特定 `cap_specific_data`，其内容分别描述。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-virtio-admin-cmd-driver-cap-set)=
#### VIRTIO_ADMIN_CMD_DRIVER_CAP_SET

此命令设置驱动能力，向设备指明驱动使用哪些能力。驱动可以将资源对象限额能力设为小于或等于设备能力所公布的值。如果能力是一组标志，驱动只设置设备能力中已置位的标志位；驱动不设置任何设备未置位的标志位。

对于命令 VIRTIO_ADMIN_CMD_DRIVER_CAP_SET，`opcode` 设置为 0x9。`group_member_id` 置零。`command_specific_data` 采用 `struct virtio_admin_cmd_cap_set_data` 格式。

```c
struct virtio_admin_cmd_cap_set_data {
        le16 id;
        u8 reserved[6];
        u8 cap_specific_data[];
};
```

`id` 指 {numref}`table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities-capability-ids` 中所列的能力 ID。`reserved` 保留供将来使用，置零。

没有命令特定结果。命令成功完成时，驱动能力更新为 `cap_specific_data` 中提供的值。

(devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备与驱动能力

如果设备支持能力，则**必须**支持 VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY、VIRTIO_ADMIN_CMD_DRIVER_CAP_SET 和 VIRTIO_ADMIN_CMD_DEVICE_CAP_GET 命令。

对于 VIRTIO_ADMIN_CMD_DRIVER_CAP_SET 命令：

- 设备**必须**支持将资源对象限额驱动能力设置为等于或小于设备能力中所报告的值，

- 设备**必须**支持将能力标志位设置为设备能力中所报告标志位的全部或一部分；

除非在 VIRTIO_ADMIN_CMD_DEVICE_CAP_GET 命令中明确声明某些能力字段不可写，否则上述要求适用。

如果能力资源对象限额大于设备能力所报告的值，或者设置了设备能力中未置位的能力标志位，设备**可以**以 `status` 为 VIRTIO_ADMIN_STATUS_EINVAL 完成 VIRTIO_ADMIN_CMD_DRIVER_CAP_SET 命令。

如果命令不是针对 Self 组类型，设备**必须**以 `status` 为 VIRTIO_ADMIN_STATUS_EINVAL 完成 VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY、VIRTIO_ADMIN_CMD_DRIVER_CAP_GET 和 VIRTIO_ADMIN_CMD_DRIVER_CAP_SET 命令。

如果命令不是针对 Self 组类型，设备**应当**以 `status` 为 VIRTIO_ADMIN_STATUS_EINVAL 完成 VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY、VIRTIO_ADMIN_CMD_DRIVER_CAP_GET、VIRTIO_ADMIN_CMD_DRIVER_CAP_SET 命令。[^tn-cap-commands]

如果命令请求禁用某个能力，而设备仍拥有与待禁用能力相关的有效资源对象，设备**应当**以 `status` 为 VIRTIO_ADMIN_STATUS_EBUSY 完成 VIRTIO_ADMIN_CMD_DRIVER_CAP_SET 命令。

如果能力 ID 未在 VIRTIO_ADMIN_CMD_CAP_ID_LIST_QUERY 命令中报告，设备**应当**以 `status` 为 VIRTIO_ADMIN_STATUS_ENXIO 完成 VIRTIO_ADMIN_CMD_DEVICE_CAP_GET 和 VIRTIO_ADMIN_CMD_DRIVER_CAP_SET 命令。

设备复位时**必须**复位所有驱动能力。

除非另有明确说明，如果驱动尚未设置此类能力，设备**应当**将驱动资源限额视为零。

(drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备与驱动能力

在使用任何依赖于某能力的资源对象之前，驱动**必须**先发送 VIRTIO_ADMIN_CMD_DRIVER_CAP_SET 命令。

在 VIRTIO_ADMIN_CMD_DRIVER_CAP_SET 命令中，驱动**不得**设置：

- 大于设备在 VIRTIO_ADMIN_CMD_DEVICE_CAP_GET 命令中所报告值的资源对象限额值，

- 设备未在 VIRTIO_ADMIN_CMD_DEVICE_CAP_GET 命令中报告的标志位，

- 设备未在 VIRTIO_ADMIN_CMD_DEVICE_CAP_GET 命令中报告的数组条目。

若相关资源对象已创建但尚未销毁，驱动**不得**使用 VIRTIO_ADMIN_CMD_DRIVER_CAP_SET 命令禁用任何驱动能力。

(sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects)=
### 设备资源对象

提供某些功能会消耗有限的设备资源，例如内存、处理单元、缓冲内存或端到端信用额。设备可以支持多种类型的资源对象，每种资源对象控制不同的设备功能。为管理这些资源，virtio 提供了设备资源对象（`Device resource objects`），驱动可以使用 Self 组类型的管理命令来创建、修改和销毁它们。创建和销毁资源对象分别消耗和释放设备资源。设备资源对象查询命令返回设备所维护的资源对象。

对每种资源类型，设备在设备能力中报告可创建的资源对象数量，见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>`。驱动在驱动能力中报告期望的资源对象数量（相同或更少），见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-and-driver-capabilities>`。对每种资源对象类型，资源对象上限由设备与驱动能力（`Device and driver capabilities`）中的 `limit` 字段定义。

```c
le32 limit; /* maximum resource id = limit - 1 */
```

每个资源对象都有唯一的资源对象 ID，由驱动分配，取值范围是 0 到 `limit - 1`，其中 `limit` 是驱动为该类型资源对象设置的最大数量。资源 ID 在每种资源对象类型内唯一。驱动创建设备资源对象时分配资源 ID。资源对象一旦创建成功，后续的修改、查询和销毁命令都使用该 ID。两个资源对象不会共用同一个 ID。资源对象销毁后，同类型的另一个资源对象可以复用其 ID。

资源对象 ID 的最大有效值为 `limit - 1`。例如，设备为某类资源对象报告 `limit = 10` 的能力，而驱动设置 `limit = 8`，则对所有资源对象命令，设备和驱动的有效资源对象 ID 范围都是 0 到 7。此例中，驱动只能创建 8 个该类型的资源对象。

一种类型的资源对象可能依赖于另一种类型的资源对象。这种资源对象之间的依赖关系，通过在管理命令中引用唯一的资源 ID 建立。例如，驱动先创建一个由 ID A 标识的某类型资源对象，再创建另一个由 ID B 标识的不同类型资源对象，后者依赖于资源对象 A。这种依赖关系决定了这些资源对象的生命周期：创建了依赖方资源对象的驱动，必须严格按照与创建相反的顺序销毁这些资源对象。此例中，驱动先销毁资源对象 B，再销毁资源对象 A。

有些资源对象类型是通用的，可跨多种设备类型共用；另一些则专属于某一种设备类型。

::::{list-table}
:header-rows: 1

* - 资源对象类型
  - 描述
* - 0x000-0x1ff
  - 所有设备通用的资源对象类型
* - 0x200-0x4ff
  - 特定于设备类型的资源对象
* - 0x500-0xffff
  - 保留供将来使用
::::

定义了以下通用资源对象，其细节另行描述。

::::{list-table}
:header-rows: 1

* - 资源对象类型
  - 名称
  - 描述
* - 0x000
  - VIRTIO_RESOURCE_OBJ_DEV_PARTS
  - 设备部件对象，见 {numref}`{number} <par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-virtio-resource-obj-dev-parts>`
* - 0x001-0x1ff
  - \-
  - 保留的通用资源对象范围
::::

设备复位时，每种类型的资源数量都从零开始；驱动可以创建资源，直到达到公布的 `limit`。驱动可以一次或多次销毁并重新创建资源。设备复位时，设备会销毁驱动创建的所有资源对象。

以下管理命令用于控制设备资源对象，支持 Self 组类型；个别资源对象也可以为 SR-IOV 组类型创建。此类 SR-IOV 组类型专用的资源对象在定义该对象的小节中列出。

1. VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE

2. VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY

3. VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY

4. VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY

每个资源对象管理命令都使用公共头部 `struct virtio_admin_cmd_resource_obj_cmd_hdr`。

```c
struct virtio_admin_cmd_resource_obj_cmd_hdr {
        le16 type;
        u8 reserved[2];
        le32 id; /* Indicates unique resource object id per resource object type */
};
```

`type` 指设备资源对象类型。`id` 唯一标识指定 `type` 的资源对象。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-create)=
#### VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE

此命令创建指定 `type` 的资源对象，其资源 ID 为 `id`。`id` 的有效范围由设备在相应的设备能力中规定。驱动为指定 `type` 的资源分配唯一的 `id`。

命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 的 `opcode` 设置为 0xa。Self 组类型下，`group_member_id` 置零；SR-IOV 组类型下，则设置为要访问的成员设备。`command_specific_data` 的格式为 `struct virtio_admin_cmd_resource_obj_create_data`。`resource_obj_specific_data` 指资源对象特定的数据。每种资源使用不同的 `resource_obj_specific_data`，另行描述。

`flags` 保留用于将来扩展可选的资源对象属性，置零。每种资源对象对 `flags` 使用不同的值，另行描述。

```c
struct virtio_admin_cmd_resource_obj_create_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        le64 flags;
        u8 resource_obj_specific_data[];
};
```

命令成功完成后，设备即创建该资源对象，并可立即开始使用。此命令没有命令特定的结果。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-modify)=
#### VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY

此命令修改现有设备资源对象的属性。命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY 的 `opcode` 设置为 0xb。[^tn-resource-opcodes] `command_specific_data` 的格式为 `struct virtio_admin_cmd_resource_modify_data`。Self 组类型下，`group_member_id` 置零；SR-IOV 组类型下，则设置为要访问的成员设备。`id` 标识要修改的 `type` 类型资源对象。此命令按 `resource_obj_specific_data` 中提供的值修改该对象的属性。

```c
struct virtio_admin_cmd_resource_modify_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        le64 flags;
        u8 resource_obj_specific_data[];
};
```

此命令没有命令特定的结果。命令成功完成后，资源对象的属性即设为 `resource_obj_specific_data` 中提供的值。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-query)=
#### VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY

此命令查询现有资源对象的属性。命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY 的 `opcode` 设置为 0xc。[^tn-resource-opcodes] Self 组类型下，`group_member_id` 置零；SR-IOV 组类型下，则设置为要访问的成员设备。`command_specific_data` 的格式为 `struct virtio_admin_cmd_resource_obj_query_data`。`id` 标识要查询的现有 `type` 类型资源对象。

```c
struct virtio_admin_cmd_resource_obj_query_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        le64 flags;
};
```

```c
struct virtio_admin_cmd_resource_obj_query_result {
        u8 resource_obj_specific_result[];
};
```

`command_specific_result` 的格式为 `virtio_admin_cmd_resource_obj_query_result`。

命令成功完成后，设备会把指定资源对象的属性设置到 `resource_obj_specific_data` 中。[^tn-resource-result]

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-destroy)=
#### VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY

此命令销毁先前创建的设备资源对象。命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 的 `opcode` 设置为 0xd。`command_specific_data` 的格式为 `struct virtio_admin_cmd_resource_obj_cmd_hdr`。Self 组类型下，`group_member_id` 置零；SR-IOV 组类型下，则设置为要访问的成员设备。`id` 标识 `type` 类型的现有资源对象。

此命令销毁 `id` 标识的指定 `type` 资源对象，该对象先前由 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 命令创建。

此命令没有命令特定的结果。命令成功完成后，设备即销毁该资源对象。

(devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备资源对象

如果指定 `type` 下已存在使用所提供资源 `id` 的资源对象，设备**应当**完成命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE，并将 `status` 设置为 VIRTIO_ADMIN_STATUS_EEXIST。[^tn-eexist]

如果指定的资源对象不存在，设备**应当**完成命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY、VIRTIO_ADMIN_CMD_RESOURCE_QUERY[^tn-resource-query] 和 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY，并将 `status` 设置为 VIRTIO_ADMIN_STATUS_ENXIO。

如果设备未能创建资源对象，则**应当**将命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 的 `status` 设置为 VIRTIO_ADMIN_STATUS_ENOSPC。

如果有其他资源对象依赖于正在修改或销毁的资源对象，设备**应当**完成命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY 或 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY，并将 `status` 设置为 VIRTIO_ADMIN_STATUS_EBUSY。

设备**必须**允许用命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 重新创建先前由 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY 销毁的资源对象，无需设备复位。

只要资源对象尚未创建，设备**应当**允许用命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 以任意资源 ID 创建资源对象。

即使设备内的资源尚未达到 `max_limit`，设备也**可以**使命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 失败，原因**可以**是设备已触及某个内部上限。

若某项能力表示资源对象的数量，设备**应当**允许创建与驱动能力所表示的数量一样多的资源对象。

若命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY 失败，设备**不得**对该资源对象产生任何副作用。

设备**必须**完成命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY，其中 `resource_obj_specific_data` 须与最近一次 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 或 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY 命令的 `resource_obj_specific_data` 一致。[^tn-resource-result]

设备复位时**必须**销毁所有已创建的资源对象。

(drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备资源对象

在销毁先前创建的资源对象之前，驱动**不得**使用命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 以相同 ID 创建同类型的第二个资源对象。

驱动用命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 创建的指定 `type` 资源对象数量，**不得**超过驱动能力中设置的上限。

驱动**不应当**修改、查询或销毁先前已销毁的资源对象。

驱动**不应当**销毁其他资源对象所依赖的资源对象；**应当**销毁所有不依赖其他对象的资源对象。[^tn-resource-dependencies]

如果资源对象已使用命令 VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE 创建且尚未销毁，驱动**不得**设置与这些资源对象相关的能力。

在使用与某能力相关的任何资源之前，驱动**必须**发送命令 VIRTIO_ADMIN_CMD_DRIVER_CAP_SET。

(sec:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts)=
### 设备部件

在某些系统中，需要捕获设备的全部或部分状态，再让同一设备或另一设备恢复到所捕获的状态。组的所属设备可以支持管理命令，为成员设备执行这些获取（get）和设置（set）操作。

例如，虚拟机监控器（hypervisor）可以使用管理命令捕获设备的部分状态，并将结果保存为虚拟机快照的一部分。之后，虚拟机监控器可以取回该快照，并使用管理命令恢复设备的部分状态，使虚拟机继续运行。

又如，虚拟机监控器可以用这些命令实现虚拟机迁移：一个（源端）虚拟机监控器获取设备的部件，把结果发送给另一个（目的端）虚拟机监控器，由后者设置（恢复）另一台设备的部件，让虚拟机在目的端继续运行。

设备由许多设备部件组成，驱动可以获取和设置这些部件。这些管理命令既可以一次性获取和设置所有设备部件，也可以先获取设备部件元数据（指明存在哪些设备部件），再获取和设置特定的设备部件。要获取或设置设备部件或其元数据，驱动首先要创建一个设备部件资源对象，指明该对象用于获取还是设置操作，但不能同时用于两者。设备和驱动使用能力 VIRTIO_DEV_PARTS_CAP 指明设备部件资源对象的上限。

可以停止设备，以防止设备部件发生变化。设备停止后，不再发起任何传输请求，例如不再发送任何配置通知或 virtqueue 通知，也不访问任何 virtqueue 或驱动的缓冲内存。驱动可以保持活动，继续向设备发送通知，这可能更新某些设备部件，但设备本身不会发起任何传输请求。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-virtio-dev-parts-cap)=
#### VIRTIO_DEV_PARTS_CAP

能力 VIRTIO_DEV_PARTS_CAP 指明设备部件资源对象的上限。`cap_specific_data` 的格式为 `struct virtio_dev_parts_cap`。

```c
struct virtio_dev_parts_cap {
        u8 get_parts_resource_objects_limit;
        u8 set_parts_resource_objects_limit;
};
```

`get_parts_resource_objects_limit` 指明用于获取设备部件的设备部件资源对象数量上限。`set_parts_resource_objects_limit` 指明用于恢复设备部件的设备部件资源对象数量上限。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-virtio-resource-obj-dev-parts)=
#### VIRTIO_RESOURCE_OBJ_DEV_PARTS

设备部件资源对象用于获取或设置设备部件。在对设备部件执行任何获取或设置操作之前，驱动使用管理命令 {ref}`par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-resource-objects-virtio-admin-cmd-resource-obj-create` 创建设备部件资源对象 VIRTIO_RESOURCE_OBJ_DEV_PARTS。驱动在创建设备部件资源对象时指明预期用途（获取或设置）。设备部件资源对象的 `resource_obj_specific_data` 和 `resource_obj_specific_result` 格式相同，均为 `struct virtio_resource_obj_dev_parts`。

```c
struct virtio_resource_obj_dev_parts {
        u8 type;
#define VIRTIO_RESOURCE_OBJ_DEV_PARTS_TYPE_GET 0
#define VIRTIO_RESOURCE_OBJ_DEV_PARTS_TYPE_SET 1
        u8 reserved[7];
};
```

若 `type` 设置为 VIRTIO_RESOURCE_OBJ_DEV_PARTS_TYPE_GET，驱动可以使用该对象捕获设备部件及其元数据；若设置为 VIRTIO_RESOURCE_OBJ_DEV_PARTS_TYPE_SET，则可以使用该对象恢复设备部件。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands)=
#### 设备部件处理命令

以下资源对象处理命令由所属驱动使用。这些命令仅用于设备部件资源对象，且须在驱动创建 VIRTIO_RESOURCE_OBJ_DEV_PARTS 对象之后使用。这些命令目前仅为 SR-IOV 组类型定义：

1. VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET

2. VIRTIO_ADMIN_CMD_DEV_PARTS_GET

3. VIRTIO_ADMIN_CMD_DEV_PARTS_SET

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-metadata-get)=
##### VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET

此命令获取设备部件的元数据，包括设备部件的最大尺寸、数量以及设备部件头部列表。

命令 VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET 的 `opcode` 设置为 0xe。`command_specific_data` 的格式为 `struct virtio_admin_cmd_dev_parts_metadata_data`。`group_member_id` 指明要访问的成员设备。`hdr` 中的资源对象 `type` 设置为 VIRTIO_RESOURCE_OBJ_DEV_PARTS，`id` 设置为设备部件资源对象的 ID。

```c
struct virtio_admin_cmd_dev_parts_metadata_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        u8 type;
        u8 reserved[7];
};

#define VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_SIZE 0
#define VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_COUNT 1
#define VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_LIST  2

struct virtio_admin_cmd_dev_parts_metadata_result {
        union {
                struct {
                        le32 size;
                        le32 reserved;
                } parts_size;
                struct {
                        le32 count;
                        le32 reserved;
                } hdr_list_count;
                struct {
                        le32 count;
                        le32 reserved;
                        struct virtio_dev_part_hdr hdrs[];
                } hdr_list;
        };
};
```

命令成功完成时，`command_specific_result` 的格式为 `struct virtio_admin_cmd_dev_parts_metadata_result`。

若 `type` 设置为 VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_SIZE，设备以 `parts_size` 响应。`parts_size.size` 指明所有设备部件的最大尺寸（以字节为单位）。

若 `type` 设置为 VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_COUNT，设备以 `hdr_list_count.count` 响应。`hdr_list_count.count` 指明：在后续的 VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET 命令中将 `type` 设置为 VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_LIST 时，设备能够提供的 `struct virtio_dev_part_hdr` 元数据条目数量。

若 `type` 设置为 VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_LIST，设备以 `hdr_list` 响应。`hdr_list` 指明设备部件元数据。

`reserved` 为保留字段，置零。

若 `command_specific_result` 的大小不足以容纳响应，命令返回 `status` VIRTIO_ADMIN_STATUS_ENOMEM。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-get)=
##### VIRTIO_ADMIN_CMD_DEV_PARTS_GET

此命令捕获设备部件。命令 VIRTIO_ADMIN_CMD_DEV_PARTS_GET 的 `opcode` 设置为 0xf。`command_specific_data` 的格式为 `struct virtio_admin_cmd_dev_parts_get_data`。`group_member_id` 指明要访问的成员设备。`hdr` 中的资源对象 `type` 设置为 VIRTIO_RESOURCE_OBJ_DEV_PARTS，`id` 设置为设备部件资源对象的 ID。

```c
struct virtio_admin_cmd_dev_parts_get_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        u8 type;
        u8 reserved[7];
        struct virtio_dev_part_hdr hdr_list[];
};

#define VIRTIO_ADMIN_CMD_DEV_PARTS_GET_TYPE_SELECTED 0
#define VIRTIO_ADMIN_CMD_DEV_PARTS_GET_TYPE_ALL 1

struct virtio_admin_cmd_dev_parts_get_result {
        struct virtio_dev_part parts[];
};
```

若驱动只想捕获特定的设备部件，则将 `type` 设置为 VIRTIO_ADMIN_CMD_DEV_PARTS_GET_TYPE_SELECTED，并在 `hdr_list` 中列出这些部件。

若要获取所有设备部件，则将 `type` 设置为 VIRTIO_ADMIN_CMD_DEV_PARTS_GET_TYPE_ALL，且 `hdr_list` 为空。

`reserved` 为保留字段，置零。

命令成功完成时，`command_specific_result` 的格式为 `struct virtio_admin_cmd_dev_parts_get_result`，其中包含所选的设备部件或全部设备部件。

如果请求的设备部件不存在，设备会跳过它，不报任何错误。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-parts-set)=
##### VIRTIO_ADMIN_CMD_DEV_PARTS_SET

此命令设置一个或多个设备部件。命令 VIRTIO_ADMIN_CMD_DEV_PARTS_SET 的 `opcode` 设置为 0x10。`group_member_id` 指明要访问的成员设备。`hdr` 中的资源对象 `type` 设置为 VIRTIO_RESOURCE_OBJ_DEV_PARTS，`id` 设置为设备部件资源对象的 ID。

```c
struct virtio_admin_cmd_dev_parts_set_data {
        struct virtio_admin_cmd_resource_obj_cmd_hdr hdr;
        struct virtio_dev_part parts[];
};
```

`command_specific_data` 的格式为 `struct virtio_admin_cmd_dev_parts_set_data`。

此命令没有命令特定的结果。

驱动在设置任何设备部件之前，先停止设备。

命令成功完成后，设备已按 `virtio_admin_cmd_dev_parts_set_data` 中提供的值更新设备部件。

用 VIRTIO_ADMIN_CMD_DEV_MODE_SET 命令恢复设备时，此命令设置的设备部件才会生效。

若命令失败（`status` 不是 VIRTIO_ADMIN_STATUS_OK），设备不会产生任何副作用。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-handling-commands-virtio-admin-cmd-dev-mode-set)=
##### VIRTIO_ADMIN_CMD_DEV_MODE_SET

此命令可阻止设备发起任何传输请求，或恢复设备运行。命令 VIRTIO_ADMIN_CMD_DEV_MODE_SET 的 `opcode` 设置为 0x11。`group_member_id` 指明要访问的成员设备。

`command_specific_data` 的格式为 `struct virtio_admin_cmd_dev_mode_set_data`。

```c
struct virtio_admin_cmd_dev_mode_set_data {
        u8 flags;
};

#define VIRTIO_ADMIN_CMD_DEV_MODE_F_STOPPED 0
```

此命令没有命令特定的结果。

若命令成功完成且 `flags` 字段设置为 VIRTIO_ADMIN_CMD_DEV_MODE_F_STOPPED（位 0），设备即停止。设备停止时，不再发起任何传输通信，包括：

1. 停止配置变更通知

2. 停止所有 virtqueue 通知

3. 停止访问所有 virtqueue 和驱动缓冲内存

设备停止后，除非驱动发起传输请求，否则设备部件保持不变。

设备停止时，会将与所有已观察到的缓冲区相关的描述符写回，以免设备恢复后处理乱序。

若命令成功完成且 `flags` 字段设置为零，设备恢复运行。若命令失败，设备不会产生任何副作用。

(par:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-order)=
#### 设备部件顺序

设备部件通常分别用获取命令和设置命令捕获和恢复；捕获或恢复多个部件时，按下表所列的特定顺序进行：

有些设备部件在恢复时不需要写入设备，此类设备部件标记为 `O`。使用 `struct virtio_dev_part` 交换这样的可选设备部件时，通过在 `flags` 中设置 VIRTIO_DEV_PART_F_OPTIONAL（位 0）将其标记为可选。

::::{list-table} 设备部件顺序
:name: table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-order-device-parts-order
:header-rows: 1

* - 部件名称
  - 可选
  - 必需的前置部件
* - VIRTIO_DEV_PART_DEV_FEATURES
  - O
  - 无
* - VIRTIO_DEV_PART_DRV_FEATURES
  - \-
  - 无[^tn-part-order]
* - VIRTIO_DEV_PART_PCI_COMMON_CFG
  - \-
  - VIRTIO_DEV_PART_DEV_FEATURES, VIRTIO_DEV_PART_DRV_FEATURES
* - VIRTIO_DEV_PART_DEVICE_STATUS
  - \-
  - VIRTIO_DEV_PART_DEV_FEATURES, VIRTIO_DEV_PART_DRV_FEATURES, VIRTIO_DEV_PART_PCI_COMMON_CFG
* - VIRTIO_DEV_PART_VQ_CFG
  - \-
  - VIRTIO_DEV_PART_DEV_FEATURES, VIRTIO_DEV_PART_DRV_FEATURES, VIRTIO_DEV_PART_PCI_COMMON_CFG, VIRTIO_DEV_PART_DEVICE_STATUS
* - VIRTIO_DEV_PART_VQ_NOTIFY_CFG
  - \-
  - VIRTIO_DEV_PART_DEV_FEATURES, VIRTIO_DEV_PART_DRV_FEATURES, VIRTIO_DEV_PART_PCI_COMMON_CFG, VIRTIO_DEV_PART_DEVICE_STATUS, VIRTIO_DEV_PART_VQ_CFG
::::

(devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：设备部件

设备**必须**要么全部支持、要么全部不支持 VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET、VIRTIO_ADMIN_CMD_DEV_PARTS_GET、VIRTIO_ADMIN_CMD_DEV_PARTS_SET、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_CREATE、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_DESTROY、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY、VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY 和 VIRTIO_ADMIN_CMD_DEV_MODE_SET 命令，其中资源命令都用于资源对象 VIRTIO_RESOURCE_OBJ_DEV_PARTS。

设备**必须**支持使用命令 VIRTIO_ADMIN_CMD_DEV_PARTS_GET 多次获取设备部件。

若命令 VIRTIO_ADMIN_CMD_DEV_PARTS_GET 中包含多个设备部件，设备**必须**按照表 {ref}`table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-order-device-parts-order` 中所列的相同顺序响应设备部件。

如果设备未停止，设备**应当**以错误状态响应命令 VIRTIO_ADMIN_CMD_DEV_PARTS_SET。

设备**必须**支持命令 VIRTIO_ADMIN_CMD_DEV_PARTS_SET，允许对相同或不同的设备部件多次设置。

如果 VIRTIO_ADMIN_CMD_DEV_PARTS_SET 中提供的设备部件长度与设备中的设备部件长度不一致，设备**必须**以错误状态响应命令 VIRTIO_ADMIN_CMD_DEV_PARTS_SET。

设备**不得**在命令 VIRTIO_ADMIN_CMD_DEV_PARTS_SET 中设置设备部件 VIRTIO_DEV_PART_DEV_FEATURES；相反，它必须验证 VIRTIO_DEV_PART_DEV_FEATURES 中提供的设备特性与设备自身的特性一致。

设备可以忽略对设置了 VIRTIO_DEV_PART_F_OPTIONAL 位的设备部件的设置。

对于 SR-IOV 组类型，使用命令 VIRTIO_ADMIN_CMD_DEV_MODE_SET 停止设备时：

- 设备**不得**发起任何 PCI 事务；

- 设备**必须**在完成命令 VIRTIO_ADMIN_CMD_DEV_MODE_SET 之前完成所有未完成的 PCI 事务；

- 设备**必须**将与所有已观察到的缓冲区相关的描述符写入驱动内存；

- 设备**必须**接受驱动通知，且设备**可以**更新任何设备部件；

- 设备**必须**对 PCI 读请求返回有效值；

- 无论设备处于何种模式，设备在 PCI 架构定义的接口上的行为都**必须**相同；

- 设备**不得**产生任何 PCI PME。

设备停止时：

- 设备**不得**访问任何 virtqueue 内存或 virtqueue 所引用的任何内存。

- 设备**不得**产生任何配置变更通知或任何 virtqueue 通知。

对于 SR-IOV 组类型：

- 如果设备在 FLR 进行期间收到命令 VIRTIO_ADMIN_CMD_DEV_MODE_SET、VIRTIO_ADMIN_CMD_DEV_PARTS_SET 中的任何一个，设备**必须**在成员设备完成 FLR 之后响应这些命令。

- 如果成员设备在设备复位进行期间收到命令 VIRTIO_ADMIN_CMD_DEV_MODE_SET 和 VIRTIO_ADMIN_CMD_DEV_PARTS_SET 中的任何一个，成员设备**必须**在设备复位完成之后响应这些命令。

- 如果成员设备在电源管理状态转换进行期间收到命令 VIRTIO_ADMIN_CMD_DEV_MODE_SET 和 VIRTIO_ADMIN_CMD_DEV_PARTS_SET 中的任何一个，成员设备**必须**在设备的电源管理状态转换完成之后响应这些命令。

若命令 VIRTIO_ADMIN_CMD_DEV_MODE_SET 中的 `flags` 设置为 VIRTIO_ADMIN_CMD_DEV_MODE_FLAGS_STOPPED，且设备此前已经停止，设备**必须**成功完成该命令。[^tn-stopped-flag]

若命令 VIRTIO_ADMIN_CMD_DEV_MODE_SET 中 `flags` 的 VIRTIO_ADMIN_CMD_DEV_MODE_FLAGS_STOPPED 位清零，且设备此前未停止，设备**必须**成功完成该命令。[^tn-stopped-flag]

对于 SR-IOV 组类型，成员设备复位或经历 PCI FLR 时，设备**必须**将所有设备部件恢复为默认值。

如果某个设备部件在设备中无效，设备**可以**不返回命令 VIRTIO_ADMIN_CMD_DEV_PARTS_GET 的 `hdr_list` 中所选的该设备部件。

对于命令 VIRTIO_ADMIN_CMD_DEV_PARTS_GET 和 VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET，设备响应以下内容时：

- VIRTIO_DEV_PART_DRV_FEATURES 或 VIRTIO_DEV_PART_PCI_COMMON_CFG，其前面**必须**有 VIRTIO_DEV_PART_DEV_FEATURES。[^tn-part-order]

- VIRTIO_DEV_PART_PCI_COMMON_CFG，其前面**必须**有 VIRTIO_DEV_PART_DEV_FEATURES。

- VIRTIO_DEV_PART_PCI_COMMON_CFG，其前面**必须**有 VIRTIO_DEV_PART_DEV_FEATURES 和 VIRTIO_DEV_PART_DRV_FEATURES。

- VIRTIO_DEV_PART_DEV_CFG，其前面**必须**有 VIRTIO_DEV_PART_DEV_FEATURES。[^tn-cfg-parts]

- VIRTIO_DEV_PART_DRV_CFG，其前面须有 VIRTIO_DEV_PART_DEV_FEATURES、VIRTIO_DEV_PART_DRV_FEATURES 和 VIRTIO_DEV_PART_DEV_CFG。

- VIRTIO_DEV_PART_DEVICE_STAtUS[^tn-status-spelling]，其前面为 VIRTIO_DEV_PART_DEV_FEATURES、VIRTIO_DEV_PART_DRV_FEATURES 和 VIRTIO_DEV_PART_DEV_CFG。

设备收到包含部件 VIRTIO_DEV_PART_DEV_FEATURES、VIRTIO_DEV_PART_PCI_COMMON_CFG 和 VIRTIO_DEV_PART_DEV_CFG[^tn-cfg-parts] 的 VIRTIO_ADMIN_CMD_DEV_PARTS_SET 命令时，**应当**只验证所提供的配置是否正确，而**不应当**应用它，对指定为只读和不可变的字段尤其如此。这样，设备既能执行必要的验证检查，又能保持某些配置的不可变性。

(drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：设备部件

在使用命令 VIRTIO_ADMIN_CMD_DEV_PARTS_SET 设置部件之前，驱动**必须**在命令 VIRTIO_ADMIN_CMD_DEV_MODE_SET 中将模式设置为 VIRTIO_ADMIN_CMD_DEV_MODE_F_STOPPED。

若命令 VIRTIO_ADMIN_CMD_DEV_PARTS_SET 中包含多个设备部件，驱动**必须**按照表 {ref}`table:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands-device-parts-device-parts-order-device-parts-order` 中所列的相同顺序设置设备部件。

对于 SR-IOV 组类型，设备停止时，驱动**不应当**访问第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-configuration-space>` 节中描述的设备配置空间。

驱动**应当**分配足够的响应缓冲区，以接收命令 VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_GET 中的所有设备部件元数据。

驱动**应当**分配足够的响应缓冲区，以接收命令 VIRTIO_ADMIN_CMD_DEV_PARTS_GET 中的所有设备部件。

(devicenormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：组管理命令

设备**必须**验证 `opcode`、`group_type` 和 `group_member_id`；如果其中任何一个的值无效或不受支持，则将 `status` 设置为 VIRTIO_ADMIN_STATUS_EINVAL，并相应设置 `status_qualifier`：

- 如果 `group_type` 无效，`status_qualifier` **必须**设置为 VIRTIO_ADMIN_STATUS_Q_INVALID_GROUP；

- 否则，如果 `opcode` 无效，`status_qualifier` **必须**设置为 VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE；

- 否则，如果特定命令使用了 `group_member_id` 且其无效，`status_qualifier` **必须**设置为 VIRTIO_ADMIN_STATUS_Q_INVALID_MEMBER。

如果命令成功完成，设备**必须**将 `status` 设置为 VIRTIO_ADMIN_STATUS_OK。

如果命令失败，设备**必须**将 `status` 设置为不同于 VIRTIO_ADMIN_STATUS_OK 的值。

如果 `status` 设置为 VIRTIO_ADMIN_STATUS_EINVAL，设备状态**不得**改变，即该命令**不得**对设备产生任何副作用，特别是设备**不得**因该命令而进入错误状态。

如果命令失败，设备状态一般**不应当**改变，并尽量保持原状。

设备**可以**对驱动使用的操作码施加额外的限制和依赖关系；如果驱动使用的命令列表违反了设备内部的依赖关系，设备**可以**使命令 VIRTIO_ADMIN_CMD_LIST_USE 失败，并将 `status` 设置为 VIRTIO_ADMIN_STATUS_EINVAL、`status_qualifier` 设置为 VIRTIO_ADMIN_STATUS_Q_INVALID_FIELD。

如果设备支持多种组类型，各组类型的命令**必须**相互独立运作；特别是，设备**可以**对不同组类型的 VIRTIO_ADMIN_CMD_LIST_QUERY 返回不同的结果。

复位后，若设备支持某个组类型，则在收到该组类型的 VIRTIO_ADMIN_CMD_LIST_USE 之前，设备**必须**假定驱动使用的合法命令列表只包含 VIRTIO_ADMIN_CMD_LIST_QUERY 和 VIRTIO_ADMIN_CMD_LIST_USE 这两个命令。

成功完成 VIRTIO_ADMIN_CMD_LIST_USE 之后，设备**必须**将驱动使用的合法命令列表设置为 `command_specific_data` 中提供的列表。

设备**必须**按驱动使用的列表验证命令，并**必须**使不在列表中的任何命令失败，将 `status` 设置为 VIRTIO_ADMIN_STATUS_EINVAL，并将 `status_qualifier` 设置为 VIRTIO_ADMIN_STATUS_Q_INVALID_OPCODE。

设备报告的受支持命令列表**不得**缩小（但**可以**扩大）：在通过 VIRTIO_ADMIN_CMD_LIST_QUERY 报告某个命令受支持之后，设备**不得**再报告该命令不受支持。此外，若一组给定的命令已由一次成功的 VIRTIO_ADMIN_CMD_LIST_USE 投入使用，则在设备或系统复位之后，设备**应当**成功完成后续以相同命令列表对 VIRTIO_ADMIN_CMD_LIST_USE 的任何调用；如果该 VIRTIO_ADMIN_CMD_LIST_USE 命令在设备或系统复位后失败，设备**不得**仅因所使用的命令列表而使其失败。否则将妨碍从挂起状态恢复以及错误恢复。如果系统配置能以某种方式保证驱动不会缓存 VIRTIO_ADMIN_CMD_LIST_USE 的先前值（例如在固件升级或降级时），则**可以**有例外。

在处理 SR-IOV 组类型的命令时，如果设备不具备 SR-IOV 扩展能力，或者 `VF Enable` 已清零，则设备**必须**使所有命令失败，将 `status` 设置为 VIRTIO_ADMIN_STATUS_EINVAL，并将 `status_qualifier` 设置为 VIRTIO_ADMIN_STATUS_Q_INVALID_GROUP；否则，如果 `group_member_id` 不在 1 到 `NumVFs` 的范围内（含两端），设备**必须**使所有命令失败，将 `status` 设置为 VIRTIO_ADMIN_STATUS_EINVAL，并将 `status_qualifier` 设置为 VIRTIO_ADMIN_STATUS_Q_INVALID_MEMBER[^tn-group-member]；`NumVFs`、`VF Migration Capable` 和 `VF Enable` 指 {ref}`[PCIe] <intro:pcie>` 中规定的 SR-IOV 扩展能力寄存器。

(drivernormative:basic-facilities-of-a-virtio-device-device-groups-group-administration-commands)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：组管理命令

驱动**可以**使用匹配的 `group_type` 发出 VIRTIO_ADMIN_CMD_LIST_QUERY，以发现设备是否支持特定的组类型。

驱动**必须**发出 VIRTIO_ADMIN_CMD_LIST_USE 并等待其以状态 VIRTIO_ADMIN_STATUS_OK 完成，然后才能发出任何命令（最初的 VIRTIO_ADMIN_CMD_LIST_QUERY 和 VIRTIO_ADMIN_CMD_LIST_USE 除外）。

驱动**可以**发出任意次数的 VIRTIO_ADMIN_CMD_LIST_USE，但如果有任何其他命令已提交给设备且设备尚未完成处理，则**不得**发出 VIRTIO_ADMIN_CMD_LIST_USE 命令。

如果驱动不熟悉某个命令操作码的用法，**不应当**在 device_admin_cmd_opcodes 中设置相应的位，因为命令操作码之间可能存在依赖关系。

对于 VIRTIO_ADMIN_CMD_LIST_QUERY 先前未报告为同一组类型支持的命令，驱动**不得**通过 VIRTIO_ADMIN_CMD_LIST_USE 请求使用。

在发送带有正确命令操作码列表和组类型的 VIRTIO_ADMIN_CMD_LIST_USE 之前，驱动**不得**使用给定组类型的任何命令。

驱动**可以**发出 VIRTIO_ADMIN_CMD_LIST_USE 并清除 `command_specific_data` 中相应的位，以停用 VIRTIO_ADMIN_CMD_LIST_QUERY 和 VIRTIO_ADMIN_CMD_LIST_USE。

如果命令错误的 `status` 是保留值，驱动**必须**按 `status` 设置为 VIRTIO_ADMIN_STATUS_EINVAL 的情况处理（错误报告/诊断消息可以不同）。

如果命令错误的 `status_qualifier` 是保留值，驱动**必须**按 `status_qualifier` 设置为 VIRTIO_ADMIN_STATUS_Q_INVALID_COMMAND 的情况处理（错误报告/诊断消息可以不同）。

发送 SR-IOV 组类型的命令时，驱动为 `group_member_id` 指定 1 到 `NumVFs` 范围内（含两端）的值[^tn-group-member]，同时**必须**确保只要有任何此类命令尚未完成，`VF Migration Capable` 保持清零、`VF Enable` 保持置位；`NumVFs`、`VF Migration Capable` 和 `VF Enable` 指 {ref}`[PCIe] <intro:pcie>` 中规定的 SR-IOV 扩展能力寄存器。

[^fn1]: 尽管某些组类型仅支持特定的传输方式，但组类型标识符是全局的，并非特定于某种传输方式，预计不会涌现大量新的组类型。

[^fn2]: 术语“administration”（管理）应作宽泛理解，以涵盖任何形式的控制。详见具体命令。

[^tn-resource-opcodes]: **译注**　原文的操作码表将 `VIRTIO_ADMIN_CMD_RESOURCE_OBJ_MODIFY` 和 `VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY` 的操作码分别列为 `0x000c` 和 `0x000b`。两条命令的正文却分别写作 `0xb` 和 `0xc`，正好与表中的取值对调。

[^tn-opcode-gap]: **译注**　原文的操作码表从 `0x0011` 跳到 `0x0013`，未列出 `0x0012`。

[^tn-cmd-list-comment]: **译注**　原文中 `struct virtio_admin_cmd_list` 的注释缺少结束符 `*/`，导致后面的 `device_admin_cmd_opcodes` 声明和右花括号也被视为注释。

[^tn-bitmap-size]: **译注**　原文在操作码位图和能力 ID 位图的说明中都要求先将最大编号加一，但两处公式都省略了这一步。以文中的编号 0、1 和 64 为例，编号 64 对应的位在第二个 64 位元素中，数组至少需要 16 字节。将最大编号 64 代入原文公式，只得到 8 字节。

[^tn-group-member]: **译注**　原文规定 `VIRTIO_ADMIN_CMD_LIST_QUERY` 和 `VIRTIO_ADMIN_CMD_LIST_USE` 不使用 `group_member_id`，由驱动置零。本节末尾的 SR-IOV 组要求将该字段的取值限定在 1 到 `NumVFs` 之间，并要求设备拒绝超出范围的命令，未说明这两条组级命令是否例外。

[^tn-invalid-field]: **译注**　原文的 `status` 表中未列出 `VIRTIO_ADMIN_STATUS_INVALID_FIELD`。本节末尾的设备要求规定，若命令列表违反设备内部的依赖关系，设备可将 `status` 设为 `VIRTIO_ADMIN_STATUS_EINVAL`，将 `status_qualifier` 设为 `VIRTIO_ADMIN_STATUS_Q_INVALID_FIELD`。

[^tn-notify-count]: **译注**　原文称设备最多可提供 4 个不同的通知地址。结果数组共 4 项，设备要求规定最后一项的 `flags` 必须为 0，而从 `flags` 为 0 的条目起所有条目均无效。按此计算，最多只有 3 个有效地址。

[^tn-cap-commands]: **译注**　原文先后用 MUST 和 SHOULD 表述同一要求，强度不同。两处均写作 `VIRTIO_ADMIN_CMD_DRIVER_CAP_GET`，本节列出的获取能力命令为 `VIRTIO_ADMIN_CMD_DEVICE_CAP_GET`。

[^tn-resource-result]: **译注**　原文在查询命令的结果结构中将字段命名为 `resource_obj_specific_result`，在命令说明和设备要求中却用 `resource_obj_specific_data` 指称查询返回的数据。

[^tn-eexist]: **译注**　原文在此使用 `VIRTIO_ADMIN_STATUS_EEXIST`。前面的 `status` 表有“其他”一项，但未单独列出该状态及其数值。

[^tn-resource-query]: **译注**　原文此处写作 `VIRTIO_ADMIN_CMD_RESOURCE_QUERY`，操作码表和命令定义中均写作 `VIRTIO_ADMIN_CMD_RESOURCE_OBJ_QUERY`。

[^tn-resource-dependencies]: **译注**　原文两项要求中的依赖方向不同。在上文的例子中，B 依赖 A。若 A 本身不依赖任何对象，则按前半句不应当销毁 A，按后半句却应当销毁 A。上文给出的销毁顺序是先 B 后 A。

[^tn-part-order]: **译注**　原文的“设备部件顺序”表将 `VIRTIO_DEV_PART_DRV_FEATURES` 的前置部件列为“无”，后面的设备要求却规定返回此部件之前必须先返回 `VIRTIO_DEV_PART_DEV_FEATURES`。

[^tn-stopped-flag]: **译注**　原文在这两条设备要求中写作 `VIRTIO_ADMIN_CMD_DEV_MODE_FLAGS_STOPPED`，宏定义和驱动要求中则写作 `VIRTIO_ADMIN_CMD_DEV_MODE_F_STOPPED`。

[^tn-cfg-parts]: **译注**　原文在这里提到的 `VIRTIO_DEV_PART_DEV_CFG` 和 `VIRTIO_DEV_PART_DRV_CFG` 均未列入“设备部件顺序”表或表 {numref}`{number} <table:basic-facilities-of-a-virtio-device-device-parts-common-device-parts>` 的通用设备部件列表。设备状态的前置部件在此处包括 `VIRTIO_DEV_PART_DEV_CFG`，顺序表中相应位置则为 `VIRTIO_DEV_PART_PCI_COMMON_CFG`。

[^tn-status-spelling]: **译注**　原文此处将 `VIRTIO_DEV_PART_DEVICE_STATUS` 中的 `STATUS` 拼作 `STAtUS`。

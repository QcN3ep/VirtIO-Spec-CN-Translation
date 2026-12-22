(sec:virtio-transport-options-virtio-over-mmio)=
# 基于 MMIO 的 Virtio

不支持 PCI 的虚拟环境（在嵌入式设备模型中很常见）可以使用简单的内存映射设备（“virtio-mmio”）来代替 PCI 设备。

内存映射 virtio 设备的行为以 PCI 设备规范为基础。因此，包括设备初始化、队列配置和缓冲区传输在内的大多数操作几乎完全相同。两者之间的差异在以下各节中说明。

(sec:virtio-transport-options-virtio-over-mmio-mmio-device-discovery)=
## MMIO 设备发现

与 PCI 不同，MMIO 不提供通用的设备发现机制。对于每个设备，客户机操作系统都需要知道其寄存器的位置以及所使用的中断。对于使用扁平设备树的系统，建议采用以下示例所示的绑定：

```dts
// 示例：virtio_block 设备占用从 0x1e000 开始的 512 字节，中断号为 42。
virtio_block@1e000 {
        compatible = "virtio,mmio";
        reg = <0x1e000 0x200>;
        interrupts = <42>;
}
```

(sec:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout)=
## MMIO 设备寄存器布局

MMIO virtio 设备提供一组内存映射控制寄存器，其后是设备特定的配置空间，如 {numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout` 所述。

所有寄存器值均采用小端序。

(tab:virtio-trasport-options-virtio-over-mmio-mmio-device-register-layout)=
::::{list-table} MMIO 设备寄存器布局
:name: tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout
:header-rows: 1
:class: virtio-mmio-registers

* - 名称
  - 相对基址的偏移量
  - 方向
  - 功能/说明
* - `MagicValue`
  - `0x000`
  - R
  - **魔数**

    0x74726976（“virt”字符串的小端序等价形式）。
* - `Version`
  - `0x004`
  - R
  - **设备版本号**

    0x2。

    ::::{note}
    传统设备（参见 {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-mmio-legacy-interface>`）使用 0x1。
    ::::
* - `DeviceID`
  - `0x008`
  - R
  - **Virtio 子系统设备 ID**

    可能的取值见第 {numref}`{number} <sec:device-types>` 章。值零（0x0）用于在系统内存映射中预留占位设备。占位设备位于预先约定的固定地址，按用户需求分配功能。
* - `VendorID`
  - `0x00c`
  - R
  - **Virtio 子系统厂商 ID**
* - `DeviceFeatures`
  - `0x010`
  - R
  - **表示设备所支持特性的标志位**

    读取此寄存器会返回 32 个连续的标志位，最低有效位取决于最后写入 `DeviceFeaturesSel` 的值。返回的范围为第 `DeviceFeaturesSel` × 32 位至第（`DeviceFeaturesSel` × 32）+ 31 位。例如，`DeviceFeaturesSel` 设为 0 时返回特性位 0 至 31，设为 1 时返回特性位 32 至 63。另见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-feature-bits>`。
* - `DeviceFeaturesSel`
  - `0x014`
  - W
  - **设备（主机）特性字选择**

    写入此寄存器可选择一组 32 个设备特性位，随后可通过读取 `DeviceFeatures` 访问这些位。
* - `DriverFeatures`
  - `0x020`
  - W
  - **表示驱动理解并激活的设备特性的标志位**

    写入此寄存器会设置 32 个连续的标志位，最低有效位取决于最后写入 `DriverFeaturesSel` 的值。设置的范围为第 `DriverFeaturesSel` × 32 位至第（`DriverFeaturesSel` × 32）+ 31 位。例如，`DriverFeaturesSel` 设为 0 时设置特性位 0 至 31，设为 1 时设置特性位 32 至 63。另见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-feature-bits>`。
* - `DriverFeaturesSel`
  - `0x024`
  - W
  - **已激活（客户机）特性字选择**

    写入此寄存器可选择一组 32 个已激活特性位，随后可通过写入 `DriverFeatures` 访问这些位。
* - `QueueSel`
  - `0x030`
  - W
  - **virtqueue 索引**

    写入此寄存器可选定一个 virtqueue。随后对 `QueueSizeMax`、`QueueSize`、`QueueReady`、`QueueDescLow`、`QueueDescHigh`、`QueueDriverlLow`[^tn-queue-driver-low]、`QueueDriverHigh`、`QueueDeviceLow`、`QueueDeviceHigh` 和 `QueueReset` 的操作均针对该 virtqueue。
* - `QueueSizeMax`
  - `0x034`
  - R
  - **最大 virtqueue 大小**

    读取此寄存器可获知设备支持的最大队列大小（元素数量）。如果队列不可用，则返回零（0x0）。此寄存器适用于通过写入 `QueueSel` 选中的队列。

    ::::{note}
    `QueueSizeMax` 原称 `QueueNumMax`。
    ::::
* - `QueueSize`
  - `0x038`
  - W
  - **virtqueue 大小**

    队列大小即队列中的元素数量。驱动通过写入此寄存器，将自己要使用的队列大小告知设备。此操作适用于通过写入 `QueueSel` 选中的队列。

    ::::{note}
    `QueueSize` 原称 `QueueNum`。
    ::::
* - `QueueReady`
  - `0x044`
  - RW
  - **virtqueue 就绪位**

    向此寄存器写入一（0x1）会通知设备可以执行来自此 virtqueue 的请求。读取此寄存器会返回最后写入的值。读写访问均适用于通过写入 `QueueSel` 选中的队列。
* - `QueueNotify`
  - `0x050`
  - W
  - **队列通知器**

    向此寄存器写入值会通知设备队列中有新的缓冲区待处理。

    若未协商 VIRTIO_F_NOTIFICATION_DATA，写入的值为队列索引。

    若已协商 VIRTIO_F_NOTIFICATION_DATA，`Notification data` 值采用以下格式：

    ```{literalinclude} ../code/notifications-le.c
    :language: c
    ```

    各组成部分的定义参见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`。
* - `InterruptStatus`
  - `0x60`
  - R
  - **中断状态**

    读取此寄存器会返回引发设备中断的事件位掩码。可能出现以下事件：

    已用缓冲区通知
    : 位 0 表示设备使用了至少一个活动 virtqueue 中的缓冲区，因而触发了中断。

    配置变更通知
    : 位 1 表示设备配置发生了变化，因而触发了中断。
* - `InterruptACK`
  - `0x064`
  - W
  - **中断确认**

    按 `InterruptStatus` 的定义设置相应的位，并将所得的值写入此寄存器，即可通知设备引发中断的事件已得到处理。
* - `Status`
  - `0x070`
  - RW
  - **设备状态**

    读取此寄存器会返回当前设备状态标志。写入非零值会设置状态标志，指示驱动的进度。写入零（0x0）会触发设备复位。另见 {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization>`。
* - `QueueDescLow`

    `QueueDescHigh`
  - `0x080`

    `0x084`
  - W
  - **virtqueue 描述符区域的 64 位物理地址**

    驱动通过写入 `QueueSel` 选定队列后，向这两个寄存器写入该队列的描述符区域地址，告知设备该区域的位置。地址的低 32 位写入 `QueueDescLow`，高 32 位写入 `QueueDescHigh`。
* - `QueueDriverLow`

    `QueueDriverHigh`
  - `0x090`

    `0x094`
  - W
  - **virtqueue 驱动区域的 64 位物理地址**

    驱动通过写入 `QueueSel` 选定队列后，向这两个寄存器写入该队列的驱动区域地址，告知设备该区域的位置。地址的低 32 位写入 `QueueDriverLow`，高 32 位写入 `QueueDriverHigh`。
* - `QueueDeviceLow`

    `QueueDeviceHigh`
  - `0x0a0`

    `0x0a4`
  - W
  - **virtqueue 设备区域的 64 位物理地址**

    驱动通过写入 `QueueSel` 选定队列后，向这两个寄存器写入该队列的设备区域地址，告知设备该区域的位置。地址的低 32 位写入 `QueueDeviceLow`，高 32 位写入 `QueueDeviceHigh`。
* - `SHMSel`
  - `0x0ac`
  - W
  - **共享内存 ID**

    写入此寄存器可选定一个共享内存区域（见第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-shared-memory-regions>` 节）。随后对 `SHMLenLow`、`SHMLenHigh`、`SHMBaseLow` 和 `SHMBaseHigh` 的操作均针对该区域。
* - `SHMLenLow`

    `SHMLenHigh`
  - `0x0b0`

    `0x0b4`
  - R
  - **共享内存区域的 64 位长度**

    这两个寄存器返回 `SHMSel` 所选共享内存区域的长度。长度由设备定义，以字节为单位。长度的低 32 位从 `SHMLenLow` 读取，高 32 位从 `SHMLenHigh` 读取。读取不存在的区域（即写入 `SHMSel` 的 ID 未使用）时，返回的长度为 -1。
* - `SHMBaseLow`

    `SHMBaseHigh`
  - `0x0b8`

    `0x0bc`
  - R
  - **共享内存区域的 64 位物理地址**

    驱动读取这两个寄存器，即可获知该区域在物理地址空间中的基地址。此地址由设备（或 VMM 的其他部分）选择。地址的低 32 位从 `SHMBaseLow` 读取，高 32 位从 `SHMBaseHigh` 读取。读取不存在的区域（即写入 `SHMSel` 的 ID 未使用）时，返回的基地址为 0xffffffffffffffff。
* - `QueueReset`
  - `0x0c0`
  - RW
  - **virtqueue 复位位**

    若已协商 VIRTIO_F_RING_RESET，向此寄存器写入一（0x1）可单独复位所选队列。读写访问均适用于通过写入 `QueueSel` 选中的队列。
* - `ConfigGeneration`
  - `0x0fc`
  - R
  - **配置原子性值**

    读取此寄存器会返回一个表示设备特定配置空间版本的值（参见 `Config`）。随后，驱动可以访问配置空间，并在完成后再次读取 `ConfigGeneration`。如果两次读取 `ConfigGeneration` 之间配置空间的任何部分均未发生变化，则返回的值相同。如果值不同，则说明对配置空间的访问不是原子的，驱动需要重新执行这些操作。另见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-configuration-space>`。
* - `Config`
  - `0x100+`
  - RW
  - **配置空间**

    设备特定配置空间从偏移 0x100 处开始，并按字节对齐访问。其含义和大小取决于设备和驱动。
::::

(devicenormative:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：MMIO 设备寄存器布局

设备**必须**在 `MagicValue` 中返回 0x74726976。

设备**必须**在 `Version` 中返回值 0x2。

事件发生时，设备**必须**将 `InterruptStatus` 中对应的位设为 1，并保持该位为 1，直到驱动向 `InterruptACK` 寄存器写入相应的位掩码以确认中断。若某个事件未发生，对应的位**必须**为零。

复位时，设备**必须**清除 `InterruptStatus` 中的所有位，以及设备所有队列的 `QueueReady` 寄存器中的就绪位。

若存在驱动看到不一致配置状态的任何风险，设备**必须**更改 `ConfigGeneration` 返回的值。

当 `QueueReady` 为零（0x0）时，设备**不得**访问 virtqueue 内容。

若已协商 VIRTIO_F_RING_RESET，复位时设备**必须**将 `QueueReset` 呈现为 0。

若已协商 VIRTIO_F_RING_RESET，通过 `QueueReady` 启用 virtqueue 后，设备**必须**将 `QueueReset` 呈现为 0。

当向 `QueueReset` 写入 1 时，设备**必须**复位队列。只要队列复位仍在进行，设备就**必须**持续在 `QueueReset` 中呈现 1。队列复位完成后，设备**必须**在 `QueueReset` 和 `QueueReady` 中都呈现 0（参见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`）。

(drivernormative:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：MMIO 设备寄存器布局

驱动**不得**访问 {numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout` 未描述的内存位置（配置空间则以设备规范中的描述为准），**不得**写入只读寄存器（方向为 R），也**不得**读取只写寄存器（方向为 W）。

对于 {numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout` 所述的控制寄存器，驱动**必须**只使用 32 位宽且对齐的读写访问。对于设备特定配置空间，驱动**必须**对 8 位宽字段使用 8 位宽访问，对 16 位宽字段使用 16 位宽且对齐的访问，对 32 位和 64 位宽字段使用 32 位宽且对齐的访问。

驱动**必须**忽略 `MagicValue` 不是 0x74726976 的设备，但**可以**报告错误。

驱动**必须**忽略 `Version` 不是 0x2 的设备，但**可以**报告错误。

驱动**必须**忽略 `DeviceID` 为 0x0 的设备，且**不得**报告任何错误。

读取 `DeviceFeatures` 之前，驱动**必须**先向 `DeviceFeaturesSel` 写入一个值。

写入 `DriverFeatures` 寄存器之前，驱动**必须**先向 `DriverFeaturesSel` 寄存器写入一个值。

驱动写入 `QueueSize` 的值**必须**小于或等于设备在 `QueueSizeMax` 中提供的值。

当 `QueueReady` 非零时，驱动**不得**访问 `QueueSize`、`QueueDescLow`、`QueueDescHigh`、`QueueDriverLow`、`QueueDriverHigh`、`QueueDeviceLow`、`QueueDeviceHigh`。

要停止使用队列，驱动**必须**向该 `QueueReady` 寄存器写入零（0x0），并**必须**回读该值以确保同步。

驱动**必须**忽略 `InterruptStatus` 中未定义的位。

处理完中断后，驱动**必须**向 `InterruptACK` 写入与已处理事件对应的位掩码，且**不得**将其中任何未定义的位设为 1。

若已协商 VIRTIO_F_RING_RESET，驱动向 `QueueReset` 写入 1 以复位队列后，在回读 `QueueReset` 为 0 之前，驱动**不得**认为队列复位已完成。在确认其他 virtqueue 字段均已正确设置后，驱动**可以**通过向 `QueueReady` 写入 1 重新启用队列。驱动**可以**将驱动可写的队列配置值设置为与队列复位前不同的值（参见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`）。

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation)=
## MMIO 特定的初始化与设备操作

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization)=
### 设备初始化

(drivernormative:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备初始化

驱动**必须**通过读取并检查 `MagicValue` 和 `Version` 的值来开始设备初始化。如果两个值均有效，则**必须**读取 `DeviceID`；如果其值为零（0x0），则**必须**中止初始化，且**不得**访问任何其他寄存器。

未预期使用共享内存的驱动**不得**使用共享内存寄存器。

后续初始化**必须**遵循 {numref}`{number} {name} <sec:general-initialization-and-device-operation-device-initialization>` 中所述的过程。

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-virtqueue-configuration)=
### Virtqueue 配置

驱动通常按以下方式初始化 virtqueue：

1. 通过向 `QueueSel` 写入队列索引来选择队列。

2. 检查队列是否尚未使用：读取 `QueueReady`，预期返回值为零（0x0）。

3. 从 `QueueSizeMax` 读取最大队列大小（元素数量）。如果返回值为零（0x0），则队列不可用。

4. 分配队列内存并将其清零，确保内存物理连续。

5. 通过向 `QueueSize` 写入大小，将队列大小通知设备。

6. 将队列描述符区域、驱动区域和设备区域的物理地址分别写入 `QueueDescLow`/`QueueDescHigh`、`QueueDriverLow`/`QueueDriverHigh` 和 `QueueDeviceLow`/`QueueDeviceHigh` 寄存器对。

7. 向 `QueueReady` 写入 0x1。

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-available-buffer-notifications)=
### 可用缓冲区通知

若未协商 VIRTIO_F_NOTIFICATION_DATA，驱动通过向 `QueueNotify` 写入待通知队列的 16 位 virtqueue 索引，向设备发送可用缓冲区通知。

若已协商 VIRTIO_F_NOTIFICATION_DATA，驱动通过向 `QueueNotify` 写入以下 32 位值，向设备发送可用缓冲区通知：

```{literalinclude} ../code/notifications-le.c
:language: c
```

各组成部分的定义参见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`。

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-notifications-from-the-device)=
### 来自设备的通知

内存映射 virtio 设备使用一个专用中断信号。只要 `InterruptStatus` 所列的位中至少有一位为 1，该信号就有效。设备通过这种方式向设备发送已用缓冲区通知或配置变更通知。[^tn-mmio-notification]

(drivernormative:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-notifications-from-the-device)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：来自设备的通知

收到中断后，驱动**必须**读取 `InterruptStatus`，检查中断原因（参见寄存器说明）。驱动**应当**将已用缓冲区通知位的置位解释为每个活动 virtqueue 的已用缓冲区通知。处理完中断后，驱动**必须**向 `InterruptACK` 寄存器写入与已处理事件对应的位掩码，以确认该中断。

(sec:virtio-transport-options-virtio-over-mmio-legacy-interface)=
## 传统接口

传统 MMIO 传输方式使用基于页的寻址，因此其控制寄存器布局、设备初始化及 virtqueue 配置过程略有不同。

{numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-legacy-register-layout` 给出了控制寄存器布局，并省略了功能和行为均未改变的寄存器说明：

(tab:virtio-trasport-options-virtio-over-mmio-mmio-device-legacy-register-layout)=
::::{list-table} MMIO 设备传统寄存器布局
:name: tab:virtio-transport-options-virtio-over-mmio-mmio-device-legacy-register-layout
:header-rows: 1
:class: virtio-mmio-registers

* - 名称
  - 相对基址的偏移量
  - 方向
  - 功能/说明
* - `MagicValue`
  - `0x000`
  - R
  - **魔数**
* - `Version`
  - `0x004`
  - R
  - **设备版本号**

    传统设备返回值 0x1。
* - `DeviceID`
  - `0x008`
  - R
  - **Virtio 子系统设备 ID**
* - `VendorID`
  - `0x00c`
  - R
  - **Virtio 子系统厂商 ID**
* - `HostFeatures`
  - `0x010`
  - R
  - **表示设备所支持特性的标志位**
* - `HostFeaturesSel`
  - `0x014`
  - W
  - **设备（主机）特性字选择**
* - `GuestFeatures`
  - `0x020`
  - W
  - **表示驱动理解并激活的设备特性的标志位**
* - `GuestFeaturesSel`
  - `0x024`
  - W
  - **已激活（客户机）特性字选择**
* - `GuestPageSize`
  - `0x028`
  - W
  - **客户机页大小**

    驱动在初始化期间、使用任何队列之前，将以字节为单位的客户机页大小写入此寄存器。该值应为 2 的幂，设备用它计算第一个队列页的客户机地址（参见 `QueuePFN`）。
* - `QueueSel`
  - `0x030`
  - W
  - **virtqueue 索引**

    写入此寄存器可选定一个 virtqueue。随后对 `QueueSizeMax`、`QueueSize`、`QueueAlign` 和 `QueuePFN` 寄存器的操作均针对该 virtqueue。
* - `QueueSizeMax`
  - `0x034`
  - R
  - **最大 virtqueue 大小**

    读取此寄存器可获知设备支持的最大队列大小。如果队列不可用，则返回零（0x0）。此操作适用于通过写入 `QueueSel` 选中的队列，并且仅在 `QueuePFN` 设为零（0x0）时才允许执行，即队列未处于活动使用状态时。

    ::::{note}
    `QueueSizeMax` 原称 `QueueNumMax`。
    ::::
* - `QueueSize`
  - `0x038`
  - W
  - **virtqueue 大小**

    队列大小即队列中的元素数量。驱动通过写入此寄存器，将自己要使用的队列大小告知设备。此操作适用于通过写入 `QueueSel` 选中的队列。

    ::::{note}
    `QueueSize` 原称 `QueueNum`。
    ::::
* - `QueueAlign`
  - `0x03c`
  - W
  - **virtqueue 中已用环的对齐**

    写入此寄存器会将已用环的对齐边界（以字节为单位）通知设备。该值应为 2 的幂，并适用于通过写入 `QueueSel` 选中的队列。
* - `QueuePFN`
  - `0x040`
  - RW
  - **virtqueue 的客户机物理页号**

    写入此寄存器会将 virtqueue 在客户机物理地址空间中的位置通知设备。该值是队列描述符表起始页的索引号。值零（0x0）表示物理地址零（0x00000000），且该值非法。驱动停止使用队列时，会向此寄存器写入零（0x0）。读取此寄存器会返回队列当前使用的页号，因此，零（0x0）以外的值表示队列正在使用。读写访问均适用于通过写入 `QueueSel` 选中的队列。
* - `QueueNotify`
  - `0x050`
  - W
  - **队列通知器**
* - `InterruptStatus`
  - `0x60`
  - R
  - **中断状态**
* - `InterruptACK`
  - `0x064`
  - W
  - **中断确认**
* - `Status`
  - `0x070`
  - RW
  - **设备状态**

    读取此寄存器会返回当前设备状态标志。写入非零值会设置状态标志，指示操作系统/驱动的进度。写入零（0x0）会触发设备复位。设备会将所有队列的 `QueuePFN` 设为零（0x0）。另见 {numref}`{number} {name} <sec:general-initialization-and-device-operation-device-initialization>`。
* - `Config`
  - `0x100+`
  - RW
  - **配置空间**
::::

客户机通过写入 `GuestPageSize` 来定义 virtqueue 页大小。驱动会在配置 virtqueue 之前完成此操作。

virtqueue 布局遵循 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout>`，对齐方式由 `QueueAlign` 定义。

virtqueue 按以下步骤配置：

1. 通过向 `QueueSel` 写入队列索引来选择队列。

2. 检查队列是否尚未使用：读取 `QueuePFN`，预期返回值为零（0x0）。

3. 从 `QueueSizeMax` 读取最大队列大小（元素数量）。如果返回值为零（0x0），则队列不可用。

4. 在连续虚拟内存中分配队列页并将其清零，同时将已用环对齐到最佳边界（通常为页大小）。[^tn-legacy-contiguous]驱动应选择小于或等于 `QueueSizeMax` 的队列大小。

5. 通过向 `QueueSize` 写入大小，将队列大小通知设备。

6. 通过向 `QueueAlign` 写入以字节为单位的数值，将所用的对齐方式通知设备。

7. 将队列首页的物理页号写入 `QueuePFN` 寄存器。

通知机制保持不变。

(sec:virtio-transport-options-virtio-over-mmio-features-reserved-for-future-use)=
## 保留供将来使用的特性

使用基于 MMIO 的 Virtio 的设备和驱动不支持以下特性：

- VIRTIO_F_ADMIN_VQ

这些特性保留供将来使用。

[^tn-queue-driver-low]: **译注**　原文此处写作 `QueueDriverlLow`，多了一个小写字母 `l`。本表中偏移量为 0x090 的寄存器名为 `QueueDriverLow`。

[^tn-mmio-notification]: **译注**　原文此处写作“to the device”（向设备）。按本节的中断处理流程，已用缓冲区通知和配置变更通知均由设备发给驱动。

[^tn-legacy-contiguous]: **译注**　原文此处写的是“连续虚拟内存”。第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout>` 节另有要求，传统接口的 virtqueue 所占的页须在物理内存中连续。`QueuePFN` 只提供首页的物理页号，虚拟地址连续并不能保证物理地址也连续。

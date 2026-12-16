(sec:virtio-transport-options-virtio-over-mmio)=
# MMIO 上的 Virtio

有些虚拟环境没有 PCI 支持，这在嵌入式设备模型里相当常见。这类环境可以不用 PCI 设备，改用简单的内存映射设备，也就是“virtio-mmio”。

virtio-mmio 设备的行为以 PCI 设备规范为基础，因此设备初始化、队列配置、缓冲区传输等大部分操作几乎完全一样。存在差异的地方，下面各节逐一说明。

(sec:virtio-transport-options-virtio-over-mmio-mmio-device-discovery)=
## MMIO 设备发现

PCI 有通用的设备发现机制，MMIO 没有。每个设备用到了哪些寄存器、哪条中断，客户机操作系统都得自己知道。使用扁平设备树（flattened device tree）的系统，建议按下面这个例子绑定：

```dts
// EXAMPLE: virtio_block device taking 512 bytes at 0x1e000, interrupt 42.
virtio_block@1e000 {
        compatible = "virtio,mmio";
        reg = <0x1e000 0x200>;
        interrupts = <42>;
}
```

(sec:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout)=
## MMIO 设备寄存器布局

MMIO 形式的 virtio 设备先给出一组内存映射的控制寄存器，后面接着设备专属的配置空间，见表 {numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout`。

所有寄存器值均按小端序组织。

(tab:virtio-trasport-options-virtio-over-mmio-mmio-device-register-layout)=
::::{list-table} MMIO 设备寄存器布局
:name: tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout
:header-rows: 1

* - 名称
  - 相对基址的偏移
  - 方向
  - 功能 / 说明
* - `MagicValue`
  - `0x000`
  - R
  - **魔数**

        0x74726976
        （“virt” 字符串的小端表示）。
* - `Version`
  - `0x004`
  - R
  - **设备版本号**

        0x2。

    ::::{note}
    传统设备（见 {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-mmio-legacy-interface>`）使用 0x1。
    ::::
* - `DeviceID`
  - `0x008`
  - R
  - **Virtio 子系统设备 ID**

        可能的取值见 {numref}`{number} {name} <sec:device-types>`。
        值零（0x0）用于定义一种系统内存映射：在固定的、
        众所周知的地址上放置占位设备，再由用户按需要
        给它们指派功能。
* - `VendorID`
  - `0x00c`
  - R
  - **Virtio 子系统厂商 ID**
* - `DeviceFeatures`
  - `0x010`
  - R
  - **表示设备支持哪些特性的标志位**

        读该寄存器返回 32 个连续的标志位，最低位对应哪一组
        取决于最后一次写入 `DeviceFeaturesSel` 的值。访问该寄存器
        得到的是 `DeviceFeaturesSel`*32 到 (`DeviceFeaturesSel`*32)+31 位，
        例如 `DeviceFeaturesSel` 为 0 时是特性位 0 到 31，
        为 1 时是特性位 32 到 63。
        另见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-feature-bits>`。
* - `DeviceFeaturesSel`
  - `0x014`
  - W
  - **设备（主机）特性字选择**

        写该寄存器可选定一组 32 个设备特性位，
        随后从 `DeviceFeatures` 读到的就是这一组。
* - `DriverFeatures`
  - `0x020`
  - W
  - **表示驱动已理解并启用的设备特性的标志位**

        写该寄存器会设置 32 个连续的标志位，最低位
        取决于最后一次写入 `DriverFeaturesSel` 的值。
        访问该寄存器设置的是 `DriverFeaturesSel`*32
        到 (`DriverFeaturesSel`*32)+31 位，例如 `DriverFeaturesSel` 为 0
        时是特性位 0 到 31，为 1 时是特性位 32 到 63。另见
        {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-feature-bits>`。
* - `DriverFeaturesSel`
  - `0x024`
  - W
  - **已启用（客户机）特性字选择**

        写该寄存器可选定一组 32 个已启用的特性位，
        之后向 `DriverFeatures` 写入即作用于这一组。
* - `QueueSel`
  - `0x030`
  - W
  - **virtqueue 索引**

        写该寄存器选定一个 virtqueue，之后对 `QueueSizeMax`、
        `QueueSize`、`QueueReady`、
        `QueueDescLow`、`QueueDescHigh`、`QueueDriverlLow`、`QueueDriverHigh`、
        `QueueDeviceLow`、`QueueDeviceHigh` 和 `QueueReset` 的操作
        都作用于该队列。
* - `QueueSizeMax`
  - `0x034`
  - R
  - **virtqueue 最大长度**

        读该寄存器返回设备能够处理的最大队列长度（元素个数），
        队列不可用时返回零（0x0）。结果作用于通过写 `QueueSel`
        选定的队列。

    ::::{note}
    `QueueSizeMax` 以前的名称是 `QueueNumMax`。
    ::::
* - `QueueSize`
  - `0x038`
  - W
  - **virtqueue 长度**

        队列长度即队列中的元素个数。写该寄存器
        告知设备驱动将使用多大的队列。结果作用于通过写
        `QueueSel` 选定的队列。

    ::::{note}
    `QueueSize` 以前的名称是 `QueueNum`。
    ::::
* - `QueueReady`
  - `0x044`
  - RW
  - **virtqueue 就绪位**

        向该寄存器写 1（0x1），即告知设备它可以开始
        执行这个 virtqueue 中的请求。读取该寄存器
        返回最后一次写入的值。读写都作用于通过写 `QueueSel`
        选定的队列。
* - `QueueNotify`
  - `0x050`
  - W
  - **队列通知寄存器**

        向该寄存器写入一个值，即通知设备某个队列中
        有新缓冲区待处理。

        未协商 VIRTIO_F_NOTIFICATION_DATA 时，
        写入的值就是队列索引。

        协商了 VIRTIO_F_NOTIFICATION_DATA 时，
        `Notification data` 的格式如下：

    ```{literalinclude} ../code/notifications-le.c
    :language: c
    ```

        各字段的含义见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`。
* - `InterruptStatus`
  - `0x60`
  - R
  - **中断状态**

        读该寄存器返回一个位掩码，表示哪些事件
        触发了设备中断。可能的事件有：

    已用缓冲区通知
    \: - 位 0 - 设备在至少一个活动 virtqueue 中
              用掉了一个缓冲区，于是断言该中断。

    配置变更通知
    \: - 位 1 - 设备配置发生了变化，
              于是断言该中断。
* - `InterruptACK`
  - `0x064`
  - W
  - **中断确认**

        按 `InterruptStatus` 中的定义置起相应位，把这样一个
        值写入该寄存器，即告知设备：引发中断的事件
        已经处理完毕。
* - `Status`
  - `0x070`
  - RW
  - **设备状态**

        读该寄存器返回当前的设备状态标志。
        写入非零值会设置状态标志，表示驱动进行到了哪一步。
        写入零（0x0）则触发设备复位。
        另见 {numref}`{number} {name} <sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization>`。
* - `QueueDescLow`

     `QueueDescHigh`
  - `0x080`

     `0x084`
  - W
  - **virtqueue 描述符区的 64 位物理地址**

        写这两个寄存器（地址低 32 位写 `QueueDescLow`，
        高 32 位写 `QueueDescHigh`），即告知设备
        通过写 `QueueSel` 所选队列的描述符区位于何处。
* - `QueueDriverLow`

     `QueueDriverHigh`
  - `0x090`

     `0x094`
  - W
  - **virtqueue 驱动区的 64 位物理地址**

        写这两个寄存器（地址低 32 位写 `QueueDriverLow`，
        高 32 位写 `QueueDriverHigh`），即告知设备
        通过写 `QueueSel` 所选队列的驱动区位于何处。
* - `QueueDeviceLow`

     `QueueDeviceHigh`
  - `0x0a0`

     `0x0a4`
  - W
  - **virtqueue 设备区的 64 位物理地址**

        写这两个寄存器（地址低 32 位写 `QueueDeviceLow`，
        高 32 位写 `QueueDeviceHigh`），即告知设备
        通过写 `QueueSel` 所选队列的设备区位于何处。
* - `SHMSel`
  - `0x0ac`
  - W
  - **共享内存 ID**

        写该寄存器选定一个共享内存区域 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-shared-memory-regions>`，
        之后对 `SHMLenLow`、`SHMLenHigh`、
        `SHMBaseLow` 和 `SHMBaseHigh` 的操作都作用于该区域。
* - `SHMLenLow`

     `SHMLenHigh`
  - `0x0b0`

     `0x0b4`
  - R
  - **共享内存区域的 64 位长度**

        这两个寄存器返回共享内存区域的长度（字节），
        区域由 `SHMSel` 寄存器选定。长度低 32 位
        从 `SHMLenLow` 读出，高 32 位从 `SHMLenHigh` 读出。
        读取不存在的区域（即写入 `SHMSel` 的 ID 未被使用）
        会得到长度 -1。
* - `SHMBaseLow`

     `SHMBaseHigh`
  - `0x0b8`

     `0x0bc`
  - R
  - **共享内存区域的 64 位物理地址**

        驱动读这两个寄存器，取得该区域在物理地址空间中的
        基址。地址由设备（或 VMM 的其他部分）选定。
        地址低 32 位从 `SHMBaseLow` 读出，高 32 位从
        `SHMBaseHigh` 读出。读取不存在的区域（即写入
        `SHMSel` 的 ID 未被使用）会得到基址
        0xffffffffffffffff。
* - `QueueReset`
  - `0x0c0`
  - RW
  - **virtqueue 复位位**

        若已协商 VIRTIO_F_RING_RESET，向该寄存器写 1（0x1）
        可单独复位该队列。读写都作用于通过写 `QueueSel`
        选定的队列。
* - `ConfigGeneration`
  - `0x0fc`
  - R
  - **配置原子性值**

        读该寄存器返回一个值，用来标识设备专属配置空间
        （见 `Config`）的某个版本。驱动随后可以访问配置空间，
        访问结束后再读一次 `ConfigGeneration`。如果两次读取之间
        配置空间没有任何部分发生变化，两次返回的值相同；
        如果值不同，说明对配置空间的访问不是原子的，
        驱动必须重新执行这些操作。
        另见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-device-configuration-space>`。
* - `Config`
  - `0x100+`
  - RW
  - **配置空间**

        设备专属配置空间从偏移 0x100 开始，按字节对齐访问。
        其含义和大小由设备和驱动决定。
::::

(devicenormative:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：MMIO 设备寄存器布局

设备**必须**在 `MagicValue` 中返回 0x74726976。

设备**必须**在 `Version` 中返回 0x2。

事件一旦发生，设备**必须**在 `InterruptStatus` 中置起对应的位，并一直保持到驱动向 `InterruptACK` 寄存器写入相应位掩码、确认该中断为止。没有发生的事件所对应的位**必须**为零。

复位时，设备**必须**清除 `InterruptStatus` 中的所有位，以及设备内所有队列的 `QueueReady` 就绪位。

只要存在驱动读到不一致配置状态的风险，设备**必须**改变 `ConfigGeneration` 返回的值。

`QueueReady` 为零（0x0）时，设备**不得**访问 virtqueue 的内容。

若已协商 VIRTIO_F_RING_RESET，复位时设备**必须**在 `QueueReset` 中呈现 0。

若已协商 VIRTIO_F_RING_RESET，在 virtqueue 通过 `QueueReady` 启用之后，设备**必须**在 `QueueReset` 中呈现 0。

向 `QueueReset` 写入 1 时，设备**必须**复位该队列。复位尚未完成期间，设备**必须**持续在 `QueueReset` 中呈现 1；复位完成后，`QueueReset` 和 `QueueReady` 都**必须**呈现 0。
（见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`）。

(drivernormative:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：MMIO 设备寄存器布局

驱动**不得**访问表 {numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-register-layout` 中未描述的内存位置（配置空间则按设备规范中的描述来），**不得**写只读寄存器（方向为 R），也**不得**读只写寄存器（方向为 W）。

访问表中描述的控制寄存器时，驱动**必须**只使用 32 位宽、对齐的读写操作。
对于设备专属配置空间，8 位宽字段**必须**用 8 位访问，16 位宽字段**必须**用 16 位宽、对齐的访问，32 位和 64 位宽字段**必须**用 32 位宽、对齐的访问。

`MagicValue` 不是 0x74726976 的设备，驱动**必须**忽略，不过**可以**报错。

`Version` 不是 0x2 的设备，驱动**必须**忽略，不过**可以**报错。

`DeviceID` 为 0x0 的设备，驱动**必须**忽略，但**不得**报任何错误。

读 `DeviceFeatures` 之前，驱动**必须**先向 `DeviceFeaturesSel` 写入一个值。

写 `DriverFeatures` 寄存器之前，驱动**必须**先向 `DriverFeaturesSel` 寄存器写入一个值。

驱动写入 `QueueSize` 的值**必须**小于或等于设备在 `QueueSizeMax` 中给出的值。

`QueueReady` 非零时，驱动**不得**访问 `QueueSize`、`QueueDescLow`、`QueueDescHigh`、`QueueDriverLow`、`QueueDriverHigh`、`QueueDeviceLow`、`QueueDeviceHigh`。

要停止使用某个队列，驱动**必须**向该 `QueueReady` 写零（0x0），并**必须**回读该值，确认同步已经完成。

驱动**必须**忽略 `InterruptStatus` 中未定义的位。

处理完一次中断后，驱动**必须**把描述所处理事件的位掩码写入 `InterruptACK`，且写入的值中**不得**置起任何未定义的位。

若已协商 VIRTIO_F_RING_RESET，驱动向 `QueueReset` 写 1 复位队列后，在回读 `QueueReset` 为 0 之前**不得**认为复位完成。确认其他 virtqueue 字段都已正确设置之后，驱动**可以**向 `QueueReady` 写 1 重新启用该队列。驱动**可以**把可写的队列配置参数设成与复位前不同的值。
（见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-reset>`）。

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation)=
## MMIO 专属的初始化与设备操作

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization)=
### 设备初始化

(drivernormative:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备初始化

驱动**必须**先读 `MagicValue` 和 `Version`，检查它们的值，以此开始设备初始化。两个值都合法时，驱动**必须**再读 `DeviceID`；若其值为零（0x0），驱动**必须**中止初始化，并且**不得**访问任何其他寄存器。

不打算使用共享内存的驱动，**不得**使用共享内存相关的寄存器。

后续初始化**必须**遵循 {numref}`{number} {name} <sec:general-initialization-and-device-operation-device-initialization>` 描述的流程。

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-virtqueue-configuration)=
### virtqueue 配置

驱动通常按下面的步骤初始化 virtqueue：

1. 把队列索引写入 `QueueSel`，选定该队列。

2. 确认队列尚未被占用：读 `QueueReady`，
      期望返回零（0x0）。

3. 从 `QueueSizeMax` 读出最大队列长度（元素个数）。
      若返回零（0x0），说明该队列不可用。

4. 分配队列内存并清零，确保这部分内存
      在物理上连续。

5. 把队列大小写入 `QueueSize`，告知设备。

6. 把队列描述符区、驱动区、设备区的物理地址
      分别写入 `QueueDescLow`/`QueueDescHigh`、
      `QueueDriverLow`/`QueueDriverHigh` 和
      `QueueDeviceLow`/`QueueDeviceHigh` 寄存器对。

7. 向 `QueueReady` 写 0x1。

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-available-buffer-notifications)=
### 可用缓冲区通知

未协商 VIRTIO_F_NOTIFICATION_DATA 时，驱动把待通知队列的 16 位 virtqueue 索引写入 `QueueNotify`，以此向设备发送可用缓冲区通知。

协商了 VIRTIO_F_NOTIFICATION_DATA 时，驱动把下面这个 32 位值写入 `QueueNotify`，向设备发送可用缓冲区通知：

```{literalinclude} ../code/notifications-le.c
:language: c
```

各字段的含义见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-driver-notifications>`。

(sec:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-notifications-from-the-device)=
### 设备发来的通知

MMIO 形式的 virtio 设备只用一条专用的中断信号。`InterruptStatus` 说明中列出的位只要有一个被置起，这条信号就被断言。设备正是通过它向驱动发送已用缓冲区通知或配置变更通知。

(drivernormative:virtio-transport-options-virtio-over-mmio-mmio-specific-initialization-and-device-operation-notifications-from-the-device)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备发来的通知

收到中断后，驱动**必须**读 `InterruptStatus`，判断是什么引发了中断（见寄存器说明）。已用缓冲区通知位被置起时，**应当**把它理解为每个活动 virtqueue 都有一条已用缓冲区通知。中断处理完毕后，驱动**必须**把与所处理事件对应的位掩码写入 InterruptACK 寄存器，以示确认。

(sec:virtio-transport-options-virtio-over-mmio-legacy-interface)=
## 传统接口

传统 MMIO 传输采用按页寻址，控制寄存器布局、设备初始化流程和 virtqueue 配置流程都因此略有不同。

表 {numref}`tab:virtio-transport-options-virtio-over-mmio-mmio-device-legacy-register-layout` 给出控制寄存器的布局，功能和行为都没有变化的寄存器不再重复说明：

(tab:virtio-trasport-options-virtio-over-mmio-mmio-device-legacy-register-layout)=
::::{list-table} MMIO 设备传统接口寄存器布局
:name: tab:virtio-transport-options-virtio-over-mmio-mmio-device-legacy-register-layout
:header-rows: 1

* - 名称
  - 相对基址的偏移
  - 方向
  - 功能 / 说明
* - `MagicValue`
  - `0x000`
  - R
  - **魔数**
* - `Version`
  - `0x004`
  - R
  - **设备版本号**

     传统设备返回 0x1。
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
  - **表示设备支持哪些特性的标志位**
* - `HostFeaturesSel`
  - `0x014`
  - W
  - **设备（主机）特性字选择**
* - `GuestFeatures`
  - `0x020`
  - W
  - **表示驱动已理解并启用的设备特性的标志位**
* - `GuestFeaturesSel`
  - `0x024`
  - W
  - **已启用（客户机）特性字选择**
* - `GuestPageSize`
  - `0x028`
  - W
  - **客户机页大小**

        驱动在初始化期间、任何队列投入使用之前，把客户机页大小
        （字节）写入该寄存器。这个值应当是 2 的幂，
        设备用它计算第一个队列页的客户机地址
        （见 QueuePFN）。
* - `QueueSel`
  - `0x030`
  - W
  - **virtqueue 索引**

        写该寄存器选定一个 virtqueue，之后对 `QueueSizeMax`、
        `QueueSize`、`QueueAlign`
        和 `QueuePFN` 寄存器的操作都作用于该队列。
* - `QueueSizeMax`
  - `0x034`
  - R
  - **virtqueue 最大长度**

        读该寄存器返回设备能够处理的最大队列长度，
        队列不可用时返回零（0x0）。结果作用于通过写
        `QueueSel` 选定的队列，且只有在 `QueuePFN` 为零
        （0x0）、即队列未被实际使用时才允许读取。

    ::::{note}
    `QueueSizeMax` 以前的名称是 `QueueNumMax`。
    ::::
* - `QueueSize`
  - `0x038`
  - W
  - **virtqueue 长度**

        队列长度即队列中的元素个数。写该寄存器
        告知设备驱动将使用多大的队列。结果作用于通过写
        `QueueSel` 选定的队列。

    ::::{note}
    `QueueSize` 以前的名称是 `QueueNum`。
    ::::
* - `QueueAlign`
  - `0x03c`
  - W
  - **virtqueue 中已用环的对齐值**

        写该寄存器告知设备已用环的对齐边界（字节）。
        这个值应当是 2 的幂，作用于通过写 `QueueSel`
        选定的队列。
* - `QueuePFN`
  - `0x040`
  - RW
  - **virtqueue 的客户机物理页号**

        写该寄存器告知设备 virtqueue 位于客户机物理地址空间的
        何处。该值是从队列描述符表开始的那个页的页号。
        值零（0x0）表示物理地址零（0x00000000），
        属于非法取值。驱动不再使用该队列时，向此寄存器
        写零（0x0）。
        读该寄存器返回队列当前使用的页号，因此返回值
        不为零（0x0）就说明队列正在使用中。
        读写都作用于通过写 `QueueSel` 选定的队列。
* - `QueueNotify`
  - `0x050`
  - W
  - **队列通知寄存器**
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

        读该寄存器返回当前的设备状态标志。
        写入非零值会设置状态标志，表示 OS/驱动的进展。
        写入零（0x0）则触发设备复位。设备会把
        所有队列的 `QueuePFN` 都置为零（0x0）。
        另见 {numref}`{number} {name} <sec:general-initialization-and-device-operation-device-initialization>`。
* - `Config`
  - `0x100+`
  - RW
  - **配置空间**
::::

virtqueue 的页大小由客户机写入 `GuestPageSize` 定义，驱动在做这一写入时 virtqueue 尚未配置。

virtqueue 的布局遵循第 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout>` 页所述，对齐值由 `QueueAlign` 给出。

virtqueue 的配置步骤如下：

1. 把队列索引写入 `QueueSel`，选定该队列。

2. 确认队列尚未被占用：读 `QueuePFN`，
      期望返回零（0x0）。

3. 从 `QueueSizeMax` 读出最大队列长度（元素个数）。
      若返回零（0x0），说明该队列不可用。

4. 在连续的虚拟内存中分配队列所在的页并清零，
      把已用环对齐到一个最优边界（通常是页大小）。
      驱动选择的队列长度应当小于或等于 `QueueSizeMax`。

5. 把队列大小写入 `QueueSize`，告知设备。

6. 把已用环的对齐值（字节）写入 `QueueAlign`，告知设备。

7. 把队列第一个页的物理页号写入 `QueuePFN` 寄存器。

通知机制没有变化。

(sec:virtio-transport-options-virtio-over-mmio-features-reserved-for-future-use)=
## 保留备将来使用的特性

使用 MMIO 上的 Virtio 的设备和驱动不支持以下特性：

- VIRTIO_F_ADMIN_VQ

这些特性保留备将来使用。
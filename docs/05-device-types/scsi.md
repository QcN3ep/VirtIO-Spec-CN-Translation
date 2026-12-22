(sec:device-types-scsi-host-device)=
# SCSI 主机设备

virtio SCSI 主机设备将一个或多个虚拟逻辑单元（例如磁盘）组合在一起，并允许使用 SCSI 协议与它们通信。该设备的每个实例代表一个 SCSI 主机，其上连接着多个目标和 LUN。

virtio SCSI 设备处理两类请求：

- 针对逻辑单元的命令请求；
- 与逻辑单元、目标或命令相关的任务管理功能。

设备还能够发送关于逻辑单元添加和移除的通知。这些功能共同构成了一种以 virtqueue 为传输介质的 SCSI 传输协议。在该传输协议中，virtio 驱动充当发起方（initiator），virtio SCSI 主机则提供一个或多个接收并处理请求的目标（target）。

本节沿用 {ref}`SAM <intro:sam>` 中的定义。

(sec:device-types-scsi-host-device-device-id)=
## 设备 ID

8

(sec:device-types-scsi-host-device-virtqueues)=
## virtqueue

- 0：controlq
- 1：eventq
- 2... n：请求队列（request queues）

(sec:device-types-scsi-host-device-feature-bits)=
## 特性位

VIRTIO_SCSI_F_INOUT (0)
: 单个请求可以同时包含设备可读和设备可写的数据缓冲区。

VIRTIO_SCSI_F_HOTPLUG (1)
: 主机**应当**启用对 SCSI 总线上 LUN 和目标的热插入及热拔出事件的报告。客户机**应当**处理热插入和热拔出事件。

VIRTIO_SCSI_F_CHANGE (2)
: 主机会通过 VIRTIO_SCSI_T_PARAM_CHANGE 事件报告 LUN 参数的变化；客户机**应当**处理这些事件。

VIRTIO_SCSI_F_T10_PI (3)
: SCSI 请求头中包含 T10 保护信息（DIF/DIX）的扩展字段。

(sec:device-types-scsi-host-device-device-configuration-layout)=
## 设备配置布局

  该配置的所有字段始终可用。

```c
struct virtio_scsi_config {
        le32 num_queues;
        le32 seg_max;
        le32 max_sectors;
        le32 cmd_per_lun;
        le32 event_info_size;
        le32 sense_size;
        le32 cdb_size;
        le16 max_channel;
        le16 max_target;
        le32 max_lun;
};
```

`num_queues`
: 设备提供的请求 virtqueue 总数。驱动**可以**只使用一个请求队列，也可以使用多个请求队列以获得更好的性能。

`seg_max`
: 一条命令中可以包含的最大分段数。双向命令可以包含 `seg_max` 个输入分段和 `seg_max` 个输出分段。

`max_sectors`
: 向驱动提示应使用的最大传输大小。

`cmd_per_lun`
: 告知驱动可以向单个 LUN 发送的链接命令的最大数量。

`event_info_size`
: 对于驱动放入 eventq 的缓冲区，设备最多填充的大小。该值由设备根据已协商的特性集合写入。

`sense_size`
: 设备将写入的感知数据（sense data）的最大长度。默认值由设备写入，且**必须**为 96，但驱动可以修改该值。设备复位时，该值恢复为默认值。

`cdb_size`
: 驱动将写入的 CDB 的最大长度。默认值由设备写入，且**必须**为 32，但驱动同样可以修改该值。设备复位时，该值恢复为默认值。

`max_channel`、`max_target` 和 `max_lun`
: 驱动可以将这些字段用作提示，把对主机上逻辑单元的扫描限制在小于或等于这些字段取值的通道号、目标号和逻辑单元号范围内。`max_channel` **应当**为零。`max_target` **应当**小于或等于 255。`max_lun` **应当**小于或等于 16383。

(drivernormative:device-types-scsi-host-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备配置布局

除 `sense_size` 和 `cdb_size` 之外，驱动**不得**写入设备配置字段。

驱动向单个 LUN 发送的链接命令**不得**超过 `cmd_per_lun` 条，也**不得**超过 virtqueue 大小所规定的条数。

(devicenormative:device-types-scsi-host-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备配置布局

复位时，设备**必须**将 `sense_size` 设为 96，将 `cdb_size` 设为 32。

(sec:device-types-scsi-host-device-device-configuration-layout-legacy-interface-device-configuration-layout)=
### 传统接口：设备配置布局

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_scsi_config 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(devicenormative:device-types-scsi-host-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：设备初始化

初始化时，驱动**应当**首先发现设备的 virtqueue。[^tn-init-subject]

如果驱动使用 eventq，**应当**在 eventq 中至少放置一个缓冲区。

驱动**可以**立即发出请求[^fn1]或任务管理功能[^fn2]。

(sec:device-types-scsi-host-device-device-operation)=
## 设备操作

设备操作包括对请求队列、控制队列和事件队列的操作。

(sec:device-types-scsi-host-device-device-operation-legacy-interface-device-operation)=
### 传统接口：设备操作

使用传统接口时，驱动**应当**忽略已用长度值。

::::{note}
历史上，即使实际只写入了部分缓冲区，设备也会在此处填入描述符的总长度或设备可写缓冲区的总长度。
::::

(sec:device-types-scsi-host-device-device-operation-device-operation-request-queues)=
### 设备操作：请求队列

驱动将请求放入任意一个请求队列，设备在同一个队列上使用这些请求。放在不同队列上的命令在处理时没有任何顺序约束，因此由驱动负责保证这些命令的严格请求顺序。

请求的格式如下：

```c
struct virtio_scsi_req_cmd {
        // Device-readable part
        u8 lun[8];
        le64 id;
        u8 task_attr;
        u8 prio;
        u8 crn;
        u8 cdb[cdb_size];
        // The next three fields are only present if VIRTIO_SCSI_F_T10_PI
        // is negotiated.
        le32 pi_bytesout;
        le32 pi_bytesin;
        u8 pi_out[pi_bytesout];
        u8 dataout[];

        // Device-writable part
        le32 sense_len;
        le32 residual;
        le16 status_qualifier;
        u8 status;
        u8 response;
        u8 sense[sense_size];
        // The next field is only present if VIRTIO_SCSI_F_T10_PI
        // is negotiated
        u8 pi_in[pi_bytesin];
        u8 datain[];
};

/* command-specific response values */
#define VIRTIO_SCSI_S_OK                0
#define VIRTIO_SCSI_S_OVERRUN           1
#define VIRTIO_SCSI_S_ABORTED           2
#define VIRTIO_SCSI_S_BAD_TARGET        3
#define VIRTIO_SCSI_S_RESET             4
#define VIRTIO_SCSI_S_BUSY              5
#define VIRTIO_SCSI_S_TRANSPORT_FAILURE 6
#define VIRTIO_SCSI_S_TARGET_FAILURE    7
#define VIRTIO_SCSI_S_NEXUS_FAILURE     8
#define VIRTIO_SCSI_S_FAILURE           9

/* task_attr */
#define VIRTIO_SCSI_S_SIMPLE            0
#define VIRTIO_SCSI_S_ORDERED           1
#define VIRTIO_SCSI_S_HEAD              2
#define VIRTIO_SCSI_S_ACA               3
```

`lun` 用于寻址 REPORT LUNS 众所周知逻辑单元（well-known logical unit），或 virtio-scsi 设备 SCSI 域中的某个目标和逻辑单元。用于寻址 REPORT LUNS 逻辑单元时，`lun` 为 0xC1、0x01 加六个零字节。virtio-scsi 设备**应当**实现 REPORT LUNS 众所周知逻辑单元。

用于寻址目标和逻辑单元时，`lun` 唯一支持的格式是：第一个字节为 1，第二个字节为目标号，第三和第四个字节表示单级 LUN 结构，其后是四个零字节。采用这种表示方式时，一个 virtio-scsi 设备最多可以服务 256 个目标，每个目标最多 16384 个 LUN。设备还**可以**支持在第三和第四个字节中使用众所周知逻辑单元。

`id` 是命令标识符（“tag”）。

`task_attr` 按上表定义任务属性，但设备**可以**将所有任务属性都映射为 SIMPLE。SCSI 标准将某些命令定义为“隐式队首”（implicit head of queue）；对于这类命令，所有任务属性也**可以**映射为 HEAD OF QUEUE。如果命令具有隐式的 HEAD OF QUEUE 属性，驱动和应用**不应当**以 ORDERED 任务属性发送该命令，因为是否遵循 ORDERED 任务属性取决于厂商的实现。

`crn` 也可以由客户端提供，但通常预期为 0。协议定义的最大 CRN 值为 255，因为 CRN 存放在 8 位整数中。

CDB 包含在 `cdb` 中，其大小 `cdb_size` 取自配置空间。

以上所有字段均在 {ref}`SAM <intro:sam>` 中定义，并且始终是设备可读的。

`pi_bytesout` 决定 `pi_out` 字段的大小（以字节为单位）。若其非零，`pi_out` 字段包含写操作的输出保护信息。`pi_bytesin` 决定设备可写部分中 `pi_in` 字段的大小（以字节为单位）。这三个字段仅在协商了 VIRTIO_SCSI_F_T10_PI 时存在。

设备可读部分的其余内容是数据输出缓冲区 `dataout`。

`sense` 及其后的字段始终是设备可写的。`sense_len` 表示实际写入感知缓冲区的字节数。

`residual` 表示读操作或写操作的残余长度，按“data_length - number_of_transferred_bytes”（数据长度减去已传输字节数）计算。对于双向命令，number_of_transferred_bytes 同时包含读取和写入的字节数。`residual` 小于 `datain` 的大小，表示 `dataout` 已全部处理；`residual` 大于 `datain` 的大小，表示 `dataout` 只处理了一部分，且 `datain` 完全未被处理。

若 `pi_bytesin` 非零，`pi_in` 字段包含读操作的输入保护信息。`pi_in` 仅在协商了 VIRTIO_SCSI_F_T10_PI 时存在[^fn3]。

设备可写部分的其余内容是数据输入缓冲区 `datain`。

(devicenormative:device-types-scsi-host-device-device-operation-device-operation-request-queues)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：请求队列

设备**必须**将 `status` 字节写为 {ref}`SAM <intro:sam>` 中定义的状态码。

设备**必须**将 `response` 字节写为下列值之一：

VIRTIO_SCSI_S_OK
: 请求已完成，且 `status` 字节中已填入 SCSI 状态码（不一定是“GOOD”）。

VIRTIO_SCSI_S_OVERRUN
: CDB 的内容（例如分配长度、参数长度或传输大小）所需的数据量超过了 datain 和 dataout 缓冲区中可用的数据量。

VIRTIO_SCSI_S_ABORTED
: 请求因 ABORT TASK 或 ABORT TASK SET 任务管理功能而被取消。

VIRTIO_SCSI_S_BAD_TARGET
: 由于 `lun` 所指示的目标不存在，请求从未被处理。

VIRTIO_SCSI_S_RESET
: 请求因总线或设备复位（包括任务管理功能引起的复位）而被取消。

VIRTIO_SCSI_S_TRANSPORT_FAILURE
: 请求因主机与目标之间的连接出现问题（链路断开）而失败。

VIRTIO_SCSI_S_TARGET_FAILURE
: 目标出现故障，同时告知驱动不要在其他路径上重试。

VIRTIO_SCSI_S_NEXUS_FAILURE
: nexus 出现故障，但在其他路径上重试可能得到不同的结果。

VIRTIO_SCSI_S_BUSY
: 请求失败，但在同一路径上重试很可能成功。

VIRTIO_SCSI_S_FAILURE
: 其他主机或驱动错误。特别地，若 `dataout` 和 `datain` 均不为空，且未协商 VIRTIO_SCSI_F_INOUT 特性，则该请求会被立即返回，其响应值为 VIRTIO_SCSI_S_FAILURE。

在 virtio-scsi 设备复位或被拔出之前，所有命令都必须完成。设备**可以**选择中止这些命令；若不中止，则**必须**选用 VIRTIO_SCSI_S_FAILURE 响应。

(drivernormative:device-types-scsi-host-device-device-operation-device-operation-request-queues)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：请求队列

`task_attr`、`prio` 和 `crn` **应当**为零。

收到 VIRTIO_SCSI_S_TARGET_FAILURE 响应后，驱动**不应当**在其他路径上重试该请求。

(sec:device-types-scsi-host-device-device-operation-device-operation-request-queues-legacy-interface-device-operation-request-queues)=
#### 传统接口：设备操作：请求队列

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_scsi_req_cmd 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-scsi-host-device-device-operation-device-operation-controlq)=
### 设备操作：controlq

controlq 用于其他 SCSI 传输操作。请求的格式如下：

```c
struct virtio_scsi_ctrl {
        le32 type;
/* ... */
        u8 response;
};

/* response values valid for all commands */
#define VIRTIO_SCSI_S_OK                       0
#define VIRTIO_SCSI_S_BAD_TARGET               3
#define VIRTIO_SCSI_S_BUSY                     5
#define VIRTIO_SCSI_S_TRANSPORT_FAILURE        6
#define VIRTIO_SCSI_S_TARGET_FAILURE           7
#define VIRTIO_SCSI_S_NEXUS_FAILURE            8
#define VIRTIO_SCSI_S_FAILURE                  9
#define VIRTIO_SCSI_S_INCORRECT_LUN            12
```

`type` 决定其余字段的含义。

定义了以下命令：

- 任务管理功能。

  ```c
  #define VIRTIO_SCSI_T_TMF                      0

  #define VIRTIO_SCSI_T_TMF_ABORT_TASK           0
  #define VIRTIO_SCSI_T_TMF_ABORT_TASK_SET       1
  #define VIRTIO_SCSI_T_TMF_CLEAR_ACA            2
  #define VIRTIO_SCSI_T_TMF_CLEAR_TASK_SET       3
  #define VIRTIO_SCSI_T_TMF_I_T_NEXUS_RESET      4
  #define VIRTIO_SCSI_T_TMF_LOGICAL_UNIT_RESET   5
  #define VIRTIO_SCSI_T_TMF_QUERY_TASK           6
  #define VIRTIO_SCSI_T_TMF_QUERY_TASK_SET       7

  struct virtio_scsi_ctrl_tmf {
          // Device-readable part
          le32 type;
          le32 subtype;
          u8   lun[8];
          le64 id;
          // Device-writable part
          u8   response;
  };

  /* command-specific response values */
  #define VIRTIO_SCSI_S_FUNCTION_COMPLETE        0
  #define VIRTIO_SCSI_S_FUNCTION_SUCCEEDED       10
  #define VIRTIO_SCSI_S_FUNCTION_REJECTED        11
  ```

    `type` 为 VIRTIO_SCSI_T_TMF；`subtype` 指明具体的任务管理功能。除 `response` 之外，所有字段均由驱动填写。

    与所请求的 TMF 无关的其他字段会被忽略，但仍然存在。`lun` 的格式与请求队列中规定的格式相同；当任务管理功能针对整个 I_T nexus 时，单级 LUN 被忽略。在适用的情况下，`id` 的值会与在请求队列上传递过的 id 值进行匹配。

    任务管理功能的结果由设备写入 `response`。命令专属的响应值与 {ref}`SAM <intro:sam>` 中定义的响应值一一对应。

    任务管理功能可能影响请求队列中尚未完成的命令的响应值。例如，设备收到“logical unit reset”或“I_T nexus reset”TMF 时，**必须**完成某个逻辑单元或目标上的所有活动命令（响应码可能为 VIRTIO_SCSI_S_RESET）。类似地，设备收到“abort task”或“abort task set”TMF 时，**必须**完成所选中的命令（响应码可能为 VIRTIO_SCSI_S_ABORTED）。这些影响**必须**在 TMF 本身成功完成之前生效，并且设备**必须**适当地使用内存屏障，以确保驱动按正确的顺序看到这些写入。

- 异步通知查询。

  ```c
  #define VIRTIO_SCSI_T_AN_QUERY                    1

  struct virtio_scsi_ctrl_an {
      // Device-readable part
      le32 type;
      u8   lun[8];
      le32 event_requested;
      // Device-writable part
      le32 event_actual;
      u8   response;
  };

  #define VIRTIO_SCSI_EVT_ASYNC_OPERATIONAL_CHANGE  2
  #define VIRTIO_SCSI_EVT_ASYNC_POWER_MGMT          4
  #define VIRTIO_SCSI_EVT_ASYNC_EXTERNAL_REQUEST    8
  #define VIRTIO_SCSI_EVT_ASYNC_MEDIA_CHANGE        16
  #define VIRTIO_SCSI_EVT_ASYNC_MULTI_HOST          32
  #define VIRTIO_SCSI_EVT_ASYNC_DEVICE_BUSY         64
  ```

    驱动通过发送此命令，询问设备给定的 LUN 能够报告哪些事件，参见 {ref}`SCSI MMC <intro:scsi-mmc>` 第 6.6 节和 A.6 节。驱动将自己感兴趣的事件写入 `event_requested`；设备将自己支持的事件写入 `event_actual` 作为响应。

    `type` 为 VIRTIO_SCSI_T_AN_QUERY。`lun` 和 `event_requested` 由驱动写入，`event_actual` 和 `response` 字段由设备写入。

    `response` 字节没有定义命令专属的取值。

- 异步通知订阅。

  ```c
  #define VIRTIO_SCSI_T_AN_SUBSCRIBE                2

  struct virtio_scsi_ctrl_an {
          // Device-readable part
          le32 type;
          u8   lun[8];
          le32 event_requested;
          // Device-writable part
          le32 event_actual;
          u8   response;
  };
  ```

    驱动通过发送此命令，要求指定的 LUN 报告其物理接口上的事件，同样参见 {ref}`SCSI MMC <intro:scsi-mmc>`。驱动将自己感兴趣的事件写入 `event_requested`；设备将自己支持的事件写入 `event_actual` 作为响应。

    事件类型与异步通知查询消息相同。

    `type` 为 VIRTIO_SCSI_T_AN_SUBSCRIBE。`lun` 和 `event_requested` 由驱动写入，`event_actual` 和 `response` 由设备写入。

    响应字节没有定义命令专属的取值。

(sec:device-types-scsi-host-device-device-operation-device-operation-controlq-legacy-interface-device-operation-controlq)=
#### 传统接口：设备操作：controlq

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_scsi_ctrl、struct virtio_scsi_ctrl_tmf、struct virtio_scsi_ctrl_an 和 struct virtio_scsi_ctrl_an 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。[^tn-ctrl-an]

(sec:device-types-scsi-host-device-device-operation-device-operation-eventq)=
### 设备操作：eventq

驱动填充 eventq，供设备报告与其所连接的逻辑单元有关的信息。一般而言，设备不会为应对 eventq 为空的情况而将事件排队；如果找不到就绪的缓冲区，设备最终会丢弃事件。不过，在为大量 LUN 报告事件时（例如整个目标消失时），设备可以对事件进行节流，以免丢弃事件。因此，在事件队列中放置 10 到 15 个缓冲区就足够了。

设备在 eventq 上返回的缓冲区，在本节其余部分中称为“事件”。事件的格式如下：

```c
#define VIRTIO_SCSI_T_EVENTS_MISSED   0x80000000

struct virtio_scsi_event {
        // Device-writable part
        le32 event;
        u8  lun[8];
        le32 reason;
};
```

设备通过置位 `event` 的第 31 位，报告因缺少缓冲区而丢失了事件。

`reason` 的含义取决于 `event` 的内容。定义了以下事件：

- 无事件。

  ```c
  #define VIRTIO_SCSI_T_NO_EVENT         0
  ```

    该事件在以下情况下触发：

  - 当设备在 eventq 中发现某个缓冲区短于配置字段所指示的长度时，设备**可以**立即使用该缓冲区，并在 `event` 中填入此占位值。编写良好的驱动永远不会遇到这种情况。

  - 事件被丢弃时，设备**可以**在驱动提供可用缓冲区后立即发出该事件，以请求驱动采取行动。当然，在这种情况下，该事件会带有 VIRTIO_SCSI_T_EVENTS_MISSED 标志。

- 传输复位

  ```c
  #define VIRTIO_SCSI_T_TRANSPORT_RESET  1

  #define VIRTIO_SCSI_EVT_RESET_HARD         0
  #define VIRTIO_SCSI_EVT_RESET_RESCAN       1
  #define VIRTIO_SCSI_EVT_RESET_REMOVED      2
  ```

  设备通过发送该事件，表示目标上的某个逻辑单元已被复位，包括总线上有新设备出现或消失的情况。所有字段均由设备填写。`event` 设为 VIRTIO_SCSI_T_TRANSPORT_RESET。`lun` 寻址 SCSI 主机中的某个逻辑单元。

  `reason` 取上面三个宏定义中的一个值：

  VIRTIO_SCSI_EVT_RESET_REMOVED
  : （“LUN/目标已移除”）用于目标或逻辑单元已无法再接收命令的情况。

  VIRTIO_SCSI_EVT_RESET_HARD
  : （“LUN 硬复位”）用于逻辑单元已被复位、但仍然存在的情况。

  VIRTIO_SCSI_EVT_RESET_RESCAN
  : （“重新扫描 LUN/目标”）用于目标或逻辑单元刚刚出现在设备上的情况。

  协商了 VIRTIO_SCSI_F_HOTPLUG 特性后，可能发生“移除”和“重新扫描”事件。如果这些事件是针对 LUN 0 发送的，则它们**可以**作用于整个目标。驱动可以要求发起方重新扫描该目标，以检测这种情况。

  这些事件也会通过感知码（sense code）报告（这显然不适用于新出现的总线或目标，因为应用从未发现过它们）：

  - “LUN/目标已移除”对应感知键 ILLEGAL REQUEST、asc 0x25、ascq 0x00（LOGICAL UNIT NOT SUPPORTED）

  - “LUN 硬复位”对应感知键 UNIT ATTENTION、asc 0x29（POWER ON, RESET OR BUS DEVICE RESET OCCURRED）

  - “重新扫描 LUN/目标”对应感知键 UNIT ATTENTION、asc 0x3f、ascq 0x0e（REPORTED LUNS DATA HAS CHANGED）

  检测传输复位的首选方式始终是使用事件，因为只有当驱动向逻辑单元或目标发送 SCSI 命令时，驱动才能看到感知码。不过，在事件被丢弃的情况下，如果驱动要求发起方重新扫描 SCSI 总线，发起方仍能与控制器的实际状态同步。在重新扫描期间，发起方能够观察到上述感知码，并会像驱动收到了相应事件一样处理它们。

- 异步通知

  ```c
  #define VIRTIO_SCSI_T_ASYNC_NOTIFY     2
  ```

    设备通过发送该事件，表示某个物理接口上触发了异步事件。

    所有字段均由设备写入。`event` 设为 VIRTIO_SCSI_T_ASYNC_NOTIFY。`lun` 寻址 SCSI 主机中的某个逻辑单元。`reason` 是驱动通过“异步通知订阅”命令所订阅事件的一个子集。

- LUN 参数变化

  ```c
  #define VIRTIO_SCSI_T_PARAM_CHANGE  3
  ```

    设备通过发送该事件，表示某个逻辑单元的配置参数（例如容量或缓存模式）发生了变化。`event` 设为 VIRTIO_SCSI_T_PARAM_CHANGE。`lun` 寻址 SCSI 主机中的某个逻辑单元。

    同一事件**应当**同时以 unit attention 条件的形式报告。`reason` 包含附加感知码（asc）和附加感知码限定符（ascq），分别位于第 0–7 位和第 8–15 位。

  ::::{note}
  例如，容量变化会报告为 asc 0x2a、ascq 0x09（CAPACITY DATA HAS CHANGED）。
  ::::

    对于 MMC 设备（inquiry type 为 5），该事件与异步通知事件之间存在一定重叠，因此为简单起见，主机从不为 MMC 设备报告该事件。

(drivernormative:device-types-scsi-host-device-device-operation-device-operation-eventq)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：eventq

驱动**应当**使 eventq 中始终有缓冲区。这些缓冲区**必须**是设备可写的，长度**应当**至少为 `event_info_size` 字节，并且**必须**至少为 struct virtio_scsi_event 的大小。

若 `event` 的第 31 位被置位，驱动**应当**轮询各逻辑单元是否存在 unit attention 条件，和/或执行适合客户机操作系统的任意形式的总线扫描，并且**应当**使用 SCSI 命令手动轮询异步事件。

当收到针对 LUN 0、`reason` 为 VIRTIO_SCSI_EVT_RESET_REMOVED 或 VIRTIO_SCSI_EVT_RESET_RESCAN 的 VIRTIO_SCSI_T_TRANSPORT_RESET 消息时，驱动**应当**要求发起方重新扫描该目标，以检测整个目标出现或消失的情况。

(devicenormative:device-types-scsi-host-device-device-operation-device-operation-eventq)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：eventq

如果因缺少缓冲区而丢失了事件，设备**必须**置位 `event` 的第 31 位，并且**可以**使用 VIRTIO_SCSI_T_NO_EVENT 事件来报告这一情况。

除非协商了 VIRTIO_SCSI_F_HOTPLUG，否则设备**不得**发送 `reason` 为 VIRTIO_SCSI_EVT_RESET_REMOVED 或 VIRTIO_SCSI_EVT_RESET_RESCAN 的 VIRTIO_SCSI_T_TRANSPORT_RESET 消息。

设备**不得**为 MMC 设备报告 VIRTIO_SCSI_T_PARAM_CHANGE。

(sec:device-types-scsi-host-device-device-operation-device-operation-eventq-legacy-interface-device-operation-eventq)=
#### 传统接口：设备操作：eventq

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_scsi_event 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-scsi-host-device-legacy-interface-framing-requirements)=
### 传统接口：分帧要求

使用传统接口时，未协商 VIRTIO_F_ANY_LAYOUT 的过渡驱动**必须**为 `lun`、`id`、`task_attr`、`prio`、`crn` 和 `cdb` 字段使用单个描述符，并且**必须**为 `sense_len`、`residual`、`status_qualifier`、`status`、`response` 和 `sense` 字段也只使用单个描述符。

[^fn1]: 例如 INQUIRY 或 REPORT LUNS。

[^fn2]: 例如 I_T RESET。

[^fn3]: `pi_bytesout` 和 `pi_bytesin` 没有单独的残余长度。它可以根据 `residual` 字段、每个扇区的数据完整性信息大小，以及 `pi_out`、`pi_in`、`dataout` 和 `datain` 的大小计算得出。

[^tn-init-subject]: **译注**　原文将本节列入设备要求，第七章也将其列入设备一致性条款，但本节的三项要求均以驱动为主语。

[^tn-ctrl-an]: **译注**　原文在这里连续两次列出 `struct virtio_scsi_ctrl_an`。上文的异步通知查询和订阅命令使用相同的结构体名。

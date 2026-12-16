(sec:device-types-scsi-host-device)=
# SCSI 主机设备

virtio SCSI 主机设备把若干个虚拟逻辑单元（例如磁盘）归组在一起，并允许用 SCSI 协议与它们通信。设备的一个实例代表一台 SCSI 主机，上面挂着多个目标和 LUN。

virtio SCSI 设备处理两类请求：

- 面向某个逻辑单元的命令请求；

- 与逻辑单元、目标或命令相关的任务管理功能。

设备还能发出逻辑单元新增、移除的通知。把这些能力合在一起，就构成一套以 virtqueue 为传输媒介的 SCSI 传输协议。在这套协议中，virtio 驱动充当发起方（initiator），virtio SCSI 主机则提供一个或多个接收并处理请求的目标（target）。

本节沿用 {ref}`SAM <intro:sam>` 中的定义。

(sec:device-types-scsi-host-device-device-id)=
## 设备 ID

  8

(sec:device-types-scsi-host-device-virtqueues)=
## virtqueue

0
: controlq

1
: eventq

2... n
: request queues

(sec:device-types-scsi-host-device-feature-bits)=
## 特性位

VIRTIO_SCSI_F_INOUT (0)
: 单个请求中可以同时包含设备可读和设备可写的数据缓冲区。

VIRTIO_SCSI_F_HOTPLUG (1)
: 主机**应当**允许报告 SCSI 总线上 LUN 和目标的热插入、热拔除
      事件。客户机**应当**处理这些热插拔事件。

VIRTIO_SCSI_F_CHANGE (2)
: 主机会通过 VIRTIO_SCSI_T_PARAM_CHANGE 事件报告 LUN
      参数的变化，客户机**应当**处理。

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
: 设备提供的请求 virtqueue 总数。驱动**可以**只用 1 个请求队列，
      也可以用更多以获得更好的性能。

`seg_max`
: 一条命令中可以包含的最大分段数。双向命令可以包含 `seg_max` 个
      输入分段和 `seg_max` 个输出分段。

`max_sectors`
: 给驱动的提示，说明应使用的最大传输大小。

`cmd_per_lun`
: 告知驱动，对单个 LUN 最多可以发送多少条链接命令。

`event_info_size`
: 对于驱动放进 eventq 的缓冲区，设备最多会填充多少字节。该值由
      设备根据协商后的特性集合写入。

`sense_size`
: 设备会写入的感知数据（sense data）最大长度。默认值由设备写入，
      **必须**是 96，但驱动可以修改；设备复位后恢复为默认值。

`cdb_size`
: 驱动会写入的 CDB 最大长度。默认值由设备写入，**必须**是 32，
      驱动同样可以修改；设备复位后恢复为默认值。

`max_channel`、`max_target` 和 `max_lun`
: 驱动可以将它们用作提示，把主机上逻辑单元的扫描范围约束在
      小于或等于这些字段取值的通道号、目标号和逻辑单元号之内。
      `max_channel` **应当**为零，`max_target` **应当**小于或等于 255，
      `max_lun` **应当**小于或等于 16383。

(drivernormative:device-types-scsi-host-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备配置布局

除 `sense_size` 和 `cdb_size` 之外，驱动**不得**写设备配置字段。

对单个 LUN，驱动发送的链接命令**不得**超过 `cmd_per_lun` 条，也**不得**超过该 virtqueue 的长度。

(devicenormative:device-types-scsi-host-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备配置布局

复位时，设备**必须**把 `sense_size` 设为 96，把 `cdb_size` 设为 32。

(sec:device-types-scsi-host-device-device-configuration-layout-legacy-interface-device-configuration-layout)=
### 传统接口：设备配置布局

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_scsi_config 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(devicenormative:device-types-scsi-host-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：设备初始化

初始化时，驱动**应当**先发现设备的各个 virtqueue。

如果驱动要用 eventq，**应当**在 eventq 中至少放一个缓冲区。

驱动**可以**立刻发出请求[^fn1]或任务管理功能[^fn2]。

(sec:device-types-scsi-host-device-device-operation)=
## 设备操作

设备操作就是驱动请求队列、控制队列和事件队列。

(sec:device-types-scsi-host-device-device-operation-legacy-interface-device-operation)=
### 传统接口：设备操作

使用传统接口时，驱动**应当**忽略已用长度值。

::::{note}
过去有些设备会把描述符总长度、或设备可写缓冲区的总长度写在那里，哪怕实际只写了一部分。
::::

(sec:device-types-scsi-host-device-device-operation-device-operation-request-queues)=
### 设备操作：请求队列

驱动把请求排入任意一个请求队列，设备就在同一个队列上取用。放在不同队列上的命令之间没有顺序约束，因此严格的请求顺序要由驱动自己保证。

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

`lun` 用于寻址 REPORT LUNS 这个众所周知的逻辑单元，或者 virtio-scsi 设备 SCSI 域中的某个目标和逻辑单元。用于寻址 REPORT LUNS 逻辑单元时，`lun` 为 0xC1、0x01 再加六个零字节。virtio-scsi 设备**应当**实现 REPORT LUNS 这个众所周知的逻辑单元。

用于寻址目标和逻辑单元时，`lun` 唯一支持的格式是：第一个字节为 1，第二个字节为目标号，第三、四个字节表示单级 LUN 结构，后面跟着四个零字节。按这种表示方式，一个 virtio-scsi 设备最多可服务 256 个目标、每个目标 16384 个 LUN。设备**可以**再支持在第三、四个字节中放众所周知的逻辑单元。

`id` 是命令标识符（“tag”）。

`task_attr` 按上表定义任务属性，但设备**可以**把所有任务属性都映射为 SIMPLE。有些命令被 SCSI 标准定义为“隐式队首”（implicit head of queue）；对这类命令，所有任务属性也**可以**映射为 HEAD OF QUEUE。如果命令带有隐式的 HEAD OF QUEUE 属性，驱动和应用**不应当**以 ORDERED 任务属性发送它，因为 ORDERED 是否被遵守取决于厂商。

`crn` 也可以由客户端提供，但一般都期望是 0。协议定义的最大 CRN 为 255，因为 CRN 存放在 8 位整数里。

CDB 放在 `cdb` 中，其长度 `cdb_size` 取自配置空间。

以上字段的定义都见 {ref}`SAM <intro:sam>`，且始终是设备可读的。

`pi_bytesout` 决定 `pi_out` 字段的字节数。非零时，`pi_out` 中存放写操作的发出方向保护信息。`pi_bytesin` 决定设备可写段中 `pi_in` 字段的字节数。这三个字段只有在协商了 VIRTIO_SCSI_F_T10_PI 时才存在。

设备可读部分的其余内容是数据输出缓冲区 `dataout`。

`sense` 及其后各字段始终是设备可写的。`sense_len` 表示实际写入感知缓冲区的字节数。

`residual` 表示残余长度，按“数据长度 - 已传输字节数”计算，适用于读或写操作。对双向命令，已传输字节数包含读和写的字节。`residual` 小于 `datain` 的大小，说明 `dataout` 已全部处理完；`residual` 大于 `datain` 的大小，说明 `dataout` 只处理了一部分，而 `datain` 完全没处理。

若 `pi_bytesin` 非零，`pi_in` 中存放读操作的接收方向保护信息。`pi_in` 只有在协商了 VIRTIO_SCSI_F_T10_PI 时才存在[^fn3]。

设备可写部分的其余内容是数据输入缓冲区 `datain`。

(devicenormative:device-types-scsi-host-device-device-operation-device-operation-request-queues)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：请求队列

设备**必须**按 {ref}`SAM <intro:sam>` 中定义的 SCSI 状态码写入 `status` 字节。

设备**必须**把 `response` 字节写成下列之一：

VIRTIO_SCSI_S_OK
: 请求已完成，且 `status` 字节中填入了 SCSI 状态码（不必是
    “GOOD”）。

VIRTIO_SCSI_S_OVERRUN
: CDB 的内容（例如分配长度、参数长度或传输大小）所需的数据，
    超出了 datain 和 dataout 缓冲区所能提供的量。

VIRTIO_SCSI_S_ABORTED
: 请求因 ABORT TASK 或 ABORT TASK SET 任务管理功能而被取消。

VIRTIO_SCSI_S_BAD_TARGET
: `lun` 所指的目标不存在，请求从未被处理。

VIRTIO_SCSI_S_RESET
: 请求因总线或设备复位（含任务管理功能）而被取消。

VIRTIO_SCSI_S_TRANSPORT_FAILURE
: 请求因主机与目标之间连接出现问题（链路中断）而失败。

VIRTIO_SCSI_S_TARGET_FAILURE
: 目标本身出了故障，并告知驱动不要换路径重试。

VIRTIO_SCSI_S_NEXUS_FAILURE
: nexus 出了故障，但换路径重试可能得到不同结果。

VIRTIO_SCSI_S_BUSY
: 请求失败，但同一路径重试很可能成功。

VIRTIO_SCSI_S_FAILURE
: 其他主机或驱动错误。具体来说，若 `dataout` 和 `datain`
    都不为空，而未协商 VIRTIO_SCSI_F_INOUT 特性，该请求会立即
    返回，response 等于 VIRTIO_SCSI_S_FAILURE。

virtio-scsi 设备被复位或拔出之前，所有命令都必须完成。设备**可以**选择中止它们；若不中止，就**必须**采用 VIRTIO_SCSI_S_FAILURE 这一响应。

(drivernormative:device-types-scsi-host-device-device-operation-device-operation-request-queues)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：请求队列

`task_attr`、`prio` 和 `crn` **应当**为零。

收到 VIRTIO_SCSI_S_TARGET_FAILURE 响应后，驱动**不应当**换路径重试该请求。

(sec:device-types-scsi-host-device-device-operation-device-operation-request-queues-legacy-interface-device-operation-request-queues)=
#### 传统接口：设备操作：请求队列

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_scsi_req_cmd 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-scsi-host-device-device-operation-device-operation-controlq)=
### 设备操作：controlq

controlq 用于其他 SCSI 传输操作。请求的格式如下：

escapechar=$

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

    `type` 为 VIRTIO_SCSI_T_TMF，`subtype` 指明是哪个任务管理功能。
    除 `response` 之外的字段都由驱动填写。

    对所请求的 TMF 无关的其他字段会被忽略，但仍然存在。`lun`
    的格式与请求队列中相同；当任务管理功能针对整个 I_T nexus 时，
    单级 LUN 被忽略。在相关的情况下，`id` 的取值会与请求队列上
    传过的 id 值进行比对。

    任务管理功能的结果由设备写入 `response`。这些命令专属的响应值
    与 {ref}`SAM <intro:sam>` 中定义的响应值一一对应。

    任务管理功能会影响请求队列中尚未完成命令的响应值。例如，设备
    收到“logical unit reset”或“I_T nexus reset”TMF 时，**必须**让
    某个逻辑单元或目标上所有活动命令完成（响应码可能是
    VIRTIO_SCSI_S_RESET）。同样，收到“abort task”或“abort task set”
    TMF 时，设备**必须**让被选中的命令完成（响应码可能是
    VIRTIO_SCSI_S_ABORTED）。这些影响**必须**在 TMF 本身成功完成
    之前生效，而且设备**必须**恰当使用内存屏障，确保驱动以正确的
    顺序看到这些写入。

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

    驱动发送这条命令，询问设备该 LUN 能够报告哪些事件，具体见
    {ref}`SCSI MMC <intro:scsi-mmc>` 第 6.6 节和 A.6 节。驱动把
    自己关心的事件写入 `event_requested`，设备把自己支持的事件
    写入 `event_actual` 作为回应。

    `type` 为 VIRTIO_SCSI_T_AN_QUERY。`lun` 和 `event_requested`
    由驱动写入，`event_actual` 和 `response` 由设备写入。

    `response` 字节没有定义命令专属取值。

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

    驱动发送这条命令，要求指定的 LUN 报告其物理接口上的事件，
    同样依据 {ref}`SCSI MMC <intro:scsi-mmc>`。驱动把自己关心的事件
    写入 `event_requested`，设备把自己支持的事件写入 `event_actual`
    作为回应。

    事件类型与异步通知查询消息相同。

    `type` 为 VIRTIO_SCSI_T_AN_SUBSCRIBE。`lun` 和 `event_requested`
    由驱动写入，`event_actual` 和 `response` 由设备写入。

    响应字节没有定义命令专属取值。

(sec:device-types-scsi-host-device-device-operation-device-operation-controlq-legacy-interface-device-operation-controlq)=
#### 传统接口：设备操作：controlq

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_scsi_ctrl、struct virtio_scsi_ctrl_tmf、struct virtio_scsi_ctrl_an 和 struct virtio_scsi_ctrl_an 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-scsi-host-device-device-operation-device-operation-eventq)=
### 设备操作：eventq

驱动填充 eventq，供设备报告挂在它上面的逻辑单元的信息。一般说来，设备不会为了应对 eventq 为空而把事件排队，一旦发现没有现成缓冲区，就会丢弃事件。不过在报告大量 LUN 的事件时（例如整个目标消失），设备可以对事件加以节制，以免丢弃。因此，在事件队列上放 10 到 15 个缓冲区就足够了。

设备在 eventq 上归还的缓冲区，本节余下部分称为“事件”。事件的格式如下：

```c
#define VIRTIO_SCSI_T_EVENTS_MISSED   0x80000000

struct virtio_scsi_event {
        // Device-writable part
        le32 event;
        u8  lun[8];
        le32 reason;
};
```

设备在 `event` 中置起第 31 位，表示因缺少缓冲区而丢失了事件。

`reason` 的含义取决于 `event` 的内容。定义了以下事件：

- 无事件。

  ```c
  #define VIRTIO_SCSI_T_NO_EVENT         0
  ```

    该事件在下列情况下发出：

  - 设备在 eventq 中发现某个缓冲区短于配置字段所指的长度时，
        **可以**立即使用它，并在这个 `event` 中填入该占位值。
        写得好的驱动永远不会遇到这种情况。

  - 事件被丢弃时，设备**可以**在驱动一放出缓冲区时就发出该事件，
        以此请求驱动采取行动。这种情况下，该事件自然会带上
        VIRTIO_SCSI_T_EVENTS_MISSED 标志。

- 传输复位

  ```c
  #define VIRTIO_SCSI_T_TRANSPORT_RESET  1

  #define VIRTIO_SCSI_EVT_RESET_HARD         0
  #define VIRTIO_SCSI_EVT_RESET_RESCAN       1
  #define VIRTIO_SCSI_EVT_RESET_REMOVED      2
  ```

    设备发出该事件，表示目标上的某个逻辑单元被复位了，也包括总线上
    有新设备出现或消失的情况。所有字段都由设备填写。`event` 置为
    VIRTIO_SCSI_T_TRANSPORT_RESET。`lun` 寻址 SCSI 主机中的某个
    逻辑单元。

    `reason` 取上面三个 \#define 值之一：

  VIRTIO_SCSI_EVT_RESET_REMOVED
  : （“LUN/目标已移除”）用于目标或逻辑单元已无法再接收
        命令的情况。

  VIRTIO_SCSI_EVT_RESET_HARD
  : （“LUN 硬复位”）用于逻辑单元被复位、但仍然存在的情况。

  VIRTIO_SCSI_EVT_RESET_RESCAN
  : （“重新扫描 LUN/目标”）用于目标或逻辑单元刚刚出现
        在设备上的情况。

    协商了 VIRTIO_SCSI_F_HOTPLUG 特性时，才可能出现“removed”和
    “rescan”事件；针对 LUN 0 发出时，它们**可以**作用于整个目标，
    这样驱动就可以让发起方重新扫描目标来发现变化。

    这些事件也会通过感知码（sense code）报告（这条显然不适用于
    新出现的总线或目标，因为应用从未发现过它们）：

  - “LUN/目标已移除”对应感知键 ILLEGAL REQUEST、asc 0x25、
        ascq 0x00（LOGICAL UNIT NOT SUPPORTED）

  - “LUN 硬复位”对应感知键 UNIT ATTENTION、asc 0x29
        （POWER ON, RESET OR BUS DEVICE RESET OCCURRED）

  - “重新扫描 LUN/目标”对应感知键 UNIT ATTENTION、asc 0x3f、
        ascq 0x0e（REPORTED LUNS DATA HAS CHANGED）

    检测传输复位，首选方式始终是用事件，因为感知码只有驱动向逻辑单元
    或目标发送 SCSI 命令时才能看到。不过万一事件丢失，只要驱动让发起方
    重新扫描 SCSI 总线，发起方仍能与控制器的实际状态同步。重新扫描期间，
    发起方就能看到上述感知码，并像驱动收到对应事件那样处理它们。

- 异步通知

  ```c
  #define VIRTIO_SCSI_T_ASYNC_NOTIFY     2
  ```

    设备发出该事件，表示某个物理接口上触发了异步事件。

    所有字段都由设备填写。`event` 置为 VIRTIO_SCSI_T_ASYNC_NOTIFY。
    `lun` 寻址 SCSI 主机中的某个逻辑单元。`reason` 是驱动通过
    “异步通知订阅”命令订阅的事件的一个子集。

- LUN 参数变化

  ```c
  #define VIRTIO_SCSI_T_PARAM_CHANGE  3
  ```

    设备发出该事件，表示某个逻辑单元的配置参数发生变化，
    例如容量或缓存模式。`event` 置为 VIRTIO_SCSI_T_PARAM_CHANGE。
    `lun` 寻址 SCSI 主机中的某个逻辑单元。

    同一件事**应当**也以 unit attention 条件的形式报告。`reason`
    中分别是附加感知码（asc）和附加感知码限定符（ascq），
    位于第 0–7 位和第 8–15 位。

  ::::{note}
  例如容量变化会报告为 asc 0x2a、ascq 0x09
    （CAPACITY DATA HAS CHANGED）。
  ::::

    对于 MMC 设备（inquiry type 为 5），该事件与异步通知事件会有
    一些重叠，因此为简单起见，主机对 MMC 设备从不报告该事件。

(drivernormative:device-types-scsi-host-device-device-operation-device-operation-eventq)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：eventq

驱动**应当**让 eventq 中始终有缓冲区。这些缓冲区**必须**是设备可写的，长度**应当**至少为 `event_info_size` 字节，且**必须**至少有 struct virtio_scsi_event 那么大。

若 `event` 的第 31 位置起，驱动**应当**轮询各逻辑单元是否有 unit attention 条件，并/或按客户机操作系统的习惯做一次适当的总线扫描，还**应当**用 SCSI 命令手工轮询异步事件。

当收到 `reason` 为 VIRTIO_SCSI_EVT_RESET_REMOVED 或 VIRTIO_SCSI_EVT_RESET_RESCAN、且针对 LUN 0 的 VIRTIO_SCSI_T_TRANSPORT_RESET 消息时，驱动**应当**让发起方重新扫描该目标，以发现整个目标出现或消失的情形。

(devicenormative:device-types-scsi-host-device-device-operation-device-operation-eventq)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：eventq

如果因缺少缓冲区而丢失了事件，设备**必须**在 `event` 中置起第 31 位，并且**可以**用一个 VIRTIO_SCSI_T_NO_EVENT 事件来报告这一点。

除非协商了 VIRTIO_SCSI_F_HOTPLUG，设备**不得**发送 `reason` 为 VIRTIO_SCSI_EVT_RESET_REMOVED 或 VIRTIO_SCSI_EVT_RESET_RESCAN 的 VIRTIO_SCSI_T_TRANSPORT_RESET 消息。

设备**不得**对 MMC 设备报告 VIRTIO_SCSI_T_PARAM_CHANGE。

(sec:device-types-scsi-host-device-device-operation-device-operation-eventq-legacy-interface-device-operation-eventq)=
#### 传统接口：设备操作：eventq

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_scsi_event 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-scsi-host-device-legacy-interface-framing-requirements)=
### 传统接口：分帧要求

使用传统接口时，没有协商 VIRTIO_F_ANY_LAYOUT 的过渡驱动，对 `lun`、`id`、`task_attr`、`prio`、`crn` 和 `cdb` 字段**必须**只用一个描述符，对 `sense_len`、`residual`、`status_qualifier`、`status`、`response` 和 `sense` 字段也**必须**只用一个描述符。

[^fn1]: 例如 INQUIRY 或 REPORT LUNS。

[^fn2]: 例如 I_T RESET。

[^fn3]: `pi_bytesout` 和 `pi_bytesin` 没有单独的残余长度。它可以由
      `residual` 字段、每扇区数据完整性信息的大小，以及 `pi_out`、
      `pi_in`、`dataout`、`datain` 的大小算出。
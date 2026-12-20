(sec:device-types-rtc-device)=
# RTC 设备

RTC（实时时钟）设备提供当前时间信息。设备可以提供不同的时钟，例如采用 UTC 或 TAI 时间标准的时钟，或表示自过去某个历元以来所经过物理时间的时钟。驱动可以用简单的方法或更精确的方法读取这些时钟。驱动还可以选择设置闹钟（alarm）。

(sec:device-types-rtc-device-device-id)=
## 设备 ID

17

(sec:device-types-rtc-device-virtqueues)=
## virtqueue

0
: requestq

1
: alarmq

驱动将请求放入 requestq。

设备通过 alarmq 通知驱动闹钟到期。仅当协商了 VIRTIO_RTC_F_ALARM 时，alarmq 才存在。

(sec:device-types-rtc-device-feature-bits)=
## 特性位

VIRTIO_RTC_F_ALARM (0)
: 设备支持闹钟。

VIRTIO_RTC_F_ALARM 决定设备是否支持为其中某些时钟设置闹钟。

(devicenormative:device-types-rtc-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：特性位

若设备能够为其任一时钟设置闹钟，设备**应当**提供 VIRTIO_RTC_F_ALARM。

(sec:device-types-rtc-device-device-configuration-layout)=
## 设备配置布局

目前尚未定义。

(sec:device-types-rtc-device-device-initialization)=
## 设备初始化

时钟集合由设备确定。设备提供零个或多个时钟。

(sec:device-types-rtc-device-device-operation)=
## 设备操作

驱动在 requestq 中提供一个可用请求。设备填写响应，然后使用该缓冲区。requestq 使用公共的请求头和响应头。

```c
/* common request header */
struct virtio_rtc_req_head {
        le16 msg_type;
        u8 reserved[6];
};

/* common response header */
struct virtio_rtc_resp_head {
        u8 status;
        u8 reserved[7];
};
```

`msg_type` 字段标识消息类型。

`status` 字段表示设备是否成功执行了请求。设备将 `status` 字段设为下列值之一：

```c
#define VIRTIO_RTC_S_OK         0
#define VIRTIO_RTC_S_EOPNOTSUPP 2
#define VIRTIO_RTC_S_ENODEV     3
#define VIRTIO_RTC_S_EINVAL     4
#define VIRTIO_RTC_S_EIO        5
```

VIRTIO_RTC_S_OK 表示设备成功执行了请求。若驱动只按照自己探测到的设备能力发出请求，则无错误的设备总是将状态设为 VIRTIO_RTC_S_OK。

若 `status` 不是 VIRTIO_RTC_S_OK，响应中其他字段的值是未定义的。

VIRTIO_RTC_S_EOPNOTSUPP 表示由于实现上的限制，设备无法执行该特定请求。对于 `msg_type` 或 `hw_counter` 字段取值未知的请求，设备也返回状态 VIRTIO_RTC_S_EOPNOTSUPP。

VIRTIO_RTC_S_ENODEV 表示请求中提供的 `clock_id` 字段值不标识任何时钟。

VIRTIO_RTC_S_EINVAL 表示出现下列一种或多种情况：

- 驱动请求中的取值是本规范所不允许的。

- 设备只读缓冲区太小，容纳不下该请求。

- 设备只写缓冲区太小，容纳不下该响应。

VIRTIO_RTC_S_EIO 表示设备因某个错误而未执行请求，且该错误并非由驱动的非法输入引起。

所有 `reserved` 字段都写为零。

特性协商完成之后，直到设备复位之前，时钟集合不会变化。设备复位时，时钟集合也不应变化（与已协商的特性类似）。时钟标识符是从零开始的连续索引。在请求结构和通知结构中，所有名为 `clock_id` 的字段都存放时钟标识符。

(drivernormative:device-types-rtc-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

驱动**必须**仅在 `status` 为 VIRTIO_RTC_S_OK 时，才解读响应中除 `struct virtio_rtc_resp_head` 的 `status` 字段以外的其他字段。

驱动**必须**将设备可读缓冲区中的 *reserved* 字段置零。

驱动**不得**在设备可读缓冲区的 *flags* 字段中设置已协商特性所不允许的位。

驱动**不得**解读设备可写缓冲区中的 *reserved* 字段。

对于设备可写缓冲区中的 *flags* 字段，驱动**必须**只解读已协商特性所允许的那些位。

驱动**必须**在设备可写的 requestq 缓冲区中为响应分配足够的空间。

(devicenormative:device-types-rtc-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

对于 `struct virtio_rtc_resp_head`，若设备成功执行了请求，设备**必须**将 `status` 字段设为 VIRTIO_RTC_S_OK。

对于 `struct virtio_rtc_resp_head`，若设备未能成功执行请求，设备**必须**将 `status` 字段设为 VIRTIO_RTC_S_OK 以外的状态。

对于 `struct virtio_rtc_resp_head`，若设备由于实现上的限制而无法执行该特定请求，设备**必须**将 `status` 字段设为 VIRTIO_RTC_S_EOPNOTSUPP。

对于 `struct virtio_rtc_resp_head`，若请求的 `msg_type` 字段值未在本规范中描述，设备**必须**将 `status` 字段设为 VIRTIO_RTC_S_EOPNOTSUPP。

对于 `struct virtio_rtc_resp_head`，若请求的 `hw_counter` 字段值既未在本规范中描述，也不为实现以其他方式所知，设备**必须**将 `status` 字段设为 VIRTIO_RTC_S_EOPNOTSUPP。

对于 `struct virtio_rtc_resp_head`，若请求中提供的 `clock_id` 字段值不标识任何时钟，设备**必须**将 `status` 字段设为 VIRTIO_RTC_S_ENODEV。

对于 `struct virtio_rtc_resp_head`，若请求取值与本规范不一致，且这种不一致不在规定状态 VIRTIO_RTC_S_EOPNOTSUPP 或 VIRTIO_RTC_S_ENODEV 的那些要求所描述的范围内，设备**必须**将 `status` 字段设为 VIRTIO_RTC_S_EINVAL。

对于 `struct virtio_rtc_resp_head`，若请求头通过 `msg_type` 字段指定的请求容纳不进设备只读缓冲区，设备**必须**将 `status` 字段设为 VIRTIO_RTC_S_EINVAL。

对于 `struct virtio_rtc_resp_head`，若请求头通过 `msg_type` 字段指定的响应容纳不进设备只写缓冲区，设备**必须**将 `status` 字段设为 VIRTIO_RTC_S_EINVAL，除非 `status` 字段本身也容纳不进设备只写缓冲区。

对于 `struct virtio_rtc_resp_head`，若 `status` 字段容纳不进设备只写缓冲区，设备**不得**设置 `status` 字段。

对于 `struct virtio_rtc_resp_head`，若本文档前面的要求都未规定其他 `status`，设备**必须**将 `status` 字段设为 VIRTIO_RTC_S_EIO。

若设备只读缓冲区大于请求头所指定请求的大小，设备**必须**忽略多出的空间。

若设备只写缓冲区大于与请求头对应的响应的大小，设备**必须**忽略多出的空间。

设备**必须**将设备可写缓冲区中的 *reserved* 字段置零。

设备**不得**在设备可写缓冲区的 *flags* 字段中设置已协商特性所不允许的位。

在设备保持活动状态（即 DRIVER_OK `device status` 位保持置位）的任何时段内，对于 VIRTIO_RTC_REQ_CFG、VIRTIO_RTC_REQ_CLOCK_CAP 或 VIRTIO_RTC_REQ_CROSS_CAP 类型的任一特定请求，设备**必须**对其每次重复都给出相同的响应。

只要设备的已协商特性集合相同，对于 VIRTIO_RTC_REQ_CFG、VIRTIO_RTC_REQ_CLOCK_CAP 或 VIRTIO_RTC_REQ_CROSS_CAP 类型的任一特定请求，无论中间是否发生过设备复位，设备都**应当**对其每次重复给出相同的响应。[^fn1]

设备**必须**使用小于时钟数量的非负整数作为时钟标识符。

(sec:device-types-rtc-device-device-operation-common-definitions)=
### 通用定义

本节给出一些通用定义。

(sec:device-types-rtc-device-device-operation-common-definitions-clock-types)=
#### 时钟类型

定义了以下时钟类型：

```c
#define VIRTIO_RTC_CLOCK_UTC                    0
#define VIRTIO_RTC_CLOCK_TAI                    1
#define VIRTIO_RTC_CLOCK_MONOTONIC              2
#define VIRTIO_RTC_CLOCK_UTC_SMEARED            3
#define VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED      4
```

VIRTIO_RTC_CLOCK_UTC
: 使用 UTC（协调世界时）时间标准。该时钟以 1970 年 1 月 1 日 00:00 UTC 为历元，这与 *Unix 时间* 的历元相同。该时钟自历元起的秒数与 UTC 时间的关系按 {ref}`EPOCH <intro:epoch>` 的定义确定。

          该时钟遵循标准机构公布的正闰秒和负闰秒。在闰秒开始时，时钟相应地跳变。

VIRTIO_RTC_CLOCK_TAI
: 使用 TAI（国际原子时）时间标准。该时钟以 1970 年 1 月 1 日 00:00 TAI 为历元。

VIRTIO_RTC_CLOCK_MONOTONIC
: 使用自某个未指定历元以来的单调物理时间（以 SI 秒及其细分单位计）。该历元位于设备复位之前或设备复位期间。

VIRTIO_RTC_CLOCK_UTC_SMEARED
: 通过在闰秒前后对时间进行涂抹（smearing）而偏离 UTC 标准，从而避免 UTC 闰秒引起的时钟跳变。除此之外，该时钟与 VIRTIO_RTC_CLOCK_UTC 类似。

VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED
: 该时钟或者

  - 通过在闰秒前后对时间进行涂抹而偏离 UTC 标准（类似于 VIRTIO_RTC_CLOCK_UTC_SMEARED），或者

  - 像 VIRTIO_RTC_CLOCK_UTC 那样在闰秒开始时跳变。

  VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 类型的时钟可以针对每个闰秒改变这一行为。

下文中，*类 UTC 时钟* 指 VIRTIO_RTC_CLOCK_UTC、VIRTIO_RTC_CLOCK_UTC_SMEARED 或 VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 类型的任何时钟。

将来可能会标准化更多的时钟类型。不建议使用实现专属的时钟类型定义，此类定义保留给实验性实现使用。实现专属定义使用 0xF0 到 0xFF 之间的 ID。

(sec:device-types-rtc-device-device-operation-common-definitions-smearing-variants)=
#### 涂抹变体

闰秒*涂抹变体*（smearing variant）描述在闰秒前后偏离 UTC 标准的方式。目前定义了以下涂抹变体：

```c
#define VIRTIO_RTC_SMEAR_UNSPECIFIED    0
#define VIRTIO_RTC_SMEAR_NOON_LINEAR    1
#define VIRTIO_RTC_SMEAR_UTC_SLS        2
```

VIRTIO_RTC_SMEAR_UNSPECIFIED
: 表示未规定在闰秒前后如何涂抹时间。

VIRTIO_RTC_SMEAR_NOON_LINEAR
: 规定从闰秒之前的正午到闰秒之后的正午进行线性涂抹。

VIRTIO_RTC_SMEAR_UTC_SLS
: 规定按照 {ref}`UTC-SLS <intro:utc-sls>` 提案进行线性涂抹。

VIRTIO_RTC_CLOCK_UTC_SMEARED 类型的时钟总是按照某一涂抹变体运行。涂抹变体在时钟的生命周期内不会改变。

对于 VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 类型的时钟，是否涂抹闰秒以及如何涂抹闰秒均未作规定。

将来可能会标准化更多的涂抹变体。不建议使用实现专属的涂抹变体定义，此类定义保留给实验性实现使用。实现专属定义使用大于或等于 0xF0 的 ID。

下文中，*闰秒涂抹时钟* 指下列任一时钟：

- 任何 VIRTIO_RTC_CLOCK_UTC_SMEARED 类型的时钟；

- 任何 VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 类型的时钟，在其正在涂抹某个闰秒的任何时刻。

(sec:device-types-rtc-device-device-operation-common-definitions-hardware-counters)=
#### 硬件计数器

规定了以下硬件计数器标识符：

```c
/* Arm Generic Timer Counter-timer Virtual Count Register (CNTVCT_EL0) */
#define VIRTIO_RTC_COUNTER_ARM_VCT      0
/* x86 Time-Stamp Counter */
#define VIRTIO_RTC_COUNTER_X86_TSC      1
/* Invalid */
#define VIRTIO_RTC_COUNTER_INVALID   0xFF
```

将来可能会标准化更多的硬件计数器标识符。不建议使用实现专属的硬件计数器标识符，此类标识符保留给实验性实现使用。实现专属的硬件计数器标识符取值在 0xF0 到 0xFE 之间。

(sec:device-types-rtc-device-device-operation-control-requests)=
### 控制请求

驱动通过*控制请求*获取设备能力信息。驱动将控制请求放入 requestq。

VIRTIO_RTC_REQ_CFG
: 探测时钟数量。

  ```c
  #define VIRTIO_RTC_REQ_CFG 0x1000 /* message type */

  struct virtio_rtc_req_cfg {
          struct virtio_rtc_req_head head;
          /* no request params */
  };

  struct virtio_rtc_resp_cfg {
          struct virtio_rtc_resp_head head;
          le16 num_clocks;
          u8 reserved[6];
  };
  ```

  `num_clocks` 字段给出时钟数量。设备提供零个或多个时钟。有效的时钟 ID 是小于 `num_clocks` 的值。

VIRTIO_RTC_REQ_CLOCK_CAP
: 探测由 `clock_id` 字段标识的时钟的能力。

  ```c
  #define VIRTIO_RTC_REQ_CLOCK_CAP 0x1001 /* message type */

  struct virtio_rtc_req_clock_cap {
          struct virtio_rtc_req_head head;
          le16 clock_id;
          u8 reserved[6];
  };

  struct virtio_rtc_resp_clock_cap {
          struct virtio_rtc_resp_head head;
          u8 type;
          u8 leap_second_smearing;
          u8 flags;
          u8 reserved[5];
  };
  ```

  `type` 字段标识时钟类型。对于某一时钟类型，设备提供零个或多个时钟。

  VIRTIO_RTC_CLOCK_UTC_SMEARED 类型的时钟通过 `leap_second_smearing` 字段指明*涂抹变体*。其他所有时钟都将 `leap_second_smearing` 设为 VIRTIO_RTC_SMEAR_UNSPECIFIED。

  `flags` 字段提供以下信息：

  ```c
  #define VIRTIO_RTC_FLAG_ALARM_CAP               (1 << 0)
  ```

  若协商了 VIRTIO_RTC_F_ALARM，VIRTIO_RTC_FLAG_ALARM_CAP 标志表示该时钟支持闹钟。

VIRTIO_RTC_REQ_CROSS_CAP
: 探测设备是否支持针对某一特定时钟与硬件计数器组合的交叉时间戳。

  ```c
  #define VIRTIO_RTC_REQ_CROSS_CAP 0x1002 /* message type */

  struct virtio_rtc_req_cross_cap {
          struct virtio_rtc_req_head head;
          le16 clock_id;
          u8 hw_counter;
          u8 reserved[5];
  };

  struct virtio_rtc_resp_cross_cap {
          struct virtio_rtc_resp_head head;
  #define VIRTIO_RTC_FLAG_CROSS_CAP       (1 << 0)
          u8 flags;
          u8 reserved[7];
  };
  ```

  `clock_id` 字段标识时钟，`hw_counter` 字段标识硬件计数器，二者共同指定要探测其交叉时间戳支持情况的组合。若该时钟对这一特定的时钟与硬件计数器组合支持交叉时间戳，设备在 `flags` 字段中设置 VIRTIO_RTC_FLAG_CROSS_CAP 标志，否则清除该标志。

(drivernormative:device-types-rtc-device-device-operation-control-requests)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：控制请求

对于 VIRTIO_RTC_REQ_CROSS_CAP，驱动**必须**将 `hw_counter` 设为本规范定义的某个硬件计数器标识符，或设为 0xF0 到 0xFE 之间的值。

(devicenormative:device-types-rtc-device-device-operation-control-requests)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：控制请求

对于任何 VIRTIO_RTC_CLOCK_UTC 类型的时钟，设备**必须**使用 UTC 时间标准（协调世界时）。

对于任何 VIRTIO_RTC_CLOCK_UTC_SMEARED 或 VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 类型的时钟，在下列要求未另作规定的范围内，设备**必须**使用 UTC 时间标准。

对于任何类 UTC 时钟，设备**必须**使用 1970 年 1 月 1 日 00:00 UTC 作为历元。

对于任何类 UTC 时钟，设备**必须**按照 {ref}`EPOCH <intro:epoch>` 计算自历元起的秒数。

对于任何 VIRTIO_RTC_CLOCK_UTC 类型的时钟，设备**必须**按照 UTC 时间标准应用正闰秒，即在闰秒开始时将时钟瞬时向后跳变 1 s。

对于任何 VIRTIO_RTC_CLOCK_UTC 类型的时钟，设备**必须**按照 UTC 时间标准应用负闰秒，即在闰秒开始时将时钟瞬时向前跳变 1 s。

对于任何闰秒涂抹时钟，设备**不得**因闰秒而使时钟跳变。

对于任何闰秒涂抹时钟，遇到正闰秒时，设备**必须**在包含该闰秒的那一天的部分时段和/或该闰秒之后那一天的部分时段内减慢时钟。

对于任何闰秒涂抹时钟，遇到负闰秒时，设备**必须**在包含该闰秒的那一天的部分时段和/或该闰秒之后那一天的部分时段内加快时钟。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_NOON_LINEAR 的时钟，遇到闰秒时，设备**必须**恰好在从闰秒之前的正午到闰秒之后的正午这段时间内改变时钟频率。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_NOON_LINEAR 的时钟，在因正闰秒而改变时钟频率期间，设备**必须**将时钟频率降低 1/86400。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_NOON_LINEAR 的时钟，在因负闰秒而改变时钟频率期间，设备**必须**将时钟频率提高 1/86400。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_UTC_SLS 的时钟，遇到闰秒时，设备**必须**恰好在包含该闰秒的那一天的最后 1000 秒内改变时钟频率。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_UTC_SLS 的时钟，在因正闰秒而改变时钟频率期间，设备**必须**将时钟频率降低 0.1%。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_UTC_SLS 的时钟，在因负闰秒而改变时钟频率期间，设备**必须**将时钟频率提高 0.1%。

对于任何 VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 类型的时钟，设备**可以**在闰秒的引入方式上偏离 UTC 标准。

对于任何 VIRTIO_RTC_CLOCK_TAI 类型的时钟，设备**必须**使用 TAI 时间标准（国际原子时）。

对于任何 VIRTIO_RTC_CLOCK_TAI 类型的时钟，设备**必须**使用 1970 年 1 月 1 日 00:00 TAI 作为历元。

对于任何 VIRTIO_RTC_CLOCK_MONOTONIC 类型的时钟，设备**必须**使用 SI 秒及其细分单位。

对于任何 VIRTIO_RTC_CLOCK_MONOTONIC 类型的时钟，设备**必须**使用设备复位之前或设备复位期间的某一时刻作为历元。

对于 VIRTIO_RTC_REQ_CLOCK_CAP，若时钟类型不是 VIRTIO_RTC_CLOCK_UTC_SMEARED，设备**必须**将 `leap_second_smearing` 字段设为 VIRTIO_RTC_SMEAR_UNSPECIFIED。

对于 VIRTIO_RTC_REQ_CLOCK_CAP，若时钟类型为 VIRTIO_RTC_CLOCK_UTC_SMEARED，设备**必须**将 `leap_second_smearing` 字段设为 VIRTIO_RTC_SMEAR_UNSPECIFIED、VIRTIO_RTC_SMEAR_NOON_LINEAR、VIRTIO_RTC_SMEAR_UTC_SLS，或设为大于或等于 0xF0 的值。

设备**应当**在 VIRTIO_RTC_REQ_CROSS_CAP 响应中设置 VIRTIO_RTC_FLAG_CROSS_CAP 标志，当且仅当设备对于 `hw_counter` 和 `clock_id` 请求取值相同的 VIRTIO_RTC_REQ_READ_CROSS 响应会将状态设为 VIRTIO_RTC_S_OK。

(sec:device-types-rtc-device-device-operation-read-requests)=
### 读请求

驱动通过*读请求*向设备请求时钟读数。驱动将读请求放入 requestq。设备获取设备侧的时钟读数，并将这些读数转发给驱动。驱动可以通过超出本规范范围的方法来改进和解读这些时钟读数。

DRIVER_OK 设置之后，设备应支持读取每一个时钟，即使某个时钟可能尚需与参考时间源对齐。

一般而言：

- 时钟可能向后或向前跳变；

- 时钟频率可能变化。时钟可能被*调频*（slewed），即时钟可能以不同于其当前最佳频率估计值的频率运行。

只要时钟不向后跳变，驱动通过读请求响应获得的时钟读数就单调递增：

- 只要时钟在两次设备侧读数之间没有向后跳变，驱动侧对该时钟的读数也按照驱动将读请求标记为可用的顺序单调递增。

- 对于读取同一时钟的读请求，设备按照缓冲区变为可用的顺序将其标记为已用。

对于 VIRTIO_RTC_CLOCK_MONOTONIC 类型的时钟，设备通过读请求响应返回的时钟读数总是单调递增的。

所有 `clock_reading` 字段的单位都是 1 纳秒。[^fn2]

VIRTIO_RTC_REQ_READ
: 读取由 `clock_id` 字段标识的时钟。设备对每个时钟都支持该请求。

  ```c
  #define VIRTIO_RTC_REQ_READ 0x0001 /* message type */

  struct virtio_rtc_req_read {
          struct virtio_rtc_req_head head;
          le16 clock_id;
          u8 reserved[6];
  };

  struct virtio_rtc_resp_read {
          struct virtio_rtc_resp_head head;
          le64 clock_reading;
  };
  ```

  `clock_reading` 是在缓冲区被标记为可用之后获取的设备侧时钟读数。

VIRTIO_RTC_REQ_READ_CROSS
: 返回由 `clock_id` 字段标识的时钟的交叉时间戳。[^fn3] 该请求的性能可能优于 VIRTIO_RTC_REQ_READ。

  驱动可以通过 VIRTIO_RTC_REQ_CROSS_CAP 判断设备是否针对某个特定时钟和 `hw_counter` 支持 VIRTIO_RTC_REQ_READ_CROSS。

  ```c
  #define VIRTIO_RTC_REQ_READ_CROSS 0x0002 /* message type */

  struct virtio_rtc_req_read_cross {
          struct virtio_rtc_req_head head;
          le16 clock_id;
          u8 hw_counter;
          u8 reserved[5];
  };

  struct virtio_rtc_resp_read_cross {
          struct virtio_rtc_resp_head head;
          le64 clock_reading;
          le64 counter_cycles;
  };
  ```

  `hw_counter` 字段指定驱动请求交叉时间戳所针对的硬件计数器。

  交叉时间戳返回一个 `clock_reading`，以及与之关联的硬件计数器值 `counter_cycles`。`counter_cycles` 字段是驱动若在 `clock_reading` 所对应的时刻读取由 `hw_counter` 标识的硬件计数器，将会读到的近似值或精确值。

  为确定 `counter_cycles` 的值，设备对其读到的硬件计数器值进行换算，并计入读取时刻设备与驱动之间在计数器偏移或计数器倍率上的任何差异。

  若驱动所用的各个 CPU 读到的硬件计数器值不同，设备应假定驱动从其枚举的第一个 CPU 上读取硬件计数器。

  硬件计数器标识符的定义见 {numref}`{number} <sec:device-types-rtc-device-device-operation-common-definitions-hardware-counters>`。

(drivernormative:device-types-rtc-device-device-operation-read-requests)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：读请求

对于 VIRTIO_RTC_REQ_READ_CROSS，驱动**必须**将 `hw_counter` 设为本规范定义的某个硬件计数器标识符，或设为 0xF0 到 0xFE 之间的值。

(devicenormative:device-types-rtc-device-device-operation-read-requests)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：读请求

DRIVER_OK 设置之后，设备**应当**持续支持读取所有时钟。

对于读取同一时钟的任意两个读请求，设备**必须**先获取驱动先标记为可用的请求的 `clock_reading` 响应值，再获取另一个请求的 `clock_reading` 响应值；否则，设备**必须**返回相同的 `clock_reading` 值。

对于任何时钟 C，设备**必须**按照驱动将读取 C 的所有读请求标记为可用的全序，将这些请求标记为已用。

对于任何 VIRTIO_RTC_CLOCK_MONOTONIC 类型的时钟 C，以及读取 C 的读请求 *A* 和 *B*（*A* 是驱动先于 *B* 标记为可用的请求），设备**必须**将请求 *B* 的 `clock_reading` 响应值设为大于或等于请求 *A* 的 `clock_reading` 响应值。

对于每个时钟，设备**必须**支持 VIRTIO_RTC_REQ_READ。

对于 VIRTIO_RTC_REQ_READ 以及本规范列出的任何时钟类型，设备**必须**以纳秒作为 `clock_reading` 字段的单位。

对于读请求，设备**必须**在驱动将读请求标记为可用之后，才获取 `clock_reading` 响应值。

对于 VIRTIO_RTC_REQ_READ_CROSS，设备**必须**将 `counter_cycles` 设为一个近似值，该值近似于驱动在设备读取 `clock_reading` 值的那一时刻从由 `hw_counter` 标识的硬件计数器上将会读到的值。

对于 VIRTIO_RTC_REQ_READ_CROSS，设备**应当**假定驱动通过其枚举的第一个 CPU 读取由 `hw_counter` 标识的硬件计数器。

对于 VIRTIO_RTC_REQ_READ_CROSS，若设备无法确定驱动在设备读取 `clock_reading` 值的那一时刻从由 `hw_counter` 标识的硬件计数器上将会读到的近似值，设备**必须**将 `status` 设为 VIRTIO_RTC_S_OK 以外的值。

若两个 VIRTIO_RTC_REQ_READ_CROSS 请求读取同一时钟和同一硬件计数器，且其中一个请求先于另一个变为可用，则设备**必须**：

- 将较晚请求的 `counter_cycles` 响应值设为硬件计数器在较早请求的 `counter_cycles` 响应值之后显示的某个值；或者

- 在两个响应中设置相同的 `counter_cycles` 值。

对于 VIRTIO_RTC_REQ_READ_CROSS 以及本规范列出的任何时钟类型，设备**必须**以纳秒作为 `clock_reading` 字段的单位。

若设备已为时钟 C 发送了闹钟时间为 A 的闹钟通知，则对于驱动在该通知之后标记为可用的所有读取 C 的读请求，设备**必须**返回不早于 A 的 `clock_reading`（除非 C 已向后跳变到 A 之前）。

(sec:device-types-rtc-device-device-operation-alarm-operation)=
### 闹钟操作

通过可选的闹钟特性，驱动可以设置闹钟时间。闹钟到期时，设备通知驱动。闹钟到期时，设备还可以在驱动处于睡眠状态或断电时唤醒驱动。具体如何实现超出了本规范的范围。若时钟支持闹钟，驱动可以为每个时钟设置一个闹钟时间。

设备可以在设备复位后保留闹钟时间。[^fn4]

若协商了 VIRTIO_RTC_F_ALARM，设备支持闹钟特性以及用于设备通知的相关 alarmq。此外，若驱动先前设置过闹钟时间，那么即使设备

- 已不再处于活动状态，和/或

- 已不再协商 VIRTIO_RTC_F_ALARM，

设备仍可以在闹钟到期时执行实现专属的动作。

在下列任一情况下，闹钟到期：

- 在闹钟处于启用状态时，关联时钟从闹钟时间之前的某一时间推进（包括跳变）到闹钟时间或闹钟时间之后；

- 驱动设置了一个不在将来的闹钟时间，同时将闹钟设为启用；

- 驱动将闹钟设为启用，而闹钟时间不在将来；

- 设备被复位，且闹钟时间被保留、不在将来，并且闹钟处于启用状态。[^fn5]

闹钟到期后，驱动可以禁用该闹钟。否则，每当发生上述某个到期事件时，闹钟都会到期，即使该事件以前已经发生过。[^fn6]

闹钟到期时，设备执行闹钟动作。闹钟动作包括：

- 设备通过 alarmq 通知驱动。若设备不处于活动状态，或 alarmq 中没有可用缓冲区，设备将在其处于活动状态且有可用缓冲区后再发出通知。

- 设备还可以选择执行其他实现专属的动作。设备可以立即执行这些动作，而不论设备处于何种状态。

在发生下列任一事件时，闹钟*到期*作废：

- 驱动禁用该闹钟。

- 驱动设置闹钟时间。

- 时钟向后跳变到闹钟时间之前。

- 又发生了另一个闹钟到期事件。

若某次闹钟到期作废，设备会为这次闹钟到期执行哪些闹钟动作未作规定。驱动禁用闹钟时，设备在使用缓冲区之前停止该闹钟的所有闹钟动作。

驱动通过闹钟控制请求可以请求的所有闹钟时间值，设备都支持。初始时，闹钟时间为 0，且闹钟处于禁用状态。

复位之前设置的闹钟可能在复位之后引起不期望的闹钟到期通知，并造成信息泄露。为防止这两个问题，驱动可以在复位之后，对每个支持闹钟的时钟执行以下操作：

1. 提供一个可用的 VIRTIO_RTC_REQ_SET_ALARM 请求，其中 `alarm_time` 设为 0，`flags` 设为 0。

2. 等待设备使用该缓冲区，且状态为 VIRTIO_RTC_S_OK。

为防止上述问题，驱动还应仅在对所有时钟完成上述步骤之后，才将 alarmq 中的缓冲区标记为可用。

(devicenormative:device-types-rtc-device-device-operation-alarm-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：闹钟操作

设备**可以**在设备复位后保留某个时钟的闹钟时间和闹钟启用状态。

若设备未在设备复位后保留某个时钟的闹钟时间和闹钟启用状态，设备**必须**将闹钟时间初始化为 0。

若设备未在设备复位后保留某个时钟的闹钟时间和闹钟启用状态，设备**必须**禁用该闹钟。

若协商了 VIRTIO_RTC_F_ALARM，设备**必须**为一个或多个时钟支持闹钟消息，即 VIRTIO_RTC_REQ_READ_ALARM、VIRTIO_RTC_REQ_SET_ALARM、VIRTIO_RTC_REQ_SET_ALARM_ENABLED 和 VIRTIO_RTC_NOTIF_ALARM。

若未协商 VIRTIO_RTC_F_ALARM，设备**不得**支持闹钟消息。

若相应时钟支持闹钟消息，设备**必须**在 `struct virtio_rtc_resp_clock_cap.flags` 中设置 VIRTIO_RTC_FLAG_ALARM_CAP 标志，否则清除该标志。

在闹钟处于启用状态时，若关联时钟从闹钟时间之前的某一时间推进（包括跳变）到闹钟时间或闹钟时间之后，设备**必须**将其视为一次闹钟到期事件。

若驱动设置了关联时钟已经到达或越过的闹钟时间，同时将闹钟设为启用，设备**必须**将其视为一次闹钟到期事件。

若驱动将闹钟设为启用，而时钟已经到达或越过闹钟时间，设备**必须**将其视为一次闹钟到期事件。

若设备在设备复位后保留了某个时钟的闹钟时间和闹钟启用状态，且该时钟已经到达或越过闹钟时间，则在闹钟处于启用状态时，设备**必须**将这次设备复位视为一次闹钟到期事件。

若发生闹钟到期事件 E，设备**必须**开始服务闹钟到期事件 E。

若设备当前正在服务闹钟到期事件 E，则一旦 alarmq 中有可用于此目的的缓冲区，设备**必须**为 E 使用一条 VIRTIO_RTC_NOTIF_ALARM 通知。

在服务闹钟到期事件期间，设备**可以**执行实现专属的闹钟动作。

执行实现专属的闹钟动作时，设备**可以**忽略设备状态。

执行实现专属的闹钟动作时，设备**可以**忽略是否已协商 VIRTIO_RTC_F_ALARM。

若驱动通过 VIRTIO_RTC_REQ_SET_ALARM 或 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 请求成功禁用了时钟 C 的闹钟，设备**必须**在使用响应缓冲区之前，停止服务 C 此前的所有闹钟到期事件。

若驱动对时钟 C 成功发出了 VIRTIO_RTC_REQ_SET_ALARM 或 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 请求，并使闹钟保持启用，设备**可以**停止服务 C 此前的所有闹钟到期事件。

在时钟 C 跳变到早于 C 的闹钟时间的某一时间之后，设备**可以**停止服务 C 此前的所有闹钟到期事件。

若时钟 C 发生了闹钟到期事件，设备**可以**停止服务 C 此前的所有闹钟到期事件。

#### 闹钟控制请求

若协商了 VIRTIO_RTC_F_ALARM：

- 驱动可以通过 VIRTIO_RTC_REQ_CLOCK_CAP 响应中的 VIRTIO_RTC_FLAG_ALARM_CAP 标志判断某个时钟是否支持闹钟；

- 驱动可以将以下闹钟控制请求放入 requestq：VIRTIO_RTC_REQ_READ_ALARM、VIRTIO_RTC_REQ_SET_ALARM 和 VIRTIO_RTC_REQ_SET_ALARM_ENABLED。

所有 `alarm_time` 字段的单位都是 1 纳秒。

VIRTIO_RTC_REQ_READ_ALARM
: 读取当前闹钟。

  ```c
  #define VIRTIO_RTC_REQ_READ_ALARM 0x1003 /* message type */

  struct virtio_rtc_req_read_alarm {
          struct virtio_rtc_req_head head;
          le16 clock_id;
          u8 reserved[6];
  };

  struct virtio_rtc_resp_read_alarm {
          struct virtio_rtc_resp_head head;
          le64 alarm_time;
  #define VIRTIO_RTC_FLAG_ALARM_ENABLED   (1 << 0)
          u8 flags;
          u8 reserved[7];
  };
  ```

  `clock_id` 通过闹钟的关联时钟来标识该闹钟。`alarm_time` 字段返回闹钟时间。在 `flags` 字段中，VIRTIO_RTC_FLAG_ALARM_ENABLED 表示闹钟是否已启用。

VIRTIO_RTC_REQ_SET_ALARM
: 设置闹钟。

  ```c
  #define VIRTIO_RTC_REQ_SET_ALARM 0x1004 /* message type */

  struct virtio_rtc_req_set_alarm {
          struct virtio_rtc_req_head head;
          le64 alarm_time;
          le16 clock_id;
          /* flag: VIRTIO_RTC_FLAG_ALARM_ENABLED */
          u8 flags;
          u8 reserved[5];
  };

  struct virtio_rtc_resp_set_alarm {
          struct virtio_rtc_resp_head head;
          /* no response params */
  };
  ```

  `clock_id` 通过闹钟的关联时钟来标识该闹钟。`alarm_time` 字段设置闹钟时间。若在 `flags` 字段中设置了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备启用该闹钟；否则，设备禁用该闹钟。

VIRTIO_RTC_REQ_SET_ALARM_ENABLED
: 启用或禁用闹钟。

  ```c
  #define VIRTIO_RTC_REQ_SET_ALARM_ENABLED 0x1005 /* message type */

  struct virtio_rtc_req_set_alarm_enabled {
          struct virtio_rtc_req_head head;
          le16 clock_id;
          /* flag: VIRTIO_RTC_FLAG_ALARM_ENABLED */
          u8 flags;
          u8 reserved[5];
  };

  struct virtio_rtc_resp_set_alarm_enabled {
          struct virtio_rtc_resp_head head;
          /* no response params */
  };
  ```

  `clock_id` 通过闹钟的关联时钟来标识该闹钟。若在 `flags` 字段中设置了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备启用该闹钟；否则，设备禁用该闹钟。

  处理该请求时，设备保留闹钟时间。

(drivernormative:device-types-rtc-device-device-operation-alarm-operation-alarm-control-requests)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：闹钟控制请求

对于 VIRTIO_RTC_REQ_SET_ALARM 以及本规范列出的任何时钟类型，驱动**必须**以纳秒作为 `alarm_time` 字段的单位。

(devicenormative:device-types-rtc-device-device-operation-alarm-operation-alarm-control-requests)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：闹钟控制请求

若未协商 VIRTIO_RTC_F_ALARM，对于 VIRTIO_RTC_REQ_READ_ALARM、VIRTIO_RTC_REQ_SET_ALARM 和 VIRTIO_RTC_REQ_SET_ALARM_ENABLED，设备**必须**将状态设为 VIRTIO_RTC_S_ENODEV。

若该时钟不支持闹钟消息，对于 VIRTIO_RTC_REQ_READ_ALARM、VIRTIO_RTC_REQ_SET_ALARM 和 VIRTIO_RTC_REQ_SET_ALARM_ENABLED，设备**必须**将状态设为 VIRTIO_RTC_S_ENODEV。

对于 VIRTIO_RTC_REQ_READ_ALARM，设备**必须**将 `alarm_time` 字段设为闹钟时间。

对于 VIRTIO_RTC_REQ_READ_ALARM，若闹钟处于启用状态，设备**必须**在 `flags` 字段中设置 VIRTIO_RTC_FLAG_ALARM_ENABLED 标志，否则清除该标志。

对于 VIRTIO_RTC_REQ_READ_ALARM 以及本规范列出的任何时钟类型，设备**必须**以纳秒作为 `alarm_time` 字段的单位。

对于 VIRTIO_RTC_REQ_SET_ALARM，设备**必须**接受任何 `alarm_time` 值。

若设备对 VIRTIO_RTC_REQ_SET_ALARM 设置了状态 VIRTIO_RTC_S_OK，设备**必须**将闹钟时间设为 `alarm_time` 字段所表示的时间。

若设备对 VIRTIO_RTC_REQ_SET_ALARM 设置了状态 VIRTIO_RTC_S_OK，且 `flags` 字段中设置了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备**必须**启用该闹钟。

若设备对 VIRTIO_RTC_REQ_SET_ALARM 设置了状态 VIRTIO_RTC_S_OK，且 `flags` 字段中清除了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备**必须**禁用该闹钟。

若设备对 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 设置了状态 VIRTIO_RTC_S_OK，且 `flags` 字段中设置了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备**必须**启用该闹钟。

若设备对 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 设置了状态 VIRTIO_RTC_S_OK，且 `flags` 字段中清除了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备**必须**禁用该闹钟。

若设备对 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 设置了状态 VIRTIO_RTC_S_OK，设备**必须**保留闹钟时间。

#### 闹钟通知

若 alarmq 存在，驱动应在 alarmq 中提供可用缓冲区，供设备发送闹钟通知。alarmq 的所有字段都是设备可写的。alarmq 使用公共的通知头。

```c
/* common notification header */
struct virtio_rtc_notif_head {
        le16 msg_type;
        u8 reserved[6];
};
```

`msg_type` 字段标识消息类型。

VIRTIO_RTC_NOTIF_ALARM
: 通知驱动闹钟到期。

  ```c
  #define VIRTIO_RTC_NOTIF_ALARM 0x2000 /* message type */

  struct virtio_rtc_notif_alarm {
          struct virtio_rtc_notif_head head;
          le16 clock_id;
          u8 reserved[6];
  };
  ```

`clock_id` 通过已到期闹钟的关联时钟来标识该闹钟。

(drivernormative:device-types-rtc-device-device-operation-alarm-operation-alarm-notifications)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：闹钟通知

若协商了 VIRTIO_RTC_F_ALARM，驱动**应当**向 alarmq 中填充缓冲区。

驱动**必须**在 alarmq 缓冲区的设备可写部分为任何 alarmq 通知分配足够的空间。

若驱动收到 VIRTIO_RTC_NOTIF_ALARM 通知，驱动**应当**读取关联时钟，而不是假定驱动最后设置的闹钟时间已经到达。

(devicenormative:device-types-rtc-device-device-operation-alarm-operation-alarm-notifications)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：闹钟通知

对于不支持闹钟消息的时钟，设备**不得**使用 VIRTIO_RTC_NOTIF_ALARM 通知。

[^fn1]: 否则会妨碍从挂起状态恢复以及错误恢复。

[^fn2]: 对于 1970 年或之后的历元，这意味着 `le64 clock_reading` 字段至少可以表示到 2553 年的时间。

[^fn3]: 交叉时间戳与 Linux 内核中的 ptp_kvm 机制类似。

[^fn4]: 驱动可能在启动时或从睡眠状态恢复时复位设备。此时设备保留闹钟时间是合理的，这与其他闹钟类似。

[^fn5]: 闹钟到期事件始终由设备负责检测。这样驱动就无需推断应在何时轮询闹钟到期。

[^fn6]: 这可以避免驱动在以下情况下错过闹钟：时钟在闹钟到期之后、驱动恢复运行之前向后跳变。这也便于多个不同的驱动使用同一个设备，例如引导加载程序中的驱动和操作系统中的驱动。

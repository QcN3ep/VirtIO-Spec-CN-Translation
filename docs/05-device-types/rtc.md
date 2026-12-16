(sec:device-types-rtc-device)=
# RTC 设备

RTC（实时时钟）设备提供当前时间的信息。设备可以提供不同的时钟，例如按 UTC 或 TAI 时间标准走的时钟，或者表示自过去某个历元以来所流逝物理时间的时钟。驱动可以用简单的方法读取这些时钟，也可以用更精确的方法。此外，驱动还可以设置闹钟（alarm）。

(sec:device-types-rtc-device-device-id)=
## 设备 ID

17

(sec:device-types-rtc-device-virtqueues)=
## virtqueue

0
: requestq

1
: alarmq

驱动把请求排入 requestq。

设备通过 alarmq 通知驱动闹钟到期。只有协商了 VIRTIO_RTC_F_ALARM，alarmq 才存在。

(sec:device-types-rtc-device-feature-bits)=
## 特性位

VIRTIO_RTC_F_ALARM (0)
: 设备支持闹钟。

VIRTIO_RTC_F_ALARM 决定设备是否支持为其中某些时钟设置闹钟。

(devicenormative:device-types-rtc-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：特性位

只要设备能为自己的任何一个时钟设置闹钟，就**应当**提供 VIRTIO_RTC_F_ALARM。

(sec:device-types-rtc-device-device-configuration-layout)=
## 设备配置布局

目前没有定义。

(sec:device-types-rtc-device-device-initialization)=
## 设备初始化

时钟集合由设备决定。设备提供的时钟可以是零个或多个。

(sec:device-types-rtc-device-device-operation)=
## 设备操作

驱动在 requestq 中放入一个可用请求。设备填好响应，然后用掉该缓冲区。requestq 使用公共的请求头和响应头。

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

`status` 字段表示设备是否成功执行了请求。设备把 `status` 字段设为下列值之一：

```c
#define VIRTIO_RTC_S_OK         0
#define VIRTIO_RTC_S_EOPNOTSUPP 2
#define VIRTIO_RTC_S_ENODEV     3
#define VIRTIO_RTC_S_EINVAL     4
#define VIRTIO_RTC_S_EIO        5
```

VIRTIO_RTC_S_OK 表示设备成功执行了请求。如果驱动只按它探测到的设备能力发请求，那么一个没有出错的设备总会把 status 置为 VIRTIO_RTC_S_OK。

若 `status` 不是 VIRTIO_RTC_S_OK，响应中其他字段的取值是未定义的。

VIRTIO_RTC_S_EOPNOTSUPP 表示由于实现上的限制，设备无法执行该特定请求。对于 `msg_type` 或 `hw_counter` 字段取值未知的请求，设备也返回 VIRTIO_RTC_S_EOPNOTSUPP。

VIRTIO_RTC_S_ENODEV 表示请求随附的 `clock_id` 字段取值不对应任何时钟。

VIRTIO_RTC_S_EINVAL 表示出现下列情况之一：

- 驱动给出的请求取值不为本规范所允许。

- 设备只读缓冲区太小，放不下该请求。

- 设备只写缓冲区太小，放不下该响应。

VIRTIO_RTC_S_EIO 表示设备因某个并非由驱动非法输入引起的错误而没有执行请求。

所有 `reserved` 字段都写为零。

特性协商完成之后、设备复位之前，时钟集合不再变化。设备复位时时钟集合也不应当变化（与协商后的特性类似）。时钟标识符是从零开始的连续索引。请求结构和通知结构中，所有名为 `clock_id` 的字段都存放时钟标识符。

(drivernormative:device-types-rtc-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

只有当 `status`（`struct virtio_rtc_resp_head` 的字段）为 VIRTIO_RTC_S_OK 时，驱动才能解读响应中 `struct virtio_rtc_resp_head` 的 `status` 之外的其他字段。

驱动**必须**把设备可读缓冲区中的 *reserved* 字段置零。

驱动**不得**在设备可读缓冲区的 *flags* 字段中置起协商特性不允许的位。

驱动**不得**解读设备可写缓冲区中的 *reserved* 字段。

对于设备可写缓冲区中的 *flags* 字段，驱动只能解读协商特性所允许的那些位。

驱动**必须**在设备可写的 requestq 缓冲区中为响应留出足够空间。

(devicenormative:device-types-rtc-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

对于 `struct virtio_rtc_resp_head`，设备成功执行请求时**必须**把 `status` 字段置为 VIRTIO_RTC_S_OK。

对于 `struct virtio_rtc_resp_head`，设备未能成功执行请求时**必须**把 `status` 字段置为 VIRTIO_RTC_S_OK 之外的值。

对于 `struct virtio_rtc_resp_head`，若因实现限制无法执行该特定请求，设备**必须**把 `status` 字段置为 VIRTIO_RTC_S_EOPNOTSUPP。

对于 `struct virtio_rtc_resp_head`，若请求的 `msg_type` 字段取值在本规范中未作描述，设备**必须**把 `status` 字段置为 VIRTIO_RTC_S_EOPNOTSUPP。

对于 `struct virtio_rtc_resp_head`，若请求的 `hw_counter` 字段取值在本规范中未作描述、实现也不认识，设备**必须**把 `status` 字段置为 VIRTIO_RTC_S_EOPNOTSUPP。

对于 `struct virtio_rtc_resp_head`，若请求随附的 `clock_id` 字段取值不对应任何时钟，设备**必须**把 `status` 字段置为 VIRTIO_RTC_S_ENODEV。

对于 `struct virtio_rtc_resp_head`，若请求取值与本规范不一致，且这种不一致不归入规定 VIRTIO_RTC_S_EOPNOTSUPP 或 VIRTIO_RTC_S_ENODEV 的那些要求，设备**必须**把 `status` 字段置为 VIRTIO_RTC_S_EINVAL。

对于 `struct virtio_rtc_resp_head`，若请求头通过 `msg_type` 字段所指定的请求放不进设备只读缓冲区，设备**必须**把 `status` 字段置为 VIRTIO_RTC_S_EINVAL。

对于 `struct virtio_rtc_resp_head`，若请求头通过 `msg_type` 字段所指定的响应放不进设备只写缓冲区，设备**必须**把 `status` 字段置为 VIRTIO_RTC_S_EINVAL；但如果连 `status` 字段本身都放不进设备只写缓冲区，则不适用此条。

对于 `struct virtio_rtc_resp_head`，若 `status` 字段放不进设备只写缓冲区，设备**不得**设置该字段。

对于 `struct virtio_rtc_resp_head`，若本文档前面各条要求都没有规定其他 `status`，设备**必须**把 `status` 字段置为 VIRTIO_RTC_S_EIO。

若设备只读缓冲区大于请求头所指定的请求大小，设备**必须**忽略多出来的空间。

若设备只写缓冲区大于请求头所对应的响应大小，设备**必须**忽略多出来的空间。

设备**必须**把设备可写缓冲区中的 *reserved* 字段置零。

设备**不得**在设备可写缓冲区的 *flags* 字段中置起协商特性不允许的位。

只要设备保持存活（一直置着 DRIVER_OK `device status` 位），对 VIRTIO_RTC_REQ_CFG、VIRTIO_RTC_REQ_CLOCK_CAP 或 VIRTIO_RTC_REQ_CROSS_CAP 类型中任一特定请求的任何重复，设备**必须**给出相同的响应。

只要设备协商出的特性集合相同，对于 VIRTIO_RTC_REQ_CFG、VIRTIO_RTC_REQ_CLOCK_CAP 或 VIRTIO_RTC_REQ_CROSS_CAP 类型中任一特定请求的任何重复，设备**应当**给出相同的响应，中间是否发生过设备复位都不影响。[^fn1]

设备用作时钟标识符的，**必须**是小于时钟数量的非负整数。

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
: 使用 UTC（协调世界时）时间标准。该时钟以 1970 年 1 月 1 日
          00:00 UTC 为历元，与 *Unix 时间* 的历元相同。其自历元起的
          秒数与 UTC 时间的关系由 {ref}`EPOCH <intro:epoch>` 定义。

          该时钟会跟随标准机构公布的闰秒，正的、负的闰秒都算。
          闰秒开始时，时钟相应地跳变。

VIRTIO_RTC_CLOCK_TAI
: 使用 TAI（国际原子时）时间标准。该时钟以 1970 年 1 月 1 日
          00:00 TAI 为历元。

VIRTIO_RTC_CLOCK_MONOTONIC
: 使用自某个未指定历元以来的单调物理时间（以 SI 秒的细分单位计）。
          该历元位于设备复位之前或复位之时。

VIRTIO_RTC_CLOCK_UTC_SMEARED
: 通过在闰秒前后对时间做涂抹（smearing），偏离 UTC 标准。
          这样可以避免 UTC 闰秒造成的时钟跳变。除此之外，该时钟与
          VIRTIO_RTC_CLOCK_UTC 类似。

VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED
: 该时钟要么

  - 通过在闰秒前后对时间做涂抹而偏离 UTC 标准（类似
            VIRTIO_RTC_CLOCK_UTC_SMEARED），要么

  - 在闰秒开始时像 VIRTIO_RTC_CLOCK_UTC 那样跳变。

  这种类型的时钟可以每遇到一个闰秒就改变一次行为。

下文中，*类 UTC 时钟* 指 VIRTIO_RTC_CLOCK_UTC、VIRTIO_RTC_CLOCK_UTC_SMEARED 或 VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 中的任何一种时钟。

将来可能还会标准化新的时钟类型。不建议定义实现专属的时钟类型，那是留给实验性实现的；实现专属定义使用 0xF0 到 0xFF 之间的 ID。

(sec:device-types-rtc-device-device-operation-common-definitions-smearing-variants)=
#### 涂抹变体

闰秒的*涂抹变体*（smearing variant）描述时钟在闰秒前后如何偏离 UTC 标准。目前定义了以下涂抹变体：

```c
#define VIRTIO_RTC_SMEAR_UNSPECIFIED    0
#define VIRTIO_RTC_SMEAR_NOON_LINEAR    1
#define VIRTIO_RTC_SMEAR_UTC_SLS        2
```

VIRTIO_RTC_SMEAR_UNSPECIFIED
: 表示闰秒前后如何涂抹时间未作规定。

VIRTIO_RTC_SMEAR_NOON_LINEAR
: 规定从闰秒前一日正午到闰秒次日正午做线性涂抹。

VIRTIO_RTC_SMEAR_UTC_SLS
: 规定按 {ref}`UTC-SLS <intro:utc-sls>` 提案做线性涂抹。

VIRTIO_RTC_CLOCK_UTC_SMEARED 类型的时钟总是按某个涂抹变体行事，该变体在时钟生命周期内不变。

对于 VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 类型的时钟，闰秒是否涂抹、以及如何涂抹，都未作规定。

将来可能还会标准化新的涂抹变体。不建议定义实现专属的涂抹变体，那是留给实验性实现的；实现专属定义使用大于或等于 0xF0 的 ID。

下文中，*闰秒涂抹时钟* 指下列时钟之一：

- 任何 VIRTIO_RTC_CLOCK_UTC_SMEARED 类型的时钟；

- 任何 VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 类型的时钟，在它正在涂抹某个
          闰秒的任何时刻。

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

将来可能还会标准化新的硬件计数器标识符。不建议定义实现专属的硬件计数器标识符，那是留给实验性实现的；实现专属标识符取值在 0xF0 到 0xFE 之间。

(sec:device-types-rtc-device-device-operation-control-requests)=
### 控制请求

驱动通过*控制请求*询问设备的能力信息，并把控制请求排入 requestq。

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

  `num_clocks` 字段给出时钟数量。设备提供的时钟可以是零个或多个。
  合法时钟 ID 是小于 `num_clocks` 的那些值。

VIRTIO_RTC_REQ_CLOCK_CAP
: 探测 `clock_id` 字段所指时钟的能力。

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

  `type` 字段标识时钟类型。对某一时钟类型，设备提供的时钟可以是零个或多个。

  VIRTIO_RTC_CLOCK_UTC_SMEARED 类型的时钟通过 `leap_second_smearing`
  字段给出*涂抹变体*。其他所有时钟都把 `leap_second_smearing` 置为
  VIRTIO_RTC_SMEAR_UNSPECIFIED。

  `flags` 字段给出以下信息：

  ```c
  #define VIRTIO_RTC_FLAG_ALARM_CAP               (1 << 0)
  ```

  若协商了 VIRTIO_RTC_F_ALARM，VIRTIO_RTC_FLAG_ALARM_CAP 标志表示该时钟
  支持闹钟。

VIRTIO_RTC_REQ_CROSS_CAP
: 探测设备是否支持某对特定时钟与硬件计数器的交叉时间戳。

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

  `clock_id` 字段标识时钟，`hw_counter` 字段标识硬件计数器，探测的就是
  这一对是否支持交叉时间戳。若该时钟在配这个硬件计数器时支持交叉时间戳，
  设备就在 `flags` 字段中置起 VIRTIO_RTC_FLAG_CROSS_CAP 标志，否则清掉。

(drivernormative:device-types-rtc-device-device-operation-control-requests)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：控制请求

对于 VIRTIO_RTC_REQ_CROSS_CAP，驱动**必须**把 `hw_counter` 设为本规范定义的某个硬件计数器标识符，或设为 0xF0 到 0xFE 之间的值。

(devicenormative:device-types-rtc-device-device-operation-control-requests)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：控制请求

对于任何 VIRTIO_RTC_CLOCK_UTC 类型的时钟，设备**必须**使用 UTC 时间标准（协调世界时）。

对于任何 VIRTIO_RTC_CLOCK_UTC_SMEARED 或 VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 类型的时钟，只要下列要求没有另行规定，设备**必须**使用 UTC 时间标准。

对于任何类 UTC 时钟，设备**必须**使用 1970 年 1 月 1 日 00:00 UTC 作为历元。

对于任何类 UTC 时钟，设备**必须**按 {ref}`EPOCH <intro:epoch>` 计算自历元起的秒数。

对于任何 VIRTIO_RTC_CLOCK_UTC 类型的时钟，遇到正闰秒时，设备**必须**按 UTC 时间标准处理：在闰秒开始时把时钟回跳 1 s。

对于任何 VIRTIO_RTC_CLOCK_UTC 类型的时钟，遇到负闰秒时，设备**必须**按 UTC 时间标准处理：在闰秒开始时把时钟前跳 1 s。

对于任何闰秒涂抹时钟，设备**不得**因闰秒而让时钟跳变。

对于任何闰秒涂抹时钟，遇到正闰秒时，设备**必须**在包含该闰秒的那一天的部分时段和/或闰秒之后那一天的部分时段内，放慢时钟。

对于任何闰秒涂抹时钟，遇到负闰秒时，设备**必须**在包含该闰秒的那一天的部分时段和/或闰秒之后那一天的部分时段内，加快时钟。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_NOON_LINEAR 的时钟，遇到闰秒时，设备**必须**正好从闰秒前一日正午到闰秒次日正午这段时间内改变时钟频率。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_NOON_LINEAR 的时钟，因正闰秒而改变频率时，设备**必须**把时钟频率降低 1/86400。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_NOON_LINEAR 的时钟，因负闰秒而改变频率时，设备**必须**把时钟频率提高 1/86400。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_UTC_SLS 的时钟，遇到闰秒时，设备**必须**正好在含闰秒那天的最后 1000 秒内改变时钟频率。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_UTC_SLS 的时钟，因正闰秒而改变频率时，设备**必须**把时钟频率降低 0.1%。

对于任何涂抹变体为 VIRTIO_RTC_SMEAR_UTC_SLS 的时钟，因负闰秒而改变频率时，设备**必须**把时钟频率提高 0.1%。

对于任何 VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED 类型的时钟，设备**可以**在闰秒的处理上偏离 UTC 标准。

对于任何 VIRTIO_RTC_CLOCK_TAI 类型的时钟，设备**必须**使用 TAI 时间标准（国际原子时）。

对于任何 VIRTIO_RTC_CLOCK_TAI 类型的时钟，设备**必须**使用 1970 年 1 月 1 日 00:00 TAI 作为历元。

对于任何 VIRTIO_RTC_CLOCK_MONOTONIC 类型的时钟，设备**必须**使用 SI 秒的细分单位。

对于任何 VIRTIO_RTC_CLOCK_MONOTONIC 类型的时钟，设备**必须**使用设备复位之前或复位之时的某个时刻作为历元。

对于 VIRTIO_RTC_REQ_CLOCK_CAP，且时钟类型不是 VIRTIO_RTC_CLOCK_UTC_SMEARED 时，设备**必须**把 `leap_second_smearing` 字段置为 VIRTIO_RTC_SMEAR_UNSPECIFIED。

对于 VIRTIO_RTC_REQ_CLOCK_CAP，且时钟类型为 VIRTIO_RTC_CLOCK_UTC_SMEARED 时，设备**必须**把 `leap_second_smearing` 字段置为 VIRTIO_RTC_SMEAR_UNSPECIFIED、VIRTIO_RTC_SMEAR_NOON_LINEAR、VIRTIO_RTC_SMEAR_UTC_SLS，或某个大于或等于 0xF0 的值。

当且仅当设备对具有相同 `hw_counter` 和 `clock_id` 请求取值的 VIRTIO_RTC_REQ_READ_CROSS 响应会把 status 置为 VIRTIO_RTC_S_OK 时，设备才**应当**在 VIRTIO_RTC_REQ_CROSS_CAP 响应中置起 VIRTIO_RTC_FLAG_CROSS_CAP 标志。

(sec:device-types-rtc-device-device-operation-read-requests)=
### 读请求

驱动通过*读请求*向设备索取时钟读数。驱动把读请求排入 requestq。设备取得设备侧的时钟读数，并把这些读数转发给驱动。驱动可以用本规范范围之外的方法来校正和解读这些时钟读数。

DRIVER_OK 置起之后，设备应当支持读取每一个时钟，即使某个时钟可能还需要对齐到参考时间源。

一般说来：

- 时钟可能向后或向前跳变；

- 时钟频率可能变化。时钟可能被*缓慢调整*（slewed），也就是以其当前
          最佳频率估计之外的频率运行。

只要时钟不向后跳变，驱动通过读请求响应得到的时钟读数就是单调递增的：

- 只要某时钟在两次设备侧读数之间没有向后跳变，驱动侧对该时钟的读数
          也单调递增，顺序与驱动把读请求置为可用的顺序一致。

- 对同一时钟的读请求，设备按缓冲区变为可用的顺序把它们标记为已用。

对于 VIRTIO_RTC_CLOCK_MONOTONIC 类型的时钟，设备通过读请求响应返回的时钟读数总是单调递增。

所有 `clock_reading` 字段的单位都是 1 纳秒。[^fn2]

VIRTIO_RTC_REQ_READ
: 读取 `clock_id` 字段所指的时钟。设备对每个时钟都支持该请求。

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

  `clock_reading` 是缓冲区被标记为可用之后取得的设备侧时钟读数。

VIRTIO_RTC_REQ_READ_CROSS
: 返回 `clock_id` 字段所指时钟的交叉时间戳。[^fn3] 该请求的性能可能
  优于使用 VIRTIO_RTC_REQ_READ。

  驱动可以通过 VIRTIO_RTC_REQ_CROSS_CAP 判断设备是否支持针对某个时钟
  和某个 `hw_counter` 的 VIRTIO_RTC_REQ_READ_CROSS。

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

  `hw_counter` 字段指定驱动要为其取得交叉时间戳的硬件计数器。

  交叉时间戳返回一个 `clock_reading`，以及与之关联的硬件计数器值
  `counter_cycles`。`counter_cycles` 字段是驱动若在 `clock_reading`
  那一时刻读取 `hw_counter` 所指硬件计数器、大致或精确会读到的值。

  为确定 `counter_cycles`，设备会把自己读到的硬件计数器值换算过来，
  并考虑在读取时刻设备与驱动之间在计数器偏移或计数器倍率上的任何差异。

  如果驱动所用各 CPU 读到的硬件计数器不一致，设备应当假定驱动是从
  它枚举出的第一个 CPU 上读取该硬件计数器的。

  硬件计数器标识符的定义见
  {numref}`{number} <sec:device-types-rtc-device-device-operation-common-definitions-hardware-counters>`。

(drivernormative:device-types-rtc-device-device-operation-read-requests)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：读请求

对于 VIRTIO_RTC_REQ_READ_CROSS，驱动**必须**把 `hw_counter` 设为本规范定义的某个硬件计数器标识符，或设为 0xF0 到 0xFE 之间的值。

(devicenormative:device-types-rtc-device-device-operation-read-requests)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：读请求

DRIVER_OK 置起之后，设备**应当**持续支持所有时钟的读取。

对同一时钟的任意两个读请求，设备取得先由驱动置为可用的那个请求的 `clock_reading` 响应值，**必须**早于取得另一个请求的 `clock_reading` 响应值；或者，设备**必须**返回相同的 `clock_reading` 值。

对任何时钟 C，设备**必须**按驱动把这些请求置为可用的全序，把读取 C 的所有读请求标记为已用。

对任何 VIRTIO_RTC_CLOCK_MONOTONIC 类型的时钟 C，以及读取 C 的读请求 *A* 和 *B*（*A* 是驱动先于 *B* 置为可用的那个），设备**必须**把请求 *B* 的 `clock_reading` 响应值置为大于或等于请求 *A* 的 `clock_reading` 响应值。

对每个时钟，设备**必须**支持 VIRTIO_RTC_REQ_READ。

对于 VIRTIO_RTC_REQ_READ，以及本规范列出的任何时钟类型，`clock_reading` 字段设备**必须**以纳秒为单位。

对于读请求，设备**必须**在驱动把该读请求置为可用之后，才取得 `clock_reading` 响应值。

对于 VIRTIO_RTC_REQ_READ_CROSS，设备**必须**把 `counter_cycles` 置为一个近似值，即驱动若在设备读取 `clock_reading` 值的那一时刻去读 `hw_counter` 所指硬件计数器、大致会读到的值。

对于 VIRTIO_RTC_REQ_READ_CROSS，设备**应当**假定驱动是从它枚举出的第一个 CPU 上读取 `hw_counter` 所指硬件计数器的。

对于 VIRTIO_RTC_REQ_READ_CROSS，如果设备无法确定驱动若在设备读取 `clock_reading` 值的那一时刻去读 `hw_counter` 所指硬件计数器、大致会读到的值，**必须**把 `status` 置为 VIRTIO_RTC_S_OK 之外的值。

如果两个 VIRTIO_RTC_REQ_READ_CROSS 请求读取同一时钟、同一硬件计数器，且其中一个先被置为可用，那么设备**必须**：

- 把后一个请求的 `counter_cycles` 响应置为一个值，即硬件计数器在前一个
  请求的 `counter_cycles` 响应之后所显示的值；或者

- 在两个响应中给出相同的 `counter_cycles` 值。

对于 VIRTIO_RTC_REQ_READ_CROSS，以及本规范列出的任何时钟类型，`clock_reading` 字段设备**必须**以纳秒为单位。

如果设备为时钟 C 发出过闹钟时间为 A 的闹钟通知，那么对于此后驱动置为可用的、读取 C 的所有读请求，设备**必须**返回不早于 A 的 `clock_reading`（除非 C 已回跳到 A 之前）。

(sec:device-types-rtc-device-device-operation-alarm-operation)=
### 闹钟操作

通过可选的闹钟特性，驱动可以设置闹钟时间。闹钟到期时，设备通知驱动。闹钟到期时，设备还可以在驱动处于睡眠状态时、甚至在驱动断电时唤醒驱动；具体怎么做超出了本规范的范围。只要时钟支持，驱动就可以为每个时钟设置一个闹钟时间。

设备可以跨设备复位保留闹钟时间。[^fn4]

如果协商了 VIRTIO_RTC_F_ALARM，设备就支持闹钟特性，也提供相应的 alarmq 用于设备发通知。此外，只要驱动先前设置过闹钟时间，即使设备

- 已不再存活，和/或

- 已不再协商着 VIRTIO_RTC_F_ALARM，

设备仍可以在闹钟到期时执行实现专属的动作。

下列任一情况下，闹钟到期：

- 闹钟处于启用状态时，关联时钟从闹钟时间之前推进（也包括跳变）到
          闹钟时间，或推进到闹钟时间之后；

- 驱动设置了一个不在将来的闹钟时间，同时把闹钟设为启用；

- 驱动把闹钟设为启用，而闹钟时间不在将来；

- 设备被复位，而闹钟时间被保留、且不在将来，并且闹钟处于启用状态。[^fn5]

闹钟到期后，驱动可以把它禁用。否则，上述到期事件每次发生，闹钟都会再次到期，即使它以前已经到期过。[^fn6]

闹钟到期时，设备执行闹钟动作。闹钟动作有：

- 设备通过 alarmq 通知驱动。如果设备不处于存活状态，或者 alarmq 中
          没有可用缓冲区，设备会在设备存活、且有缓冲区可用之后再通知。

- 可选地，设备执行其他实现专属的动作。这些动作可以立即执行，
          不论设备处于什么状态。

下列任一事件发生时，某次闹钟*到期*即作废：

- 驱动禁用了该闹钟。

- 驱动设置了闹钟时间。

- 时钟在闹钟时间之前向后跳变。

- 又发生了一次闹钟到期事件。

某次闹钟到期作废之后，设备会为这次到期执行哪些闹钟动作，未作规定。驱动禁用某个闹钟时，设备在使用缓冲区之前就停止该闹钟的一切闹钟动作。

驱动通过闹钟控制请求能够请求的所有闹钟时间值，设备都支持。初始时闹钟时间为 0，闹钟处于禁用状态。

复位之前设置的闹钟，可能在复位之后引起不想要的到期通知，还会造成信息泄露。为避免这两个问题，驱动可以在复位之后，对每个支持闹钟的时钟做以下操作：

1. 发一条 VIRTIO_RTC_REQ_SET_ALARM 请求并置为可用，
           `alarm_time` 设为 0，`flags` 设为 0。

2. 等设备用掉该缓冲区，且 status 为 VIRTIO_RTC_S_OK。

为避免上述问题，驱动还要在对所有时钟完成上述步骤之后，才把 alarmq 中的缓冲区置为可用。

(devicenormative:device-types-rtc-device-device-operation-alarm-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：闹钟操作

设备**可以**跨设备复位保留某个时钟的闹钟时间和闹钟启用状态。

如果设备没有跨设备复位保留某个时钟的闹钟时间和闹钟启用状态，**必须**把闹钟时间初始化为 0。

如果设备没有跨设备复位保留某个时钟的闹钟时间和闹钟启用状态，**必须**禁用闹钟。

如果协商了 VIRTIO_RTC_F_ALARM，设备**必须**为一个或多个时钟支持闹钟消息：VIRTIO_RTC_REQ_READ_ALARM、VIRTIO_RTC_REQ_SET_ALARM、VIRTIO_RTC_REQ_SET_ALARM_ENABLED 和 VIRTIO_RTC_NOTIF_ALARM。

如果未协商 VIRTIO_RTC_F_ALARM，设备**不得**支持闹钟消息。

如果某个时钟支持闹钟消息，设备**必须**在 `struct virtio_rtc_resp_clock_cap.flags` 中置起 VIRTIO_RTC_FLAG_ALARM_CAP 标志，否则清掉该标志。

闹钟处于启用状态时，关联时钟从闹钟时间之前推进（也包括跳变）到闹钟时间、或推进到闹钟时间之后，设备**必须**视之为一次闹钟到期事件。

驱动设置了一个关联时钟已经到达或已经越过的闹钟时间、同时把闹钟设为启用时，设备**必须**视之为一次闹钟到期事件。

驱动把闹钟设为启用，而时钟已经到达或已经越过闹钟时间时，设备**必须**视之为一次闹钟到期事件。

如果设备跨设备复位保留了某个时钟的闹钟时间和闹钟启用状态，而时钟已经到达或已经越过闹钟时间，那么只要闹钟处于启用状态，设备**必须**把这次设备复位视为一次闹钟到期事件。

若发生了闹钟到期事件 E，设备**必须**开始服务该到期事件 E。

若设备当前正在服务某个闹钟到期事件 E，则一旦 alarmq 中有可用缓冲区，设备**必须**为 E 使用一条 VIRTIO_RTC_NOTIF_ALARM 通知。

设备在服务闹钟到期事件期间，**可以**执行实现专属的闹钟动作。

执行实现专属的闹钟动作时，设备**可以**忽略设备状态。

执行实现专属的闹钟动作时，设备**可以**忽略 VIRTIO_RTC_F_ALARM 是否已协商。

如果驱动用 VIRTIO_RTC_REQ_SET_ALARM 或 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 请求成功禁用了时钟 C 的闹钟，设备**必须**在使用响应缓冲区之前，停止服务 C 此前任何闹钟到期事件。

如果驱动对时钟 C 成功发出了 VIRTIO_RTC_REQ_SET_ALARM 或 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 请求、且闹钟保持启用，设备**可以**停止服务 C 此前任何闹钟到期事件。

时钟 C 跳变到 C 的闹钟时间之前以后，设备**可以**停止服务 C 此前任何闹钟到期事件。

若时钟 C 又发生了一次闹钟到期事件，设备**可以**停止服务 C 此前任何闹钟到期事件。

#### 闹钟控制请求

如果协商了 VIRTIO_RTC_F_ALARM：

- 驱动可以通过 VIRTIO_RTC_REQ_CLOCK_CAP 响应中的 VIRTIO_RTC_FLAG_ALARM_CAP
          标志判断某个时钟是否支持闹钟；

- 驱动可以把闹钟控制请求排入 requestq：VIRTIO_RTC_REQ_READ_ALARM、
          VIRTIO_RTC_REQ_SET_ALARM 和 VIRTIO_RTC_REQ_SET_ALARM_ENABLED。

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

  `clock_id` 通过其关联时钟标识该闹钟。`alarm_time` 字段返回闹钟时间。
  `flags` 字段中，VIRTIO_RTC_FLAG_ALARM_ENABLED 表示闹钟是否启用。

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

  `clock_id` 通过其关联时钟标识该闹钟。`alarm_time` 字段设置闹钟时间。
  若 `flags` 字段中置起了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备启用该闹钟；
  否则设备禁用它。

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

  `clock_id` 通过其关联时钟标识该闹钟。若 `flags` 字段中置起了
  VIRTIO_RTC_FLAG_ALARM_ENABLED，设备启用该闹钟；否则设备禁用它。

  处理该请求时，设备保留闹钟时间不变。

(drivernormative:device-types-rtc-device-device-operation-alarm-operation-alarm-control-requests)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：闹钟控制请求

对于 VIRTIO_RTC_REQ_SET_ALARM，以及本规范列出的任何时钟类型，`alarm_time` 字段驱动**必须**以纳秒为单位。

(devicenormative:device-types-rtc-device-device-operation-alarm-operation-alarm-control-requests)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：闹钟控制请求

如果未协商 VIRTIO_RTC_F_ALARM，对于 VIRTIO_RTC_REQ_READ_ALARM、VIRTIO_RTC_REQ_SET_ALARM 和 VIRTIO_RTC_REQ_SET_ALARM_ENABLED，设备**必须**把 status 置为 VIRTIO_RTC_S_ENODEV。

如果该时钟不支持闹钟消息，对于 VIRTIO_RTC_REQ_READ_ALARM、VIRTIO_RTC_REQ_SET_ALARM 和 VIRTIO_RTC_REQ_SET_ALARM_ENABLED，设备**必须**把 status 置为 VIRTIO_RTC_S_ENODEV。

对于 VIRTIO_RTC_REQ_READ_ALARM，设备**必须**把 `alarm_time` 字段置为闹钟时间。

对于 VIRTIO_RTC_REQ_READ_ALARM，若闹钟处于启用状态，设备**必须**在 `flags` 字段中置起 VIRTIO_RTC_FLAG_ALARM_ENABLED 标志，否则清掉它。

对于 VIRTIO_RTC_REQ_READ_ALARM，以及本规范列出的任何时钟类型，`alarm_time` 字段设备**必须**以纳秒为单位。

对于 VIRTIO_RTC_REQ_SET_ALARM，设备**必须**接受任何 `alarm_time` 取值。

若设备对 VIRTIO_RTC_REQ_SET_ALARM 给出 status VIRTIO_RTC_S_OK，**必须**把闹钟时间设为 `alarm_time` 字段所表示的时间。

若设备对 VIRTIO_RTC_REQ_SET_ALARM 给出 status VIRTIO_RTC_S_OK，且 `flags` 字段中置起了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备**必须**启用闹钟。

若设备对 VIRTIO_RTC_REQ_SET_ALARM 给出 status VIRTIO_RTC_S_OK，且 `flags` 字段中清掉了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备**必须**禁用闹钟。

若设备对 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 给出 status VIRTIO_RTC_S_OK，且 `flags` 字段中置起了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备**必须**启用闹钟。

若设备对 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 给出 status VIRTIO_RTC_S_OK，且 `flags` 字段中清掉了 VIRTIO_RTC_FLAG_ALARM_ENABLED，设备**必须**禁用闹钟。

若设备对 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 给出 status VIRTIO_RTC_S_OK，设备**必须**保留闹钟时间。

#### 闹钟通知

如果存在 alarmq，驱动应当在其上放入可用缓冲区，供设备发送闹钟通知。alarmq 的所有字段都是设备可写的。alarmq 使用公共的通知头部。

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

`clock_id` 通过其关联时钟标识已到期的闹钟。

(drivernormative:device-types-rtc-device-device-operation-alarm-operation-alarm-notifications)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### 驱动要求：闹钟通知

若协商了 VIRTIO_RTC_F_ALARM，驱动**应当**在 alarmq 中放入缓冲区。

对于 alarmq 通知，驱动**必须**在 alarmq 缓冲区的设备可写部分留出足够空间。

若驱动收到 VIRTIO_RTC_NOTIF_ALARM 通知，**应当**去读关联时钟，而不是假定驱动最后设置的闹钟时间已到。

(devicenormative:device-types-rtc-device-device-operation-alarm-operation-alarm-notifications)=
```{rst-class} virtio-normative virtio-device-normative
```
##### 设备要求：闹钟通知

对于不支持闹钟消息的时钟，设备**不得**使用 VIRTIO_RTC_NOTIF_ALARM 通知。

[^fn1]: 否则会妨碍从挂起状态恢复以及错误恢复。

[^fn2]: 对 1970 年及以后的历元来说，这意味着 `le64 clock_reading` 字段
    至少能表示到 2553 年的时间。

[^fn3]: 交叉时间戳与 Linux 内核中的 ptp_kvm 机制类似。

[^fn4]: 驱动可能在启动或从睡眠恢复时复位设备。这时候设备保留闹钟时间
    是有道理的，就像其他闹钟那样。

[^fn5]: 闹钟到期事件始终由设备负责检测。这样驱动就不必去盘算
    什么时候该轮询闹钟到期。

[^fn6]: 这样可以避免一种情况：时钟在闹钟到期之后、驱动恢复运行之前
    回跳，导致驱动错过该闹钟。这也有利于多个不同的驱动共用同一个
    设备，比如引导程序里的驱动和操作系统里的驱动。
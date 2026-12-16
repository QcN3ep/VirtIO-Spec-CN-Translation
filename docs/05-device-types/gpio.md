(sec:device-types-gpio-device)=
# GPIO 设备

Virtio GPIO 设备是一个虚拟的通用输入输出设备，支持数量可变的具名 I/O 线，这些线可以配置为输入模式，也可以配置为输出模式（逻辑低电平 0 或高电平 1）。

(sec:device-types-gpio-device-device-id)=
## 设备 ID

41

(sec:device-types-gpio-device-virtqueues)=
## virtqueue

0
: requestq

1
: eventq

只有协商了 `VIRTIO_GPIO_F_IRQ` 特性，`eventq` virtqueue 才存在。

(sec:device-types-gpio-device-feature-bits)=
## 特性位

VIRTIO_GPIO_F_IRQ (0)
: 设备支持 GPIO 线上的中断。

(sec:device-types-gpio-device-device-configuration-layout)=
## 设备配置布局

GPIO 设备使用下面的配置结构布局：

```c
struct virtio_gpio_config {
    le16 ngpio;
    u8 padding[2];
    le32 gpio_names_size;
};
```

`ngpio`
: 设备支持的 GPIO 线总数。

`padding`
: 没有意义，保留备将来使用。设备把它置为零。

`gpio_names_size`
: gpio-names 内存块的大小（字节），驱动可以用
      `VIRTIO_GPIO_MSG_GET_LINE_NAMES` 消息取得这块内存。若设备
      不支持为 GPIO 线命名，则把它置为 0。

(sec:device-types-gpio-device-device-initialization)=
## 设备初始化

- 驱动配置并初始化 `requestq` virtqueue。

- 如果协商了 `VIRTIO_GPIO_F_IRQ` 特性，驱动配置并初始化
      `eventq` virtqueue。

(sec:device-types-gpio-device-requestq-operation)=
## 设备操作：requestq

驱动用 `requestq` virtqueue 向设备发送消息。每次发送一对缓冲区：请求（由驱动填写）和响应（稍后由设备填写）。设备随后把响应缓冲区填好，交还给驱动。

```c
struct virtio_gpio_request {
    le16 type;
    le16 gpio;
    le32 value;
};
```

该结构的所有字段都由驱动写入、由设备读取。

`type`
: GPIO 消息类型，即某个 `VIRTIO_GPIO_MSG_*` 值。

`gpio`
: GPIO 线编号，即 0 <= `gpio` < `ngpio`。

`value`
: 与消息相关的值。

```c
struct virtio_gpio_response {
    u8 status;
    u8 value;
};

/* Possible values of the status field */
#define VIRTIO_GPIO_STATUS_OK                   0x0
#define VIRTIO_GPIO_STATUS_ERR                  0x1
```

该结构的所有字段都由设备写入、由驱动读取。

`status`
: GPIO 消息的状态：成功为 `VIRTIO_GPIO_STATUS_OK`，失败为
      `VIRTIO_GPIO_STATUS_ERR`。

`value`
: 与消息相关的值。

下面是 virtio gpio 规范支持的消息列表。

```c
/* GPIO message types */
#define VIRTIO_GPIO_MSG_GET_LINE_NAMES          0x0001
#define VIRTIO_GPIO_MSG_GET_DIRECTION           0x0002
#define VIRTIO_GPIO_MSG_SET_DIRECTION           0x0003
#define VIRTIO_GPIO_MSG_GET_VALUE               0x0004
#define VIRTIO_GPIO_MSG_SET_VALUE               0x0005
#define VIRTIO_GPIO_MSG_SET_IRQ_TYPE            0x0006

/* GPIO Direction types */
#define VIRTIO_GPIO_DIRECTION_NONE              0x00
#define VIRTIO_GPIO_DIRECTION_OUT               0x01
#define VIRTIO_GPIO_DIRECTION_IN                0x02

/* GPIO interrupt types */
#define VIRTIO_GPIO_IRQ_TYPE_NONE               0x00
#define VIRTIO_GPIO_IRQ_TYPE_EDGE_RISING        0x01
#define VIRTIO_GPIO_IRQ_TYPE_EDGE_FALLING       0x02
#define VIRTIO_GPIO_IRQ_TYPE_EDGE_BOTH          0x03
#define VIRTIO_GPIO_IRQ_TYPE_LEVEL_HIGH         0x04
#define VIRTIO_GPIO_IRQ_TYPE_LEVEL_LOW          0x08
```

(sec:device-types-gpio-device-requestq-operation-get-line-names)=
### requestq 操作：取线路名称

驱动发送这条消息，会收到一串以零结尾的字符串，每个字符串是某条 GPIO 线的名称，按 GPIO 线编号递增排列。GPIO 线的名称是可选的，可能只给一部分线路命名。某条线没有名称时，必须为它留出一个零字节。有名称时，名称字符串必须以零结尾，且在同一 GPIO 设备内必须唯一。GPIO 线的名称用 7 位 ASCII 编码。

这些名称最好是系统中有实际含义的生产者名称，能说明线路的用途。例如 "MMC-CD"、"Red LED Vdd"、"ethernet reset" 都是合适的线路名，因为它们说明了这条线用来做什么；而 "GPIO0" 就不是个好名字。

下面是一个例子：某 GPIO 设备有 10 条 GPIO 线，只给 0 号线（"MMC-CD"）、5 号线（"Red LED Vdd"）和 7 号线（"ethernet reset"）提供了名称，此时 gpio-names 内存块可能是这个样子。

```c
u8 gpio_names[] = {
    'M', 'M', 'C', '-', 'C', 'D', 0,
    0,
    0,
    0,
    0,
    'R', 'e', 'd', ' ', 'L', 'E', 'D', ' ', 'V', 'd', 'd', 0,
    0,
    'E', 't', 'h', 'e', 'r', 'n', 'e', 't', ' ', 'r', 'e', 's', 'e', 't', 0,
    0,
    0
};
```

如果设备支持这条消息，就把 `gpio_names_size` 设为非零值；否则必须置为零。

这条消息的响应结构布局不同，因为设备还要返回 `gpio_names` 数组。

```c
struct virtio_gpio_response_N {
    u8 status;
    u8 value[N];
};
```

驱动必须在 `struct virtio_gpio_response_N` 中为 `value[N]` 分配 N 字节，其中 N = `gpio_names_size`。

::::{list-table}
:header-rows: 1

* - **请求**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_GET_LINE_NAMES`
  - 0
  - 0
::::

::::{list-table}
:header-rows: 1

* - **响应**
  - `status`
  - `value[N]`
  - `其中 N 为`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - gpio-names
  - `gpio_names_size`
::::

(sec:device-types-gpio-device-requestq-operation-get-direction)=
### requestq 操作：取方向

驱动发送这条消息，请设备返回某条线配置的方向。

::::{list-table}
:header-rows: 1

* - **请求**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_GET_DIRECTION`
  - 线路编号
  - 0
::::

::::{list-table}
:header-rows: 1

* - **响应**
  - `status`
  - `value`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - 0 = 无方向，1 = 输出，2 = 输入
::::

(sec:device-types-gpio-device-requestq-operation-set-direction)=
### requestq 操作：设置方向

驱动发送这条消息，请设备配置某条线的方向。驱动可以把方向设为 `VIRTIO_GPIO_DIRECTION_IN` 或 `VIRTIO_GPIO_DIRECTION_OUT`，这会同时激活该线路；也可以设为 `VIRTIO_GPIO_DIRECTION_NONE`，这会停用该线路。

驱动在用 `VIRTIO_GPIO_MSG_SET_VALUE` 消息设置好该 GPIO 线的值之后，再把它设为输出方向，以免出现意外的行为。

::::{list-table}
:header-rows: 1

* - **请求**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_SET_DIRECTION`
  - 线路编号
  - 0 = 无方向，1 = 输出，2 = 输入
::::

::::{list-table}
:header-rows: 1

* - **响应**
  - `status`
  - `value`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - 0
::::

(sec:device-types-gpio-device-requestq-operation-get-value)=
### requestq 操作：取值

驱动发送这条消息，请设备返回某条线上当前感知到的值。

::::{list-table}
:header-rows: 1

* - **请求**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_GET_VALUE`
  - 线路编号
  - 0
::::

::::{list-table}
:header-rows: 1

* - **响应**
  - `status`
  - `value`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - 0 = 低电平，1 = 高电平
::::

(sec:device-types-gpio-device-requestq-operation-set-value)=
### requestq 操作：设置值

驱动发送这条消息，请设备设置某条线的值。这条线可能已经配置为输出，也可能稍后才配置为输出；等到那时，设备必须使用这个输出值。

::::{list-table}
:header-rows: 1

* - **请求**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_SET_VALUE`
  - 线路编号
  - 0 = 低电平，1 = 高电平
::::

::::{list-table}
:header-rows: 1

* - **响应**
  - `status`
  - `value`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - 0
::::

(sec:device-types-gpio-device-requestq-operation-set-irq-type)=
### requestq 操作：设置中断类型

只有协商了 `VIRTIO_GPIO_F_IRQ` 特性，才允许发这个请求。

中断配置分成两步：一是设备侧中断的启用或禁用，二是驱动侧中断投递的屏蔽或取消屏蔽。这个请求只涉及设备侧中断的启用与禁用；屏蔽和取消屏蔽由另一个请求完成，走的是 `eventq` virtqueue。

驱动通过 `requestq` virtqueue 发送 `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` 消息，启用或禁用某条 GPIO 线在设备侧的中断。

驱动把这个消息的触发类型设为 `VIRTIO_GPIO_IRQ_TYPE_NONE` 以外的任意合法值，就是为这条 GPIO 线启用中断。不过此时中断还没有在驱动侧取消屏蔽。对于边沿触发类型，设备应当从此刻起锁存中断事件，等中断取消屏蔽后再通知驱动。对于电平触发类型，设备应当在感知到线路上的中断信号、且该线路的中断已取消屏蔽后通知驱动。

驱动把这个消息的触发类型设为 `VIRTIO_GPIO_IRQ_TYPE_NONE`，就是禁用该 GPIO 线的中断。设备应当丢弃与之相关的所有已锁存中断事件。要更改一个已启用中断的触发类型，驱动应当先禁用该中断，再用合适的触发类型重新启用。

中断在初始化时处于屏蔽状态，驱动通过在 `eventq` virtqueue 上为某条 GPIO 线排入一对缓冲区（类型分别为 `virtio_gpio_irq_request` 和 `virtio_gpio_irq_response`）来取消屏蔽。驱动想为哪条 GPIO 线配置中断，就必须为哪条线单独排入一对缓冲区。驱动把一个已启用的中断取消屏蔽之后，设备就可以在 GPIO 线上出现活动中断信号时通知驱动：把 `struct virtio_gpio_irq_response` 缓冲区的 `status` 更新为 `VIRTIO_GPIO_IRQ_STATUS_VALID`，并把更新后的缓冲区交还驱动。此时中断会自动重新被屏蔽，直到缓冲区再次可用为止。

GPIO 线的中断在驱动启用它之前，不应当被取消屏蔽。

如果中断被驱动禁用（把触发类型设为 `VIRTIO_GPIO_IRQ_TYPE_NONE`），或者在尚未启用的情况下就被取消屏蔽，设备应当把 `status` 字段设为 `VIRTIO_GPIO_IRQ_STATUS_INVALID`，并通过 `eventq` virtqueue 把该 GPIO 线未使用的那对缓冲区交还。这同时也会屏蔽中断。

::::{list-table}
:header-rows: 1

* - **请求**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_SET_IRQ_TYPE`
  - 线路编号
  - 某个 `VIRTIO_GPIO_IRQ_TYPE_*`
::::

::::{list-table}
:header-rows: 1

* - **响应**
  - `status`
  - `value`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - 0
::::

(sec:device-types-gpio-device-requestq-operation-message-flow)=
### requestq 操作：消息流程

- 驱动按具体消息类型的要求填好 `struct virtio_gpio_request` 缓冲区的
      所有字段后，把 `struct virtio_gpio_request` 和
      `virtio_gpio_response` 两个缓冲区排入 `requestq` virtqueue。

- 驱动通知设备 `requestq` virtqueue 上有缓冲区。

- 设备收到驱动的消息后加以处理，并填好 `struct virtio_gpio_response`
      缓冲区（从驱动那里收到的那个）的所有字段。成功时 `status` 必须
      置为 `VIRTIO_GPIO_STATUS_OK`，失败时置为 `VIRTIO_GPIO_STATUS_ERR`。

- 设备把缓冲区放回 `requestq` virtqueue，并通知驱动。

- 驱动取回缓冲区，处理 `virtio_gpio_response` 中的响应。

- 对同一条或不同的 GPIO 线，驱动可以并行发送多条消息。

(drivernormative:device-types-gpio-device-requestq-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：requestq 操作

- 驱动**必须**在 `requestq` virtqueue 上发送消息。

- 每向设备发送一条消息，驱动**必须**同时排入 `struct virtio_gpio_request`
      和 `virtio_gpio_response`。

- `struct virtio_gpio_request` 缓冲区**必须**由驱动填写，对设备**必须**
      是只读的。

- `struct virtio_gpio_response` 缓冲区**必须**由设备填写，且**必须**
      对设备可写。

- 对同一条或不同的 GPIO 线，驱动**可以**并行发送多条消息。

- 若未协商 `VIRTIO_GPIO_F_IRQ` 特性，驱动**不得**发送中断消息。

- 对于配置为输出的 GPIO 线，驱动**不得**发送中断消息。

- 驱动用完某条配置了中断的 GPIO 线之后，**必须**把中断触发类型设为
      `VIRTIO_GPIO_IRQ_TYPE_NONE`。

- 要更改已启用中断的触发类型，驱动**必须**先禁用该中断，再用合适的
      触发类型重新启用。

(devicenormative:device-types-gpio-device-requestq-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：requestq 操作

- 把 `struct virtio_gpio_response` 交还驱动之前，设备**必须**填好它的所有字段。

- 收到驱动的配置请求时，设备**必须**填好 `struct virtio_gpio_config` 的所有字段。

- 若设备没有为各条 GPIO 线实现名称，**必须**把 `struct virtio_gpio_config`
      中的 `gpio_names_size` 字段置为零。

- 若设备为各条 GPIO 线实现了名称，**必须**把 `struct virtio_gpio_config`
      中的 `gpio_names_size` 字段设为 gpio-names 内存块的字节大小。
      各字符串**必须**以零结尾，且在 GPIO 设备内唯一（如果提供了名称的话）。

- 对同一条 GPIO 线的多条消息，设备**必须**按顺序处理，并按它们在
      virtqueue 上被收到的顺序回应。

- 对不同 GPIO 线的消息，设备**可以**乱序、并行处理，也**可以**乱序
      把响应发给驱动。

- 驱动一旦请求把某条 GPIO 线的方向设为 `VIRTIO_GPIO_DIRECTION_NONE`，
      设备**必须**丢弃该线路对应的所有状态信息。

- 若中断已启用但仍处于屏蔽状态，设备**必须**锁存边沿中断。

- 若中断已启用但仍处于屏蔽状态，设备**不得**锁存电平中断。

- 某条 GPIO 线的中断一旦被禁用，设备**必须**丢弃该线已锁存的任何中断。

(sec:device-types-gpio-device-eventq-operation)=
## 设备操作：eventq

`eventq` virtqueue 由驱动用来取消中断屏蔽，由设备用来把新感知到的中断通知驱动。要为某条 GPIO 线取消中断屏蔽，驱动把一对缓冲区排入 `eventq` virtqueue：`struct virtio_gpio_irq_request`（由驱动填写）和 `struct virtio_gpio_irq_response`（稍后由设备填写）。驱动想为哪条 GPIO 线配置中断，就必须为哪条线单独排入一对缓冲区。设备感知到中断后，会把对应 GPIO 线的这对缓冲区交还，这同时也会屏蔽中断。驱动可以再次排入缓冲区，重新取消屏蔽。

```c
struct virtio_gpio_irq_request {
    le16 gpio;
};
```

该结构由驱动填写、由设备读取。

`gpio`
: GPIO 线编号，即 0 <= `gpio` < `ngpio`。

```c
struct virtio_gpio_irq_response {
    u8 status;
};

/* Possible values of the interrupt status field */
#define VIRTIO_GPIO_IRQ_STATUS_INVALID          0x0
#define VIRTIO_GPIO_IRQ_STATUS_VALID            0x1
```

该结构由设备填写、由驱动读取。

`status`
: 中断事件的状态：发生中断时为 `VIRTIO_GPIO_IRQ_STATUS_VALID`；中断
      被禁用后要把缓冲区交还驱动时，为 `VIRTIO_GPIO_IRQ_STATUS_INVALID`。

(sec:device-types-gpio-device-eventq-operation-message-flow)=
### eventq 操作：消息流程

- 某个客户端驱动请求 virtio-gpio 驱动为一条 GPIO 线启用中断，并把它
      配置成特定的触发类型。

- 驱动通过 `requestq` virtqueue 发送 `VIRTIO_GPIO_MSG_SET_IRQ_TYPE`
      消息，设备按请求的触发类型配置该 GPIO 线并启用中断。不过此时
      中断在投递上仍处于屏蔽状态。对于边沿触发类型，设备从此开始锁存中断。

- 驱动通过为这条 GPIO 线在 `eventq` virtqueue 上排入一对缓冲区来取消
      中断屏蔽。驱动也可以在启用中断之前就取消屏蔽，不过只有既取消屏蔽、
      又已启用，中断才会投递到驱动。

- 驱动通知设备 `eventq` virtqueue 上有新缓冲区。至此中断配置完毕。

- 设备在 GPIO 线上感知到活动中断后，从 `eventq` virtqueue 中找出匹配
      的缓冲区（按 GPIO 线编号匹配），把它的 `struct virtio_gpio_irq_response`
      缓冲区中的 `status` 更新为 `VIRTIO_GPIO_IRQ_STATUS_VALID`，
      并把这对缓冲区交还。这同时也会屏蔽中断。

- 设备通知驱动 `eventq` virtqueue 上有归还的缓冲区。

- 如果该 GPIO 线配置为电平中断，设备会忽略这条线上后续的任何中断
      信号，直到驱动再次让缓冲区可用、取消屏蔽为止。取消屏蔽之后，如果
      线上的中断信号依然有效，设备应当再次通知驱动。

- 如果该 GPIO 线配置为边沿中断，设备会锁存这条线上收到的中断，直到
      驱动再次让缓冲区可用、取消屏蔽为止。取消屏蔽之后，如果此前锁存过
      中断，设备应当再次通知驱动。

- 驱动收到设备通知后处理该中断。在驱动重新排入缓冲区之前，设备侧一直
      处于屏蔽状态。

- 在典型的客户机操作系统内核中，virtio-gpio 驱动会通知与该 GPIO 线
      关联的客户端驱动来处理事件。对于电平触发中断，客户端驱动应当在其
      源头把事件彻底处理并确认，让线路回到非活动状态，然后再取消屏蔽，
      以免出现虚假中断。

- 中断处理完毕，驱动可以为这条 GPIO 线排入一对缓冲区，再次取消屏蔽。

- 驱动也可以通过发送触发类型为 `VIRTIO_GPIO_IRQ_TYPE_NONE` 的
      `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` 消息禁用中断。这种情况下，设备
      应当把 `status` 字段置为 `VIRTIO_GPIO_IRQ_STATUS_INVALID`，
      然后交还该 GPIO 线未使用的那对缓冲区。

(drivernormative:device-types-gpio-device-eventq-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：eventq 操作

- 驱动**必须**既启用又取消屏蔽中断，才能收到该中断的通知。

- 驱动**必须**先启用中断，再取消屏蔽。

- 要取消屏蔽，驱动**必须**为每条 GPIO 线单独在 `eventq` virtqueue 上
      排入一对缓冲区。

- 驱动**不得**为同一条 GPIO 线在 `eventq` virtqueue 上加入多对缓冲区。

(devicenormative:device-types-gpio-device-eventq-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：eventq 操作

- 除非某条 GPIO 线的中断已由驱动既取消屏蔽又启用，设备**不得**把该线的
      中断事件发给驱动。

- 收到触发类型为 `VIRTIO_GPIO_IRQ_TYPE_NONE` 的
      `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` 消息时，若此前收到过缓冲区，设备
      **必须**在把 `status` 字段置为 `VIRTIO_GPIO_IRQ_STATUS_INVALID`
      之后交还它们。
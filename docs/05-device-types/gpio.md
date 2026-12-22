(sec:device-types-gpio-device)=
# GPIO 设备

Virtio GPIO 设备是一种虚拟的通用输入/输出设备，支持数量可变的具名 I/O 线；这些线可以配置为输入模式，也可以配置为逻辑电平为低（0）或高（1）的输出模式。

(sec:device-types-gpio-device-device-id)=
## 设备 ID

41

(sec:device-types-gpio-device-virtqueues)=
## virtqueue

- 0：requestq
- 1：eventq

只有在协商了 `VIRTIO_GPIO_F_IRQ` 特性时，`eventq` virtqueue 才可用。

(sec:device-types-gpio-device-feature-bits)=
## 特性位

VIRTIO_GPIO_F_IRQ (0)
: 设备支持 GPIO 线上的中断。

(sec:device-types-gpio-device-device-configuration-layout)=
## 设备配置布局

GPIO 设备使用以下配置结构布局：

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
: 没有含义，保留供将来使用。设备将其设置为零。

`gpio_names_size`
: gpio-names 内存块的大小（字节），驱动可以通过 `VIRTIO_GPIO_MSG_GET_LINE_NAMES` 消息获取该内存块。如果设备不支持 GPIO 线名称，则将该字段设置为 0。

(sec:device-types-gpio-device-device-initialization)=
## 设备初始化

- 驱动配置并初始化 `requestq` virtqueue。
- 如果协商了 `VIRTIO_GPIO_F_IRQ` 特性，驱动配置并初始化 `eventq` virtqueue。

(sec:device-types-gpio-device-requestq-operation)=
## 设备操作：requestq

驱动使用 `requestq` virtqueue 向设备发送消息。驱动向设备发送一对缓冲区：请求（由驱动填写）和响应（稍后由设备填写）。设备随后填写响应缓冲区，并将其发回给驱动。

```c
struct virtio_gpio_request {
    le16 type;
    le16 gpio;
    le32 value;
};
```

该结构的所有字段都由驱动设置、由设备读取。

`type`
: GPIO 消息类型，即 `VIRTIO_GPIO_MSG_*` 值之一。

`gpio`
: GPIO 线编号，即 0 <= `gpio` < `ngpio`。

`value`
: 与具体消息相关的值。

```c
struct virtio_gpio_response {
    u8 status;
    u8 value;
};

/* Possible values of the status field */
#define VIRTIO_GPIO_STATUS_OK                   0x0
#define VIRTIO_GPIO_STATUS_ERR                  0x1
```

该结构的所有字段都由设备设置、由驱动读取。

`status`
: GPIO 消息的状态：成功时为 `VIRTIO_GPIO_STATUS_OK`，失败时为 `VIRTIO_GPIO_STATUS_ERR`。

`value`
: 与具体消息相关的值。

下面是 virtio gpio 规范所支持的消息列表。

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
### requestq 操作：获取线路名称

驱动发送此消息，以接收一串以零结尾的字符串，其中每个字符串表示一条 GPIO 线的名称，按 GPIO 线编号递增的顺序排列。GPIO 线名称是可选的，可能只为部分 GPIO 线提供。如果某条 GPIO 线没有名称，则必须为其提供一个零字节。如果有名称，名称字符串必须以零结尾，并且该名称在 GPIO 设备内必须唯一。GPIO 线名称采用 7 位 ASCII 编码。

这些 GPIO 线名称应是对系统最有意义的生产者名称，例如能表明用途的名称。例如，"MMC-CD"、"Red LED Vdd" 和 "ethernet reset" 都是合理的线路名称，因为它们描述了该线路的用途；而 "GPIO0" 则不是一个好的 GPIO 线名称。

下面的示例展示了 gpio-names 内存块可能的样子：该 GPIO 设备有 10 条 GPIO 线，仅为 0 号线（"MMC-CD"）、5 号线（"Red LED Vdd"）和 7 号线（"ethernet reset"）提供了名称。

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

如果设备支持此消息，则将 `gpio_names_size` 设置为非零值；否则必须将其设置为零。

此消息类型的响应结构采用不同的布局，因为设备需要返回 `gpio_names` 数组。

```c
struct virtio_gpio_response_N {
    u8 status;
    u8 value[N];
};
```

驱动必须在 `struct virtio_gpio_response_N` 中为 `value[N]` 缓冲区分配 N 字节，其中 N = `gpio_names_size`。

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
  - `N` 的取值
* -
  - `VIRTIO_GPIO_STATUS_*`
  - gpio-names
  - `gpio_names_size`
::::

(sec:device-types-gpio-device-requestq-operation-get-direction)=
### requestq 操作：获取方向

驱动发送此消息，请求设备返回某条线路所配置的方向。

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

驱动发送此消息，请求设备配置某条线路的方向。驱动可以将方向设置为 `VIRTIO_GPIO_DIRECTION_IN` 或 `VIRTIO_GPIO_DIRECTION_OUT`，这同时会激活该线路；也可以设置为 `VIRTIO_GPIO_DIRECTION_NONE`，这会停用该线路。

驱动应先使用 `VIRTIO_GPIO_MSG_SET_VALUE` 消息设置该 GPIO 线的值，再将该线路的方向设置为输出，以避免任何意外行为。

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
### requestq 操作：获取值

驱动发送此消息，请求设备返回在某条线路上当前检测到的值。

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

驱动发送此消息，请求设备设置某条线路的值。该线路可能已配置为输出，也可能稍后才配置为输出；届时设备必须为该线路使用此输出值。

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

只有在协商了 `VIRTIO_GPIO_F_IRQ` 特性时，才允许发送此请求。

中断配置分为两步：在设备侧启用或禁用中断，以及在驱动侧屏蔽或取消屏蔽中断的投递。此请求只涉及在设备侧启用或禁用中断；中断的屏蔽和取消屏蔽由另一个通过 `eventq` virtqueue 进行的请求处理。

驱动通过 `requestq` virtqueue 发送 `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` 消息，以在设备侧启用或禁用某条 GPIO 线的中断。

驱动发送此消息并将触发类型设置为 `VIRTIO_GPIO_IRQ_TYPE_NONE` 以外的任一有效值，即可为某条 GPIO 线启用中断，但这并不会在驱动侧取消对该中断投递的屏蔽。对于边沿触发类型，设备应从此刻起锁存中断事件，并在中断取消屏蔽后将其通知驱动。对于电平触发类型，设备应在检测到线路上的中断信号且该线路的中断已取消屏蔽时通知驱动。

驱动发送此消息并将触发类型设置为 `VIRTIO_GPIO_IRQ_TYPE_NONE`，即可禁用某条 GPIO 线的中断。设备应丢弃与之关联的所有已锁存中断事件。若要更改已启用中断的触发类型，驱动应先禁用该中断，再以适当的触发类型重新启用。

中断在初始化时处于屏蔽状态，驱动通过在 `eventq` virtqueue 上为某条 GPIO 线排入一对类型分别为 `virtio_gpio_irq_request` 和 `virtio_gpio_irq_response` 的缓冲区来取消屏蔽。对于驱动希望配置中断的每条 GPIO 线，必须分别排入一对缓冲区。驱动将一个已启用的中断取消屏蔽后，设备即可把 GPIO 线上的活动中断信号通知驱动，具体做法是将 `struct virtio_gpio_irq_response` 缓冲区的 `status` 更新为 `VIRTIO_GPIO_IRQ_STATUS_VALID`，并把更新后的缓冲区返回给驱动。此时中断会被自动屏蔽，直到设备再次获得可用的缓冲区为止。

在驱动启用某条 GPIO 线的中断之前，不应取消对该中断的屏蔽。

如果驱动禁用了中断（将触发类型设置为 `VIRTIO_GPIO_IRQ_TYPE_NONE`），或者中断在未先启用的情况下被取消屏蔽，设备应将 `status` 字段设置为 `VIRTIO_GPIO_IRQ_STATUS_INVALID`，然后通过 `eventq` virtqueue 返回该 GPIO 线所有未使用的缓冲区对。这同时也会屏蔽该中断。

::::{list-table}
:header-rows: 1

* - **请求**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_SET_IRQ_TYPE`
  - 线路编号
  - `VIRTIO_GPIO_IRQ_TYPE_*` 之一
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

- 驱动按具体消息类型的定义填写 `struct virtio_gpio_request` 缓冲区的所有字段后，将 `struct virtio_gpio_request` 和 `virtio_gpio_response` 缓冲区排入 `requestq` virtqueue。
- 驱动通知设备 `requestq` virtqueue 上有缓冲区。
- 设备收到驱动的消息后对其进行处理，并填写（从驱动收到的）`struct virtio_gpio_response` 缓冲区的所有字段。成功时，`status` 必须设置为 `VIRTIO_GPIO_STATUS_OK`；失败时，必须设置为 `VIRTIO_GPIO_STATUS_ERR`。
- 设备将缓冲区放回 `requestq` virtqueue，并就此通知驱动。
- 驱动取回缓冲区，并处理在 `virtio_gpio_response` 缓冲区中收到的响应。
- 驱动可以针对同一条或不同的 GPIO 线并行发送多条消息。

(drivernormative:device-types-gpio-device-requestq-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：requestq 操作

- 驱动**必须**在 `requestq` virtqueue 上发送消息。
- 对于发送给设备的每条消息，驱动**必须**同时排入 `struct virtio_gpio_request` 和 `virtio_gpio_response`。
- `struct virtio_gpio_request` 缓冲区**必须**由驱动填写，并且对设备**必须**是只读的。
- `struct virtio_gpio_response` 缓冲区**必须**由设备填写，并且对设备**必须**是可写的。
- 驱动**可以**针对同一条或不同的 GPIO 线并行发送多条消息。
- 如果未协商 `VIRTIO_GPIO_F_IRQ` 特性，驱动**不得**发送中断消息。
- 对于配置为输出的 GPIO 线，驱动**不得**发送中断消息。
- 驱动用完某条配置了中断的 GPIO 线之后，**必须**将中断触发类型设置为 `VIRTIO_GPIO_IRQ_TYPE_NONE`。
- 若要更改已启用中断的触发类型，驱动**必须**先禁用该中断，再以适当的触发类型重新启用。

(devicenormative:device-types-gpio-device-requestq-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：requestq 操作

- 设备**必须**在把 `struct virtio_gpio_response` 发回驱动之前设置其所有字段。
- 设备收到驱动的配置请求时，**必须**设置 `struct virtio_gpio_config` 的所有字段。
- 如果设备没有为各条 GPIO 线实现名称，**必须**将 `struct virtio_gpio_config` 中的 `gpio_names_size` 字段设置为零。
- 如果设备为各条 GPIO 线实现了名称，**必须**将 `struct virtio_gpio_config` 中的 `gpio_names_size` 字段设置为 gpio-names 内存块的大小（字节）。这些字符串**必须**以零结尾，并且（如果提供的话）在该 GPIO 设备内唯一。
- 对于同一条 GPIO 线的多条消息，设备**必须**依次处理，并按照在 virtqueue 上收到它们的顺序作出响应。
- 对于不同 GPIO 线的消息，设备**可以**乱序、并行处理，并且**可以**乱序向驱动发送消息的响应。
- 一旦驱动请求将某条 GPIO 线的方向设置为 `VIRTIO_GPIO_DIRECTION_NONE`，设备**必须**丢弃与该线路对应的所有状态信息。
- 如果中断已启用但仍处于屏蔽状态，设备**必须**锁存边沿中断。
- 如果中断已启用但仍处于屏蔽状态，设备**不得**锁存电平中断。
- 一旦某条 GPIO 线的中断被禁用，设备**必须**丢弃该线路所有已锁存的中断。

(sec:device-types-gpio-device-eventq-operation)=
## 设备操作：eventq

驱动使用 `eventq` virtqueue 取消中断屏蔽，设备使用它把新检测到的中断通知驱动。为了取消某条 GPIO 线的中断屏蔽，驱动将一对缓冲区排入 `eventq` virtqueue：`struct virtio_gpio_irq_request`（由驱动填写）和 `struct virtio_gpio_irq_response`（稍后由设备填写）。对于驱动希望配置中断的每条 GPIO 线，必须分别排入一对缓冲区。设备检测到中断时，会返回相应 GPIO 线的这对缓冲区，这同时也会屏蔽中断。驱动可以再次排入这些缓冲区，以取消中断屏蔽。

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
: 中断事件的状态：发生中断时为 `VIRTIO_GPIO_IRQ_STATUS_VALID`；中断被禁用后将缓冲区返回给驱动时为 `VIRTIO_GPIO_IRQ_STATUS_INVALID`。

(sec:device-types-gpio-device-eventq-operation-message-flow)=
### eventq 操作：消息流程

- 某个客户端驱动请求 virtio-gpio 驱动为一条 GPIO 线启用中断，并将其配置为特定的触发类型。
- 驱动通过 `requestq` virtqueue 发送 `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` 消息，设备按所请求的触发类型配置该 GPIO 线并启用中断。但此时中断的投递仍处于屏蔽状态。对于边沿触发类型，设备必须从此刻起锁存中断。
- 驱动通过为该 GPIO 线向 `eventq` virtqueue 排入一对缓冲区来取消中断屏蔽。驱动也可以在启用中断之前执行此操作，但中断必须既已取消屏蔽又已启用，才会投递到驱动。
- 驱动通知设备 `eventq` virtqueue 上有新的缓冲区。至此，中断配置完毕。
- 设备检测到 GPIO 线上的活动中断后，从 `eventq` virtqueue 中找到（按 GPIO 线编号）匹配的缓冲区，将其 `struct virtio_gpio_irq_response` 缓冲区的 `status` 更新为 `VIRTIO_GPIO_IRQ_STATUS_VALID`，并将这对缓冲区返回给设备。[^tn-eventq-return]这同时也会屏蔽该中断。
- 设备通知驱动 `eventq` virtqueue 上有返回的缓冲区。
- 如果该 GPIO 线配置为电平中断，设备将忽略该线上后续的任何中断信号，直到驱动通过向设备提供可用的缓冲区再次取消中断屏蔽为止。中断再次取消屏蔽后，如果该线上的中断仍处于活动状态，设备必须再次通知驱动。
- 如果该 GPIO 线配置为边沿中断，设备将锁存该线上收到的中断，直到驱动通过向设备提供可用的缓冲区再次取消中断屏蔽为止。中断再次取消屏蔽后，如果此前锁存过中断，设备必须再次通知驱动。
- 驱动收到设备的通知后处理该中断。在驱动再次排入缓冲区之前，该中断在设备侧一直处于屏蔽状态。
- 在典型的客户机操作系统内核中，virtio-gpio 驱动会通知与该 GPIO 线关联的客户端驱动处理该事件。对于电平触发中断，客户端驱动必须在中断再次取消屏蔽之前，在事件源处完整处理并确认该事件，使线路回到非活动状态，以免产生虚假中断。
- 中断处理完毕后，驱动可以为该 GPIO 线排入一对缓冲区，以再次取消中断屏蔽。
- 驱动也可以通过发送触发类型为 `VIRTIO_GPIO_IRQ_TYPE_NONE` 的 `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` 消息来禁用中断。在这种情况下，设备必须将 `status` 字段设置为 `VIRTIO_GPIO_IRQ_STATUS_INVALID`，然后返回该 GPIO 线未使用的缓冲区对。

(drivernormative:device-types-gpio-device-eventq-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：eventq 操作

- 驱动**必须**既启用又取消屏蔽中断，才能收到该中断的通知。
- 驱动**必须**先启用中断，再取消屏蔽。
- 要取消中断屏蔽，驱动**必须**为每条 GPIO 线分别向 `eventq` virtqueue 排入一对缓冲区。
- 驱动**不得**在 `eventq` virtqueue 上为同一条 GPIO 线加入多对缓冲区。

(devicenormative:device-types-gpio-device-eventq-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：eventq 操作

- 除非驱动已将某条 GPIO 线的中断既取消屏蔽又启用，否则设备**不得**向驱动发送该线的中断事件。
- 收到触发类型为 `VIRTIO_GPIO_IRQ_TYPE_NONE` 的 `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` 消息时，如果此前已收到缓冲区，设备**必须**将 `status` 字段设置为 `VIRTIO_GPIO_IRQ_STATUS_INVALID`，然后返回这些缓冲区。

[^tn-eventq-return]: **译注**　原文此处写作“返回给设备”。上文对 `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` 的说明中，设备更新 `status` 后将缓冲区返回给驱动。

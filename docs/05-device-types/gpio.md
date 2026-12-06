(sec:device-types-gpio-device)=
# GPIO Device

The Virtio GPIO device is a virtual General Purpose Input/Output device that
supports a variable number of named I/O lines, which can be configured in input
mode or in output mode with logical level low (0) or high (1).

(sec:device-types-gpio-device-device-id)=
## Device ID

41

(sec:device-types-gpio-device-virtqueues)=
## Virtqueues

0
: requestq

1
: eventq

The `eventq` virtqueue is available only if the `VIRTIO_GPIO_F_IRQ`
feature has been negotiated.

(sec:device-types-gpio-device-feature-bits)=
## Feature bits

VIRTIO_GPIO_F_IRQ (0)
: The device supports interrupts on GPIO lines.

(sec:device-types-gpio-device-device-configuration-layout)=
## Device configuration layout

GPIO device uses the following configuration structure layout:

```c
struct virtio_gpio_config {
    le16 ngpio;
    u8 padding[2];
    le32 gpio_names_size;
};
```

`ngpio`
: is the total number of GPIO lines supported by the device.

`padding`
: has no meaning and is reserved for future use. This is
      set to zero by the device.

`gpio_names_size`
: is the size of the gpio-names memory block in
      bytes, which can be fetched by the driver using the
      `VIRTIO_GPIO_MSG_GET_LINE_NAMES` message. The device sets this to
      0 if it doesn't support names for the GPIO lines.

(sec:device-types-gpio-device-device-initialization)=
## Device Initialization

- The driver configures and initializes the `requestq` virtqueue.

- The driver configures and initializes the `eventq` virtqueue, if the
      `VIRTIO_GPIO_F_IRQ` feature has been negotiated.

(sec:device-types-gpio-device-requestq-operation)=
## Device Operation: requestq

The driver uses the `requestq` virtqueue to send messages to the device.
The driver sends a pair of buffers, request (filled by driver) and response (to
be filled by device later), to the device. The device in turn fills the response
buffer and sends it back to the driver.

```c
struct virtio_gpio_request {
    le16 type;
    le16 gpio;
    le32 value;
};
```

All the fields of this structure are set by the driver and read by the device.

`type`
: is the GPIO message type, i.e. one of
      `VIRTIO_GPIO_MSG_*` values.

`gpio`
: is the GPIO line number, i.e. 0 <= `gpio` <
      `ngpio`.

`value`
: is a message specific value.

```c
struct virtio_gpio_response {
    u8 status;
    u8 value;
};

/* Possible values of the status field */
#define VIRTIO_GPIO_STATUS_OK                   0x0
#define VIRTIO_GPIO_STATUS_ERR                  0x1
```

All the fields of this structure are set by the device and read by the driver.

`status`
: of the GPIO message,
      `VIRTIO_GPIO_STATUS_OK` on success and `VIRTIO_GPIO_STATUS_ERR`
      on failure.

`value`
: is a message specific value.

Following is the list of messages supported by the virtio gpio specification.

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
### requestq Operation: Get Line Names

The driver sends this message to receive a stream of zero-terminated strings,
where each string represents the name of a GPIO line, present in increasing
order of the GPIO line numbers. The names of the GPIO lines are optional and may
be present only for a subset of GPIO lines. If missing, then a zero-byte must be
present for the GPIO line. If present, the name string must be zero-terminated
and the name must be unique within a GPIO Device. The names of the GPIO lines
are encoded in 7-bit ASCII.

These names of the GPIO lines should be most meaningful producer names for the
system, such as name indicating the usage. For example "MMC-CD", "Red LED Vdd"
and "ethernet reset" are reasonable line names as they describe what the line is
used for, while "GPIO0" is not a good name to give to a GPIO line.

Here is an example of how the gpio names memory block may look like for a GPIO
device with 10 GPIO lines, where line names are provided only for lines 0
("MMC-CD"), 5 ("Red LED Vdd") and 7 ("ethernet reset").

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

The device sets the `gpio_names_size` to a non-zero value if this message
is supported by the device, else it must be set to zero.

This message type uses different layout for the response structure, as the
device needs to return the `gpio_names` array.

```c
struct virtio_gpio_response_N {
    u8 status;
    u8 value[N];
};
```

The driver must allocate the `value[N]` buffer in the `struct virtio_gpio_response_N` for N bytes, where N = `gpio_names_size`.

::::{list-table}
:header-rows: 1

* - **Request**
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

* - **Response**
  - `status`
  - `value[N]`
  - `Where N is`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - gpio-names
  - `gpio_names_size`
::::

(sec:device-types-gpio-device-requestq-operation-get-direction)=
### requestq Operation: Get Direction

The driver sends this message to request the device to return a line's
configured direction.

::::{list-table}
:header-rows: 1

* - **Request**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_GET_DIRECTION`
  - line number
  - 0
::::

::::{list-table}
:header-rows: 1

* - **Response**
  - `status`
  - `value`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - 0 = none, 1 = output, 2 = input
::::

(sec:device-types-gpio-device-requestq-operation-set-direction)=
### requestq Operation: Set Direction

The driver sends this message to request the device to configure a line's
direction. The driver can either set the direction to
`VIRTIO_GPIO_DIRECTION_IN` or `VIRTIO_GPIO_DIRECTION_OUT`, which
also activates the line, or to `VIRTIO_GPIO_DIRECTION_NONE`, which
deactivates the line.

The driver should set the value of the GPIO line, using the
`VIRTIO_GPIO_MSG_SET_VALUE` message, before setting the direction of the
line to output to avoid any undesired behavior.

::::{list-table}
:header-rows: 1

* - **Request**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_SET_DIRECTION`
  - line number
  - 0 = none, 1 = output, 2 = input
::::

::::{list-table}
:header-rows: 1

* - **Response**
  - `status`
  - `value`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - 0
::::

(sec:device-types-gpio-device-requestq-operation-get-value)=
### requestq Operation: Get Value

The driver sends this message to request the device to return current value
sensed on a line.

::::{list-table}
:header-rows: 1

* - **Request**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_GET_VALUE`
  - line number
  - 0
::::

::::{list-table}
:header-rows: 1

* - **Response**
  - `status`
  - `value`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - 0 = low, 1 = high
::::

(sec:device-types-gpio-device-requestq-operation-set-value)=
### requestq Operation: Set Value

The driver sends this message to request the device to set the value of a line.
The line may already be configured for output or may get configured to output
later, at which point this output value must be used by the device for the line.

::::{list-table}
:header-rows: 1

* - **Request**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_SET_VALUE`
  - line number
  - 0 = low, 1 = high
::::

::::{list-table}
:header-rows: 1

* - **Response**
  - `status`
  - `value`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - 0
::::

(sec:device-types-gpio-device-requestq-operation-set-irq-type)=
### requestq Operation: Set IRQ Type

This request is allowed only if the `VIRTIO_GPIO_F_IRQ` feature has been
negotiated.

The interrupt configuration is divided into two steps, enabling or disabling of
the interrupt at the device and masking or unmasking of the interrupt for
delivery at the driver. This request only pertains to enabling or disabling of
the interrupt at the device, the masking and unmasking of the interrupt is
handled by a separate request that takes place over the `eventq`
virtqueue.

The driver sends the `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` message over the
`requestq` virtqueue to enable or disable interrupt for a GPIO line at
the device.

The driver sends this message with trigger type set to any valid value other
than `VIRTIO_GPIO_IRQ_TYPE_NONE`, to enable the interrupt for a GPIO line,
this doesn't unmask the interrupt for delivery at the driver though. For edge
trigger type, the device should latch the interrupt events from this point
onward and notify it to the driver once the interrupt is unmasked. For level
trigger type, the device should notify the driver once the interrupt signal on a
line is sensed and the interrupt is unmasked for the line.

The driver sends this message with trigger type set to
`VIRTIO_GPIO_IRQ_TYPE_NONE`, to disable the interrupt for a GPIO line. The
device should discard any latched interrupt event associated with it. In order
to change the trigger type of an already enabled interrupt, the driver should
first disable the interrupt and then re-enable it with appropriate trigger type.

The interrupts are masked at initialization and the driver unmasks them by
queuing a pair of buffers, of type `virtio_gpio_irq_request` and
`virtio_gpio_irq_response`, over the `eventq` virtqueue for a GPIO
line. A separate pair of buffers must be queued for each GPIO line, the driver
wants to configure for interrupts. Once an already enabled interrupt is unmasked
by the driver, the device can notify the driver of an active interrupt signal on
the GPIO line. This is done by updating the `struct virtio_gpio_irq_response` buffer's `status` with
`VIRTIO_GPIO_IRQ_STATUS_VALID` and returning the updated buffers to the
driver. The interrupt is masked automatically at this point until the buffers
are available again at the device.

The interrupt for a GPIO line should not be unmasked before being enabled by the
driver.

If the interrupt is disabled by the driver, by setting the trigger type to
`VIRTIO_GPIO_IRQ_TYPE_NONE`, or the interrupt is unmasked without being
enabled first, the device should return any unused pair of buffers for the GPIO
line, over the `eventq` virtqueue, after setting the `status` field
to `VIRTIO_GPIO_IRQ_STATUS_INVALID`. This also masks the interrupt.

::::{list-table}
:header-rows: 1

* - **Request**
  - `type`
  - `gpio`
  - `value`
* -
  - `VIRTIO_GPIO_MSG_SET_IRQ_TYPE`
  - line number
  - one of `VIRTIO_GPIO_IRQ_TYPE_*`
::::

::::{list-table}
:header-rows: 1

* - **Response**
  - `status`
  - `value`
* -
  - `VIRTIO_GPIO_STATUS_*`
  - 0
::::

(sec:device-types-gpio-device-requestq-operation-message-flow)=
### requestq Operation: Message Flow

- The driver enqueues `struct virtio_gpio_request` and
      `virtio_gpio_response` buffers to the `requestq` virtqueue,
      after filling all fields of the `struct virtio_gpio_request` buffer as
      defined by the specific message type.

- The driver notifies the device of the presence of buffers on the
      `requestq` virtqueue.

- The device, after receiving the message from the driver, processes it and
      fills all the fields of the `struct virtio_gpio_response` buffer
      (received from the driver). The `status` must be set to
      `VIRTIO_GPIO_STATUS_OK` on success and `VIRTIO_GPIO_STATUS_ERR`
      on failure.

- The device puts the buffers back on the `requestq` virtqueue and
      notifies the driver of the same.

- The driver fetches the buffers and processes the response received in the
      `virtio_gpio_response` buffer.

- The driver can send multiple messages in parallel for same or different
      GPIO line.

(drivernormative:device-types-gpio-device-requestq-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: requestq Operation

- The driver MUST send messages on the `requestq` virtqueue.

- The driver MUST queue both `struct virtio_gpio_request` and
      `virtio_gpio_response` for every message sent to the device.

- The `struct virtio_gpio_request` buffer MUST be filled by the driver
      and MUST be read-only for the device.

- The `struct virtio_gpio_response` buffer MUST be filled by the
      device and MUST be writable by the device.

- The driver MAY send multiple messages for same or different GPIO lines in
      parallel.

- The driver MUST NOT send IRQ messages if the `VIRTIO_GPIO_F_IRQ`
      feature has not been negotiated.

- The driver MUST NOT send IRQ messages for a GPIO line configured for
      output.

- The driver MUST set the IRQ trigger type to
      `VIRTIO_GPIO_IRQ_TYPE_NONE` once it is done using the GPIO line
      configured for interrupts.

- In order to change the trigger type of an already enabled interrupt, the
      driver MUST first disable the interrupt and then re-enable it with
      appropriate trigger type.

(devicenormative:device-types-gpio-device-requestq-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: requestq Operation

- The device MUST set all the fields of the `struct virtio_gpio_response` before sending it back to the driver.

- The device MUST set all the fields of the `struct virtio_gpio_config` on receiving a configuration request from the driver.

- The device MUST set the `gpio_names_size` field as zero in the
      `struct virtio_gpio_config`, if it doesn't implement names for
      individual GPIO lines.

- The device MUST set the `gpio_names_size` field, in the
      `struct virtio_gpio_config`, with the size of gpio-names memory block
      in bytes, if the device implements names for individual GPIO lines. The
      strings MUST be zero-terminated and an unique (if available) within the GPIO
      device.

- The device MUST process multiple messages, for the same GPIO line,
      sequentially and respond to them in the order they were received on the
      virtqueue.

- The device MAY process messages, for different GPIO lines, out of order
      and in parallel, and MAY send message's response to the driver out of order.

- The device MUST discard all state information corresponding to a GPIO
      line, once the driver has requested to set its direction to
      `VIRTIO_GPIO_DIRECTION_NONE`.

- The device MUST latch an edge interrupt if the interrupt is enabled but
      still masked.

- The device MUST NOT latch an level interrupt if the interrupt is enabled
      but still masked.

- The device MUST discard any latched interrupt for a GPIO line, once
      interrupt is disabled for the same.

(sec:device-types-gpio-device-eventq-operation)=
## Device Operation: eventq

The `eventq` virtqueue is used by the driver to unmask the interrupts and
used by the device to notify the driver of newly sensed interrupts. In order to
unmask interrupt on a GPIO line, the driver enqueues a pair of buffers,
`struct virtio_gpio_irq_request` (filled by driver) and `struct virtio_gpio_irq_response` (to be filled by device later), to the `eventq`
virtqueue. A separate pair of buffers must be queued for each GPIO line, the
driver wants to configure for interrupts. The device, on sensing an interrupt,
returns the pair of buffers for the respective GPIO line, which also masks the
interrupts. The driver can queue the buffers again to unmask the interrupt.

```c
struct virtio_gpio_irq_request {
    le16 gpio;
};
```

This structure is filled by the driver and read by the device.

`gpio`
: is the GPIO line number, i.e. 0 <= `gpio` <
      `ngpio`.

```c
struct virtio_gpio_irq_response {
    u8 status;
};

/* Possible values of the interrupt status field */
#define VIRTIO_GPIO_IRQ_STATUS_INVALID          0x0
#define VIRTIO_GPIO_IRQ_STATUS_VALID            0x1
```

This structure is filled by the device and read by the driver.

`status`
: of the interrupt event,
      `VIRTIO_GPIO_IRQ_STATUS_VALID` on interrupt and
      `VIRTIO_GPIO_IRQ_STATUS_INVALID` to return the buffers back to the
      driver after interrupt is disabled.

(sec:device-types-gpio-device-eventq-operation-message-flow)=
### eventq Operation: Message Flow

- The virtio-gpio driver is requested by a client driver to enable interrupt
      for a GPIO line and configure it to a particular trigger type.

- The driver sends the `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` message, over
      the `requestq` virtqueue, and the device configures the GPIO line for
      the requested trigger type and enables the interrupt. The interrupt is still
      masked for delivery though. The device shall latch the interrupt from now
      onward for edge trigger type.

- The driver unmasks the interrupt by queuing a pair of buffers to the
      `eventq` virtqueue for the GPIO line. The driver can do this before
      enabling the interrupt as well, though the interrupt must be both unmasked
      and enabled to get delivered at the driver.

- The driver notifies the device of the presence of new buffers on the
      `eventq` virtqueue. The interrupt is fully configured at this point.

- The device, on sensing an active interrupt on the GPIO line, finds the
      matching buffers (based on GPIO line number) from the `eventq`
      virtqueue and update its `struct virtio_gpio_irq_response` buffer's
      `status` with `VIRTIO_GPIO_IRQ_STATUS_VALID` and returns the
      pair of buffers to the device. This results in masking the interrupt as
      well.

- The device notifies the driver of the presence of returned buffers on the
      `eventq` virtqueue.

- If the GPIO line is configured for level interrupts, the device ignores
      any further interrupt signals on this GPIO line, until the interrupt is
      unmasked again by the driver by making the buffers available to the device.
      Once the interrupt is unmasked again and the interrupt on the line is still
      active, the device shall notify the driver again.

- If the GPIO line is configured for edge interrupts, the device latches
      the interrupt received for this GPIO line, until the interrupt is unmasked
      again by the driver by making the buffers available to the device. Once the
      interrupt is unmasked again and an interrupt was latched earlier, the
      device shall notify the driver again.

- The driver on receiving the notification from the device, processes the
      interrupt. The interrupt is masked at the device until the buffers are
      queued again by the driver.

- In a typical guest operating system kernel, the virtio-gpio driver
      notifies the client driver, that is associated with this GPIO line, to
      process the event. In the case of a level triggered interrupt, the client
      driver shall fully process and acknowledge the event at its source to return
      the line to its inactive state before the interrupt is unmasked again to
      avoid a spurious interrupt.

- Once the interrupt is handled, the driver may queue a pair of buffers for
      the GPIO line to unmask the interrupt again.

- The driver can also disable the interrupt by sending the
      `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` message, with
      `VIRTIO_GPIO_IRQ_TYPE_NONE` trigger type. In that case, the device
      shall return the unused pair of buffers for the GPIO line after setting the
      `status` field with `VIRTIO_GPIO_IRQ_STATUS_INVALID`.

(drivernormative:device-types-gpio-device-eventq-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: eventq Operation

- The driver MUST both enable and unmask the interrupt in order to get
      notified for the same.

- The driver MUST enable the interrupt before unmasking it.

- To unmask the interrupt, the driver MUST queue a separate pair of buffers
      to the `eventq` virtqueue for each GPIO line.

- The driver MUST NOT add multiple pairs of buffers for the same GPIO line
      on the `eventq` virtqueue.

(devicenormative:device-types-gpio-device-eventq-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: eventq Operation

- The device MUST NOT send an interrupt event to the driver for a GPIO
      line unless the interrupt has been both unmasked and enabled by the
      driver.

- On receiving `VIRTIO_GPIO_MSG_SET_IRQ_TYPE` message, with
      `VIRTIO_GPIO_IRQ_TYPE_NONE` trigger type, the device MUST return the
      buffers, if they were received earlier, after setting the `status`
      field to `VIRTIO_GPIO_IRQ_STATUS_INVALID`.

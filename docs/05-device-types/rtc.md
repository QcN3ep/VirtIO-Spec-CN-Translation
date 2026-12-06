(sec:device-types-rtc-device)=
# RTC Device

The RTC (Real Time Clock) device provides information about current
time. The device can provide different clocks, e.g. for the UTC or TAI
time standards, or for physical time elapsed since some past epoch. The
driver reads the clocks with simple or more accurate methods.
Optionally, the driver can set an alarm.

(sec:device-types-rtc-device-device-id)=
## Device ID

17

(sec:device-types-rtc-device-virtqueues)=
## Virtqueues

0
: requestq

1
: alarmq

The driver enqueues requests to the requestq.

Through the alarmq, the device notifies the driver about alarm
expirations. The alarmq exists only if VIRTIO_RTC_F_ALARM has been
negotiated.

(sec:device-types-rtc-device-feature-bits)=
## Feature bits

VIRTIO_RTC_F_ALARM (0)
: Device supports alarm.

VIRTIO_RTC_F_ALARM determines whether the device supports setting an
alarm for some of the clocks.

(devicenormative:device-types-rtc-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Feature bits

The device SHOULD offer VIRTIO_RTC_F_ALARM if the device can support
setting an alarm for any of its clocks.

(sec:device-types-rtc-device-device-configuration-layout)=
## Device configuration layout

None currently defined.

(sec:device-types-rtc-device-device-initialization)=
## Device Initialization

The device determines the set of clocks. The device provides zero or
more clocks.

(sec:device-types-rtc-device-device-operation)=
## Device Operation

The driver makes a request available in the requestq. The device fills
in the response and uses the buffer. The requestq uses common request
and response headers.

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

The `msg_type` field identifies the message type.

The `status` field indicates whether the device successfully
executed the request. The device sets the `status` field to one of
the following values:

```c
#define VIRTIO_RTC_S_OK         0
#define VIRTIO_RTC_S_EOPNOTSUPP 2
#define VIRTIO_RTC_S_ENODEV     3
#define VIRTIO_RTC_S_EINVAL     4
#define VIRTIO_RTC_S_EIO        5
```

VIRTIO_RTC_S_OK indicates that the device successfully executed the
request. If a driver only makes requests according to the device
capabilities detected by the driver, an error-free device will always
set status VIRTIO_RTC_S_OK.

If `status` is not VIRTIO_RTC_S_OK, the value of other response
fields is undefined.

VIRTIO_RTC_S_EOPNOTSUPP indicates that the device could not execute the
specific request due to an implementation limitation. The device also
returns status VIRTIO_RTC_S_EOPNOTSUPP for requests with unknown values
in the `msg_type` or `hw_counter` fields.

VIRTIO_RTC_S_ENODEV indicates that the `clock_id` field value
supplied with the request does not identify a clock.

VIRTIO_RTC_S_EINVAL indicates one or more of the following conditions:

- The driver request values are not allowed by the specification.

- The device read-only buffer is too small to fit the request.

- The device write-only buffer is too small to fit the response.

VIRTIO_RTC_S_EIO indicates that the device did not execute the request
due to an error which was not caused by invalid input from the driver.

All `reserved` fields are written as zero.

The set of clocks does not change after feature negotiation completion,
until device reset. The set of clocks should not change on device reset
either (similar to negotiated features). Clock identifiers are
zero-based, dense indices. In request structures and notification
structures, all fields named `clock_id` contain clock identifiers.

(drivernormative:device-types-rtc-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### Driver Requirements: Device Operation

The driver MUST interpret response fields other than the `struct virtio_rtc_resp_head` field `status` only when `status` is
VIRTIO_RTC_S_OK.

The driver MUST set *reserved* fields in a device-readable buffer
to zero.

The driver MUST NOT set bits in *flags* fields in a device-readable
buffer which are not allowed according to the negotiated features.

The driver MUST NOT interpret *reserved* fields in a
device-writable buffer.

The driver MUST only interpret these bits in *flags* fields in a
device-writable buffer which are allowed according to the negotiated
features.

The driver MUST allocate enough space for the response in a
device-writable requestq buffer.

(devicenormative:device-types-rtc-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### Device Requirements: Device Operation

For `struct virtio_rtc_resp_head`, the device MUST set the
`status` field to VIRTIO_RTC_S_OK if the device successfully
executed the request.

For `struct virtio_rtc_resp_head`, the device MUST set the
`status` field to a status other than VIRTIO_RTC_S_OK if the
device did not successfully execute the request.

For `struct virtio_rtc_resp_head`, the device MUST set the
`status` field to VIRTIO_RTC_S_EOPNOTSUPP if the device could not
execute the specific request due to an implementation limitation.

For `struct virtio_rtc_resp_head`, the device MUST set the
`status` field to VIRTIO_RTC_S_EOPNOTSUPP for a request with a
value of the `msg_type` field which is not described in this
specification.

For `struct virtio_rtc_resp_head`, the device MUST set the
`status` field to VIRTIO_RTC_S_EOPNOTSUPP for a request with a
value of the `hw_counter` field which is neither described in this
specification nor otherwise known to the implementation.

For `struct virtio_rtc_resp_head`, the device MUST set the
`status` field to VIRTIO_RTC_S_ENODEV if the `clock_id`
field value supplied with the request does not identify a clock.

For `struct virtio_rtc_resp_head`, the device MUST set the
`status` field to VIRTIO_RTC_S_EINVAL if the request values are
inconsistent with the specification and if the inconsistence is not
described by the requirements which stipulate status
VIRTIO_RTC_S_EOPNOTSUPP or VIRTIO_RTC_S_ENODEV.

For `struct virtio_rtc_resp_head`, the device MUST set the
`status` field to VIRTIO_RTC_S_EINVAL if the request specified in
the request header through the `msg_type` field does not fit into
the device read-only buffer.

For `struct virtio_rtc_resp_head`, the device MUST set the
`status` field to VIRTIO_RTC_S_EINVAL if the response specified in
the request header through the `msg_type` field does not fit into
the device write-only buffer, unless the `status` field does not
fit into the device write-only buffer.

For `struct virtio_rtc_resp_head`, the device MUST NOT set the
`status` field if the `status` field does not fit into the
device write-only buffer.

For `struct virtio_rtc_resp_head`, the device MUST set the
`status` field to VIRTIO_RTC_S_EIO if none of the previous
requirements in this document stipulated another `status`.

If the device read-only buffer is bigger than the size of the request
specified in the request header, the device MUST ignore the additional
space.

If the device write-only buffer is bigger than the size of the response
corresponding to the request header, the device MUST ignore the
additional space.

The device MUST set *reserved* fields in a device-writable buffer
to zero.

The device MUST NOT set bits in *flags* fields in a device-writable
buffer which are not allowed according to the negotiated features.

During any period where the device remains live (keeps the DRIVER_OK
`device status` bit set), the device MUST emit the same response
for all repetitions of any specific request of type VIRTIO_RTC_REQ_CFG,
VIRTIO_RTC_REQ_CLOCK_CAP, or VIRTIO_RTC_REQ_CROSS_CAP.

Whenever the device has a specific set of negotiated features, the
device SHOULD emit the same response for all repetitions of any specific
request of type VIRTIO_RTC_REQ_CFG, VIRTIO_RTC_REQ_CLOCK_CAP, or
VIRTIO_RTC_REQ_CROSS_CAP, irrespective of any intermediate device
resets.[^fn1]

The device MUST use non-negative integers, which are smaller than the
number of clocks, as clock identifiers.

(sec:device-types-rtc-device-device-operation-common-definitions)=
### Common Definitions

This section makes common definitions.

(sec:device-types-rtc-device-device-operation-common-definitions-clock-types)=
#### Clock Types

The following clock types are defined:

```c
#define VIRTIO_RTC_CLOCK_UTC                    0
#define VIRTIO_RTC_CLOCK_TAI                    1
#define VIRTIO_RTC_CLOCK_MONOTONIC              2
#define VIRTIO_RTC_CLOCK_UTC_SMEARED            3
#define VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED      4
```

VIRTIO_RTC_CLOCK_UTC
: uses the UTC (Coordinated Universal Time)
          time standard. This clock uses the time epoch of January 1,
          1970, 00:00 UTC. This is the same epoch as *Unix time*. The
          clock's seconds since the epoch are related to UTC time as
          defined by {ref}`EPOCH <intro:epoch>`.

          This clock observes positive and negative leap seconds as
          announced by standard bodies. At the start of leap seconds, the
          clock steps accordingly.

VIRTIO_RTC_CLOCK_TAI
: uses the TAI (International Atomic Time)
          time standard. This clock uses the time epoch of January 1,
          1970, 00:00 TAI.

VIRTIO_RTC_CLOCK_MONOTONIC
: uses monotonic physical time (SI
          seconds subdivisions) since some unspecified epoch. The epoch is
          before or during device reset.

VIRTIO_RTC_CLOCK_UTC_SMEARED
: deviates from the UTC standard by
          smearing time in the vicinity of a leap second. This avoids
          clock steps due to UTC leap seconds. Otherwise, this clock is
          similar to VIRTIO_RTC_CLOCK_UTC.

VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED
: This clock either

  - deviates from the UTC standard by smearing time in the vicinity of
            a leap second (similar to VIRTIO_RTC_CLOCK_UTC_SMEARED), or

  - steps at the start of leap seconds like VIRTIO_RTC_CLOCK_UTC.

  A clock of type VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED can change this
  behavior for every leap second.

In the following, *UTC-like clock* designates any clock of type
VIRTIO_RTC_CLOCK_UTC, VIRTIO_RTC_CLOCK_UTC_SMEARED, or
VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED.

Additional clock types may be standardized in the future.
Implementation-specific definitions of clock types are not recommended
and are reserved for experimental implementations.
Implementation-specific definitions use ids between 0xF0 and 0xFF.

(sec:device-types-rtc-device-device-operation-common-definitions-smearing-variants)=
#### Smearing Variants

Leap second *smearing variants* describe the deviation from the UTC
standard in the vicinity of a leap second. The following smearing
variants are currently defined:

```c
#define VIRTIO_RTC_SMEAR_UNSPECIFIED    0
#define VIRTIO_RTC_SMEAR_NOON_LINEAR    1
#define VIRTIO_RTC_SMEAR_UTC_SLS        2
```

VIRTIO_RTC_SMEAR_UNSPECIFIED
: means that it is unspecified
                  how time is smeared in the vicinity of leap seconds.

VIRTIO_RTC_SMEAR_NOON_LINEAR
: specifies a linear smear
                  from noon prior to the leap second until noon after the
                  leap second.

VIRTIO_RTC_SMEAR_UTC_SLS
: specifies a linear smear as per
                  the {ref}`UTC-SLS <intro:utc-sls>` proposal.

Clocks of type VIRTIO_RTC_CLOCK_UTC_SMEARED always behave according to a
smearing variant. The smearing variant does not change over the clock's
lifetime.

For clocks of type VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED, it is unspecified
whether leap seconds are smeared, and how leap seconds are smeared.

Additional smearing variants may be standardized in the future.
Implementation-specific definitions of smearing variants are not
recommended and are reserved for experimental implementations.
Implementation-specific definitions use ids greater than or equal to
0xF0.

In the following, *leap smearing clock* designates any of the
following clocks:

- any clock of type VIRTIO_RTC_CLOCK_UTC_SMEARED

- any clock of type VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED at any time
          when the clock is smearing a leap second.

(sec:device-types-rtc-device-device-operation-common-definitions-hardware-counters)=
#### Hardware Counters

The following hardware counter identifiers are specified:

```c
/* Arm Generic Timer Counter-timer Virtual Count Register (CNTVCT_EL0) */
#define VIRTIO_RTC_COUNTER_ARM_VCT      0
/* x86 Time-Stamp Counter */
#define VIRTIO_RTC_COUNTER_X86_TSC      1
/* Invalid */
#define VIRTIO_RTC_COUNTER_INVALID   0xFF
```

Additional hardware counter identifiers may be standardized in the
future. Implementation-specific hardware counter identifiers are not
recommended and are reserved for experimental implementations.
Implementation-specific hardware counter identifiers have values between
0xF0 and 0xFE.

(sec:device-types-rtc-device-device-operation-control-requests)=
### Control Requests

Through *control requests*, the driver requests information about
the device capabilities. The driver enqueues control requests in the
requestq.

VIRTIO_RTC_REQ_CFG
: discovers the number of clocks.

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

  The `num_clocks` field contains the number of clocks. A device
  provides zero or more clocks. Valid clock ids are those smaller than
  `num_clocks`.

VIRTIO_RTC_REQ_CLOCK_CAP
: discovers the capabilities of the clock
  identified by the `clock_id` field.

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

  The `type` field identifies the clock type. A device provides
  zero or more clocks for a clock type.

  Clocks of type VIRTIO_RTC_CLOCK_UTC_SMEARED indicate the *smearing
  variant* through the `leap_second_smearing` field. All other
  clocks set `leap_second_smearing` to VIRTIO_RTC_SMEAR_UNSPECIFIED.

  The `flags` field provides the following information:

  ```c
  #define VIRTIO_RTC_FLAG_ALARM_CAP               (1 << 0)
  ```

  If VIRTIO_RTC_F_ALARM has been negotiated, the VIRTIO_RTC_FLAG_ALARM_CAP
  flag indicates that the clock supports an alarm.

VIRTIO_RTC_REQ_CROSS_CAP
: discovers whether the device supports
  cross-timestamping for a particular pair of clock and hardware counter.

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

  The `clock_id` field identifies the clock, and the
  `hw_counter` field identifies the hardware counter, for which
  cross-timestamp support is probed. The device sets the
  VIRTIO_RTC_FLAG_CROSS_CAP flag in the `flags` field if the clock
  supports cross-timestamping for the particular clock and hardware
  counter, and clears the flag otherwise.

(drivernormative:device-types-rtc-device-device-operation-control-requests)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Control Requests

For VIRTIO_RTC_REQ_CROSS_CAP, the driver MUST set `hw_counter` to
one of the hardware counter identifiers defined in this specification,
or to a value between 0xF0 and 0xFE.

(devicenormative:device-types-rtc-device-device-operation-control-requests)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Control Requests

For any clock of type VIRTIO_RTC_CLOCK_UTC, the device MUST use the UTC
time standard (Coordinated Universal Time).

For any clock of type VIRTIO_RTC_CLOCK_UTC_SMEARED or
VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED, the device MUST use the UTC time
standard, insofar as the following requirements do not say otherwise.

For any UTC-like clock, the device MUST use the time epoch of January 1,
1970, 00:00 UTC.

For any UTC-like clock, the device MUST count seconds since the epoch
according to {ref}`EPOCH <intro:epoch>`.

For any clock of type VIRTIO_RTC_CLOCK_UTC, the device MUST apply a
positive leap second according to the UTC time standard by
instantaneously stepping the clock backwards by 1 s at the start of the
leap second.

For any clock of type VIRTIO_RTC_CLOCK_UTC, the device MUST apply a
negative leap second according to the UTC time standard by
instantaneously stepping the clock forward by 1 s at the start of the
leap second.

For any leap smearing clock, the device MUST NOT step the clock due to a
leap second.

For any leap smearing clock, on a positive leap second, the device MUST
slow down the clock during part of the day containing the leap second
and/or part of the day after the leap second.

For any leap smearing clock, on a negative leap second, the device MUST
speed up the clock during part of the day containing the leap second
and/or part of the day after the leap second.

For any clock with smearing variant VIRTIO_RTC_SMEAR_NOON_LINEAR, on a
leap second, the device MUST change the frequency of the clock exactly
from noon prior to the leap second until noon after the leap second.

For any clock with smearing variant VIRTIO_RTC_SMEAR_NOON_LINEAR, while
changing the frequency of the clock due to a positive leap second, the
device MUST decrease the frequency of the clock by 1/86400.

For any clock with smearing variant VIRTIO_RTC_SMEAR_NOON_LINEAR, while
changing the frequency of the clock due to a negative leap second, the
device MUST increase the frequency of the clock by 1/86400.

For any clock with smearing variant VIRTIO_RTC_SMEAR_UTC_SLS, on a leap
second, the device MUST change the frequency of the clock exactly during
the last 1000 seconds of the day with the leap second.

For any clock with smearing variant VIRTIO_RTC_SMEAR_UTC_SLS, while
changing the frequency of the clock due to a positive leap second, the
device MUST decrease the frequency of the clock by 0.1%.

For any clock with smearing variant VIRTIO_RTC_SMEAR_UTC_SLS, while
changing the frequency of the clock due to a negative leap second, the
device MUST increase the frequency of the clock by 0.1%.

For any clock of type VIRTIO_RTC_CLOCK_UTC_MAYBE_SMEARED, the device MAY
deviate from the UTC standard with respect to leap second introduction.

For any clock of type VIRTIO_RTC_CLOCK_TAI, the device MUST use the TAI
time standard (International Atomic Time).

For any clock of type VIRTIO_RTC_CLOCK_TAI, the device MUST use the time
epoch of January 1, 1970, 00:00 TAI.

For any clock of type VIRTIO_RTC_CLOCK_MONOTONIC, the device MUST use SI
seconds subdivisions.

For any clock of type VIRTIO_RTC_CLOCK_MONOTONIC, the device MUST use an
epoch at a time instant before or during device reset.

For VIRTIO_RTC_REQ_CLOCK_CAP, and clock types other than
VIRTIO_RTC_CLOCK_UTC_SMEARED, the device MUST set the
`leap_second_smearing` field to VIRTIO_RTC_SMEAR_UNSPECIFIED.

For VIRTIO_RTC_REQ_CLOCK_CAP, and clock type
VIRTIO_RTC_CLOCK_UTC_SMEARED, the device MUST set the
`leap_second_smearing` field to VIRTIO_RTC_SMEAR_UNSPECIFIED,
VIRTIO_RTC_SMEAR_NOON_LINEAR, VIRTIO_RTC_SMEAR_UTC_SLS, or to a value
greater than or equal to 0xF0.

The device SHOULD set the VIRTIO_RTC_FLAG_CROSS_CAP flag in the
VIRTIO_RTC_REQ_CROSS_CAP response if and only if the device would set
status VIRTIO_RTC_S_OK for a VIRTIO_RTC_REQ_READ_CROSS response with the
same `hw_counter` and `clock_id` request values.

(sec:device-types-rtc-device-device-operation-read-requests)=
### Read Requests

Through *read requests*, the driver requests clock readings from
the device. The driver enqueues read requests in the requestq. The
device obtains device-side clock readings and forwards these clock
readings to the driver. The driver may enhance and interpret the clock
readings through methods which are beyond the scope of this
specification.

Once DRIVER_OK has been set, the device should support reading every
clock, even when a clock may yet have to be aligned to reference time
sources.

In general,

- clocks may jump backwards or forward, and

- the clock frequency may change. Clocks may be *slewed*,
          i.e. clocks may run at a frequency other than their current
          best frequency estimate.

As long as a clock does not jump backwards, the driver clock readings
through read request responses increase monotonically:

- As long as a clock does not jump backwards in-between device-side
          clock readings, the driver-side readings for that clock increase
          monotonically as well, in the order in which the driver
          marks read requests as available.

- The device marks buffers with read requests for the same clock as
          used in the order in which the buffers are available.

For a clock of type VIRTIO_RTC_CLOCK_MONOTONIC, the device always
returns monotonically increasing clock readings through read request
responses.

The unit of all `clock_reading` fields is 1
nanosecond.[^fn2]

VIRTIO_RTC_REQ_READ
: reads the clock identified by the
  `clock_id` field. The device supports this request for every
  clock.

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

  `clock_reading` is a device-side clock reading obtained after the
  buffer was marked as available.

VIRTIO_RTC_REQ_READ_CROSS
: returns a cross-timestamp for the clock
  identified by the `clock_id` field.[^fn3] This request
  may yield better performance than using VIRTIO_RTC_REQ_READ.

  The driver can determine whether the device supports
  VIRTIO_RTC_REQ_READ_CROSS for a specific clock and `hw_counter`
  through VIRTIO_RTC_REQ_CROSS_CAP.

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

  The `hw_counter` field specifies the hardware counter for which
  the driver requests a cross-timestamp.

  Cross-timestamping returns a `clock_reading`, and an associated
  hardware counter value, `counter_cycles`. The
  `counter_cycles` field is the approximate or precise value which
  the driver would have read at the `clock_reading` time instant
  from the hardware counter identified by `hw_counter`.

  To determine the `counter_cycles` value, the device converts the
  hardware counter value the device has read, accounting for any
  differences in counter offsets or counter multipliers between device and
  driver at the time of the reading.

  In case hardware counter reads differ among CPUs used by the driver, the
  device should assume that the driver reads the hardware counter from the
  CPU which the driver enumerates as the first.

  The hardware counter identifiers are defined in
  {numref}`{number} <sec:device-types-rtc-device-device-operation-common-definitions-hardware-counters>`.

(drivernormative:device-types-rtc-device-device-operation-read-requests)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### Driver Requirements: Read Requests

For VIRTIO_RTC_REQ_READ_CROSS, the driver MUST set `hw_counter` to
one of the hardware counter identifiers defined in this specification,
or to a value between 0xF0 and 0xFE.

(devicenormative:device-types-rtc-device-device-operation-read-requests)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Read Requests

After DRIVER_OK has been set, the device SHOULD continuously support
reading of all clocks.

For any two read requests to the same clock, the device MUST either
obtain the `clock_reading` response value for the request which
the driver makes available first before obtaining the
`clock_reading` response value for the other request, or the
device MUST return the same `clock_reading` values.

For any clock C, the device MUST mark all read requests reading C as
used in the total order in which the driver marked these requests as
available.

For any clock C of type VIRTIO_RTC_CLOCK_MONOTONIC and read requests
*A* and *B* which read C, *A* being the request which the
driver marks as available before *B*, the device MUST set the
`clock_reading` response value for request *B* to a value
greater than or equal to the `clock_reading` response value for
request *A*.

For every clock, the device MUST support VIRTIO_RTC_REQ_READ.

For VIRTIO_RTC_REQ_READ and for any clock type listed in this
specification, the device MUST use the nanosecond as unit for the
`clock_reading` field.

For read requests, the device MUST obtain the `clock_reading`
response value after the driver made the read request available.

For VIRTIO_RTC_REQ_READ_CROSS, the device MUST set
`counter_cycles` to a value which approximates the value which the
driver would have read from the hardware counter identified by
`hw_counter` at the time instant when the device read the
`clock_reading` value.

For VIRTIO_RTC_REQ_READ_CROSS, the device SHOULD assume that the driver
reads the hardware counter identified by `hw_counter` through the
CPU which the driver enumerates as the first.

For VIRTIO_RTC_REQ_READ_CROSS, the device MUST set `status` to a
value other than VIRTIO_RTC_S_OK if the device cannot determine the
approximate value which the driver would have read from the hardware
counter identified by `hw_counter` at the time instant when the
device read the `clock_reading` value.

If two VIRTIO_RTC_REQ_READ_CROSS requests read the same clock and the
same hardware counter, and one request is made available before the
other, the device MUST either

- set the later request's `counter_cycles` response to a value
  that the hardware counter shows after the earlier request's
  `counter_cycles` response, or

- set the same `counter_cycles` value in both responses.

For VIRTIO_RTC_REQ_READ_CROSS and for any clock type listed in this
specification, the device MUST use the nanosecond as unit for the
`clock_reading` field.

If the device sent an alarm notification for clock C with alarm time A,
the device MUST, for all read requests of C which the driver marks as
available after the notification, return a `clock_reading` which
does not precede A (except if C stepped backwards to before A).

(sec:device-types-rtc-device-device-operation-alarm-operation)=
### Alarm Operation

Through the optional alarm feature, the driver can set an alarm time. On
alarm expiration, the device notifies the driver. On alarm expiration,
the device may also wake up the driver, while the driver is in a sleep
state, or while the driver is powered off. How this is done is beyond
the scope of the specification. The driver can set one alarm time per
clock, if the clock supports this.

The device may retain alarm times across device resets.[^fn4]

If VIRTIO_RTC_F_ALARM has been negotiated, the device supports the alarm
feature and the associated alarmq for notifications from the device. In
addition, if the driver previously set an alarm time, even if the device

- no longer is live and/or

- no longer has negotiated VIRTIO_RTC_F_ALARM,

the device may still execute implementation-specific actions on alarm
expiration.

An alarm expires in any of the following cases:

- When the associated clock progresses (also: steps) from a time
          prior to the alarm time to the alarm time, or to a time after
          the alarm time, while the alarm is enabled,

- when the driver sets an alarm time which is not in the future,
          while also setting the alarm to enabled,

- when the driver sets the alarm to enabled, and the alarm time is
          not in the future,

- when the device is reset, if the alarm time is retained and not in
          the future, and if the alarm is enabled.[^fn5]

When an alarm expires, the driver can disable it. Otherwise, the alarm
expires each time when one of the above expiration events occurs, even
if it occurred before.[^fn6]

On alarm expiration, the device executes the alarm actions. The alarm
actions are:

- The device notifies the driver through the alarmq. If the device
          is not live, or no buffers are available in the alarmq, the
          device will notify once the device is live and buffers are
          available.

- Optionally, the device executes other, implementation-specific,
          actions. The device may execute those immediately, regardless of
          the device state.

An alarm *expiration* becomes obsolete on any of the following
events:

- The driver disables the alarm.

- The driver sets an alarm time.

- The clock jumps backwards, before the alarm time.

- Another alarm expiration event happens.

If an alarm expiration becomes obsolete, it is unspecified which alarm
actions the device executes for this alarm expiration. When the driver
disables an alarm, the device stops any alarm action for this alarm
before using the buffer.

The device supports all alarm time values which the driver can request
through alarm control requests. Initially, the alarm time is 0, and the
alarm is disabled.

Alarms set prior to reset may cause unwanted alarm expiration
notifications, and information leakage, after the reset. To prevent both
issues, the driver can do the following after the reset, for each clock
which supports alarm:

1. Make a VIRTIO_RTC_REQ_SET_ALARM request available, with
           `alarm_time` set to 0, and `flags` set to 0.

2. Wait until the device uses the buffer, with status
           VIRTIO_RTC_S_OK.

To prevent the above issues, the driver also marks buffers in the alarmq
as available only after completing the above steps for all clocks.

(devicenormative:device-types-rtc-device-device-operation-alarm-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
#### Device Requirements: Alarm Operation

The device MAY retain both alarm time and alarm enabled status of a
clock across a device reset.

If the device did not retain alarm time and alarm enabled status of a
clock across a device reset, the device MUST initialize alarm time to 0.

If the device did not retain alarm time and alarm enabled status of a
clock across a device reset, the device MUST disable the alarm.

If VIRTIO_RTC_F_ALARM has been negotiated, the device MUST support the
alarm messages, VIRTIO_RTC_REQ_READ_ALARM, VIRTIO_RTC_REQ_SET_ALARM,
VIRTIO_RTC_REQ_SET_ALARM_ENABLED, and VIRTIO_RTC_NOTIF_ALARM, for one or
more clocks.

If VIRTIO_RTC_F_ALARM has not been negotiated, the device MUST NOT
support the alarm messages.

The device MUST set the VIRTIO_RTC_FLAG_ALARM_CAP flag in `struct virtio_rtc_resp_clock_cap.flags` if the respective clock supports alarm
messages, and clear the flag otherwise.

The device MUST consider it an alarm expiration event when the
associated clock progresses (also: steps) from a time prior to the alarm
time to the alarm time, or to a time after the alarm time, while the
alarm is enabled.

The device MUST consider it an alarm expiration event when the
driver sets an alarm time which the associated clock has already reached
or passed, while also setting the alarm to enabled.

The device MUST consider it an alarm expiration event when the driver
sets the alarm to enabled, if the clock has already reached or passed
the alarm time.

If the device retained alarm time and alarm enabled status of a clock
across a device reset, and the clock has already reached or passed the
alarm time, the device MUST consider this device reset an alarm
expiration event, if the alarm is enabled.

If an alarm expiration event E happens, the device MUST start serving
the alarm expiration event E.

If the device is currently serving an alarm expiration event E, the
device MUST use a single VIRTIO_RTC_NOTIF_ALARM notification for E, as
soon as an alarmq buffer is available for this purpose.

While the device is serving an alarm expiration event, the device MAY
execute implementation-specific alarm actions.

The device MAY ignore the device status when executing
implementation-specific alarm actions.

The device MAY ignore whether VIRTIO_RTC_F_ALARM has been negotiated
when executing implementation-specific alarm actions.

If the driver successfully disables an alarm for clock C with request
VIRTIO_RTC_REQ_SET_ALARM or VIRTIO_RTC_REQ_SET_ALARM_ENABLED, the device
MUST stop serving any previous alarm expiration event for C before the
device uses the response buffer.

If the driver successfully requests VIRTIO_RTC_REQ_SET_ALARM, or
VIRTIO_RTC_REQ_SET_ALARM_ENABLED, for clock C, keeping the alarm
enabled, the device MAY stop serving any previous alarm expiration event
for C.

After a clock C stepped to a time previous to C's alarm time, the device
MAY stop serving any previous alarm expiration event for C.

If an alarm expiration event happens for clock C, the device MAY stop
serving any previous alarm expiration event for C.

#### Alarm Control Requests

If VIRTIO_RTC_F_ALARM has been negotiated,

- the driver can determine if a clock supports an alarm through the
          VIRTIO_RTC_FLAG_ALARM_CAP flag in the VIRTIO_RTC_REQ_CLOCK_CAP
          response,

- the driver can enqueue the alarm control requests into the
          requestq: VIRTIO_RTC_REQ_READ_ALARM, VIRTIO_RTC_REQ_SET_ALARM,
          and VIRTIO_RTC_REQ_SET_ALARM_ENABLED.

The unit of all `alarm_time` fields is 1 nanosecond.

VIRTIO_RTC_REQ_READ_ALARM
: reads the current alarm.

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

  `clock_id` identifies the alarm through its associated clock. The
  `alarm_time` field returns the alarm time. In the `flags`
  field, VIRTIO_RTC_FLAG_ALARM_ENABLED indicates whether the alarm is
  enabled.

VIRTIO_RTC_REQ_SET_ALARM
: sets the alarm.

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

  `clock_id` identifies the alarm through its associated clock. The
  `alarm_time` field sets the alarm time. If
  VIRTIO_RTC_FLAG_ALARM_ENABLED is set in the `flags` field, the
  device enables the alarm; otherwise, the device disables the alarm.

VIRTIO_RTC_REQ_SET_ALARM_ENABLED
: enables or disables the alarm.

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

  `clock_id` identifies the alarm through its associated clock. If
  VIRTIO_RTC_FLAG_ALARM_ENABLED is set in the `flags` field, the
  device enables the alarm; otherwise, the device disables the alarm.

  When processing this request, the device retains the alarm time.

(drivernormative:device-types-rtc-device-device-operation-alarm-operation-alarm-control-requests)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Alarm Control Requests

For VIRTIO_RTC_REQ_SET_ALARM and for any clock type listed in this
specification, the driver MUST use the nanosecond as unit for the
`alarm_time` field.

(devicenormative:device-types-rtc-device-device-operation-alarm-operation-alarm-control-requests)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Alarm Control Requests

If VIRTIO_RTC_F_ALARM has not been negotiated, the device MUST set
status VIRTIO_RTC_S_ENODEV for VIRTIO_RTC_REQ_READ_ALARM,
VIRTIO_RTC_REQ_SET_ALARM, and VIRTIO_RTC_REQ_SET_ALARM_ENABLED.

If the clock does not support alarm messages, the device MUST set status
VIRTIO_RTC_S_ENODEV for VIRTIO_RTC_REQ_READ_ALARM,
VIRTIO_RTC_REQ_SET_ALARM, and VIRTIO_RTC_REQ_SET_ALARM_ENABLED.

For VIRTIO_RTC_REQ_READ_ALARM, the device MUST set the
`alarm_time` field to the alarm time.

For VIRTIO_RTC_REQ_READ_ALARM, the device MUST set the
VIRTIO_RTC_FLAG_ALARM_ENABLED flag in the `flags` field if the
alarm is enabled, and clear the flag otherwise.

For VIRTIO_RTC_REQ_READ_ALARM and for any clock type listed in this
specification, the device MUST use the nanosecond as unit for the
`alarm_time` field.

For VIRTIO_RTC_REQ_SET_ALARM, the device MUST accept any
`alarm_time` value.

If the device sets status VIRTIO_RTC_S_OK for VIRTIO_RTC_REQ_SET_ALARM,
the device MUST set the alarm time to the time represented by the
`alarm_time` field.

If the device sets status VIRTIO_RTC_S_OK for VIRTIO_RTC_REQ_SET_ALARM,
the device MUST enable the alarm if VIRTIO_RTC_FLAG_ALARM_ENABLED is set
in the `flags` field.

If the device sets status VIRTIO_RTC_S_OK for VIRTIO_RTC_REQ_SET_ALARM,
the device MUST disable the alarm if VIRTIO_RTC_FLAG_ALARM_ENABLED is
cleared in the `flags` field.

If the device sets status VIRTIO_RTC_S_OK for
VIRTIO_RTC_REQ_SET_ALARM_ENABLED, the device MUST enable the alarm if
VIRTIO_RTC_FLAG_ALARM_ENABLED is set in the `flags` field.

If the device sets status VIRTIO_RTC_S_OK for
VIRTIO_RTC_REQ_SET_ALARM_ENABLED, the device MUST disable the alarm if
VIRTIO_RTC_FLAG_ALARM_ENABLED is cleared in the `flags` field.

If the device sets status VIRTIO_RTC_S_OK for
VIRTIO_RTC_REQ_SET_ALARM_ENABLED, the device MUST retain the alarm time.

#### Alarm Notifications

If the alarmq is present, the driver should make buffers available in
the alarmq, which the device uses for alarm notifications. All alarmq
fields are device-writable. The alarmq uses a common notification
header.

```c
/* common notification header */
struct virtio_rtc_notif_head {
        le16 msg_type;
        u8 reserved[6];
};
```

The `msg_type` field identifies the message type.

VIRTIO_RTC_NOTIF_ALARM
: notifies the driver about an alarm
          expiration.

  ```c
  #define VIRTIO_RTC_NOTIF_ALARM 0x2000 /* message type */

  struct virtio_rtc_notif_alarm {
          struct virtio_rtc_notif_head head;
          le16 clock_id;
          u8 reserved[6];
  };
  ```

`clock_id` identifies the expired alarm through its associated
clock.

(drivernormative:device-types-rtc-device-device-operation-alarm-operation-alarm-notifications)=
```{rst-class} virtio-normative virtio-driver-normative
```
##### Driver Requirements: Alarm Notifications

If VIRTIO_RTC_F_ALARM has been negotiated, the driver SHOULD populate
the alarmq with buffers.

The driver MUST allocate enough space for any alarmq notification in the
device-writable part of an alarmq buffer.

If the driver receives a VIRTIO_RTC_NOTIF_ALARM notification, the driver
SHOULD read the associated clock instead of assuming that the alarm time
which the driver set last has been reached.

(devicenormative:device-types-rtc-device-device-operation-alarm-operation-alarm-notifications)=
```{rst-class} virtio-normative virtio-device-normative
```
##### Device Requirements: Alarm Notifications

The device MUST NOT use a VIRTIO_RTC_NOTIF_ALARM notification for a
clock which does not support alarm messages.

[^fn1]: Failure to do so would interfere with resuming from
    suspend and error recovery.

[^fn2]: For time epochs in year 1970 or later, this means
    that time until at least year 2553 can be represented in the `le64 clock_reading` fields.

[^fn3]: Cross-timestamping
    is similar to the ptp_kvm mechanism in the Linux kernel.

[^fn4]: Drivers
            may reset the device on boot or on resume from sleep state. It
            can make sense for the device to retain the alarm time then,
            similar to other alarm clocks.

[^fn5]: The device is
                    always responsible for detecting alarm expiration
                    events. This avoids that the driver needs to reason
                    about when it shall poll for alarm expiration.

[^fn6]: This avoids that the driver may
            miss an alarm when the clock steps backwards after alarm
            expiration, but before the driver has resumed operation. This
            also facilitates distinct drivers using the same device,
            e.g. a driver in the bootloader, and a driver in the OS.

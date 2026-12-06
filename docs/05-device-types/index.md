(sec:device-types)=
# Device Types

On top of the queues, config space and feature negotiation facilities
built into virtio, several devices are defined.

The following device IDs are used to identify different types of virtio
devices.  Some device IDs are reserved for devices which are not currently
defined in this standard.

Discovering what devices are available and their type is bus-dependent.

::::{list-table}
:header-rows: 1

* - Device ID
  - Virtio Device
* - 0
  - reserved (invalid)
* - 1
  - network device
* - 2
  - block device
* - 3
  - console
* - 4
  - entropy source
* - 5
  - memory ballooning (traditional)
* - 6
  - ioMemory
* - 7
  - rpmsg
* - 8
  - SCSI host
* - 9
  - 9P transport
* - 10
  - mac80211 wlan
* - 11
  - rproc serial
* - 12
  - virtio CAIF
* - 13
  - memory balloon
* - 16
  - GPU device
* - 17
  - RTC (Real Time Clock) device
* - 18
  - Input device
* - 19
  - Socket device
* - 20
  - Crypto device
* - 21
  - Signal Distribution Module
* - 22
  - pstore device
* - 23
  - IOMMU device
* - 24
  - Memory device
* - 25
  - Sound device
* - 26
  - file system device
* - 27
  - PMEM device
* - 28
  - RPMB device
* - 29
  - mac80211 hwsim wireless simulation device
* - 30
  - Video encoder device
* - 31
  - Video decoder device
* - 32
  - SCMI device
* - 33
  - NitroSecureModule
* - 34
  - I2C adapter
* - 35
  - Watchdog
* - 36
  - CAN device
* - 38
  - Parameter Server
* - 39
  - Audio policy device
* - 40
  - Bluetooth device
* - 41
  - GPIO device
* - 42
  - RDMA device
* - 43
  - Camera device
* - 44
  - ISM device
* - 45
  - SPI controller
* - 46
  - TEE device
* - 47
  - CPU balloon device
* - 48
  - Media device
* - 49
  - USB controller
::::

Some of the devices above are unspecified by this document,
because they are seen as immature or especially niche.  Be warned
that some are only specified by the sole existing implementation;
they could become part of a future specification, be abandoned
entirely, or live on outside this standard.  We shall speak of
them no further.

```{toctree}
:maxdepth: 1

net
blk
console
entropy
balloon
scsi
gpu
input
crypto
vsock
fs
rpmb
iommu
sound
mem
i2c
scmi
gpio
pmem
can
spi
media
rtc
```

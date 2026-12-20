(sec:device-types)=
# 设备类型

在 virtio 内置的队列、配置空间和特性协商机制之上，定义了若干种设备。

以下设备 ID 用于标识不同类型的 virtio 设备。部分设备 ID 保留给本规范目前尚未定义的设备。

如何发现可用的设备及其类型，取决于具体总线。

::::{list-table}
:header-rows: 1

* - 设备 ID
  - Virtio 设备
* - 0
  - 保留（无效）
* - 1
  - 网络设备
* - 2
  - 块设备
* - 3
  - 控制台
* - 4
  - 熵源
* - 5
  - 内存气球（传统）
* - 6
  - ioMemory
* - 7
  - rpmsg
* - 8
  - SCSI 主机
* - 9
  - 9P 传输
* - 10
  - mac80211 WLAN
* - 11
  - rproc 串口
* - 12
  - virtio CAIF
* - 13
  - 内存气球
* - 16
  - GPU 设备
* - 17
  - RTC（实时时钟）设备
* - 18
  - 输入设备
* - 19
  - Socket 设备
* - 20
  - 加密设备
* - 21
  - 信号分发模块
* - 22
  - pstore 设备
* - 23
  - IOMMU 设备
* - 24
  - 内存设备
* - 25
  - 声音设备
* - 26
  - 文件系统设备
* - 27
  - PMEM 设备
* - 28
  - RPMB 设备
* - 29
  - mac80211 hwsim 无线模拟设备
* - 30
  - 视频编码器设备
* - 31
  - 视频解码器设备
* - 32
  - SCMI 设备
* - 33
  - NitroSecureModule
* - 34
  - I2C 适配器
* - 35
  - 看门狗
* - 36
  - CAN 设备
* - 38
  - 参数服务器
* - 39
  - 音频策略设备
* - 40
  - 蓝牙设备
* - 41
  - GPIO 设备
* - 42
  - RDMA 设备
* - 43
  - 摄像头设备
* - 44
  - ISM 设备
* - 45
  - SPI 控制器
* - 46
  - TEE 设备
* - 47
  - CPU 气球设备
* - 48
  - 媒体设备
* - 49
  - USB 控制器
::::

上述设备中有一些未在本文档中规定，因为它们被认为尚不成熟或过于小众。需要注意的是，其中一些设备仅由现有的唯一实现来定义；它们将来可能成为规范的一部分，也可能被完全废弃，或者在本标准之外继续存在。本文档不再对其作进一步讨论。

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
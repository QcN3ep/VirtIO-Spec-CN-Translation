(sec:device-types-pmem-device)=
# PMEM 设备

virtio pmem 设备是一种持久内存（NVDIMM）设备，它提供基于 virtio 的异步刷新机制。这样一来，客户机里不必再单独维护一份页缓存，页缓存只留在主机侧。内存紧张时，主机可以针对所有客户机的页缓存整体做高效的回收决策，从而压低内存占用，让同一台主机上能塞下更多客户机。

virtio pmem 设备提供对字节可寻址持久内存的访问。这块持久内存是一段可以直接访问的系统内存，写入其中的数据要靠另外发送刷新（flush）命令才能落到持久介质上。已经刷新的写入，在设备复位和掉电之后依然保留。

(sec:device-types-pmem-device-device-id)=
## 设备 ID

  27

(sec:device-types-pmem-device-virtqueues)=
## virtqueue

0
: req_vq

(sec:device-types-pmem-device-feature-bits)=
## 特性位

VIRTIO_PMEM_F_SHMEM_REGION (0)
: 客户机物理地址范围将以共享内存区域的形式给出。

(sec:device-types-pmem-device-device-configuration-layout)=
## 设备配置布局

```c
struct virtio_pmem_config {
	le64 start;
	le64 size;
};
```

`start`
: 未协商 VIRTIO_PMEM_F_SHMEM_REGION 时，存放持久内存区域
  第一个字节的物理地址。

`size`
: 未协商 VIRTIO_PMEM_F_SHMEM_REGION 时，存放该地址范围的长度。

(sec:device-types-pmem-device-device-initialization)=
## 设备初始化

设备以两种方式之一把客户机物理地址告诉驱动：

1. 作为一个物理地址，通过 virtio_pmem_config 给出。

2. 作为一个共享内存区域。

驱动据此确定持久内存区域的起始地址和大小，为读写数据做准备。

驱动初始化 req_vq，为发送刷新请求做准备。

(devicenormative:device-types-pmem-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备初始化

若已协商 VIRTIO_PMEM_F_SHMEM_REGION，设备**必须**以共享内存区域的形式给出客户机物理地址，**必须**使用共享内存区域 ID 0，并且**应当**把 `start` 和 `size` 都置为零。

若未协商 VIRTIO_PMEM_F_SHMEM_REGION，设备**必须**以物理地址的形式给出客户机物理地址，把 `start` 设为绝对地址，把 `size` 设为该地址范围的字节数。

(drivernormative:device-types-pmem-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

若已协商 VIRTIO_PMEM_F_SHMEM_REGION，驱动**必须**通过共享内存 ID 0 查询物理地址范围，且**不得**使用 `start` 或 `stop`。

若未协商 VIRTIO_PMEM_F_SHMEM_REGION，驱动**必须**从 `start` 和 `stop` 读取物理地址范围。

(sec:device-types-pmem-driver-driver-operation-request-queues)=
## 驱动操作

请求的格式如下：

```c
struct virtio_pmem_req {
        le32 type;
};
```

`type` 是请求的命令类型。

可能的请求类型有：

```c
#define VIRTIO_PMEM_REQ_TYPE_FLUSH      0
```

(sec:device-types-pmem-driver-device-operation)=
## 设备操作

(devicenormative:device-types-pmem-device-device-operation-virtqueue-flush)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作：virtqueue 刷新

在完成刷新请求之前，设备**必须**保证该请求之前已经完成的写入在设备复位和掉电后仍然有效。

(sec:device-types-pmem-driver-device-operation-virtqueue-return)=
### 设备操作

```c
struct virtio_pmem_resp {
        le32 ret;
};
```

`ret` 是设备在命令完成后返回的值。

(devicenormative:device-types-pmem-device-device-operation-virtqueue-return)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作：virtqueue 返回

成功时设备**必须**返回 "0"，失败时返回 "-1"。

(sec:device-types-pmem-device-possible-security-implications)=
## 可能的安全影响

内存映射的后备设备怎么用，会带来一些潜在的安全影响。默认情况下，设备模拟使用 SHARED 内存映射。驱动与设备之间有一套约定：读写操作都通过共享内存区域进行。

如果恶意驱动或恶意设备映射了同一块内存区域，攻击者就能利用已知的侧信道攻击推测数据当前的状态。若攻击方和受害方在刷新或逐出操作之后恰好执行了相同的共享代码，攻击者可以通过执行时间上的差异推断出其他设备的数据。

(sec:device-types-pmem-device-possible-security-implications-countermeasures)=
## 对策

(sec:device-types-pmem-device-possible-security-implications-countermeasures-shared)=
### 使用 SHARED 映射时

如果一台设备的后备区域在多台设备之间共享，这个共享关系本身就可能成为侧信道攻击的切入点。对策是让每台设备都有自己独占（不与其他驱动共享）的 SHARED 后备内存。

(sec:device-types-pmem-device-possible-security-implications-countermeasures-private)=
### 使用 PRIVATE 映射时

与只读共享映射下的 SHARED 情形类似，PRIVATE 内存映射也存在被侧信道攻击的可能。virtio pmem 并不使用 PRIVATE，因此这种情形无需考虑。

(sec:device-types-pmem-device-possible-security-implications-countermeasures-workload)=
### 按负载选择映射方式

如果使用 SHARED 映射，而负载只是驱动内的单个应用、共享数据的风险很低甚至不存在，那么让设备共享同一块 SHARED 映射的后备区域也是一种合法配置。

(sec:device-types-pmem-device-possible-security-implications-countermeasures-cache-eviction)=
### 防止缓存逐出

用 virtio pmem 时，不要让文件系统的 trim 或 discard 之类命令把设备的共享区域逐出。这样一来，即使后备区域在多台设备之间以 SHARED 方式共享，也不会出现“逐出—重载”的缓存侧信道攻击。当然，如果每台设备都用各自的后备文件和共享映射，这一对策就不必要了。
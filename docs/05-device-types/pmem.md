(sec:device-types-pmem-device)=
# PMEM 设备

virtio pmem 设备是一种持久内存（NVDIMM）设备，它提供基于 virtio 的异步刷新机制。这样就无需在客户机中单独维护页缓存，页缓存只保留在主机中。在内存压力下，主机可以对所有客户机的页缓存页作出高效的内存回收决策。这有助于减少内存占用，使主机系统能够容纳更多客户机。

virtio pmem 设备提供对字节可寻址持久内存的访问。持久内存是一段可直接访问的系统内存。写入该内存的数据需要另外发送刷新（flush）命令才能持久化。已刷新的写入在设备复位和掉电后仍会保留。

(sec:device-types-pmem-device-device-id)=
## 设备 ID

27

(sec:device-types-pmem-device-virtqueues)=
## virtqueue

- 0：req_vq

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
: 未协商 VIRTIO_PMEM_F_SHMEM_REGION 时，包含持久内存区域第一个字节的物理地址。

`size`
: 未协商 VIRTIO_PMEM_F_SHMEM_REGION 时，包含该地址范围的长度。

(sec:device-types-pmem-device-device-initialization)=
## 设备初始化

设备通过以下两种方式之一向驱动指示客户机物理地址：

1. 作为物理地址，通过 virtio_pmem_config 给出。

2. 作为共享内存区域。

驱动确定持久内存区域的起始地址和大小，为读写数据做准备。

驱动初始化 req_vq，为发送刷新请求做准备。

(devicenormative:device-types-pmem-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备初始化

如果已协商 VIRTIO_PMEM_F_SHMEM_REGION，设备**必须**以共享内存区域的形式指示客户机物理地址。设备**必须**使用共享内存区域 ID 0。设备**应当**将 `start` 和 `size` 设为零。

如果未协商 VIRTIO_PMEM_F_SHMEM_REGION，设备**必须**以物理地址的形式指示客户机物理地址。设备**必须**将 `start` 设为绝对地址，将 `size` 设为该地址范围的大小（以字节为单位）。

(drivernormative:device-types-pmem-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

如果已协商 VIRTIO_PMEM_F_SHMEM_REGION，驱动**必须**通过共享内存 ID 0 查询物理地址范围，且**不得**使用 `start` 或 `stop`。[^tn-stop]

如果未协商 VIRTIO_PMEM_F_SHMEM_REGION，驱动**必须**从 `start` 和 `stop` 读取物理地址范围。[^tn-stop]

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

在完成刷新请求之前，设备**必须**确保在该刷新请求之前已完成的所有写入在设备复位和掉电后依然持久保留。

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

取决于内存映射后备设备的使用方式，可能存在潜在的安全影响。默认情况下，设备模拟采用 SHARED 内存映射。驱动与设备之间存在一项约定：通过访问共享内存区域来进行读写操作。

如果恶意驱动或恶意设备映射了同一内存区域，攻击者可以利用已知的侧信道攻击来推测数据的当前状态。如果攻击者和受害者在刷新或逐出操作之后以某种方式执行了相同的共享代码，攻击者就可以根据执行时间的差异推断出其他设备的数据。

(sec:device-types-pmem-device-possible-security-implications-countermeasures)=
## 对策

(sec:device-types-pmem-device-possible-security-implications-countermeasures-shared)=
### 使用 SHARED 映射时

如果某个设备的后备区域在多个设备之间共享，这可能被侧信道攻击用作度量手段。作为对策，每个设备都应拥有自己的（不与其他驱动共享的）SHARED 后备内存。

(sec:device-types-pmem-device-possible-security-implications-countermeasures-private)=
### 使用 PRIVATE 映射时

与采用只读共享映射的 SHARED 情形类似，PRIVATE 内存映射也可能存在侧信道攻击的风险。virtio pmem 不使用 PRIVATE，因此该用例与此无关。

(sec:device-types-pmem-device-possible-security-implications-countermeasures-workload)=
### 按负载选择映射方式

如果使用 SHARED 映射，且工作负载只是驱动内的单个应用，共享数据的风险很低甚至不存在，那么设备以 SHARED 映射共享同一后备区域可以作为一种有效配置。

(sec:device-types-pmem-device-possible-security-implications-countermeasures-cache-eviction)=
### 防止缓存逐出

使用 virtio pmem 时，不允许驱动的文件系统通过 trim 或 discard 之类的命令逐出设备的共享区域。这样，即使后备区域在多个设备之间以 SHARED 方式共享，也排除了“逐出—重载”（evict-reload）缓存侧信道攻击的任何可能。不过，如果每个设备使用各自的后备文件并采用共享映射，则不需要这一对策。

[^tn-stop]: **译注**　原文在这两条驱动要求中均写作 `stop`。配置结构 `struct virtio_pmem_config` 只有 `start` 和 `size` 两个字段，分别表示起始地址和以字节为单位的长度，并无表示终止地址的字段。
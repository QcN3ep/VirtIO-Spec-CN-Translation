(sec:basic-facilities-of-a-virtio-device-shared-memory-regions)=
# 共享内存区域

有些设备需要一块设备与驱动长期共享的内存，而不是像 virtqueue 元素那样在两者之间来回传递。共享内存区域就是为这类设备提供的附加设施。

典型用途包括共享缓存，以及带版本数据结构的版本池。

内存区域由设备分配并呈现给驱动。若设备由主机上的软件实现，这种安排使内存区域可以由主机上的某个库来分配，而设备对该库可能没有完全的控制权。

一个设备可以关联多个共享内存区域。每个区域都有一个 `shmid` 用于标识，其含义由具体设备决定。

共享内存区域的枚举与定位由具体传输方式决定。

内存一致性规则因区域和设备而异，由各设备按需规定。

(sec:basic-facilities-of-a-virtio-device-shared-memory-regions-addressing-within-regions)=
## 区域内的寻址

对共享内存区域的引用表示为相对于区域起始处的偏移，而不是绝对内存地址。偏移既用于共享内存中各个结构之间的相互引用，也用于 virtqueue 中那些指向共享内存的请求。`shmid` 可以显式给出，也可以从引用的上下文中推断。

(devicenormative:basic-facilities-of-a-virtio-device-shared-memory-regions)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：共享内存区域

共享内存区域**不得**暴露那些用于控制设备运行或用于流式传输数据的内存区域。
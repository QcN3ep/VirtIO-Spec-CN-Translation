(sec:basic-facilities-of-a-virtio-device-packed-virtqueues)=
# 紧凑式 virtqueue

紧凑式 virtqueue 是另一种更紧凑的 virtqueue 布局，使用可读写内存，也就是设备和驱动都能读、都能写的内存。

是否使用紧凑式 virtqueue，由 VIRTIO_F_RING_PACKED 特性位协商决定。

每个紧凑式 virtqueue 最多支持 2{sup}`15` 个条目。

在当前的传输方式下，virtqueue 位于驱动分配的客户机内存中。每个紧凑式 virtqueue 由三部分组成：

- 描述符环：占据描述符区域

- 驱动事件抑制：占据驱动区域

- 设备事件抑制：占据设备区域

其中描述符环又由描述符组成，每个描述符可以包含以下部分：

- 缓冲区 ID

- 元素地址

- 元素长度

- 标志

一个缓冲区由零个或多个设备可读的物理连续元素组成，其后是零个或多个设备可写的物理连续元素（每个缓冲区至少有一个元素）。

驱动想要向设备发送这样的缓冲区时，会将至少一个描述该缓冲区各元素的可用描述符写入描述符环。描述符通过其中的缓冲区 ID 与缓冲区关联。

随后驱动通知设备。设备处理完该缓冲区后，会将一个包含缓冲区 ID 的已用设备描述符写入描述符环（覆盖先前设为可用的驱动描述符），并发送已用事件通知。

描述符环以循环方式使用：驱动按顺序将描述符写入环中。到达环末尾后，下一个描述符就放在环的开头。一旦环里写满驱动描述符，驱动就停止发送新请求，等待设备开始处理描述符并写出一些已用描述符，然后再使新的驱动描述符可用。

类似地，设备按顺序从环中读取描述符，并检测驱动描述符是否已变为可用。设备每处理完描述符，就把已用描述符写回环中。

注意：设备按顺序读取驱动描述符并开始处理后，完成处理的顺序可能不同。已用设备描述符按处理完成的顺序写入。

设备事件抑制数据结构对设备而言是只写的。其中的信息用于减少设备事件的数量，即减少向设备发送的可用缓冲区通知。

驱动事件抑制数据结构对设备而言是只读的。其中的信息用于减少驱动事件的数量，即减少向驱动发送的已用缓冲区通知。

(sec:packed-virtqueues-driver-and-device-ring-wrap-counters)=
## 驱动与设备的环回绕计数器

驱动和设备应各自在内部维护一个初始化为 1 的单比特环回绕计数器。

驱动维护的计数器称为驱动环回绕计数器。驱动每次使环中最后一个描述符可用时，都会改变这个计数器的值（在使该描述符可用之后）。

设备维护的计数器称为设备环回绕计数器。设备每次使用环中最后一个描述符时，都会改变这个计数器的值（在将该描述符标记为已用之后）。

不难看出，若双方正在处理同一个描述符，或所有可用描述符都已使用完毕，则驱动中的驱动环回绕计数器与设备中的设备环回绕计数器相同。

为了将描述符标记为可用和已用，驱动和设备都使用以下两个标志：

```c
#define VIRTQ_DESC_F_AVAIL     (1 << 7)
#define VIRTQ_DESC_F_USED      (1 << 15)
```

要将描述符标记为可用，驱动把 Flags 中的 VIRTQ_DESC_F_AVAIL 位设为与内部驱动环回绕计数器相同的值。同时把 VIRTQ_DESC_F_USED 位设为相反值（即与内部驱动环回绕计数器不一致）。

要将描述符标记为已用，设备把 Flags 中的 VIRTQ_DESC_F_USED 位设为与内部设备环回绕计数器相同的值。同时把 VIRTQ_DESC_F_AVAIL 位设为*相同*的值。

因此，可用描述符的 VIRTQ_DESC_F_AVAIL 与 VIRTQ_DESC_F_USED 位不同，已用描述符的这两个位相同。

注意，这一观察主要用于合理性检查，因为这些只是必要条件而非充分条件。例如，所有描述符初始时都为零。要检测已用和可用描述符，驱动和设备可以跟踪最近一次观察到的 VIRTQ_DESC_F_USED/VIRTQ_DESC_F_AVAIL 值。检测 VIRTQ_DESC_F_AVAIL/VIRTQ_DESC_F_USED 位的变化，还可能有其他方法。

(sec:packed-virtqueues-polling-of-available-and-used-descriptors)=
## 可用与已用描述符的轮询

设备描述符和驱动描述符的写入通常可以重排序，但每一方（驱动和设备）只需轮询（或检测）内存中的单个位置：在循环顺序中紧接上一次处理的描述符之后的下一个设备描述符。

有时设备处理完一批多个可用描述符后，只需写出一个已用描述符。如下文更详细所述，使用描述符链接或按序使用描述符时会出现这种情况。此时，设备写出一个已用描述符，其缓冲区 ID 为该组中最后一个描述符的缓冲区 ID。处理完该已用描述符后，设备和驱动都按该组中其余描述符的数量在环中向前跳过，直到处理（驱动为读取，设备为写入）下一个已用描述符。

(sec:packed-virtqueues-write-flag)=
## 写标志

在可用描述符中，Flags 中的 VIRTQ_DESC_F_WRITE 位用于标明该描述符对应缓冲区中的只写元素还是只读元素。

```c
/* This marks a descriptor as device write-only (otherwise device read-only). */
#define VIRTQ_DESC_F_WRITE     2
```

在已用描述符中，该位用于指明设备是否已向缓冲区的任何部分写入数据。

(sec:packed-virtqueues-element-address-and-length)=
## 元素地址与长度

在可用描述符中，元素地址对应缓冲区元素的物理地址。元素长度存放该元素的长度，并假定该元素物理连续。

在已用描述符中，不使用元素地址。元素长度给出设备已初始化（写入）的缓冲区长度。

若已用描述符不带 VIRTQ_DESC_F_WRITE 标志，则元素长度为保留字段，驱动会忽略它。

(sec:packed-virtqueues-scatter-gather-support)=
## 分散/聚集支持

有些驱动需要能在请求中提供一个由多个缓冲区元素组成的列表（也称分散/聚集列表）。有两个特性支持这一点：描述符链接和间接描述符。

如果驱动未使用这两个特性中的任何一个，则每个缓冲区都是物理连续的，要么只读要么只写，并且由单个描述符完整描述。

若两个特性都已协商，则只要每个列表只包含同一类型的描述符，在环中混合使用间接与非间接描述符就是允许的。这种做法并不常见（大多数实现要么全部使用非间接描述符创建列表，要么总是使用单个间接元素）。

分散/聚集列表仅适用于可用描述符。单个已用描述符对应整个列表。

设备通过传输方式特定或设备特定的值限制列表中描述符的数量。若不加限制，列表中描述符的最大数量即为 virtqueue 大小。

(sec:packed-virtqueues-next-flag-descriptor-chaining)=
## Next 标志：描述符链接

紧凑式环格式允许驱动用多个描述符向设备提供分散/聚集列表，并为除最后一个可用描述符之外的所有描述符设置 Flags 中的 VIRTQ_DESC_F_NEXT 位。

```c
/* This marks a buffer as continuing. */
#define VIRTQ_DESC_F_NEXT   1
```

缓冲区 ID 包含在列表的最后一个描述符中。

驱动总是等列表的其余描述符都写入环之后，才使列表中的第一个描述符可用。这保证了设备永远不会在环中观察到不完整的分散/聚集列表。

注意：所有标志（包括 VIRTQ_DESC_F_AVAIL、VIRTQ_DESC_F_USED 和 VIRTQ_DESC_F_WRITE）都必须在列表中的每个描述符上正确置位或清零，而不只是在第一个描述符上。

设备为整个列表只写出一个已用描述符，然后按列表中描述符的数量向前跳过。驱动需要跟踪每个缓冲区 ID 对应的列表大小，以便跳到设备写入下一个已用描述符的位置。

例如，如果设备按描述符变为可用的先后顺序使用它们，那么已用描述符会覆盖列表中的第一个可用描述符，下一个列表的已用描述符又会覆盖下一个列表中的第一个可用描述符，依此类推。

VIRTQ_DESC_F_NEXT 在已用描述符中为保留位，驱动应忽略它。

(sec:packed-virtqueues-indirect-flag-scatter-gather-support)=
## Indirect 标志：分散/聚集支持

有些设备能通过并发分发许多大请求获益。VIRTIO_F_INDIRECT_DESC 特性支持这种做法。为了增加环容量，驱动可以把一张（对设备只读的）间接描述符表存放在内存中的任意位置，并在主 virtqueue 中插入一个描述符（其 `Flags` 中的 VIRTQ_DESC_F_INDIRECT 位置位），该描述符指向一个缓冲区元素，其中存放着这张间接描述符表。`addr` 和 `len` 分别给出间接表的地址和以字节计的长度。

```c
/* This means the element contains a table of descriptors. */
#define VIRTQ_DESC_F_INDIRECT   4
```

间接表的布局结构如下（`len` 是指向该表的描述符的缓冲区长度，它是一个变量）：

```c
struct pvirtq_indirect_descriptor_table {
        /* The actual descriptor structures (struct pvirtq_desc each) */
        struct pvirtq_desc desc[len / sizeof(struct pvirtq_desc)];
};
```

第一个描述符位于间接描述符表的起始处，其余间接描述符紧随其后。`flags` 中的 VIRTQ_DESC_F_WRITE 位是间接表中描述符唯一有效的标志位。其他位为保留位，设备会忽略它们。缓冲区 ID 也是保留的，设备会忽略它。

在设置了 VIRTQ_DESC_F_INDIRECT 的描述符中，VIRTQ_DESC_F_WRITE 为保留位，设备会忽略它。

(sec:packed-virtqueues-in-order-use-of-descriptors)=
## 描述符的按序使用

有些设备总是按描述符变为可用的顺序使用它们。这些设备可以提供 VIRTIO_F_IN_ORDER 特性。如果协商了该特性，设备只需写出一个已用描述符（其缓冲区 ID 对应批次中最后一个描述符），即可告知驱动这一批缓冲区已被使用。

然后设备按批次大小在环中向前跳过这段距离。驱动需要查找已用的缓冲区 ID 并计算批次大小，才能前进到设备将写入下一个已用描述符的位置。

这样，已用描述符就会覆盖批次中的第一个可用描述符，下一批次的已用描述符覆盖下一批次中的第一个可用描述符，依此类推。

对于设备跳过、没有写出已用描述符的缓冲区，可以认为设备已完全使用（读取或写入）。

(sec:packed-virtqueues-multi-buffer-requests)=
## 多缓冲区请求

有些设备在处理单个请求时会组合多个缓冲区。这些设备总是先将请求中其余描述符（对应其余缓冲区，按环顺序位于第一个描述符之后）标记为已用并写入环，然后才将请求中第一个缓冲区对应的描述符标记为已用。这保证了驱动永远不会在环中观察到不完整的请求。

(sec:packed-virtqueues-driver-and-device-event-suppression)=
## 驱动与设备事件抑制

在许多系统中，已用和可用缓冲区通知会带来可观的开销。为了减轻这种开销，每个 virtqueue 都包含两个相同的结构，用于控制设备与驱动之间的通知。

驱动事件抑制结构对设备而言是只读的，用于控制设备向驱动发送的已用缓冲区通知。

设备事件抑制结构对驱动而言是只读的，用于控制驱动向设备发送的可用缓冲区通知。

每个事件抑制结构都包含以下字段：

描述符环变更事件标志
: 取值为：

  ```c
  /* Enable events */
  #define RING_EVENT_FLAGS_ENABLE 0x0
  /* Disable events */
  #define RING_EVENT_FLAGS_DISABLE 0x1
  /*
   * Enable events for a specific descriptor
   * (as specified by Descriptor Ring Change Event Offset/Wrap Counter).
   * Only valid if VIRTIO_F_EVENT_IDX has been negotiated.
   */
  #define RING_EVENT_FLAGS_DESC 0x2
  /* The value 0x3 is reserved */
  ```

描述符环变更事件偏移
: 若事件标志设置为描述符特定事件：环内偏移（以描述符大小为单位）。仅当该描述符设为可用/已用时才会触发事件。

描述符环变更事件回绕计数器
: 若事件标志设置为描述符特定事件：环内偏移（以描述符大小为单位）。仅当环回绕计数器与该值匹配且描述符设为可用/已用时才会触发事件。[^tn-event-wrap]

在写出一些描述符之后，设备和驱动都应查阅相应的结构，分别确定是否应发送已用缓冲区通知和可用缓冲区通知。

(sec:packed-virtqueues-structure-size-and-alignment)=
### 结构大小与对齐

virtqueue 的每个部分在客户机内存中都是物理连续的，并且有不同的对齐要求。

virtqueue 各部分的内存对齐与大小要求（以字节为单位）汇总于下表：

::::{list-table}
:header-rows: 1

* - virtqueue 组成部分
  - 对齐
  - 大小
* - 描述符环
  - 16
  - 16 *(队列大小)
* - 设备事件抑制
  - 4
  - 4
* - 驱动事件抑制
  - 4
  - 4
::::

对齐列给出 virtqueue 各部分的最小对齐要求。

大小列给出 virtqueue 各部分的总字节数。

队列大小对应 virtqueue 中描述符的最大数量[^fn1]。队列大小的值不必是 2 的幂。

(drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：virtqueue

驱动**必须**确保 virtqueue 每个部分首字节的物理地址是上表中指定对齐值的整数倍。

(devicenormative:basic-facilities-of-a-virtio-device-packed-virtqueues)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：virtqueue

设备**必须**按照驱动描述符在环中出现的顺序开始处理它们。设备**必须**按照完成顺序开始将设备描述符写入环中。设备**可以**对已经开始的描述符写操作进行重排序。

(sec:basic-facilities-of-a-virtio-device-packed-virtqueues-the-virtqueue-descriptor-format)=
## virtqueue 描述符格式

可用描述符指向驱动正在发送给设备的缓冲区。`addr` 是物理地址，描述符通过 `id` 字段与缓冲区关联。

```c
struct pvirtq_desc {
        /* Buffer Address. */
        le64 addr;
        /* Buffer Length. */
        le32 len;
        /* Buffer ID. */
        le16 id;
        /* The flags depending on descriptor type. */
        le16 flags;
};
```

描述符环初始化为零。

(sec:basic-facilities-of-a-virtio-device-packed-virtqueues-event-suppression-structure-format)=
## 事件抑制结构格式

以下结构用于减少驱动与设备之间发送的通知数量。

```c
struct pvirtq_event_suppress {
        le16 {
             desc_event_off : 15; /* Descriptor Ring Change Event Offset */
             desc_event_wrap : 1; /* Descriptor Ring Change Event Wrap Counter */
        } desc; /* If desc_event_flags set to RING_EVENT_FLAGS_DESC */
        le16 {
             desc_event_flags : 2, /* Descriptor Ring Change Event Flags */
             reserved : 14; /* Reserved, set to 0 */
        } flags;
};
```

(devicenormative:basic-facilities-of-a-virtio-device-packed-virtqueues-the-virtqueue-descriptor-table)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：virtqueue 描述符表

设备**不得**写入设备可读缓冲区，且**不应当**读取设备可写缓冲区。除非观察到描述符 `flags` 中的 VIRTQ_DESC_F_AVAIL 位发生变化（例如相对于初始零值），设备**不得**使用该描述符。设备在更改描述符 `flags` 中的 VIRTQ_DESC_F_USED 位之后，**不得**再更改该描述符。

(drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues-the-virtqueue-descriptor-table)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：virtqueue 描述符表

除非观察到描述符 `flags` 中的 VIRTQ_DESC_F_USED 位发生变化，驱动**不得**更改该描述符。驱动在更改描述符 `flags` 中的 VIRTQ_DESC_F_AVAIL 位之后，**不得**再更改该描述符。通知设备时，驱动**必须**让 `next_off` 和 `next_wrap` 与下一个尚未对设备可用的描述符相匹配。驱动**可以**不提供任何新描述符，直接发送多次可用缓冲区通知。

(drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues-scatter-gather-support)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：分散/聚集支持

驱动**不得**创建超过设备允许长度的描述符列表。

驱动**不得**创建长度超过队列大小的描述符列表。

这意味着描述符列表中禁止出现环路！

驱动**必须**将所有设备可写描述符元素放在所有设备可读描述符元素之后。

驱动写入整个描述符列表时，**不得**依赖设备先使用更多描述符来腾出空间。驱动**必须**确保环中有足够空间容纳整个列表，然后才能将列表中的第一个描述符设为对设备可用。

在构成列表的所有后续描述符都变为可用之前，驱动**不得**将列表中的第一个描述符设为可用。

(devicenormative:basic-facilities-of-a-virtio-device-packed-virtqueues-scatter-gather-support)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：分散/聚集支持

由 VIRTQ_DESC_F_NEXT 标志链接的列表，设备**必须**按驱动使其可用的顺序使用其中的描述符。

设备**可以**限制列表中允许的缓冲区数量。

(drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：间接描述符

除非已协商 VIRTIO_F_INDIRECT_DESC 特性，驱动**不得**设置 VIRTQ_DESC_F_INDIRECT 标志。驱动**不得**在间接描述符中设置除 DESC_F_WRITE 之外的任何标志。[^tn-write-flag]

驱动**不得**创建超过设备允许长度的描述符链。

驱动**不得**在由 VIRTQ_DESC_F_NEXT 链接的分散/聚集列表中写入设置了 VIRTQ_DESC_F_INDIRECT 的直接描述符。`flags`。[^tn-stray-flags]

(sec:basic-facilities-of-a-virtio-device-packed-virtqueues-virtqueue-operation)=
## virtqueue 操作

virtqueue 操作分为两部分：向设备提供新的可用缓冲区，以及处理来自设备的已用缓冲区。

下面更详细地给出使用紧凑式 virtqueue 格式时这两部分各自的要求。

(sec:basic-facilities-of-a-virtio-device-packed-virtqueues-supplying-buffers-to-the-device)=
## 向设备提供缓冲区

驱动按如下方式向设备的某个 virtqueue 提供缓冲区：

1. 驱动将缓冲区放入描述符环中的空闲描述符。

2. 驱动执行适当的内存屏障，确保在检查通知抑制之前已更新描述符。

3. 如果通知未被抑制，驱动会向设备发出新可用缓冲区的通知。

下面更详细地给出各阶段的要求。

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-placing-available-buffers-into-the-descriptor-ring)=
### 将可用缓冲区放入描述符环

对每个缓冲区元素 b：

1. 获取下一个描述符表条目 d

2. 获取下一个空闲的缓冲区 ID 值

3. 将 `d.addr` 设置为 b 起始处的物理地址

4. 将 `d.len` 设置为 b 的长度。

5. 将 `d.id` 设置为缓冲区 ID

6. 按如下方式计算标志：

   1. 如果 b 是设备可写的，将 VIRTQ_DESC_F_WRITE 位设为 1，否则设为 0

   2. 将 VIRTQ_DESC_F_AVAIL 位设为驱动环回绕计数器的当前值

   3. 将 VIRTQ_DESC_F_USED 位设为相反的值

7. 执行内存屏障，确保描述符已初始化

8. 将 `d.flags` 设置为计算出的标志值

9. 如果 d 是环中最后一个描述符，翻转驱动环回绕计数器

10. 否则，递增 d 使其指向下一个描述符

这样就使一个单描述符缓冲区变为可用。不过，一般而言，驱动**可以**在单个请求中使用一批描述符。这种情况下，驱动会把第一个描述符的标志更新（以及之前的内存屏障）推迟到其余描述符全部初始化之后。

一旦驱动更新了描述符的 `flags` 字段，该描述符及其内容即对外公开。设备**可以**立即访问该描述符、驱动创建的后续任何描述符以及它们所指向的内存。

(drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues-supplying-buffers-to-the-device-updating-flags)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：更新 flags

驱动**必须**在更新 `flags` 之前执行适当的内存屏障，以确保设备看到最新的内容。

(sec:basic-facilities-of-a-virtio-device-packed-virtqueues-supplying-buffers-to-the-device-sending-available-buffer-notifications)=
### 发送可用缓冲区通知

通知设备的实际方法取决于具体总线，但通常开销较大。因此，如果设备不需要这些通知，**可以**使用构成设备区域的事件抑制结构来抑制此类通知，详见第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-packed-virtqueues-event-suppression-structure-format>` 节。

驱动必须注意，先公开新的 `flags` 值，然后再检查通知是否受到抑制。

(sec:basic-facilities-of-a-virtio-device-packed-virtqueues-supplying-buffers-to-the-device-implementation-example)=
### 实现示例

下面是一个驱动代码示例。[^tn-desc-addr]它不尝试减少可用缓冲区通知的数量，也不支持 VIRTIO_F_EVENT_IDX 特性。

```c
/* Note: vq->avail_wrap_count is initialized to 1 */
/* Note: vq->sgs is an array same size as the ring */

id = alloc_id(vq);

first = vq->next_avail;
sgs = 0;
for (each buffer element b) {
        sgs++;

        vq->ids[vq->next_avail] = -1;
        vq->desc[vq->next_avail].address = get_addr(b);
        vq->desc[vq->next_avail].len = get_len(b);

        avail = vq->avail_wrap_count ? VIRTQ_DESC_F_AVAIL : 0;
        used = !vq->avail_wrap_count ? VIRTQ_DESC_F_USED : 0;
        f = get_flags(b) | avail | used;
        if (b is not the last buffer element) {
                f |= VIRTQ_DESC_F_NEXT;
        }

        /* Don't mark the 1st descriptor available until all of them are ready. */
        if (vq->next_avail == first) {
                flags = f;
        } else {
                vq->desc[vq->next_avail].flags = f;
        }

        last = vq->next_avail;

        vq->next_avail++;

        if (vq->next_avail >= vq->size) {
                vq->next_avail = 0;
                vq->avail_wrap_count ^= 1;
        }
}
vq->sgs[id] = sgs;
/* ID included in the last descriptor in the list */
vq->desc[last].id = id;
write_memory_barrier();
vq->desc[first].flags = flags;

memory_barrier();

if (vq->device_event.flags != RING_EVENT_FLAGS_DISABLE) {
        notify_device(vq);
}
```

(drivernormative:basic-facilities-of-a-virtio-device-packed-virtqueues-supplying-buffers-to-the-device-sending-available-buffer-notifications)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：发送可用缓冲区通知

驱动**必须**在读取占据设备区域的事件抑制结构之前执行适当的内存屏障。否则，本应发送的可用缓冲区通知可能发不出去。

(sec:basic-facilities-of-a-virtio-device-packed-virtqueues-receiving-used-buffers-from-the-device)=
## 从设备接收已用缓冲区

设备一旦使用了描述符所指向的缓冲区（对其读取或写入，或两者兼有，取决于 virtqueue 和设备的性质），就会向驱动发送已用缓冲区通知，详见第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-packed-virtqueues-event-suppression-structure-format>` 节。

::::{note}
为获得最佳性能，驱动**可以**在处理已用缓冲区期间禁用已用缓冲区通知，但要注意：清空环之后、重新启用已用缓冲区通知之前，可能丢失通知。通常的处理方法是在重新启用通知后再次检查是否有更多已用缓冲区：
::::

```c
/* Note: vq->used_wrap_count is initialized to 1 */

vq->driver_event.flags = RING_EVENT_FLAGS_DISABLE;

for (;;) {
        struct pvirtq_desc *d = vq->desc[vq->next_used];

        /*
         * Check that
         * 1. Descriptor has been made available. This check is necessary
         *    if the driver is making new descriptors available in parallel
         *    with this processing of used descriptors (e.g. from another thread).
         *    Note: there are many other ways to check this, e.g.
         *    track the number of outstanding available descriptors or buffers
         *    and check that it's not 0.
         * 2. Descriptor has been used by the device.
         */
        flags = d->flags;
        bool avail = flags & VIRTQ_DESC_F_AVAIL;
        bool used = flags & VIRTQ_DESC_F_USED;
        if (avail != vq->used_wrap_count || used != vq->used_wrap_count) {
                vq->driver_event.flags = RING_EVENT_FLAGS_ENABLE;
                memory_barrier();

                /*
                 * Re-test in case the driver made more descriptors available in
                 * parallel with the used descriptor processing (e.g. from another
                 * thread) and/or the device used more descriptors before the driver
                 * enabled events.
                 */
                flags = d->flags;
                bool avail = flags & VIRTQ_DESC_F_AVAIL;
                bool used = flags & VIRTQ_DESC_F_USED;
                if (avail != vq->used_wrap_count || used != vq->used_wrap_count) {
                        break;
                }

                vq->driver_event.flags = RING_EVENT_FLAGS_DISABLE;
        }

        read_memory_barrier();

        /* skip descriptors until the next buffer */
        id = d->id;
        assert(id < vq->size);
        sgs = vq->sgs[id];
        vq->next_used += sgs;
        if (vq->next_used >= vq->size) {
                vq->next_used -= vq->size;
                vq->used_wrap_count ^= 1;
        }

        free_id(vq, id);

        process_buffer(d);
}
```

[^fn1]: 例如，若队列大小为 4，则任意给定时刻最多可以有 4 个缓冲区排队。

[^tn-event-wrap]: **译注**　原文对回绕计数器的说明重复了上一字段的“环内偏移（以描述符大小为单位）”。按后一句的触发条件，此字段用于与环回绕计数器比较。

[^tn-write-flag]: **译注**　原文此处写作 `DESC_F_WRITE`，第 {numref}`{number} <sec:packed-virtqueues-write-flag>` 节中定义的标志名为 `VIRTQ_DESC_F_WRITE`。

[^tn-stray-flags]: **译注**　原文句末有一个孤立的 `flags`，疑为编辑残留。

[^tn-desc-addr]: **译注**　原文示例使用 `.address`，第 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-packed-virtqueues-the-virtqueue-descriptor-format>` 节的 `struct pvirtq_desc` 中对应的字段名为 `addr`。

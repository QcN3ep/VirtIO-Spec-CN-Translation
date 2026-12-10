(sec:basic-facilities-of-a-virtio-device-split-virtqueues)=
# 分离式 virtqueue

本标准 1.0 版（及更早版本）只支持分离式 virtqueue 格式。

分离式 virtqueue 格式将 virtqueue 分成若干部分，每一部分只能由驱动或设备之一写入，而不能由双方同时写入。将缓冲区置为可用以及标记为已用时，需要更新多个部分和/或某一部分内的多个位置。

每个队列都有一个 16 位的队列大小参数，用于设定表项数量，并隐含队列的总大小。

每个 virtqueue 由三部分组成：

- 描述符表（Descriptor Table）——占据描述符区（Descriptor Area）

- 可用环（Available Ring）——占据驱动区（Driver Area）

- 已用环（Used Ring）——占据设备区（Device Area）

每一部分在客户机内存中都是物理连续的，并且有不同的对齐要求。

下表汇总了 virtqueue 各部分的内存对齐与大小要求（以字节为单位）：

::::{list-table}
:header-rows: 1

* - virtqueue 组成部分
  - 对齐
  - 大小
* - 描述符表
  - 16
  - 16 *(Queue Size)
* - 可用环
  - 2
  - 6 + 2 *(Queue Size)
* - 已用环
  - 4
  - 6 + 8 *(Queue Size)
::::

“对齐”列给出 virtqueue 各部分的最小对齐值。

“大小”列给出 virtqueue 各部分的总字节数。

Queue Size 对应 virtqueue 中缓冲区的最大数量[^fn1]，其值总是 2 的幂，最大为 32768。该值以总线特定的方式指定。

驱动想要向设备发送缓冲区时，会填写描述符表中的一个槽位（或将多个描述符链接起来），将描述符索引写入可用环，然后通知设备。设备处理完缓冲区后，将描述符索引写入已用环，并发送已用缓冲区通知。

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：Virtqueue

驱动**必须**确保每个 virtqueue 部分首字节的物理地址是上表中指定对齐值的整数倍。

(sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-layout)=
## 传统接口：关于 virtqueue 布局的说明

对于传统接口，virtqueue 布局还有若干额外的限制：

每个 virtqueue 占据两个或更多物理连续的页（通常定义为 4096 字节，但取决于传输方式；下文称为 Queue Align），并由三部分组成：

::::{list-table}

* - 描述符表
  - 可用环（……填充……）
  - 已用环
::::

总线特定的 Queue Size 字段控制 virtqueue 的总字节数。使用传统接口时，过渡驱动**必须**从设备获取 Queue Size 字段，并**必须**按照以下公式为 virtqueue 分配总字节数（Queue Align 由 qalign 给出，Queue Size 由 qsz 给出）：

```c
#define ALIGN(x) (((x) + qalign) & ~qalign)
static inline unsigned virtq_size(unsigned int qsz)
{
     return ALIGN(sizeof(struct virtq_desc)*qsz + sizeof(u16)*(3 + qsz))
          + ALIGN(sizeof(u16)*3 + sizeof(struct virtq_used_elem)*qsz);
}
```

这会因填充而浪费一些空间。使用传统接口时，过渡设备和驱动都**必须**使用以下 virtqueue 布局结构来定位 virtqueue 的各元素：

```c
struct virtq {
        // The actual descriptors (16 bytes each)
        struct virtq_desc desc[ Queue Size ];

        // A ring of available descriptor heads with free-running index.
        struct virtq_avail avail;

        // Padding to the next Queue Align boundary.
        u8 pad[ Padding ];

        // A ring of used descriptor heads with free-running index.
        struct virtq_used used;
};
```

(sec:basic-facilities-of-a-virtio-device-virtqueues-legacy-interfaces-a-note-on-virtqueue-endianness)=
## 传统接口：关于 virtqueue 字节序的说明

注意，使用传统接口时，过渡设备和驱动**必须**使用客户机的本机字节序作为 virtqueue 中各字段的字节序。这与本标准为非传统接口规定的小端序相反。这里假定宿主机已经知晓客户机的字节序。

(sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing)=
## 消息分帧

用描述符对消息进行分帧与缓冲区的内容无关。例如，一个网络发送缓冲区包含 12 字节的头部，后面跟着网络数据包。最简单的做法是将其放入描述符表：一个 12 字节的输出描述符后跟一个 1514 字节的输出描述符；但若头部与数据包相邻，也可以只用一个 1526 字节的输出描述符，甚至可以用三个或更多描述符（这种情况下可能损失效率）。

注意，某些设备实现对描述符总大小设有较大但合理的限制（例如基于宿主机操作系统中的 IOV_MAX）。这在实践中并未造成问题：构造出大小不合理的描述符的驱动——例如把一个网络数据包拆成 1500 个单字节描述符——不会得到多少同情！

(devicenormative:basic-facilities-of-a-virtio-device-message-framing)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：消息分帧

设备**不得**对描述符的具体排列方式做出假设。设备**可以**对一条链中允许的描述符数量设置合理的上限。

(drivernormative:basic-facilities-of-a-virtio-device-message-framing)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：消息分帧

驱动**必须**将所有设备可写的描述符元素放在所有设备可读的描述符元素之后。

驱动**不应当**使用过多的描述符来描述一个缓冲区。

(sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing-legacy-interface-message-framing)=
### 传统接口：消息分帧

遗憾的是，尽管本规范有上述表述，最初的驱动实现还是使用了简单的布局，设备也逐渐依赖了这种布局。此外，virtio_blk SCSI 命令的规范要求从帧边界推断字段长度（见 {numref}`{number} {name} <sec:device-types-block-device-device-operation-legacy-interface-device-operation>`）

因此，使用传统接口时，VIRTIO_F_ANY_LAYOUT 特性向设备和驱动双方表明不对分帧做任何假设。未协商该特性时对过渡驱动的要求在各设备章节中给出。

(sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table)=
## virtqueue 描述符表

描述符表引用驱动提供给设备使用的缓冲区。`addr` 是物理地址，缓冲区可以通过 `next` 链接起来。每个描述符描述一个对设备只读（“设备可读”）或对设备只写（“设备可写”）的缓冲区，但一条描述符链可以同时包含设备可读和设备可写的缓冲区。

提供给设备的内存，其实际内容取决于设备类型。最常见的做法是：数据以一段供设备读取的头部（包含小端序字段）开始，并以一段供设备写入的状态尾部结束。

```c
struct virtq_desc {
        /* Address (guest-physical). */
        le64 addr;
        /* Length. */
        le32 len;

/* This marks a buffer as continuing via the next field. */
#define VIRTQ_DESC_F_NEXT   1
/* This marks a buffer as device write-only (otherwise device read-only). */
#define VIRTQ_DESC_F_WRITE     2
/* This means the buffer contains a list of buffer descriptors. */
#define VIRTQ_DESC_F_INDIRECT   4
        /* The flags as indicated above. */
        le16 flags;
        /* Next field if flags & NEXT */
        le16 next;
};
```

表中描述符的数量由该 virtqueue 的队列大小定义：这也是描述符链可能的最大长度。

如果已协商 VIRTIO_F_IN_ORDER，驱动按环的顺序使用描述符：从表中偏移 0 开始，到表末尾时回绕。

::::{note}
传统的 {ref}`[Virtio PCI Draft] <intro:virtio-pci-draft>` 将该结构称为 vring_desc，将常量称为 VRING_DESC_F_NEXT 等，但布局和取值完全相同。
::::

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：virtqueue 描述符表

设备**不得**写入设备可读的缓冲区，且**不应当**读取设备可写的缓冲区（出于调试或诊断目的**可以**这样做）。设备**不得**写入任何描述符表表项。

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：virtqueue 描述符表

驱动**不得**添加总长度超过 2{sup}`32` 字节的描述符链；这意味着描述符链中禁止出现环路！

如果已协商 VIRTIO_F_IN_ORDER，驱动向设备提供表中偏移 `x` 处、`flags` 中设置了 VRING_DESC_F_NEXT 的描述符时，**必须**将表中最后一个描述符（即 `x = queue_size - 1` 处）的 `next` 设为 0，其余描述符的 `next` 设为 `x + 1`。

(sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors)=
### 间接描述符

某些设备通过并发派发大量大型请求而获益。VIRTIO_F_INDIRECT_DESC 特性支持这种做法（见 {ref}`sec:virtio-queue-h`）。为增加环的容量，驱动可以在内存任意位置存放一张间接描述符表，并在主 virtqueue 中插入一个描述符（其 `flags`&VIRTQ_DESC_F_INDIRECT 已置位），指向包含该间接描述符表的内存缓冲区；`addr` 和 `len` 分别表示间接表的地址和以字节为单位的长度。

间接表的布局结构如下（`len` 是引用该表的描述符的长度，它是一个变量，因此这段代码无法编译）：

```c
struct indirect_descriptor_table {
        /* The actual descriptors (16 bytes each) */
        struct virtq_desc desc[len / 16];
};
```

第一个间接描述符位于间接描述符表的起始处（索引 0），其余间接描述符通过 `next` 链接。没有有效 `next` 的间接描述符（`flags`&VIRTQ_DESC_F_NEXT 未置位）标志着描述符到此结束。单张间接描述符表可以同时包含设备可读和设备可写的描述符。

如果已协商 VIRTIO_F_IN_ORDER，间接描述符按顺序使用连续索引：索引 0 之后是索引 1，再之后是索引 2，依此类推。

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：间接描述符

除非已协商 VIRTIO_F_INDIRECT_DESC 特性，驱动**不得**设置 VIRTQ_DESC_F_INDIRECT 标志。驱动**不得**在间接描述符内设置 VIRTQ_DESC_F_INDIRECT 标志（即每个描述符只能对应一张表）。

驱动**不得**创建长度超过设备 Queue Size 的描述符链。

驱动**不得**在 `flags` 中同时设置 VIRTQ_DESC_F_INDIRECT 和 VIRTQ_DESC_F_NEXT。

如果已协商 VIRTIO_F_IN_ORDER，间接描述符**必须**按顺序出现，第 1 个描述符的 `next` 取值为 1，第 2 个为 2，依此类推。

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table-indirect-descriptors)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：间接描述符

设备**必须**忽略引用间接表的描述符中的只写标志（`flags`&VIRTQ_DESC_F_WRITE）。

设备**必须**处理如下情况：零个或多个普通链接描述符之后跟着一个 `flags`&VIRTQ_DESC_F_INDIRECT 已置位的描述符。

::::{note}
虽然不常见（大多数实现要么完全用非间接描述符构造链，要么只使用单个间接元素），但这种布局是有效的。
::::

(sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-available-ring)=
## virtqueue 可用环

可用环的布局结构如下：

```c
struct virtq_avail {
#define VIRTQ_AVAIL_F_NO_INTERRUPT      1
        le16 flags;
        le16 idx;
        le16 ring[ /* Queue Size */ ];
        le16 used_event; /* Only if VIRTIO_F_EVENT_IDX */
};
```

驱动使用可用环向设备提供缓冲区：每个环表项指向一条描述符链的头部。它只由驱动写入、由设备读取。

`idx` 字段指示驱动下一个要放入环中的描述符表项的位置（对队列大小取模），从 0 开始递增。

::::{note}
传统的 {ref}`[Virtio PCI Draft] <intro:virtio-pci-draft>` 将该结构称为 vring_avail，将常量称为 VRING_AVAIL_F_NO_INTERRUPT，但布局和取值完全相同。
::::

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-available-ring)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：virtqueue 可用环

驱动**不得**递减 virtqueue 上可用的 `idx`（即没有办法“撤回”已暴露的缓冲区）。

(sec:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression)=
## 已用缓冲区通知抑制

如果未协商 VIRTIO_F_EVENT_IDX 特性位，可用环中的 `flags` 字段为驱动提供一种粗略的机制，告知设备：驱动不希望在缓冲区被使用时收到通知。否则，`used_event` 是性能更好的替代方案，驱动通过它指定设备在需要发送通知之前可以推进多远。

这两种通知抑制方法都与设备不同步，因此并不可靠，但仍是有用的优化手段。

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：已用缓冲区通知抑制

如果未协商 VIRTIO_F_EVENT_IDX 特性位：

- 驱动**必须**将 `flags` 设为 0 或 1。

- 驱动**可以**将 `flags` 设为 1，以告知设备不需要通知。

否则，如果已协商 VIRTIO_F_EVENT_IDX 特性位：

- 驱动**必须**将 `flags` 设为 0。

- 驱动**可以**使用 `used_event` 告知设备：在设备将索引为 `used_event` 所指定值的表项写入已用环之前（等价地，在已用环中的 `idx` 达到 `used_event` + 1 之前），不需要发送通知。

驱动**必须**处理来自设备的虚假通知。

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：已用缓冲区通知抑制

如果未协商 VIRTIO_F_EVENT_IDX 特性位：

- 设备**必须**忽略 `used_event` 的值。

- 在设备将描述符索引写入已用环之后：

  - 如果 `flags` 为 1，设备**不应当**发送通知。

  - 如果 `flags` 为 0，设备**必须**发送通知。

否则，如果已协商 VIRTIO_F_EVENT_IDX 特性位：

- 设备**必须**忽略 `flags` 的最低位。

- 在设备将描述符索引写入已用环之后：

  - 如果已用环中的 `idx` 字段（决定该描述符索引的放置位置）等于 `used_event`，设备**必须**发送通知。

  - 否则设备**不应当**发送通知。

::::{note}
例如，若 `used_event` 为 0，使用 VIRTIO_F_EVENT_IDX 的设备会在使用第一个缓冲区后向驱动发送已用缓冲区通知（并在第 65536 个缓冲区之后再次发送，依此类推）。
::::

(sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring)=
## virtqueue 已用环

已用环的布局结构如下：

```c
struct virtq_used {
#define VIRTQ_USED_F_NO_NOTIFY  1
        le16 flags;
        le16 idx;
        struct virtq_used_elem ring[ /* Queue Size */];
        le16 avail_event; /* Only if VIRTIO_F_EVENT_IDX */
};

/* le32 is used here for ids for padding reasons. */
struct virtq_used_elem {
        /* Index of start of used descriptor chain. */
        le32 id;
        /*
         * The number of bytes written into the device writable portion of
         * the buffer described by the descriptor chain.
         */
        le32 len;
};
```

设备处理完缓冲区后，通过已用环将其返还：已用环只由设备写入、由驱动读取。

环中的每个表项是一个二元组：`id` 指示描述该缓冲区的描述符链的头表项（对应客户机先前放入可用环的表项），`len` 是写入该缓冲区的总字节数。

::::{note}
对于使用不可信缓冲区的驱动，`len` 尤其有用：如果驱动不知道设备究竟写入了多少数据，就必须事先将缓冲区清零，以确保不发生数据泄漏。

例如，网络驱动可能把接收到的缓冲区直接交给非特权的用户态应用程序。如果网络设备没有覆盖该缓冲区中原有的字节，就可能把其他进程已释放内存的内容泄漏给该应用程序。
::::

`idx` 字段指示设备下一个要放入环中的描述符表项的位置（对队列大小取模），从 0 开始递增。

::::{note}
传统的 {ref}`[Virtio PCI Draft] <intro:virtio-pci-draft>` 将这些结构称为 vring_used 和 vring_used_elem，将常量称为 VRING_USED_F_NO_NOTIFY，但布局和取值完全相同。
::::

(sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring-legacy-interface-the-virtqueue-used-ring)=
### 传统接口：virtqueue 已用环

历史上，许多驱动忽略 `len` 的值，结果许多设备对 `len` 的设置不正确。因此，使用传统接口时，只要可能，通常最好忽略已用环表项中的 `len` 值。具体的已知问题按设备类型分别列出。

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：virtqueue 已用环

设备**必须**在更新已用 `idx` 之前设置 `len`。

设备**必须**在更新已用 `idx` 之前，从第一个设备可写的缓冲区开始，向描述符写入至少 `len` 字节。

设备**可以**向描述符写入超过 `len` 字节的数据。

::::{note}
在某些潜在的错误情形下，设备可能不知道缓冲区的哪些部分已被写入。这就是允许 `len` 偏小的原因：这总比让驱动误以为未初始化的内存已被覆盖（而实际并未覆盖）要好。
::::

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-used-ring)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：virtqueue 已用环

驱动**不得**对设备可写缓冲区中前 `len` 字节之外的数据做出假设，并且**应当**忽略这些数据。

(sec:basic-facilities-of-a-virtio-device-virtqueues-in-order-use-of-descriptors)=
## 描述符的按序使用

某些设备总是按照描述符置为可用的顺序使用它们。这些设备可以提供 VIRTIO_F_IN_ORDER 特性。如果协商成功，设备就可以利用这一点，仅写出一个已用环表项来向驱动通知一批缓冲区的使用情况，该表项的 `id` 对应描述该批中最后一个缓冲区的描述符链的头表项。

然后设备在环中向前跳过该批大小对应的位置，并相应地将已用 `idx` 增加该批的大小。

驱动需要查找已用 `id` 并计算批大小，才能推进到设备将写入下一个已用环表项的位置。

这样，已用环表项的偏移将与该批中第一个可用环表项的偏移一致，下一批的已用环表项的偏移与下一批中第一个可用环表项的偏移一致，依此类推。

被跳过的缓冲区（没有为其写入已用环表项）视为已被设备完全使用（读取或写入）。

(sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-notification-suppression)=
## 可用缓冲区通知抑制

设备可以抑制可用缓冲区通知，方式与驱动抑制已用缓冲区通知类似，详见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression>` 节。设备操作已用环中的 `flags` 或 `avail_event` 的方式，与驱动操作可用环中的 `flags` 或 `used_event` 的方式相同。

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-available-buffer-notification-suppression)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：可用缓冲区通知抑制

驱动分配已用环时，**必须**将其中的 `flags` 初始化为 0。

如果未协商 VIRTIO_F_EVENT_IDX 特性位：

- 驱动**必须**忽略 `avail_event` 的值。

- 在驱动将描述符索引写入可用环之后：

  - 如果 `flags` 为 1，驱动**不应当**发送通知。

  - 如果 `flags` 为 0，驱动**必须**发送通知。

否则，如果已协商 VIRTIO_F_EVENT_IDX 特性位：

- 驱动**必须**忽略 `flags` 的最低位。

- 在驱动将描述符索引写入可用环之后：

  - 如果可用环中的 `idx` 字段（决定该描述符索引的放置位置）等于 `avail_event`，驱动**必须**发送通知。

  - 否则驱动**不应当**发送通知。

(devicenormative:basic-facilities-of-a-virtio-device-virtqueues-available-buffer-notification-suppression)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：可用缓冲区通知抑制

如果未协商 VIRTIO_F_EVENT_IDX 特性位：

- 设备**必须**将 `flags` 设为 0 或 1。

- 设备**可以**将 `flags` 设为 1，以告知驱动不需要通知。

否则，如果已协商 VIRTIO_F_EVENT_IDX 特性位：

- 设备**必须**将 `flags` 设为 0。

- 设备**可以**使用 `avail_event` 告知驱动：在驱动将索引为 `avail_event` 所指定值的表项写入可用环之前（等价地，在可用环中的 `idx` 达到 `avail_event` + 1 之前），不需要发送通知。

设备**必须**处理来自驱动的虚假通知。

(sec:basic-facilities-of-a-virtio-device-virtqueues-helpers-for-operating-virtqueues)=
## 操作 virtqueue 的辅助代码

Linux 内核源代码在 include/uapi/linux/virtio_ring.h 中包含上述定义以及更易于使用的辅助例程。IBM 和 Red Hat 已明确将其以（三条款）BSD 许可证授权，以便所有其他项目自由使用，其内容（略有改动）转载于 {ref}`sec:virtio-queue-h`。

(sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-operation)=
## virtqueue 操作

virtqueue 操作分为两部分：向设备提供新的可用缓冲区，以及处理来自设备的已用缓冲区。

::::{note}
举例来说，最简单的 virtio 网络设备有两个 virtqueue：发送 virtqueue 和接收 virtqueue。驱动将发出的（设备可读）数据包加入发送 virtqueue，待设备使用后释放。类似地，驱动将收到的（设备可写）缓冲区加入接收 virtqueue，待设备使用后进行处理。
::::

下面更详细地给出使用分离式 virtqueue 格式时这两部分各自的要求。

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device)=
## 向设备提供缓冲区

驱动按如下方式向设备的某个 virtqueue 提供缓冲区：

1. (itm:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-place-buffers)=
   驱动将缓冲区放入描述符表中的空闲描述符中，必要时进行链接（见 {numref}`{number} {name} <sec:basic-facilities-of-a-virtio-device-virtqueues-the-virtqueue-descriptor-table>`）。

2. (itm:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-place-index)=
   驱动将描述符链头部的索引放入可用环的下一个环表项中。

3. 如果可以批量处理，步骤 {ref}`1 <itm:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-place-buffers>` 和 {ref}`2 <itm:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-place-index>` **可以**重复执行。

4. 驱动执行适当的内存屏障，以确保设备在下一步之前看到更新后的描述符表和可用环。

5. 可用的 `idx` 按加入可用环的描述符链头部数量递增。

6. 驱动执行适当的内存屏障，以确保在检查通知抑制之前更新 `idx` 字段。

7. 如果可用缓冲区通知未被抑制，驱动向设备发送可用缓冲区通知。

注意，上述代码没有防范可用环缓冲区回绕的情况：由于环缓冲区与描述符表大小相同，这种情况不可能发生，因此步骤 (1) 会防止这种情形。

此外，最大队列大小为 32768（能用 16 位表示的最大 2 的幂），因此 16 位的 `idx` 值总能区分缓冲区满与空。

下面更详细地给出各个阶段的要求。

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-placing-buffers-into-the-descriptor-table)=
### 将缓冲区放入描述符表

一个缓冲区由零个或多个设备可读的物理连续元素，后跟零个或多个物理连续的设备可写元素组成（每个缓冲区至少有一个元素）。以下算法将其映射到描述符表中，形成一条描述符链：

对每个缓冲区元素 b：

1. 获取下一个空闲的描述符表表项 d

2. 将 `d.addr` 设为 b 起始处的物理地址

3. 将 `d.len` 设为 b 的长度。

4. 如果 b 是设备可写的，将 `d.flags` 设为 VIRTQ_DESC_F_WRITE，否则设为 0。

5. 如果其后还有缓冲区元素：

   1. 将 `d.next` 设为下一个空闲描述符元素的索引。

   2. 在 `d.flags` 中设置 VIRTQ_DESC_F_NEXT 位。

实践中，通常用 `d.next` 把空闲描述符链接起来，并单独维护一个计数，以便在开始映射之前检查是否有足够的空闲描述符。

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-updating-the-available-ring)=
### 更新可用环

描述符链头部就是上述算法中的第一个 d，即引用缓冲区第一部分的描述符表表项的索引。简单的驱动实现**可以**这样做（假定已进行适当的小端序双向转换）：

```c
avail->ring[avail->idx % qsz] = head;
```

不过，一般来说，驱动**可以**在更新 `idx` 之前添加多条描述符链（更新后它们才对设备可见），因此通常会维护一个计数器，记录已添加的数量：

```c
avail->ring[(avail->idx + added++) % qsz] = head;
```

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-updating-idx)=
### 更新 `idx`

`idx` 始终递增，并在 65536 处自然回绕：

```c
avail->idx += added;
```

一旦驱动更新了可用的 `idx`，描述符及其内容即告暴露。设备**可以**立即访问驱动创建的描述符链及其引用的内存。

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-updating-idx)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：更新 idx

驱动**必须**在更新 `idx` 之前执行适当的内存屏障，以确保设备看到最新的数据副本。

(sec:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-notifying-the-device)=
### 通知设备

通知设备的实际方法是总线特定的，但通常开销较大。因此，如果设备不需要这些通知，它**可以**抑制此类通知，详见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-virtqueue-notification-suppression>` 节。

驱动必须注意：先暴露新的 `idx` 值，再检查通知是否被抑制。

(drivernormative:basic-facilities-of-a-virtio-device-virtqueues-supplying-buffers-to-the-device-notifying-the-device)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：通知设备

驱动**必须**在读取 `flags` 或 `avail_event` 之前执行适当的内存屏障，以避免错过通知。

(sec:basic-facilities-of-a-virtio-device-virtqueues-receiving-used-buffers-from-the-device)=
## 从设备接收已用缓冲区

一旦设备使用了描述符所引用的缓冲区（对其读取或写入，或两者兼有，取决于 virtqueue 和设备的性质），就向驱动发送已用缓冲区通知，详见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-used-buffer-notification-suppression>` 节。

::::{note}
为获得最佳性能，驱动**可以**在处理已用环期间禁用已用缓冲区通知，但要小心在清空环与重新启用通知之间错过通知的问题。通常的处理方法是在重新启用通知后再次检查是否有更多已用缓冲区：

```c
virtq_disable_used_buffer_notifications(vq);

for (;;) {
        if (vq->last_seen_used != le16_to_cpu(virtq->used.idx)) {
                virtq_enable_used_buffer_notifications(vq);
                mb();

                if (vq->last_seen_used != le16_to_cpu(virtq->used.idx))
                        break;

                virtq_disable_used_buffer_notifications(vq);
        }

        struct virtq_used_elem *e = virtq.used->ring[vq->last_seen_used%vsz];
        process_buffer(e);
        vq->last_seen_used++;
}
```
::::

[^fn1]: 例如，如果 Queue Size 为 4，那么任意时刻最多只能有 4 个缓冲区排队。
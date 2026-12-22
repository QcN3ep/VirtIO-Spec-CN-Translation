(sec:device-types-memory-balloon-device)=
# 传统内存气球设备

这是传统内存气球设备（Traditional Memory Balloon Device）。设备号 13 预留给一种语义不同的新内存气球接口，该接口预计会出现在本标准的后续版本中。

传统 virtio 内存气球设备是一种用于管理客户机内存的简单设备：设备请求一定数量的内存，驱动提供这些内存（如果设备持有的内存多于它所请求的数量，驱动则收回内存）。这使客户机能够适应底层物理内存配额的变化。如果协商了相应特性，该设备还可用于向主机传递客户机内存统计信息。

(sec:device-types-memory-balloon-device-device-id)=
## 设备 ID

5

(sec:device-types-memory-balloon-device-virtqueues)=
## virtqueue

- 0：inflateq
- 1：deflateq
- 2：statsq
- 3：free_page_vq
- 4：reporting_vq

只有设置了 VIRTIO_BALLOON_F_STATS_VQ，statsq 才存在。

只有设置了 VIRTIO_BALLOON_F_FREE_PAGE_HINT，free_page_vq 才存在。

只有设置了 VIRTIO_BALLOON_F_PAGE_REPORTING，reporting_vq 才存在。

(sec:device-types-memory-balloon-device-feature-bits)=
## 特性位

VIRTIO_BALLOON_F_MUST_TELL_HOST (0)
: 使用气球中的页之前，必须先告知主机。

VIRTIO_BALLOON_F_STATS_VQ (1)
: 存在一个用于上报客户机内存统计信息的 virtqueue。

VIRTIO_BALLOON_F_DEFLATE_ON_OOM (2)
: 客户机内存不足时对气球放气。

VIRTIO_BALLOON_F_FREE_PAGE_HINT(3)
: 设备支持空闲页提示。存在一个用于提示当前哪些内存空闲的 virtqueue。配置字段 `free_page_hint_cmd_id` 有效。

VIRTIO_BALLOON_F_PAGE_POISON(4)
: 向设备给出的提示：驱动在对页放气之后会立即向其中写入 `poison_val`。配置字段 `poison_val` 有效。

VIRTIO_BALLOON_F_PAGE_REPORTING(5)
: 设备支持空闲页上报。存在一个用于上报客户机空闲内存的 virtqueue。

(drivernormative:device-types-memory-balloon-device-feature-bits)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：特性位

如果设备提供了 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性，驱动**应当**接受该特性。

如果驱动不会在放气后立即向页中写入 `poison_val`（例如为了初始化这些页，或用毒化值填充这些页），则**应当**清除 VIRTIO_BALLOON_F_PAGE_POISON 标志。

如果驱动期望这些页保留某个已初始化的值，那么除非同时协商了 VIRTIO_BALLOON_F_PAGE_POISON，否则**不得**接受 VIRTIO_BALLOON_F_PAGE_REPORTING。

(devicenormative:device-types-memory-balloon-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：特性位

如果设备提供了 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性位，而驱动没有接受该特性位，那么在驱动写入 FEATURES_OK `device status` 位时，设备**可以**通过不设置该位来表示失败。

(sec:device-types-memory-balloon-device-feature-bits-legacy-interface-feature-bits)=
#### 传统接口：特性位

由于传统接口无法妥善地报告特性协商失败，因此使用传统接口时，过渡设备**必须**支持不协商 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性的客户机；并且在未协商 VIRTIO_BALLOON_F_MUST_TELL_HOST 时，**应当**允许客户机在通知主机之前就使用内存。

(sec:device-types-memory-balloon-device-device-configuration-layout)=
## 设备配置布局

  `num_pages` 和 `actual` 始终可用。

  如果协商了 VIRTIO_BALLOON_F_FREE_PAGE_HINT，则 `free_page_hint_cmd_id` 可用。该字段对驱动只读。

  如果协商了 VIRTIO_BALLOON_F_PAGE_POISON，则 `poison_val` 可用。

```c
struct virtio_balloon_config {
        le32 num_pages;
        le32 actual;
        le32 free_page_hint_cmd_id;
        le32 poison_val;
};
```

(sec:device-types-memory-balloon-device-device-configuration-layout-legacy-interface-device-configuration-layout)=
### 传统接口：设备配置布局

使用传统接口时，过渡设备和驱动**必须**按小端格式排列 struct virtio_balloon_config 中的字段。

::::{note}
这与传统设备字段采用客户机字节序的通常惯例不同。
::::

(sec:device-types-memory-balloon-device-device-initialization)=
## 设备初始化

设备初始化过程概述如下：

1. 识别 inflate 和 deflate 两个 virtqueue。

2. 如果协商了 VIRTIO_BALLOON_F_STATS_VQ 特性位：

   1. 识别 stats virtqueue。

   2. 向 stats virtqueue 中添加一个空缓冲区。

3. 如果协商了 VIRTIO_BALLOON_F_FREE_PAGE_HINT 特性位，识别 free_page_vq。

4. 如果协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性位，更新 `poison_val` 配置字段。

5. 如果协商了 VIRTIO_BALLOON_F_PAGE_REPORTING 特性位，识别 reporting_vq。

6. 设置 DRIVER_OK：设备操作开始。

7. 如果协商了 VIRTIO_BALLOON_F_STATS_VQ 特性位，则就 stats virtqueue 中的缓冲区通知设备。

8. 如果协商了 VIRTIO_BALLOON_F_PAGE_REPORTING 特性位，则开始向设备上报空闲页。

(sec:device-types-memory-balloon-device-device-operation)=
## 设备操作

设备的运作由以下两种情况之一驱动：收到配置变更通知，或客户机内存需求发生变化（例如执行内存规整或应对内存不足）。

1. 检查 `num_pages` 配置字段。如果它大于实际页数 `actual`，说明气球需要从客户机获得更多内存；如果它小于 `actual`，说明气球并不需要全部这些内存。

2. 向气球提供内存（即“充气”）：

   1. 驱动构造一个由未使用内存页地址组成的数组。将这些地址除以 4096[^fn1]，再把描述所得 32 位数组的描述符加入 inflateq。

3. 从气球中移除内存（即“放气”）：

   1. 驱动按上述方式构造一个由此前交给气球的内存页地址组成的数组，再将该描述符加入 deflateq。

   2. 如果协商了 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性，客户机在使用这些页之前先将其告知设备。

   3. 否则，客户机可以在设备确认收回之前，就重新使用此前交给气球的页[^fn2]。

4. 无论哪种情况，设备都通过使用该描述符来确认充气和放气请求。

5. 设备确认充气或放气之后，驱动更新 `actual`，以反映气球中新的页数。

(drivernormative:device-types-memory-balloon-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

当 `num_pages` 大于气球中的实际页数时，驱动**应当**向气球提供页。

当 `num_pages` 小于气球中的实际页数时，驱动**可以**使用气球中的页。

当 `num_pages` 大于或等于气球中的实际页数时，驱动**可以**向气球提供页。

如果未协商 VIRTIO_BALLOON_F_DEFLATE_ON_OOM，则当 `num_pages` 小于或等于气球中的实际页数时，驱动**不得**使用气球中的页。

如果协商了 VIRTIO_BALLOON_F_DEFLATE_ON_OOM，则当 `num_pages` 小于或等于气球中的实际页数时，若出于系统稳定性的需要（例如客户机中运行的应用需要内存），驱动**可以**使用气球中的页。

驱动**必须**通过 deflateq 告知设备它想从气球中取用哪些页。

如果协商了 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性，在设备确认放气请求之前，驱动**不得**使用气球中的页。

反之，如果未协商 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性，驱动**可以**在设备确认放气请求之前，就开始重新使用此前交给气球的页。

无论哪种情况，在把页加入气球之后、设备确认充气请求之前，驱动**不得**使用气球中的页。

在设备确认充气请求之前，驱动**不得**请求对气球中的这些页放气。

改变气球中的页数之后，驱动**必须**更新 `actual`。

驱动**可以**在多次充气和放气操作之后只更新一次 `actual`。

(devicenormative:device-types-memory-balloon-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

设备在充气请求中检测到气球中某页的物理页号之后、通过使用 inflateq 描述符确认该充气请求之前，**可以**修改该页的内容。

如果协商了 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性，则从在充气请求中检测到气球中某页的物理页号开始，到在放气请求中检测到该页号并确认该放气请求为止，设备在此期间**可以**修改该页的内容。

(sec:device-types-memory-balloon-device-device-operation-legacy-interface-device-operation)=
#### 传统接口：设备操作

使用传统接口时，驱动**应当**忽略已用长度值。

::::{note}
过去，有些设备会把描述符总长度写在那里，尽管实际上并没有写入任何数据。
::::

使用传统接口时，驱动每次更新配置空间中的 `actual` 值时，都**必须**通过一次原子操作写出全部 4 个字节。

使用传统接口时，在驱动写入配置空间的 `actual` 值的最后一个字节（即最高有效字节）写入之前，设备**不应当**使用该值。

::::{note}
过去，即使在使用 PCI 总线上的 Virtio 时设备专属配置空间并不保证原子性，设备仍会使用 `actual` 值。除调试之外，最好避免使用驱动更新过程中的中间值。

过去，使用 PCI 总线上的 Virtio 的驱动会按从最低有效字节到最高有效字节的顺序，通过多次单字节写入来写 `actual` 值。
::::

(sec:device-types-memory-balloon-device-device-operation-memory-statistics)=
### 内存统计

stats virtqueue 与众不同，因为其通信由设备（而非驱动）驱动。驱动在初始化时加入一个空缓冲区并通知设备，该通道随即开始工作。内存统计请求的过程如下：

1. 设备使用该缓冲区，并发送已用缓冲区通知。

2. 驱动弹出该已用缓冲区并将其丢弃。

3. 驱动收集内存统计信息，并将其写入一个新缓冲区。

4. 驱动把该缓冲区加入 virtqueue 并通知设备。

5. 设备弹出该缓冲区（并保留它，以便发起下一次请求），然后消费其中的统计信息。

  缓冲区中的统计信息是一个由 10 字节表项组成的数组。每个统计项由一个 16 位标签和一个 64 位值组成。所有统计项都是可选的，由驱动选择提供哪些。为保证向后兼容，设备会忽略不支持的统计项。

```c
struct virtio_balloon_stat {
#define VIRTIO_BALLOON_S_SWAP_IN  0
#define VIRTIO_BALLOON_S_SWAP_OUT 1
#define VIRTIO_BALLOON_S_MAJFLT   2
#define VIRTIO_BALLOON_S_MINFLT   3
#define VIRTIO_BALLOON_S_MEMFREE  4
#define VIRTIO_BALLOON_S_MEMTOT   5
#define VIRTIO_BALLOON_S_AVAIL    6
#define VIRTIO_BALLOON_S_CACHES   7
#define VIRTIO_BALLOON_S_HTLB_PGALLOC 8
#define VIRTIO_BALLOON_S_HTLB_PGFAIL  9
        le16 tag;
        le64 val;
} __attribute__((packed));
```

(drivernormative:device-types-memory-balloon-device-device-operation-memory-statistics)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：内存统计

本节中的规范性要求当且仅当协商了 VIRTIO_BALLOON_F_STATS_VQ 特性时适用。

驱动在任何时候都**必须**在 statsq 中至多向设备提供一个可用缓冲区。

初始化设备之后，驱动**必须**在 statsq 中提供一个输出缓冲区。

一旦检测到设备已使用 statsq 中的缓冲区，驱动**必须**在 statsq 中提供一个输出缓冲区。

在 statsq 中提供输出缓冲区之前，驱动**必须**先初始化该缓冲区，为自己支持的每一项统计各写入一个 struct virtio_balloon_stat 表项。

对于提交给 statsq 的所有缓冲区，驱动**必须**使用大小为 6 字节整数倍的输出缓冲区。[^tn-stat-size]

在提交给 statsq 的输出缓冲区中，驱动**可以**按任意顺序提供 struct virtio_balloon_stat 表项，而不必考虑 `tag` 的取值。

在提交给 statsq 的输出缓冲区中，驱动**可以**只提供全部统计项的一个子集。

在提交给 statsq 的所有缓冲区中，驱动**必须**提供相同的统计项子集。

(devicenormative:device-types-memory-balloon-device-device-operation-memory-statistics)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：内存统计

本节中的规范性要求当且仅当协商了 VIRTIO_BALLOON_F_STATS_VQ 特性时适用。

在提交给 statsq 的输出缓冲区中，设备**必须**忽略 `tag` 值无法识别的表项。

在提交给 statsq 的输出缓冲区中，设备**必须**接受按任意顺序排列的 struct virtio_balloon_stat 表项，而不考虑 `tag` 的取值。

(sec:device-types-memory-balloon-device-device-operation-memory-statistics-legacy-interface-memory-statistics)=
#### 传统接口：内存统计

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_balloon_stat 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

使用传统接口时，设备**应当**忽略驱动在设备初始化之后向 statsq 提供的第一个缓冲区中的所有值。

::::{note}
过去，驱动在第一个缓冲区中提供的是未初始化的缓冲区。
::::

(sec:device-types-memory-balloon-device-device-operation-memory-statistics-tags)=
### 内存统计标签

VIRTIO_BALLOON_S_SWAP_IN (0)
: 已换入的内存量（字节）。

VIRTIO_BALLOON_S_SWAP_OUT (1)
: 已换出到磁盘的内存量（字节）。

VIRTIO_BALLOON_S_MAJFLT (2)
: 已发生的主缺页次数。

VIRTIO_BALLOON_S_MINFLT (3)
: 已发生的次缺页次数。

VIRTIO_BALLOON_S_MEMFREE (4)
: 未用于任何用途的内存量（字节）。

VIRTIO_BALLOON_S_MEMTOT (5)
: 可用内存总量（字节）。

VIRTIO_BALLOON_S_AVAIL (6)
: 在不迫使系统进行交换的前提下，可用于启动新应用的内存量估计值（字节）。

VIRTIO_BALLOON_S_CACHES (7)
: 无需额外 I/O 即可快速回收的内存量（字节）。这些页通常用于缓存磁盘上的文件。

VIRTIO_BALLOON_S_HTLB_PGALLOC (8)
: 客户机中大页（hugetlb）分配成功的次数。

VIRTIO_BALLOON_S_HTLB_PGFAIL (9)
: 客户机中大页（hugetlb）分配失败的次数。

(sec:device-types-memory-balloon-device-device-operation-free-page-hinting)=
### 空闲页提示

空闲页提示设计用于迁移过程，用来确定客户机中哪些页当前未被使用，以便在迁移客户机时跳过这些页。设备通过将 `free_page_hint_cmd_id` 设置为某个可用作命令 ID 的非保留值，表明自己已准备好开始执行提示。以下值为保留值：

VIRTIO_BALLOON_CMD_ID_STOP (0)
: 设备此前提供的任何命令 ID 均已失效。驱动应停止提示空闲页，直到设备提供新的命令 ID，但不应释放任何已提示的页供客户机使用。

VIRTIO_BALLOON_CMD_ID_DONE (1)
: 设备此前提供的任何命令 ID 均已失效。驱动应停止提示空闲页，并应释放所有已提示的页供客户机使用。

驱动提供提示，即表示给定页中包含的数据已不再需要，可以丢弃。如果驱动之后向该页写入，则该提示被覆盖，数据将被保留。对于自被提示以来从未被写入过的过期页，其内容可能丢失；如果读取此类页，读到的将是未初始化的内存。

空闲页提示请求的过程如下：

1. 驱动检查 `free_page_hint_cmd_id` 配置字段。如果其中包含非保留值，空闲页提示即开始。

2. 提供空闲页提示：

   1. 驱动构造一个输出缓冲区，其中包含 `free_page_hint_cmd_id` 配置字段中的新值，并将其加入 free_page_vq。

   2. 驱动映射一系列页，并将它们作为单独的分散-聚集输入缓冲区表项加入 free_page_vq。

   3. 当驱动无法再获取更多页加入 free_page_vq 时，构造一个包含命令 ID VIRTIO_BALLOON_CMD_ID_STOP 的输出缓冲区。

3. 一轮提示在以下两种情况之一时结束：驱动无法再按上述方式提供更多用于提示的页；或者设备将 `free_page_hint_cmd_id` 配置字段更新为 VIRTIO_BALLOON_CMD_ID_STOP 或 VIRTIO_BALLOON_CMD_ID_DONE。

4. 设备可以在 VIRTIO_BALLOON_CMD_ID_STOP 之后为 `free_page_hint_cmd_id` 配置字段设置一个新的非保留值，在这种情况下将恢复提供空闲页提示。

5. 否则，如果设备提供了 VIRTIO_BALLOON_CMD_ID_DONE，则提示完成，驱动可以释放此前提示过的所有页供客户机使用。

(drivernormative:device-types-memory-balloon-device-device-operation-free-page-hinting)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：空闲页提示

本节中的规范性要求在协商了 VIRTIO_BALLOON_F_FREE_PAGE_HINT 特性时适用。

对于提交给 free_page_vq 的所有输出缓冲区，驱动**必须**使用 4 字节的输出缓冲区大小。

驱动**必须**通过提供一个包含当前命令 ID 的输出缓冲区来开始对给定的一组页进行提示。

驱动**不得**提供多于一个包含当前命令 ID 的输出缓冲区。

当 `free_page_hint_cmd_id` 指定的值为 2 或更大时，驱动**应当**把页作为输入缓冲区提供给 free_page_vq。

当 `free_page_hint_cmd_id` 指定的值为 VIRTIO_BALLOON_CMD_ID_STOP 或 VIRTIO_BALLOON_CMD_ID_DONE 时，驱动**应当**停止提供用于提示的页。

如果驱动无法提供页，则**必须**通过加入一个包含命令 ID VIRTIO_BALLOON_CMD_ID_STOP 的输出缓冲区来完成提示。

驱动**可以**释放已提示的页供客户机使用，包括在设备尚未使用包含该提示请求的描述符时。

驱动**必须**把所有已提示页的内容视为未初始化内存。

对于在 `free_page_hint_cmd_id` 指定值 VIRTIO_BALLOON_CMD_ID_DONE 之前释放的任何先前已提示的页，驱动**必须**初始化其内容。

一旦 `free_page_hint_cmd_id` 指定值 VIRTIO_BALLOON_CMD_ID_DONE，驱动**应当**释放此前提示过的所有页。

(devicenormative:device-types-memory-balloon-device-device-operation-free-page-hinting)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：空闲页提示

本节中的规范性要求在协商了 VIRTIO_BALLOON_F_FREE_PAGE_HINT 特性时适用。

每当设备将无法利用驱动提供的提示时，**应当**将 `free_page_hint_cmd_id` 设置为 VIRTIO_BALLOON_CMD_ID_STOP。

在收到驱动发来的包含 VIRTIO_BALLOON_CMD_ID_STOP 的输出缓冲区之前，设备**不得**复用某个命令 ID。

对于所附命令 ID 与 `free_page_hint_cmd_id` 当前值不匹配的页，设备**必须**忽略。

如果自设备发出与某个提示关联的 `free_page_hint_cmd_id` 以来，客户机未修改过该先前已提示页的内容，设备**可以**修改该页的内容。

`free_page_hint_cmd_id` 被设置为 VIRTIO_BALLOON_CMD_ID_DONE 之后，设备**不得**修改先前已提示页的内容。

当设备不再需要先前提示的页时，**必须**在 `free_page_hint_cmd_id` 中报告值 VIRTIO_BALLOON_CMD_ID_DONE。

(sec:device-types-memory-balloon-device-device-operation-free-page-hinting-legacy-interface-free-page-hinting)=
#### 传统接口：空闲页提示

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列输出缓冲区中的命令 ID 字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-memory-balloon-device-device-operation-page-poison)=
### 页毒化

页毒化提供了一种方式，用于通知主机：客户机正在用 `poison_val` 初始化空闲页。启用该特性后，驱动在放气之后会立即向页中写入，而通过空闲页上报所报告的页将保留 `poison_val` 所指示的值。

如果客户机不初始化被释放的页，驱动应拒绝 VIRTIO_BALLOON_F_PAGE_POISON 特性。

如果协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性，驱动会将初始化值放入 `poison_val` 配置字段。

(drivernormative:device-types-memory-balloon-device-device-operation-page-poison)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：页毒化

本节中的规范性要求在协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性时适用。

驱动重新使用已放气的页时，**必须**用 `poison_val` 初始化这些页。

在设置 DRIVER_OK 位之前，驱动**必须**填充 `poison_val` 配置数据。

在 DRIVER_OK 位处于设置状态期间，驱动**不得**修改 `poison_val`。

(devicenormative:device-types-memory-balloon-device-device-operation-page-poison)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：页毒化

本节中的规范性要求在协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性时适用。

设备**可以**把 `poison_val` 的内容用作关于客户机行为的提示。

(sec:device-types-memory-balloon-device-device-operation-free-page-reporting)=
### 空闲页上报

空闲页上报提供了一种类似于气球充气的机制，但不提供放气队列。上报请求得到确认之后，驱动即可复用被上报的空闲页，而无需通知设备。

驱动将开始上报空闲页。具体何时上报以及上报哪些空闲页，由驱动决定。

1. 驱动确定自己有足够多的可用页，可以开始上报空闲页。

2. 驱动把空闲页收集到一个分散-聚集列表中，并将其加入 reporting_vq。

3. 设备通过使用 reporting_vq 描述符来确认该上报请求。

4. 设备确认该上报之后，驱动可以在需要时复用这些被上报的空闲页（例如，把它们放回客户机操作系统的空闲页链表）。

5. 随后，驱动可以继续收集并上报空闲页，直到确定已上报足够数量的页。

(drivernormative:device-types-memory-balloon-device-device-operation-free-page-reporting)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：空闲页上报

本节中的规范性要求在协商了 VIRTIO_BALLOON_F_PAGE_REPORTING 特性时适用。

如果未协商 VIRTIO_BALLOON_F_PAGE_POISON 特性，驱动**必须**把所有被上报的页视为未初始化内存。

如果协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性，驱动在上报空闲页之前，**必须**用 `poison_val` 初始化所有这些页。

在设备确认上报请求之前，驱动**不得**使用被上报的页。

驱动**可以**在设置 DRIVER_OK 之后的任何时间上报空闲页。

驱动**应当**尽量上报较大的页，而不是较小的页。

如非绝对必要，驱动**应当**避免读写被上报的页。

(devicenormative:device-types-memory-balloon-device-device-operation-free-page-reporting)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：空闲页上报

本节中的规范性要求在协商了 VIRTIO_BALLOON_F_PAGE_REPORTING 特性时适用。

如果未协商 VIRTIO_BALLOON_F_PAGE_POISON 特性，设备在通过使用 reporting_vq 描述符确认上报请求之前，**可以**修改该请求中提供的任何页的内容。

如果协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性，设备**不得**把被上报页的内容修改为 `poison_val` 以外的值。

[^fn1]: 这是历史沿袭的做法，与客户机页大小无关。

[^fn2]: 在这种情况下，放气通知只是出于礼貌。

[^tn-stat-size]: **译注**　原文此处写作“6 字节”。上文的 `struct virtio_balloon_stat` 采用紧凑布局，一个表项包含 16 位标签和 64 位数值，共 10 字节。

(sec:device-types-memory-balloon-device)=
# 传统内存气球设备

这是传统的内存气球设备。设备号 13 预留给一种新的内存气球接口，其语义有所不同，预计会出现在本标准的后续版本中。

传统 virtio 内存气球设备是一个管理客户机内存的简单设备：设备索要一定数量的内存，驱动如数交出（如果设备占用的比索要的多，就收回一部分）。这样一来，客户机就能适应底层物理内存配额的变动。如果协商了相应特性，设备还可以用来把客户机的内存统计信息传给主机。

(sec:device-types-memory-balloon-device-device-id)=
## 设备 ID

  5

(sec:device-types-memory-balloon-device-virtqueues)=
## virtqueue

0
: inflateq

1
: deflateq

2
: statsq

3
: free_page_vq

4
: reporting_vq

  只有设置了 VIRTIO_BALLOON_F_STATS_VQ，statsq 才存在。

  只有设置了 VIRTIO_BALLOON_F_FREE_PAGE_HINT，free_page_vq 才存在。

  只有设置了 VIRTIO_BALLOON_F_PAGE_REPORTING，reporting_vq 才存在。

(sec:device-types-memory-balloon-device-feature-bits)=
## 特性位

VIRTIO_BALLOON_F_MUST_TELL_HOST (0)
: 使用气球中的页之前，必须先知会主机。

VIRTIO_BALLOON_F_STATS_VQ (1)
: 有一个用于上报客户机内存统计信息的 virtqueue。

VIRTIO_BALLOON_F_DEFLATE_ON_OOM (2)
: 客户机内存不足时对气球放气。

VIRTIO_BALLOON_F_FREE_PAGE_HINT(3)
: 设备支持空闲页提示。有一个 virtqueue 用来提示当前哪些内存
      是空闲的。配置字段 `free_page_hint_cmd_id` 有效。

VIRTIO_BALLOON_F_PAGE_POISON(4)
: 用于告知设备：驱动在给页放气之后会立即向其中写入 `poison_val`。
      配置字段 `poison_val` 有效。

VIRTIO_BALLOON_F_PAGE_REPORTING(5)
: 设备支持空闲页上报。有一个 virtqueue 用来上报客户机的空闲内存。

(drivernormative:device-types-memory-balloon-device-feature-bits)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：特性位

如果设备提供 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性，驱动**应当**接受它。

如果驱动不打算在放气后立即向页中写入 `poison_val`（例如为了初始化它们，或填入毒化值），**应当**清掉 VIRTIO_BALLOON_F_PAGE_POISON 标志。

如果驱动期望这些页保留某个已初始化的值，那么除非同时协商 VIRTIO_BALLOON_F_PAGE_POISON，否则**不得**接受 VIRTIO_BALLOON_F_PAGE_REPORTING。

(devicenormative:device-types-memory-balloon-device-feature-bits)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：特性位

如果设备提供了 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性位，而驱动没有接受，那么驱动写入 FEATURES_OK `device status` 位时，设备**可以**不置起该位，以此表示失败。

(sec:device-types-memory-balloon-device-feature-bits-legacy-interface-feature-bits)=
#### 传统接口：特性位

传统接口没有优雅报告特性协商失败的手段，因此使用传统接口时，过渡设备**必须**支持不协商 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性的客户机；若未协商该特性，**应当**允许客户机在通知主机之前就使用内存。

(sec:device-types-memory-balloon-device-device-configuration-layout)=
## 设备配置布局

  `num_pages` 和 `actual` 始终可用。

  如果协商了 VIRTIO_BALLOON_F_FREE_PAGE_HINT，`free_page_hint_cmd_id`
    可用。该字段对驱动只读。

  如果协商了 VIRTIO_BALLOON_F_PAGE_POISON，`poison_val` 可用。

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
这与“传统设备字段用客户机字节序”的惯例不同。
::::

(sec:device-types-memory-balloon-device-device-initialization)=
## 设备初始化

设备初始化流程如下：

1. 识别 inflate 和 deflate 两个 virtqueue。

2. 如果协商了 VIRTIO_BALLOON_F_STATS_VQ 特性位：

   1. 识别 stats virtqueue。

   2. 向 stats virtqueue 中添加一个空缓冲区。

3. 如果协商了 VIRTIO_BALLOON_F_FREE_PAGE_HINT 特性位，
     识别 free_page_vq。

4. 如果协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性位，更新
     `poison_val` 配置字段。

5. 如果协商了 VIRTIO_BALLOON_F_PAGE_REPORTING 特性位，
     识别 reporting_vq。

6. 置起 DRIVER_OK：设备操作开始。

7. 如果协商了 VIRTIO_BALLOON_F_STATS_VQ 特性位，通知设备
     stats virtqueue 上有缓冲区。

8. 如果协商了 VIRTIO_BALLOON_F_PAGE_REPORTING 特性位，
     开始向设备上报空闲页。

(sec:device-types-memory-balloon-device-device-operation)=
## 设备操作

设备要么由配置变更通知驱动，要么由客户机内存需求的变化驱动，例如做内存规整，或应对内存不足。

1. 查看 `num_pages` 配置字段。若它大于实际的页数
     `actual`，说明气球想要更多客户机内存；若小于 `actual`，
    说明气球用不了这么多。

2. 向气球提供内存（即“充气”）：

   1. 驱动构造一个数组，存放未使用内存页的地址。这些地址除以
          4096[^fn1]，描述所得 32 位数组的描述符被加入 inflateq。

3. 从气球收回内存（即“放气”）：

   1. 驱动构造一个数组，存放此前已交给气球的内存页地址，
          做法同上。该描述符被加入 deflateq。

   2. 如果协商了 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性，客户机
          在使用这些页之前先告知设备。

   3. 否则，客户机可以在设备确认收回之前，就重新使用此前交给
          气球的页[^fn2]。

4. 无论哪种情况，设备都通过该描述符确认充气或放气请求。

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

对于想从气球中取用的页，驱动**必须**通过 deflateq 告知设备。

如果协商了 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性，在设备确认放气请求之前，驱动**不得**使用气球中的页。

反之，如果未协商 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性，驱动可以在设备确认放气请求之前，就开始重新使用此前交给气球的页。

无论哪种情况，把页加入气球之后、设备确认充气请求之前，驱动**不得**使用气球中的页。

在设备确认充气请求之前，驱动**不得**请求对这些页放气。

改变气球中的页数之后，驱动**必须**更新 `actual`。

在多次充气、放气操作之后，驱动**可以**只更新一次 `actual`。

(devicenormative:device-types-memory-balloon-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

设备在充气请求中识别出某个页的物理页号之后、通过 inflateq 描述符确认该请求之前，**可以**修改该页的内容。

如果协商了 VIRTIO_BALLOON_F_MUST_TELL_HOST 特性，设备在充气请求中识别出某页的物理页号之后，直到在放气请求中识别出该页号并确认放气请求这段期间，**可以**修改该页的内容。

(sec:device-types-memory-balloon-device-device-operation-legacy-interface-device-operation)=
#### 传统接口：设备操作

使用传统接口时，驱动**应当**忽略已用长度值。

::::{note}
过去有些设备会把描述符总长度写在那里，尽管实际上并没有写入数据。
::::

使用传统接口时，驱动每次更新配置空间中的 `actual` 值，都**必须**用一次原子操作把 4 个字节全部写出。

使用传统接口时，在该值的最后一个、也是最高位的字节写出之前，设备**不应当**使用驱动写入配置空间的 `actual` 值。

::::{note}
过去有些设备会使用 `actual` 值，哪怕通过 PCI 总线上的 Virtio 访问时，设备专属配置空间并不保证原子性。除调试之外，最好避免使用驱动更新过程中的中间值。

过去，通过 PCI 总线上的 Virtio 访问的驱动会按从最低字节到最高字节的顺序，用多次单字节写入来写 `actual` 值。
::::

(sec:device-types-memory-balloon-device-device-operation-memory-statistics)=
### 内存统计

stats virtqueue 比较特殊，因为通信是由设备（而不是驱动）驱动的。驱动初始化时加入一个空缓冲区并通知设备，这条通道就活跃起来。内存统计请求的流程如下：

1. 设备使用该缓冲区，并发出已用缓冲区通知。

2. 驱动弹出该已用缓冲区并丢弃。

3. 驱动收集内存统计信息，写入一个新缓冲区。

4. 驱动把缓冲区加入 virtqueue 并通知设备。

5. 设备弹出该缓冲区（保留它以便发起下一次请求），消费其中的统计信息。

  缓冲区中的统计信息是一个由 10 字节表项组成的数组。每个统计项
  包含一个 16 位标签和一个 64 位值。所有统计项都是可选的，由驱动
  决定提供哪些。为保证向后兼容，设备会忽略不支持的统计项。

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

本节中的规范性要求，当且仅当协商了 VIRTIO_BALLOON_F_STATS_VQ 特性时适用。

任何时刻，驱动在 statsq 中**必须**最多只向设备提供一个可用缓冲区。

初始化设备之后，驱动**必须**在 statsq 中提供一个输出缓冲区。

一旦发现设备用掉了 statsq 中的缓冲区，驱动**必须**在 statsq 中再提供一个输出缓冲区。

在 statsq 中提供输出缓冲区之前，驱动**必须**先初始化它，为它所支持的每一项统计各写入一个 struct virtio_balloon_stat 表项。

提交给 statsq 的所有缓冲区，驱动**必须**使用 6 字节整数倍的输出缓冲区大小。

提交给 statsq 的输出缓冲区中，struct virtio_balloon_stat 表项的排列顺序不限，驱动**可以**不考虑 `tag` 取值。

提交给 statsq 的输出缓冲区中，驱动**可以**只提供全部统计项的一个子集。

提交给 statsq 的所有缓冲区中，驱动**必须**提供相同的统计项子集。

(devicenormative:device-types-memory-balloon-device-device-operation-memory-statistics)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：内存统计

本节中的规范性要求，当且仅当协商了 VIRTIO_BALLOON_F_STATS_VQ 特性时适用。

在提交给 statsq 的输出缓冲区中，对于 `tag` 取值不认识的表项，设备**必须**忽略。

在提交给 statsq 的输出缓冲区中，无论 `tag` 顺序如何，设备**必须**接受 struct virtio_balloon_stat 表项。

(sec:device-types-memory-balloon-device-device-operation-memory-statistics-legacy-interface-memory-statistics)=
#### 传统接口：内存统计

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_balloon_stat 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

使用传统接口时，设备**应当**忽略设备初始化之后驱动在 statsq 中提供的第一个缓冲区里的所有值。

::::{note}
过去驱动会在这个首缓冲区中提供一块未初始化的缓冲区。
::::

(sec:device-types-memory-balloon-device-device-operation-memory-statistics-tags)=
### 内存统计标签

VIRTIO_BALLOON_S_SWAP_IN (0)
: 换入的内存总量（字节）。

VIRTIO_BALLOON_S_SWAP_OUT (1)
: 换出到磁盘的内存总量（字节）。

VIRTIO_BALLOON_S_MAJFLT (2)
: 已发生的主缺页次数。

VIRTIO_BALLOON_S_MINFLT (3)
: 已发生的次缺页次数。

VIRTIO_BALLOON_S_MEMFREE (4)
: 未被任何用途占用的内存量（字节）。

VIRTIO_BALLOON_S_MEMTOT (5)
: 可用内存总量（字节）。

VIRTIO_BALLOON_S_AVAIL (6)
: 在不迫使系统换页的前提下，可用于启动新应用的内存量估计值（字节）。

VIRTIO_BALLOON_S_CACHES (7)
: 无需额外 I/O 即可快速回收的内存量（字节）。这些页通常是用于缓存
    磁盘文件的。

VIRTIO_BALLOON_S_HTLB_PGALLOC (8)
: 客户机中大页（hugetlb）分配成功的次数。

VIRTIO_BALLOON_S_HTLB_PGFAIL (9)
: 客户机中大页（hugetlb）分配失败的次数。

(sec:device-types-memory-balloon-device-device-operation-free-page-hinting)=
### 空闲页提示

空闲页提示的设计用途是在迁移过程中判断客户机里哪些页当前未被使用，从而在迁移时跳过它们。设备把 `free_page_hint_cmd_id` 设为一个可用作命令 ID 的非保留值，就表示它准备好开始接收提示了。保留值有：

VIRTIO_BALLOON_CMD_ID_STOP (0)
: 设备此前给出的命令 ID 全部作废。驱动应停止提示空闲页，
    直到设备给出新的命令 ID，但不应把已提示的页释放给客户机使用。

VIRTIO_BALLOON_CMD_ID_DONE (1)
: 设备此前给出的命令 ID 全部作废。驱动应停止提示空闲页，
    并把所有已提示的页释放给客户机使用。

驱动给出提示，即表示该页中的数据已不再需要，可以丢弃。若驱动之后又写这个页，则覆盖了该提示，数据将被保留。自提示之后从未被写过的页，其内容可能已经丢失；若去读，得到的是未初始化的内存。

空闲页提示请求的流程如下：

1. 驱动查看 `free_page_hint_cmd_id` 配置字段。若其中是非保留值，
     就开始空闲页提示。

2. 提供空闲页提示：

   1. 驱动构造一个输出缓冲区，放入 `free_page_hint_cmd_id`
          配置字段中的新值，并把它加入 free_page_vq。

   2. 驱动映射若干页，作为独立的分散-聚集输入缓冲区表项加入
          free_page_vq。

   3. 驱动找不到更多可加入 free_page_vq 的页时，就构造一个
          包含命令 ID VIRTIO_BALLOON_CMD_ID_STOP 的输出缓冲区。

3. 一轮提示在下列情况下结束：驱动按上述方式无法再提供更多页；
     或者设备把 `free_page_hint_cmd_id` 配置字段更新为
     VIRTIO_BALLOON_CMD_ID_STOP 或 VIRTIO_BALLOON_CMD_ID_DONE。

4. 设备可以在 VIRTIO_BALLOON_CMD_ID_STOP 之后给
     `free_page_hint_cmd_id` 配置字段一个新的非保留值，这种情况下
     会重新开始接收空闲页提示。

5. 否则，如果设备给出 VIRTIO_BALLOON_CMD_ID_DONE，说明提示结束，
     驱动可以把此前提示过的所有页释放给客户机使用。

(drivernormative:device-types-memory-balloon-device-device-operation-free-page-hinting)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：空闲页提示

本节中的规范性要求，当协商了 VIRTIO_BALLOON_F_FREE_PAGE_HINT 特性时适用。

提交给 free_page_vq 的所有输出缓冲区，驱动**必须**使用 4 字节的输出缓冲区大小。

驱动**必须**以一个含当前命令 ID 的输出缓冲区开始提示，该 ID 对应给定的这组页。

驱动**不得**提供多于一个含当前命令 ID 的输出缓冲区。

当 `free_page_hint_cmd_id` 的值为 2 或更大时，驱动**应当**把页作为输入缓冲区提供给 free_page_vq。

当 `free_page_hint_cmd_id` 的值为 VIRTIO_BALLOON_CMD_ID_STOP 或 VIRTIO_BALLOON_CMD_ID_DONE 时，驱动**应当**停止提供用于提示的页。

如果驱动无法继续提供页，**必须**通过加入一个含命令 ID VIRTIO_BALLOON_CMD_ID_STOP 的输出缓冲区来结束本轮提示。

驱动**可以**把已提示的页释放给客户机使用，即使设备还没有用完那个承载提示请求的描述符。

驱动**必须**把所有已提示页的内容视为未初始化内存。

在 `free_page_hint_cmd_id` 变为 VIRTIO_BALLOON_CMD_ID_DONE 之前释放的已提示页，驱动**必须**先初始化其内容。

一旦 `free_page_hint_cmd_id` 变为 VIRTIO_BALLOON_CMD_ID_DONE，驱动**应当**释放此前提示过的所有页。

(devicenormative:device-types-memory-balloon-device-device-operation-free-page-hinting)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：空闲页提示

本节中的规范性要求，当协商了 VIRTIO_BALLOON_F_FREE_PAGE_HINT 特性时适用。

只要设备将来无法利用驱动给出的提示，**应当**把 `free_page_hint_cmd_id` 设为 VIRTIO_BALLOON_CMD_ID_STOP。

在收到驱动含 VIRTIO_BALLOON_CMD_ID_STOP 的输出缓冲区之前，设备**不得**复用某个命令 ID。

对于所用命令 ID 与 `free_page_hint_cmd_id` 当前值不一致的页，设备**必须**忽略。

如果自设备发出与该提示关联的 `free_page_hint_cmd_id` 以来，客户机没有修改过某个已提示页的内容，设备**可以**修改该页的内容。

`free_page_hint_cmd_id` 被置为 VIRTIO_BALLOON_CMD_ID_DONE 之后，设备**不得**再修改此前已提示页的内容。

当设备不再需要此前提示的页时，**必须**在 `free_page_hint_cmd_id` 中报告 VIRTIO_BALLOON_CMD_ID_DONE。

(sec:device-types-memory-balloon-device-device-operation-free-page-hinting-legacy-interface-free-page-hinting)=
#### 传统接口：空闲页提示

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列输出缓冲区中的命令 ID 字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-memory-balloon-device-device-operation-page-poison)=
### 页毒化

页毒化提供了一种途径，让客户机告知主机：它正在用 `poison_val` 初始化空闲页。启用该特性后，驱动在放气之后会立即写入页，而空闲页上报所报告的页会保留 `poison_val` 指定的值。

如果客户机并不初始化被释放的页，驱动应当拒绝 VIRTIO_BALLOON_F_PAGE_POISON 特性。

如果协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性，驱动会把初始化值写入 `poison_val` 配置字段。

(drivernormative:device-types-memory-balloon-device-device-operation-page-poison)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：页毒化

本节中的规范性要求，当协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性时适用。

驱动重新使用已放气的页时，**必须**用 `poison_val` 初始化它们。

在置起 DRIVER_OK 位之前，驱动**必须**填好 `poison_val` 配置数据。

DRIVER_OK 位置起期间，驱动**不得**修改 `poison_val`。

(devicenormative:device-types-memory-balloon-device-device-operation-page-poison)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：页毒化

本节中的规范性要求，当协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性时适用。

设备**可以**把 `poison_val` 的内容作为判断客户机行为的线索。

(sec:device-types-memory-balloon-device-device-operation-free-page-reporting)=
### 空闲页上报

空闲页上报提供了一套类似气球充气的机制，但没有放气队列。上报请求被确认之后，被上报的空闲页即可由驱动复用，无需再通知设备。

驱动会开始上报空闲页。具体何时上报、上报哪些空闲页，由驱动自行决定。

1. 驱动判断自己手头有足够多的页，可以开始上报空闲页。

2. 驱动把空闲页集中成一个分散-聚集列表，加入 reporting_vq。

3. 设备通过 reporting_vq 描述符确认该上报请求。

4. 设备确认之后，驱动在需要时就可以复用这些被上报的空闲页（例如
     把它们放回客户机操作系统的空闲页链表）。

5. 驱动随后可以继续收集并上报空闲页，直到认为已上报足够多的页。

(drivernormative:device-types-memory-balloon-device-device-operation-free-page-reporting)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：空闲页上报

本节中的规范性要求，当协商了 VIRTIO_BALLOON_F_PAGE_REPORTING 特性时适用。

如果未协商 VIRTIO_BALLOON_F_PAGE_POISON 特性，驱动**必须**把所有被上报的页视为未初始化内存。

如果协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性，驱动在上报空闲页之前，**必须**用 `poison_val` 初始化它们。

在设备确认上报请求之前，驱动**不得**使用被上报的页。

DRIVER_OK 置起之后，驱动随时**可以**上报空闲页。

驱动**应当**尽量上报大页，而不是小页。

若非确有必要，驱动**应当**避免读写被上报的页。

(devicenormative:device-types-memory-balloon-device-device-operation-free-page-reporting)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：空闲页上报

本节中的规范性要求，当协商了 VIRTIO_BALLOON_F_PAGE_REPORTING 特性时适用。

如果未协商 VIRTIO_BALLOON_F_PAGE_POISON 特性，设备在通过 reporting_vq 描述符确认上报请求之前，**可以**修改该请求中所提供页的内容。

如果协商了 VIRTIO_BALLOON_F_PAGE_POISON 特性，设备**不得**把被上报页的内容改成 `poison_val` 之外的值。

[^fn1]: 这是历史做法，与客户机页大小无关。

[^fn2]: 这种情况下，放气通知只是出于礼节。
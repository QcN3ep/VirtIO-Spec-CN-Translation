(sec:device-types-block-device)=
# 块设备

virtio 块设备是一个简单的虚拟块设备（也就是磁盘）。读写请求（以及其他一些少见的请求）被放进它的某条队列，除特别说明之外，由设备处理（处理顺序不一定与提交顺序一致）。

(sec:device-types-block-device-device-id)=
## 设备 ID

  2

(sec:device-types-block-device-virtqueues)=
## virtqueue

0
: requestq1

...
: —

N-1
: requestqN

 未协商 VIRTIO_BLK_F_MQ 时 N=1，否则 N 由 `num_queues` 决定。

(sec:device-types-block-device-feature-bits)=
## 特性位

VIRTIO_BLK_F_SIZE_MAX (1)
: 单个分段的最大长度在 `size_max` 中给出。

VIRTIO_BLK_F_SEG_MAX (2)
: 一个请求中的最大分段数在 `seg_max` 中给出。

VIRTIO_BLK_F_GEOMETRY (4)
: 磁盘式几何参数在 `geometry` 中给出。

VIRTIO_BLK_F_RO (5)
: 设备只读。

VIRTIO_BLK_F_BLK_SIZE (6)
: 磁盘块大小在 `blk_size` 中给出。

VIRTIO_BLK_F_FLUSH (9)
: 支持缓存刷新命令。

VIRTIO_BLK_F_TOPOLOGY (10)
: 设备给出关于最优 I/O 对齐的信息。

VIRTIO_BLK_F_CONFIG_WCE (11)
: 设备可以在回写（writeback）与直写（writethrough）两种
      缓存模式之间切换。

VIRTIO_BLK_F_MQ (12)
: 设备支持多队列。

VIRTIO_BLK_F_DISCARD (13)
: 设备支持 discard 命令，最大 discard 扇区数在 `max_discard_sectors`
      中，最大 discard 分段数在 `max_discard_seg` 中。

VIRTIO_BLK_F_WRITE_ZEROES (14)
: 设备支持 write zeroes 命令，最大 write zeroes 扇区数在
       `max_write_zeroes_sectors` 中，最大 write zeroes 分段数在
       `max_write_zeroes_seg` 中。

VIRTIO_BLK_F_LIFETIME (15)
: 设备支持给出存储寿命信息。

VIRTIO_BLK_F_SECURE_ERASE (16)
: 设备支持安全擦除命令，最大擦除扇区数在 `max_secure_erase_sectors`
       中，最大擦除分段数在 `max_secure_erase_seg` 中。

VIRTIO_BLK_F_ZONED(17)
: 设备是分区块设备（Zoned Block Device），也就是说，它遵循
  	分区存储设备的行为，工业标准如 T10 分区块命令标准（ZBC r05）和
  	NVMe(TM) NVM Express 分区命名空间命令集规范 1.1b（ZNS）也支持这种
  	行为。为简洁起见，下文把这些标准文档统称为“ZBD 标准”。

(sec:device-types-block-device-feature-bits-legacy-interface-feature-bits)=
### 传统接口：特性位

VIRTIO_BLK_F_BARRIER (0)
: 设备支持请求屏障（barrier）。

VIRTIO_BLK_F_SCSI (7)
: 设备支持 SCSI 包命令。

::::{note}
在传统接口中，VIRTIO_BLK_F_FLUSH 也曾被称为 VIRTIO_BLK_F_WCE。
::::

(sec:device-types-block-device-device-configuration-layout)=
## 设备配置布局

块设备使用下面的设备配置布局。

```c
struct virtio_blk_config {
        le64 capacity;
        le32 size_max;
        le32 seg_max;
        struct virtio_blk_geometry {
                le16 cylinders;
                u8 heads;
                u8 sectors;
        } geometry;
        le32 blk_size;
        struct virtio_blk_topology {
                // # of logical blocks per physical block (log2)
                u8 physical_block_exp;
                // offset of first aligned logical block
                u8 alignment_offset;
                // suggested minimum I/O size in blocks
                le16 min_io_size;
                // optimal (suggested maximum) I/O size in blocks
                le32 opt_io_size;
        } topology;
        u8 writeback;
        u8 unused0;
        le16 num_queues;
        le32 max_discard_sectors;
        le32 max_discard_seg;
        le32 discard_sector_alignment;
        le32 max_write_zeroes_sectors;
        le32 max_write_zeroes_seg;
        u8 write_zeroes_may_unmap;
        u8 unused1[3];
        le32 max_secure_erase_sectors;
        le32 max_secure_erase_seg;
        le32 secure_erase_sector_alignment;
        struct virtio_blk_zoned_characteristics {
                le32 zone_sectors;
                le32 max_open_zones;
                le32 max_active_zones;
                le32 max_append_sectors;
                le32 write_granularity;
                u8 model;
                u8 unused2[3];
        } zoned;
};
```

设备的 `capacity`（以 512 字节扇区计）总是存在，其余字段是否可用都取决于上面提到的各个特性位。

只有设置了 VIRTIO_BLK_F_MQ，`num_queues` 字段才存在。该字段给出队列数量。

如果协商了 VIRTIO_BLK_F_DISCARD 特性位，设备配置空间中的 `max_discard_sectors`、`discard_sector_alignment` 参数以 512 字节为单位。如果协商了 VIRTIO_BLK_F_WRITE_ZEROES 特性位，`max_write_zeroes_sectors` 以 512 字节为单位。如果协商了 VIRTIO_BLK_F_SECURE_ERASE 特性位，设备配置空间中的 `max_secure_erase_sectors`、`secure_erase_sector_alignment` 参数以 512 字节为单位。

如果协商了 VIRTIO_BLK_F_ZONED 特性，那么在 `virtio_blk_zoned_characteristics` 中：

- `zone_sectors` 取值以 512 字节扇区计。

- `max_append_sectors` 取值以 512 字节扇区计。

- `write_granularity` 取值以字节计。

`zoned` 中的 `model` 字段可以取以下值：

```c
#define VIRTIO_BLK_Z_NONE      0
#define VIRTIO_BLK_Z_HM        1
#define VIRTIO_BLK_Z_HA        2
```

按设计不同，分区块设备可能遵循几种不同的工作模型。ZBD 标准化了三种模型：驱动器管理（drive-managed）、主机管理（host-managed）和主机感知（host-aware）。

驱动器管理的 ZBD 内部虽然是分区的，但行为与普通非分区块设备完全一样。就 virtio 标准化而言，驱动器管理的 ZBD 一律可以当作非分区设备对待。这类设备把 `zoned` 中 `model` 字段设为 VIRTIO_BLK_Z_NONE。

提供 VIRTIO_BLK_F_ZONED 特性、却报告 VIRTIO_BLK_Z_NONE 分区模型的设备，就是驱动器管理的分区块设备。这种情况下，驱动按普通非分区块设备对待它。

主机管理的分区块设备，其 LBA 范围被划分为若干“顺序写必需”（SWR）zone，主机要正确操作还需要做一些额外处理。对 SWR zone 的写请求必须按顺序进行，而且含有已写数据的 zone 要先复位，才能重写这些数据。主机管理设备支持一组 ZBD 专用的 I/O 请求，主机可以用它们来管理设备上的 zone。主机管理设备在 `zoned` 的 `model` 字段中报告 VIRTIO_BLK_Z_HM。

主机感知的分区块设备，其 LBA 范围被划分为若干“顺序写优先”（SWP）zone，支持随机写访问，与普通非分区设备类似。不过，如果用随机 I/O 的方式访问 SWP zone，设备 I/O 性能可能不是最优的。SWP zone 同样支持主机管理设备那一组 ZBD 专用 I/O 请求，因此主机感知设备可以由任何支持分区块设备的主机管理，以发挥其最佳性能。主机感知设备在 `zoned` 的 `model` 字段中报告 VIRTIO_BLK_Z_HA。

SWR zone 和 SWP zone 有时统称为顺序 zone。

设备运行期间，顺序 zone 可以处于下列状态之一：空（empty）、隐式打开（implicitly-open）、显式打开（explicitly-open）、已关闭（closed）和已满（full）。控制这些状态之间转换的状态机，本文档后面会说明。

SWR 和 SWP zone 处于某些状态时会占用设备的易失资源，设备可以限制同时处于这些状态的 zone 数量。

分区块设备用两个内部计数器统计在用的设备资源：当前打开的 zone 数量和当前活动的 zone 数量。

zone 从“不消耗某项资源”的状态转换到“消耗同一项资源”的状态时，设备中该资源的内部计数器加一；从“消耗某项资源”的状态转换到“不消耗同一项资源”的状态时，计数器减一。任何请求只要会使设备超出所报告的 zone 资源上限，设备就以“zone 资源超限”错误终止该请求，具体错误码在后续各命令中定义。

(sec:device-types-block-device-device-configuration-layout-legacy-interface-device-configuration-layout)=
### 传统接口：设备配置布局

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_blk_config 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

(sec:device-types-block-device-device-initialization)=
## 设备初始化

1. 设备大小可以从 `capacity` 读出。

2. 如果协商了 VIRTIO_BLK_F_BLK_SIZE 特性，可以读 `blk_size`，
     确定驱动应使用的最优扇区大小。这不影响协议中使用的单位
     （始终是 512 字节），但知道正确的取值可以提升性能。

3. 如果设备置起了 VIRTIO_BLK_F_RO 特性，任何写请求都会失败。

4. 如果协商了 VIRTIO_BLK_F_TOPOLOGY 特性，可以读 `topology` 结构中的
     字段，确定驱动应使用的物理块大小和最优 I/O 长度。这同样不影响协议中
     的单位，只影响性能。

5. 如果协商了 VIRTIO_BLK_F_CONFIG_WCE 特性，可以通过 `writeback` 字段
     读取或设置缓存模式：0 对应直写缓存，1 对应回写缓存[^fn1]。复位后的
     缓存模式可以是回写，也可以是直写；协商完特性后读一次 `writeback`
     就能确定实际模式。

6. 如果协商了 VIRTIO_BLK_F_DISCARD 特性，可以读 `max_discard_sectors`
       和 `max_discard_seg`，确定块驱动可用的最大 discard 扇区数和最大
       discard 分段数。OS 在按对齐拆分请求时可以用 `discard_sector_alignment`。

7. 如果协商了 VIRTIO_BLK_F_WRITE_ZEROES 特性，可以读
       `max_write_zeroes_sectors` 和 `max_write_zeroes_seg`，确定块驱动
       可用的最大 write zeroes 扇区数和最大 write zeroes 分段数。

8. 如果协商了 VIRTIO_BLK_F_MQ 特性，可以读 `num_queues` 字段确定队列数量。

9. 如果协商了 VIRTIO_BLK_F_SECURE_ERASE 特性，可以读
       `max_secure_erase_sectors` 和 `max_secure_erase_seg`，确定块驱动
       可用的最大安全擦除扇区数和最大安全擦除分段数。OS 在按对齐拆分请求时
       可以用 `secure_erase_sector_alignment`。

10. 如果协商了 VIRTIO_BLK_F_ZONED 特性，驱动可以读 `zoned` 中的字段，
        确定设备的 zone 特性。`zoned` 中所有字段都是只读的。

(drivernormative:device-types-block-device-device-initialization)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备初始化

如果驱动发不了 VIRTIO_BLK_T_FLUSH 命令，**不应当**协商 VIRTIO_BLK_F_FLUSH。

如果 VIRTIO_BLK_F_CONFIG_WCE 和 VIRTIO_BLK_F_FLUSH 都没有协商，驱动**可以**推断存在直写缓存。如果没协商 VIRTIO_BLK_F_CONFIG_WCE、但协商了 VIRTIO_BLK_F_FLUSH，驱动**应当**假定存在回写缓存。

在置起 FEATURES_OK `device status` 位之前，驱动**不得**读 `writeback`。

如果驱动无法支持采用 VIRTIO_BLK_Z_HM、VIRTIO_BLK_Z_HA 或 VIRTIO_BLK_Z_NONE 分区模型的设备，就**不得**协商 VIRTIO_BLK_F_ZONED 特性。

如果设备提供 VIRTIO_BLK_F_ZONED 特性、且分区模型为 VIRTIO_BLK_Z_HM，那么驱动**不得**提供 VIRTIO_BLK_F_DISCARD 特性。

如果设备同时提供 VIRTIO_BLK_F_ZONED 和 VIRTIO_BLK_F_DISCARD 特性、且分区模型为 VIRTIO_BLK_Z_HA 或 VIRTIO_BLK_Z_NONE，驱动**可以**独立协商这两位。

如果协商了 VIRTIO_BLK_F_ZONED 特性，那么：

- 如果驱动不支持主机管理的分区设备，而它从 `zoned` 的 `model` 字段
      读到 VIRTIO_BLK_Z_HM，驱动**不得**置起 FEATURES_OK 标志，而应置起
      FAILED 位。

- 如果驱动不支持分区设备，而它从 `zoned` 的 `model` 字段读到
      VIRTIO_BLK_Z_HA，驱动**可以**把该设备当作非分区设备处理。这种情况下，
      驱动**应当**忽略 `zoned` 中的其他所有字段。

(devicenormative:device-types-block-device-device-initialization)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备初始化

设备**应当**总是提供 VIRTIO_BLK_F_FLUSH；如果提供 VIRTIO_BLK_F_CONFIG_WCE，就**必须**提供 VIRTIO_BLK_F_FLUSH。

如果协商了 VIRTIO_BLK_F_CONFIG_WCE 而未协商 VIRTIO_BLK_F_FLUSH，设备**必须**把 `writeback` 初始化为 0。

设备**必须**把填充字节 `unused0` 和 `unused1` 初始化为 0。

如果正在初始化的设备不是分区设备，设备**不应当**提供 VIRTIO_BLK_F_ZONED 特性。

没有 FEATURES_OK 位，VIRTIO_BLK_F_ZONED 特性无法被正确协商。传统设备**不得**提供 VIRTIO_BLK_F_ZONED 特性位。

如果驱动没有接受 VIRTIO_BLK_F_ZONED 特性：

- 采用 VIRTIO_BLK_Z_HA 或 VIRTIO_BLK_Z_NONE 分区模型的设备，**应当**把
      所有 zoned 特性字段置零后继续初始化。

- 采用 VIRTIO_BLK_Z_HM 分区模型的设备，在驱动写 Device Status 字段时
      **必须**无法置起 FEATURES_OK 设备状态位。

如果协商了 VIRTIO_BLK_F_ZONED 特性，那么配置空间中 `zoned` 结构的 `model` 字段，设备**必须**按下列方式设置：

- 作为驱动器管理的分区块设备或非分区块设备运行时，设为 VIRTIO_BLK_Z_NONE。

- 作为主机管理的分区块设备运行时，设为 VIRTIO_BLK_Z_HM。

- 作为主机感知的分区块设备运行时，设为 VIRTIO_BLK_Z_HA。

如果协商了 VIRTIO_BLK_F_ZONED 特性，且 `zoned` 结构中的设备 `model` 字段为 VIRTIO_BLK_Z_HM 或 VIRTIO_BLK_Z_HA：

- 设备**必须**把 `zoned` 的 `zone_sectors` 字段设为设备上单个 zone
      的大小。除最后一个 zone 之外，设备所有 zone 的大小都相同，即
      `zone_sectors` 所示的值；最后一个 zone 可以比其他 zone 小。驱动可以
      这样计算设备上的 zone 数量：

  ```c
          nr_zones = (capacity + zone_sectors - 1) / zone_sectors;
  ```

      最后一个 zone 的大小则是：

  ```c
          zs_last = capacity - (nr_zones - 1) * zone_sectors;
  ```

- 设备**必须**把 `zoned` 结构的 `max_open_zones` 字段设为设备上可以
      同时打开的 zone 数量上限（处于隐式打开或显式打开状态的 zone）。
      值为零表示设备对打开 zone 的数量不设限制。

- 设备**必须**把 `zoned` 结构的 `max_active_zones` 字段设为设备上可以
      同时活动的 zone 数量上限（处于隐式打开、显式打开或已关闭状态的
      zone）。值为零表示设备对活动 zone 的数量不设限制。

- 设备**必须**把 `zoned` 的 `max_append_sectors` 字段设为能成功发给设备的
      VIRTIO_BLK_T_ZONE_APPEND 请求的最大数据量。该字段的取值**不得**超过
      `seg_max` * `size_max`。如果设备不支持 VIRTIO_BLK_T_ZONE_APPEND 请求，
      **可以**把 `max_append_sectors` 设为零。

- 设备**必须**把 `zoned` 的 `write_granularity` 字段设为：发给设备顺序
      zone 的 VIRTIO_BLK_T_OUT 和 VIRTIO_BLK_T_ZONE_APPEND 请求，其偏移和
      大小所要满足的对齐约束。

- 设备**必须**把填充字节 `unused2` 初始化为 0。

(sec:device-types-block-device-device-initialization-legacy-interface-device-initialization)=
### 传统接口：设备初始化

传统设备没有 FEATURES_OK，因此过渡设备通过传统接口使用时，在特性协商上的行为**必须**略有不同。具体来说，使用传统接口时：

- 驱动**可以**在置起 DRIVER 或 DRIVER_OK `device status` 位之前读写 `writeback`；

- 除“驱动正在置起 DRIVER_OK 位、且没有置起 VIRTIO_BLK_F_CONFIG_WCE 驱动特性位”
    这种情形之外，设备**不得**因为驱动设置某个状态位而改变缓存模式（以及 `writeback`）。

- 设备**不得**因为驱动修改驱动特性位而改变缓存模式（以及 `writeback`）。
    例如驱动置起了 VIRTIO_BLK_F_CONFIG_WCE 驱动特性位、却没有置起
    VIRTIO_BLK_F_FLUSH 位。

(sec:device-types-block-device-device-operation)=
## 设备操作

驱动把请求排入 virtqueue，由设备取用（顺序不一定与提交顺序一致）。除 VIRTIO_BLK_T_ZONE_APPEND 之外，每个请求的形式如下：

```c
struct virtio_blk_req {
        le32 type;
        le32 reserved;
        le64 sector;
        u8 data[];
        u8 status;
};
```

请求类型可以是读（VIRTIO_BLK_T_IN）、写（VIRTIO_BLK_T_OUT）、discard（VIRTIO_BLK_T_DISCARD）、write zeroes（VIRTIO_BLK_T_WRITE_ZEROES）、刷新（VIRTIO_BLK_T_FLUSH）、取设备 ID 字符串命令（VIRTIO_BLK_T_GET_ID）、安全擦除（VIRTIO_BLK_T_SECURE_ERASE），或者取设备寿命命令（VIRTIO_BLK_T_GET_LIFETIME）。

```c
#define VIRTIO_BLK_T_IN           0
#define VIRTIO_BLK_T_OUT          1
#define VIRTIO_BLK_T_FLUSH        4
#define VIRTIO_BLK_T_GET_ID       8
#define VIRTIO_BLK_T_GET_LIFETIME 10
#define VIRTIO_BLK_T_DISCARD      11
#define VIRTIO_BLK_T_WRITE_ZEROES 13
#define VIRTIO_BLK_T_SECURE_ERASE   14
```

`sector` 号表示读或写发生的位置（以 512 字节为单位）。对于读、写以及某些 zone 操作之外的命令，该字段不使用，置为 0。

VIRTIO_BLK_T_IN 请求把从块设备读到的扇区内容填进 `data`（以 512 字节的整数倍计）。VIRTIO_BLK_T_OUT 请求把 `data` 的内容写入块设备（以 512 字节的整数倍计）。

discard、安全擦除和 write zeroes 命令使用的 `data` 由一个或多个分段组成。分段数上限对 discard 命令是 `max_discard_seg`，对安全擦除命令是 `max_secure_erase_seg`，对 write zeroes 命令是 `max_write_zeroes_seg`。每个分段的形式如下：

```c
struct virtio_blk_discard_write_zeroes {
       le64 sector;
       le32 num_sectors;
       struct {
               le32 unmap:1;
               le32 reserved:31;
       } flags;
};
```

`sector` 表示该分段的起始偏移（以 512 字节为单位），`num_sectors` 表示每个被丢弃范围内的扇区数。`unmap` 只在 write zeroes 命令中使用，允许设备释放指定范围，前提是后续读该范围返回零。

VIRTIO_BLK_T_GET_ID 请求把设备 ID 字符串取到 `data` 中。设备 ID 字符串是用 NUL 补齐的 ASCII 字符串，最长 20 字节。若字符串正好 20 字节长，则不带 NUL 终止符。

VIRTIO_BLK_T_GET_LIFETIME 请求所用的 `data` 由设备填充，形式为

```c
struct virtio_blk_lifetime {
  le16 pre_eol_info;
  le16 device_lifetime_est_typ_a;
  le16 device_lifetime_est_typ_b;
};
```

`pre_eol_info` 表示已消耗的保留块百分比，取值为下列之一：

```c
/* Value not available */
#define VIRTIO_BLK_PRE_EOL_INFO_UNDEFINED    0
/* < 80% of reserved blocks are consumed */
#define VIRTIO_BLK_PRE_EOL_INFO_NORMAL       1
/* 80% of reserved blocks are consumed */
#define VIRTIO_BLK_PRE_EOL_INFO_WARNING      2
/* 90% of reserved blocks are consumed */
#define VIRTIO_BLK_PRE_EOL_INFO_URGENT       3
/* All others values are reserved */
```

`device_lifetime_est_typ_a` 反映 SLC 单元的磨损，以 10 为单位递增，11 表示预计寿命已耗尽。11 以上的取值保留。

`device_lifetime_est_typ_b` 反映 MLC 单元的磨损，语义与 `device_lifetime_est_typ_a` 相同。

最后的 `status` 字节由设备写入：成功为 VIRTIO_BLK_S_OK，设备或驱动出错为 VIRTIO_BLK_S_IOERR，设备不支持的请求为 VIRTIO_BLK_S_UNSUPP：

```c
#define VIRTIO_BLK_S_OK        0
#define VIRTIO_BLK_S_IOERR     1
#define VIRTIO_BLK_S_UNSUPP    2
```

discard 或 write zero 命令返回 VIRTIO_BLK_S_IOERR 时，各个分段的状态无法确定：某个分段可能已经成功完成，也可能失败，或者根本没被设备处理。

以下要求只在协商了 VIRTIO_BLK_F_ZONED 特性时适用。

除了为非分区设备定义的请求类型之外，请求类型还可以是 zone 报告（VIRTIO_BLK_T_ZONE_REPORT）、显式打开 zone（VIRTIO_BLK_T_ZONE_OPEN）、关闭 zone（VIRTIO_BLK_T_ZONE_CLOSE）、结束 zone（VIRTIO_BLK_T_ZONE_FINISH）、zone_append（VIRTIO_BLK_T_ZONE_APPEND）、复位 zone（VIRTIO_BLK_T_ZONE_RESET）或复位所有 zone（VIRTIO_BLK_T_ZONE_RESET_ALL）。

```c
#define VIRTIO_BLK_T_ZONE_APPEND    15
#define VIRTIO_BLK_T_ZONE_REPORT    16
#define VIRTIO_BLK_T_ZONE_OPEN      18
#define VIRTIO_BLK_T_ZONE_CLOSE     20
#define VIRTIO_BLK_T_ZONE_FINISH    22
#define VIRTIO_BLK_T_ZONE_RESET     24
#define VIRTIO_BLK_T_ZONE_RESET_ALL 26
```

对于 VIRTIO_BLK_T_OUT、VIRTIO_BLK_T_ZONE_OPEN、VIRTIO_BLK_T_ZONE_CLOSE、VIRTIO_BLK_T_ZONE_FINISH、VIRTIO_BLK_T_ZONE_APPEND、VIRTIO_BLK_T_ZONE_RESET、VIRTIO_BLK_T_ZONE_RESET_ALL 这些类型的请求，设备可以用 VIRTIO_BLK_S_OK、VIRTIO_BLK_S_IOERR 或 VIRTIO_BLK_S_UNSUPP 作为 `status` 完成，也可以额外使用 ZBD 专用的状态码 VIRTIO_BLK_S_ZONE_INVALID_CMD、VIRTIO_BLK_S_ZONE_UNALIGNED_WP、VIRTIO_BLK_S_ZONE_OPEN_RESOURCE、VIRTIO_BLK_S_ZONE_ACTIVE_RESOURCE。

除了请求状态之外，VIRTIO_BLK_T_ZONE_APPEND 请求还会把所追加数据的起始扇区回传给驱动。因此 VIRTIO_BLK_T_ZONE_APPEND 请求的布局有所扩展，多出一个 `append_sector` 字段来承载这个值：

```c
struct virtio_blk_req_za {
        le32 type;
        le32 reserved;
        le64 sector;
        u8 data[];
        le64 append_sector;
        u8 status;
};
```

```c
#define VIRTIO_BLK_S_ZONE_INVALID_CMD     3
#define VIRTIO_BLK_S_ZONE_UNALIGNED_WP    4
#define VIRTIO_BLK_S_ZONE_OPEN_RESOURCE   5
#define VIRTIO_BLK_S_ZONE_ACTIVE_RESOURCE 6
```

VIRTIO_BLK_T_ZONE_REPORT 类型的请求是读请求，VIRTIO_BLK_T_ZONE_APPEND 类型的请求是写请求。VIRTIO_BLK_T_ZONE_OPEN、VIRTIO_BLK_T_ZONE_CLOSE、VIRTIO_BLK_T_ZONE_FINISH、VIRTIO_BLK_T_ZONE_RESET 和 VIRTIO_BLK_T_ZONE_RESET_ALL 是无数据请求。

zone 扇区地址是一个 64 位地址，指向该 zone 的第一个 512 字节扇区。

VIRTIO_BLK_T_ZONE_OPEN、VIRTIO_BLK_T_ZONE_CLOSE、VIRTIO_BLK_T_ZONE_FINISH 和 VIRTIO_BLK_T_ZONE_RESET 请求，对请求 `sector` 中 zone 扇区地址所指的那个 zone 执行操作。

VIRTIO_BLK_T_ZONE_RESET_ALL 请求作用于设备上所有适用的 zone。该请求不使用 `sector` 值。

在 ZBD 标准中，VIRTIO_BLK_T_ZONE_REPORT 请求属于“Zone Management Receive”命令类；VIRTIO_BLK_T_ZONE_OPEN、VIRTIO_BLK_T_ZONE_CLOSE、VIRTIO_BLK_T_ZONE_FINISH 以及 VIRTIO_BLK_T_ZONE_RESET/VIRTIO_BLK_T_ZONE_RESET_ALL 请求归入“Zone Management Send”命令。VIRTIO_BLK_T_ZONE_APPEND 与 zone 管理命令分开归类，也是唯一用 `virtio_blk_req_za` 的 `append_secctor` 字段把数据被追加到 zone 的哪个扇区回传给驱动的请求。

VIRTIO_BLK_T_ZONE_REPORT 是一个读请求，从请求 `sector` 所在 zone 开始，返回设备上各 zone 当前状态的信息。报告由一个头部加上零个或多个 zone 描述符组成。

zone 报告回执的结构如下：

```c
struct virtio_blk_zone_report {
        le64   nr_zones;
        u8     reserved[56];
        struct virtio_blk_zone_descriptor zones[];
};
```

设备把报告头中的 `nr_zones` 字段设为数据缓冲区中完整传输的 zone 描述符数量。

zone 描述符的结构如下：

```c
struct virtio_blk_zone_descriptor {
        le64   z_cap;
        le64   z_start;
        le64   z_wp;
        u8     z_type;
        u8     z_state;
        u8     reserved[38];
};
```

zone 描述符 `virtio_blk_zone_descriptor` 中的 `z_type` 字段表示 zone 的类型。

可用的 zone 类型有：

```c
#define VIRTIO_BLK_ZT_CONV     1
#define VIRTIO_BLK_ZT_SWR      2
#define VIRTIO_BLK_ZT_SWP      3
```

VIRTIO_BLK_ZT_CONV（常规）类型 zone 上的读写操作，行为与普通块设备上的读写一样：常规 zone 中的任何块都可以在任何时刻、以任何顺序读写。

VIRTIO_BLK_ZT_SWR 类型的 zone 可以随机读，但必须在 zone 中某个称为写指针（Write Pointer，WP）的位置顺序写。每写一次，写指针就增加已写的扇区数。

VIRTIO_BLK_ZT_SWP 类型的 zone 可以随机读，也应当像 SWR zone 那样顺序写。不过 SWP zone 可以接受随机写操作，即起始扇区不在 zone 写指针位置的 VIRTIO_BLK_T_OUT 请求。

`virtio_blk_zone_descriptor` 的 `z_state` 字段表示设备 zone 的状态。

可用的 zone 状态有：

```c
#define VIRTIO_BLK_ZS_NOT_WP   0
#define VIRTIO_BLK_ZS_EMPTY    1
#define VIRTIO_BLK_ZS_IOPEN    2
#define VIRTIO_BLK_ZS_EOPEN    3
#define VIRTIO_BLK_ZS_CLOSED   4
#define VIRTIO_BLK_ZS_RDONLY   13
#define VIRTIO_BLK_ZS_FULL     14
#define VIRTIO_BLK_ZS_OFFLINE  15
```

VIRTIO_BLK_ZT_CONV 类型的 zone，设备一律报告为 VIRTIO_BLK_ZS_NOT_WP 状态。VIRTIO_BLK_ZT_SWR 和 VIRTIO_BLK_ZT_SWP 类型的 zone 不能转换到 VIRTIO_BLK_ZS_NOT_WP 状态。

处于 VIRTIO_BLK_ZS_EMPTY（空）、VIRTIO_BLK_ZS_IOPEN（隐式打开）、VIRTIO_BLK_ZS_EOPEN（显式打开）和 VIRTIO_BLK_ZS_CLOSED（已关闭）状态的 zone 可写；而 VIRTIO_BLK_ZS_RDONLY（只读）、VIRTIO_BLK_ZS_FULL（已满）和 VIRTIO_BLK_ZS_OFFLINE（离线）状态的 zone 不可写。只读、已满和离线 zone 的写指针值（`z_wp`）无效。

zone 描述符的 `z_cap` 字段给出：zone 处于空状态时，可用于写入用户数据的 512 字节扇区数量上限。该值应当小于或等于设备配置空间中 `virtio_blk_zoned_characteristics` 结构的 `zone_sectors` 值。

zone 描述符的 `z_start` 字段给出 zone 的扇区地址。

zone 描述符的 `z_wp` 字段给出该 zone 下一次写操作应发往的扇区地址。对常规 zone，以及处于 VIRTIO_BLK_ZS_RDONLY、VIRTIO_BLK_ZS_FULL、VIRTIO_BLK_ZS_OFFLINE 状态的 zone，该值未定义。

按状态不同，zone 占用的资源如下：

- 处于 VIRTIO_BLK_ZS_IOPEN 和 VIRTIO_BLK_ZS_EOPEN 状态的 zone 占用一个
      打开 zone 资源；此外，

- 处于 VIRTIO_BLK_ZS_IOPEN、VIRTIO_BLK_ZS_EOPEN 和 VIRTIO_BLK_ZS_CLOSED
      状态的 zone 占用一个活动资源。

违反 zone 资源上限的状态转换尝试，**必须**以 VIRTIO_BLK_S_ZONE_OPEN_RESOURCE 或 VIRTIO_BLK_S_ZONE_ACTIVE_RESOURCE `status` 失败。

处于 VIRTIO_BLK_ZS_EMPTY（空）状态的 zone，其写指针值等于该 zone 的扇区地址，此时整个 zone 容量都可写。zone 可以从该状态转换到：

- VIRTIO_BLK_ZS_IOPEN：收到针对该 zone 的成功 VIRTIO_BLK_T_OUT 请求，
      或数据量非零的 VIRTIO_BLK_T_ZONE_APPEND 请求时。

- VIRTIO_BLK_ZS_EOPEN：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_OPEN
      请求时。

对空 zone 发出 VIRTIO_BLK_T_ZONE_RESET 请求时，请求成功完成，zone 仍处于 VIRTIO_BLK_ZS_EMPTY 状态。

处于 VIRTIO_BLK_ZS_IOPEN（隐式打开）状态的 zone，可以从该状态转换到：

- VIRTIO_BLK_ZS_EMPTY：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_RESET
      请求时；

- VIRTIO_BLK_ZS_EMPTY：设备收到成功的 VIRTIO_BLK_T_ZONE_RESET_ALL 请求时；

- VIRTIO_BLK_ZS_EOPEN：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_OPEN
      请求时；

- VIRTIO_BLK_ZS_CLOSED：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_CLOSE
      请求时；

- VIRTIO_BLK_ZS_CLOSED：另一个 zone 进入 VIRTIO_BLK_ZS_IOPEN 或
      VIRTIO_BLK_ZS_EOPEN 状态、而当前打开的 zone 数量已达 `max_open_zones`
      上限时，由设备隐式转换；

- VIRTIO_BLK_ZS_FULL：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_FINISH
      请求时。

- VIRTIO_BLK_ZS_FULL：收到针对该 zone 的成功 VIRTIO_BLK_T_OUT 或
      VIRTIO_BLK_T_ZONE_APPEND 请求、使该 zone 达到其可写容量时。

处于 VIRTIO_BLK_ZS_EOPEN（显式打开）状态的 zone，可以从该状态转换到：

- VIRTIO_BLK_ZS_EMPTY：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_RESET
      请求时；

- VIRTIO_BLK_ZS_EMPTY：设备收到成功的 VIRTIO_BLK_T_ZONE_RESET_ALL 请求时；

- VIRTIO_BLK_ZS_EMPTY：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_CLOSE
      请求、且该 zone 的写指针值等于 zone 起始扇区时；

- VIRTIO_BLK_ZS_CLOSED：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_CLOSE
      请求、且 zone 写指针大于 zone 起始扇区时；

- VIRTIO_BLK_ZS_FULL：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_FINISH
      请求时；

- VIRTIO_BLK_ZS_FULL：收到针对该 zone 的成功 VIRTIO_BLK_T_OUT 或
      VIRTIO_BLK_T_ZONE_APPEND 请求、使该 zone 达到其可写容量时。

对显式打开的 zone 发出 VIRTIO_BLK_T_ZONE_EOPEN 请求时，请求成功完成，zone 仍处于 VIRTIO_BLK_ZS_EOPEN 状态。

处于 VIRTIO_BLK_ZS_CLOSED（已关闭）状态的 zone，可以从该状态转换到：

- VIRTIO_BLK_ZS_EMPTY：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_RESET
      请求时；

- VIRTIO_BLK_ZS_EMPTY：设备收到成功的 VIRTIO_BLK_T_ZONE_RESET_ALL 请求时；

- VIRTIO_BLK_ZS_IOPEN：收到针对该 zone 的成功 VIRTIO_BLK_T_OUT 请求，
      或数据量非零的 VIRTIO_BLK_T_ZONE_APPEND 请求时。

- VIRTIO_BLK_ZS_EOPEN：收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_OPEN
      请求时。

对已关闭的 zone 发出 VIRTIO_BLK_T_ZONE_CLOSE 请求时，请求成功完成，zone 仍处于 VIRTIO_BLK_ZS_CLOSED 状态。

处于 VIRTIO_BLK_ZS_FULL（已满）状态的 zone，在收到针对该 zone 的成功 VIRTIO_BLK_T_ZONE_RESET 请求，或设备收到成功的 VIRTIO_BLK_T_ZONE_RESET_ALL 请求时，转换为 VIRTIO_BLK_ZS_EMPTY。

对已满的 zone 发出 VIRTIO_BLK_T_ZONE_FINISH 请求时，请求成功完成，zone 仍处于 VIRTIO_BLK_ZS_FULL 状态。

设备可以从其他任何状态自动把 zone 转换到 VIRTIO_BLK_ZS_RDONLY（只读）或 VIRTIO_BLK_ZS_OFFLINE（离线）状态，也可以把只读状态的 zone 自动转换到离线状态。离线状态的 zone 不能再转换到任何其他状态。这类自动转换通常意味着硬件故障。只读状态的 zone 只能读出此前写入的数据；离线状态的 zone 既不能读也不能写。

当驱动发来的请求试图向 SWR zone 写入，且满足下列至少一个条件时，设备置起 VIRTIO_BLK_S_ZONE_UNALIGNED_WP：

- 请求的起始扇区不等于该 zone 写指针的当前值。

- 请求数据的结束扇区乘以 512 后，不是设备配置空间中 `write_granularity`
      字段所报告值的整数倍。

当驱动发来的 zone 操作或写请求无法在不超出设备配置空间所报告的 `max_open_zones` 上限的前提下处理时，设备置起 VIRTIO_BLK_S_ZONE_OPEN_RESOURCE。

当驱动发来的 zone 操作或写请求无法在不超出设备配置空间所报告的 `max_active_zones` 上限的前提下处理时，设备置起 VIRTIO_BLK_S_ZONE_ACTIVE_RESOURCE。

某个 zone 状态转换请求若同时导致 `max_open_zones` 和 `max_active_zones` 两个上限被超出，设备以 VIRTIO_BLK_S_ZONE_ACTIVE_RESOURCE `status` 终止该请求。

其他与分区块模型操作相关的错误，设备一律通过在 `virtio_blk_req` 结构的 `status` 中置 VIRTIO_BLK_S_ZONE_INVALID_CMD 来报告。

(drivernormative:device-types-block-device-device-operation)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备操作

收到配置变更通知时，驱动**应当**检查 `capacity` 字段的内容是否发生变化。

驱动**不得**提交会读到或写到 `capacity` 之外的请求。

如果设备提供 VIRTIO_BLK_F_RO 特性，驱动**应当**接受。

对于 VIRTIO_BLK_T_FLUSH 请求，驱动**必须**把 `sector` 置为 0；**不应当**在其中附带任何数据。

对 VIRTIO_BLK_T_IN 和 VIRTIO_BLK_T_OUT 请求，`data` 的长度**必须**是 512 字节的整数倍。

对 VIRTIO_BLK_T_DISCARD、VIRTIO_BLK_T_SECURE_ERASE 和 VIRTIO_BLK_T_WRITE_ZEROES 请求，`data` 的长度**必须**是 struct virtio_blk_discard_write_zeroes 大小的整数倍。

对 VIRTIO_BLK_T_GET_ID 请求，`data` 的长度**必须**为 20 字节。

VIRTIO_BLK_T_DISCARD 请求的 `data` 中，struct virtio_blk_discard_write_zeroes 分段**不得**多于 `max_discard_seg` 个。

VIRTIO_BLK_T_SECURE_ERASE 请求的 `data` 中，struct virtio_blk_discard_write_zeroes 分段**不得**多于 `max_secure_erase_seg` 个。

VIRTIO_BLK_T_WRITE_ZEROES 请求的 `data` 中，struct virtio_blk_discard_write_zeroes 分段**不得**多于 `max_write_zeroes_seg` 个。

如果协商了 VIRTIO_BLK_F_CONFIG_WCE 特性，驱动可以向 `writeback` 字段分别写入 0 和 1，切换到直写或回写模式。向 `writeback` 写入 0 之后，驱动**不得**假定任何易失写入已经提交到持久设备后端存储。

对 discard 命令，`unmap` 位**必须**为零。某段扇区被 discard 之后，驱动**不得**对读请求返回的数据作任何假定。

如果一个多分段的 VIRTIO_BLK_T_DISCARD 或 VIRTIO_BLK_T_WRITE_ZEROES 请求以 VIRTIO_BLK_S_IOERR 失败，驱动**不得**假定其中各分段是成功完成、失败，还是压根没被设备处理。

以下要求只在协商了 VIRTIO_BLK_F_ZONED 特性时适用。

驱动给出的 zone 扇区地址**必须**是 512 字节的整数倍。

构造 VIRTIO_BLK_T_ZONE_REPORT 请求时，驱动**必须**把要报告的起始 zone 的扇区范围内的某个扇区写入 `sector` 字段，这个扇区可以不是该 zone 的扇区地址。

在 VIRTIO_BLK_T_ZONE_OPEN、VIRTIO_BLK_T_ZONE_CLOSE、VIRTIO_BLK_T_ZONE_FINISH 和 VIRTIO_BLK_T_ZONE_RESET 请求中，驱动**必须**把 `sector` 字段设为指向目标 zone 的第一个扇区。

在 VIRTIO_BLK_T_ZONE_RESET_ALL 请求中，驱动**必须**把 `sector` 字段置为零。

VIRTIO_BLK_T_ZONE_APPEND 请求的 `sector` 字段，**必须**给出要把数据追加到其写指针位置的 zone 的扇区地址。追加数据的大小**必须**是 `write_granularity` 字节的整数倍，且**不得**超过设备在 `virtio_blk_zoned_characteristics` 配置空间结构中给出的 `max_append_sectors` 值。

VIRTIO_BLK_T_ZONE_APPEND 请求成功完成后，驱动**可以**从请求的 `append_sector` 字段读到所写数据的起始扇区位置。

驱动发给顺序 zone 的所有 VIRTIO_BLK_T_OUT 请求，以及所有 VIRTIO_BLK_T_ZONE_APPEND 请求，都**必须**满足：

1. 数据大小是设备在 `virtio_blk_zoned_characteristics` 配置空间结构
       `write_granularity` 字段中所报告字节数的整数倍。

2. `sector` 字段的值是设备在 `virtio_blk_zoned_characteristics` 配置空间
       结构 `write_granularity` 字段中所报告字节数的整数倍。

3. 数据大小加上该 zone 写指针的当前值之后，不超过该 zone 的可写容量。

(devicenormative:device-types-block-device-device-operation)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备操作

设备在运行期间**可以**改变 `capacity` 字段的内容。发生这种变化时，设备**应当**触发一次配置变更通知。

如果提供了 VIRTIO_BLK_F_RO 特性，设备对写请求**必须**把 `status` 字节置为 VIRTIO_BLK_S_IOERR，且**不得**写入任何数据。

对 discard、安全擦除和 write zeroes 命令，只要置起了任何未知标志，设备**必须**把 `status` 字节置为 VIRTIO_BLK_S_UNSUPP。此外，对 discard 命令，只要置起了 `unmap` 标志，设备**必须**把 `status` 字节置为 VIRTIO_BLK_S_UNSUPP。

对 discard 命令，设备**可以**在设备后端存储中释放指定范围的扇区。

对 write zeroes 命令，如果置起了 `unmap`，设备**可以**像发了 discard 命令那样，在设备后端存储中释放指定范围的扇区。write zeroes 命令完成之后，读这些范围内的扇区**必须**返回零，无论 `unmap` 是否置起。

当且仅当 write zeroes 请求不可能释放一个或多个扇区时，设备**应当**清除 virtio 配置空间的 `write_zeroes_may_unmap` 字段。设备在运行期间**可以**改变该字段的内容；发生这种变化时，设备**应当**触发一次配置变更通知。

写入在提交时被视为易失的；在写入变为稳定之前，易失写入所覆盖扇区在持久设备后端存储中的内容是未定义的。写入完成并且满足下列条件之一后，该写入即变为稳定：

1. (item:flush1)=
   VIRTIO_BLK_F_CONFIG_WCE 和 VIRTIO_BLK_F_FLUSH 两个特性都没有协商，
     但设备提供了 VIRTIO_BLK_F_FLUSH；

2. (item:flush2)=
   协商了 VIRTIO_BLK_F_CONFIG_WCE 特性，并且配置空间中的 `writeback`
     字段**在写入提交到完成之间的全部时间里**都是 0；

3. (item:flush3)=
   在写入完成**之后**发送 VIRTIO_BLK_T_FLUSH 请求，且该请求自身完成。

如果设备以后端持久存储为支撑，则在报告写入（情形 {ref}`1 <item:flush1>` 和 {ref}`2 <item:flush2>`）或刷新（情形 {ref}`3 <item:flush3>`）完成之前，设备**必须**确保稳定写入已经提交到该存储。做不到就可能在上崩溃时丢数据。

如果驱动在写入提交到完成之间改动了 `writeback`，那么报告完成时该写入可能是易失的，也可能是稳定的；也就是说，具体行为未定义。

如果设备没有提供 VIRTIO_BLK_F_FLUSH[^fn2]，设备也**可以**在报告写入完成之前把写入提交到持久设备后端存储。不过与情形 {ref}`1 <item:flush1>` 不同，这不是规范的绝对要求。

::::{note}
既不提供 VIRTIO_BLK_F_FLUSH、又不提交已完成写入的实现，在崩溃时会丢数据。
  对于不希望在这类数据丢失面前保证安全的实现，不提供 VIRTIO_BLK_F_FLUSH
  是一项绝对要求。
::::

如果设备背后是能提供寿命指标的存储（例如 eMMC 或 UFS 持久存储），设备**应当**提供 VIRTIO_BLK_F_LIFETIME 标志。如果设备背后的存储无法取得本文档所述的寿命指标，或者这些指标对它没有实际意义，则**不得**提供该标志。提供这些指标时，设备**不得**发送本规范定义为保留的取值。

::::{note}
设备寿命指标 `pre_eol_info`、`device_lifetime_est_a` 和
  `device_lifetime_est_b` 在 JESD84-B50 规范中有讨论。

  完整的 JESD84-B50 可按 JEDEC 的许可条款从 JEDEC 网站（https://www.jedec.org）
  获取。提供这一信息是为了简化从 eMMC 设备做透传的实现。
::::

如果未协商 VIRTIO_BLK_F_ZONED 特性，设备**必须**以 VIRTIO_BLK_S_UNSUPP 状态拒绝 VIRTIO_BLK_T_ZONE_REPORT、VIRTIO_BLK_T_ZONE_OPEN、VIRTIO_BLK_T_ZONE_CLOSE、VIRTIO_BLK_T_ZONE_FINISH、VIRTIO_BLK_T_ZONE_APPEND、VIRTIO_BLK_T_ZONE_RESET 和 VIRTIO_BLK_T_ZONE_RESET_ALL 请求。

以下设备要求只在协商了 VIRTIO_BLK_F_ZONED 特性时适用。

如果对常规 zone（VIRTIO_BLK_ZT_CONV 类型）发出了 VIRTIO_BLK_T_ZONE_OPEN、VIRTIO_BLK_T_ZONE_CLOSE、VIRTIO_BLK_T_ZONE_FINISH 或 VIRTIO_BLK_T_ZONE_RESET 类型的请求，设备**必须**以 VIRTIO_BLK_S_ZONE_INVALID_CMD `status` 完成该请求。

如果 VIRTIO_BLK_T_ZONE_APPEND 请求所指的 zone 不是 SWR zone，该请求**应**以 VIRTIO_BLK_S_ZONE_INVALID_CMD `status` 完成。

设备处理 VIRTIO_BLK_T_ZONE_OPEN 请求时，会尝试把 `sector` 地址所在 zone 的状态改为 VIRTIO_BLK_ZS_EOPEN。若无法完成该状态转换，请求**必须**以 VIRTIO_BLK_S_ZONE_INVALID_CMD `status` 完成。若在处理该请求时可用 zone 资源不足，则 zone 状态不变，请求**必须**以 `status` 字段中的 VIRTIO_BLK_S_ZONE_OPEN_RESOURCE 或 VIRTIO_BLK_S_ZONE_ACTIVE_RESOURCE 值完成。

设备处理 VIRTIO_BLK_T_ZONE_CLOSE 请求时，会尝试把 `sector` 地址所在 zone 的状态改为 VIRTIO_BLK_ZS_CLOSED。若无法完成该状态转换，请求**必须**以 `status` 字段中的 VIRTIO_BLK_S_ZONE_INVALID_CMD 值完成。

设备处理 VIRTIO_BLK_T_ZONE_FINISH 请求时，会尝试把 `sector` 地址所在 zone 的状态改为 VIRTIO_BLK_ZS_FULL。若无法完成该状态转换，zone 状态不变，请求**必须**以 `status` 字段中的 VIRTIO_BLK_S_ZONE_INVALID_CMD 值完成。

设备处理 VIRTIO_BLK_T_ZONE_RESET 请求时，会尝试把 `sector` 地址所在 zone 的状态改为 VIRTIO_BLK_ZS_EMPTY。若无法完成该状态转换，zone 状态不变，请求**必须**以 `status` 字段中的 VIRTIO_BLK_S_ZONE_INVALID_CMD 值完成。

设备处理 VIRTIO_BLK_T_ZONE_RESET_ALL 请求时，会把设备上所有处于 VIRTIO_BLK_ZS_IOPEN、VIRTIO_BLK_ZS_EOPEN、VIRTIO_BLK_ZS_CLOSED 和 VIRTIO_BLK_ZS_FULL 状态的顺序 zone 转换到 VIRTIO_BLK_ZS_EMPTY 状态。

收到发给处于 VIRTIO_BLK_ZS_EMPTY 或 VIRTIO_BLK_ZS_CLOSED 状态的 SWR zone 的 VIRTIO_BLK_T_ZONE_APPEND 请求或 VIRTIO_BLK_T_OUT 请求时，设备会先尝试把该 zone 转换到 VIRTIO_BLK_ZS_IOPEN 状态，然后再写数据。这一转换可能因设备上打开和/或活动 zone 资源不足而失败。这种情况下，请求**必须**以 `status` 中的 VIRTIO_BLK_S_ZONE_OPEN_RESOURCE 或 VIRTIO_BLK_S_ZONE_ACTIVE_RESOURCE 值完成。

如果 VIRTIO_BLK_T_ZONE_APPEND 请求中的 `sector` 字段不是某个 zone 的最低扇区，则该请求**应**以 `status` 中的 VIRTIO_BLK_S_ZONE_INVALID_CMD 值完成。

如果 VIRTIO_BLK_T_ZONE_APPEND 请求或 VIRTIO_BLK_T_OUT 请求的数据范围超出了该 zone 剩余的可写容量，该请求**应**以 `status` 中的 VIRTIO_BLK_S_ZONE_INVALID_CMD 值完成。

如果 VIRTIO_BLK_T_ZONE_APPEND 类型的请求以 VIRTIO_BLK_S_OK 状态完成，设备**必须**把 `virtio_blk_req_za` 中的 `append_sector` 字段设为写入该 zone 的数据的第一个扇区。

如果 VIRTIO_BLK_T_ZONE_APPEND 类型的请求以非 VIRTIO_BLK_S_OK 的状态完成，`virtio_blk_req_za` 中 `append_sector` 字段的值未定义。

如果某个 VIRTIO_BLK_T_ZONE_APPEND 请求的数据大小超出配置空间中的 `max_append_sectors` 值，那么：

- 若设备报告的 `max_append_sectors` 配置空间值为零，该请求**应**以
      VIRTIO_BLK_S_UNSUPP `status` 完成。

- 若设备报告的 `max_append_sectors` 配置空间值非零，该请求**应**以
      VIRTIO_BLK_S_ZONE_INVALID_CMD `status` 完成。

如果发给 SWR zone 的 VIRTIO_BLK_T_ZONE_APPEND 请求、VIRTIO_BLK_T_IN 请求或 VIRTIO_BLK_T_OUT 请求，其范围跨了不止一个 zone，该请求**应**以 `status` 字段中的 VIRTIO_BLK_S_ZONE_INVALID_CMD 值完成。

如果某个 VIRTIO_BLK_T_OUT 请求的 `sector` 值与 zone 的写指针对不齐，该请求**应**以 `status` 字段中的 VIRTIO_BLK_S_ZONE_UNALIGNED_WP 值完成。

为在隐式打开 zone 时避免资源相关错误，设备**可以**把处于 VIRTIO_BLK_ZS_IOPEN 状态的 zone 自动转换到 VIRTIO_BLK_ZS_CLOSED 状态。

所有发给 VIRTIO_BLK_ZS_RDONLY 状态 zone 的 VIRTIO_BLK_T_OUT 请求或 VIRTIO_BLK_T_ZONE_APPEND 请求，**应**以 VIRTIO_BLK_S_ZONE_INVALID_CMD `status` 完成。

所有发给 VIRTIO_BLK_ZS_OFFLINE 状态 zone 的请求，**应**以 `status` 字段中的 VIRTIO_BLK_S_ZONE_INVALID_CMD 值完成。

设备**必须**把从 zone 写指针位置到该 zone 最后一个扇区末尾之间读出的扇区视为未写数据。处理 VIRTIO_BLK_T_ZONE_FINISH 请求期间，写指针位置与该 zone 容量内最后一个扇区之间（含 zone 容量边界）的扇区，也视为未写数据。

当读请求的扇区范围内存在未写数据时，设备**必须**按下列方式之一处理：

1. 用设备专属的字节模式填充未写数据。该字节模式的配置、控制和报告
   超出本标准范围。这是推荐做法。

2. 让请求失败。视驱动实现而定，这可能使设备无法投入运行。

如果同时协商了 VIRTIO_BLK_F_ZONED 和 VIRTIO_BLK_F_SECURE_ERASE 特性，那么：

1. 设备配置空间中的 `secure_erase_sector_alignment` 字段**必须**是设备配置
   空间中所报告 `zone_sectors` 值的整数倍。

2. VIRTIO_BLK_T_SECURE_ERASE 请求中的数据大小**必须**是设备配置空间中
   `zone_sectors` 值的整数倍。

设备**必须**按处理 VIRTIO_BLK_T_ZONE_RESET 请求的同样方式来对待 VIRTIO_BLK_T_SECURE_ERASE 请求，作用范围是后者指定的 zone 范围。

(sec:device-types-block-device-device-operation-legacy-interface-device-operation)=
### 传统接口：设备操作

使用传统接口时，过渡设备和驱动**必须**按客户机的本机字节序来排列 struct virtio_blk_req 中的字段，而不是用小端序（不使用传统接口时才必须用小端序）。

使用传统接口时，过渡驱动**应当**忽略已用长度值。

::::{note}
过去有些设备会把描述符总长度、或设备可写缓冲区的总长度写在那里，哪怕实际只写了状态字节。
::::

`reserved` 字段以前叫 `ioprio`。`ioprio` 是对发往设备的请求相对优先级的提示：数字越大表示请求越重要。

```c
#define VIRTIO_BLK_T_FLUSH_OUT    5
```

VIRTIO_BLK_T_FLUSH_OUT 命令是 VIRTIO_BLK_T_FLUSH 的同义命令，驱动**必须**把它当作 VIRTIO_BLK_T_FLUSH 命令处理。

```c
#define VIRTIO_BLK_T_BARRIER     0x80000000
```

如果设备具有 VIRTIO_BLK_F_BARRIER 特性，最高位（VIRTIO_BLK_T_BARRIER）表示该请求起屏障作用：所有先前的请求**应当**在本请求之前完成，而所有后续请求**不应当**在本请求完成之前开始。

::::{note}
屏障不会刷新主机中底层后端设备的缓存，因此不能作为数据一致性的保证。
  只有 VIRTIO_BLK_T_FLUSH 请求才具备这个作用。
::::

有些较老的传统设备，在提供了 VIRTIO_BLK_F_FLUSH 但未协商的情况下，不会把已完成的写入提交到持久设备后端存储。为了绕过这个问题，驱动**可以**把 `writeback` 设为 0（如果可用），**或者**在每次写入完成后显式发一条刷新请求。

如果设备具有 VIRTIO_BLK_F_SCSI 特性，它还可以支持 SCSI 包命令请求。这类请求的形式如下：

```c
/* All fields are in guest's native endian. */
struct virtio_scsi_pc_req {
        u32 type;
        u32 ioprio;
        u64 sector;
        u8 cmd[];
        u8 data[][512];
#define SCSI_SENSE_BUFFERSIZE   96
        u8 sense[SCSI_SENSE_BUFFERSIZE];
        u32 errors;
        u32 data_len;
        u32 sense_len;
        u32 residual;
        u8 status;
};
```

请求类型也可以是 SCSI 包命令（VIRTIO_BLK_T_SCSI_CMD 或 VIRTIO_BLK_T_SCSI_CMD_OUT）。这两种类型等价，设备不区分：

```c
#define VIRTIO_BLK_T_SCSI_CMD     2
#define VIRTIO_BLK_T_SCSI_CMD_OUT 3
```

`cmd` 字段只在 SCSI 包命令请求中出现，表示要执行的命令。该字段**必须**放在一个单独的设备可读缓冲区中；命令长度可以由该缓冲区的长度推出。

注意，前三个字段（SCSI 包命令是前四个）总是设备可读的：`data` 视请求不同，可以是设备可读，也可以是设备可写。读或写的长度可以由请求缓冲区的总大小推出。

`sense` 只在 SCSI 包命令请求中出现，表示存放 SCSI 感知数据的缓冲区。

`data_len` 只在 SCSI 包命令请求中出现，该字段已废弃，驱动**应当**忽略。过去设备会把数据长度写在那里。

`sense_len` 只在 SCSI 包命令请求中出现，表示实际写入 `sense` 缓冲区的字节数。

`residual` 字段只在 SCSI 包命令请求中出现，表示残余大小，按“数据长度 - 实际传输字节数”计算。

(sec:device-types-block-device-legacy-interface-framing-requirements)=
### 传统接口：分帧要求

使用传统接口时，没有协商 VIRTIO_F_ANY_LAYOUT 的过渡驱动：

- **必须**用一个 8 字节描述符装 `type`、`reserved` 和 `sector`，
    紧接着用若干描述符装 `data`，最后再用一个单独的 1 字节描述符装 `status`。

- 对 SCSI 命令还有额外约束：`sense` **必须**放在一个单独的、大小为
    96 字节的设备可写描述符中，`errors`、`data_len`、`sense_len` 和
    `residual` **必须**放在一个单独的、设备可写的描述符中。

见 {numref}`{number} <sec:basic-facilities-of-a-virtio-device-virtqueues-message-framing>`。

[^fn1]: 与 {numref}`{number} <devicenormative:device-types-block-device-device-operation>` 一致，
        直写缓存可以广义地定义为：在报告写入完成之前就把写入提交到持久设备
        后端存储的缓存。例如带电池保护的写回缓存，按这个定义其实也算直写。

[^fn2]: 注意，这种情况下按
      {numref}`{number} <devicenormative:device-types-block-device-device-initialization>` 所述，
      设备也不会提供 VIRTIO_BLK_F_CONFIG_WCE。
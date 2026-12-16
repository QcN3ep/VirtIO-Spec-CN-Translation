(sec:device-types-file-system-device)=
# 文件系统设备

virtio 文件系统设备提供文件系统访问能力。设备可以直接管理一个文件系统，也可以充当远程文件系统的网关。设备内部如何访问文件，对上层是隐藏的，因此适用范围很广。

与 virtio block、SCSI 这类块级存储设备不同，virtio 文件系统设备提供的是文件级的数据访问。设备接口基于 Linux 的用户态文件系统（FUSE）协议，其中包含遍历文件系统、访问其中的文件和目录等请求。协议细节由 {ref}`FUSE <intro:fuse>` 规定。

设备扮演 FUSE 文件系统守护进程，驱动扮演挂载该文件系统的 FUSE 客户端。virtio 文件系统设备负责传输 FUSE 请求，其作用类似传统 FUSE 应用中的 /dev/fuse。

本节沿用 {ref}`FUSE <intro:fuse>` 中的定义。

(sec:device-types-file-system-device-device-id)=
## 设备 ID

  26

(sec:device-types-file-system-device-virtqueues)=
## virtqueue

0
: hiprio

1
: notification queue

2... n
: request queues

只有设置了 VIRTIO_FS_F_NOTIFICATION，通知队列才存在。

(sec:device-types-file-system-device-feature-bits)=
## 特性位

VIRTIO_FS_F_NOTIFICATION (0)
: 设备支持 FUSE notify 消息。通知队列是 1 号 virtqueue。

(sec:device-types-file-system-device-device-configuration-layout)=
## 设备配置布局

```c
struct virtio_fs_config {
        char tag[36];
        le32 num_request_queues;
        le32 notify_buf_size;
};
```

`tag` 和 `num_request_queues` 字段始终可用。`notify_buf_size` 字段只有在设置了 VIRTIO_FS_F_NOTIFICATION 时才可用。

`tag`
: 该文件系统关联的名称。tag 采用 UTF-8 编码；若短于可用空间，
      用 NUL 字节补齐。如果编码后的字节正好占满整个字段，则该字段末尾
      不带 NUL 终止符。

`num_request_queues`
: 设备提供的请求 virtqueue 总数。各 virtqueue 功能相同，
      在它们之上放入的请求之间没有顺序保证。使用多个队列
      是为了提升性能。

`notify_buf_size`
: 通知队列中每个缓冲区所需的最小字节数。

(drivernormative:device-types-file-system-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-driver-normative
```
### 驱动要求：设备配置布局

驱动**不得**写设备配置字段。

驱动**可以**使用 1 到 `num_request_queues` 个请求 virtqueue。

(devicenormative:device-types-file-system-device-device-configuration-layout)=
```{rst-class} virtio-normative virtio-device-normative
```
### 设备要求：设备配置布局

设备**必须**把 `num_request_queues` 设为 1 或更大。

设备**必须**把 `notify_buf_size` 设得足够大，能容纳该设备发出的任何 FUSE notify 消息。

(device-types-file-system-device-device-initialization)=
## 设备初始化

驱动初始化时先发现设备的各个 virtqueue。

如果设置了 VIRTIO_FS_F_NOTIFICATION，驱动要在通知队列中放入缓冲区，用于接收 FUSE notify 消息。

FUSE 会话通过在某个请求 virtqueue 上发送一条 FUSE\_INIT 请求来启动，该请求的格式由 FUSE 协议规定。所有 virtqueue 访问的都是同一个 FUSE 会话，因此不论有多少个可用 virtqueue，都只需要一条 FUSE\_INIT 请求。

(sec:device-types-file-system-device-device-operation)=
## 设备操作

设备操作就是驱动各个 virtqueue，以完成文件系统访问。

FUSE 请求类型分以下几种：

- 普通请求由驱动放到请求队列上，由设备取用。

- 高优先级请求（FUSE\_INTERRUPT、FUSE\_FORGET 和
        FUSE\_BATCH\_FORGET）由驱动放到 hiprio 队列上，
        这样即使请求队列已满，设备也能处理它们。

如果设置了 VIRTIO_FS_F_NOTIFICATION，FUSE notify 消息从通知队列上接收。

(sec:device-types-file-system-device-device-operation-device-operation-request-queues)=
### 设备操作：请求队列

驱动把普通请求放进任意一个请求队列。高优先级请求不放在请求队列上。设备可以按任意顺序处理请求。如果请求之间存在先后依赖，驱动要负责保证顺序：只有当前置请求被用完之后，才把依赖它的请求置为可用。

请求的格式如下，字节序由驱动在会话初始化所用的 FUSE\_INIT 请求中选择，详见下文：

```c
struct virtio_fs_req {
        // Device-readable part
        struct fuse_in_header in;
        u8 datain[];

        // Device-writable part
        struct fuse_out_header out;
        u8 dataout[];
};
```

注意，“in” 和 “out” 沿用 FUSE 中的含义，并不表示数据在 VIRTIO 下的传输方向。“in” 指请求的输入，“out” 指请求处理后的输出。

`in` 是所有类型 FUSE 请求共用的头部。

`datain` 是请求专属的数据（如果有）。它与 FUSE 守护进程从 /dev/fuse 设备读到的数据相同。

`out` 是所有类型 FUSE 请求共用的完成头部。

`dataout` 是请求专属的数据（如果有）。它与 FUSE 守护进程写入 /dev/fuse 设备的数据相同。

例如，一条 FUSE\_READ 请求的完整布局如下：

```c
struct virtio_fs_read_req {
        // Device-readable part
        struct fuse_in_header in;
        union {
                struct fuse_read_in readin;
                u8 datain[sizeof(struct fuse_read_in)];
        };

        // Device-writable part
        struct fuse_out_header out;
        u8 dataout[out.len - sizeof(struct fuse_out_header)];
};
```

{ref}`FUSE <intro:fuse>` 中记录的 FUSE 协议规定了请求类型及其内容。

FUSE 协议会话的字节序可以这样判断：查看驱动发给设备的 FUSE\_INIT 请求中 uint32\_t 类型的 `in.opcode` 字段。设备据此确定会话是小端还是大端。下一条 FUSE\_INIT 消息会终止当前会话，并以新的字节序开启一个新会话。

(sec:device-types-file-system-device-device-operation-device-operation-high-priority-queue)=
### 设备操作：高优先级队列

hiprio 队列的请求格式与请求队列相同，但其中只放 FUSE\_INTERRUPT、FUSE\_FORGET 和 FUSE\_BATCH\_FORGET 请求。

中断请求和遗忘请求的优先级高于普通请求。把这类请求单独放在 hiprio 队列上，是为了保证即使所有请求队列都满了，它们也能送达。

(devicenormative:device-types-file-system-device-device-operation-device-operation-high-priority-queue)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：高优先级队列

设备**不得**因为普通请求队列上有活动就暂停处理 hiprio 队列。

设备**可以**在处理 hiprio 队列的同时并行处理请求队列。

(drivernormative:device-types-file-system-device-device-operation-device-operation-high-priority-queue)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：高优先级队列

FUSE\_INTERRUPT、FUSE\_FORGET 和 FUSE\_BATCH\_FORGET 请求，驱动**必须**只提交到 hiprio 队列上。

驱动**不得**把普通请求提交到 hiprio 队列。

驱动**必须**预期请求队列会与 hiprio 队列并行处理。

(sec:device-types-file-system-device-device-operation-device-operation-notification-queue)=
### 设备操作：通知队列

驱动在通知队列中放好缓冲区，设备用这些缓冲区发出 FUSE notify 消息。通知队列缓冲区的布局如下：

```c
struct virtio_fs_notify {
        // Device-writable part
        struct fuse_out_header out_hdr;
        char outarg[notify_buf_size - sizeof(struct fuse_out_header)];
};
```

`outarg` 存放 FUSE notify 消息的载荷，内容取决于通知类型。

如果驱动补充通知队列缓冲区的速度跟不上设备发 FUSE notify 消息的速度，队列终会变空。队列空时怎么处理，取决于 FUSE notify 消息的类型。目前支持以下类型：

- FUSE\_NOTIFY\_LOCK 消息要等有缓冲区空出来之后再投递。设备对锁请求的资源是有限的，资源耗尽时新的锁请求会以 ENOLCK 失败。

(drivernormative:device-types-file-system-device-device-operation-device-operation-notification-queue)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：通知队列

驱动提供的缓冲区**必须**至少为 `notify_buf_size` 字节。

驱动**应当**足够快地补充通知队列缓冲区，保证始终至少有一个可用缓冲区。

(sec:device-types-file-system-device-device-operation-device-operation-dax-window)=
### 设备操作：DAX 窗口

FUSE\_READ 和 FUSE\_WRITE 请求在驱动提供的缓冲区与设备之间搬运文件内容。如果不想搬运数据，设备可以把文件内容映射进 DAX 窗口这块共享内存区域，驱动随后直接在设备拥有的内存里访问文件内容，不必再传输数据。

DAX 窗口是访问文件内容的另一种机制。FUSE\_READ/FUSE\_WRITE 请求和 DAX 窗口访问可以同时进行。设备提供 DAX 窗口是可选的，驱动使用 DAX 窗口也是可选的。

共享内存区域 ID 0 称为 DAX 窗口。驱动以回写缓存的方式映射这块共享内存区域，就像对待普通内存一样。除非该范围上存在映射，否则 DAX 窗口中的内容是未定义的。

驱动用 FUSE\_SETUPMAPPING 请求把一段文件范围映射进 DAX 窗口。FUSE\_SETUPMAPPING 和 FUSE\_REMOVEMAPPING 请求的对齐要求，在 FUSE\_INIT 协商期间告知。

FUSE\_SETUPMAPPING 请求与已有映射完全重合时，旧映射被替换。映射与已有映射部分重合时，旧映射被拆成一到两个更小的映射。映射被部分解除时，也同样拆成一到两个更小的映射。

建立新映射或拆分已有映射都要消耗资源。设备资源耗尽时，FUSE\_SETUPMAPPING 请求会失败，直到经 FUSE\_REMOVEMAPPING 释放出资源才恢复。

FUSE\_SETUPMAPPING 成功完成之后，就可以在 DAX 窗口中、由驱动在请求里给出的偏移处访问这段文件范围。映射通过 FUSE\_REMOVEMAPPING 请求移除。

只有驱动在写入之后发出、由设备使用的 FUSE\_FSYNC 请求完成，才能保证数据已经持久化。

(devicenormative:device-types-file-system-device-device-operation-device-operation-dax-window)=
```{rst-class} virtio-normative virtio-device-normative
```
#### 设备要求：设备操作：DAX 窗口

设备**可以**提供 DAX 窗口，以内存映射方式访问文件内容。若提供，DAX 窗口**必须**是共享内存区域 ID 0。

无论是否使用 DAX 窗口，设备都**必须**支持 FUSE\_READ 和 FUSE\_WRITE 请求。

设备**必须**允许映射与 DAX 窗口内已有映射完全或部分重合。

对于超出 DAX 窗口末端的映射，设备**必须**拒绝。

(drivernormative:device-types-file-system-device-device-operation-device-operation-dax-window)=
```{rst-class} virtio-normative virtio-driver-normative
```
#### 驱动要求：设备操作：DAX 窗口

驱动**应当**做好共享内存区域 ID 0 不存在的准备，此时退回使用 FUSE\_READ 和 FUSE\_WRITE 请求。

驱动**可以**同时使用 FUSE\_READ/FUSE\_WRITE 请求和 DAX 窗口来访问文件内容。

驱动**不得**访问 DAX 窗口中尚未映射的部分。

(sec:device-types-file-system-device-security-considerations)=
### 安全考虑

设备所提供的文件系统中，文件归属于一个或多个 POSIX 用户 ID 和组 ID。设备没有办法可靠地区分通过驱动发起请求的用户，因此只能接受驱动给出的 POSIX 用户 ID 和组 ID，安全性由驱动而不是设备来保证。不过设备也可以实现 POSIX 用户 ID、组 ID 的映射或白名单，以约束驱动所能拥有的属主和访问权限。

文件中若含有特殊文件（例如设备节点和 setuid 可执行文件），就会带来安全问题。这些属性由文件类型和模式决定，在驱动创建新文件时设定，也可能在之后被修改。当文件系统与其他机器共享时，这些特殊文件就成了风险点：恶意机器放入一个 setuid 可执行文件或设备节点，其他机器上的非特权用户就可能借助这个共享文件系统提升权限。有些操作系统可以用忽略特殊文件的挂载选项来规避。设备也可以对特殊文件加以限制，直接拒绝创建。

当设备把文件系统共享给多台机器时，符号链接竞争、耗尽文件系统容量、覆盖或删除他人文件等问题都需要考虑。这些在多用户操作系统中由来已久，virtio-fs 同样躲不开。通常的做法是在文件系统管理层面上处理：只向彼此信任的用户提供共享访问。

多台机器共享同一个文件系统时，还容易受到计时侧信道攻击。通过测量访问文件内容或文件系统元数据的时延，可以推断其他机器是否访问过同样的信息：时延短说明这份信息因先前的访问而被缓存过。这可能泄露敏感信息，例如某条代码路径是否被执行。DAX 窗口直接访问文件内容，自然容易成为这类攻击的目标；传统 FUSE 请求同样可能被利用。最稳妥的做法是不要在互不信任的机器之间共享文件系统。

(sec:device-types-file-system-device-live-migration-considerations)=
### 热迁移注意事项

驱动被迁移到新设备上时，需要顾及 FUSE 会话及其状态。FUSE inode 编号（又称 nodeid）和 fh 值必须保持连续，驱动才能不中断地继续工作。

热迁移期间，可以维持 FUSE 会话不变：或者把状态搬过去，或者把新设备上的请求重定向到状态所在的旧设备。具体怎么做取决于实现，在设备接口层面是看不到的。

必须保留 FUSE\_INIT 协商出的版本和特性信息，这样在热迁移前后，驱动看到的 FUSE 协议特性不会发生变化。FUSE\_INIT 信息属于热迁移时需要转移的 FUSE 会话状态的一部分。
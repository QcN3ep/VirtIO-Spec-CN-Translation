# 修订历史

## 自 1.2 版以来的更改

::::{list-table}
:class: virtio-changelog
:header-rows: 1

* - **修订版本**
  - **日期**
  - **编辑**
  - **更改内容**
* - 44eb958fbd78
  - 19 Apr 2022
  - Cornelia Huck
  - 回退“iommu: 将 offered 改为 negotiated”

    回退提交 `071d283887352e5353e3d212fbd672861b1e550b` 所做的更改。

    这一更改还需要更多讨论，并经过正式投票。

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 02105f0bf900
  - 19 Apr 2022
  - Michael S. Tsirkin
  - packed-ring: 修复若干拼写错误

    VIRTQ_DESC_F_INDIRECT 标志有几处名称有误。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - a987975583fd
  - 20 Apr 2022
  - Michael S. Tsirkin
  - packed-ring.tex: 链接一致性声明

    将一致性声明链接到一致性章节中。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 81a54ad91fdb
  - 20 Apr 2022
  - Michael S. Tsirkin
  - content.tex: 删除 `\field` 后的空格

    应始终写作 `\field{foo}`。写成 `\field {foo}` 会使 latexdiff 解析出错。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 7c5cbf957b1b
  - 20 Apr 2022
  - Michael S. Tsirkin
  - fixupdiff: 转义脱字符

    自以下提交起，代码清单中出现了未转义的脱字符。

    ```text
    commit 1e30753d53d222fbe955f0643583d756105d557e
    Author: Jan Kiszka <jan.kiszka@siemens.com>
    Date:   Fri Oct 11 13:43:41 2019 +0200

        试图在这里转义脱字符，只会在输出中留下反斜杠。

        Signed-off-by: Jan Kiszka <jan.kiszka@siemens.com>
        Signed-off-by: Michael S. Tsirkin <mst@redhat.com>
    ```

    现在用 `\textbackslash` 转义脱字符。如果已经转义过（例如与旧源码比较得到的差异），则不再重复转义。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 5da7c1414e7e
  - 13 Jun 2022
  - Stefan Hajnoczi
  - virtio-blk: 说明 capacity 字段可以发生变化

    块设备可以在运行期间改变大小。设备会发送配置变更通知，驱动据此检测到该字段已经发生变化。现将这一行为写入规范；Linux 和 QEMU 自 2011 年起就已实现该行为。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/136>

    Signed-off-by: Stefan Hajnoczi \<stefanha@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - ad2e1674bb69
  - 13 Jun 2022
  - Laura Loghin
  - vsock: 补充头部字段 `len` 的说明

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/137>

    Reviewed-by: Stefano Garzarella \<sgarzare@redhat.com\>

    Signed-off-by: Laura Loghin \<lauralg@amazon.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - fca015771bc9
  - 13 Jun 2022
  - Xuan Zhuo
  - virtio-net: 支持复位队列

    virtqueue 复位机制允许单独复位某个队列。

    然而，当 virtio-net 在多队列模式下进行流量引导时，如果目标队列正在复位，目前尚未定义应如何处理。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/138>

    Reviewed-by: Jason Wang \<jasowang@redhat.com\>

    Signed-off-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 6328f51e21b5
  - 24 Jun 2022
  - Yuri Benditovich
  - virtio-net: 定义客户机 USO 特性

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/120>

    补充从设备发往驱动的大型 UDP 报文的定义。

    Signed-off-by: Yuri Benditovich \<yuri.benditovich@daynix.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 49ff7805924c
  - 24 Jun 2022
  - Anton Yakovlev
  - virtio-snd: 添加对音频控制的支持

    本补丁通过添加音频控制支持，扩展了 virtio 声音设备规范。音频控制可用于设置音量、将音频信号静音或取消静音、切换虚拟声音设备的不同模式或状态等。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/107>

    Signed-off-by: Anton Yakovlev \<anton.yakovlev@opensynergy.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 4d9068effa81
  - 11 Jul 2022
  - Alvaro Karsz
  - 引入 virtio 网络设备通知合并特性。

    通过控制 virtqueue 设置网络设备的通知合并参数。为此新增了控制类 `VIRTIO_NET_CTRL_NOTF_COAL`。

    该类提供 2 个命令。

    - `VIRTIO_NET_CTRL_NOTF_COAL_TX_SET` 要求网络设备更改 `tx_usecs` 和 `tx_max_packets` 参数。
      - `tx_usecs` 表示延迟 TX 通知的最大微秒数。
      - `tx_max_packets` 表示发出 TX 通知前最多发送的报文数。

    - `VIRTIO_NET_CTRL_NOTF_COAL_RX_SET` 要求网络设备更改 `rx_usecs` 和 `rx_max_packets` 参数。
      - `rx_usecs` 表示延迟 RX 通知的最大微秒数。
      - `rx_max_packets` 表示发出 RX 通知前最多接收的报文数。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/141>

    Reviewed-by: Jason Wang \<jasowang@redhat.com\>

    Signed-off-by: Alvaro Karsz \<alvaro.karsz@solid-run.com\>

    [CH：修正了提交信息]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 685a46bd33dd
  - 20 Jul 2022
  - Cornelia Huck
  - 合并分支 'virtio-1.3'

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - abbe8afda8db
  - 03 Aug 2022
  - Lei He
  - virtio-crypto: 引入 akcipher 服务

    引入 akcipher（非对称密钥密码）服务类型、多种非对称算法及相关信息：
      - RSA（填充算法、ASN.1 模式定义）
      - ECDSA（ECC 算法）

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/129>

    Signed-off-by: zhenwei pi \<pizhenwei@bytedance.com\>

    Signed-off-by: Lei He \<helei.sig11@bytedance.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 26ed30ccb049
  - 03 Aug 2022
  - Stefano Garzarella
  - virtio-vsock: 添加 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM 特性位

    起初 virtio-vsock 只支持 stream 类型，因此当时没有对应的特性位。后来我们加入了 seqpacket 类型，未来还可能有其他类型（例如 datagram）。

    seqpacket 是 stream 的扩展，因此可能会被隐含地认为：只要支持 seqpacket，也就支持 stream；但对于其他类型，这种推断未必成立。

    正如 [\[1\]](http://markmail.org/message/2s3qd74drgjxkvte) 中所讨论的，最好新增 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM 特性位，以避免这种隐含关系。

    我们还应当添加规范性章节，更明确地定义协商或不协商 VIRTIO_VSOCK_F_NO_IMPLIED_STREAM 时的行为。

    \[1\] <http://markmail.org/message/2s3qd74drgjxkvte>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/142>

    Suggested-by: Michael S. Tsirkin \<mst@redhat.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Stefano Garzarella \<sgarzare@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - a7251b0cb4d9
  - 14 Nov 2022
  - Hrishivarya Bhageeradhan
  - content: 为摄像头设备预留设备 ID 43

    virtio-camera 设备可以传输摄像头视频流，并能更改控制项和格式、获取摄像头抓拍的画面。本补丁为 virtio-camera 预留下一个可用的设备 ID。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/148>

    Signed-off-by: Hrishivarya Bhageeradhan \<hrishivarya.bhageeradhan@opensynergy.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - b4e8efa0fa6c
  - 05 Dec 2022
  - Dmitry Fomichev
  - virtio-blk: 添加分区块设备规范

    为 virtio 引入对分区块设备（ZBD）的支持。

    与常见块设备相比，分区块设备（ZBD）通过将设备的整个 LBA 空间划分为远大于 LBA 大小的块区域，力求获得更好的容量、延迟和/或成本特性。这些区域称为 zone，只能按顺序写入。有关 ZBD 的更多详情，请参阅

    <https://zonedstorage.io/docs/introduction/zoned-storage>。

    目前形式的 virtio 块设备协议（virtio-blk）并不感知 ZBD，但它允许驱动成功扫描 virtio 块设备所提供的主机管理型驱动器。结果，virtio 驱动会把该主机管理型驱动器识别为普通的非分区驱动器，而它在最常见的写入负载下会出错。主机感知型 ZBD 目前可以使用，但由于驱动只能将其视为非分区块设备，性能可能并非最优。

    为此，需要扩展 virtio-blk 协议，使其具备相应能力：将 ZBD 在设备侧的 zone 特性传递给驱动，并支持 ZBD 专用命令——Report Zones、四种 zone 操作（Open、Close、Finish 和 Reset）以及（可选的）Zone Append。所提议的标准扩展旨在定义这些新功能。

    本补丁以支持 ZBD 所需的最低要求集扩展了 virtio 规范中的 virtio-blk 章节。由此得到的设备模型是 ZAC/ZBC 与 ZNS 标准文档所定义模型的子集。所包含的功能与 Linux 内核块层现有的 ZBD 支持保持一致，应足以处理当前市场上的主机管理型和主机感知型 HDD，以及提交本补丁时正在进入市场的 ZNS SSD。

    感谢以下人员在补丁初版迭代过程中提供的有益反馈和建议。

    Damien Le Moal \<damien.lemoal@opensource.wdc.com\>
    Matias Bjørling \<Matias.Bjorling@wdc.com\>
    Niklas Cassel \<Niklas.Cassel@wdc.com\>
    Hans Holmberg \<Hans.Holmberg@wdc.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/143>

    Signed-off-by: Dmitry Fomichev \<dmitry.fomichev@wdc.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>

    Reviewed-by: Damien Le Moal \<damien.lemoal@opensource.wdc.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 985bbf397db4
  - 07 Dec 2022
  - Xuan Zhuo
  - content: 为 ISM 设备预留设备 ID 44

    virtio-ism 设备支持在同一主机上的不同客户机之间共享内存。客户机从 ism 设备获得的内存可同时与多个对等方共享。这种共享关系可以动态创建和释放。

    从设备获得的共享内存被划分为多个用于共享的 ism 区域。ISM 设备提供一种机制，用于将内容更新事件通知给其他 ism 区域的引用者。

    本补丁为 virtio-ism 预留下一个可用的设备 ID。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/150>

    Signed-off-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Signed-off-by: Jiang Liu \<gerry@linux.alibaba.com\>

    Signed-off-by: Dust Li \<dust.li@linux.alibaba.com\>

    Signed-off-by: Tony Lu \<tonylu@linux.alibaba.com\>

    Signed-off-by: Helin Guo \<helinguo@linux.alibaba.com\>

    Signed-off-by: Hans Zhang \<hans@linux.alibaba.com\>

    Signed-off-by: He Rongguang \<herongguang@linux.alibaba.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - f2b28698a28a
  - 30 Jan 2023
  - Parav Pandit
  - virtio-net: 将网络设备规范维护在独立目录中

    将 virtio 网络设备规范移至独立文件，做法与近期的 virtio 设备一致。同时，将该设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 81694cddc4c1
  - 30 Jan 2023
  - Parav Pandit
  - virtio-net: 修正拼写错误

    修正 virtio 网络设备规范中的两处拼写错误。

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 335342f5cd88
  - 30 Jan 2023
  - Parav Pandit
  - virtio-blk: 将块设备规范维护在独立目录中

    将 virtio 块设备规范移至独立文件，做法与近期的 virtio 设备一致。同时，将该设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - d3d06187eabb
  - 30 Jan 2023
  - Parav Pandit
  - virtio-console: 将控制台设备规范维护在独立目录中

    将 virtio 控制台设备规范移至独立文件，做法与近期的 virtio 设备一致。同时，将该设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - c71e88e86d35
  - 30 Jan 2023
  - Parav Pandit
  - virtio-entropy: 将熵设备规范维护在独立目录中

    将 virtio 熵设备规范移至独立文件，做法与近期的 virtio 设备一致。同时，将该设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - c06f3b670dd6
  - 30 Jan 2023
  - Parav Pandit
  - virtio-balloon: 将内存气球设备规范维护在独立目录中

    将 virtio 内存气球设备规范移至独立文件，做法与近期的 virtio 设备一致。同时，将该设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - d404f1c4e886
  - 30 Jan 2023
  - Parav Pandit
  - virtio-scsi: 将 SCSI 主机设备规范维护在独立目录中

    将 virtio SCSI 主机设备规范移至独立文件，做法与近期的 virtio 设备一致。同时，将该设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 442bb643a9ad
  - 30 Jan 2023
  - Parav Pandit
  - virtio-gpu: 将 GPU 设备规范维护在独立目录中

    将 virtio GPU 设备规范移至独立文件，做法与近期的 virtio 设备一致。同时，将该设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - c9686f241819
  - 30 Jan 2023
  - Parav Pandit
  - virtio-input: 将输入设备规范维护在独立目录中

    将 virtio 输入设备规范移至独立文件，做法与近期的 virtio 设备一致。同时，将该设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 8463bba27c79
  - 30 Jan 2023
  - Parav Pandit
  - virtio-crypto: 将加密设备规范维护在独立目录中

    将 virtio 加密设备规范移至独立文件，做法与近期的 virtio 设备一致。同时，将该设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 828754b98e3b
  - 30 Jan 2023
  - Parav Pandit
  - virtio-vsock: 将套接字设备规范维护在独立目录中

    将设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Stefano Garzarella \<sgarzare@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 8632f80e251f
  - 30 Jan 2023
  - Parav Pandit
  - virtio-fs: 将文件系统设备规范维护在独立目录中

    将设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - b067de47a506
  - 30 Jan 2023
  - Parav Pandit
  - virtio-rpmb: 将 RPMB 设备规范维护在独立目录中

    将设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - b1cf73e96173
  - 30 Jan 2023
  - Parav Pandit
  - virtio-iommu: 将 IOMMU 设备规范维护在独立目录中

    将设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 6813e3cc271e
  - 30 Jan 2023
  - Parav Pandit
  - virtio-sound: 将声音设备规范维护在独立目录中

    将设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 5042a5031502
  - 30 Jan 2023
  - Parav Pandit
  - virtio-mem: 将内存设备规范维护在独立目录中

    将设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 00b9935238bf
  - 30 Jan 2023
  - Parav Pandit
  - virtio-i2c: 将 I2C 设备规范维护在独立目录中

    将设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 674489b191ab
  - 30 Jan 2023
  - Parav Pandit
  - virtio-scmi: 将 SCMI 设备规范维护在独立目录中

    将设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 6c9c04d2bf5e
  - 30 Jan 2023
  - Parav Pandit
  - virtio-gpio: 将 GPIO 设备规范维护在独立目录中

    将设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - d04d253b1055
  - 30 Jan 2023
  - Parav Pandit
  - virtio-pmem: 将持久内存设备规范维护在独立目录中

    将设备规范及其驱动和设备一致性要求放入独立目录，使设备规范自成一体。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/153>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - b1fb6b62495f
  - 02 Feb 2023
  - Parav Pandit
  - virtio-net: 阐明 VLAN 过滤表配置

    正如邮件讨论串 [\[1\]](https://lists.oasis-open.org/archives/virtio-dev/202301/msg00210.html) 中所述，VLAN 过滤命令的过滤行为尚不明确。

    因此，补充其命令说明和设备要求。

    \[1\] <https://lists.oasis-open.org/archives/virtio-dev/202301/msg00210.html>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/147>

    Suggested-by: Si-Wei Liu \<si-wei.liu@oracle.com\>

    Reviewed-by: Si-Wei Liu \<si-wei.liu@oracle.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 53b0cb13169c
  - 02 Feb 2023
  - Parav Pandit
  - virtio-net: 避免设备配置说明引起混淆

    Fixes 标签所指提交中新增的文本在 VLAN 过滤描述的语境下既冗余又令人困惑。

    因此，按照 [\[1\]](https://lists.oasis-open.org/archives/virtio-dev/202301/msg00282.html) 和 [\[2\]](https://lists.oasis-open.org/archives/virtio-dev/202301/msg00286.html) 中的讨论结果，将其删除。

    \[1\] <https://lists.oasis-open.org/archives/virtio-dev/202301/msg00282.html>

    \[2\] <https://lists.oasis-open.org/archives/virtio-dev/202301/msg00286.html>

    Fixes: 296303444f6b ("virtio-net: Clarify VLAN filter table configuration")

    Suggested-by: Halil Pasic \<pasic@linux.ibm.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    [CH：已作为编辑性更改应用]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 3b9b6acb0936
  - 09 Feb 2023
  - Michael S. Tsirkin
  - audio->sound

    规范将该设备称为“sound device”。让设备 ID 一节中的名称与之保持一致。

    MST: 已作为编辑性更改应用。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Cornelia Huck \<cohuck@redhat.com\>
* - 0ce03bc6995a
  - 14 Feb 2023
  - Parav Pandit
  - virtio-net: 避免网卡与设备的混淆

    在历史上，virtio 网络设备曾被记述为以太网卡（Ethernet card）。业界中的现代网卡可能包含一个或多个端口，以及一个或多个 PCI 功能。然而，virtio 网络设备通常只是单链路/单端口的网络接口控制器。

    因此，应避免使用容易混淆的术语 'card'，并让规范沿用广泛使用的术语 'device'，该术语适用于所有 virtio 设备类型。

    将 'card' 替换为 'network interface controller'。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/154>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - be2ce1ee17e0
  - 15 Feb 2023
  - Parav Pandit
  - content.tex: 修正驱动通知标签

    驱动通知章节位于“Virtio 设备的基本设施”之下。然而，其标签却放在“Virtqueue”章节之下。

    修正标签引用。

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    [CH：作为编辑性更新推送]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 2ea4627093fb
  - 20 Feb 2023
  - Alvaro Karsz
  - virtio-net: 提及 VIRTIO_NET_F_HASH_REPORT 对 VIRTIO_NET_F_CTRL_VQ 的依赖

    如果协商了 VIRTIO_NET_F_HASH_REPORT 特性，驱动可以发送 VIRTIO_NET_CTRL_MQ_HASH_CONFIG 命令，因此还应协商控制 virtqueue 特性位。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/158>

    Signed-off-by: Alvaro Karsz \<alvaro.karsz@solid-run.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 73ce5bb02003
  - 01 Mar 2023
  - Alvaro Karsz
  - virtio-net: 修复并更新 VIRTIO_NET_F_NOTF_COAL 特性

    本补丁对通知合并特性做了多项改进，包括：

    - 将 virtio_net_ctrl_coal_tx 和 virtio_net_ctrl_coal_rx 合并为单个结构体 virtio_net_ctrl_coal，因为二者完全相同。

    - 强调这些合并命令是尽力而为的。

    - 规定发生变更时，合并操作在传递通知方面的行为。

    - 说明这些命令应适用于所有接收/发送 virtqueue。

    - 说明每个接收/发送 virtqueue 都应统计自己的报文数量。

    - 新增一段引言，解释整个合并操作。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/159>

    Signed-off-by: Alvaro Karsz \<alvaro.karsz@solid-run.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 3508347769af
  - 01 Mar 2023
  - Parav Pandit
  - virtio-net: 改进引言说明

    virtio 网络设备的控制 virtqueue 除了用于高级流量引导，还可以动态更改已初始化设备的多项功能。

    因此，更新引言中几处关于控制 virtqueue 的说明，并添加指向详细说明的链接。

    同时更新引言章节，更好地描述接收和发送 virtqueue。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/156>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 91a469991433
  - 10 Mar 2023
  - Parav Pandit
  - transport-pci: 将 PCI 传输拆分为独立文件

    将 PCI 传输规范放入独立文件，以便更好地维护。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/157>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 9e88ba9c47d0
  - 10 Mar 2023
  - Parav Pandit
  - transport-mmio: 将 MMIO 传输拆分为独立文件

    将 MMIO 传输规范放入独立文件，以便更好地维护。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/157>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 0af264f9d4ea
  - 10 Mar 2023
  - Parav Pandit
  - transport-ccw: 将通道 I/O 传输拆分为独立文件

    将通道 I/O 传输规范放入独立文件，以便更好地维护。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/157>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - deb0aa0c7faa
  - 10 Mar 2023
  - Parav Pandit
  - transport-pci: 修正拼写和空白

    既然现在已拆分为单独的文件，就借此修正已报告的拼写错误。

    同时，移除行尾空白字符。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/157>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - ca97719ea35e
  - 10 Mar 2023
  - Parav Pandit
  - transport-mmio: 修正拼写和空白

    既然现在已拆分为单独的文件，就借此修正已报告的拼写错误。

    同时，移除行尾空白字符。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/157>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 8797f4d4e410
  - 10 Mar 2023
  - Parav Pandit
  - transport-ccw: 修正拼写和空白

    既然现在已拆分为单独的文件，就借此修正已报告的拼写错误。

    同时，移除多余的空白字符。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/157>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - d3f832b6605d
  - 15 Mar 2023
  - Parav Pandit
  - virtio-net: 说明设备配置字段为只读

    设备配置字段是只读的。避免在多个字段中重复这一说明。

    改为只说明一次，并将其写入驱动要求章节。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/161>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 115ceb97f813
  - 15 Mar 2023
  - Parav Pandit
  - virtio-net: 在说明之前定义配置字段

    目前，virtio_net_config 结构体的某些字段在该结构体引入之前就已定义，另一些字段则在引入之后才定义。更好的做法是先定义配置布局，再逐一说明所有字段。

    设备配置字段在本节中进行说明。按照补丁 [\[1\]](https://lists.oasis-open.org/archives/virtio-dev/202302/msg00004.html) 中的建议，将措辞从“列出”改为“说明”。

    \[1\] <https://lists.oasis-open.org/archives/virtio-dev/202302/msg00004.html>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/161>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 2d1d8dfa3474
  - 15 Mar 2023
  - Parav Pandit
  - virtio-net: 修正 virtqueue 的拼写错误

    将 virtqueus 更正为 virtqueues。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Jiri Pirko \<jiri@nvidia.com\>

    [CH：作为编辑性更新推送]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 2d5495083c12
  - 15 Mar 2023
  - Parav Pandit
  - transport-pci: 删除重复的单词 structure

    删除重复的单词 structure。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Halil Pasic \<pasic@linux.ibm.com\>

    Reviewed-by: Jiri Pirko \<jiri@nvidia.com\>

    [CH：作为编辑性更新推送]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - f6fe1647aab6
  - 15 Mar 2023
  - Michael S. Tsirkin
  - makediff: 使其可用于全新的检出

    首次检出我们的仓库时，latexdiff 子模块尚未初始化。现向 update 命令传入 --init 来初始化它。如果该子模块已经初始化，这样做似乎也不会造成问题。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Acked-by: Cornelia Huck \<cohuck@redhat.com\>

    Tested-by: Parav Pandit \<parav@nvidia.com\>
* - b0414098602f
  - 15 Mar 2023
  - Parav Pandit
  - virtio-blk: 在定义各字段之前定义设备配置布局

    在说明各个字段之前，先定义设备配置布局结构体。

    这是一处编辑性修改。

    Suggested-by: Cornelia Huck \<cohuck@redhat.com\>

    Reviewed-by: Max Gurtovoy \<mgurtovoy@nvidia.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>
* - 380ed02bdb88
  - 04 Apr 2023
  - Parav Pandit
  - transport-pci: 删除文件末尾的空行

    删除文件末尾的空行。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>
* - 1ed0754c6134
  - 11 Apr 2023
  - Heng Qi
  - virtio-net: 支持按 virtqueue 进行合并调节

    目前，合并参数是针对所有发送和接收 virtqueue 统一分组的。本补丁支持设置或获取指定 virtqueue 的参数，该功能的一个典型应用是 netdim [\[1\]](https://docs.kernel.org/networking/net_dim.html)。

    当各个 virtqueue 之间的流量不均衡时，例如一个 virtqueue 很忙而另一个空闲，以 virtqueue 为粒度控制合并参数将非常有用。

    \[1\] <https://docs.kernel.org/networking/net_dim.html>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/166>

    Signed-off-by: Heng Qi \<hengqi@linux.alibaba.com\>

    Reviewed-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 362ebd007271
  - 11 Apr 2023
  - Alvaro Karsz
  - virtio-net: 定义 VIRTIO_NET_F_CTRL_RX_EXTRA 特性位

    VIRTIO_NET_F_CTRL_RX_EXTRA 特性位自 1.0 版起就在规范中被提及，但并未得到恰当定义。

    本补丁定义该特性位，并明确其对 VIRTIO_NET_F_CTRL_VQ 的依赖关系。

    由于先前版本中缺少这一依赖关系，我们现在将其作为一项“SHOULD”（应当）要求补充进来。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/162>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Alvaro Karsz \<alvaro.karsz@solid-run.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - d3b2a19bc369
  - 21 Apr 2023
  - Parav Pandit
  - device-types/multiple: 将 queues 替换为 enqueues

    Queue 既可以作动词，也可以作名词。用 enqueue 替换它可以避免 queues 在复数名词与动词形式之间的歧义；这与 virtio fs 设备的描述类似。

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    [CH：作为编辑性更新推送]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - aadefe688680
  - 19 May 2023
  - Michael S. Tsirkin
  - virtio: 说明向前兼容性保证

    特性协商是 virtio 向前兼容性保证的基础，但此前从未得到恰当记录。现在补上。

    Suggested-by: Halil Pasic \<pasic@linux.ibm.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Zhu Lingshan \<lingshan.zhu@intel.com\>
* - f3ce853c8a91
  - 19 May 2023
  - Michael S. Tsirkin
  - admin: 引入设备组及相关概念

    每个设备组都有一种类型。目前先定义一种初始组类型：

    SR-IOV 类型——给定 PCI SR-IOV 物理功能（PF）的 PCI SR-IOV 虚拟功能（VFs）。该组可以包含零个或多个 virtio 设备，具体数量取决于配置的 NumVFs。

    组内每个设备都有唯一标识符。该标识符即组成员标识符。

    注意：对于这种新的设备组处理功能（本补丁及后续补丁），它到底更接近一种新的设备类型还是新的传输类型，人们可以有不同看法。

    不过，预计我们将在不久的将来添加更多功能。为尽可能方便后续扩展，大部分文本都放在新增的管理章节中。

    已尽量减少传输特定的文本。

    目前还有一点重复：0x1 出现了两次，并且没有单独介绍组类型标识符的小节。等有更多组类型后再补充这些内容，似乎也可以。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>
* - 2cbaaa19b15a
  - 19 May 2023
  - Michael S. Tsirkin
  - admin: 引入组管理命令

    本补丁为组管理命令引入一种通用结构，用于通过所属设备控制设备组。

    后续补丁将引入具体命令，以及向所属设备提交这些命令的接口。

    这些命令专门用于控制设备组，因此与组相关的字段放在命令结构的通用部分。否则，管理 virtqueue 就会变成一个什么都能往里放的队列，失去明确的用途，只剩下类似通用传输的功能。

    我认为，这样一来，设计上的选择就太多了，很难再判断哪些内容该放在配置空间、控制 virtqueue 或管理 virtqueue 中。按照目前的设计，管理 virtqueue 只处理与组相关的内容。

    个别情况（例如查询）是例外，不过这恰好印证了这条规则 ;)

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>

    Reviewed-by: Zhu Lingshan \<lingshan.zhu@intel.com\>
* - 5f1a8ac61c15
  - 19 May 2023
  - Michael S. Tsirkin
  - admin: 引入 virtio 管理 virtqueue

    管理 virtqueue 将成为用于发出管理命令的第一个接口。

    目前，virtio 规范定义了控制 virtqueue，用于操作其所在设备的特性和配置：virtio-net、virtio-scsi 等都有各自现有的控制 virtqueue。然而，控制 virtqueue 命令因设备类型而异，因此很难将其扩展为与设备无关的命令。

    将设备特定的 virtqueue 与管理 virtqueue 分开更简单，潜在问题也更少。我认为，跨设备类型为设备特定的控制 virtqueue 构建公共基础设施并不值得，也不在本补丁系列的范围内。

    为了更通用地满足这一需求，本补丁引入了管理 virtqueue 接口。管理 virtqueue 可以看作一种以 virtqueue 为载体的传输机制。它专门用于传输管理命令，不执行任何特定于设备类型（如 net、scsi）的操作。

    为满足 QoS 和可扩展性要求，我们也支持多个管理 virtqueue。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>
* - 677aeaebf6a7
  - 19 May 2023
  - Michael S. Tsirkin
  - pci: 为 PCI 上的 virtio 添加管理 virtqueue 寄存器

    向 PCI 通用配置结构体添加新寄存器。

    这些寄存器用于查询所属设备的管理 virtqueue 的索引。要配置、复位或启用管理 virtqueue，驱动应遵循现有的队列配置/设置顺序。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Zhu Lingshan \<lingshan.zhu@intel.com\>
* - a9a59f70be46
  - 19 May 2023
  - Michael S. Tsirkin
  - mmio: 将 ADMIN_VQ 记录为保留

    添加相关寄存器需要更多工作，而且目前只支持 PCI 传输，因此尚不清楚其具体用例。不过，我们还是对此保留余地。我们已经在中心位置说明它是保留的，但再提醒实现者将其屏蔽也无妨。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>
* - 325046c1460e
  - 19 May 2023
  - Michael S. Tsirkin
  - ccw: 将 ADMIN_VQ 记录为保留

    添加相关寄存器需要更多工作，而且目前只支持 PCI 传输，因此尚不清楚其具体用例。不过，我们还是对此保留余地。我们已经在中心位置说明它是保留的，但再提醒实现者将其屏蔽也无妨。

    注意：这个列表还有更多特性需要添加。

    稍后会通过一个后续补丁完成。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Zhu Lingshan \<lingshan.zhu@intel.com\>
* - 3dc7196cba2d
  - 19 May 2023
  - Michael S. Tsirkin
  - admin: 命令列表发现

    添加若干命令，用于查明每个组支持哪些命令，并使驱动能够使用这些命令。一旦有多个组类型，这将特别有用。

    另一种方案是为每种类型单独设置一个 virtqueue。这样做可行，但每种传输方式都需要做更多工作。通过 virtqueue 进行发现有助于集中处理相关逻辑。

    例如，如果不支持某个命令，可以切换到传统模式

    请注意，预计可以通过在命令特定数据的尾部添加新字段来演进这些命令，因此我们通常不需要用特性位来保证兼容性。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>

    Reviewed-by: Zhu Lingshan \<lingshan.zhu@intel.com\>
* - bf1d6b0d24ae
  - 19 May 2023
  - Michael S. Tsirkin
  - admin: 一致性条款

    为管理命令和管理 virtqueue 添加一致性条款。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/171>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>
* - b04be31f0bf0
  - 19 May 2023
  - Michael S. Tsirkin
  - ccw: 记录更多保留特性

    目前也不支持 virtqueue 复位和共享内存。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/160>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>

    Reviewed-by: Zhu Lingshan \<lingshan.zhu@intel.com\>
* - 619f60ae4ccf
  - 19 May 2023
  - Parav Pandit
  - admin: 修正引用和表格格式

    本补丁包含三项修正。

    1. 操作码表有 3 列，却只列出了其中两列，导致 PDF 生成脚本中止。修复此问题，并允许调整“说明”列的宽度，以便自动换行。

    2. 状态表的“说明”列也需要换行，否则会影响 PDF 的阅读效果。为此，也将该列的宽度设为可调。

    3. 修正指向设备组的失效链接。

    Fixes: 2cbaaa1 ("admin: introduce group administration commands")

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Cornelia Huck \<cohuck@redhat.com\>
* - c1cd68b97611
  - 19 May 2023
  - Parav Pandit
  - transport-pci: 改进配置 MSI-X 向量说明

    config_msix_vector 是保存用于接收配置变更相关中断的 MSI-X 向量编号的寄存器。

    它并非“用于 MSI-X”。

    因此，用恰当的文本替换这段令人困惑的文本。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/169>

    Reviewed-by: Max Gurtovoy \<mgurtovoy@nvidia.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 0f433d62e81d
  - 19 May 2023
  - Parav Pandit
  - transport-pci: 改进队列 MSI-X 向量寄存器说明

    queue_msix_vector 寄存器用于接收设备针对该 virtqueue 发出的 virtqueue 通知中断。

    “for MSI-X”是令人困惑的说法。

    此外，它也是驱动会“写入”的寄存器，与 queue_desc、queue_driver 等许多其他寄存器类似。

    因此，将动词从 use 改为 write。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/169>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Max Gurtovoy \<mgurtovoy@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - b0fbccd4062f
  - 19 May 2023
  - Parav Pandit
  - content: 补充 virtqueue 索引的说明

    引入 virtqueue 索引及其范围，以便后续补丁可以引用它。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>

    Reviewed-by: Halil Pasic \<pasic@linux.ibm.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 362f1cac2516
  - 19 May 2023
  - Parav Pandit
  - content.tex: 将 virtqueue 编号替换为索引

    将 virtqueue 编号替换为索引，以与规范其余部分保持一致。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>

    Reviewed-by: Halil Pasic \<pasic@linux.ibm.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - cc4a5604b259
  - 19 May 2023
  - Parav Pandit
  - content: 重命名容易混淆的 queue_notify_data 和 vqn 名称

    目前，queue_notify_data 寄存器表示设备内部的队列通知内容。仅当协商了 VIRTIO_F_NOTIF_CONFIG_DATA 特性位时，该寄存器才有意义。

    然而，上述寄存器名很容易让人联想到名称非常相似的特性位 VIRTIO_F_NOTIFICATION_DATA，从而造成混淆。

    当协商了 VIRTIO_F_NOTIFICATION_DATA 特性位时，通知实际上会携带与队列进度相关的附加信息（而非队列标识符或索引）。

    此处改名有两个目的。

    1. 避免读者误将 `queue_notify_data` 与名称相似的 VIRTIO_F_NOTIFICATION_DATA 特性关联起来。
    2. 表明 `queue_notify_data` 在设备内部实际用作 virtqueue 的标识符、索引、数据或 cookie。

    具体改动如下。

    - 将 `queue_notify_data` 重命名为 `queue_notif_config_data`。
    - 将含义不明确的 `vqn` 改为由 `vq_index` 和 `vq_config_data` 组成的联合体。
    - 修正驱动通知一节。该节假定队列通知始终包含 virtqueue 索引，引入 CONFIG_DATA 特性位时漏改了这一处。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Acked-by: Halil Pasic \<pasic@linux.ibm.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>
* - fbb119dad56d
  - 19 May 2023
  - Parav Pandit
  - transport-pci: 避免引用第一个 virtqueue 索引

    删除对第一个 virtqueue 的引用，因为现在首个补丁中的通用章节已经涵盖了该内容。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>

    Acked-by: Halil Pasic \<pasic@linux.ibm.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - a7a21e451987
  - 19 May 2023
  - Parav Pandit
  - transport-mmio: 重命名 QueueNum 寄存器

    这类命名在 PCI 与 MMIO 传输之间并不一致。PCI 传输用 queue_size 表示队列大小。

    为使 PCI 与 MMIO 传输保持一致，将 QueueNumMax 和 QueueNum 寄存器分别重命名为 QueueSizeMax 和 QueueSize。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Reviewed-by: Cornelia Huck \<cohuck@redhat.com\>

    Reviewed-by: Jiri Pirko \<jiri@nvidia.com\>

    Reviewed-by: Halil Pasic \<pasic@linux.ibm.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 9ddc59553984
  - 19 May 2023
  - Parav Pandit
  - transport-mmio: 避免引用基于零的索引

    第一个补丁已在介绍 virtqueue 的基础章节中说明索引的取值范围，因此删去这里的重复说明。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>

    Acked-by: Halil Pasic \<pasic@linux.ibm.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - e7a764f66598
  - 19 May 2023
  - Parav Pandit
  - transport-ccw: 将队列深度/大小命名改为与其他传输一致

    max_num 字段表示最大队列大小/深度。因此，将该字段的名称改为与其他传输中类似字段一致的 max_queue_size。同样，将 'num' 重命名为 'size'。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Reviewed-by: Halil Pasic \<pasic@linux.ibm.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - c3092410ac51
  - 19 May 2023
  - Parav Pandit
  - transport-ccw: 通过索引引用 virtqueue

    目前，规范混用 virtqueue 索引和编号来指代 virtqueue。

    改为通过其索引来指代。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Reviewed-by: Halil Pasic \<pasic@linux.ibm.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - d6f310dbb3bf
  - 19 May 2023
  - Parav Pandit
  - virtio-net: 避免重复的接收队列示例

    接收队列编号/索引示例是重复的，因为“设置 RSS 参数”章节中已经定义过。

    因此，删除这一重复示例，并为后续补丁使用接收队列句柄进行描述做好准备。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Reviewed-by: Cornelia Huck \<cohuck@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - da0e16928d0b
  - 19 May 2023
  - Parav Pandit
  - virtio-net: 使用 RSS 接收队列 ID 描述 RSS

    间接表和 unclassified_queue 的内容最初是基于数学运算来描述的。为了更易于理解，并避免将数组索引与 virtqueue 索引混为一谈，引入一个结构体 rss_rq_id（RSS 接收队列 ID），并用它来描述 unclassified_queue 和 indirection_table 字段。

    作为其中一部分，让示例使用非零的 virtqueue 索引，这有助于更清楚地说明 receiveX 对象、virtqueue 索引和间接表中的实际值之间的对应关系。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - f9ff777fba59
  - 19 May 2023
  - Parav Pandit
  - virtio-net: 将控制 virtqueue 命令的 vqn 更新为 vq_index

    针对近期的 virtqueue 级命令，将字段名 vqn 替换为 vq_index。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/163>

    Reviewed-by: David Edmondson \<david.edmondson@oracle.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 74460ef69d5f
  - 19 May 2023
  - Parav Pandit
  - transport-mmio: 将 virtual queue 替换为 virtqueue

    基本设施一章为设备与驱动之间的通信定义了 virtqueue 这一结构。

    PCI 传输和各设备描述也将其称为 virtqueue。

    MMIO 将其称为 'virtual queue'。

    将 MMIO 传输说明统一为将此类对象称为 virtqueue。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/168>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 92295f3cb947
  - 24 May 2023
  - Michael S. Tsirkin
  - fix: content: 重命名容易混淆的 queue_notify_data 和 vqn 名称

    应用该补丁时，我遗漏了添加 notifications-data-le.c。因此，构建失败。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/172>

    Message-ID: `<20230505014614.571520-4-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    cc4a5604b259b3d6e18d50748423177b8eda3288
* - 6724756eaf0a
  - 07 Jul 2023
  - Parav Pandit
  - admin: 用分隔线拆分操作码表的行

    目前所有操作码看起来都位于同一行中。现像其他表格一样用分隔线将它们分开。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Cornelia Huck \<cohuck@redhat.com\>

    [CH：作为编辑性更新推送]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 1518c9ce2cde
  - 07 Jul 2023
  - Parav Pandit
  - admin: 修正章节编号

    要求部分被多降了一个层级。现予以修正。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Cornelia Huck \<cohuck@redhat.com\>

    [CH：作为编辑性更新推送]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 9c3ba1ec6acb
  - 14 Jul 2023
  - Heng Qi
  - virtio-net: 支持内层头部哈希

    1. 目前，收到的封装报文既有外层头部，也有内层头部，但 virtio 设备无法计算内层头部的哈希。同一流可能经过不同隧道，导致封装后的报文被分散到多个接收队列（参见下图）。然而，在某些场景下，我们可能需要将同一流的这些封装报文定向到单个接收队列。这样便于由同一个 CPU 处理该流，从而提高性能（例如提高缓存命中率、减少锁竞争）。

       ```text
       client1                    client2
          |        +-------+         |
          +------->|tunnels|<--------+
                   +-------+
                      |  |
                      v  v
              +-----------------+
              | monitoring host |
              +-----------------+
       ```

       为此，设备可以根据同一流中报文的内层头部计算对称哈希。

    2. 传统系统可能缺少现代协议在外层头部中提供的熵字段，导致多个流具有相同的外层头部但不同的内层头部，并被定向到同一接收队列。这会造成接收性能不佳。

       为了解决这一问题，可以引入内层头部哈希，让设备能够通告其计算内层报文头部哈希的能力，从而改善接收性能。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/173>

    Signed-off-by: Heng Qi \<hengqi@linux.alibaba.com\>

    Reviewed-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    [CH：补充了遗漏的 lstlisting 和 hyperref 转义，并修正了引用]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 73c2fd96af96
  - 17 Jul 2023
  - Haixu Cui
  - virtio-spi: 定义 virtio SPI 主设备的设备 ID

    将 virtio SPI 主设备的设备 ID 定义为 45。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/174>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 03c2d32e5093
  - 21 Jul 2023
  - Parav Pandit
  - admin: 添加组成员传统寄存器访问命令

    引入组成员传统通用配置和传统设备配置的读写访问命令。

    借助组成员传统寄存器访问命令，组所属设备的驱动软件能够代表客户机虚拟机访问传统寄存器。

    **用例**

    1. 虚拟机监控器/系统需要向客户机虚拟机大规模提供过渡 virtio 设备，数量可达数千个，通常每台虚拟机需要一到八个设备。

    2. 虚拟机监控器/系统需要使用虚拟机监控器系统内的厂商中立驱动来提供此类设备。

    3. 虚拟机监控器系统希望无论 virtio 设备类型（net/blk）为何，都使用同一套栈，并保持向前兼容：通过 SR-IOV 或其他可扩展设备虚拟化技术，使用单一的 vfio 栈将 PCI 设备映射到客户机虚拟机（无论作为过渡设备还是其他形式）。

    **动机和背景**

    现有 virtio 过渡 PCI 设备缺少对基于 PCI SR-IOV 的设备的支持。目前，它实际上只能在 PCI PF 上工作，或作为软件模拟设备工作，并存在以下系统级限制：

    [a] PCIe 规范摘录

    > VF 不支持 I/O 空间，因此 VF BAR 不得表示 I/O 空间。

    [b] CPU 架构手册摘录

    > 《Intel 64 与 IA-32 架构软件开发人员手册》
    >
    > 处理器的 I/O 地址空间与物理内存地址空间相互独立且不同。I/O 地址空间由 64K 个可独立寻址的 8 位 I/O 端口组成，编号从 0 到 FFFFH。

    [c] PCIe 规范摘录

    > 如果桥接器实现 I/O 地址范围，……该 I/O 地址范围将按 4 KB 边界对齐。

    **概述**

    上述用例需求的解决方式是：作为组所属设备的 PCI PF 使用自身的管理命令，访问其组成员 PCI VF 的传统寄存器。

    新增两类用于读写 PCI VF 寄存器的管理命令。

    **软件使用示例**

    1. 可以使用 Linux 内核中的 vfio 驱动框架，将设备映射到客户机虚拟机中供其使用。

       ```text
                       +----------------------+
                       |pci_dev_id = 0x100X   |
       +---------------|pci_rev_id = 0x0      |-----+
       |vfio device    |BAR0 = I/O region     |     |
       |               |Other attributes      |     |
       |               +----------------------+     |
       |                                            |
       +   +--------------+     +-----------------+ |
       |   |I/O BAR to AQ |     | Other vfio      | |
       |   |rd/wr mapper& |     | functionalities | |
       |   | forwarder    |     |                 | |
       |   +--------------+     +-----------------+ |
       |                                            |
       +------+-------------------------+-----------+
              |                         |
          Config region                 |
            access                Driver notifications
              |                         |
         +----+------------+       +----+------------+
         | +-----+         |       | PCI VF device A |
         | | AQ  |-------------+---->+-------------+ |
         | +-----+         |   |   | | legacy regs | |
         | PCI PF device   |   |   | +-------------+ |
         +-----------------+   |   +-----------------+
                               |
                               |   +----+------------+
                               |   | PCI VF device N |
                               +---->+-------------+ |
                                   | | legacy regs | |
                                   | +-------------+ |
                                   +-----------------+
       ```

    2. 像在主机上一样，继续使用 virtio PCI 驱动绑定并使用所列设备 ID 对应的设备。

    3. 在轻量级虚拟机监控器中使用它来运行裸机操作系统。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/167>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 7fe9191b9666
  - 04 Aug 2023
  - Cornelia Huck
  - edit: 移除旧变更日志

    将其移至 cl-cs02-12.tex。

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - f023dfa76316
  - 09 Aug 2023
  - Cornelia Huck
  - edit: 为 1.3 添加变更日志

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 2985fdc7676f
  - 25 Aug 2023
  - Michael S. Tsirkin
  - changelog: 调整列宽

    加宽“说明”列，缩窄其他列。如果改变页面大小，这种做法很可能就不再适用，不过也只好如此。

    [CH：调整了这项调整]

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 6234e8719405
  - 25 Aug 2023
  - Michael S. Tsirkin
  - changelog: 格式修正

    使用 lstlisting 处理 ASCII 图形。注意：如果需要，我们也可以把后半部分的大幅 ASCII 图形拆开。对补丁主题强制关闭索引（我觉得那样不好看）。在主题之后、签名标签之前添加 vspace。使用 itemize 重新格式化某个提交中的嵌套列表（没有全部处理，但欢迎自行处理）。在看起来合适的地方大量添加段落分隔。

    [CH：又添加了多处 enumerate/itemize 环境，只有我无法弄清楚的地方例外]

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - f23778dea9ed
  - 25 Aug 2023
  - Michael S. Tsirkin
  - 处理多余行问题

    LaTeX 似乎认为表格中多了一行。没能弄清原因，但至少可以通过添加单元格边界让它看起来更整洁。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - c28a45d100bc
  - 25 Aug 2023
  - Cornelia Huck
  - acknowledgements: 更新 1.3 的致谢

    将部分姓名移到以往版本的章节中，并添加新贡献者的姓名等。

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 8e661c999085
  - 25 Aug 2023
  - Cornelia Huck
  - editorial: 将 PDF 页脚中的版权年份更新为 2023

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - d401d40faf81
  - 25 Aug 2023
  - Cornelia Huck
  - change revisions: 从 v1.2 到当前 v1.3 的差异

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 0f8579cec4c5
  - 25 Aug 2023
  - Cornelia Huck
  - title: 说明 1.3 取代 1.2

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 1547af778060
  - 25 Aug 2023
  - Cornelia Huck
  - revision: 更新日期

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
::::

## 自 1.3wd01 版以来的更改

::::{list-table}
:class: virtio-changelog
:header-rows: 1

* - **修订版本**
  - **日期**
  - **编辑**
  - **更改内容**
* - db68dc046b32
  - 28 Sep 2023
  - Cornelia Huck
  - 回退“移除会让工具不高兴的 enumerate 用法”

    回退提交 `3abace87db23ddceaf9688a405dd3fd540023977` 所做的更改。

    我们可以改为妥善修复它。

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - c7bef01491d0
  - 28 Sep 2023
  - Michael S. Tsirkin
  - html: 添加遗漏的 enumitem 宏包

    目前运行 `makediffhtml.sh` 会失败，错误信息如下。

    ```text
    ! Missing number, treated as zero.
    <to be read again>
                       \c@*
    l.25850 \begin{enumerate}[label=\alph*
                                          .]
    ?
    ! Emergency stop.
    <to be read again>
                       \c@*
    l.25850 \begin{enumerate}[label=\alph*
                                          .]
    ```

    网上有人建议使用 `enumitem` 宏包。其实 `virtio.tex` 已经用了这个宏包，`virtio-html.tex` 还没有用。

    在 `virtio-html.tex` 中也加上 `\usepackage{enumitem}`，同样能解决这个问题。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 3fdaa170307f
  - 30 Oct 2023
  - jeshwank
  - virtio-tee: 为 TEE 设备预留设备 ID 46

    在虚拟环境中，运行于客户机 VM 中的应用可能希望将安全敏感任务委托给运行在可信执行环境（TEE）中的可信应用（TA）。TEE 是运行在某种安全环境中的可信操作系统，例如 ARM CPU 上的 TrustZone，或独立的安全协处理器等。

    虚拟 TEE 设备在客户机 VM 内模拟 TEE。此类虚拟 TEE 设备支持多种操作，例如：

    VIRTIO_TEE_CMD_OPEN_DEVICE – 与 virtio TEE 设备打开通信通道。
    VIRTIO_TEE_CMD_CLOSE_DEVICE – 关闭与 virtio TEE 设备的通信通道。
    VIRTIO_TEE_CMD_GET_VERSION – 获取 virtio TEE 的版本。
    VIRTIO_TEE_CMD_OPEN_SESSION – 打开会话，与运行在 TEE 中的可信应用通信。
    VIRTIO_TEE_CMD_CLOSE_SESSION – 关闭会话，结束与运行在 TEE 中的可信应用的通信。
    VIRTIO_TEE_CMD_INVOKE_FUNC – 调用运行在 TEE 中的可信应用里的命令或函数。
    VIRTIO_TEE_CMD_CANCEL_REQ – 取消 TEE 中正在进行的命令。
    VIRTIO_TEE_CMD_REGISTER_MEM - 向 TEE 注册共享内存。
    VIRTIO_TEE_CMD_UNREGISTER_MEM - 从 TEE 注销共享内存。

    我们希望为 Virtio-TEE 设备预留设备 ID 46。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/175>

    Signed-off-by: Jeshwanth Kumar \<jeshwanthkumar.nk@amd.com\>

    Reviewed-by: Rijo Thomas \<Rijo-john.Thomas@amd.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Sumit Garg \<sumit.garg@linaro.org\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 42f389989823
  - 30 Oct 2023
  - Xuan Zhuo
  - virtio-net: 支持设备统计信息

    本补丁使驱动能够从设备获取一些统计信息。

    在设备实现中，我们可以统计大量此类信息，用于调试和判断设备的运行状态。我们希望通过 ethtool 将它直接显示给用户。

    为了以原子方式获取统计信息，尝试在一条命令中获取所有或多个队列对的统计信息。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/180>

    Signed-off-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Suggested-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 925b42e3f72f
  - 30 Oct 2023
  - Parav Pandit
  - conformance: 添加遗漏的 virtqueue 复位一致性引用

    添加对 virtqueue 复位相关一致性要求的遗漏引用。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    [CH：作为编辑性更改推送]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 68d5cc4fe408
  - 30 Oct 2023
  - Parav Pandit
  - packed-ring: 将主机、客户机改为设备、驱动

    紧凑式环一节的其余部分已使用“设备”和“驱动”这两个术语。现将引言中的“主机”和“客户机”也分别改为“设备”和“驱动”。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    [CH：作为编辑性更新推送]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - c8249d73d2fd
  - 30 Oct 2023
  - Cornelia Huck
  - editorial: 允许设备 ID 表跨页

    改用 `longtable`，使表格可以跨页。上一次添加内容后，表格已经长到一页放不下了。

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - eb16e3397177
  - 03 Nov 2023
  - Cornelia Huck
  - editorial: 1.3-csd01 的各类修正

    - 将批准日期设为 2023 年 10 月 6 日（适用于首页副标题、引文格式和 PDF 页脚）。

    - 将文件名和 URI 改为显示 csd01 而非 wd01（也包括 PDF 页脚）。

    - 将“上一阶段”设为“不适用”（N/A）（不要列出另一个带编号的版本）。

    - 将“相关工作”中的 3 处“最新版本”改为“最新阶段”。

    - 在“声明”中，将版权年份设为 2023。

    - 在附录 D“修订历史”的第一行，将“上一版本”替换为“1.2 版”。

    - 在第 1.3 节中，采用当前 IETF 推荐的文本：“本文件中的关键词‘MUST’、‘MUST NOT’、‘REQUIRED’、‘SHALL’、‘SHALL NOT’、‘SHOULD’、‘SHOULD NOT’、‘RECOMMENDED’、‘NOT RECOMMENDED’、‘MAY’和‘OPTIONAL’仅当它们像这里所示那样全部以大写形式出现时，才按 BCP 14 `[[RFC2119](#link)]` 和 `[[RFC8174](#link)]` 所述进行解释。”

    - 同时添加 RFC 8174 的参考文献条目。

      [RFC8174] Leiba, B.，《RFC 2119 关键词中大写与小写的歧义》，BCP 14，RFC 8174，DOI 10.17487/RFC8174，2017 年 5 月，<https://www.rfc-editor.org/info/rfc8174>。[^tn-changelog-urls]

    Reported-by: Paul Knight \<paul.knight@oasis-open.org\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 43a948ec6a92
  - 03 Nov 2023
  - Cornelia Huck
  - editorial: 更新“计算机语言定义”的 URL

    为便于修正差异文件，将这项改动从 1.3-csd01 的其他修正中拆分出来。

    - 在“状态”一节的第四段中，将“计算机语言定义”的链接改为 <https://www.oasis-open.org/policies-guidelines/tc-process-2017-05-26/#wpComponentsCompLang>。[^tn-changelog-urls]

    Reported-by: Paul Knight \<paul.knight@oasis-open.org\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 5fc35a7efb90
  - 03 Nov 2023
  - Cornelia Huck
  - makediff: 更新 cherry-pick 列表

    我们不再需要应用旧提交，但必须应用 URL 更新，以绕过 latexdiff 一个尚未调试的问题。

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 4cb03b12dc95
  - 17 Nov 2023
  - Parav Pandit
  - description: 避免拆开单词 virtqueue

    不要拆开单词 virtqueue。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    [CH：作为编辑性更改应用]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 878a5e7287d7
  - 13 Feb 2024
  - Shujun Xue
  - 将 Virtio CPU 气球设备的设备 ID 定义为 47。

    Virtio CPU 气球设备是一种用于管理客户机 CPU 容量的基础设备：设备要求某些 CPU 核心上线、下线或限流，驱动执行所请求的操作。这使客户机能够适应底层 CPU 容量配额的变化。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/187>

    Signed-off-by: Shujun Xue \<shujunxue@google.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 07bb9f7f642d
  - 13 Feb 2024
  - Harald Mommer
  - virtio-can: 设备规范。

    virtio-can 是一种虚拟 CAN 设备。它使客户机中的驱动能够访问 CAN 控制器。该设备旨在供运行 HLOS 的客户机驱动，以及运行控制器环境中典型 RTOS 的客户机驱动使用。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/186>

    Signed-off-by: Harald Mommer \<Harald.Mommer@opensynergy.com\>

    Signed-off-by: Mikhail Golubev-Ciuchea \<Mikhail.Golubev-Ciuchea@opensynergy.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 193daee1d7a3
  - 13 Feb 2024
  - Heng Qi
  - virtio-net: 支持 RSS 上下文

    提交 84a1d9c48200（“net: ethtool: 扩展 RXNFC API 以支持对匹配过滤规则的流量进行 RSS 分发”）增加了对将 RSS 上下文用作接收流过滤器目标的支持（参见[正在进行的工作](https://lists.oasis-open.org/archives/virtio-comment/202308/msg00194.html)）。[^tn-changelog-urls]

    RSS 上下文由接收端缩放（RSS）指定的一组可配置参数组成。

    RSS 上下文的用例包括以下两种。

    1. 将某些流量引导到指定的多个接收队列。用户可以为这些流设置接收流过滤规则，将其指向包含所需接收队列的 RSS 上下文。
    2. 隔离流量。用户可以让特定应用的流量独占几个队列，避免其他流量干扰。

    下面以此前未创建过 RSS 上下文的情况为例，说明如何设置和配置 RSS 上下文。

    1. ```text
       ethtool -X eth0 context new start 5 equal 8
       ```

       此命令为 `eth0` 创建 ID 为 1 的 RSS 上下文，用接收队列索引 5 至 8 循环填充间接表。哈希键和哈希类型沿用默认的 RSS 配置。

       可以用 `ethtool -x eth0 context 1` 查询上述配置。

    2. ```text
       ethtool -X eth0 context new start 6 equal 7 \
          hkey 8f:bf:dd:11:23:58:d2:8a:00:31:d0:32:a3:b5:1f:\
       1f:e4:d1:fe:47:7f:64:42:fd:d0:61:16:b8:b0:f9:71:e8:2d:36:7f:18:dd:4d:c8:f3
       ```

       此命令为 `eth0` 创建 ID 为 2 的 RSS 上下文，用接收队列索引 6 至 7 循环填充间接表。哈希类型沿用默认的 RSS 配置，哈希键取以下值。

       ```text
       8f:bf:dd:11:23:58:d2:8a:00:31:d0:32:a3:b5:1f:1f:e4:d1:fe:47:7f:64:42:fd:d0:61:16:b8:b0:f9:71:e8:2d:36:7f:18:dd:4d:c8:f3
       ```

    3. ```text
       ethtool -N eth0 rx-flow-hash tcp4 sdfn context 1
       ```

       此命令为 `eth0` 上 ID 为 1 的 RSS 上下文指定哈希类型。此时，该上下文中只有哈希键仍沿用默认的 RSS 配置。

    4. ```text
       ethtool -N eth0 flow-type udp4 src-ip 1.1.1.1 context 1
       ```

       此命令为 `eth0` 配置一条接收流过滤规则。匹配该规则的数据流会根据 ID 为 1 的 RSS 上下文的配置选择最终的接收队列。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/178>

    Signed-off-by: Heng Qi \<hengqi@linux.alibaba.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Acked-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - bb11bf9b25cc
  - 13 Feb 2024
  - Haixu Cui
  - content: 将 SPI master 重命名为 SPI controller

    SPI master 是过时术语，应使用 SPI controller。

    Signed-off-by: Haixu Cui \<quic_haixcui@quicinc.com\>

    Reviewed-by: Viresh Kumar \<viresh.kumar@linaro.org\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - a402acce814f
  - 13 Feb 2024
  - Haixu Cui
  - virtio-spi: 添加设备规范

    Virtio SPI（串行外设接口）设备是一种虚拟 SPI 控制器，允许驱动在主机控制下操作和使用该 SPI 控制器。

    本补丁添加 virtio-spi 的规范。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/189>

    Signed-off-by: Haixu Cui \<quic_haixcui@quicinc.com\>

    Reviewed-by: Viresh Kumar \<viresh.kumar@linaro.org\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 37c6a406678a
  - 16 Feb 2024
  - Pape, Andreas (ADITG/ESS3)
  - sound: 添加 12000Hz 和 24000Hz 采样率

    24kHz 用于“超宽带”语音传输；12kHz 是“为求完整”而添加的。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/184>

    Signed-off-by: Andreas Pape \<apape@de.adit-jv.com\>

    Reviewed-by: Anton Yakovlev \<anton.yakovlev@opensynergy.com\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>
* - 71fe8e907c9d
  - 21 May 2024
  - Michael S. Tsirkin
  - README.md: 更新邮件列表信息

    经 TC 批准，我们将改用 Linux Foundation 提供的邮件列表，以不那么正式的方式讨论规范：

    <https://groups.oasis-open.org/higherlogic/ws/public/ballot?id=3820>

    相应更新 README.md、CONTRIBUTING.md 和 newdevice.tex。

    借此机会说明何时以及如何使用每个邮件列表。

    另外，预留设备 ID 应当联系 virtio-comment。原先写成了 virtio-dev，现予以更正。

    Message-Id: `<8f5db33c96d685fcebca3579b05d09b64dd720d9.1715766697.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 6678bbf0ac15
  - 11 Jul 2024
  - Parav Pandit
  - 为特性位章节添加链接

    基本设施一章中的设备通用特性位概览与其实际定义相隔 24 章。

    帮助读者从基础章节直接找到特性位定义。

    MST: 已作为一处简单的编辑性修改合并

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240612073522.2571082-1-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 550b76062270
  - 11 Jul 2024
  - Michael S. Tsirkin
  - can: 删除损坏的一致性链接

    CAN 设备只有一个设备一致性章节，因此删除指向不存在章节的链接，从而修复一个 LaTeX 错误。

    Fixes: 07bb9f7 ("virtio-can: Device specification.")

    Message-ID: `<87a6c3c4463e9f304cdd5dd5fac2194a95a8bcd2.1720724591.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - d7c486b49283
  - 11 Jul 2024
  - Michael S. Tsirkin
  - introduction: 修正标签

    rfc8174 的标签不正确，导致未定义引用和重复定义引用的 LaTeX 错误。

    予以修正。

    Message-Id: `<52b6fc16793e3b24284aefafda94322c739b9f7f.1720725332.git.mst@redhat.com>`

    Fixes: eb16e33 ("editorial: various fixes for 1.3-csd01")

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 7e454b64747d
  - 11 Jul 2024
  - Michael S. Tsirkin
  - makediff: cherry-pick 标签更改

    标签更改往往会让 makediff 出错——这一处会导致已删除章节出现未定义引用。为修复此问题，对该提交执行 cherry-pick。

    Message-Id: `<216774e3fa811e0a6e994a3815f0804ddfc0bb03.1720731399.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - b495841a8e80
  - 11 Jul 2024
  - Michael S. Tsirkin
  - transport-mmio: 修复自 1.2 起的 makediff

    我们此前修正了标签名中的一个拼写错误：在 diff 中，旧链接因此变成未定义引用。暂时将旧标签加回来，以后可以将其删除。

    Message-Id: `<fc98549666e0fe74e890a7a62ca71248e709712b.1720731329.git.mst@redhat.com>`

    Fixes: ca97719 ("transport-mmio: Fix spellings and white spaces")

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 75086cb72af6
  - 11 Jul 2024
  - Michael S. Tsirkin
  - 将标签 'v1.3-wd02' 合并到 virtio-1.4

    合并 master 分支（1.3）上截至标签 v1.3-wd02 的修复。提交 b495841（“transport-mmio: 修复自 1.2 起的 makediff”）

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 61b65cbade3e
  - 11 Jul 2024
  - Cornelia Huck
  - editorial: 允许设备 ID 表跨页：makediff 1.3

    改用 `longtable`，使表格可以跨页。上一次添加内容后，表格已经长到一页放不下了。

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>

    （从提交 c8249d73d2fdbbfd38e8bf45c8492057bc2485e9 摘取）
* - 6fa0087aa8d3
  - 11 Jul 2024
  - Michael S. Tsirkin
  - 将标签 'v1.3-wd02-makediff' 合并到 virtio-1.4

    这只是为了让 makediff 能够 cherry-pick 一个针对 latexdiff 的变通方案。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 79b04be2e022
  - 11 Jul 2024
  - Michael S. Tsirkin
  - makediff: 将基础版本更新为 1.3

    如果再次合并 1.3 分支，可能会造成一些轻微冲突，但看起来比在这里看到完整 diff 更干净。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 18e47c01207b
  - 11 Jul 2024
  - Parav Pandit
  - virtio-blk: 修正 num_queues 字段的数据类型

    将 num_queues 字段的字节序更正为小端序。

    Suggested-by: Max Gurtovoy \<mgurtovoy@nvidia.com\>

    Reviewed-by: Max Gurtovoy \<mgurtovoy@nvidia.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Stefano Garzarella \<sgarzare@redhat.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>

    Message-Id: `<20240521122119.2004071-1-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 008068153853
  - 11 Jul 2024
  - Parav Pandit
  - virtio-net: 修正接收缓冲区大小的计算说明

    接收缓冲区的大小取决于协商的特性。

    原文中针对 IPv6 的计算有误，还遗漏了 VIRTIO_NET_F_HASH_REPORT 特性。

    [\[1\]](https://github.com/oasis-tcs/virtio-spec/issues/170) 已报告遗漏 VIRTIO_NET_F_HASH_REPORT 的问题，但还需要修正 IPv6 有效载荷长度的计算。

    这两项修正涉及同一条要求，因此又创建了一个新问题 [\[2\]](https://github.com/oasis-tcs/virtio-spec/issues/183)。

    本补丁作了以下修正。

    1. 补上 `struct virtio_net_hdr` 的字段标注。
    2. 修正客户机使用 GSO 时接收缓冲区大小的计算，将 IPv6 有效载荷长度计入其中。
    3. 对冠词的用法稍作修正。
    4. 改写这条要求。由于 `virtio_ndr_hdr`[^tn-changelog-net-hdr] 取决于协商的特性，先说明 `struct virtio_net_hdr` 的大小。

    \[1\] <https://github.com/oasis-tcs/virtio-spec/issues/170>

    \[2\] <https://github.com/oasis-tcs/virtio-spec/issues/183>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/170>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/183>

    Reviewed-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240606102014.2103986-2-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - bf0fdf8ba828
  - 11 Jul 2024
  - Parav Pandit
  - virtio-net: 澄清发送方向 struct virtio_net_hdr 的大小

    VIRTIO_NET_F_HASH_REPORT 只适用于接收方向。不过，引入该特性时漏掉了一点。协商 VIRTIO_NET_F_HASH_REPORT 后，发送报文时也需要使用较大的 `struct virtio_net_hdr`。

    本补丁对此作了明确说明。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/183>

    Reviewed-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240606102014.2103986-3-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 6abd42fd2398
  - 11 Jul 2024
  - Parav Pandit
  - virtio-net: 将 virtio_net_hdr 标注为字段

    有几处遗漏了 struct virtio_net_hdr 的字段标注。现予以补上。

    Reviewed-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240606102014.2103986-4-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - fdd39cfa7d76
  - 11 Jul 2024
  - Parav Pandit
  - admin: 引入 Self 组

    定义 Self 组，用于控制 Self 设备本身。

    后续补丁将引入设备能力与设备资源的概念，这些概念利用 Self 组来访问能力，并使用设备资源来指代设备本身。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/179>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-2-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - bfe175d9e018
  - 11 Jul 2024
  - Parav Pandit
  - admin: 为传统命令使用已定义的名称

    使用现有名称为传统命令下定义，而不是使用描述。同时，优先使用已经唯一且更短的标签名，并在表格中将它们作为超链接引用，以便快速导航。

    这是一处编辑性修改，以与后续补丁保持一致。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/179>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-3-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 88a24d28db5b
  - 11 Jul 2024
  - Parav Pandit
  - admin: 为能力管理命令添加工作原理

    设备能力向驱动指出设备所支持的功能和资源。

    驱动能力指出驱动将使用的受支持功能和资源。驱动能力是设备能力的子集。

    添加解释其工作原理的说明。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/179>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-4-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 72a91e6d6365
  - 11 Jul 2024
  - Parav Pandit
  - admin: 为多页列表准备表格

    如果表格跨越两页，就无法阅读。使用支持表格跨越多页的 xltabular 宏包。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-5-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - d60a39072890
  - 11 Jul 2024
  - Parav Pandit
  - admin: 添加能力管理命令

    添加三个与能力相关的管理命令：第一个用于获取设备能力，第二个用于设置驱动能力，第三个用于让驱动发现哪些能力可以访问。

    尽管当前补丁系列将设备能力读取限制在 Self 组类型，但相同的结构和命令格式等将来仍可复用于从所属设备读取能力，以及通过所属设备使用新的 DEV_CAP_SET 命令设置设备能力。

    资源对象将在后续补丁中引入，届时会使用这些能力；不过为了保持简单，本补丁已包含一些关于资源对象限额的说明。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/179>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-6-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 738f0a213307
  - 11 Jul 2024
  - Parav Pandit
  - admin: 添加设备资源对象的工作原理

    驱动通过设备资源对象控制设备。这些操作包括创建、查询、修改和销毁设备资源对象。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/179>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-7-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 5040f36bd8c9
  - 11 Jul 2024
  - Parav Pandit
  - admin: 添加设备资源对象管理命令

    添加通用的管理命令，用于创建、修改、查询和销毁设备资源对象。

    每个资源对象都为命令定义资源特定的属性。资源对象由驱动创建后，驱动可以对其进行查询、修改或销毁。

    在每个资源类型内，每个资源对象都使用唯一的资源 ID 标识。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/179>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-8-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 7b3bdd63d821
  - 11 Jul 2024
  - Parav Pandit
  - virtio-net: 添加流过滤器的工作原理

    现有的报文放行和丢弃接口有以下限制。

    1. 驱动可以根据 MAC 地址或 VLAN 选择放行或丢弃报文，但必须提供完整的 MAC 地址表或 VLAN 表，无法单独添加或删除表项。

    2. 驱动无法按 MAC 地址和 VLAN 的组合来决定放行还是丢弃报文。

    3. 驱动无法设置其他常用的报文匹配字段，例如 IP 头部字段、TCP、UDP、SCP 头部字段。

    4. 驱动无法根据匹配字段将特定报文引导到特定 receiveq。

    5. 驱动没有多个或专用的 virtqueue，无法在设备中加速执行流过滤器请求。

    作为一种通用框架，流过滤器可以克服上述限制。

    初期至少需要支持以下两个用例。

    - ARFS
    - ethtool ntuple 流量引导

    以后还可以扩展到交换设备、连接跟踪等场景。

    流过滤器具有以下属性。

    1. 它是驱动可以创建和销毁的可扩展对象。
    2. 它属于某个流过滤器组。
    3. 每条流过滤规则都使用唯一 ID 标识，具有优先级、匹配键、目标（rq）和动作（allow/drop）。
    4. 流过滤器键还引用掩码，用于确定要匹配报文的哪些字段。

    本补丁为流过滤器功能添加工作原理说明。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/179>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Heng Qi \<hengqi@linux.alibaba.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-9-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 899bb0ca24d8
  - 11 Jul 2024
  - Parav Pandit
  - virtio-net: 添加流过滤器能力

    添加第一个流过滤器能力，用于指示设备资源限额，例如流过滤规则、组和选择器的数量。

    添加第二个能力，用于指示支持的选择器，这些选择器定义了支持哪些报文头部及其字段。

    [Parav Pandit：解决冲突：规范链接中的编辑性修改]

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/179>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Heng Qi \<hengqi@linux.alibaba.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-10-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 224e98b0f53c
  - 11 Jul 2024
  - Parav Pandit
  - virtio-net: 添加流过滤器组、分类器和规则资源对象

    流过滤规则依赖流过滤器组资源对象。设备可以有一个或多个流过滤器组。每个流过滤器组都有自己的顺序。组顺序定义了流过滤器域中的报文处理顺序。

    定义流过滤器分类器对象，它包含一种或多种用于匹配的报文头部字段类型。如果设备支持对给定掩码类型进行部分掩码，则掩码可以匹配字段的一部分或整个字段。

    定义流过滤规则资源，其中包含匹配键、对组对象和掩码对象的引用，以及一个动作。

    目前它涵盖最常见的过滤类型和取值，包括以太网头部、IPV4 和 IPV6 头部以及 TCP 和 UDP 头部。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/179>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Heng Qi \<hengqi@linux.alibaba.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-11-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 3b7b7371dbed
  - 11 Jul 2024
  - Parav Pandit
  - virtio-net: 添加流过滤器的设备和驱动要求

    添加设备和驱动对流过滤器的要求。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/179>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Heng Qi \<hengqi@linux.alibaba.com\>

    Acked-by: Satananda Burla \<sburla@marvell.com\>

    Message-Id: `<20240604132903.2093195-12-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 9b3129fe7236
  - 12 Jul 2024
  - Martin Kröning
  - virtio_pci_cap64: 说明 offset_hi、length_hi 的字节序

    尽管能力介绍中写着“此 virtio 结构能力使用小端格式”，但最好明确说明 offset_hi 和 length_hi 的字节序。

    Signed-off-by: Martin Kröning \<martin.kroening@eonerc.rwth-aachen.de\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/196>

    Message-Id: `<DF89BB0F-6BA4-4DAB-AEC3-03AAF858EC8E@eonerc.rwth-aachen.de>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 67141d1cb0fe
  - 12 Jul 2024
  - Parav Pandit
  - admin: 为设备部件添加工作原理

    设备可以获取和设置以多个设备部件组织起来的设备状态。这在虚拟机快照、虚拟机迁移、调试或其他一些场景中可能有用。

    添加关于如何获取/设置设备部件，以及设备停止或恢复时会产生何种影响的工作原理说明。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/176>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240601145042.2074739-2-parav@nvidia.com>`
* - a1281addd9b2
  - 12 Jul 2024
  - Parav Pandit
  - admin: 为 SR-IOV 组类型扩展资源对象

    组所属设备有时会访问成员设备的设备部件。扩展资源对象的用途，使其可用于访问成员设备的设备部件。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/176>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240601145042.2074739-3-parav@nvidia.com>`
* - aa4f6f069ab3
  - 12 Jul 2024
  - Parav Pandit
  - admin: 添加用于设备部件的管理命令

    添加管理命令以处理设备部件，例如获取/设置设备部件、获取设备部件的元数据等。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/176>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240601145042.2074739-4-parav@nvidia.com>`
* - 617aa2d62a88
  - 12 Jul 2024
  - Parav Pandit
  - admin: 定义通用设备部件

    定义表示设备状态的通用设备部件。驱动可以使用管理命令获取和设置这些设备部件。

    [Parav Pandit：解决冲突：编辑性修改：newdevice.tex 文件末尾的空行]

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/176>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240601145042.2074739-5-parav@nvidia.com>`
* - 52d320c8b3c5
  - 12 Jul 2024
  - Parav Pandit
  - admin: 添加设备部件命令的要求

    为设备部件相关命令添加设备和驱动侧的要求。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/176>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240601145042.2074739-6-parav@nvidia.com>`
* - 24e93e10fdd4
  - 15 Jul 2024
  - Parav Pandit
  - editorial: 将 hyperref 替换为 ref

    将超链接引用（`hyperref`）替换为名称引用（`ref`），并修复指向 `DEVICE_STATUS` 部件的失效链接。

    Fixes: aa4f6f069ab3 ("admin: Add admin commands for device parts")

    Fixes: 617aa2d62a88 ("admin: Define common device parts")

    Suggested-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240714144023.3291803-1-parav@vr-arch-host06.mtvr.labs.mlnx>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 737935487b9e
  - 15 Jul 2024
  - Michael S. Tsirkin
  - makediff: 仅查找主题

    我们目前使用带 -F 的 rev-list 查找提交。如果提交主题含有特殊字符，这会有帮助，但也意味着该模式可以匹配行中的任意位置。尤其是，我们已开始采用的一种常见 Fixes: (hash) "subject" 模式，会导致被选中的是 fixup 而不是原提交。

    目前只需改用 regexp（去掉 -F），并在其前面加上转义脱字符，使其只查找行首的字符串。

    如果将来确实需要更复杂的逻辑，我们再考虑。

    Message-Id: `<1130700f4ae71a93d9887af35cf105731219f057.1721062136.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 98ad5fcc88ab
  - 15 Jul 2024
  - Michael S. Tsirkin
  - makediff: cherry-pick 表格环境变更

    latexdiff 无法处理环境名称变更。现对此更改执行 cherry-pick，以免 latexdiff 混淆。

    Fixes: 72a91e6 ("admin: Prepare table for multipage listing")

    Message-Id: `<c210d1bf4c64145ad3aae7155ef6050433f23346.1721062136.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 849b421941a4
  - 15 Jul 2024
  - Michael S. Tsirkin
  - admin: 改用 tabularx

    xltabular 似乎会让 htlatex 混淆。改用较旧的 tabularx；它似乎足以满足我们的用途。

    Message-Id: `<29ebb999f6d3808edbf32cd6e95b69fefc1a6e34.1721062136.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 8e81624195ba
  - 15 Jul 2024
  - Michael S. Tsirkin
  - admin-cmds-device-parts: 改用 tabularx

    xltabular 似乎会让 htlatex 混淆。改用较旧的 tabularx；它似乎足以满足我们的用途。

    Message-Id: `<bd3cf4e620485271d777f9cfc51d1ae9ee1b8169.1721062136.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 886fc333de8b
  - 15 Jul 2024
  - Michael S. Tsirkin
  - device-parts: 改用 tabularx

    xltabular 似乎会让 htlatex 混淆。改用较旧的 tabularx；它似乎足以满足我们的用途。

    Message-Id: `<00f72154c624fbbe8c3da9dbdb4e4369c36b7f10.1721062136.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - a5fb7b5edd8a
  - 15 Jul 2024
  - Michael S. Tsirkin
  - admin-cmds-resource-objects: 改用 tabularx

    xltabular 似乎会让 htlatex 混淆。改用较旧的 tabularx；它似乎足以满足我们的用途。

    Message-Id: `<3f7be88a42af0a384621ef07b65c7a31755ef42e.1721062136.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 459f1aa9ef74
  - 15 Jul 2024
  - Michael S. Tsirkin
  - virtio: 用 ltablex 替换 xltabular

    既然现在只使用 tabularx，就改用 ltablex，使 tabularx 表格能够正确分页。

    Message-Id: `<15b11ce5ac9bbe1aaa7818403b999ff39c74a479.1721062136.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - e48de848f976
  - 15 Jul 2024
  - Michael S. Tsirkin
  - makediff: cherry-pick 改用 tabularx 的更改

    Message-Id: `<88cdb7020f5b2771a6d201b1f65005da97e54f16.1721062136.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 6c2340547951
  - 15 Jul 2024
  - Michael S. Tsirkin
  - admin: 去掉标签中的下划线

    我们多次发现，生成 HTML 时，标签中的下划线会干扰 latexdiff 的处理，导致以下错误。

    ```text
    ! Missing \endcsname inserted.
    <to be read again>
                       \unhbox
    ....

    ?
    ! Emergency stop.
    <to be read again>
                       \unhbox
    ```

    为修复此问题，将标签中的下划线改为连字符。

    Message-Id: `<3e773fcfd4246e66e6f39d3be95d2c0335e34532.1721062136.git.mst@redhat.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 2a5a957a2571
  - 23 Oct 2024
  - Viresh Kumar
  - virtio-transport: 添加一节来定义强制性的传输要求

    目前的 virtio 文档缺少一组适用于所有传输的通用要求。在集成对一种新传输的支持时，定义这些通用要求可能会有所帮助。

    本节概述任何传输方式都必须遵守的基本要求。

    Signed-off-by: Viresh Kumar \<viresh.kumar@linaro.org\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/201>

    Reviewed-by: Stefano Garzarella \<sgarzare@redhat.com\>

    Link: <https://lore.kernel.org/r/4c24ede14e2545b2e9c69e7d9b79dc15744fd965.1723647318.git.viresh.kumar@linaro.org>
* - 1d388440700d
  - 23 Oct 2024
  - Parav Pandit
  - device-parts: editorial: 添加遗漏的 struct 关键字

    定义中遗漏了 'struct' 关键字。现予以补上。

    Branch: virtio-1.4

    Fixes: aa4f6f06 ("admin: Add admin commands for device parts")

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/20240916030835.68178-2-parav@nvidia.com>
* - 9081da1f1e58
  - 23 Oct 2024
  - Parav Pandit
  - device-parts: editorial: 修正元数据类型名称

    此说明针对类型 VIRTIO_ADMIN_CMD_DEV_PARTS_METADATA_TYPE_LIST；但它引用了不存在的定义。现予以更正。

    Branch: virtio-1.4

    Fixes: aa4f6f069ab3 ("admin: Add admin commands for device parts")

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/205>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/20240916030835.68178-3-parav@nvidia.com>
* - b820c61e4840
  - 23 Oct 2024
  - Parav Pandit
  - crypto: editorial: 修正拼写错误

    修正拼写错误。

    Branch: virtio-1.4

    Fixes: a385dd3366a2 ("virtio-crypto: Add virtio crypto device specification")

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/205>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/20240916030835.68178-4-parav@nvidia.com>
* - ec1845bd5a02
  - 23 Oct 2024
  - Parav Pandit
  - gpu: editorial: 修正拼写错误

    修正拼写错误。

    Branch: virtio-1.4

    Fixes: fed64230bf31 ("Add virtio gpu device specification.")

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/205>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/20240916030835.68178-5-parav@nvidia.com>
* - 9d60d8457df0
  - 23 Oct 2024
  - Parav Pandit
  - common: editorial: 修正拼写错误

    修正拼写错误。

    Branch: virtio-1.4

    Fixes: 5f1a8ac61c15 ("admin: introduce virtio admin virtqueues")

    Fixes: 68f66ff7a3d9 ("content: define what an exported object is")

    Fixes: ef16b644cc25 ("content.tex: spec text converted to latex")

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/205>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/20240916030835.68178-6-parav@nvidia.com>
* - e98070a9573f
  - 03 Nov 2024
  - Albert Esteve
  - content: 为媒体设备预留 ID

    为媒体设备预留设备 ID 49。兼容视频编码器、视频解码器和捕获设备。

    Signed-off-by: Albert Esteve \<aesteve@redhat.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/202>

    Link: <https://lore.kernel.org/r/20240906070833.1949727-1-aesteve@redhat.com>
* - 417fb28849c6
  - 03 Nov 2024
  - Parav Pandit
  - virtio-gpu: 修正拼写错误

    修正拼写错误。

    Fixes: fed64230bf31 ("Add virtio gpu device specification.")

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/192>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>
* - d17c70ab971c
  - 03 Nov 2024
  - Parav Pandit
  - 回退“virtio-gpu: 修正拼写错误”

    回退提交 `417fb28849c6ecac3b18a35e8a154c03f8dba66f` 所做的更改。因提交日志中缺少 Link 而回退。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 4a5df407eca3
  - 03 Nov 2024
  - Parav Pandit
  - virtio-gpu: 修正拼写错误

    修正拼写错误。

    Fixes: fed64230bf31 ("Add virtio gpu device specification.")

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/192>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20241027044457.495730-1-parav@nvidia.com>
* - a1849e31ddeb
  - 25 Nov 2024
  - Juraj Marcin
  - virtio-mem: 引入 VIRTIO_MEM_F_PERSISTENT_SUSPEND

    此前，挂起到深度睡眠状态以及唤醒时的行为并未规定。例如，在 x86 QEMU VM 中，所有设备在唤醒期间都会收到复位请求。这会导致所有已插入的内存块被拔出。因此，当存在已插入的内存且 virtio-mem 设备未通告 VIRTIO_MEM_F_PERSISTENT_SUSPEND 特性标志时，Linux 内核禁止挂起。

    这个新标志用于告知客户机驱动，设备可以正常挂起到深度睡眠状态，并在唤醒后保持已插入的内存块完好无损。Linux 内核 [\[1\]](https://lore.kernel.org/all/20240318120645.105664-1-david@redhat.com/) 和 QEMU [\[2\]](https://lore.kernel.org/all/20240904103722.946194-1-jmarcin@redhat.com/) 均已支持该特性标志。

    \[1\] <https://lore.kernel.org/all/20240318120645.105664-1-david@redhat.com/>

    \[2\] <https://lore.kernel.org/all/20240904103722.946194-1-jmarcin@redhat.com/>

    Reviewed-by: David Hildenbrand \<david@redhat.com\>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Signed-off-by: Juraj Marcin \<jmarcin@redhat.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/207>

    Link: <https://lore.kernel.org/r/20241009090202.10544-2-jmarcin@redhat.com>
* - c8c01f247ef7
  - 25 Nov 2024
  - Parav Pandit
  - device-parts: editorial: 替换重复的部件类型

    设备部件类型 VIRTIO_DEV_PART_VQ_CFG 在说明中重复出现；其中一处本应是 VIRTIO_DEV_PART_VQ_NOTIFY_CFG。现予以修正。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/209>

    Fixes: 617aa2d62a88 ("Signed-off-by: Parav Pandit \<parav@nvidia.com\>")

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/20241020114141.451478-2-parav@nvidia.com>
* - f21f83160cf1
  - 25 Nov 2024
  - Parav Pandit
  - device-parts: 添加设备类型特定的原始选择器

    后续补丁定义设备类型特定的部件。对于这些部件，定义了原始选择器格式，以确保每种设备类型都能准确指定其格式。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/209>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20241020114141.451478-3-parav@nvidia.com>

    注意：合并时将制表符替换为空白字符。
* - b2990c8a6642
  - 25 Nov 2024
  - Parav Pandit
  - virtio-net: 定义与控制 virtqueue 配置相关的设备部件

    virtio-net 驱动通过控制 virtqueue 命令配置设备。目前，设备部件中尚未记录驱动所做的这些配置。

    本系列补丁添加若干此类设备部件，用于表示网络设备特定的配置。

    它通过利用现有的设备部件结构来实现。新增一种通用选择器格式，以支持设备类型特定的设备部件。

    本系列还复用现有的控制 virtqueue 命令结构、字段和值来定义网络设备部件。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/209>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/20241020114141.451478-4-parav@nvidia.com>
* - 8e443f483843
  - 20 Jan 2025
  - Paolo Abeni
  - virtio-net: 澄清 GSO 报文中 NEEDS_CSUM 的语义。

    当前措辞不够明确，可能让人以为还存在额外的嵌套头部。对于 GSO 报文，virtio-net 目前仅支持卸载一个传输层头部的校验和计算。本补丁在驱动和设备两节中都明确了这一点。

    Signed-off-by: Paolo Abeni \<pabeni@redhat.com\>

    Reviewed-by: Jason Wang \<jasowang@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/81034d9f4b12f7bd7aa6f7f5266cb6d551d0823c.1732699986.git.pabeni@redhat.com>
* - 95c085b2f16d
  - 20 Jan 2025
  - Paolo Abeni
  - virtio-net: 澄清封装协议的 DATA_VALID 语义。

    DATA_VALID 允许卸载单层校验和，但当存在一种或多种封装协议时，并未说明卸载的是哪个头部的校验和。

    在这种情况下，客户机操作系统唯一可用的选项是卸载最外层的校验和。这也与现有实现一致。

    明确说明这一约束，以消除歧义，并让后续更改更直接明了。

    Signed-off-by: Paolo Abeni \<pabeni@redhat.com\>

    Reviewed-by: Jason Wang \<jasowang@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/ec6fdbfba2c4fc1969d83799836ebb694a01fb30.1732699986.git.pabeni@redhat.com>
* - 8cd457d8aa82
  - 20 Jan 2025
  - Paolo Abeni
  - virtio-net: 定义 UDP 隧道分段卸载特性

    VIRTIO_NET_HDR_GSO_UDP_TUNNEL_IPV{4,6} 是两个 gso_type 标志，分别允许在 UDPv4 隧道和 UDPv6 隧道上使用 GSO。它们可以在主机侧和客户机侧协商。

    这里要解决的一个约束是，接收到 UDP 隧道 GSO 报文的 virtio 一侧（设备或驱动）必须能够完整重建内层和外层头部的偏移，以便后续进行 GSO。

    为满足这一需求，在 virtio_net 头部中引入新字段：outer_th_offset 和 inner_nh_offset。它们直接映射到对应的头部信息。内层传输头部由（内层）校验和卸载隐含确定。

    需要这些字段，是因为对 UDP 隧道报文执行分段的 virtio 设备硬件实现需要修改外层传输协议（以更新 UDP 长度字段）以及内层网络协议（在 IPv4 情况下更新总长度字段）。

    请注意，分段还需要修改外层网络协议和内层传输协议。前者通过简单的解析即可推断或容易找到，后者则由现有的 csum_start 字段标识。

    请注意，不存在 UDP 隧道类型协商的概念（例如 vxlan、geneve、vxlan-gpe 等），因为 virtio 设备硬件实现可以根据指定的新字段对任意 UDP 隧道执行分段。在相反方向上，如果 virtio 设备硬件实现收到未知或不支持的 UDP 隧道的流量，它不会将线上的报文聚合为 GSO 包。

    Signed-off-by: Paolo Abeni \<pabeni@redhat.com\>

    Reviewed-by: Jason Wang \<jasowang@redhat.com\>

    Link: <https://lore.kernel.org/r/3e1c45071c8cf4efc7ca0ecc7b52a73c6bf983fe.1732699986.git.pabeni@redhat.com>
* - 3fea589bd7c6
  - 20 Jan 2025
  - Paolo Abeni
  - virtio-net: 定义 UDP 隧道校验和卸载特性

    这补充了前一项更改，另外引入了 UDP 隧道校验和卸载特性。

    与普通校验和卸载特性不同，此特性依赖于 UDP 隧道分段可用，因为非 GSO 报文的外层校验和计算开销很小，而此类特性的硬件实现很复杂。

    UDP 隧道校验和卸载不引入额外字段，而是利用 UDP 隧道分段特性引入的外层传输偏移来定位报文内的外层校验和。

    协商 UDP 隧道校验和卸载后：

    - 驱动在 flag 字段中设置 VIRTIO_NET_HDR_F_UDP_TUNNEL_CSUM 位，以请求外层 UDP 校验和卸载。该位不在 gso_type 字段内分配，以免那里的空间耗尽。

    - 在设备 -> 驱动方向上，扩展 VIRTIO_NET_HDR_F_DATA_VALID 位的语义，使其同时涵盖内层和外层校验和验证。

    Signed-off-by: Paolo Abeni \<pabeni@redhat.com\>

    Reviewed-by: Jason Wang \<jasowang@redhat.com\>

    Link: <https://lore.kernel.org/r/e87cf0c61f5ea3783cea0bcc4ea74f6e73f453d7.1732699986.git.pabeni@redhat.com>
* - 14d3f88cfd77
  - 03 Feb 2025
  - Parav Pandit
  - virtio-net: 修正以避免使用保留特性位

    Fixes 标签中列出的补丁错误地使用了保留特性位。现将它们改为使用明确定义的设备特定范围。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/212>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/213>

    Fixes: 8cd457d8aa82 ("virtio-net: define UDP tunnel segmentation offload feature")

    Fixes: 3fea589bd7c6 ("virtio-net: define UDP tunnel checksum offload feature")

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Cornelia Huck \<cohuck@redhat.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Link: <https://lore.kernel.org/r/20250126062058.13695-1-parav@nvidia.com>
* - 124fcd0e97f2
  - 24 Feb 2025
  - Steffen Trumtrar
  - virtio-net: 修正接收缓冲区大小的笔误

    提交 00806815385340dd411cc67df3f6837935bb5e26 在依赖 VIRTIO_NET_F_HASH_REPORT 协商的 struct virtio_net_hdr 大小计算中引入了一个细微笔误。

    未协商 VIRTIO_NET_F_HASH_REPORT 时，该结构体比协商该特性时更小。这种混淆只出现在一处；其他所有出现位置的大小都正确。

    修正这个笔误。

    Fixes: 008068153853 ("virtio-net: Fix receive buffer size calculation text")

    Signed-off-by: Steffen Trumtrar \<s.trumtrar@pengutronix.de\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/216>

    Link: <https://lore.kernel.org/r/20250207-v1-4-topic-virtio-net-receive-buffer-fix-v1-1-efcef167d6bc@pengutronix.de>
* - a9b942e043d2
  - 10 Mar 2025
  - Parav Pandit
  - virtio-net: 将 selectors_limit 重命名为 classifiers_limit

    分类器对象由一个或多个选择器组成。每个分类器对象的选择器数量已经在字段 selectors_per_classifier_limit 中注明。

    字段 selectors_limit 旨在表示分类器对象的限额。因此，将其重命名为 classifiers_limit。

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/215>

    Fixes: 3b7b7371dbed ("virtio-net: Add flow filter device and driver requirements")

    Fixes: 899bb0ca24d8 ("virtio-net: Add flow filter capability")

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250215061158.21053-1-parav@nvidia.com>
* - 4c73a709a17a
  - 10 Apr 2025
  - Parav Pandit
  - conformance: 添加遗漏的 virtqueue 复位一致性引用

    添加对 virtqueue 复位相关一致性要求的遗漏引用。

    （从提交 925b42e3f72fdd113a5e4cc219b739c2c74dba23 摘取）

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    [CH：作为编辑性更改推送]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-2-mvaralar@redhat.com>
* - 82b431347a5d
  - 10 Apr 2025
  - Parav Pandit
  - packed-ring: 将主机、客户机改为设备、驱动

    紧凑式环一节的其余部分已使用“设备”和“驱动”这两个术语。现将引言中的“主机”和“客户机”也分别改为“设备”和“驱动”。

    （从提交 68d5cc4fe4081a49235885005647b095b7965c0b 摘取）

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    [CH：作为编辑性更新推送]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-3-mvaralar@redhat.com>
* - 32a7417c4e99
  - 10 Apr 2025
  - Parav Pandit
  - description: 避免拆开单词 virtqueue

    不要拆开单词 virtqueue。

    （从提交 4cb03b12dc951f0152cd2cd9c79b24492e174e43 摘取）

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    [CH：作为编辑性更改应用]

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-4-mvaralar@redhat.com>
* - 36e90609bf5c
  - 10 Apr 2025
  - Haixu Cui
  - content: 将 SPI master 重命名为 SPI controller

    SPI master 是过时术语，应使用 SPI controller。

    （从提交 bb11bf9b25cc86c6ff02bf9f243da55b0d383a32 摘取）

    Signed-off-by: Haixu Cui \<quic_haixcui@quicinc.com\>

    Reviewed-by: Viresh Kumar \<viresh.kumar@linaro.org\>

    Signed-off-by: Cornelia Huck \<cohuck@redhat.com\>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-5-mvaralar@redhat.com>
* - 8297084d5fcd
  - 10 Apr 2025
  - Parav Pandit
  - virtio-blk: 修正 num_queues 字段的数据类型

    将 num_queues 字段的字节序更正为小端序。

    （从提交 18e47c01207b2983a7dfd1e2c7de1bdc408d391a 摘取）

    Suggested-by: Max Gurtovoy \<mgurtovoy@nvidia.com\>

    Reviewed-by: Max Gurtovoy \<mgurtovoy@nvidia.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Stefano Garzarella \<sgarzare@redhat.com\>

    Reviewed-by: Stefan Hajnoczi \<stefanha@redhat.com\>

    Message-Id: `<20240521122119.2004071-1-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-6-mvaralar@redhat.com>
* - a22cd3e8f6f4
  - 10 Apr 2025
  - Parav Pandit
  - virtio-net: 修正接收缓冲区大小的计算说明

    接收缓冲区的大小取决于协商的特性。

    原文中针对 IPv6 的计算有误，还遗漏了 VIRTIO_NET_F_HASH_REPORT 特性。

    [\[1\]](https://github.com/oasis-tcs/virtio-spec/issues/170) 已报告遗漏 VIRTIO_NET_F_HASH_REPORT 的问题，但还需要修正 IPv6 有效载荷长度的计算。

    这两项修正涉及同一条要求，因此又创建了一个新问题 [\[2\]](https://github.com/oasis-tcs/virtio-spec/issues/183)。

    本补丁作了以下修正。

    1. 补上 `struct virtio_net_hdr` 的字段标注。
    2. 修正客户机使用 GSO 时接收缓冲区大小的计算，将 IPv6 有效载荷长度计入其中。
    3. 对冠词的用法稍作修正。
    4. 改写这条要求。由于 `virtio_ndr_hdr`[^tn-changelog-net-hdr] 取决于协商的特性，先说明 `struct virtio_net_hdr` 的大小。

    \[1\] <https://github.com/oasis-tcs/virtio-spec/issues/170>

    \[2\] <https://github.com/oasis-tcs/virtio-spec/issues/183>

    （从提交 00806815385340dd411cc67df3f6837935bb5e26 摘取）

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/170>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/183>

    Reviewed-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240606102014.2103986-2-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-7-mvaralar@redhat.com>
* - 25d81013b392
  - 10 Apr 2025
  - Parav Pandit
  - virtio-net: 澄清发送方向 struct virtio_net_hdr 的大小

    VIRTIO_NET_F_HASH_REPORT 只适用于接收方向。不过，引入该特性时漏掉了一点。协商 VIRTIO_NET_F_HASH_REPORT 后，发送报文时也需要使用较大的 `struct virtio_net_hdr`。

    本补丁对此作了明确说明。

    （从提交 bf0fdf8ba828b694a22c44d45cb3fd34cf813e99 摘取）

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/183>

    Reviewed-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240606102014.2103986-3-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-8-mvaralar@redhat.com>
* - fb926ab38216
  - 10 Apr 2025
  - Parav Pandit
  - virtio-net: 将 virtio_net_hdr 标注为字段

    有几处遗漏了 struct virtio_net_hdr 的字段标注。现予以补上。

    （从提交 6abd42fd2398718ff689dc51fa93d38ede97be8f 摘取）

    Reviewed-by: Xuan Zhuo \<xuanzhuo@linux.alibaba.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20240606102014.2103986-4-parav@nvidia.com>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-9-mvaralar@redhat.com>
* - b16f382569e1
  - 10 Apr 2025
  - Martin Kröning
  - virtio_pci_cap64: 说明 offset_hi、length_hi 的字节序

    尽管能力介绍中写着“此 virtio 结构能力使用小端格式”，但最好明确说明 offset_hi 和 length_hi 的字节序。

    （从提交 9b3129fe72360a78e76b6dd890d3abc5a45fa915 摘取）

    Signed-off-by: Martin Kröning \<martin.kroening@eonerc.rwth-aachen.de\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/196>

    Message-Id: `<DF89BB0F-6BA4-4DAB-AEC3-03AAF858EC8E@eonerc.rwth-aachen.de>`

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-10-mvaralar@redhat.com>
* - 376348fe4047
  - 10 Apr 2025
  - Parav Pandit
  - gpu: editorial: 修正拼写错误

    修正拼写错误。

    （从提交 ec1845bd5a0261a65e29137f949ba03bf2fb44e2 摘取）

    Branch: virtio-1.4

    Fixes: fed64230bf31 ("Add virtio gpu device specification.")

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/205>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/20240916030835.68178-5-parav@nvidia.com>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-11-mvaralar@redhat.com>
* - 12289b0cf007
  - 10 Apr 2025
  - Paolo Abeni
  - virtio-net: 澄清 GSO 报文中 NEEDS_CSUM 的语义。

    当前措辞不够明确，可能让人以为还存在额外的嵌套头部。对于 GSO 报文，virtio-net 目前仅支持卸载一个传输层头部的校验和计算。本补丁在驱动和设备两节中都明确了这一点。

    （从提交 8e443f483843c3d42a4128778f1c7548a02c48bf 摘取）

    Signed-off-by: Paolo Abeni \<pabeni@redhat.com\>

    Reviewed-by: Jason Wang \<jasowang@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/81034d9f4b12f7bd7aa6f7f5266cb6d551d0823c.1732699986.git.pabeni@redhat.com>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-12-mvaralar@redhat.com>
* - d3c2f14d3406
  - 10 Apr 2025
  - Paolo Abeni
  - virtio-net: 澄清封装协议的 DATA_VALID 语义。

    DATA_VALID 允许卸载单层校验和，但当存在一种或多种封装协议时，并未说明卸载的是哪个头部的校验和。

    在这种情况下，客户机操作系统唯一可用的选项是卸载最外层的校验和。这也与现有实现一致。

    明确说明这一约束，以消除歧义，并让后续更改更直接明了。

    （从提交 95c085b2f16de4bcdcae9c42d7828d9b8efc7836 摘取）

    Signed-off-by: Paolo Abeni \<pabeni@redhat.com\>

    Reviewed-by: Jason Wang \<jasowang@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Link: <https://lore.kernel.org/r/ec6fdbfba2c4fc1969d83799836ebb694a01fb30.1732699986.git.pabeni@redhat.com>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-13-mvaralar@redhat.com>
* - 16718cb6912a
  - 10 Apr 2025
  - Steffen Trumtrar
  - virtio-net: 修正接收缓冲区大小的笔误

    提交 00806815385340dd411cc67df3f6837935bb5e26 在依赖 VIRTIO_NET_F_HASH_REPORT 协商的 struct virtio_net_hdr 大小计算中引入了一个细微笔误。

    未协商 VIRTIO_NET_F_HASH_REPORT 时，该结构体比协商该特性时更小。这种混淆只出现在一处；其他所有出现位置的大小都正确。

    修正这个笔误。

    （从提交 124fcd0e97f209aab19639e7369116d99ede22a2 摘取）

    Fixes: 008068153853 ("virtio-net: Fix receive buffer size calculation text")

    Signed-off-by: Steffen Trumtrar \<s.trumtrar@pengutronix.de\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Acked-by: Michael S. Tsirkin \<mst@redhat.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/216>

    Link: <https://lore.kernel.org/r/20250207-v1-4-topic-virtio-net-receive-buffer-fix-v1-1-efcef167d6bc@pengutronix.de>

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250401133543.801184-14-mvaralar@redhat.com>
* - 8d76f64d2198
  - 20 May 2025
  - Kommula Shiva Shankar
  - virtio-net: 引入一个新字段以指明外层网络头部偏移

    本补丁在 virtio_net_hdr 中引入一个新字段 outer_nh_offset，并新增一个网络设备特性 VIRTIO_NET_F_OUT_NET_HEADER。

    目前，驱动在执行校验和卸载和分段卸载时，缺少一个专用字段来向设备表明网络头部的起始位置。这要求设备在数据路径中读取报文，会显著影响性能。此外，某些硬件实现需要知道外层 L3 偏移（即 L2 长度），以便进行内联 IPsec 硬件加速。

    为解决这一限制，我们提议在 virtio_net_hdr 中引入一个新字段，名为 outer_nh_offset。

    outer_nh_offset 表示从报文起始位置到外层网络头部起始位置的字节偏移。

    这个问题此前在邮件列表的另一个讨论串中简要讨论过，见这里：<https://lore.kernel.org/all/DM4PR18MB4269FAAC3CFC7E57E25DFBD2DF8B2@DM4PR18MB4269.namprd18.prod.outlook.com/>

    **[v4](https://lore.kernel.org/virtio-comment/20250304075955.208450-1-kshankar@marvell.com/) → v5**

    - 向 virtio_net_hdr 添加填充字节，以确保 64b 对齐。
    - 处理了待办的审查意见。

    **[v3](https://lore.kernel.org/all/20250217172509.107212-1-kshankar@marvell.com) → v4**

    - 移除了新标志与现有标志的联合体，改为在 virtio-net 头部中作为独立字段添加。
    - 将 out_nh_offset 重命名为 outer_nh_offset，以与其他字段保持一致。
    - 对提交说明进行了拼写检查。

    **[v2](https://lore.kernel.org/all/20250128142152.3662988-1-kshankar@marvell.com/) → v3**

    - 变基到 virtio-1.4。
    - 处理了与措辞相关的待办审查意见。

    **[v1](https://lore.kernel.org/virtio-comment/20250114171636.3175670-1-kshankar@marvell.com/) → v2**

    - 明确说明只有在存在有效的网络头部时才能设置 out_nh_offset。
    - 更新了 RX 方向上 out_nh_offset 的用法。
    - 小幅清理了措辞。

    Signed-off-by: Kommula Shiva Shankar \<kshankar@marvell.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/222>

    Link: <https://lore.kernel.org/r/20250401195655.486230-1-kshankar@marvell.com>
* - fa12149158bb
  - 20 May 2025
  - Aiswarya Cyriac
  - 为 Virtio USB 控制器设备预留设备 ID 49

    Virtio USB 控制器设备是一种双角色设备，可以作为 USB 主机控制器或 USB 设备控制器，也可以同时支持两种角色。此外，该设备支持在 USB 主机和设备之间切换角色。

    Signed-off-by: Aiswarya Cyriac \<quic_acyriac@quicinc.com\>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/211>

    Link: <https://lore.kernel.org/r/20241129111325.952-1-quic_acyriac@quicinc.com>
* - c7553a71b7eb
  - 04 Jun 2025
  - Srujana Challa
  - virtio-crypto: 添加 IPsec 服务操作和能力

    本次提交为加密设备引入 IPsec 服务操作，从而支持卸载 IPsec 处理。

    能力：

    1. IPsec 资源能力（VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP）：表示设备的 IPsec 资源限额，例如出站和入站安全关联（SA）的数量。
    2. IPsec SA 能力（VIRTIO_CRYPTO_IPSEC_SA_CAP）：指定受支持的 IPsec 模式，以及受支持的加密算法、认证算法、IPsec 选项和防重放窗口大小。

    Signed-off-by: Srujana Challa \<schalla@marvell.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/226>

    Link: <https://lore.kernel.org/r/20250429131953.1949757-2-schalla@marvell.com>
* - 9d2cf8dae5f7
  - 04 Jun 2025
  - Srujana Challa
  - virtio-crypto: 为 IPsec 出站和入站 SA 添加资源对象

    本次提交引入资源对象，使驱动/设备能够为入站和出站两个方向创建 IPsec 安全关联（SA）。

    IPsec SA 对象包含报文出站和入站处理所需的基本参数，例如 SPI、隧道头部、IPsec 模式、IPsec 选项以及加密/认证特定的数据。

    Signed-off-by: Srujana Challa \<schalla@marvell.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/226>

    Link: <https://lore.kernel.org/r/20250429131953.1949757-3-schalla@marvell.com>
* - 4e0baa89787f
  - 04 Jun 2025
  - Srujana Challa
  - virtio-crypto: 向数据请求添加新 IPsec 操作码

    添加新的 IPsec 操作码 VIRTIO_CRYPTO_IPSEC_OUTBOUND 和 VIRTIO_CRYPTO_IPSEC_INBOUND，并为 IPsec 数据处理定义操作码特定的数据结构。

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Srujana Challa \<schalla@marvell.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/226>

    Link: <https://lore.kernel.org/r/20250429131953.1949757-4-schalla@marvell.com>
* - dac8e793bae1
  - 04 Jun 2025
  - Srujana Challa
  - virtio-crypto: 为 IPsec 操作添加设备和驱动要求

    为 IPsec 操作添加设备和驱动要求。

    Signed-off-by: Srujana Challa \<schalla@marvell.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/226>

    Link: <https://lore.kernel.org/r/20250429131953.1949757-5-schalla@marvell.com>
* - 45809a3045e5
  - 04 Jun 2025
  - Srujana Challa
  - virtio-net: 添加 IPsec 操作、能力和资源对象

    本次提交为网络设备引入 IPsec 操作以及相关能力和资源对象。这支持在发送前和接收后卸载 IPsec 处理，从而提供内联卸载能力。

    能力：

    1. IPsec 资源能力（VIRTIO_CRYPTO_IPSEC_RESOURCE_CAP）：表示设备的 IPsec 资源限额，例如加密和解密安全关联（SA）的数量。
    2. IPsec SA 能力（VIRTIO_CRYPTO_IPSEC_SA_CAP）：指定受支持的 IPsec 模式，以及受支持的加密算法、认证算法、IPsec 选项和防重放窗口大小。

    资源对象：
    1. VIRTIO_NET_RESOURCE_OBJ_IPSEC_OUTB_SA
    2. VIRTIO_NET_RESOURCE_OBJ_IPSEC_INB_SA

    这些 IPsec SA 资源对象包含报文加密和解密所需的参数，包括 SPI、隧道头部、IPsec 模式、IPsec 选项，以及加密和认证专用的元数据。

    本补丁引用 Virtio-crypto IPsec 服务操作的能力、资源对象数据结构和加密算法定义，以避免重复；不过，管理命令类型值在 Virtio-crypto 与 Virtio-net 之间不同。

    Signed-off-by: Srujana Challa \<schalla@marvell.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/227>

    Link: <https://lore.kernel.org/r/20250520121924.2169258-2-schalla@marvell.com>
* - a9604face331
  - 04 Jun 2025
  - Srujana Challa
  - virtio-net: 为 IPsec 添加新的流过滤器选择器和动作

    此更新引入一个新的流过滤器选择器来匹配 ESP 头部，并为 IPsec 处理添加一个新的流过滤器动作。

    Signed-off-by: Srujana Challa \<schalla@marvell.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/227>

    Link: <https://lore.kernel.org/r/20250520121924.2169258-3-schalla@marvell.com>
* - fd15f89a870f
  - 04 Jun 2025
  - Srujana Challa
  - virtio-net: 扩展 virtio_net_hdr 以支持 IPsec

    向 virtio_net_hdr 添加 IPsec 资源对象标识符，以分别标识 tx 和 rx 侧的加密/解密操作，同时添加标志。

    Signed-off-by: Srujana Challa \<schalla@marvell.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/227>

    Link: <https://lore.kernel.org/r/20250520121924.2169258-4-schalla@marvell.com>
* - a0b809a7ddbd
  - 04 Jun 2025
  - Srujana Challa
  - virtio-net: 添加 IPsec 操作的设备和驱动要求

    为 IPsec 操作添加设备和驱动要求。

    Signed-off-by: Srujana Challa \<schalla@marvell.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/227>

    Link: <https://lore.kernel.org/r/20250520121924.2169258-5-schalla@marvell.com>
* - c5e5810cb6cb
  - 09 Jul 2025
  - Albert Esteve
  - virtio-media: 添加 virtio 媒体设备规范

    Virtio-media 是将 V4L2 UAPI 封装进 virtio 的一种机制，能够虚拟化 V4L2 所支持的任意视频设备。

    请注意，virtio-media 不要求在主机侧或客户机侧使用 V4L2 设备驱动——V4L2 仅用作主机与客户机之间的协议，双方都可以自由地在它和任何自己想用的模型之间进行转换。

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Reviewed-by: Alexandre Courbot \<gnurou@gmail.com\>

    Signed-off-by: Albert Esteve \<aesteve@redhat.com\>
* - 340d076eee2a
  - 15 Jul 2025
  - Zhu Lingshan
  - virtio: 重新排列设备状态位

    本次提交将设备状态位按升序排列。

    Signed-off-by: Zhu Lingshan \<lingshan.zhu@amd.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/229>

    Reviewed-by: Jason Wang \<jasowang@redhat.com\>

    Link: <https://lore.kernel.org/r/20250704101739.354522-2-lingshan.zhu@amd.com>
* - b1d6ef63b9f0
  - 15 Jul 2025
  - Zhu Lingshan
  - virtio: 记录特性位 42

    本次提交补充了特性位 42（VIRTIO_NET_F_GUEST_RSC6）的说明。

    Signed-off-by: Zhu Lingshan \<lingshan.zhu@amd.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: 94384142 ("content: Declare virtio-net legacy feature bits 41-42")

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/229>

    Reviewed-by: Jason Wang \<jasowang@redhat.com\>

    Link: <https://lore.kernel.org/r/20250704101739.354522-3-lingshan.zhu@amd.com>
* - f219feffa995
  - 15 Jul 2025
  - Zhu Lingshan
  - virtio: 引入 SUSPEND 和 RESUME 特性

    本次提交允许驱动通过新增的设备状态位 SUSPEND 挂起设备，再通过重新设置设备状态中的 DRIVER_OK 位恢复设备运行。

    Signed-off-by: Zhu Lingshan \<lingshan.zhu@amd.com\>

    Signed-off-by: Jason Wang \<jasowang@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/229>

    Link: <https://lore.kernel.org/r/20250704101739.354522-4-lingshan.zhu@amd.com>
* - 6275e115286b
  - 15 Jul 2025
  - Parav Pandit
  - virtio-net: 修复 IPsec 损坏的一致性链接

    修复 ipsec 设备和驱动要求中损坏的一致性链接。

    Fixes: a0b809a7ddbd ("virtio-net: Add IPsec operation device and driver requirements")

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250709140049.507870-1-parav@nvidia.com>
* - 65645f272406
  - 22 Sep 2025
  - Peter Hilber
  - virtio-rtc: 添加初始设备规范

    virtio-rtc 设备通过一个或多个时钟提供当前时间信息。因此，它是一种实时时钟（RTC）设备。

    该设备的规范性声明将在下一个补丁中给出。

    对于该设备，有一个正在合入上游的 Linux 内核驱动补丁系列，以及一个专有设备实现。

    其他事项

    -------------

    规范并未规定驱动应如何解释时钟读数，尤其也没有规定如何进行时钟同步。

    该设备使用原先的“Timer/Clock”设备 ID，该 ID 已经是规范的一部分。该设备 ID 很久以前就已注册，据作者所知应当未被使用。对于侧重于当前时间的设备，经认定“RTC”是最好的名称。

    Signed-off-by: Peter Hilber \<quic_philber@quicinc.com\>

    Link: <https://lore.kernel.org/r/20250710090648.1711-3-quic_philber@quicinc.com>
* - f111987e3ff6
  - 22 Sep 2025
  - Peter Hilber
  - virtio-rtc: 添加初始规范性声明

    为初始设备规范添加规范性声明。

    Signed-off-by: Peter Hilber \<quic_philber@quicinc.com\>

    Link: <https://lore.kernel.org/r/20250710090648.1711-4-quic_philber@quicinc.com>
* - 0a6a441c3658
  - 22 Sep 2025
  - Peter Hilber
  - virtio-rtc: 添加闹钟特性

    添加 VIRTIO_RTC_F_ALARM 特性（不含规范性声明）。

    预期用例是：驱动需要在到达闹钟时间时作出反应，但在闹钟时间，驱动可能处于睡眠状态或已关机。此时，闹钟特性可以唤醒并通知驱动。闹钟可能在设备复位后继续保留。

    特殊之处

    -------------

    与通常的闹钟不同，支持闹钟的 virtio-rtc 时钟可以随时自主跳变：在驱动开始处理闹钟通知之前，闹钟可能已经从“已到期”变回“未到期”。

    为解决上述问题以及设备复位问题，以如下方式定义“闹钟到期”：使驱动始终有机会响应闹钟，并且始终由设备负责通知驱动闹钟已到期。

    提供 VIRTIO_RTC_REQ_SET_ALARM_ENABLED 请求，是为了让 Linux ioctl RTC_AIE_ON 和 RTC_AIE_OFF 只需发出一个请求。

    Signed-off-by: Peter Hilber \<quic_philber@quicinc.com\>

    Link: <https://lore.kernel.org/r/20250710090648.1711-5-quic_philber@quicinc.com>
* - f978e0727353
  - 22 Sep 2025
  - Peter Hilber
  - virtio-rtc: 为闹钟特性添加规范性声明

    为先前添加的闹钟特性添加规范性声明。

    Signed-off-by: Peter Hilber \<quic_philber@quicinc.com\>

    Link: <https://lore.kernel.org/r/20250710090648.1711-6-quic_philber@quicinc.com>
* - 928d969251bf
  - 23 Sep 2025
  - Matias Ezequiel Vara Larsen
  - git-publish: 添加配置档案

    添加 git-publish 配置档案，并说明如何使用它。

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Reviewed-by: Stefano Garzarella \<sgarzare@redhat.com\>

    Reviewed-by: Albert Esteve \<aesteve@redhat.com\>

    Acked-by: Cornelia Huck \<cohuck@redhat.com\>

    Link: <https://lore.kernel.org/r/20250305164546.1484029-1-mvaralar@redhat.com>
* - d9742cb7b26c
  - 26 Sep 2025
  - Matias Ezequiel Vara Larsen
  - README.md: 添加用于 TC 投票请求的示例邮件

    Signed-off-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250320114326.2075821-1-mvaralar@redhat.com>
* - 63aaa4bd96be
  - 13 Oct 2025
  - Parav Pandit
  - 合并分支 'virtio-1.4'

    解决了网络设备描述中的冲突。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 58ae15e84c02
  - 28 Oct 2025
  - Parav Pandit
  - edit: 移除旧变更日志

    为 1.4 准备变更日志文件，因此移除旧的变更日志，并将其移至 cl-cs05.tex。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20251027174756.56284-2-parav@nvidia.com>`
* - 9f903b20b702
  - 28 Oct 2025
  - Parav Pandit
  - edit: 为 1.4 添加变更日志

    添加 1.4 的变更日志。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20251027174756.56284-3-parav@nvidia.com>`
* - b4899d24cd09
  - 28 Oct 2025
  - Parav Pandit
  - edit: 移除特殊字符的标注

    PDF 生成解析在遇到其中列出的特殊字符标注时会报错。现从变更日志中移除此类标注。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Message-Id: `<20251027174756.56284-4-parav@nvidia.com>`
* - 5e4a575fc2d1
  - 28 Oct 2025
  - Michael S. Tsirkin
  - 删除生成的文件

    以下文件由工具生成。

    ```text
    virtio-v1.3-csd01.aux
    virtio-v1.3-csd01.log
    virtio-v1.3-csd01.out
    virtio-v1.3-csd01.pdf
    virtio-v1.3-csd01.toc
    ```

    这些文件本就不应出现在代码树中，现予以删除。

    Fixes: 63aaa4b ("Merge branch 'virtio-1.4'")

    Cc: "Parav Pandit" \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 21e81faef360
  - 06 Nov 2025
  - Michael S. Tsirkin
  - virtio-html: 添加遗漏的 makeatother

    针对 F21 的一项变通措施添加了 `\makeatletter`，却没有添加 `\makeatother`。

    我没有看到这方面有什么具体问题，但理论上它可能会干扰某些宏包。

    修正这一点。

    Fixes: 86e51b4 ("html: work around bug in html generation")

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - 563b6c8abb59
  - 07 Nov 2025
  - Michael S. Tsirkin
  - editorial: 在 diff 中抑制 noitem 错误

    latexdiff 在删除列表时往往会留下空的 `itemize` 或 `enumerate` 环境。下面是一个例子。

    ```text
    \begin{itemize}%DIFAUXCMD
    %DIFDELCMD <   \item rx_usecs: Maximum number of usecs to delay a RX notification.
    %DIFDELCMD <
    %DIFDELCMD <   \item rx_max_packets: Maximum number of packets to receive before a RX notification.
    \end{itemize}%DIFAUXCMD
    ```

    这会导致 LaTeX 报错并中止。

    ```text
    Something's wrong--perhaps a missing \item
    ```

    为解决这一问题，本补丁抑制了该错误。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>
* - f9abfd55cb66
  - 07 Nov 2025
  - Sergio Lopez
  - virtio-gpu: 支持 blob 对齐信息

    越来越多的机器支持多种页大小；在这些机器上，主机和客户机可能以不同的页大小运行。此外，有些物理设备要求其内存以特定粒度运行。

    在这些情况下，如果要使用共享内存区域，设备和驱动必须以相同的粒度操作，否则设备可能无法满足驱动发送的请求。

    对于 GPU 设备，这会影响 blob 的创建和映射。为解决该问题，允许设备通过扩展设备配置字段“blob_alignment”并引入 VIRTIO_GPU_F_BLOB_ALIGNMENT 特性，对 blob 资源要求特定的对齐约束。

    Signed-off-by: Sergio Lopez \<slp@redhat.com\>
* - b2741ed3bfa9
  - 07 Nov 2025
  - Parav Pandit
  - virtio-gpu: 修复遗漏的驱动一致性文件

    Fixes 标签中引用的补丁遗漏了驱动一致性文件。现予以补上。

    Fixes: f52fb20cbe38 ("virtio-gpu: support blob alignment information")

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>

    Reviewed-by: Matias Ezequiel Vara Larsen \<mvaralar@redhat.com\>

    Link: <https://lore.kernel.org/r/20250614181302.277794-1-parav@nvidia.com>
* - 8494bb93333f
  - 07 Nov 2025
  - Parav Pandit
  - virtio-crypto: editorial: 修复损坏的标签链接

    修复指向资源对象的失效链接。

    Fixes: c7553a71b7eb ("virtio-crypto: Add IPsec service operation and Capabilities")

    Reported-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - e8557d8d3360
  - 07 Nov 2025
  - Parav Pandit
  - changelog: 添加 1.2 和 1.3 的变更日志

    为存档目的，添加从 1.2 版到 1.3 版的变更日志。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 521d5cccc608
  - 07 Nov 2025
  - Parav Pandit
  - gitlog: 给脚本添加可执行权限

    gitlog.pl 是生成变更日志的脚本。使其可执行。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 4e2a6b93be64
  - 07 Nov 2025
  - Parav Pandit
  - acknowledgements: 更新 1.4 的致谢

    将部分姓名移到以往版本的章节中，并添加新贡献者的姓名等。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 0bad6c8dc8b7
  - 07 Nov 2025
  - Parav Pandit
  - changelog: 为更多 1.4 补丁更新变更日志

    进一步更新变更日志，以补充遗漏的 IPsec、GPU blob 和其他编辑性补丁。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 14b4403e30c5
  - 10 Nov 2025
  - Parav Pandit
  - virtio-net: editorial: 修复损坏的标签链接

    修复指向加密出站 SA 资源对象的失效链接。

    Fixes: fd15f89a870f ("virtio-net: extend virtio_net_hdr for IPsec support")

    Reported-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 9e065a90dd47
  - 11 Nov 2025
  - Parav Pandit
  - editorial: 新增一位主席和一位编辑

    添加 Matias 为主席，Parav 为编辑。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 0d71ab85e916
  - 11 Nov 2025
  - Parav Pandit
  - editorial: 更新新的 OASIS Open 链接

    OASIS 最近更新了指向 virtio TC 社区的链接。现更新为该链接。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 9191b1e7e27b
  - 13 Nov 2025
  - Parav Pandit
  - changelog: 为更多 1.4 补丁更新变更日志

    进一步更新变更日志，以补充致谢和其他编辑性补丁。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 7672c71eeb65
  - 13 Nov 2025
  - Parav Pandit
  - REVISION: 更新到 1.4

    将修订版本更新为 1.4 工作草案，并更新其日期。由于 1.3 从未发布，差异生成仍以 1.2 的最后一版为准。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - f6c548ff7182
  - 16 Nov 2025
  - Parav Pandit
  - editorial: 移除带井号标签的超链接

    替换后的超链接包含井号字符，会导致差异生成失败。

    这是因为生成差异时会在 `href` 内插入 `DIFadd` 和 `DIFdel` 命令。

    这会导致宏展开时递归过深，从而引发下面的错误。为此，生成差异时跳过这项小改动。

    移除其他已合入 master 分支的补丁。

    ```text
    ! TeX capacity exceeded, sorry [input stack size=10000].

    \@setfontsize #1#2#3->\@nomath #1 \ifx \protect

    \@typeset@protect \let \@curr... l.577 ...delines/tc-process#wpComponentsCompLang}.
    ```

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 92a4614ac9f7
  - 16 Nov 2025
  - Parav Pandit
  - editorial: 避免 `logtable` 关键字出现在差异中

    从提交 X 起，开始使用 `longtable`。生成差异时，`logtable`[^tn-changelog-longtable] 会被悄悄插入 `DIFaddbegin` 与 `DIFaddend` 之间，导致 LaTeX 报错，无法生成差异文件。

    使用 `SAFEENV`、`PICTUREENV`，或追加 `texcmd`、文本命令，都无法得到预期的结果。整个表格会被删除后再作为新表格添加，造成大量不必要的差异。

    在差异生成工具得到改进之前，先用一个较简单的 Perl 脚本去掉这些异常的差异。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 267ced17df4a
  - 16 Nov 2025
  - Parav Pandit
  - editorial: 将 diff 版本更新为 1.2

    将上一版本更新为 1.2，以便 1.4 规范可与先前发布的 1.2 版进行差异比较。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 5cc223827632
  - 16 Nov 2025
  - Parav Pandit
  - changelog: 为更多 1.4 补丁更新变更日志

    进一步更新变更日志，以补充与基于先前发布的 1.2 版生成差异有关的编辑性补丁。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - fc3c135083f4
  - 16 Nov 2025
  - Parav Pandit
  - editorial: 后移日期，以纳入差异生成的修复

    为纳入与差异生成有关的编辑性修复，将日期后移。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 7cdd4521c657
  - 18 Nov 2025
  - Parav Pandit
  - editorial: 将修订版本更新为 csd01

    将修订版本更新为 v1.4-csd01，并更新其日期。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 75e806852781
  - 18 Nov 2025
  - Parav Pandit
  - editorial: 准备公开审阅草案

    准备 1.4-csprd01 版的公开审阅草案。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 26c96dd4b684
  - 19 Nov 2025
  - Parav Pandit
  - editorial: 恢复之前的阶段链接

    恢复指向上一版本 1.2 的链接。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - defdc1bf3679
  - 19 Nov 2025
  - Parav Pandit
  - 回退“editorial: 准备公开审阅草案”

    回退提交 `75e806852781ae98035df6f97c7af748eff1e9c1` 所做的更改。发现草案中有几个问题，因此回退以重新开始流程。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 5833db4fbcf1
  - 19 Nov 2025
  - Parav Pandit
  - 回退“editorial: 将修订版本更新为 csd01”

    回退提交 `7cdd4521c657e893489b7722fb693d936743cb36` 所做的更改。发现草案中有几个问题，因此回退以重新开始流程。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 2132a93d51b7
  - 03 Dec 2025
  - Michael S. Tsirkin
  - net: 为 virtio_net_ff_cap_data 添加填充

    struct virtio_net_ff_cap_data 的字段宽 4 字节，但结构体大小不是 4 的倍数。编译器倾向于为对齐此类结构添加填充，因此驱动很容易算错。

    既然我们始终可以对管理命令进行填充或截断，那就在这里这样做。

    Fixes: 899bb0ca24d8 ("virtio-net: Add flow filter capability")

    Fixes: <https://github.com/oasis-tcs/virtio-spec/issues/236>

    Cc: Parav Pandit \<parav@nvidia.com\>

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Reviewed-by: Parav Pandit \<parav@nvidia.com\>
* - 53f06a6c432a
  - 03 Dec 2025
  - Parav Pandit
  - changelog: 为更多 1.4 补丁更新变更日志

    更新变更日志，补充能力结构体填充的改动及其他编辑性更改。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - b7f4aed22b11
  - 03 Dec 2025
  - Parav Pandit
  - editorial: 后移修订日期

    将修订日期后移，以涵盖能力填充修正。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 760fc4b7f19a
  - 03 Dec 2025
  - Parav Pandit
  - editorial: 将修订版本更新为 csd01

    将修订版本更新为 v1.4-csd01。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 373609d6cbe2
  - 03 Dec 2025
  - Parav Pandit
  - editorial: 准备公开审阅草案

    准备 1.4-csprd01 版的公开审阅草案。

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
* - 89d81932dc92
  - 09 Dec 2025
  - Michael S. Tsirkin
  - edit: 添加向变更日志添加换行的脚本

    添加一个辅助脚本文件，用于为变更日志文件添加换行标签，使修订历史更易阅读。

    Signed-off-by: Michael S. Tsirkin \<mst@redhat.com\>

    Signed-off-by: Parav Pandit \<parav@nvidia.com\>
::::

[^tn-changelog-urls]: **译注**　英文版修订历史中，RFC 8174 的网址末尾多了句点，OASIS“计算机语言定义”的网址在 `#` 前多了反斜杠，RSS 上下文讨论邮件的网址末尾多了 `).`。译文的链接已去掉这些字符。

[^tn-changelog-net-hdr]: **译注**　原文的两条提交记录均写作 `virtio_ndr_hdr`，疑为 `virtio_net_hdr` 的笔误。网络设备使用的头部结构见第 {numref}`{number} <sec:device-types-network-device-device-operation>` 节。

[^tn-changelog-longtable]: **译注**　原文未给出“提交 X”的具体提交号。同一条记录先后使用 `logtable` 和 `longtable` 两种拼写，译文照录。

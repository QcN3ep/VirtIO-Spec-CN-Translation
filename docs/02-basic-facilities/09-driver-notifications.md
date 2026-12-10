(sec:basic-facilities-of-a-virtio-device-driver-notifications)=
# 驱动通知

驱动有时需要向设备发送可用缓冲区通知。

若未协商 VIRTIO_F_NOTIFICATION_DATA，通知包含的内容取决于 VIRTIO_F_NOTIF_CONFIG_DATA：若未协商 VIRTIO_F_NOTIF_CONFIG_DATA，则为 virtqueue 索引；否则为设备提供的 virtqueue 通知配置数据。

通知方法以及此类 virtqueue 通知配置数据的提供方式由具体传输方式决定。

不过，有些设备若能不访问内存中的 virtqueue 就得知队列中有多少可用数据，便可从中获益：既能提高效率，也能辅助调试。

为支持这些优化，若已协商 VIRTIO_F_NOTIFICATION_DATA，驱动发给设备的通知包含以下信息：

vq_index 或 vq_notif_config_data
: virtqueue 索引，或设备提供的、与某个 virtqueue 对应的队列通知配置数据。

next_off
: 环内偏移，即下一个可用环表项将要写入的位置。若未协商 VIRTIO_F_RING_PACKED，它指可用索引的低 15 位；若已协商 VIRTIO_F_RING_PACKED，则指描述符环内即将写入下一个可用描述符的偏移（以描述符表项为单位）。

next_wrap
: 回绕计数器。若已协商 VIRTIO_F_RING_PACKED，指下一个可用描述符对应的回绕计数器；若未协商 VIRTIO_F_RING_PACKED，则指可用索引的最高位（第 15 位）。

即使没有再提供任何缓冲区，驱动也可以发送多次通知。若已协商 VIRTIO_F_NOTIFICATION_DATA，这些通知的 `next_off` 和 `next_wrap` 值相同。
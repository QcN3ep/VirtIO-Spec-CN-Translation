(sec:basic-facilities-of-a-virtio-device-driver-notifications)=
# Driver Notifications

The driver is sometimes required to send an available buffer
notification to the device.

When VIRTIO_F_NOTIFICATION_DATA has not been negotiated,
this notification contains either a virtqueue index if
VIRTIO_F_NOTIF_CONFIG_DATA is not negotiated or device supplied virtqueue
notification config data if VIRTIO_F_NOTIF_CONFIG_DATA is negotiated.

The notification method and supplying any such virtqueue notification config data
is transport specific.

However, some devices benefit from the ability to find out the
amount of available data in the queue without accessing the virtqueue in memory:
for efficiency or as a debugging aid.

To help with these optimizations, when VIRTIO_F_NOTIFICATION_DATA
has been negotiated, driver notifications to the device include
the following information:

vq_index or vq_notif_config_data
: Either virtqueue index or device
        supplied queue notification config data corresponding to a virtqueue.

next_off
: Offset
        within the ring where the next available ring entry
        will be written.
        When VIRTIO_F_RING_PACKED has not been negotiated this refers to the
        15 least significant bits of the available index.
        When VIRTIO_F_RING_PACKED has been negotiated this refers to the offset
        (in units of descriptor entries)
        within the descriptor ring where the next available
        descriptor will be written.

next_wrap
: Wrap Counter.
        With VIRTIO_F_RING_PACKED this is the wrap counter
        referring to the next available descriptor.
        Without VIRTIO_F_RING_PACKED this is the most significant bit
        (bit 15) of the available index.

Note that the driver can send multiple notifications even without
making any more buffers available. When VIRTIO_F_NOTIFICATION_DATA
has been negotiated, these notifications would then have
identical `next_off` and `next_wrap` values.

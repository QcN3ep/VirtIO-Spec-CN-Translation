(sec:basic-facilities-of-a-virtio-device-exporting-objects)=
# 导出对象

若一个 virtio 设备创建的对象需要与另一个 virtio 设备共享，第一个设备可以生成一个 UUID 来导出该对象，再把这个 UUID 传给第二个设备，用以标识该对象。

对象的构成、导出与导入方式由各设备类型自行定义。设备**应当**按照 {ref}`[RFC4122] <intro:rfc4122>` 的规定生成版本 4 的 UUID。
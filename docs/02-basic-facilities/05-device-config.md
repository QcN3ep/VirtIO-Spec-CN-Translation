(sec:basic-facilities-of-a-virtio-device-device-configuration-space)=
# 设备配置空间

设备配置空间通常用于极少变化或初始化时的参数。可选配置字段是否存在，由特性位指示：本规范的未来版本很可能通过在尾部添加额外字段来扩展设备配置空间。

::::{note}
设备配置空间的多字节字段使用小端序格式。
::::

每种传输方式还为设备配置空间提供一个代数计数（generation count），只要两次访问有可能看到设备配置空间的不同版本，该计数就会变化。

(drivernormative:basic-facilities-of-a-virtio-device-device-configuration-space)=
```{rst-class} virtio-normative virtio-driver-normative
```
## 驱动要求：设备配置空间

驱动**不得**假定对宽度超过 32 位的字段的读取是原子的，对多个字段的读取也是如此，而**应当**按如下方式读取设备配置空间字段：

```c
u32 before, after;
do {
        before = get_config_generation(device);
        // read config entry/entries.
        after = get_config_generation(device);
} while (after != before);
```

对于可选的配置空间字段，驱动**必须**在访问配置空间的这部分之前，先检查设备已提供对应的特性。

::::{note}
有关特性协商的详细信息，参见 {numref}`{number} <sec:general-initialization-and-device-operation-device-initialization>` 节。
::::

驱动**不得**限制结构体大小和设备配置空间大小，而**应当**只检查设备配置空间*足够大*，能够容纳设备运行所需的字段。

::::{note}
例如，如果规范声明设备配置空间“包含单个 8 位字段”，驱动应理解为设备配置空间还可能包含任意数量的尾部填充，并接受任何不小于规定的 8 位大小的设备配置空间。
::::

(devicenormative:basic-facilities-of-a-virtio-device-device-configuration-space)=
```{rst-class} virtio-normative virtio-device-normative
```
## 设备要求：设备配置空间

在驱动设置 FEATURES_OK 之前，设备**必须**允许读取任何设备特定的配置字段，包括以特性位为条件的字段，只要这些特性位由设备提供。

(sec:basic-facilities-of-a-virtio-device-device-configuration-space-legacy-interface-a-note-on-configuration-space-endian-ness)=
## 传统接口：关于设备配置空间字节序的说明

注意，对于传统接口，设备配置空间通常采用客户机的原生字节序，而不是 PCI 的小端序。每个设备的正确字节序都有文档说明。

(sec:basic-facilities-of-a-virtio-device-device-configuration-space-legacy-interface-device-configuration-space)=
## 传统接口：设备配置空间

传统设备没有配置代数字段，因此在配置更新时容易受到竞态条件的影响。这影响块设备的 `capacity`（参见 {numref}`{number} <sec:device-types-block-device-device-configuration-layout>`）和网络设备的 `mac`（参见 {numref}`{number} <sec:device-types-network-device-device-configuration-layout>`）字段；使用传统接口时，驱动**应当**多次读取这些字段，直到两次读取得到一致的结果。
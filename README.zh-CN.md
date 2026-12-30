# Mercury-ITRP-macOS-fix

[English](README.md) | **简体中文**

让 **iterationRP (itRP)** 光影在 **Apple Silicon Mac** 上**不改光影一个字节**就能运行。

上游项目：[Mercury](https://github.com/pparanoiidd/mercury)（LGPL-3.0-or-later）、
[WineMetalGL](https://github.com/metalsharp/WineMetalGL)（LGPL-3.0-or-later）。

本仓库提供基于官方 Mercury 0.4.0 重新打包的 jar、两处修复的原理说明，以及构建和重打包脚本。**唯一的源码改动在 WineMetalGL**：它以三个提交的形式维护在 WineMetalGL fork [`IcEcReam-Mac-dev/WineMetalGL`](https://github.com/IcEcReam-Mac-dev/WineMetalGL) 的 [`fix/macos-shader-compat`](https://github.com/IcEcReam-Mac-dev/WineMetalGL/compare/3e4c7d295e4a7bdf700dcff475ed6114a46c5680...macos-compat-0.4.0-wmgl4.10.0) 分支（标签 `macos-compat-0.4.0-wmgl4.10.0`）上，共涉及五个文件；需要补丁文件时可在该仓库用 `git format-patch 3e4c7d295e4a7bdf700dcff475ed6114a46c5680..macos-compat-0.4.0-wmgl4.10.0` 导出。

> 本项目基于 Mercury 构建；iterationRP 是它所测试的光影。本仓库不包含任何光影包，itRP 请自行从作者渠道获取。

## 效果

| 光影 | 官方 Mercury | 本修改版 |
|---|---|---|
| iterationRP 0.8.31（原版 zip） | 编译失败，自动退回原版画质 | 正常渲染 |

## 兼容性

这个 jar 是官方 Mercury 0.4.0 的通用包，只换了原生核心，没有绑定任何 Minecraft 版本。
**Minecraft 1.21.1 及以上全部版本**、**Fabric、NeoForge、Forge 全部加载器**，都可以直接运行
iterationRP 0.8.31 原版 zip，光影文件无需任何修改：

| 加载器 | 包内前端 |
|---|---|
| Fabric | `fabric.mod.json`（Fabric Loader 0.14.0+） |
| NeoForge | `META-INF/mercury-neoforge-mod.jar` |
| Forge | `META-INF/mercury-forge-mod.jar`（Forge 40+） |

实测机器：M4、M6、M5 Pro、M3 Max。

## 安装

1. 从 Releases 下载 `Mercury-ITRP-macOS-fix-0.4.0.jar`
2. 放进实例的 `mods/` 目录，**替换掉官方 Mercury**（两者 modId 相同，不能同时存在）
3. 进游戏，光影列表里直接选原版 itRP

环境要求：Apple Silicon、macOS 15+、Metal 3+、Java 17+，并已安装 Iris 与 Sodium。
这个 jar 同时支持 Fabric、NeoForge 与 Forge，详见下方「兼容性」一节。

## 两处修复

### 1. 全局 const 的初始化器不是常量表达式

这种写法的形态是「全局 `const` 声明的初始化器调用了 GLSL 内置函数（如 `inverse`）」，按 GLSL 规范不属于常量表达式。本仓库不转载 itRP 的着色器源码，仅描述问题形态。

Windows 上的桌面驱动会在编译期把它折叠掉，但 glslang 拒绝，报
`global const initializers must be constant`，于是 Iris 放弃整个光影、退回原版。

修复在 WineMetalGL 的容错层（`src/core/shader/tolerance.{h,cpp}`）：新增第 6 条规则，
把报错的那条全局 `const` 声明去掉 `const`、抹掉初始化器，改成在 `main()` 开头按声明顺序赋值。
只处理全局、单声明符、非数组的声明；`#if` 组内只处理编译器点名的那一条。
修复后若仍然编译失败，会原样返回原始错误，不会产出坏着色器。

### 2. image 声明格式与纹理存储的组件类型不匹配

itRP 的 `colortex8` 是 RGBA16F，但写它的两个 Bloom 着色器声明成了 `rgba16`（UNORM，归一化整数格式）。
WineMetalGL 用**着色器声明的格式**建 Metal 视图，两者字节数相同（都 8 字节）所以通过了尺寸检查，
于是以 `RGBA16Unorm` 视图往 float 存储里写——数据损坏，而且**不报任何 GL 错误**。

itRP 的自动曝光测光正好读这张纹理，读到垃圾值后曝光被拉飞，表现为整屏过曝。

同一个 RGBA16F 纹理的实测对比：

```
声明 rgba16 :  err=0x0000   px = -0  2  -1.99902  nan    ← 按 UNORM 写入，读回是位垃圾
声明 rgba16f:  err=0x0000   px = 0.5  0.25  0.75  1      ← 正常
```

修复在 `src/core/texture_storage.mm` 的 `imageView()`：声明格式与纹理格式的组件类型不同、
且字节数相同时，改用纹理自己的格式（桌面驱动就是这样处理的）。
整数格式的声明保持原样——纹理原子操作靠它拿到需要的 R32 视图。

## 验证方法

- 按 `F3`，GPU Driver 一行应显示 `4.6 Mercury 0.4.0`（不是 `4.1 Metal`）
- 日志里搜索 `global const initializers are not constant expressions`，应能看到本修改版的容错规则被触发
- 确认 `logs/latest.log` 中没有 `global const initializers must be constant` 和 `Failed to create shader`
- 如果规则没有触发，检查是否设置了 `WINEMETALGL_STRICT_GLSL=1`：它会关掉整个容错层，包括本规则

## 已知限制

- modId 与版本号仍是 `mercury` / `0.4.0`，**不能与官方 Mercury 同时安装**
- 原生核心构建自 WineMetalGL 上游标签 `winemetalgl-4.10.0`（`3e4c7d295e4a7bdf700dcff475ed6114a46c5680`）加上本 fork 的三个提交。相比旧构建所基于的核心，它带来了 4.10.0 的修复：管线缓存分片后不再占用数 GB 内存、大资源包加载时的崩溃、多余分号的容错。官方 Mercury 0.4.0 捆绑的是 WineMetalGL 4.8.0；两者 driver ABI 版本同为 1，导出符号不变
- 官方 Mercury 升级后需要重新打包（jar 里的 `fingerprint.txt` 决定核心解压到哪个缓存目录）

## 自行构建

WineMetalGL 的改动在 fork 分支上，不需要手工打补丁：

```sh
git clone https://github.com/IcEcReam-Mac-dev/WineMetalGL
cd WineMetalGL
git checkout macos-compat-0.4.0-wmgl4.10.0

cmake -S . -B build/arm64-release -G Ninja -DWMGL_HOST_ONLY=ON \
      -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64
cmake --build build/arm64-release --target winemetalgl_core
```

`scripts/build_dylib.sh` 会一步完成克隆、检出 tag 和构建；`scripts/repack_jar.py` 负责把产物装回官方 jar。完整命令、预期哈希以及与官方 jar 不同的三个条目见 [`BUILD.zh-CN.md`](BUILD.zh-CN.md)。

测试：

```sh
cmake -S . -B build/host -G Ninja -DWMGL_HOST_ONLY=ON
cmake --build build/host
build/host/wmgl_host_tests global_const      # 容错规则
build/host/wmgl_gpu_tests gpu_image_format_mismatch_write
build/host/wmgl_gpu_tests gpu_subgroup_sum_reduction
```

## 许可

本仓库的补丁与打包内容遵循 **LGPL-3.0-or-later**，见 `LICENSE`。
本仓库新增贡献：Copyright (c) 2026 IcEcReam-Mac-dev，SPDX-License-Identifier: LGPL-3.0-or-later。

完整源码 = WineMetalGL fork 的 `macos-compat-0.4.0-wmgl4.10.0` 标签（在上游 `3e4c7d295e4a7bdf700dcff475ed6114a46c5680` 之上的三个提交），加上上游 Mercury `v0.4.0` 标签的源码（`https://github.com/pparanoiidd/mercury`）。书面源码要约与更多细节见 `NOTICE.md` 和 `SOURCE-OFFER.md`。
Mercury 与 WineMetalGL 的版权归各自作者所有。iterationRP 及其名称归其作者所有。

## 免责声明

本项目是非官方第三方修改版，使用风险自负。

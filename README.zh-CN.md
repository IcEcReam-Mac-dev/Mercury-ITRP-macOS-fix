# Mercury-ITRP-macOS-fix

[English](README.md) | **简体中文**

在 Apple Silicon Mac 上运行官方原版 iterationRP（itRP）光影包，无需对光影包做任何修改。

> 本项目为非官方第三方修改版，与 Mercury 及 iterationRP 项目无隶属关系。上游项目：
> [Mercury](https://github.com/pparanoiidd/mercury)（LGPL-3.0-or-later）、
> [WineMetalGL](https://github.com/metalsharp/WineMetalGL)（LGPL-3.0-or-later）。

## 概述

在 macOS 上，官方 Mercury 0.5.0 加载 itRP 时会出现着色器编译失败，并自动回退到原版渲染。本构建以官方 Mercury 0.5.0 为基础，仅替换其中的原生兼容层 WineMetalGL（负责将 OpenGL 调用转换为 Metal 调用），替换版本包含两处兼容性修复；Mercury 本体及其他内容未作改动。

| 光影 | 官方 Mercury 0.5.0 | 本构建 |
|---|---|---|
| iterationRP 0.8.31（原版 zip） | 编译失败，回退原版渲染 | 正常渲染 |

## 安装

1. 从 [Releases](https://github.com/IcEcReam-Mac-dev/Mercury-ITRP-macOS-fix/releases) 下载 `Mercury-ITRP-macOS-fix-0.5.0.jar`
2. 放入实例的 `mods/` 目录，**替换官方 Mercury**（两者 mod id 相同，不能共存）
3. 启动游戏，在光影列表中选择原版 itRP，无需修改光影包

系统要求：Apple Silicon、macOS 15+、Metal 3+、Java 17+，并已安装 **Iris** 与 **Sodium**。

该 jar 包含三种加载器的入口，支持 Fabric、NeoForge、Forge，支持 Minecraft 1.21.1 及以上所有版本，详见[兼容性](#兼容性)。

## 验证

- 按 `F3`，GPU Driver 一行应显示 `4.6 Mercury 0.5.0`，而非 `4.1 Metal`
- 日志中应出现 `global const initializers are not constant expressions`，表明修复 ① 已触发
- `logs/latest.log` 中不应出现 `global const initializers must be constant` 或 `Failed to create shader`
- 若上述内容未出现，检查环境变量 `WINEMETALGL_STRICT_GLSL` 是否被设为 `1`（该变量会关闭整个容错层，包括修复 ①）

## 问题原因

Mac 的图形接口为 Metal，而 Minecraft 光影流水线使用 OpenGL，两者之间由 WineMetalGL 完成转换。itRP 中的两处写法可被 Windows 桌面驱动接受，但在 macOS 更严格的编译检查下会被拒绝，导致光影无法加载。本构建针对这两处进行了修复。

### 修复 ①：全局 const 声明的初始化器不是常量表达式

itRP 中有一处全局 `const` 矩阵声明，其初始化器调用了 GLSL 内置函数（`inverse`），按 GLSL 规范不属于常量表达式。本仓库不转载 itRP 的着色器源码，仅描述问题形态。

Windows 桌面驱动会在编译期折叠该表达式；macOS 上更严格的编译检查则会以 `global const initializers must be constant` 拒绝编译，Iris 因此丢弃整个光影包并回退到原版渲染。

修复位于 WineMetalGL 的着色器容错层（`src/core/shader/tolerance.{h,cpp}`）：编译前改写该声明，去掉 `const`，并将赋值移至 `main()` 开头按声明顺序执行。仅处理全局、单声明符、非数组的声明；`#if` 分组中仅处理编译器报错指明的那一条。若改写后仍编译失败，则返回原始错误，不会生成无效着色器。

### 修复 ②：图像声明的格式与纹理实际格式的组件类型不一致

itRP 的 `colortex8` 实际存储格式为 RGBA16F，但向它写入数据的两个 bloom 着色器将其声明为 `rgba16`（UNORM，归一化整数格式）。WineMetalGL 按着色器声明的格式创建 Metal 视图：两种格式每像素均为 8 字节，尺寸校验通过，写入的数据经 `RGBA16Unorm` 视图进入浮点纹理，被错误解释，且不产生任何 GL 错误。

itRP 的自动曝光测光读取的正是该纹理，因此测光值错误，曝光被推高，最终整帧过曝。

修复位于 `imageView()`（`src/core/texture_storage.mm`）：当声明格式与纹理实际格式的组件类型不同、但每像素字节数相同时，改用纹理自身的格式（与桌面驱动行为一致）。整数格式的声明保持不变，因为纹理原子操作依赖其获得 R32 整数视图。

同一 RGBA16F 纹理在两种声明格式下的读回值（WineMetalGL 测试输出，非 itRP 代码）：

```
按 rgba16 声明 :  err=0x0000   px = -0  2  -1.99902  nan    <- 按 UNORM 写入，读回为错误数据
按 rgba16f 声明:  err=0x0000   px = 0.5  0.25  0.75  1      <- 正常
```

### 两处修复的关系

- 仅修复 ①：itRP 可编译并加载，但 ② 会导致自动曝光计算错误，画面过曝
- 仅修复 ②：无法进入渲染阶段，① 仍在编译阶段失败并回退原版
- 两处均修复：正常渲染

## 改动范围

**改动**：仅 WineMetalGL。改动以 3 个提交维护在 fork [`IcEcReam-Mac-dev/WineMetalGL`](https://github.com/IcEcReam-Mac-dev/WineMetalGL) 的 [`fix/macos-shader-compat`](https://github.com/IcEcReam-Mac-dev/WineMetalGL/compare/3e4c7d295e4a7bdf700dcff475ed6114a46c5680...macos-compat-0.5.0-wmgl4.10.0) 分支（标签 `macos-compat-0.5.0-wmgl4.10.0`），包含两处修复及对应测试，涉及 5 个文件。需要补丁文件时，可在该 fork 中执行 `git format-patch 3e4c7d295e4a7bdf700dcff475ed6114a46c5680..macos-compat-0.5.0-wmgl4.10.0` 导出。

**未改动**：

- Mercury 的 Java 代码
- itRP 光影包
- Minecraft 版本（1.21.1 及以上均可）
- WineMetalGL 版本仍为 4.10.0（与官方 Mercury 0.5.0 一致），driver ABI 版本仍为 1，导出符号不变

与官方 0.5.0 的 jar 相比，仅 3 个条目不同：替换的 `dylib`、记录缓存目录的 `fingerprint.txt`、新增的 `META-INF/MODIFIED-NOTICE.txt`。本仓库另包含说明文档与构建脚本。

## 兼容性

该 jar 即官方 Mercury 0.5.0 的通用包，仅替换原生核心，未绑定任何 Minecraft 版本。**Minecraft 1.21.1 及以上所有版本**、**Fabric、NeoForge、Forge 三种加载器**均可直接运行 iterationRP 0.8.31 原版 zip，光影文件无需修改：

| 加载器 | 包内入口 |
|---|---|
| Fabric | `fabric.mod.json`（Fabric Loader 0.14.0+） |
| NeoForge | `META-INF/mercury-neoforge-mod.jar` |
| Forge | `META-INF/mercury-forge-mod.jar`（Forge 40+） |

实测机型：M4、M6、M5 Pro、M3 Max。

## 常见问题

**能否与官方 Mercury 同时安装？** 不能。两者 mod id 均为 `mercury`、版本号均为 `0.5.0`，必须移除官方版本。

**是否需要修改光影包？从哪里获取？** 不需要。本仓库不包含 itRP，请从光影作者渠道获取；当前验证版本为 0.8.31 原版 zip。

**是否支持 Intel Mac？** 不支持。本项目仅支持 Apple Silicon（macOS 15+、Metal 3+）。

**安装后仍为原版渲染？** 依次检查：是否已替换官方 Mercury → 启动器是否使用该实例的 `mods/` 目录 → `logs/latest.log` 中 `global const initializers` 的具体报错 → 环境变量 `WINEMETALGL_STRICT_GLSL` 是否为 `1`。

**画面颜色异常或过曝？** 已知的曝光问题由修复 ② 处理；若仍出现，请附 `logs/latest.log` 提交 Issue。

**官方 Mercury 发布新版本后如何处理？** 本仓库对应 0.5.0；新版本需按相同方式重新打包，步骤见 [`BUILD.zh-CN.md`](BUILD.zh-CN.md)。

## 仓库结构

- `README.md` / `README.zh-CN.md`：本说明
- `BUILD.md` / `BUILD.zh-CN.md`：自行构建、重新打包的完整命令与预期哈希
- `NOTICE*.md` / `SOURCE-OFFER*.md`：许可声明与源码要约
- `scripts/`、`packaging/`：构建 dylib、将产物装回官方 jar 的脚本

## 技术细节与自行构建

WineMetalGL 的改动均位于 fork 分支，无需手工打补丁：

```sh
git clone https://github.com/IcEcReam-Mac-dev/WineMetalGL
cd WineMetalGL
git checkout macos-compat-0.5.0-wmgl4.10.0

cmake -S . -B build/arm64-release -G Ninja -DWMGL_HOST_ONLY=ON \
      -DCMAKE_BUILD_TYPE=Release -DCMAKE_OSX_ARCHITECTURES=arm64
cmake --build build/arm64-release --target winemetalgl_core
```

`scripts/build_dylib.sh` 一次完成克隆、检出 tag 和构建；`scripts/repack_jar.py` 将产物装回官方 jar。完整命令、预期哈希以及与官方 jar 不同的三个条目见 [`BUILD.zh-CN.md`](BUILD.zh-CN.md)。

测试：

```sh
cmake -S . -B build/host -G Ninja -DWMGL_HOST_ONLY=ON
cmake --build build/host
build/host/wmgl_host_tests global_const      # 容错规则
build/host/wmgl_gpu_tests gpu_image_format_mismatch_write
build/host/wmgl_gpu_tests gpu_subgroup_sum_reduction
```

## 已知限制

- mod id 与版本号仍为 `mercury` / `0.5.0`，**不能与官方 Mercury 同时安装**
- 原生核心 = WineMetalGL 4.10.0（`3e4c7d295e4a7bdf700dcff475ed6114a46c5680`，与官方 Mercury 0.5.0 一致）+ 本 fork 的 3 个提交；除上述两处修复外与官方 0.5.0 无差别，driver ABI 版本仍为 1，导出符号不变
- 官方 Mercury 升级后需重新打包（jar 内的 `fingerprint.txt` 决定核心解压到哪个缓存目录）

## 许可

本仓库的补丁与打包内容遵循 **LGPL-3.0-or-later**，见 `LICENSE`。
本仓库新增贡献：Copyright (c) 2026 IcEcReam-Mac-dev，SPDX-License-Identifier: LGPL-3.0-or-later。

完整源码 = WineMetalGL fork 的 `macos-compat-0.5.0-wmgl4.10.0` 标签（在上游 `3e4c7d295e4a7bdf700dcff475ed6114a46c5680` 之上的三个提交），加上上游 Mercury `v0.5.0` 标签的源码（`https://github.com/pparanoiidd/mercury`）。书面源码要约与更多细节见 `NOTICE.zh-CN.md` 和 `SOURCE-OFFER.zh-CN.md`。
Mercury 与 WineMetalGL 的版权归各自作者所有。iterationRP 及其名称归其作者所有。

## 免责声明

本项目为非官方第三方修改版，使用风险自负。

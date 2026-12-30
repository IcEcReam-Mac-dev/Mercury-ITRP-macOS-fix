# NOTICE

[English](NOTICE.md) | **简体中文**

本仓库是第三方修改版，**并非** Mercury、WineMetalGL 或 iterationRP 的官方发布，也未获任何一位作者的背书。

本仓库新增贡献：Copyright (c) 2026 IcEcReam-Mac-dev，SPDX-License-Identifier: LGPL-3.0-or-later（见 `LICENSE`）。

## 上游项目

| 项目 | URL | 许可 |
|---|---|---|
| Mercury | https://github.com/pparanoiidd/mercury | LGPL-3.0-or-later |
| WineMetalGL | https://github.com/metalsharp/WineMetalGL | LGPL-3.0-or-later |

本项目基于 Mercury 构建，未使用 iterationRP 的代码；它只是本修改版所测试的光影。本项目不包含任何光影包文件。

## 修改内容

### jar（`Mercury-ITRP-macOS-fix-0.4.0.jar`，Release `v0.4.0`）

基于官方 `mercury-0.4.0.jar`，共有三处修改（已与官方发布对比：仅以下三处条目不同）：

1. `natives/macos-arm64/libwinemetalgl.dylib`
   替换为基于 WineMetalGL 上游标签 `winemetalgl-4.10.0`
   （`3e4c7d295e4a7bdf700dcff475ed6114a46c5680`）并带上 WineMetalGL fork
   https://github.com/IcEcReam-Mac-dev/WineMetalGL 分支 `fix/macos-shader-compat`
   （标签 `macos-compat-0.4.0-wmgl4.10.0`）改动的构建。

2. `natives/macos-arm64/fingerprint.txt`
   改为新核心 SHA-256 的前 16 个字符（`515fd8375a7cddeb`），使修改后的核心解压到独立缓存目录。官方值为 `68bcd306097d6f54`。

3. `META-INF/MODIFIED-NOTICE.txt`
   新增修改声明。

jar 其余内容均为原版 Mercury 0.4.0。jar 保留了 `META-INF/LICENSE`（LGPLv3）、`META-INF/licenses/winemetalgl/LICENSE` 以及七份 WineMetalGL 第三方许可证文件。jar 内不含 `.fsh`、`.vsh`、`.glsl` 或光影 `.zip` 文件。

官方构建的三个加载器前端均原样保留——Fabric（`fabric.mod.json`）、NeoForge（`META-INF/mercury-neoforge-mod.jar`）与 Forge（`META-INF/mercury-forge-mod.jar`）；均未修改，因此游戏内 mod 列表显示 `pparanoiidd` 的 `Mercury 0.4.0`（保持相同 mod id，便于直接替换）。

### WineMetalGL 改动（fork 分支 `fix/macos-shader-compat`，标签 `macos-compat-0.4.0-wmgl4.10.0`）

维护在 WineMetalGL fork https://github.com/IcEcReam-Mac-dev/WineMetalGL，是在上游 `3e4c7d295e4a7bdf700dcff475ed6114a46c5680` 之上的三个提交。与基线的差异：
https://github.com/IcEcReam-Mac-dev/WineMetalGL/compare/3e4c7d295e4a7bdf700dcff475ed6114a46c5680...macos-compat-0.4.0-wmgl4.10.0

共 5 个文件，+323 / -3：

| 文件 | 改动 |
|---|---|
| `src/core/shader/tolerance.h` | 声明新的容错规则 |
| `src/core/shader/tolerance.cpp` | 增加 `withConstInitializersInMain()` 及 `compileTolerant` 中的 const 错误分支 |
| `src/core/texture_storage.mm` | 声明格式与纹理格式组件类型不同时，`imageView()` 回退到纹理自身格式 |
| `tests/host/shader_tests.cpp` | 增加 `shader_tolerates_global_const_initializers` |
| `tests/gpu/modern_extension_tests.cpp` | 增加 `gpu_subgroup_sum_reduction` 与 `gpu_image_format_mismatch_write` |

改动实现的是通用编译器容错与纹理格式处理；注释与测试中的 GLSL 片段是简化的示例。

## 获取源码

完整对应源码为 WineMetalGL fork 的 `macos-compat-0.4.0-wmgl4.10.0` 标签（在上游基线之上的三个提交），以及上游 Mercury 源码：

```sh
git clone https://github.com/IcEcReam-Mac-dev/WineMetalGL
cd WineMetalGL
git checkout macos-compat-0.4.0-wmgl4.10.0
```

与上游基线的差异：
https://github.com/IcEcReam-Mac-dev/WineMetalGL/compare/3e4c7d295e4a7bdf700dcff475ed6114a46c5680...macos-compat-0.4.0-wmgl4.10.0

构建与重打包步骤：`BUILD.zh-CN.md` 与 `scripts/`。

Mercury 0.4.0 源码：https://github.com/pparanoiidd/mercury 标签 `v0.4.0`。

书面要约：自版本发布之日起至少三（3）年内，维护者向任何收到该版本的人提供完整对应源码，载体为通常用于软件交换的介质，费用不超过实际分发成本。请通过 https://github.com/IcEcReam-Mac-dev/Mercury-ITRP-macOS-fix/issues 索取并注明 release tag。见 `SOURCE-OFFER.md`。

## 声明

- 本项目未获 Mercury、WineMetalGL 或 iterationRP 作者背书。
- 使用风险自负。

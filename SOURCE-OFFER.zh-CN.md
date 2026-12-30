# 对应源码要约

[English](SOURCE-OFFER.md) | **简体中文**

本文件是本项目分发的 LGPL-3.0-or-later 材料所需的书面要约（适用于 Release `v0.5.0` 及之后版本）。

自版本发布之日起至少三（3）年内，维护者向任何收到该版本包的人提供完整对应源码的副本，载体为通常用于软件交换的介质，费用不超过实际分发成本。

请通过以下地址提交 issue 索取：
https://github.com/IcEcReam-Mac-dev/Mercury-ITRP-macOS-fix/issues

请在 issue 中注明 release tag（`v0.5.0`）并说明需要书面源码要约。

## 对应源码包含

1. **WineMetalGL 基线**：上游仓库 https://github.com/metalsharp/WineMetalGL 的标签
   `winemetalgl-4.10.0`（`3e4c7d295e4a7bdf700dcff475ed6114a46c5680`）。
2. **本地修改**：WineMetalGL fork https://github.com/IcEcReam-Mac-dev/WineMetalGL 的分支 `fix/macos-shader-compat`（标签 `macos-compat-0.5.0-wmgl4.10.0`），即在上方基线提交之上的三个提交。与基线的差异：
   https://github.com/IcEcReam-Mac-dev/WineMetalGL/compare/3e4c7d295e4a7bdf700dcff475ed6114a46c5680...macos-compat-0.5.0-wmgl4.10.0
3. **构建与重打包脚本**：`scripts/build_dylib.sh`、`scripts/repack_jar.py`，以及 `BUILD.zh-CN.md` 中的预期哈希。写入 jar 的修改声明为 `packaging/MODIFIED-NOTICE.txt`。
4. **Mercury**：上游源码 https://github.com/pparanoiidd/mercury 标签 `v0.5.0`，即放入修改后 WineMetalGL dylib 的外围工程。

Release jar 本身是重新打包的官方 `mercury-0.5.0.jar`，其中包含修改后的核心与 `NOTICE.md` 中描述的 `fingerprint.txt`。

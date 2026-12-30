# 从源码构建

[English](BUILD.md) | **简体中文**

发布 jar 用到的所有材料都是公开的：官方 Mercury 0.4.0 发布包，以及 WineMetalGL fork 的 `macos-compat-0.4.0-wmgl4.10.0` 标签。

## 输入

| 输入 | 值 |
|---|---|
| 官方 jar | `mercury-0.4.0.jar` —— 5,602,831 字节，SHA-256 `2a3505460b508cf5d96f8a31e25e4564195bc62f0bd3bf4c42a670b19b9ec51a`（来自 <https://github.com/pparanoiidd/mercury/releases/tag/v0.4.0>） |
| 核心源码 | WineMetalGL fork 标签 `macos-compat-0.4.0-wmgl4.10.0`（分支 `fix/macos-shader-compat`，在 `3e4c7d295e4a7bdf700dcff475ed6114a46c5680` 之上的三个提交） |
| 构建出的核心 | `libwinemetalgl.dylib` —— 15,318,024 字节，SHA-256 `515fd8375a7cddeba31d683b68190cb5955c293b46340db95ddb886ff54d446c` |
| `fingerprint.txt` | `515fd8375a7cddeb` —— 核心 SHA-256 的前 16 个十六进制字符，末尾带换行 |
| 修改声明 | `packaging/MODIFIED-NOTICE.txt`，写入 jar 的 `META-INF/MODIFIED-NOTICE.txt` |

## 环境要求

- Apple Silicon Mac（arm64），macOS 15 及以上
- Xcode Command Line Tools（`clang`、`make`、`codesign` 等）
- CMake 与 Ninja
- Python 3.9 及以上（只用标准库）

## 步骤

1. 构建核心并核对哈希：

   ```sh
   ./scripts/build_dylib.sh
   # dylib      : <repo>/build/WineMetalGL/build/arm64-release/libwinemetalgl.dylib
   # sha256     : 515fd8375a7cddeba31d683b68190cb5955c293b46340db95ddb886ff54d446c
   # fingerprint: 515fd8375a7cddeb
   ```

   不同编译器版本构建出的 dylib 哈希可能不同，这没问题：`fingerprint.txt` 按你实际构建的 dylib 计算，重打包后的 jar 会把核心解压到与它对应的缓存目录。

2. 重打包：

   ```sh
   python3 scripts/repack_jar.py \
     --official-jar /path/to/mercury-0.4.0.jar \
     --dylib build/WineMetalGL/build/arm64-release/libwinemetalgl.dylib \
     --notice packaging/MODIFIED-NOTICE.txt \
     --out dist/Mercury-ITRP-macOS-fix-0.4.0.jar
   ```

   脚本会把结果与官方 jar 对比，只要差异不是预期的三个条目就报错退出。使用上面的输入时输出为：

   ```text
   dylib sha256       : 515fd8375a7cddeba31d683b68190cb5955c293b46340db95ddb886ff54d446c
   fingerprint.txt    : 515fd8375a7cddeb
   output size        : 6191407
   output sha256      : 30ed5ca4546bc3407c7161d9e85ab2ae4e2376485b67497201f1b0b2d6ef6e70
   verified           : 3 entries differ from the official jar
                        (natives/macos-arm64/fingerprint.txt,
                         natives/macos-arm64/libwinemetalgl.dylib,
                         added META-INF/MODIFIED-NOTICE.txt)
   ```

## 发布产物

`Mercury-ITRP-macOS-fix-0.4.0.jar` —— 6,191,407 字节，
SHA-256 `30ed5ca4546bc3407c7161d9e85ab2ae4e2376485b67497201f1b0b2d6ef6e70`。

与官方 `mercury-0.4.0.jar` 相比只有三个条目不同：

| 条目 | 改动 |
|---|---|
| `natives/macos-arm64/libwinemetalgl.dylib` | 替换为打过补丁的核心 |
| `natives/macos-arm64/fingerprint.txt` | `515fd8375a7cddeb`（官方：`68bcd306097d6f54`） |
| `META-INF/MODIFIED-NOTICE.txt` | 新增 |

jar 内的修改声明（`META-INF/MODIFIED-NOTICE.txt`）指向 fork 标签与本仓库，与 `NOTICE.zh-CN.md` 一致。

自行检查：

```sh
python3 - <<'PY'
import zipfile
a = zipfile.ZipFile("mercury-0.4.0.jar")
b = zipfile.ZipFile("Mercury-ITRP-macOS-fix-0.4.0.jar")
print("added  :", sorted(set(b.namelist()) - set(a.namelist())))
print("removed:", sorted(set(a.namelist()) - set(b.namelist())))
print("changed:", sorted(n for n in a.namelist()
                       if n in b.namelist() and a.read(n) != b.read(n)))
PY
```

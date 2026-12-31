# MicroPythonOS for D-Shell

## 从这里开始

已有 D-Shell 系统、只想安装商城的用户直接看下面的安装步骤。裸板需先准备匹配的 MicroPythonOS 固件，MPK 只能安装应用。

- 历史实机为 ESP32-S3 N16R8（16 MB Flash、8 MB 八线 PSRAM），MicroPythonOS 0.21.2 / API 0。板级提交 `8484908a5ceade80a7a5854925b85d662a3b480b` 将显示 SPI 调到 80 MHz。[12 月 1 日实机记录](docs/test-results/upystore-badgehub-2026-12-01.md)使用已有内置 AppStore 1.5.4 安装独立 uPyStore 1.1.4。
- [当前系统源码](internal_filesystem/lib/mpos/build_info.py)为 0.23.0 / API 0。[内置 AppStore](internal_filesystem/builtin/apps/com.micropythonos.appstore) 1.5.9 和[独立 uPyStore](internal_filesystem/apps/com.freakstudio.upystore) 1.1.9 是未发布源码，未在上述设备验证。API 级别相同不保证各版本兼容。

## 安装并打开独立商城

1. 用 USB-C 数据线供电，在 Settings 连接可访问互联网的 Wi-Fi。
2. 打开内置 AppStore。若设置中有 Store Source，选择 BadgeHub。`8484908a` 自带的 AppStore 1.5.0 没有此选项，直接使用默认 BadgeHub。在 All 列表中找到 uPyStore，打开详情核对发布者 FreakStudio 和版本，点 Install。旧版没有搜索框，详情也不显示包名。若列表中没有该应用，可按下文手动安装 1.1.4。在线目录版本以页面为准。
3. 安装完成后在详情页点 Open，等待独立商城从 upystore.io 加载列表。返回桌面后可从 uPyStore 图标再次打开。带 Store Source 设置的内置商城也可[切换数据源](docs/appstore-upystore.md)，切换不会安装独立应用。

要固定使用历史版本，下载 [1.1.4 原包](docs/releases/upystore-1.1.4/com.freakstudio.upystore_1.1.4.mpk)（GitHub 文件页选 Download raw file）。[发布说明](docs/releases/upystore-1.1.4/README.md)中的 BadgeHub revision 1 与本地打包编号相互独立。

仅在目标应用目录不存在时使用以下手动安装方式，安装器会先移除同名目录。电脑需有 Python 3 和 mpremote，关闭其他串口工具，从仓库根目录执行，替换 PORT 为实际串口，设备上需有 /data 目录和足够空间。

```sh
mpremote connect PORT fs cp docs/releases/upystore-1.1.4/com.freakstudio.upystore_1.1.4.mpk :/data/com.freakstudio.upystore_1.1.4.mpk
mpremote connect PORT repl
```

在设备 MicroPython 提示符执行，成功后重启设备。

```python
from mpos import AppManager
AppManager.install_mpk('/data/com.freakstudio.upystore_1.1.4.mpk', '/apps/com.freakstudio.upystore')
AppManager.refresh_apps()
```

开发者使用 Python 3.10+ 标准库，按[本地打包步骤](internal_filesystem/apps/com.freakstudio.upystore/README.md)生成 1.1.9。内置商城随系统构建，不能用独立 MPK 替换。

## 板卡与排错

成品板无需外接跳线。[板级定义](internal_filesystem/lib/mpos/board/d_shell.py)使用 ST7789V 240×320（SCK 39、MOSI 38、DC 45、CS 48、复位 40、背光 47），GT911（SCL 41、SDA 42、复位 1、中断 2），按键 9/3，蜂鸣器 5。均为 GPIO 编号。

- 裸板构建需支持符号链接的 Linux 环境、Git 子模块、Python 3、ESP-IDF 5.5.1 和仓库锁定的 lvgl_micropython 工具链。从干净仓库执行 `git submodule update --init --recursive`，再执行 `bash scripts/build_mpos.sh esp32s3`。核对 SPIRAM_OCT、16 MB 分区及构建输出的烧录参数后，按[系统文档](https://docs.micropythonos.com/)操作。历史应用分区地址不能直接用于整包。
- 黑屏或触摸异常时先查串口启动信息和[板卡识别](internal_filesystem/lib/mpos/main.py)。检测同时依赖 GT911 与 IMU（SCL 7、SDA 6），仅有同款屏幕不能识别为 D-Shell。
- 找不到应用时检查数据源、网络和搜索条件。安装中断先检查剩余空间。图标缺失时恢复网络后刷新列表，仅未发布的 1.1.9 / 1.5.9 源码新增了 Icon download 和 Icon display 英文日志，历史安装包没有这两条提示。

## 上游与授权

保留 [MicroPythonOS MIT 许可](LICENSE)与[独立商城许可](internal_filesystem/apps/com.freakstudio.upystore/LICENSE)。

Main repository for MicroPythonOS.

See https://MicroPythonOS.com/ and https://docs.MicroPythonOS.com/ for more info.

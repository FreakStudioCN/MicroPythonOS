# uPyStore BadgeHub 发布与 D-Shell 安装验证（2026-12-01）

## 整体结论速览

独立 uPyStore 1.1.4 已通过 BadgeHub 发布，公开 revision 为 1。公开目录可发现应用，图标、版本、两张设备截图与下载入口均已核对；公开下载包与此前完成实机测试的包完全一致。

本轮 D-Shell 经现有官方 AppStore 的 BadgeHub 后端发现应用、查看详情、下载安装并点击 Open 打开独立 uPyStore，随后返回原商城和桌面。安装后的独立商城还通过真实 upystore.io 请求加载 CC Skill Smoke 搜索结果。11 个安装文件与测试包逐项哈希一致。原内置商城文件和原设置已恢复并核对一致。

发布和本轮安装／打开链路已完成。此前 11 月 30 日的商城浏览、计算器、卸载重装及受控升级结果继续复用，本轮未重做所有应用兼容、OTA、冷启动或新实拍视频。

## 功能进度总表

| 功能及用途 | 本轮完成与实际效果 | 当前边界及影响 | 下一步 |
| --- | --- | --- | --- |
| BadgeHub 分发 | FreakStudio 署名、mpos_api_0、Utility、MIT、1.1.4／revision 1 已发布，独立应用无需进入官方 OS 主线 | 公开发布不等于所有设备／第三方应用兼容 | 后续按独立应用版本维护；共用改进另行整理 |
| 公共目录与包 | API-0 目录可发现应用；详情、MPK、图标和两张设备截图可下载并通过比对 | 服务器重新编码图标，比较的是解码后像素，而非 PNG 字节 | 保留公开 URL、哈希与元数据证据 |
| D-Shell 安装与打开 | 现有 AppStore BadgeHub 目录／详情／安装／Open／返回通过；11 个文件匹配 | 沿用 MicroPythonOS 0.21.2／API 0、原有 AppStore 1.5.4，未刷最新整套 OS；安装中经历正常失败／恢复 | 保留实际失败和恢复记录；不把单次恢复外推为长期稳定 |
| 原商城共存 | 原商城九个应用文件、完整设置比对一致；独立 App 设置恢复，最终回到桌面 | 验证时临时切换原商城到 BadgeHub，完成后恢复原来源与搜索词 | 保持原内置商城代码及日常配置 |

## 重点进展与基础概念大白话说明

组织仓库合并、BadgeHub 发布和设备安装是三件事：代码已合并并不能让设备下载到应用；本轮先把相同 MPK 发布到公共商城，再让 D-Shell 从公共地址下载并核对实际文件，分别证明发布和安装。

BadgeHub revision 1 是这次公开发布的编号；此前本地 r3 只是本地打包编号，两者不是同一个版本序列。应用版本仍为 1.1.4，代码和包未因发布而改变。

## 原始技术证据索引

- 公开页面：https://badgehub.eu/page/project/com.freakstudio.upystore
- 详情：https://badgehub.eu/api/v3/projects/com.freakstudio.upystore
- API-0 目录：https://badgehub.eu/api/v3/project-summaries?badge=mpos_api_0
- 实际公开 MPK：https://badgehub.eu/api/v3/projects/com.freakstudio.upystore/rev1/files/com.freakstudio.upystore_1.1.4.mpk
- 应用代码：https://github.com/FreakStudioCN/MicroPythonOS/commit/8f80cd9640a6fb9e34be2780371d0ff7f8c42e30
- 已合并组织修复：https://github.com/FreakStudioCN/MicroPythonOS/pull/4
- 11 月 30 日完整回归：upystore-repair-2026-11-30.md
- 本轮证据：evidence/upystore-badgehub-20261201.zip
- 本轮发布记录：../releases/upystore-1.1.4/publication-result.json

### 对象与完整性

设备为 D-Shell ESP32-S3 N16R8，COM11／E072A1F6807C0000，240×320 ST7789V／GT911，显示 SPI 80 MHz，固件 MicroPythonOS 0.21.2／API 0。另一块 ESP32 未访问。

MPK 为 38,554 bytes，SHA256：6adf06265740ec8d53ef7d6cab204fd80ade9fadbfe7ac285355aaf5efd7aba4。公开 API 返回的大小和哈希、浏览器下载、普通公开 API 下载及原测试包一致；ZIP 布局与 MANIFEST 再核对通过。两张发布截图与本地 PNG 字节一致；64×64 服务器图标与原图像素一致。

现有官方 AppStore 的 BadgeHub 安装记录为 source=badgehub／version=1.1.4／revision=1，sha256 字段为 null。本轮通过独立的公开整包校验和设备 11 个文件哈希验证完整性，不声称该旧版 BadgeHub 安装器原生执行了 SHA256 校验。独立 uPyStore 对 upystore.io 包的大小／SHA256 安全安装逻辑未改动。

### 失败、恢复与采集限制

首次设备目录请求遇到 OSError -29312，重新打开后目录和详情恢复。卸载原本地包后，一次安装的再次详情请求也遇到 -29312，界面显示 Published app version unavailable；正常安装操作重试后完成公共安装。原始失败及恢复日志保留，不将旧部署或本地恢复当成 BadgeHub 安装证据。

安装完成期间，一次串口状态命令因应用目录扫描耗时超过采集脚本的 12 秒限时而超时。回读实际安装收据及全部文件确认已安装，后续使用更长采集限时继续验证 Open 与返回。另一次脚本在详情任务启动前过早读取空 URL，已修正等待条件；这些采集失败不计为产品通过项。

一段恢复脚本尝试读取此前已清理的本地 /data MPK，返回 ENOENT，没有执行本地恢复安装。最终安装证据来自真实 BadgeHub URL 与 source=badgehub 收据，不依赖临时网络替身、本地 HTTP 镜像或重刷固件。

主机首次使用 urllib 默认 User-Agent 请求公共接口收到 403／error code 1010；使用普通 MicroPythonOS User-Agent 返回 200。设备实际目录、详情和下载分别另测；PC 联网结果未替代设备结果。

### 发布后设备截图

以下为真实设备 RGB565 帧缓冲转 PNG，非摄像实拍。

![原商城安装后详情](images/upystore-badgehub-20261201/badgehub-installed-detail.png)

从 Open 打开后的加载界面（单独不代表目录已加载）：

![从 Open 打开的独立商城加载中](images/upystore-badgehub-20261201/badgehub-installed-upystore.png)

实际加载线上搜索结果后：

![安装后加载真实目录](images/upystore-badgehub-20261201/badgehub-installed-upystore-loaded.png)

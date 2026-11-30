# 独立 uPyStore：修复同步与 D-Shell 回归（2026-11-30）

## 整体结论速览

已复用 feature/upystore-app，完成独立 uPyStore 1.1.1 的修复同步与实机回归。现在可在 D-Shell 浏览、搜索、查看详情，直接下载整包、安装、打开、卸载和更新应用。沿用官方商城完整界面及管理流程，内置 AppStore 没有被本轮代码修改。

被测公开应用为 CC Skill Smoke 1.0.0／revision 1，计算器 2+3=5 和返回通过。两个带辅助模块的受控应用完成批量升级，不重启再次打开已使用新版代码。用户确认本轮触摸、滚动、卸载安装、启动、计算及返回正常；本轮没有新实拍视频。

BadgeHub 的 MPK、图标、截图和发布说明已准备，尚未上传／发布，也未验证从 BadgeHub 下载本次发布包的链路。公开项目查询返回 404，发布前需 FreakStudio 项目负责人确认项目归属并创建／确认项目。

## 功能进度总表

| 功能及作用 | 本轮完成与效果 | 当前问题和影响 | 下一步 |
| --- | --- | --- | --- |
| 独立商城浏览和应用管理 | 保留列表、详情、分类、图标、Installed／Updates、版本、卸载、批量更新、设置及更新通知；公开 CC Skill Smoke 下载安装打开并计算通过 | 未覆盖全部商城应用；评分提交缺少服务端契约，未启用 | 继续由应用发布者修正个别不规范包，正常包不等待它们修复 |
| 升级后运行新版辅助代码 | 两个受控应用旧版运行后批量升级，不重启再打开，结果由 5 变为 105；非法入口更新被拒绝并保留旧版 | 受控样例不是公开线上双 revision 样例 | 有可信公开双版本时补线上案例，不作为本次交付前置 |
| 安全安装与失败恢复 | 大小和 SHA256、路径、入口、暂存／回滚、缓存清理保留；错误哈希、断网重连、超时、404 提示和重试通过 | 单次通过不代表长期网络稳定或断电原子性 | 后续网络异常按明确地址、条件与日志定位 |
| 两个商城共存 | 独立身份、后台服务、偏好、缓存、安装记录和通知；内置商城文件、设置和原记录逐项比对不变 | 设备仍运行原有 0.21.2；新框架异步解压在原生运行时验证 | 无需本轮升级整套 OS；按支持环境分别保留测试依据 |
| 经 BadgeHub 分发 | 已准备可安装 MPK、图标、设备截图、描述及 MIT 归属 | 未发布；公开项目不存在，不能声称已能从 BadgeHub 安装 | 项目负责人确认归属／项目；获发布安排后上传并补官方商城安装回归，时间待确认 |

## 重点进展与基础概念大白话说明

两个商城像两个各自管理货架和提醒的店铺：内置 AppStore 保持原样，独立 uPyStore 只检查自己的来源，使用自己的设置和通知。

安装采用先检查、再替换的方式。辅助模块升级还要清除旧代码缓存，因此“安装成功”和“再次打开运行新版”分别验收。新系统的异步解压在原生 MicroPython 测试中实际执行，旧固件上的兼容路径另在实机完成，二者不混写。

首次测试准备时，后台扫描在 130 秒等待窗口内未结束，随后观察到错误状态；当次失败请求和根因未捕获，不能指定某一页或断言 TLS 根因。后续设备真实复测成功获取公开列表全部六页，更新状态恢复为无可用更新。该恢复证明可重试，不证明历史网络问题已消除。

## 原始技术证据索引

- 组织分支：https://github.com/FreakStudioCN/MicroPythonOS/tree/feature/upystore-app
- 本次功能提交：https://github.com/FreakStudioCN/MicroPythonOS/commit/c9ef98af15870e7d0f0f5074a50b3bcb5a30d02d
- 复现说明：https://github.com/FreakStudioCN/MicroPythonOS/blob/feature/upystore-app/internal_filesystem/apps/com.freakstudio.upystore/README.md
- 证据包：https://github.com/FreakStudioCN/MicroPythonOS/blob/feature/upystore-app/docs/test-results/evidence/upystore-20261130.zip
- 发布资料与 MPK：https://github.com/FreakStudioCN/MicroPythonOS/tree/feature/upystore-app/docs/releases/upystore-1.1.1
- 上游已合并的历史贡献：https://github.com/MicroPythonOS/MicroPythonOS/pull/415
- 维护者后续建议：https://github.com/MicroPythonOS/MicroPythonOS/pull/415#issuecomment-7236469492

设备是 D-Shell／ESP32-S3 N16R8，16 MB Flash、8 MB PSRAM，ST7789V 240×320／GT911，SPI 80 MHz。仅访问 USB 序列号 E072A1F6807C0000 对应 COM11；同时连接的另一块 ESP32 未被访问。固件 MicroPythonOS 0.21.2／API 0，本轮没有重烧固件或 /lib 覆盖。内置商城原覆盖版本为 1.5.4，保留现有文件与用户设置，不冒称已更换为最新官方固件。

本轮 49 项 CPython、29 项原生 MicroPython、26 项设备检查通过，另有本轮人工确认。make lint、flake8、七个模块的 CPython／mpy-cross 语法和 MPK 结构、临时解压检查通过。原生测试包括实际 feed_async 解压、旧运行时回退、文件关闭及详情重试／生命周期保护。

辅助检查没有全部变绿：旧 API 索引记录 43 个未识别引用；平铺目录的导入检查记录 logging／shutil 风险，当前框架实际提供二者且实机已导入运行；Pylint 保留两条继承的 apps_list E0203 报告，对应已有 hasattr 守卫内的访问。原始结果和按源码／运行核对的说明均保留；generation_result 记为 partial，不能把这些辅助结果写成零错误。

设备包 com.freakstudio.upystore_r2.mpk 与 BadgeHub 候选 com.freakstudio.upystore_1.1.1.mpk 字节一致，37813 bytes；SHA256 73f69db25006390af1809bb3bde0235257f68863b70e406d22b48387b2ea5337。11 个安装文件逐项核对。local r2 不是已发布的服务端 revision。

CC Skill Smoke 1.0.0／revision 1，3872 bytes；SHA256 44b63bb4af00613edea5ce01069aa58e3032a7dad81a7e350b263c35a75418b6。真实请求含搜索、详情与 download?revision=1。旧示例详情仍返回 HTTP404：https://upystore.io/api/v1/apps/io-kontinyu-upystore-sample 。Danke／Show Battery 的历史包问题未全部复测，继续要求发布者修包，不放宽路径校验。评分写入、可选画像上报、摄像头扫码、OTA、全部第三方应用兼容和长期 TLS 稳定性不在已验收结论中。

证据包包含逐项设备结果、串口日志、主机和原生日志、安装与升级脚本、包清单／哈希、原始设备帧缓冲截图及人工确认。截图不是实拍视频；11 月 19 日及 20 日的旧材料保留原日期，不能替代本轮独立版视频。无新视频不会被写成商城功能未测。

测试前保存了 backup/upystore-before-refresh-20261130 分支和完整 Git bundle；历史提交与原材料保留。

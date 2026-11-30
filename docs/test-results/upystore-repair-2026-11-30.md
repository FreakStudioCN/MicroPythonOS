# uPyStore 更新列表与卸载保护修复（2026-11-30）

## 整体结论速览

独立 uPyStore 1.1.4 已修复“打开／搜索后待更新项消失”和“其他商城卸载后被旧记录重新装回”。通知进入、过滤搜索、目录失败和重试、从详情返回，都能保留有效的待更新项；应用在排队、查询详情、下载或解压期间被卸载时，会在安装前核验并取消更新。

本轮 D-Shell 自动化定向检查及公开 CC Skill Smoke 下载安装、启动、2+3=5、卸载重装和返回通过；用户确认触摸和基本操作正常。原内置 AppStore 文件、设置和原安装记录比对一致。

BadgeHub 仍是发布准备状态。修复没有解决全部网络超时、所有第三方包兼容或 OTA，也没有新增实拍视频。

## 功能进度总表

| 功能及作用 | 本轮完成与效果 | 当前问题及影响 | 下一步 |
| --- | --- | --- | --- |
| 待更新列表保持完整 | 通知进入、已安装列表首屏、过滤搜索、目录请求失败／恢复后，两项待更新应用均保留 | 不能把部分搜索结果当作全目录检查成功 | 继续按完整后台检查与局部界面展示分别管理；本项定向回归已通过 |
| 卸载后不被自动装回 | 在原内置商城实际卸载 peer 样例，独立旧记录不再构成更新；排队批量操作未重新下载 peer | 既有安装记录可留存，但不能代替真实安装文件 | 已增加实际安装判断及替换正式目录前的 update-only 检查，并保留回归 |
| 异步等待期间的卸载保护 | 详情、下载和解压期间移除应用的主机用例通过；设备在下载中真实删除后，安装器取消替换、释放锁并清理暂存 | 本项是受控竞态测试，不冒充公开双 revision 案例 | 保留日志和样例，发布后的公开升级案例另补 |
| 返回页面仍能批量更新 | 关闭后台通知并保持等待联网状态，从详情返回仍显示 Update 2 Apps；本地渲染不会取消恢复联网的检查资格 | 后台真实网络请求仍可能超时 | 保留等待／错误状态；网络根因继续按实际请求与日志定位 |
| 正常安装与打开 | 真实下载 CC Skill Smoke 1.0.0/r1，校验、安装、启动、2+3=5、卸载和再次安装通过；用户确认正常 | 一次详情请求超时后正常重试恢复；后台列表也记录到一次超时，不能称网络已根治 | 客户端与 OS 网络／服务端维护者结合日志继续复核持续失败场景 |
| BadgeHub 分发 | 最终包、图标、说明、设备截图已准备 | 尚未发布，公开发布后从官方商城安装尚未验收 | 发布负责人确认项目归属／创建与上传安排后，补发布到设备的链路；日期待确认 |

## 重点进展与基础概念大白话说明

后台更新清单像完整待办，搜索结果只是当前筛出来的一部分；界面刷新可以补充已知信息，不能用一页搜索结果覆盖整个待办。安装记录也像历史收据，不能证明应用现在仍在设备上，因此更新在正式替换目录前还要再次核实。

保留原商城的完整界面与管理流程、安全校验、暂存／回滚、路径、入口和缓存检查。本轮改动均在独立 App 内；内置 AppStore 和框架源码相对组织主线没有额外改动。

## 原始技术证据索引

- 组织修复 PR：https://github.com/FreakStudioCN/MicroPythonOS/pull/4
- 最终功能提交：https://github.com/FreakStudioCN/MicroPythonOS/commit/8f80cd9640a6fb9e34be2780371d0ff7f8c42e30
- 修复分支：https://github.com/FreakStudioCN/MicroPythonOS/tree/fix/upystore-pending-updates
- 原问题审阅：https://github.com/FreakStudioCN/MicroPythonOS/pull/3#issuecomment-7271959788
- 本轮证据包：https://github.com/FreakStudioCN/MicroPythonOS/blob/main/docs/test-results/evidence/upystore-repair-20261130.zip
- 最终 MPK 与发布资料：https://github.com/FreakStudioCN/MicroPythonOS/tree/main/docs/releases/upystore-1.1.4
- 历史 1.1.1 实测：https://github.com/FreakStudioCN/MicroPythonOS/blob/main/docs/test-results/upystore-standalone-2026-11-30.md

设备为 D-Shell／ESP32-S3 N16R8，ST7789V 240×320、GT911、SPI 80 MHz，MicroPythonOS 0.21.2／API 0；只访问 COM11／E072A1F6807C0000，未访问另一块 ESP32。本轮没有刷整套最新固件或覆盖 /lib。原内置 AppStore 仍为已有 1.5.4 覆盖版本，原文件与设置哈希均保持。

本轮 56 项 CPython、39 项原生 MicroPython、20 项设备检查通过，另有 1.1.4 人工“正常”确认；项目 make lint、语法、mpy-cross、MPK 结构和临时解压校验通过。原生测试包含真实 LVGL 列表、搜索、失败刷新、Activity 暂停／恢复；主机测试覆盖详情、下载和解压期间卸载。项目版本检查在 Windows 仅规范 git show 的路径分隔符后确认最终版本已更新。此前辅助 API 索引／导入／Pylint 的限制继续保留，不冒称这些辅助工具全部零错误。

最终包 com.freakstudio.upystore_r3.mpk 与 com.freakstudio.upystore_1.1.4.mpk 字节一致，38554 bytes；SHA256 6adf06265740ec8d53ef7d6cab204fd80ade9fadbfe7ac285355aaf5efd7aba4。11 个已安装文件与包逐项一致。本地 r3 不是服务端已发布 revision。

公开被测应用 CC Skill Smoke 1.0.0／revision 1，SHA256 44b63bb4af00613edea5ce01069aa58e3032a7dad81a7e350b263c35a75418b6。一次真实详情请求 https://upystore.io/api/v1/apps/com-example-cc-skill-smoke 出现 TimeoutError，正常按钮重试后安装和重新安装均成功。同期后台 https://upystore.io/api/v1/apps?limit=100&page=1&q= 也记录到 TimeoutError。保留失败和恢复日志，根因未查明；如持续复现，需 OS 网络／HTTP／TLS 与商城维护者结合服务端日志定位。

受控应用为 com.freakstudio.storetest_upgrade 与 com.freakstudio.storetest_peer，r1/1.0.0 → r2/1.1.0；旧辅助代码结果 5，新版 105，不重启重开验证。peer 经真实内置商城卸载后没有被批量重新安装；另一次在下载期间由受控操作真实删除 upgrade，最终替换前检查取消更新。测试应用已移除，测试请求替身已撤销，正常公开请求已恢复。

开发中的 1.1.2 候选曾出现重复重绘回调并导致设备失去响应，已补失败回归并修复，重启后重新部署。脚本的异步准备时机、旧安装记录前提和结果文件初始化问题也保留原始日志，未混算为最终通过结果。最终包版本与各中间候选包、哈希和日志分开保存。

本轮图片为真实设备帧缓冲截图，非手机实拍；没有新实拍视频。此前视频仍按各自日期和版本保留。BadgeHub 未发布、公开双 revision 案例未补、个别第三方包和历史 404 仍按原范围跟进，均不等同本轮客户端修复失败，也不外推成全部应用兼容或长期网络稳定。

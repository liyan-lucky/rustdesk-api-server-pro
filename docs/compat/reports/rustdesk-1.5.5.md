# RustDesk 1.5.5 兼容更新候选

> 自动生成的待验证候选，不代表本项目已兼容该版本。当前稳定基线保持 `1.4.9`。

## 官方发布

- 版本：[1.5.5](https://github.com/rustdesk/rustdesk/releases/tag/1.5.5)
- 发布时间：2026-12-08T11:40:02Z
- 源码对比：[1.4.9...1.5.5](https://github.com/rustdesk/rustdesk/compare/1.4.9...1.5.5)
- RustDesk 源码文件变化：633 个
- 与 API、认证、登录、设备、配置或同步相关的文件：44 个

## 官方发布说明

![image](https://github.com/rustdesk/rustdesk/assets/71636191/83754a64-31b8-47f0-8570-da22207759a9)

| Architecture | Windows | Ubuntu | Mac | Android | Flatpak | iOS | Web |
|--------------|---------|--------|-----|----------|---------|---------|---------|
| x86-64 (64-bit) | [EXE](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-x86_64.exe) &nbsp; [MSI](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-x86_64.msi) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-x86_64.deb) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-x86_64.dmg) | [Universal](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-universal-signed.apk) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-x86_64.flatpak) |  | [Go](https://rustdesk.com/web) |
| AArch64 (ARM64) | [EXE](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-aarch64.exe) &nbsp; [MSI](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-aarch64.msi) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-aarch64.deb) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-aarch64.dmg) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-aarch64-signed.apk) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-aarch64.flatpak) |  [App Store](https://apps.apple.com/us/app/rustdesk-remote-desktop/id1581225015) | |
| ARMv7 (32-bit) |  | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-armv7-sciter.deb) |  |  [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-armv7-signed.apk) |  |  |
| RISC-V (64-bit) |  | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-riscv64.deb) |  |  |  |  |
| x86-32 (32-bit) | [EXE](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-x86-sciter.exe) (Legacy)|  |  |  |  |  |

[![RustDesk Server Pro](https://img.shields.io/badge/RustDesk%20Server%20Pro-Advanced%20Features-blue)](https://rustdesk.com/pricing.html)

## For more downloads ([Fedora](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-0.x86_64.rpm) / [Arch Linux](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-0-x86_64.pkg.tar.zst) / [Suse](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-0.x86_64-suse.rpm) / [AppImage](https://github.com/rustdesk/rustdesk/releases/download/1.5.5/rustdesk-1.5.5-x86_64.AppImage)): [check below please](#)

## For the latest features: [check out the nightly build](https://github.com/rustdesk/rustdesk/releases/tag/nightly)

# Changelog
 <details>
 <summary>Changelog</summary>

# Added

- [feat: optionally close other connections with the remote desktop window #17447](https://github.com/rustdesk/rustdesk/pull/17447)
- [feat(client): add options to hide camera, terminal, and TCP tunneling menu entries on the controller #17442](https://github.com/rustdesk/rustdesk/pull/17442)

# Changes

- [revert(clipboard): drop the macOS file-url ownership check (#17328, #17435) #17476](https://github.com/rustdesk/rustdesk/pull/17476)

# Fixes

- [fix(flutter): let Tab leave the shortcut recorder #17421](https://github.com/rustdesk/rustdesk/pull/17421)
- [fix: wait briefly for the peer after rejecting a pending connection #17445](https://github.com/rustdesk/rustdesk/pull/17445)
- [fix(flutter): show session names in the CM tab dropdown #17444](https://github.com/rustdesk/rustdesk/pull/17444)
- [fix(clipboard): honor file-only mode on Windows #17463](https://github.com/rustdesk/rustdesk/pull/17463)
- [fix(windows): authenticate the portable service IPC server before sending its token #17455](https://github.com/rustdesk/rustdesk/pull/17455)
- [fix(linux): revoke uinput connections on logind session changes #17483](https://github.com/rustdesk/rustdesk/pull/17483)


</details>

## 疑似新增 API 路径

- `/api/heartbeat`（`src/hbbs_http/sync.rs`；API 矩阵状态：完整）
- `/api/switch-grant`（`src/hbbs_http/sync.rs`；API 矩阵状态：计划）

## 疑似移除 API 路径

- 未检测到增删的字面 API 路径。该扫描无法识别动态拼接路径或纯请求/响应字段变化。

## 重点变更文件

- `flutter/android/gradle/wrapper/gradle-wrapper.properties`
- `flutter/ios/Runner.xcodeproj/project.pbxproj`
- `flutter/ios/Runner/Base.lproj/LaunchScreen.storyboard`
- `flutter/ios/Runner/Base.lproj/Main.storyboard`
- `flutter/lib/common/widgets/address_book.dart`
- `flutter/lib/common/widgets/api_server_warning.dart`
- `flutter/lib/common/widgets/login.dart`
- `flutter/lib/common/widgets/oidc_auth_status.dart`
- `flutter/lib/desktop/widgets/update_progress.dart`
- `flutter/macos/Runner/DebugProfile.entitlements`
- `libs/base/protos/message.proto`
- `libs/base/src/config/keys.rs`
- `libs/base/src/config/mod.rs`
- `libs/base/src/platform/linux/wayland_probe.rs`
- `libs/base/src/protos/mod.rs`
- `res/msi/Package/Fragments/AddRemoveProperties.wxs`
- `res/msi/Package/Fragments/ShortcutProperties.wxs`
- `res/msi/preprocess.py`
- `res/rustdesk-server-pro-ar.svg`
- `src/auth_2fa.rs`
- `src/client.rs`
- `src/client/login_method.rs`
- `src/hbbs_http.rs`
- `src/hbbs_http/account.rs`
- `src/hbbs_http/downloader.rs`
- `src/hbbs_http/http_client.rs`
- `src/hbbs_http/sync.rs`
- `src/ipc.rs`
- `src/ipc/auth.rs`
- `src/ipc/config_tests.rs`
- `src/plugin/config.rs`
- `src/plugin/ipc.rs`
- `src/server/connection/trusted_devices.rs`
- `src/server/login_failure_check.rs`
- `src/trusted_devices/authority.rs`
- `src/trusted_devices/client.rs`
- `src/trusted_devices/config.rs`
- `src/trusted_devices/host.rs`
- `src/trusted_devices/legacy.rs`
- `src/trusted_devices/management.rs`
- `src/trusted_devices/mod.rs`
- `src/trusted_devices/policy.rs`
- `src/trusted_devices/storage.rs`
- `src/trusted_devices/tests.rs`

## 评审和验证清单

- [ ] 对照 `docs/API_MATRIX.md` 和上游源码确认请求/响应变化。
- [ ] 为新增或变更接口实现协议与鉴权验证。
- [ ] 运行后端单元测试、构建和兼容 smoke。
- [ ] 使用官方桌面客户端验证登录、地址簿、设备和会话流程。
- [ ] 完成验证后，再把兼容基线提升到 `1.5.5`。

## 扫描边界

本报告只提取源码差异中的字面 API 路径，并按文件名筛选重点源码。它不会完整推断动态拼接路径、字段语义或服务端行为，必须结合源码和客户端实测审核。

# RustDesk 1.5.4 兼容更新候选

> 自动生成的待验证候选，不代表本项目已兼容该版本。当前稳定基线保持 `1.4.9`。

## 官方发布

- 版本：[1.5.4](https://github.com/rustdesk/rustdesk/releases/tag/1.5.4)
- 发布时间：2026-12-05T04:25:33Z
- 源码对比：[1.4.9...1.5.4](https://github.com/rustdesk/rustdesk/compare/1.4.9...1.5.4)
- RustDesk 源码文件变化：628 个
- 与 API、认证、登录、设备、配置或同步相关的文件：44 个

## 官方发布说明

![image](https://github.com/rustdesk/rustdesk/assets/71636191/83754a64-31b8-47f0-8570-da22207759a9)

| Architecture | Windows | Ubuntu | Mac | Android | Flatpak | iOS | Web |
|--------------|---------|--------|-----|----------|---------|---------|---------|
| x86-64 (64-bit) | [EXE](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-x86_64.exe) &nbsp; [MSI](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-x86_64.msi) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-x86_64.deb) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-x86_64.dmg) | [Universal](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-universal-signed.apk) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-x86_64.flatpak) |  | [Go](https://rustdesk.com/web) |
| AArch64 (ARM64) | [EXE](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-aarch64.exe) &nbsp; [MSI](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-aarch64.msi) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-aarch64.deb) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-aarch64.dmg) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-aarch64-signed.apk) | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-aarch64.flatpak) |  [App Store](https://apps.apple.com/us/app/rustdesk-remote-desktop/id1581225015) | |
| ARMv7 (32-bit) |  | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-armv7-sciter.deb) |  |  [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-armv7-signed.apk) |  |  |
| RISC-V (64-bit) |  | [Download](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-riscv64.deb) |  |  |  |  |
| x86-32 (32-bit) | [EXE](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-x86-sciter.exe) (Legacy)|  |  |  |  |  |

[![RustDesk Server Pro](https://img.shields.io/badge/RustDesk%20Server%20Pro-Advanced%20Features-blue)](https://rustdesk.com/pricing.html)

## For more downloads ([Fedora](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-0.x86_64.rpm) / [Arch Linux](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-0-x86_64.pkg.tar.zst) / [Suse](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-0.x86_64-suse.rpm) / [AppImage](https://github.com/rustdesk/rustdesk/releases/download/1.5.4/rustdesk-1.5.4-x86_64.AppImage)): [check below please](#)

## For the latest features: [check out the nightly build](https://github.com/rustdesk/rustdesk/releases/tag/nightly)

# Changelog
 <details>
 <summary>Changelog</summary>

# Added

- [feat: support custom Quit button text in incoming-only clients #16968](https://github.com/rustdesk/rustdesk/pull/16968)
- [feat: allow custom clients to hide username and password login #17092](https://github.com/rustdesk/rustdesk/pull/17092)
- [Feat: Windows, and an option to skip firewall rules #17107](https://github.com/rustdesk/rustdesk/pull/17107)
- [macOS: implement View Camera (remote camera viewing) #17135](https://github.com/rustdesk/rustdesk/pull/17135)
- [feat(linux): ship DRM capture in every Linux package behind allow-drm-capture #17089](https://github.com/rustdesk/rustdesk/pull/17089)
- [Make the idle API heartbeat interval configurable #17256](https://github.com/rustdesk/rustdesk/pull/17256)
- [Add keyboard mode to Display settings #17236](https://github.com/rustdesk/rustdesk/pull/17236)
- [feat: add custom client options to hide session toolbar actions and menus #17318](https://github.com/rustdesk/rustdesk/pull/17318)
- [ci: add linux riscv64 build #16374](https://github.com/rustdesk/rustdesk/pull/16374)
- [Feature: Address book & accessible devices side panels resizable #17153](https://github.com/rustdesk/rustdesk/pull/17153)

# Changes

- [refact: Remove outdated selinux helper card #17197](https://github.com/rustdesk/rustdesk/pull/17197)
- [Update rustls to 0.23.46 #17371](https://github.com/rustdesk/rustdesk/pull/17371)


# Fixes

- [fix(macos): use a patched default-net 0.22 to fix a launch panic #16954](https://github.com/rustdesk/rustdesk/pull/16954)
- [fix(flutter): show Windows drives when sorting by size or type #16973](https://github.com/rustdesk/rustdesk/pull/16973)
- [clipboard: declare file sizes in the Windows file list #16240](https://github.com/rustdesk/rustdesk/pull/16240)
- [fix(linux): preserve maximized layout after minimize and restore #16988](https://github.com/rustdesk/rustdesk/pull/16988)
- [fix(android): move the log toggle native into ffi.FFI #16993](https://github.com/rustdesk/rustdesk/pull/16993)
- [fix(linux): forward horizontal wheel events through uinput #16986](https://github.com/rustdesk/rustdesk/pull/16986)
- [fix(lang): pick the Norwegian translation for no and nn locales #17010](https://github.com/rustdesk/rustdesk/pull/17010)
- [fix(fs): recognise compressed file extensions in any letter case #17017](https://github.com/rustdesk/rustdesk/pull/17017)
- [fix: subscribe clipboard services from permission switches only after authorization #17065](https://github.com/rustdesk/rustdesk/pull/17065)
- [fix: ignore keyboard and clipboard switches on non-remote connections #17062](https://github.com/rustdesk/rustdesk/pull/17062)
- [fix(android): sync input service state to enable-keyboard without the UI #17064](https://github.com/rustdesk/rustdesk/pull/17064)
- [fix(android): enforce keyboard permission for remote input #17061](https://github.com/rustdesk/rustdesk/pull/17061)
- [fix(terminal): background opacity, 1.0 #17075](https://github.com/rustdesk/rustdesk/pull/17075)
- [fix: win, reg update, check #17040](https://github.com/rustdesk/rustdesk/pull/17040)
- [fix(linux): keep the cursor visible over blank X11 cursors #17078](https://github.com/rustdesk/rustdesk/pull/17078)
- [fix(linux/uinput): round relative mouse moves symmetrically #17087](https://github.com/rustdesk/rustdesk/pull/17087)
- [Initialize libsodium before anything uses it #16974](https://github.com/rustdesk/rustdesk/pull/16974)
- [fix(wayland): preserve unmatched streams and validate display offset cache #17073](https://github.com/rustdesk/rustdesk/pull/17073)
- [fix(mobile): align the virtual mouse handle with the peer cursor #17108](https://github.com/rustdesk/rustdesk/pull/17108)
- [Fix/privacy mode2 initialization #17090](https://github.com/rustdesk/rustdesk/pull/17090)
- [Fix/windows clipboard response leak #17113](https://github.com/rustdesk/rustdesk/pull/17113)
- [fix: omit preset address book password from sysinfo uploads #17130](https://github.com/rustdesk/rustdesk/pull/17130)
- [fix(windows): show an installation tip for a missing service #16948](https://github.com/rustdesk/rustdesk/pull/16948)
- [fix(ci): keep the caret in dialog text fields on Flutter 3.44 desktop builds #17146](https://github.com/rustdesk/rustdesk/pull/17146)
- [Fix/macos update dmg eject #16921](https://github.com/rustdesk/rustdesk/pull/16921)
- [Fix/cm chat remote input #17119](https://github.com/rustdesk/rustdesk/pull/17119)
- [fix(windows): send navigation keys with the extended flag #17174](https://github.com/rustdesk/rustdesk/pull/17174)
- [Fix/tcp websocket error propagation #16946](https://github.com/rustdesk/rustdesk/pull/16946)
- [fix(linux): capture Wayland portals that offer only DMA-BUF (niri) #17175](https://github.com/rustdesk/rustdesk/pull/17175)
- [fix(fs): compare modified time in whole seconds in write confirmation #17290](https://github.com/rustdesk/rustdesk/pull/17290)
- [fix(terminal): call ConPTY as stdcall so the 32-bit Windows terminal helper no longer crashes #17302](https://github.com/rustdesk/rustdesk/pull/17302)
- [fix(android): list interfaces without RTM_GETLINK #17303](https://github.com/rustdesk/rustdesk/pull/17303)
- [Drmtap packet min #17286](https://github.com/rustdesk/rustdesk/pull/17286)
- [fix(linux): reap xrandr child process in change_resolution_directly #17213](https://github.com/rustdesk/rustdesk/pull/17213)
- [fix(wayland): no "select the screen" hint when the restore token skips the picker #17319](https://github.com/rustdesk/rustdesk/pull/17319)
- [fix(wayland): send portal wheel scrolls as discrete steps #17295](https://github.com/rustdesk/rustdesk/pull/17295)
- [Fix/unix ipc auth #17235](https://github.com/rustdesk/rustdesk/pull/17235)
- [fix(windows): forward Unicode Auto-Type input #16481](https://github.com/rustdesk/rustdesk/pull/16481)
- [fix(linux): keep the window background transparent with Flutter >= 3.27 #17347](https://github.com/rustdesk/rustdesk/pull/17347)
- [fix(appimage): look up host libraries in /usr/lib on aarch64 #17358](https://github.com/rustdesk/rustdesk/pull/17358)
- [fix(clipboard): avoid triggering lazy macOS file URL providers #17328](https://github.com/rustdesk/rustdesk/pull/17328)
- [fix(flutter): leave no orphan "waiting for image" dialog on reconnect #17357](https://github.com/rustdesk/rustdesk/pull/17357)
- [Fix/privacy mode display crash recovery #17333](https://github.com/rustdesk/rustdesk/pull/17333)
- [fix: keep the Telegram bot token out of logs and off TLS fallback #17375](https://github.com/rustdesk/rustdesk/pull/17375)
- [fix(macos): stop ScreenCaptureKit audio capture when the stream is dropped #17378](https://github.com/rustdesk/rustdesk/pull/17378)
- [fix(linux): wake the tray event loop at its WaitUntil deadline #17403](https://github.com/rustdesk/rustdesk/pull/17403)
- [fix(mobile): keep file manager bottom sheet above system navigation bar #17393](https://github.com/rustdesk/rustdesk/pull/17393)
- [fix(appimage): verify bundled apt packages and keep the CWD off search paths #17404](https://github.com/rustdesk/rustdesk/pull/17404)
- [fix(windows): ship app icons with a frame for every shell size #17412](https://github.com/rustdesk/rustdesk/pull/17412)
- [fix(mobile): move the key bar out of the canvas gesture region #17379](https://github.com/rustdesk/rustdesk/pull/17379)
- [fix: improve close reason delivery during session shutdown #17279](https://github.com/rustdesk/rustdesk/pull/17279)
- [fix(linux): restrict root terminals to the active root desktop #17395](https://github.com/rustdesk/rustdesk/pull/17395)
- [fix(linux): do not start --server while the system is entering sleep #17373](https://github.com/rustdesk/rustdesk/pull/17373)
- [Fix remote ID text being selected when peer suggestions refresh on Flutter 3.44 desktop #17419](https://github.com/rustdesk/rustdesk/pull/17419)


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
- [ ] 完成验证后，再把兼容基线提升到 `1.5.4`。

## 扫描边界

本报告只提取源码差异中的字面 API 路径，并按文件名筛选重点源码。它不会完整推断动态拼接路径、字段语义或服务端行为，必须结合源码和客户端实测审核。

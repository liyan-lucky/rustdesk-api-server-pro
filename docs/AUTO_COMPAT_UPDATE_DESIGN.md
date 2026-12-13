# RustDesk 官方版本跟踪与兼容更新流程

## 目标

RustDesk 客户端接口不是稳定公开协议。自动流程负责发现上游版本、比较源码、提取可能变化的 API 路径，并生成候选清单和评审 PR；只有经过代码审查和客户端验证后，维护者才提升稳定兼容基线。

## 线上流程

`.github/workflows/rustdesk-compat-watch.yml` 每天 UTC 03:17 运行，也支持 `workflow_dispatch` 手动触发。

1. `check-rustdesk-release.py` 请求 GitHub `releases/latest`，只接受正式稳定版，并按语义版本比较 `docs/compat/rustdesk-current.json` 中的稳定基线。
2. 如果上游版本更高，流程取稳定基线和最新 tag 的源码差异，筛选登录、认证、设备、地址簿、配置、同步等相关源码，提取增删的字面 API 路径，并标记它们是否已列入本项目 API 矩阵。
3. 生成 `docs/compat/candidates/rustdesk-<版本>.json` 和 `docs/compat/reports/rustdesk-<版本>.md`，报告包含官方发布说明、源码变更文件、疑似 API 路径和验证清单。
4. GitHub Actions 自动创建评审 PR。同一 tag 已有候选文件时不重复建 PR。
5. 维护者检查报告，补齐服务端实现和验证；确认完成后再显式提升稳定兼容基线。

候选生成不会更改 `rustdesk-current.json`、Go 兼容常量或项目 `VERSION`。它不会自动合并 PR、部署服务或声称新版本已兼容。

## 兼容基线提升

`scripts/compat/update-compat-target.sh` 保留给完成验证后的人工操作。必须显式追加 `--promote-after-validation` 才会改动稳定兼容清单和 Go 常量。更新后的版本从兼容清单读取，`scripts/compat/smoke-api.sh` 不再硬编码客户端版本。

提升前至少完成：

- 检查上游发布说明与源码差异，并更新 `docs/API_MATRIX.md`。
- 为新协议实现请求校验、鉴权、持久化和错误处理。
- 运行后端单元测试、构建、Docker smoke 和带认证的 API 检查。
- 使用官方桌面客户端验证 WebAuth/OIDC、地址簿、设备和会话流程。
- 检查鉴权、审计和数据库升级路径。

自动版本巡检不应自动改变登录、鉴权、授权、签名验证或 license 行为，也不应自动合并未经验证的代码。

## 当前跟踪状态

- 稳定兼容基线仍为 `1.4.9`，见 `docs/compat/rustdesk-current.json`。
- 官方 RustDesk 最新稳定版已到 `1.5.5`；1.4.9 至 1.5.5 的候选见 `docs/compat/candidates/rustdesk-1.5.5.json` 和 `docs/compat/reports/rustdesk-1.5.5.md`，候选不等同于兼容声明。
- 1.5.4 起新增 `POST /api/switch-grant`，1.5.5 仍使用。客户端用设备密钥签名请求，并根据 `accepted`、`server_time` 响应处理时钟偏差。当前项目没有对应的设备公钥注册/可信绑定和一次性 grant 存储，不能安全地返回成功占位值；需先确认设备身份来源和授权生命周期。

## 文件

| 路径 | 用途 |
| --- | --- |
| `scripts/compat/check-rustdesk-release.py` | 在线检测官方最新稳定版并输出差异元数据 |
| `scripts/compat/analyze-rustdesk-release.py` | 比较两个官方 tag 并生成候选及报告 |
| `scripts/compat/update-compat-target.sh` | 完成验证后显式提升稳定兼容基线 |
| `scripts/compat/smoke-api.sh` | 按当前稳定兼容版本执行 API smoke |
| `docs/compat/rustdesk-current.json` | 当前稳定兼容基线 |
| `docs/compat/candidates/` | 每个官方版本的待验证候选清单 |
| `docs/compat/reports/` | 每个官方版本的源码差异和评审报告 |

差异扫描只识别所筛选源码中的字面路径，不能推断动态拼接路径、字段语义或完整服务端行为。最终实现仍需阅读上游源码并通过真实客户端流程验证。

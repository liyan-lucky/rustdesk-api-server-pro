# 变更日志

## 未发布
- 修复 Docker 更新时继承旧容器 `APP_VERSION` / `BUILD_TIME` 环境变量，导致新镜像仍显示旧构建信息的问题。

### RustDesk 客户端兼容

- 上游版本巡检改为比较 RustDesk 稳定基线与最新正式 release 的源码差异，并自动生成待验证候选清单和评审 PR；巡检不再自动修改稳定兼容声明。
- smoke 脚本从兼容清单读取目标版本，避免升级基线后测试仍固定检查旧版本。
- 对齐 RustDesk 1.5.5 最新稳定版候选，继续记录 1.5.4 起新增的 `/api/switch-grant` 协议缺口；在设备签名、公钥来源和 grant 生命周期明确前不返回成功占位值。
- 修复客户端 OAuth 结果页和服务器连接配置页的翻译函数类型检查错误；声明 SVG 图标和 Vue 插件构建所需依赖，并固定镜像使用 pnpm 9.15.9。

### 新功能

- 完成 ja-jp、ko-kr、ru-ru、es-es、fr-fr 多语言翻译，翻译覆盖率从约 37% 提升至约 70%。
- Web 登录、客户端 OAuth 结果页及 WebAuth/Passkey 页面统一支持固定星空图、Bing 每日聚焦和浏览器本地上传图片。
- 主题配置新增“全部页面显示背景”开关；登录页始终使用所选背景。

### 维护

- 项目版本提升至 `1.3.0`。
- 将变更日志、发布说明、待办和历史开发日志从仓库根目录归档到 `docs/`。
- 更新 i18n 质量检查配置，调整 ja-jp/ko-kr/es-es/ru-ru 阈值允许 en-us 回退。
- 更新 i18n 基线对比阈值，允许 ja-jp/ko-kr/es-es/ru-ru 使用 en-us 回退。

### 修复

- 修复由移动端切换回桌面布局后主菜单外层未显式透出背景，导致毛玻璃透明效果丢失的问题，并补充 WebKit 浏览器的背景模糊兼容。
- 修复移动端登录卡片宽度叠加内边距后超出视口，导致用户名、密码、确认按钮和第三方登录按钮被截断的问题。
- 修复移动端侧栏外层不透明背景阻断毛玻璃效果，导致工具菜单呈灰色且未跟随主题透明度的问题。
- 修复 RustDesk 官方客户端通过 WebAuth 登录时，管理员账号在首次 `/api/oidc/auth-query` 被错误拒绝并导致后续持续返回 `ERR-2008` 的问题。
- 管理员可作为客户端登录用户，但签发的客户端令牌始终保持 `is_admin=false`；成功查询结果可幂等读取。
- 客户端登录文档改以官方 `/api/login-options`、`/api/oidc/auth`、`/api/oidc/auth-query` 协议为准。
- 修复 fr-fr 的 `action` 字段未翻译问题（`Action` → `Opération`）。
- 修复毛玻璃效果初始化时机问题，确保 CSS 变量注入后再计算毛玻璃变量。

### 性能优化

- 添加背景图片预加载标签，减少首页加载延迟。

## v1.2.29 (2026-08-07)

### 新功能

#### 1. 普通用户查看权限增强
- **目标**: 普通用户可以查看日志审计和系统设置信息（只读），但不能执行操作
- **实现**:
  - 新建 `AdminOrUserAuth` 中间件（`backend/app/middleware/auth.go:145`）
  - 修改路由：audit/system 控制器移到 AdminOrUserAuth（`backend/app/route.go`）
  - 15个操作类API添加 isAdmin 检查，非admin返回401
  - 前端路由 roles 修改：audit/system 子路由改为 `['R_SUPER', 'R_USER']`（oauth/tokens除外）
  - 前端操作按钮添加 isAdmin 控制：所有清除/编辑/添加按钮

#### 2. 客户端OAuth统一回调
- **目标**: 统一回调URL，让客户端和admin共用回调端点
- **实现**:
  - `resolveClientCallbackURL` 使用 admin 回调URL
  - `ConsumeUnifiedCallback` 统一回调处理函数
  - `HandleOauthCallback` 根据 pollToken 返回HTML页面或302重定向
  - OAuth回调页面显示按钮链接到 `rustdesk://oauth/callback?poll_token=xxx`
  - 添加HTML注释调试信息

### 修改的文件

#### 后端
- `backend/app/middleware/auth.go` - 新增 AdminOrUserAuth 中间件
- `backend/app/route.go` - 修改路由中间件配置
- `backend/app/controller/admin/auth.go` - 修改 HandleOauthCallback 和 renderOAuthCallbackPage
- `backend/internal/service/oauth_provider_service.go` - 新增 ConsumeUnifiedCallback 和 resolveClientCallbackURL
- `backend/app/controller/admin/audit.go` - 添加 isAdmin 检查
- `backend/app/controller/admin/dashboard.go` - 添加 isAdmin 检查
- `backend/app/controller/admin/mail_template.go` - 添加 isAdmin 检查
- `backend/app/controller/admin/mail_logs.go` - 添加 isAdmin 检查
- `backend/app/controller/admin/token.go` - 添加 isAdmin 检查
- `backend/app/controller/admin/oauth.go` - 添加 isAdmin 检查
- `backend/app/controller/admin/security_audit.go` - 添加 isAdmin 检查
- `backend/app/controller/admin/error_log.go` - 添加 isAdmin 检查
- `backend/app/controller/admin/container_log.go` - 添加 isAdmin 检查

#### 前端
- `soybean-admin/src/router/elegant/routes.ts` - 修改路由 roles 配置
- `soybean-admin/src/views/audit/*/components/table-header.vue` - 添加清除按钮 isAdmin 控制
- `soybean-admin/src/views/audit/system-logs/index.vue` - 添加清除按钮 isAdmin 控制
- `soybean-admin/src/views/system/mail_template/index.vue` - 添加编辑列 isAdmin 控制
- `soybean-admin/src/views/system/mail_template/components/table-header.vue` - 添加添加按钮 isAdmin 控制
- `soybean-admin/src/views/home/modules/server-connection-config.vue` - 添加编辑按钮 isAdmin 控制

#### 文档
- `VERSION` - 更新到 1.2.29
- `README.md` - 更新最近更新
- `AGENTS.md` - 新建项目开发指南
- `CHANGELOG.md` - 新建变更日志
- `docs/CURRENT_STATUS.md` - 更新为统一状态文档（合并原 PROJECT_STATUS.md）
- `docs/LESSONS_LEARNED.md` - 更新为统一经验文档（合并原 TECHNICAL_NOTES.md）

### 测试状态
- ✅ 已部署到设备
- ✅ 普通用户查看权限功能正常
- ⏳ 客户端OAuth回调等待用户测试确认

### 已知问题
- 客户端OAuth回调：浏览器安全提示显示当前页面URL，需要用户确认这是正常行为

## v1.2.28 (2026-08-06)

### 新功能
- OAuth统一回调基础实现
- 客户端和admin共用回调端点

### 修改的文件
- `backend/internal/service/oauth_provider_service.go` - 新增统一回调处理
- `backend/app/controller/admin/auth.go` - 修改回调处理逻辑

## v1.2.27 (2026-08-05)

### 新功能
- AdminOrUserAuth中间件基础实现

### 修改的文件
- `backend/app/middleware/auth.go` - 新增中间件
- `backend/app/route.go` - 应用中间件

## 历史版本

更早的版本变更请查看 Git 提交历史。

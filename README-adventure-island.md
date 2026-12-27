# 编程冒险岛 · 星辉群岛

这是独立的响应式网页演示，目录为 `adventure-island/`，不覆盖仓库根目录的其他项目。

## 本地预览
直接打开 `index.html`。

## 在线发布
仓库配置了 GitHub Actions 自动发布工作流：`.github/workflows/deploy-adventure-island.yml`。
推送到 `main` 后，工作流会将 `adventure-island/` 发布到 GitHub Pages。首次发布时如 GitHub 提示启用 Pages，请在仓库 Settings → Pages 中将 Build and deployment 的 Source 设为 GitHub Actions。

## 当前范围
- 手机、平板、电脑自适应界面
- 首页导航与玩法入口交互
- 每日补给箱本地演示奖励

注意：这是前端 UI 演示，不含账号系统、云端存档、多人 PK、真实排行榜或原网站数据接口。要接入这些功能，需要后端服务及原站授权/API。

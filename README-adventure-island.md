 # 编程冒险岛 · 星辉群岛

响应式网页游戏，支持手机、平板与桌面浏览器。

## 当前玩法
- 编程闯关：变量、条件、循环、函数、数组，共 5 关。
- 地图探索：按通关进度解锁 5 个区域。
- 精灵收集与切换、Labubu 金币盲盒。
- 本机 AI 训练 PK；在线房间入口需 Supabase。
- 农场播种、成熟与收获；钓鱼与鱼类图鉴。
- 每日补给、等级成长、金币、宝石、本机存档。

## 云端配置
1. 创建 Supabase 项目。
2. 在 SQL Editor 执行 adventure-island/supabase-setup.sql。
3. 游戏「账号」页填写 Project URL 与公开 anon/publishable key。
4. 注册登录后可上传/恢复存档、读取在线排行榜、创建在线房间。

仅使用公开 anon/publishable key，绝不要把 service_role key 放入网页。当前在线竞技已实现建房写入；匹配加入、完整回合制真人对战与反作弊仍需下一阶段服务逻辑。训练赛是本机模拟对手。

## 发布
推送 main 分支的 adventure-island/ 目录变更后，GitHub Actions 自动发布 GitHub Pages。

# Crystal of Atlan — International Auction Monitor

独立于仓库根目录 DNF 项目的晶核国际服拍卖行监控模块。

## 当前配置
- 区域：亚洲服（Asia）
- 监控范围：全部可交易商品（由数据源实际返回范围决定）
- 目标刷新：60 秒
- 数据库：SQLite（可后续迁移 PostgreSQL）
- 面板：FastAPI + 原生 HTML/JS

## 重要：实时数据源状态
目前**没有验证到可公开访问、覆盖晶核国际服亚洲服拍卖行实时挂单的官方 API**。CoA Index（https://coa.skykeep.net/）是从游戏文件读取的静态商品资料库，不是实时价格 API。因此本项目不会将它伪装成实时行情源，也不会生成模拟价格。

系统采用可插拔 JSON 数据源适配器。配置公开、获准访问的数据源后，适配器预期接收如下 JSON：
```json
{
  "items": [
    {
      "item_id": "unique-item-id",
      "name": "Item name",
      "category": "materials",
      "price": 12345,
      "quantity": 1,
      "currency": "gold",
      "market_type": "listing",
      "listed_at": "2026-12-27T08:00:00Z"
    }
  ],
  "next_cursor": null
}
```
也支持直接返回数组。字段可通过环境变量映射（见 `.env.example`）。

## 启动
```bash
cd coa-international
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```
打开 http://localhost:8000

默认不开启采集，因为尚未配置已验证的数据源。配置 `MARKET_API_URL` 后，系统才会尝试每 60 秒读取一次；请遵守数据源服务条款、访问频率限制及游戏规则。不要配置账号密码、Cookie、会话令牌或绕过登录/反作弊的接口。

## API
- `GET /api/status` 采集状态和数据源健康状态
- `GET /api/items` 当前商品价格（最近一次成功采集）
- `GET /api/history/{item_id}` 商品历史价格
- `POST /api/collector/run` 手动触发一次采集（需配置数据源）
- `GET /health` 健康检查

## 部署注意
60 秒采集需要持续运行的常驻服务（VPS、容器平台等）。GitHub Actions 定时任务不适合作为精确 60 秒调度器。GitHub Pages 只能托管静态面板，不能运行后台采集器。

## 目录
- `app/main.py` API、SQLite、调度器
- `app/provider.py` 数据源适配器
- `app/static/index.html` 监控面板
- `.env.example` 配置模板

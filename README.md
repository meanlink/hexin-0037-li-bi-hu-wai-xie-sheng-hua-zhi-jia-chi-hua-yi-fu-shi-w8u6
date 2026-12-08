# 立笔 · 户外写生画纸夹持滑移复试

油桐里绘画工坊的四名助教每周为两组写生课准备画板和夹组。他们用桌面模拟工位比较纸张滑移，之前靠纸条记风档和夹位，经常漏掉纸边夹痕。两班同时领用时，某规格只剩的一组夹也可能被重复登记。系统把画板、纸张留边、夹垫、夹组和实测回验连起来，助教按已签复试单领出课堂试用套件。示例压力、风档和纸样观测全部由程序模拟。

## 启动

```sh
cp .env.example .env
docker compose up -d --build --wait
curl -fsS http://127.0.0.1:18386/health
docker compose exec -T backend python -m scripts.seed_demo
```

API 网关在 `127.0.0.1:18386`，直连服务在 `127.0.0.1:19386`，本机数据库端口为 `17886`。`/openapi.json` 提供接口契约，`/auth/login` 提供演示令牌。容器包括 Nginx 网关、FastAPI、Python worker、PostgreSQL 和 Redis，五项均有健康检查。

| 角色 | 演示密码 | 工作 |
|---|---|---|
| operator | `operator-hexin-demo` | 申请试摆、占用夹组、登记滑移和纸边验样、领用归还 |
| admin | `admin-hexin-demo` | 追加模拟试验、独立签审可领用样品 |
| viewer | `viewer-hexin-demo` | 查设备档案、库存、计算结果和试用单 |

`.env` 管理宿主端口、`JWT_SECRET`、`DB_PASSWORD` 和 `SEED_DEMO`。演示初始化补齐 2 种画板、4 个夹垫、2 种画纸、4 个夹组和 288 次模拟观测。已有的库存占用和试用单会保留。

## 11 月 29 日工位剧本

1. 09:00，第一班用 `BOARD-SLIM`、`PAD-CORK` 和灰纹薄稿纸开立 `CLASS-PAGE-37`。纸张留白 9 mm，在模拟风档 1.24 下要求滑移不超过 6.2 mm。
2. 09:05，worker 评估四个夹组。深颚夹超过留白边界，`PACK-TWIN` 进入候选。
3. 09:10，第一班预留仅有的两只加衬夹。第二班已完成各自的滑移试算，但占用同一组时收到库存冲突。
4. 09:22，助教录入三次模拟滑移 2.8、3.1、3.2 mm，纸边无痕，管理员复核后签发试用。
5. 10:30，第一班归还夹组，系统释放库存，第二班取得同一夹组开始复试。
6. 10:36，第二班的滑移读数稳定，纸样却出现纵向压痕。系统拒绝签字并释放该预留。
7. 11:00，第三班选用无模拟记录的 `PAD-NEW`，系统保存缺乏试验覆盖的阻断依据。

## 数据与模型

`/equipment` 查询画板边距、纸张留白、夹垫摩擦指标和夹组几何。`/stock` 查询各规格可用量。`POST /calibrations` 由管理员登记合成观测。`POST /setups` 发起试算，`GET /setups/{id}` 读取候选、占用、复试与签字。子路由 `/hold`、`/retest`、`/sign`、`/issue` 和 `/return` 管理实物模拟交接。

输入为画板幅宽、纸张厚度、夹垫摩擦、纸面涂层、模拟风档、夹力和夹距。先展开二次多项式，再标准化并拟合 Huber 线性回归。最近的校准组完整保留作验证，返回绝对误差中位数、二次项个数、离群试验标记数和观测 SHA-256。模型只为有足够历史且风档落在该画板、夹垫、纸种和夹组的既有范围内的组合做推断。夹颚、画板宽度和锁定的纸边边距独立校验。复试须没有夹痕或破损、所有读数不超过上限且同组极差不超过 3 mm，再由另一位管理员签字。

状态在 `domain/contracts.py`、`migrations/030_clip_allocation.sql` 和 `040_retest_signoff.sql` 中定义。认证角色见 `migrations/001_core.sql` 与路由权限。模型、库存和复试模块在 `backend/domain/`。本地开发可安装 `backend/requirements.txt` 并配置 PostgreSQL、Redis，从 `backend/` 启动 `uvicorn main:app` 与 `python -m core.queue_worker`。项目许可证见 `LICENSE`。

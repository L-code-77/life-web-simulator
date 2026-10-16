# 人生模拟器 (Life Simulator)

一款基于 Web 的文字人生模拟游戏。从出生到死亡，每一次选择都影响你的命运轨迹。

## 快速启动

### 方式一：双击 exe（推荐）

双击 **人生模拟器.exe**，程序启动本地服务后自动打开浏览器访问 http://localhost:3001（首次启动需解压约 3~5 秒）。

账号、存档、排行榜数据保存在 exe 同目录的 `life_simulator.db`；若开始菜单等目录不可写，会自动改存到 `%LOCALAPPDATA%\LifeSimulator`。启动异常时会在 exe 同目录写入 `启动日志.txt`。

### 方式二：手动启动

```bash
cd backend
pip install -r requirements.txt
python -X utf8 app.py
```

浏览器访问 http://localhost:3001。开发调试可执行 `cd frontend && npm install && npm run dev`（Vite 热更新，端口 5173）。

### 方式三：自行打包 exe

```bash
cd frontend && npm run build && cd ..
python -X utf8 -m PyInstaller --onefile --noconsole --name 人生模拟器 ^
  --paths backend --add-data "backend/events_data.json;backend" ^
  --add-data "frontend/dist;frontend/dist" --hidden-import app ^
  --hidden-import game_engine_base --hidden-import game_engine_class ^
  --collect-submodules data backend/_runner.py
```

产物为 `dist/人生模拟器.exe`，可直接分发（无需 Python 环境）。

### 运行测试

```bash
python -X utf8 -m pytest tests -q
```

## 技术栈

| 层       | 技术                                             |
| :------- | :----------------------------------------------- |
| 前端     | React 19 + TypeScript + Vite（静态构建于 frontend/dist/）|
| 后端     | Python 3.12 + Flask                             |
| 数据库   | SQLite（无需安装）                              |
| 事件数据 | JSON 配置，约 1270 个事件                       |

## 游戏内容

### 核心机制

- **季度推进** — 一年四个季度，每季度推进一次事件选择
- **12 项核心属性** — 体力、智力、魅力、财富、快乐、健康、道德、意志力、学识、职业声望、人脉、运气
- **6 项派生属性** — 学术能力、战斗力、商业嗅觉、社交影响力、创造力、抗压阈值
- **寿命系统** — 50 岁后属性开始衰减，健康/体力归零则死亡
- **多周目 (NG+)** — 每次轮回继承成就与部分属性，天赋解锁更多选项

### 事件系统（约 1270 个事件）

| 阶段     | 数量 | 年龄段                 |
| :------- | :--: | :--------------------- |
| 🧸 童年   | 76  | 0-12 岁                |
| 📚 求学   | 59  | 6-18 岁               |
| 🎯 青少年 | 59  | 13-18 岁               |
| 🏫 大学   | 52  | 18-22 岁               |
| 💼 工作   | 57  | 22-40 岁               |
| 🏠 中年   | 57  | 35-55 岁               |
| 👴 老年   | 90  | 55-70 岁               |
| 🌅 暮年   | 87  | 70+ 岁                 |
| 🔮 隐藏   | 733 | 全年龄段（需触发条件） |

### 职业系统（6 条路线 × 7 级晋升）

| 路线     | 触发条件        | 最高职位   |
| :------- | :-------------- | :--------- |
| 💻 科技 | 学术能力 ≥ 50 | CTO |
| 📈 商业 | 商业嗅觉 ≥ 45 | CEO |
| 🎨 创意 | 创造力 ≥ 45 | 创意大师 |
| 🏛 公务员 | 社交影响力 ≥ 45 | 部级 |
| 🏆 体育 | 战斗力 ≥ 60 | 体域巨星 |
| 🚀 创业 | 抗压阈值 ≥ 45 | 商业巨头 |

- 22 岁大学毕业时根据属性动态解锁可选路线
- 派生属性达标即可晋升，两次晋升间隔至少 4 年
- 每季度自动发放薪资

### 九大隐藏体系

| 体系        | 修炼路线（9 境）                                             |
| :---------- | :----------------------------------------------------------- |
| 🔮 修仙·超脱 | 凡人→开灵→筑基→金丹→元婴→化神→合体→渡劫→大乘→飞升 |
| 🧛 血族觉醒 | 人类→初拥→夜行者→血侍→血族骑士→血之伯爵→血之侯爵→血之公爵→血族亲王→血祖 |
| 🐺 兽化变体 | 人类→兽化初显→半兽→兽血沸腾→兽王→领主→大领主→兽皇→远古兽神→万兽之主 |
| 🤖 机械飞升 | 人类→义体改造→神经接入→机械强化→半机械→智能融合→数据意识→机械之王→星球意识→宇宙意志 |
| 👻 通灵·冥界 | 凡人→灵觉初开→通灵者→驱灵师→灵界行者→灵魂掌控→亡灵使者→冥界审判官→冥界之主→轮回主宰 |
| 🎨 艺术通神 | 凡人→灵感迸发→艺术家→大师→巨匠→传奇艺术家→理型触碰→艺术之神→创世艺术家→理型之主 |
| 🧙 魔法奥秘 | 凡人→魔力觉醒→学徒→法师→大法师→魔导师→贤者→传奇法师→半神法师→魔法之神 |
| 🧬 异能觉醒 | 凡人→异感→能力觉醒→异能者→心灵掌控→念力大师→领域展开→异能之王→超能者→规则改写者 |
| 🛐️ 信仰·神性 | 无信者→求道者→修士→传道者→主教→教宗→圣者→半神→真神→神王 |

### 成就系统（104 个）

涵盖年龄里程碑、属性突破、职业成就、体系修炼等多个分类。解锁后永久保留，多周目继承。

### 称号系统（75 个）

涵盖人生各阶段、职业成就、体系境界等，满足条件自动获取。

### 天赋系统（62 个）

开局随机抽取 3 个天赋，影响属性成长和事件选择。部分天赋有多周目解锁条件。

### 结局系统（52 种）

按优先级分层判定：体系专属结局 → 职业专属结局 → 通用结局。

### 日记系统

随年龄自动切换文风（8 阶段），里程碑年龄自动触发。

### 新闻系统

共 98 条新闻（分年龄段 87 条、灾难 5 条、超自然 6 条），按年龄随机出现。

### 职业+体系交融系统

同时拥有职业路线和隐藏体系时，可触发交融事件（20 个）获得额外加成，并可达成 6 种交融结局。

## API 接口

| 端点                  | 方法 | 说明         |
| :-------------------- | :-------- | :----------- |
| /api/auth/register    | POST | 注册         |
| /api/auth/login       | POST | 登录         |
| /api/game/start       | POST | 开始新游戏   |
| /api/game/event       | POST | 获取当前事件 |
| /api/game/choose      | POST | 做出选择     |
| /api/game/advance     | POST | 推进时间     |
| /api/game/ending      | POST | 获取结局     |
| /api/game/save        | POST | 保存存档     |
| /api/game/load        | POST | 读取存档     |
| /api/game/talent-pool | GET  | 获取天赋池（max_select=3） |
| /api/game/talent-pool-ng | POST | 按周目过滤天赋池 |
| /api/game/saves       | GET  | 存档列表     |
| /api/game/delete-save | POST | 删除存档     |
| /api/leaderboard      | GET  | 排行榜       |
| /api/leaderboard/submit | POST | 提交评分   |
| /api/achievements     | GET  | 获取成就列表（含分类） |
| /api/game/summary     | POST | 获取人生总结 |
| /api/game/log         | POST | 写入人生历程 |

## 项目结构

```
毕业设计/
├── 人生模拟器.exe    # 一键启动可执行文件
├── start.bat              # 手动启动脚本
├── README.md
├── backend/               # Python Flask 后端
│   ├── app.py                    # API 入口
│   ├── _runner.py                # PyInstaller 启动器
│   ├── game_engine.py            # 引擎入口（统一导出）
│   ├── game_engine_class.py      # 游戏引擎主类
│   ├── game_engine_base.py       # 引擎基础功能
│   ├── career_data.py            # 职业系统
│   ├── diary_engine.py           # 日记系统
│   ├── fusion_data.py            # 职业+体系交融系统
│   ├── models.py                 # 数据库模型
│   ├── config.py                 # 配置
│   ├── events_data.json          # 约 1270 个事件数据
│   ├── requirements.txt          # Python 依赖
│   └── data/                     # 子模块
│       ├── achievements.py       # 成就定义（104 个）
│       ├── endings.py            # 结局判定（52 种）
│       ├── events.py             # 事件加载/过滤
│       ├── talents.py            # 天赋定义（62 个）
│       ├── titles.py             # 称号系统（75 个）
│       ├── systems.py            # 体系定义
│       ├── news.py               # 新闻系统
│       └── summary.py            # 人生总结
├── frontend/              # React 前端
│   ├── src/App.tsx               # 单页应用
│   ├── src/styles.ts             # 共享样式和常量
│   ├── src/api/                  # API 调用层
│   ├── dist/                     # 构建输出
│   ├── index.html
│   ├── package.json
│   └── vite.config.ts
├── tests/                 # pytest 单元测试（37 条）
│   ├── test_engine.py            # 引擎主流程与数值边界
│   └── test_api.py               # API 端到端与数据完整性
└── README.md
```

## 许可

毕业设计作品。
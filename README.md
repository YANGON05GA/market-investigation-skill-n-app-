# MAA · 市场分析 AI Agent

> 输入品牌名，AI 自动搜集真实网络数据，生成五维度中国市场分析报告（含 PDF 导出 + 竞品对比图表）

## 项目概览 (Overview)

MAA (Market Analysis Agent) 是一个基于 FastAPI 的 Web 应用，能够对任意品牌在中国市场的表现进行多维度分析。用户只需输入品牌名，系统将自动完成数据搜集、AI 结构化分析和 PDF 报告生成的全流程。

核心能力：
- **真实数据驱动** — 通过 DuckDuckGo 实时搜索获取网络数据，禁止硬编码模拟数据
- **五维度结构化分析** — 价格、卖点、渠道、人群、竞争，每个维度含评分、发现、证据和建议
- **可视化 PDF 报告** — 雷达图、评分条形图、竞品对比矩阵，可直接用于商业汇报
- **历史报告管理** — SQLite 持久化存储，支持查看、导出和删除

### 五维度分析模型

| 编号 | 维度 | 评分范围 | 分析内容 |
|------|------|----------|----------|
| D1 | 价格分析 | 1-10 | 定价策略、价格区间、性价比定位 |
| D2 | 核心卖点 | 1-10 | 产品差异化、品牌特色、消费者心智占位 |
| D3 | 销售渠道 | 1-10 | 线上/线下渠道布局、合作伙伴、渠道趋势 |
| D4 | 目标人群 | 1-10 | 消费者画像、年龄/收入/偏好特征 |
| D5 | 竞争态势 | 1-10 | 主要竞品(3个)、市场份额、优劣势对比 |

## 快速开始 (Quick Start)

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置 API 密钥

复制环境变量模板并填入你的 LLM API 密钥：

```bash
cp .env.example .env
# 编辑 .env，填入 API_KEY
```

> 注意：请不要将 `.env` 文件提交到 Git 仓库。项目根目录的 `.gitignore` 已包含相关规则。

### 启动服务

```bash
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

打开浏览器访问 `http://localhost:8000`，输入品牌名即可开始分析。

## 功能截图 (Features)

- **分析首页** — 输入品牌名 → 一键启动 → 三步加载动画 → 自动跳转报告详情
- **报告详情页** — 五维度评分卡片、竞品对比矩阵、各维度详细分析
- **历史报告列表** — 所有已完成报告的卡片式展示，支持查看详情 / 下载 PDF / 删除
- **PDF 导出** — 含雷达图、评分条形图、竞品对比表格的完整分析报告

## API 端点 (API Endpoints)

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/` | 分析首页 |
| GET | `/history` | 历史报告列表页 |
| GET | `/report/{id}` | 报告详情页 |
| POST | `/api/analyze` | 启动品牌分析 |
| GET | `/api/reports` | 获取历史报告列表 (JSON) |
| GET | `/api/reports/{id}` | 获取单份报告详情 (JSON) |
| DELETE | `/api/reports/{id}` | 删除报告 |
| GET | `/api/reports/{id}/pdf` | 下载 PDF 报告 |

## 项目结构 (Project Structure)

```
market-research-agent/
├── backend/
│   ├── main.py            # FastAPI 入口 + 全部路由 + .env 加载
│   ├── config.py          # 配置模块 (环境变量驱动，无硬编码密钥)
│   ├── search.py          # DuckDuckGo 实时数据搜集
│   ├── analyzer.py        # LLM AI 五维度结构化分析 (含评分+竞品)
│   ├── pdf_generator.py   # PDF 生成 (雷达图+条形图+竞品表格)
│   └── database.py        # SQLite 历史报告存储
│   └── __init__.py
├── app/
│   ├── templates/
│   │   ├── index.html     # 分析首页 (输入品牌+加载动画)
│   │   ├── history.html   # 历史报告列表页
│   │   └── detail.html    # 报告详情页 (评分+竞品+五维度)
│   ├── static/
│   │   ├── fonts/         # SimHei 中文字体
│   │   └── reports/       # 生成的 PDF 文件 (运行时生成)
├── .env.example           # 环境变量配置模板
├── .gitignore             # Git 忽略规则
├── requirements.txt       # Python 依赖
└── README.md              # 本文件
```

## 配置说明 (Configuration)

| 变量 | 默认值 | 必需 | 说明 |
|------|--------|------|------|
| `API_BASE_URL` | `https://api.openai.com/v1` | 否 | LLM API 地址 (OpenAI 兼容格式) |
| `API_MODEL` | `gpt-4o` | 否 | 模型名称 |
| `API_KEY` | — | **是** | API 密钥，必须通过环境变量设置 |
| `SEARCH_MAX_RESULTS` | `10` | 否 | 每维度搜索条数 |

## 技术选型 (Tech Stack)

| 层 | 技术 | 说明 |
|----|------|------|
| 后端 | Python + FastAPI | 异步 Web 框架 |
| 数据存储 | SQLite | 轻量级持久化，运行时自动创建 |
| AI 分析 | LLM API (OpenAI 兼容接口) | 结构化五维度分析 |
| 数据搜集 | DuckDuckGo (`ddgs`) | 免费，无需 API key |
| PDF 生成 | ReportLab + Matplotlib | 含图表嵌入的专业报告 |
| 前端 | 原生 HTML/CSS/JS | Editorial 风格设计 |

## 数据真实性声明

所有分析数据均通过 DuckDuckGo 实时搜索动态获取，禁止硬编码模拟数据。搜索词根据用户输入的品牌名自动构造，确保每次分析结果均为真实、时效性数据。
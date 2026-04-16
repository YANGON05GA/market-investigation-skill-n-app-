"""市场分析 AI Agent - 配置模块

所有敏感配置项通过环境变量注入，不硬编码密钥。
参见 .env.example 获取配置说明。
"""
import os

# LLM API 配置 (OpenAI 兼容格式)
API_BASE_URL = os.getenv("API_BASE_URL", "https://api.openai.com/v1")
API_MODEL = os.getenv("API_MODEL", "gpt-4o")
API_KEY = os.getenv("API_KEY")  # 必须通过环境变量设置，无默认值

# 搜索配置
SEARCH_MAX_RESULTS = int(os.getenv("SEARCH_MAX_RESULTS", "10"))

# 报告维度定义
DIMENSIONS = {
    "D1": "价格分析",
    "D2": "核心卖点",
    "D3": "销售渠道",
    "D4": "目标人群",
    "D5": "竞争态势",
}
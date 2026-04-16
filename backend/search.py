"""市场分析 AI Agent - 数据搜集模块

使用 DuckDuckGo 搜索动态抓取真实网络数据，禁止硬编码。
"""
from ddgs import DDGS
from backend.config import SEARCH_MAX_RESULTS, DIMENSIONS


async def fetch_market_data(brand: str) -> dict[str, list[str]]:
    """针对输入品牌，从五个维度分别搜索真实网络数据。

    Returns:
        dict: 每个维度对应的搜索结果文本列表
    """
    results = {}
    ddgs = DDGS()

    # 为每个维度构造精准搜索词
    search_queries = {
        "D1": f"{brand} 中国市场价格 定价策略",
        "D2": f"{brand} 中国市场核心卖点 产品特色",
        "D3": f"{brand} 中国销售渠道 门店 电商",
        "D4": f"{brand} 中国目标人群 消费者画像",
        "D5": f"{brand} 中国市场竞争 竞品对比",
    }

    for dim_code, query in search_queries.items():
        dim_name = DIMENSIONS[dim_code]
        try:
            search_results = ddgs.text(query, region="cn-zh", max_results=SEARCH_MAX_RESULTS)
            texts = []
            for r in search_results:
                texts.append(f"【{r.get('title', '')}】{r.get('body', '')} 来源: {r.get('href', '')}")
            results[dim_code] = {
                "dimension": dim_name,
                "query": query,
                "data": texts,
            }
        except Exception as e:
            results[dim_code] = {
                "dimension": dim_name,
                "query": query,
                "data": [],
                "error": str(e),
            }

    return results
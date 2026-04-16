"""市场分析 AI Agent - AI 分析层

调用 LLM API (OpenAI 兼容接口) 对搜集数据进行结构化分析，
输出有洞察的内容而非仅转述原始数据。
增加评分/竞品矩阵等图表数据，供 PDF 可视化使用。
"""
import json
from openai import OpenAI
from backend.config import API_BASE_URL, API_MODEL, API_KEY, DIMENSIONS

client = OpenAI(base_url=API_BASE_URL, api_key=API_KEY)


async def analyze_market_data(brand: str, raw_data: dict) -> dict:
    """将搜集到的数据传入 AI 进行结构化分析。

    Returns:
        dict: 五维度分析结果，每个维度包含洞察、数据支撑、建议和评分
    """
    # 构建分析 prompt
    data_summary = ""
    for dim_code, dim_data in raw_data.items():
        dim_name = DIMENSIONS[dim_code]
        data_summary += f"\n### {dim_name}（{dim_code}）\n搜索词: {dim_data.get('query', '')}\n"
        texts = dim_data.get("data", [])
        for t in texts[:5]:
            data_summary += f"- {t}\n"
        if dim_data.get("error"):
            data_summary += f"- [搜索异常: {dim_data['error']}]\n"

    system_prompt = """你是一位资深市场分析师，擅长为外资企业提供中国市场的品牌营销洞察。
你的分析必须：
1. 基于提供的真实搜索数据，提炼出有价值的洞察，而非简单转述
2. 每个维度必须包含：核心发现(2-3条)、数据支撑(引用来源)、行动建议(1-2条)
3. 每个维度给出1-10分评分(score)和评分理由(score_reason)
4. 语言专业、简洁，适合放入商业报告
5. 如数据不足，需明确标注并给出定性判断
6. 竞争态势维度(D5)必须列出3个主要竞品及其简要对比"""

    # JSON 示例（不在 f-string 内以避免花括号冲突）
    json_example = (
        '{"D1": {"dimension": "价格分析", '
        '"findings": ["核心发现1", "核心发现2"], '
        '"evidence": ["数据支撑1(来源)", "数据支撑2(来源)"], '
        '"recommendations": ["行动建议1", "行动建议2"], '
        '"score": 7, "score_reason": "评分理由简述"}, '
        '"D2": {"dimension": "核心卖点", '
        '"findings": [...], "evidence": [...], "recommendations": [...], '
        '"score": 8, "score_reason": "..."}, '
        '"D3": {"dimension": "销售渠道", '
        '"findings": [...], "evidence": [...], "recommendations": [...], '
        '"score": 6, "score_reason": "..."}, '
        '"D4": {"dimension": "目标人群", '
        '"findings": [...], "evidence": [...], "recommendations": [...], '
        '"score": 7, "score_reason": "..."}, '
        '"D5": {"dimension": "竞争态势", '
        '"findings": [...], "evidence": [...], "recommendations": [...], '
        '"score": 5, "score_reason": "...", '
        '"competitors": [{"name": "竞品A", "market_share": "30%", '
        '"advantage": "优势描述", "weakness": "劣势描述"}, '
        '{"name": "竞品B", ...}, {"name": "竞品C", ...}]}}'
    )

    user_prompt = (
        f"请对品牌「{brand}」在中国市场进行以下五个维度的深度分析：\n\n"
        "D1 价格分析 - 定价策略、价格区间、性价比定位\n"
        "D2 核心卖点 - 产品差异化优势、品牌特色、消费者心智占位\n"
        "D3 销售渠道 - 线上/线下渠道布局、重点合作伙伴、渠道趋势\n"
        "D4 目标人群 - 消费者画像、年龄/收入/偏好特征、人群扩展潜力\n"
        "D5 竞争态势 - 主要竞品、市场份额格局、差异化竞争策略（必须列出3个竞品对比）\n\n"
        f"以下是搜集到的真实网络数据：\n{data_summary}\n\n"
        f"请以 JSON 格式输出分析结果，结构如下：\n{json_example}\n\n"
        "只输出 JSON，不要其他内容。"
    )

    response = client.chat.completions.create(
        model=API_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.3,
    )

    content = response.choices[0].message.content

    # 去除可能的 markdown 代码块包裹
    content = content.strip()
    if content.startswith("```"):
        first_line_end = content.find("\n")
        content = content[first_line_end + 1:]
        if content.endswith("```"):
            content = content[:-3]
        content = content.strip()

    analysis = json.loads(content)
    return analysis
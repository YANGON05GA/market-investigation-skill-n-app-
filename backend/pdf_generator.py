"""市场分析 AI Agent - PDF 报告生成模块

将五维度分析结果生成专业 PDF 报告，包含：
- 雷达图（五维度评分概览）
- 竞品对比表格
- 每维度详细分析 + 评分条
"""
import os
import io
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from backend.config import DIMENSIONS

# 路径配置
FONT_DIR = os.path.join(os.path.dirname(__file__), "..", "app", "static", "fonts")
REPORTS_DIR = os.path.join(os.path.dirname(__file__), "..", "app", "static", "reports")


def _register_chinese_font():
    """注册中文字体以支持 PDF 中文输出"""
    font_paths = {"SimHei": os.path.join(FONT_DIR, "SimHei.ttf")}
    for name, path in font_paths.items():
        if os.path.exists(path):
            pdfmetrics.registerFont(TTFont(name, path))
            return name
    return "Helvetica"


def _setup_mpl_font():
    """配置 matplotlib 中文字体"""
    font_path = os.path.join(FONT_DIR, "SimHei.ttf")
    if os.path.exists(font_path):
        fm.fontManager.addfont(font_path)
        plt.rcParams["font.family"] = "SimHei"
    plt.rcParams["axes.unicode_minus"] = False


def _generate_radar_chart(analysis: dict, brand: str) -> bytes:
    """生成五维度评分雷达图"""
    _setup_mpl_font()

    labels = [DIMENSIONS[d] for d in ["D1", "D2", "D3", "D4", "D5"]]
    scores = []
    for d in ["D1", "D2", "D3", "D4", "D5"]:
        dim_data = analysis.get(d, {})
        scores.append(dim_data.get("score", 5))

    # 雷达图
    num_vars = len(labels)
    angles = [n / float(num_vars) * 2 * 3.14159 for n in range(num_vars)]
    angles += angles[:1]
    scores_plot = scores + scores[:1]

    fig, ax = plt.subplots(figsize=(5, 5), subplot_kw=dict(polar=True))
    ax.fill(angles, scores_plot, color="#e94560", alpha=0.25)
    ax.plot(angles, scores_plot, color="#e94560", linewidth=2)

    # 添加满分参考线
    ax.plot(angles, [10] * (num_vars + 1), color="#cccccc", linewidth=0.5, linestyle="--")

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=12)
    ax.set_ylim(0, 10)
    ax.set_yticks([2, 4, 6, 8, 10])
    ax.set_title(f"{brand} 市场竞争力雷达图", fontsize=14, pad=20)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def _generate_score_bar_chart(analysis: dict, brand: str) -> bytes:
    """生成五维度评分条形图"""
    _setup_mpl_font()

    labels = [DIMENSIONS[d] for d in ["D1", "D2", "D3", "D4", "D5"]]
    scores = []
    for d in ["D1", "D2", "D3", "D4", "D5"]:
        dim_data = analysis.get(d, {})
        scores.append(dim_data.get("score", 5))

    colors = ["#e94560", "#0f3460", "#533483", "#16213e", "#1a1a2e"]

    fig, ax = plt.subplots(figsize=(7, 3.5))
    bars = ax.barh(labels, scores, color=colors, height=0.6)

    # 添加评分数字
    for bar, s in zip(bars, scores):
        ax.text(bar.get_width() + 0.3, bar.get_y() + bar.get_height() / 2,
                f"{s}/10", va="center", fontsize=12, fontweight="bold")

    ax.set_xlim(0, 11)
    ax.set_title(f"{brand} 五维度评分概览", fontsize=14)
    ax.invert_yaxis()
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def _generate_competitor_table_chart(analysis: dict, brand: str) -> bytes:
    """生成竞品对比可视化"""
    _setup_mpl_font()

    d5_data = analysis.get("D5", {})
    competitors = d5_data.get("competitors", [])

    if not competitors:
        # 没有竞品数据时返回空图
        fig, ax = plt.subplots(figsize=(7, 2))
        ax.text(0.5, 0.5, "暂无竞品对比数据", ha="center", va="center", fontsize=14)
        ax.axis("off")
        buf = io.BytesIO()
        fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
        plt.close(fig)
        buf.seek(0)
        return buf.getvalue()

    # 竞品名称列表
    comp_names = [c.get("name", "未知") for c in competitors]

    fig, ax = plt.subplots(figsize=(7, len(competitors) * 1.2 + 1))
    ax.axis("off")

    # 表格数据
    table_data = [["竞品", "市场份额", "核心优势", "主要劣势"]]
    for c in competitors:
        table_data.append([
            c.get("name", ""),
            c.get("market_share", ""),
            c.get("advantage", "")[:20],
            c.get("weakness", "")[:20],
        ])
    # 加上目标品牌行
    table_data.append([brand, "—", "（详见报告）", "（详见报告）"])

    table = ax.table(
        cellText=table_data,
        cellLoc="center",
        loc="center",
        colWidths=[0.15, 0.15, 0.35, 0.35],
    )
    table.auto_set_font_size(False)
    table.set_fontsize(10)

    # 样式：标题行深色
    for j in range(4):
        table[0, j].set_facecolor("#1a1a2e")
        table[0, j].set_text_props(color="white")
    # 目标品牌行高亮
    for j in range(4):
        table[len(competitors) + 1, j].set_facecolor("#fce4ec")

    ax.set_title(f"{brand} vs 主要竞品对比", fontsize=14, pad=10)

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight")
    plt.close(fig)
    buf.seek(0)
    return buf.getvalue()


def generate_pdf_report(brand: str, analysis: dict) -> str:
    """生成 PDF 报告并返回文件名。"""
    os.makedirs(REPORTS_DIR, exist_ok=True)

    font_name = _register_chinese_font()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{brand}_市场分析报告_{timestamp}.pdf"
    filepath = os.path.join(REPORTS_DIR, filename)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "ChineseTitle", parent=styles["Title"],
        fontName=font_name, fontSize=22, leading=28,
        textColor=HexColor("#1a1a2e"),
    )
    heading_style = ParagraphStyle(
        "ChineseHeading", parent=styles["Heading2"],
        fontName=font_name, fontSize=16, leading=22,
        textColor=HexColor("#16213e"),
    )
    body_style = ParagraphStyle(
        "ChineseBody", parent=styles["Normal"],
        fontName=font_name, fontSize=11, leading=16,
        textColor=HexColor("#333333"),
    )
    bold_style = ParagraphStyle(
        "ChineseBold", parent=body_style,
        fontSize=12, leading=17, textColor=HexColor("#0f3460"),
    )
    score_style = ParagraphStyle(
        "ScoreStyle", parent=body_style,
        fontSize=14, leading=18, textColor=HexColor("#e94560"),
        alignment=1,
    )

    story = []

    # === 封面 ===
    story.append(Paragraph(f"{brand}", title_style))
    story.append(Paragraph("中国市场分析报告", ParagraphStyle(
        "SubTitle", parent=title_style, fontSize=16, textColor=HexColor("#e94560"),
    )))
    story.append(Spacer(1, 6 * mm))
    story.append(Paragraph(f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}", body_style))
    story.append(Paragraph("数据来源: DuckDuckGo 实时搜索 + LLM AI 结构化分析", body_style))
    story.append(HRFlowable(width="100%", thickness=2, color=HexColor("#e94560")))
    story.append(Spacer(1, 8 * mm))

    # === 总评分概览 ===
    story.append(Paragraph("一、五维度评分概览", heading_style))
    story.append(Spacer(1, 4 * mm))

    # 雷达图
    radar_img_data = _generate_radar_chart(analysis, brand)
    radar_img = Image(io.BytesIO(radar_img_data), width=140 * mm, height=140 * mm)
    story.append(radar_img)
    story.append(Spacer(1, 6 * mm))

    # 评分条形图
    bar_img_data = _generate_score_bar_chart(analysis, brand)
    bar_img = Image(io.BytesIO(bar_img_data), width=170 * mm, height=85 * mm)
    story.append(bar_img)
    story.append(Spacer(1, 4 * mm))

    # 评分汇总表
    score_table_data = [["维度", "评分", "评分理由"]]
    for d in ["D1", "D2", "D3", "D4", "D5"]:
        dim_data = analysis.get(d, {})
        score_table_data.append([
            f"{d} {DIMENSIONS[d]}",
            f"{dim_data.get('score', '-')}/10",
            dim_data.get("score_reason", "—"),
        ])
    score_table = Table(score_table_data, colWidths=[50 * mm, 30 * mm, 100 * mm])
    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), HexColor("#1a1a2e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), HexColor("#ffffff")),
        ("FONTNAME", (0, 0), (-1, -1), font_name),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#cccccc")),
        ("ALIGN", (1, 1), (1, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [HexColor("#ffffff"), HexColor("#f5f5f7")]),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 8 * mm))
    story.append(HRFlowable(width="100%", thickness=1, color=HexColor("#cccccc")))
    story.append(Spacer(1, 6 * mm))

    # === 竞品对比 ===
    d5_data = analysis.get("D5", {})
    if d5_data.get("competitors"):
        story.append(Paragraph("二、竞品对比矩阵", heading_style))
        story.append(Spacer(1, 4 * mm))

        comp_img_data = _generate_competitor_table_chart(analysis, brand)
        comp_img = Image(io.BytesIO(comp_img_data), width=170 * mm, height=80 * mm)
        story.append(comp_img)
        story.append(Spacer(1, 8 * mm))
        story.append(HRFlowable(width="100%", thickness=1, color=HexColor("#cccccc")))
        story.append(Spacer(1, 6 * mm))

    # === 五维度详细分析 ===
    story.append(Paragraph("三、各维度详细分析", heading_style))
    story.append(Spacer(1, 4 * mm))

    dim_colors = {
        "D1": HexColor("#e94560"),
        "D2": HexColor("#0f3460"),
        "D3": HexColor("#533483"),
        "D4": HexColor("#16213e"),
        "D5": HexColor("#1a1a2e"),
    }

    for dim_code in ["D1", "D2", "D3", "D4", "D5"]:
        dim_name = DIMENSIONS[dim_code]
        dim_data = analysis.get(dim_code, {})
        color = dim_colors[dim_code]
        score = dim_data.get("score", "-")

        # 维度标题（带评分）
        dim_heading = ParagraphStyle(
            f"Dim{dim_code}", parent=heading_style, textColor=color,
        )
        story.append(Paragraph(f"{dim_code} · {dim_name}  [{score}/10]", dim_heading))
        story.append(Spacer(1, 3 * mm))

        # 核心发现
        findings = dim_data.get("findings", [])
        if findings:
            story.append(Paragraph("核心发现", bold_style))
            for f in findings:
                story.append(Paragraph(f"• {f}", body_style))
            story.append(Spacer(1, 2 * mm))

        # 数据支撑
        evidence = dim_data.get("evidence", [])
        if evidence:
            story.append(Paragraph("数据支撑", bold_style))
            for e in evidence:
                story.append(Paragraph(f"• {e}", body_style))
            story.append(Spacer(1, 2 * mm))

        # 行动建议
        recommendations = dim_data.get("recommendations", [])
        if recommendations:
            story.append(Paragraph("行动建议", bold_style))
            for r in recommendations:
                story.append(Paragraph(f"• {r}", body_style))
            story.append(Spacer(1, 2 * mm))

        story.append(Spacer(1, 4 * mm))
        story.append(HRFlowable(width="80%", thickness=0.5, color=HexColor("#dddddd")))
        story.append(Spacer(1, 3 * mm))

    doc.build(story)
    return filename
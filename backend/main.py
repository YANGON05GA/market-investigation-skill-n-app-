"""市场分析 AI Agent - FastAPI 主入口"""
import os
from pathlib import Path

# 加载 .env 文件（如果存在）
env_path = Path(__file__).parent.parent / ".env"
if env_path.exists():
    for line in env_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            os.setdefault(key.strip(), value.strip())

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from starlette.responses import HTMLResponse

from backend.search import fetch_market_data
from backend.analyzer import analyze_market_data
from backend.pdf_generator import generate_pdf_report
from backend.database import init_db, save_report, list_reports, get_report, delete_report

app = FastAPI(title="市场分析 AI Agent")


@app.on_event("startup")
async def startup():
    init_db()


# 挂载静态文件
app.mount("/static", StaticFiles(directory="app/static"), name="static")


class AnalyzeRequest(BaseModel):
    brand: str


# ===== 页面路由 =====

@app.get("/", response_class=HTMLResponse)
async def index():
    with open("app/templates/index.html", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.get("/history", response_class=HTMLResponse)
async def history_page():
    with open("app/templates/history.html", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


@app.get("/report/{report_id}", response_class=HTMLResponse)
async def report_page(report_id: int):
    with open("app/templates/detail.html", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())


# ===== API 路由 =====

@app.post("/api/analyze")
async def analyze_brand(req: AnalyzeRequest):
    """分析品牌的市场数据并生成报告"""
    brand = req.brand

    # Step 1: 数据搜集
    raw_data = await fetch_market_data(brand)

    # Step 2: AI 分析
    analysis = await analyze_market_data(brand, raw_data)

    # Step 3: PDF 生成
    pdf_filename = generate_pdf_report(brand, analysis)

    # Step 4: 存入数据库
    report_id = save_report(brand, analysis, pdf_filename)

    return {
        "report_id": report_id,
        "brand": brand,
        "analysis": analysis,
        "pdf_url": f"/static/reports/{pdf_filename}",
    }


@app.get("/api/reports")
async def api_list_reports():
    """获取历史报告列表"""
    return list_reports()


@app.get("/api/reports/{report_id}")
async def api_get_report(report_id: int):
    """获取单份报告详情"""
    report = get_report(report_id)
    if report is None:
        return JSONResponse(status_code=404, content={"error": "报告不存在"})
    return report


@app.delete("/api/reports/{report_id}")
async def api_delete_report(report_id: int):
    """删除报告"""
    success = delete_report(report_id)
    if not success:
        return JSONResponse(status_code=404, content={"error": "报告不存在"})
    return {"message": "已删除"}


@app.get("/api/reports/{report_id}/pdf")
async def api_download_pdf(report_id: int):
    """下载报告 PDF"""
    report = get_report(report_id)
    if report is None:
        return JSONResponse(status_code=404, content={"error": "报告不存在"})
    pdf_path = f"app/static/reports/{report['pdf_filename']}"
    return FileResponse(pdf_path, media_type="application/pdf", filename=report["pdf_filename"])
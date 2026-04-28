from __future__ import annotations

from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


OUTPUT_FILE = "客户版产品方案-提案美化版.pptx"
BASE_DIR = Path(__file__).resolve().parent
ASSET_DIR = BASE_DIR / "ppt_assets"

PRIMARY = RGBColor(0x00, 0x34, 0x6F)
PRIMARY_2 = RGBColor(0x00, 0x4A, 0x99)
PRIMARY_3 = RGBColor(0x0A, 0x66, 0xC2)
ACCENT = RGBColor(0xE8, 0xF0, 0xFF)
ACCENT_2 = RGBColor(0xD7, 0xE6, 0xFF)
TEXT = RGBColor(0x19, 0x1C, 0x1D)
SUBTEXT = RGBColor(0x5F, 0x63, 0x70)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xF8, 0xF9, 0xFA)
SUCCESS = RGBColor(0x26, 0x7D, 0x55)
WARNING = RGBColor(0xB8, 0x56, 0x00)
BORDER = RGBColor(0xD8, 0xE0, 0xEC)


def set_run_style(run, size: int, *, bold: bool = False, color: RGBColor = TEXT) -> None:
    run.font.name = "Microsoft YaHei"
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color


def add_textbox(
    slide,
    left,
    top,
    width,
    height,
    text,
    *,
    size=20,
    bold=False,
    color=TEXT,
    align=PP_ALIGN.LEFT,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.vertical_anchor = MSO_ANCHOR.TOP
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    set_run_style(run, size, bold=bold, color=color)
    return box


def add_bullets(slide, left, top, width, height, items, *, size=17, color=TEXT):
    box = slide.shapes.add_textbox(left, top, width, height)
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.level = 0
        paragraph.space_after = Pt(8)
        paragraph.bullet = True
        run = paragraph.add_run()
        run.text = item
        set_run_style(run, size, color=color)
    return box


def add_card(slide, left, top, width, height, title, bullets, *, fill=WHITE, accent_color=PRIMARY):
    shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = BORDER
    shape.line.width = Pt(1)
    stripe = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.RECTANGLE, left, top, Inches(0.08), height)
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent_color
    stripe.line.fill.background()
    add_textbox(slide, left + Inches(0.24), top + Inches(0.2), width - Inches(0.45), Inches(0.4), title, size=19, bold=True, color=PRIMARY)
    add_bullets(slide, left + Inches(0.2), top + Inches(0.72), width - Inches(0.34), height - Inches(0.9), bullets)
    return shape


def add_title(slide, title: str, subtitle: str | None = None, *, dark=False):
    color = WHITE if dark else PRIMARY
    sub_color = RGBColor(0xD7, 0xE2, 0xFF) if dark else SUBTEXT
    add_textbox(slide, Inches(0.8), Inches(0.5), Inches(9.4), Inches(0.6), title, size=28, bold=True, color=color)
    if subtitle:
        add_textbox(slide, Inches(0.8), Inches(1.1), Inches(10.8), Inches(0.45), subtitle, size=12, color=sub_color)


def add_footer(slide, text="台湾旅行公司 AI 产品方案"):
    add_textbox(slide, Inches(0.8), Inches(7.0), Inches(4), Inches(0.25), text, size=9, color=SUBTEXT)


def add_image_fit(slide, image_path: Path, left, top, max_width, max_height):
    with Image.open(image_path) as img:
        width, height = img.size
    ratio = min(max_width / width, max_height / height)
    draw_w = width * ratio
    draw_h = height * ratio
    x = left + (max_width - draw_w) / 2
    y = top + (max_height - draw_h) / 2
    slide.shapes.add_picture(str(image_path), x, y, width=draw_w, height=draw_h)
    border = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, max_width, max_height)
    border.fill.background()
    border.line.color.rgb = BORDER
    border.line.width = Pt(1.2)


def build_presentation() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    prs.author = "Codex"
    prs.title = "台湾旅行公司 AI 产品方案"

    dashboard_img = ASSET_DIR / "dashboard.png"
    import_img = ASSET_DIR / "import-export.png"
    settings_img = ASSET_DIR / "settings.png"

    # 1 Cover
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PRIMARY
    panel = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, Inches(8.7), Inches(0.8), Inches(3.8), Inches(5.2))
    panel.fill.solid()
    panel.fill.fore_color.rgb = RGBColor(0x0B, 0x57, 0xD0)
    panel.line.fill.background()
    add_textbox(slide, Inches(0.9), Inches(1.0), Inches(6.9), Inches(0.85), "台湾旅行公司 AI 产品方案", size=30, bold=True, color=WHITE)
    add_textbox(slide, Inches(0.95), Inches(2.0), Inches(6.0), Inches(0.45), "订单自动化中台 + AI 智能客服", size=18, color=ACCENT_2)
    add_textbox(slide, Inches(0.95), Inches(3.0), Inches(6.4), Inches(1.3), "面向台湾旅行公司的订单运营自动化提案\n从多平台订单整理，到 AI 客服行程确认", size=20, bold=True, color=WHITE)
    add_textbox(slide, Inches(0.95), Inches(5.6), Inches(3.8), Inches(0.3), "提案版本 | 2026-04-17", size=11, color=ACCENT_2)
    if dashboard_img.exists():
        add_image_fit(slide, dashboard_img, Inches(8.95), Inches(1.15), Inches(3.3), Inches(4.5))

    # 2 Pain points
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = LIGHT
    add_title(slide, "一、客户当前痛点", "当前流程以人工导出、人工整理、人工沟通为主，效率与准确率都受限。")
    add_card(slide, Inches(0.8), Inches(1.8), Inches(3.9), Inches(2.0), "痛点 01", ["每天重复导出和整理订单 3 到 4 次", "大量时间消耗在机械操作上"], fill=WHITE, accent_color=PRIMARY_2)
    add_card(slide, Inches(4.9), Inches(1.8), Inches(3.9), Inches(2.0), "痛点 02", ["人工整理容易遗漏、重复、更新不同步", "订单变更无法第一时间发现"], fill=WHITE, accent_color=PRIMARY_3)
    add_card(slide, Inches(9.0), Inches(1.8), Inches(3.5), Inches(2.0), "痛点 03", ["客服逐笔核对订单并确认行程", "沟通成本高，难以标准化"], fill=WHITE, accent_color=WARNING)
    add_textbox(slide, Inches(0.9), Inches(4.3), Inches(6.0), Inches(0.35), "核心判断：客户需要一套统一订单中台和自动化服务闭环。", size=18, bold=True, color=PRIMARY)
    if import_img.exists():
        add_image_fit(slide, import_img, Inches(7.0), Inches(4.0), Inches(5.5), Inches(2.6))
    add_footer(slide)

    # 3 Goals
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "二、建设目标", "先统一订单数据，再把客户沟通自动化。")
    add_card(slide, Inches(0.8), Inches(2.0), Inches(5.8), Inches(4.6), "目标 01：AI 订单中台", [
        "自动采集 KKday / Klook / 携程 等平台订单",
        "自动整理、自动新增、自动更新",
        "支持按条件查询与导出",
    ], fill=ACCENT, accent_color=PRIMARY)
    add_card(slide, Inches(6.9), Inches(2.0), Inches(5.6), Inches(4.6), "目标 02：AI 智能客服", [
        "根据订单号或手机号识别游客订单",
        "自动确认日期、人数、集合信息等",
        "自动回写确认结果，复杂问题转人工",
    ], fill=WHITE, accent_color=PRIMARY_3)
    add_footer(slide)

    # 4 Two-phase product
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "三、产品方案总览", "建议采用两期建设，先解决效率问题，再解决服务问题。")
    add_card(slide, Inches(0.8), Inches(1.9), Inches(6.0), Inches(4.9), "第一期：AI 订单中台", [
        "自动接收平台导出的 Excel / CSV 文件",
        "自动识别不同平台字段并统一整理",
        "自动判断新增订单和变更订单",
        "自动写入统一订单库并保留修改记录",
        "支持平台、日期、产品、出行日、状态等筛选导出",
        "自动识别异常订单并单独提示",
    ], fill=ACCENT, accent_color=PRIMARY_2)
    add_card(slide, Inches(7.0), Inches(1.9), Inches(5.5), Inches(4.9), "第二期：AI 智能客服", [
        "根据订单号或手机号识别游客订单",
        "自动与游客对话确认行程、人数、日期等",
        "自动记录确认结果并回写订单状态",
        "复杂问题自动转交人工客服",
    ], fill=WHITE, accent_color=PRIMARY)
    add_footer(slide)

    # 5 Workflow + product visuals
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "四、业务闭环流程", "从平台订单到客户确认，形成统一的运营闭环。")
    flow_titles = ["旅游平台订单", "自动导入文件", "AI 整理标准化", "统一订单中心", "AI 客服确认", "结果回写 / 转人工"]
    flow_left = Inches(0.8)
    flow_top = Inches(2.0)
    box_w = Inches(1.8)
    gap = Inches(0.12)
    for idx, title in enumerate(flow_titles):
        x = flow_left + idx * (box_w + gap)
        shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, x, flow_top, box_w, Inches(1.0))
        shape.fill.solid()
        shape.fill.fore_color.rgb = ACCENT if idx % 2 == 0 else WHITE
        shape.line.color.rgb = PRIMARY_2
        add_textbox(slide, x + Inches(0.08), flow_top + Inches(0.2), box_w - Inches(0.16), Inches(0.6), title, size=12, bold=True, color=PRIMARY, align=PP_ALIGN.CENTER)
        if idx < len(flow_titles) - 1:
            line = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, x + box_w, flow_top + Inches(0.5), x + box_w + gap, flow_top + Inches(0.5))
            line.line.color.rgb = PRIMARY_2
            line.line.width = Pt(2)
    add_textbox(slide, Inches(0.9), Inches(3.3), Inches(4.8), Inches(2.3), "业务效果：\n1. 订单自动进入统一中心\n2. 异常不会混入正常订单\n3. 客服与 AI 都基于同一份数据工作", size=17, color=TEXT)
    if import_img.exists():
        add_image_fit(slide, import_img, Inches(6.0), Inches(2.2), Inches(6.1), Inches(4.5))
    add_footer(slide)

    # 6 UI showcase
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "五、产品界面展示", "界面风格参考 Stitch 设计方向，并结合当前项目页面原型。")
    add_textbox(slide, Inches(0.9), Inches(1.45), Inches(3.2), Inches(0.3), "订单总览", size=16, bold=True, color=PRIMARY)
    add_textbox(slide, Inches(4.55), Inches(1.45), Inches(3.2), Inches(0.3), "导入导出中心", size=16, bold=True, color=PRIMARY)
    add_textbox(slide, Inches(8.25), Inches(1.45), Inches(3.2), Inches(0.3), "设置与配置", size=16, bold=True, color=PRIMARY)
    if dashboard_img.exists():
        add_image_fit(slide, dashboard_img, Inches(0.8), Inches(1.8), Inches(3.6), Inches(4.65))
    if import_img.exists():
        add_image_fit(slide, import_img, Inches(4.45), Inches(1.8), Inches(3.6), Inches(4.65))
    if settings_img.exists():
        add_image_fit(slide, settings_img, Inches(8.1), Inches(1.8), Inches(4.4), Inches(4.65))
    add_footer(slide, "界面素材参考：当前 Stitch 页面原型与 Stitch.withgoogle.com 项目风格")

    # 7 Value
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "六、客户可获得的价值", "项目上线后，最直接的收益体现在效率、准确率和服务体验上。")
    stats = [
        ("效率提升", "减少人工导入与整理时间"),
        ("错误下降", "降低表格维护错误率"),
        ("更新及时", "提高订单变化的响应速度"),
        ("服务统一", "提升客服效率与服务一致性"),
        ("成本下降", "降低重复性客服工作量"),
        ("管理可视", "实时掌握订单与确认进度"),
    ]
    for idx, (title, desc) in enumerate(stats):
        col = idx % 3
        row = idx // 3
        x = Inches(0.9) + col * Inches(4.1)
        y = Inches(2.1) + row * Inches(2.0)
        shape = slide.shapes.add_shape(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, x, y, Inches(3.8), Inches(1.6))
        shape.fill.solid()
        shape.fill.fore_color.rgb = WHITE
        shape.line.color.rgb = BORDER
        add_textbox(slide, x + Inches(0.22), y + Inches(0.23), Inches(3.2), Inches(0.35), title, size=18, bold=True, color=SUCCESS)
        add_textbox(slide, x + Inches(0.22), y + Inches(0.72), Inches(3.3), Inches(0.55), desc, size=12, color=SUBTEXT)
    add_footer(slide)

    # 8 Roadmap
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_title(slide, "七、实施建议", "建议按阶段交付，让客户尽快看到结果，同时控制项目风险。")
    phases = [
        ("阶段 A", ["先上线订单自动化中台", "快速替代人工表格流程", "建立统一订单数据底座"]),
        ("阶段 B", ["上线 AI 客服辅助能力", "先处理标准化行程确认工作", "保留人工接管入口"]),
        ("阶段 C", ["按阶段验收和签收", "降低实施风险", "更容易体现投资回报"]),
    ]
    for idx, (phase, bullets) in enumerate(phases):
        x = Inches(0.9) + idx * Inches(4.15)
        add_card(slide, x, Inches(2.1), Inches(3.9), Inches(4.4), phase, bullets, fill=ACCENT if idx != 1 else WHITE, accent_color=PRIMARY_2 if idx == 0 else PRIMARY if idx == 1 else WARNING)
    add_footer(slide)

    # 9 Closing dark
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PRIMARY
    add_title(slide, "这不是一个单点导入工具", "而是一套面向台湾旅行公司的订单运营自动化平台。", dark=True)
    add_textbox(
        slide,
        Inches(1.0),
        Inches(2.4),
        Inches(11.2),
        Inches(1.8),
        "第一步解决多平台订单整理，\n第二步解决 AI 客服行程确认，\n最终形成订单数据与客户服务的一体化闭环。",
        size=22,
        bold=True,
        color=WHITE,
        align=PP_ALIGN.CENTER,
    )
    if dashboard_img.exists():
        add_image_fit(slide, dashboard_img, Inches(3.6), Inches(4.6), Inches(6.2), Inches(1.8))
    add_textbox(slide, Inches(4.6), Inches(6.8), Inches(4.2), Inches(0.3), "Codex 生成 · 2026-04-17", size=10, color=ACCENT_2, align=PP_ALIGN.CENTER)

    return prs


def main() -> None:
    prs = build_presentation()
    output_path = BASE_DIR / OUTPUT_FILE
    prs.save(output_path)
    print(output_path)


if __name__ == "__main__":
    main()

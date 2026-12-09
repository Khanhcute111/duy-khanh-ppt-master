from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

async def create_demo_deck(topic: str, outline: str, output: Path) -> Path:
    # Demo fallback: creates an editable native PPTX. Replace with the official
    # PPT Master agent workflow to unlock the upstream's complete feature set.
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    lines = [x.strip("- •\t ") for x in outline.splitlines() if x.strip()]
    if not lines:
        lines = [topic, "Bối cảnh và mục tiêu", "Phân tích chính", "Kết luận và đề xuất"]
    for idx, item in enumerate(lines[:20]):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = RGBColor(15, 20, 42)
        title = slide.shapes.add_textbox(Inches(.8), Inches(.7), Inches(11.7), Inches(1.0))
        p = title.text_frame.paragraphs[0]
        p.text = topic if idx == 0 else item
        p.font.size = Pt(30)
        p.font.bold = True
        p.font.color.rgb = RGBColor(183, 156, 255)
        body = slide.shapes.add_textbox(Inches(.9), Inches(2.1), Inches(11.4), Inches(4.3))
        para = body.text_frame.paragraphs[0]
        para.text = item if idx == 0 else "Nội dung chi tiết sẽ được phát triển theo chủ đề và dữ liệu nguồn."
        para.font.size = Pt(22)
        para.font.color.rgb = RGBColor(238, 240, 255)
    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)
    return output

async def create_with_upstream(topic: str, output_dir: Path) -> Path:
    # Integration point for the upstream PPT Master skill + agent host.
    # Do not replace this with arbitrary shell execution from client input.
    raise NotImplementedError("Chưa nối AI agent host/workflow chính thức của PPT Master.")

from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

THEMES = {
    "modern": (RGBColor(13, 18, 38), RGBColor(142, 116, 255), RGBColor(240, 242, 255)),
    "light": (RGBColor(247, 248, 252), RGBColor(75, 85, 210), RGBColor(35, 42, 65)),
    "business": (RGBColor(18, 34, 55), RGBColor(48, 174, 190), RGBColor(242, 247, 252)),
    "minimal": (RGBColor(255, 255, 255), RGBColor(25, 25, 30), RGBColor(55, 55, 65)),
}

async def create_demo_deck(deck: dict, output: Path, style: str = "modern") -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    bg_color, accent, text_color = THEMES.get(style, THEMES["modern"])
    for idx, item in enumerate(deck["slides"]):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = bg_color
        # Accent rail
        rail = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(.16), Inches(7.5))
        rail.fill.solid()
        rail.fill.fore_color.rgb = accent
        rail.line.fill.background()
        title_box = slide.shapes.add_textbox(Inches(.75), Inches(.55), Inches(11.8), Inches(1.15))
        tf = title_box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = deck["title"] if idx == 0 else item["title"]
        p.font.name = "Aptos Display"
        p.font.size = Pt(30 if idx == 0 else 28)
        p.font.bold = True
        p.font.color.rgb = accent
        if idx == 0:
            sub = slide.shapes.add_textbox(Inches(.85), Inches(2.05), Inches(11.2), Inches(1.0))
            sp = sub.text_frame.paragraphs[0]
            sp.text = deck.get("subtitle", "")
            sp.font.size = Pt(19)
            sp.font.color.rgb = text_color
        bullets = item.get("bullets", [])
        body = slide.shapes.add_textbox(Inches(.95), Inches(2.0 if idx else 3.2), Inches(11.3), Inches(3.8))
        body.text_frame.word_wrap = True
        body.text_frame.margin_left = Inches(.12)
        body.text_frame.vertical_anchor = MSO_ANCHOR.TOP
        for j, line in enumerate(bullets[:5]):
            p = body.text_frame.paragraphs[0] if j == 0 else body.text_frame.add_paragraph()
            p.text = "•  " + line
            p.font.name = "Aptos"
            p.font.size = Pt(21 if len(bullets) <= 4 else 18)
            p.font.color.rgb = text_color
            p.space_after = Pt(17)
        footer = slide.shapes.add_textbox(Inches(11.8), Inches(7.05), Inches(1.0), Inches(.25))
        fp = footer.text_frame.paragraphs[0]
        fp.text = f"{idx + 1:02d} / {len(deck['slides']):02d}"
        fp.font.size = Pt(9)
        fp.font.color.rgb = accent
        if item.get("notes"):
            slide.notes_slide.notes_text_frame.text = item["notes"]
    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)
    return output

from pathlib import Path
from lxml import etree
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

P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"
P159_NS = "http://schemas.microsoft.com/office/powerpoint/2015/09/main"
P14_NS = "http://schemas.microsoft.com/office/powerpoint/2010/main"

def _insert_transition(slide, effect: str = "morph") -> None:
    """Add a PowerPoint-native transition with a safe fallback for older viewers."""
    effect = (effect or "morph").lower()
    if effect == "morph":
        alternate = etree.Element(f"{{{MC_NS}}}AlternateContent", nsmap={"mc": MC_NS})
        choice = etree.SubElement(alternate, f"{{{MC_NS}}}Choice",
                                  nsmap={"p159": P159_NS}, Requires="p159")
        transition = etree.SubElement(choice, f"{{{P_NS}}}transition",
                                      nsmap={"p": P_NS, "p14": P14_NS}, spd="slow")
        transition.set(f"{{{P14_NS}}}dur", "1000")
        etree.SubElement(transition, f"{{{P159_NS}}}morph", option="byObject")
        fallback = etree.SubElement(alternate, f"{{{MC_NS}}}Fallback")
        fallback_transition = etree.SubElement(fallback, f"{{{P_NS}}}transition",
                                               nsmap={"p": P_NS}, spd="med")
        etree.SubElement(fallback_transition, f"{{{P_NS}}}fade")
        node = alternate
    else:
        specs = {
            "fade": ("fade", {}),
            "push": ("push", {"dir": "r"}),
            "wipe": ("wipe", {"dir": "r"}),
            "split": ("split", {"orient": "horz", "dir": "out"}),
            "cover": ("cover", {"dir": "r"}),
        }
        tag, attrs = specs.get(effect, specs["fade"])
        node = etree.Element(f"{{{P_NS}}}transition", nsmap={"p": P_NS}, spd="med")
        etree.SubElement(node, f"{{{P_NS}}}{tag}", **attrs)

    root = slide.element
    # OOXML requires transition before timing and extLst.
    for child in root:
        if child.tag in (f"{{{P_NS}}}timing", f"{{{P_NS}}}extLst"):
            child.addprevious(node)
            return
    root.append(node)

async def create_demo_deck(deck: dict, output: Path, style: str = "modern",
                           transition: str = "morph") -> Path:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    bg_color, accent, text_color = THEMES.get(style, THEMES["modern"])
    effects = ["morph", "fade", "push", "wipe", "split", "cover"]
    for idx, item in enumerate(deck["slides"]):
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.background.fill.solid()
        slide.background.fill.fore_color.rgb = bg_color
        # Accent rail
        rail = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(.16), Inches(7.5))
        rail.name = "DK_Rail"
        rail.fill.solid()
        rail.fill.fore_color.rgb = accent
        rail.line.fill.background()
        title_box = slide.shapes.add_textbox(Inches(.75), Inches(.55), Inches(11.8), Inches(1.15))
        title_box.name = "DK_Title"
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
            sub.name = "DK_Subtitle"
            sp = sub.text_frame.paragraphs[0]
            sp.text = deck.get("subtitle", "")
            sp.font.size = Pt(19)
            sp.font.color.rgb = text_color
        bullets = item.get("bullets", [])
        body = slide.shapes.add_textbox(Inches(.95), Inches(2.0 if idx else 3.2), Inches(11.3), Inches(3.8))
        body.name = "DK_Body"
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
        footer.name = "DK_Footer"
        fp = footer.text_frame.paragraphs[0]
        fp.text = f"{idx + 1:02d} / {len(deck['slides']):02d}"
        fp.font.size = Pt(9)
        fp.font.color.rgb = accent
        if item.get("notes"):
            slide.notes_slide.notes_text_frame.text = item["notes"]
        if idx > 0:
            selected = effects[(idx - 1) % len(effects)] if transition == "mixed" else transition
            _insert_transition(slide, selected)
    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(output)
    return output



Could you also make it the font crimson text?

Absolutely. I changed the document font to Crimson Text while keeping the same sizes and bolding:

Legend names: 18 pt bold

Sublegend names: 16 pt bold

Everything else: 15 pt regular

Font: Crimson Text

Download the Crimson Text version 


Legend_Warriors_Crimson_Text.docx
Document


3205a8ff-4935-4901-b403-eeb12c8ccfc1.png
this is the format I want.

It seems like I can’t do more advanced data analysis right now. Please try again later. 


Stormriders: Boltriders, Windblades, Fogshapers, Thunderlords, Skyrunners
Boltriders can summon lightning, Windblades can solidize air to make weapons and stuff, Fogshapers summon mist and fog and teleport, Thunderlords can shatter things with their BOOM, and Skyrunners can run on air.

Rangers: Wranglers, Dark Rangers, Northern Rangers, Champions, Desert Rangers
Wranglers deal especially with animals, Dark Rangers use their powers for evil and have ghostly arrows that corrupt and destroy, Northern Rangers grow wolflike and can manipulate ice and snow, Champions are dedicated to magicless fighting, and Desert Rangers can manipulate sand and fire.

Hollowborn: Stoneveins, Cavethreads, Dustwrought, Heartdelvers, Chasmborn
Stoneveins can connect to the earth to harden their skin and reshape stone and rock under their feet, Cavethreads can pass underground to pop up somewhere else, Dustwrought can manipulate the dust and dirt on the surface, as well as turn to dust and back, Heartdelvers have magma pulsing through their veins, and Chasmborn can use stone to run really fast, walk up walls, and leap inhuman distances.

Forgecrafters: Chainbinders, Ironshapers, Emberwrights, Anvilguards, Steelhides
Chainbinders have chains growing from them that they use to bind or attack, Ironshapers can reshape metal by touching it, Emberwrights can create fiery temporary constructs, Anvilguards can make things really heavy or really light, and Steelhides can fuse metal onto people.

Thornkin
Nature-wielding assassins and wild fighters who thrive in overgrowth and poison.
Nestkeeper -- swarmkeeper, swarm lives in their hollow body, Spinecasters – Launch poisonous barbs from their body or embed them in arrows, Rootbinders – Drag foes underground with living roots or trip cavalry, Bloomhaunts – Burst with toxic pollen that drives beasts mad or sends enemies to sleep, Verdantclaws – Fuse with plants to grow bark armor and leaf-blade limbs.


It seems like I can’t do more advanced data analysis right now. Please try again later. 

You’re out of data analysis for now. Start a free Plus trial for more, or try again tomorrow after 3:50 PM.
Try Plus free

1Password menu is available. Press down arrow to select.
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

out = "/mnt/data/Legend_Warriors_Additional_Legends.docx"

legends = [
    ("Stormriders", [
        ("Boltriders", "Boltriders can summon lightning"),
        ("Windblades", "Windblades can solidize air to make weapons and stuff"),
        ("Fogshapers", "Fogshapers summon mist and fog and teleport"),
        ("Thunderlords", "Thunderlords can shatter things with their BOOM"),
        ("Skyrunners", "Skyrunners can run on air"),
    ]),
    ("Rangers", [
        ("Wranglers", "Wranglers deal especially with animals"),
        ("Dark Rangers", "Dark Rangers use their powers for evil and have ghostly arrows that corrupt and destroy"),
        ("Northern Rangers", "Northern Rangers grow wolflike and can manipulate ice and snow"),
        ("Champions", "Champions are dedicated to magicless fighting"),
        ("Desert Rangers", "Desert Rangers can manipulate sand and fire"),
    ]),
    ("Hollowborn", [
        ("Stoneveins", "Stoneveins can connect to the earth to harden their skin and reshape stone and rock under their feet"),
        ("Cavethreads", "Cavethreads can pass underground to pop up somewhere else"),
        ("Dustwrought", "Dustwrought can manipulate the dust and dirt on the surface, as well as turn to dust and back"),
        ("Heartdelvers", "Heartdelvers have magma pulsing through their veins"),
        ("Chasmborn", "Chasmborn can use stone to run really fast, walk up walls, and leap inhuman distances"),
    ]),
    ("Forgecrafters", [
        ("Chainbinders", "Chainbinders have chains growing from them that they use to bind or attack"),
        ("Ironshapers", "Ironshapers can reshape metal by touching it"),
        ("Emberwrights", "Emberwrights can create fiery temporary constructs"),
        ("Anvilguards", "Anvilguards can make things really heavy or really light"),
        ("Steelhides", "Steelhides can fuse metal onto people"),
    ]),
    ("Thornkin", [
        ("Nestkeeper", "Nestkeepers are swarmkeepers; a swarm lives in their hollow body"),
        ("Spinecasters", "Spinecasters launch poisonous barbs from their body or embed them in arrows"),
        ("Rootbinders", "Rootbinders drag foes underground with living roots or trip cavalry"),
        ("Bloomhaunts", "Bloomhaunts burst with toxic pollen that drives beasts mad or sends enemies to sleep"),
        ("Verdantclaws", "Verdantclaws fuse with plants to grow bark armor and leaf-blade limbs"),
    ]),
]

doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.65)
section.bottom_margin = Inches(0.65)
section.left_margin = Inches(0.65)
section.right_margin = Inches(0.65)

normal = doc.styles["Normal"]
normal.font.name = "Crimson Text"
normal._element.rPr.rFonts.set(qn("w:ascii"), "Crimson Text")
normal._element.rPr.rFonts.set(qn("w:hAnsi"), "Crimson Text")
normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Crimson Text")
normal.font.size = Pt(15)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(28)
r = p.add_run("Legend Warriors 3")
r.font.name = "Crimson Text"
r.font.size = Pt(24)

for legend, classes in legends:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15

    r = p.add_run("• ")
    r.font.name = "Crimson Text"
    r.font.size = Pt(18)

    r = p.add_run(legend)
    r.bold = True
    r.font.name = "Crimson Text"
    r.font.size = Pt(18)

    for name, desc in classes:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.43)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.15

        r = p.add_run("○ ")
        r.font.name = "Crimson Text"
        r.font.size = Pt(16)

        r = p.add_run(name)
        r.bold = True
        r.font.name = "Crimson Text"
        r.font.size = Pt(16)

        r = p.add_run(": " + desc)
        r.bold = False
        r.font.name = "Crimson Text"
        r.font.size = Pt(15)

doc.save(out)
print(out)
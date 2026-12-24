"""IDML writer for dan_trang.py: live text, paragraph styles, swatches, pictures stored inside the file, contour text wrap."""
import base64, re, zipfile
import xml.dom.minidom as dom
from html import escape
from PIL import Image
def build(out, spreads_):
    import __main__ as m; S, COL, MM, G, EDGE = m.S, m.COL, m.MM, m.G, m.EDGE
    W, H = 210 * MM, 297 * MM; HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'; NS = 'xmlns:idPkg="http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging" DOMVersion="16.0"'
    n = [0]; stories = {}; BASE = 'ItemTransform="1 0 0 1 0 0" AppliedObjectStyle="ObjectStyle/$ID/[None]" Visible="true"'
    def nid(): n[0] += 1; return f"u{n[0]}"
    q = lambda x, y: f"{x * MM:.3f} {y * MM - H / 2:.3f}"
    geo = lambda pts, op=False: f'<Properties><PathGeometry><GeometryPathType PathOpen="{str(op).lower()}"><PathPointArray>' + "".join(f'<PathPointType Anchor="{q(*p)}" LeftDirection="{q(*p)}" RightDirection="{q(*p)}"/>' for p in pts) + "</PathPointArray></GeometryPathType></PathGeometry></Properties>"
    R = lambda x, y, w, h: geo([(x, y), (x, y + h), (x + w, y + h), (x + w, y)]); C = lambda c: f"Color/{c}"
    NO = 'FillColor="Swatch/None" StrokeColor="Swatch/None" StrokeWeight="0"'
    def story(ps):
        i = nid(); b = ""
        for k, (s, t) in enumerate(ps):
            c = "<Br/>".join(f"<Content>{escape(x, False)}</Content>" for x in t.split("\n")).replace("<Br/>", "<Content>\u2028</Content>")
            b += f'<ParagraphStyleRange AppliedParagraphStyle="ParagraphStyle/{s}"><CharacterStyleRange AppliedCharacterStyle="CharacterStyle/$ID/[No character style]">{c}{"<Br/>" if k < len(ps) - 1 else ""}</CharacterStyleRange></ParagraphStyleRange>'
        stories[i] = f'{HEAD}<idPkg:Story {NS}><Story Self="{i}" AppliedTOCStyle="n" TrackChanges="false" StoryTitle="$ID/" AppliedNamedGrid="n"><StoryPreference OpticalMarginAlignment="false" FrameType="TextFrameType" StoryOrientation="Horizontal" StoryDirection="LeftToRightDirection"/>{b}</Story></idPkg:Story>'; return i
    def text(ps, x, y, w, h):
        return (f'<TextFrame Self="{nid()}" ParentStory="{story(ps)}" PreviousTextFrame="n" NextTextFrame="n" ContentType="TextType" ItemLayer="L1" {NO} {BASE}>{R(x, y, w, h)}<TextFramePreference TextColumnCount="1" TextColumnFixedWidth="{w * MM:.3f}" VerticalJustification="TopAlign" FirstBaselineOffset="LeadingOffset" IgnoreWrap="{str(ps[0][0] != "Chữ thân").lower()}"><Properties><InsetSpacing type="list">'
                + '<ListItem type="unit">0</ListItem>' * 4 + "</InsetSpacing></Properties></TextFramePreference></TextFrame>")
    def push(pts, name):                                           # a shape with no colour that pushes the story text; the gap is drawn into its outline
        return f'<Polygon Self="{nid()}" Name="{name}" ContentType="Unassigned" ItemLayer="L1" {NO} {BASE}>{geo(pts)}<TextWrapPreference Inverse="false" ApplyToMasterPageOnly="false" TextWrapSide="LargestArea" TextWrapMode="Contour"><Properties><TextWrapOffset Top="0" Left="0" Bottom="0" Right="0"/></Properties></TextWrapPreference></Polygon>'
    def item(i, width):
        k = i[0]
        if k == "rect": return f'<Rectangle Self="{nid()}" Name="{i[6]}" ContentType="Unassigned" ItemLayer="L1" FillColor="{C(i[5])}" StrokeColor="Swatch/None" StrokeWeight="0" {BASE}>{R(*i[1:5])}</Rectangle>'
        if k == "line": _, x, y, w, h, t = i; return f'<GraphicLine Self="{nid()}" ItemLayer="L1" StrokeWeight="{t}" StrokeColor="{C("Dem")}" FillColor="Swatch/None" {BASE}>{geo([(x, y), (x + w, y + h)], True)}</GraphicLine>'
        if k == "pic":
            _, f, x, y, w, h = i; x0, y0, x1, y1 = max(x, -3), max(y, -3), min(x + w, width + 3), min(y + h, 300); pw, ph = Image.open(G / f"{f}.png").size; z = w * MM / pw
            data = base64.b64encode((G / f"{f}.png").read_bytes()).decode()
            return (f'<Rectangle Self="{nid()}" Name="{f}" ContentType="GraphicType" ItemLayer="L1" {NO} {BASE}>{R(x0, y0, x1 - x0, y1 - y0)}<Image Self="{nid()}" ItemTransform="{z:.6f} 0 0 {z:.6f} {q(x, y)}" Visible="true"><Properties><Contents><![CDATA[{data}]]></Contents><GraphicBounds Left="0" Top="0" Right="{pw}" Bottom="{ph}"/></Properties>'
                    f'<Link Self="{nid()}" LinkResourceURI="file:{f}.png" LinkResourceFormat="$ID/Portable Network Graphics (PNG)" StoredState="Embedded"/></Image></Rectangle>')
        if k == "txt": return text(i[5], *i[1:5])
        e = [(y, v) for y, v in enumerate(EDGE) if v and 50 <= y <= 296][::4]; g = 6.5
        left = push([(CX, 50)] + [(v[1] + g, y) for y, v in e] + [(CX, e[-1][0])], "Đẩy chữ theo dáng bình (không màu)"); right = push([(430, 50)] + [(v[1] + g + 86, y) for y, v in e] + [(430, e[-1][0])], "Giữ dòng dài 86 mm (không màu)")
        return left + right + text([("Chữ thân", t) for t in i[1]], 218, 66 - .2, 185, 160)
    CX = m.CX; sp = []; num = 0
    MAR = f'<MarginPreference ColumnCount="6" ColumnGutter="{5 * MM:.4f}" Top="{19 * MM:.3f}" Bottom="{17 * MM:.3f}" Left="{17 * MM:.3f}" Right="{17 * MM:.3f}" ColumnDirection="Horizontal" ColumnsPositions="' + " ".join(f"{((151 / 6 + 5) * i + d) * MM:.3f}" for i in range(6) for d in (0, 151 / 6)) + '"/>'
    MAR1 = re.sub(r'ColumnCount="6"', 'ColumnCount="1"', re.sub(r'ColumnsPositions="[^"]+"', f'ColumnsPositions="0 {176 * MM:.3f}"', MAR))   # Affinity reads a spread as one page, so six columns would be drawn across both
    first = None
    for k, (c, items) in enumerate(spreads_):
        i = nid(); pg = ""
        for j in range(c): num += 1; p = nid(); first = first or p; pg += f'<Page Self="{p}" Name="{num}" AppliedMaster="n" GeometricBounds="0 0 {H:.3f} {W:.3f}" ItemTransform="1 0 0 1 {j * W:.3f} {-H / 2:.3f}" MasterPageTransform="1 0 0 1 0 0" OverrideList="">{MAR if c == 1 else MAR1}</Page>'
        sp.append((i, f'{HEAD}<idPkg:Spread {NS}><Spread Self="{i}" PageCount="{c}" BindingLocation="{c - 1}" ShowMasterItems="true" AllowPageShuffle="false" ItemTransform="1 0 0 1 0 {k * (H + 60):.3f}">{pg}{"".join(item(x, 210 * c) for x in items)}</Spread></idPkg:Spread>'))
    AL = {"l": "LeftAlign", "r": "RightAlign"}
    ps = "".join(f'<ParagraphStyle Self="ParagraphStyle/{k}" Name="{k}" FontStyle="{fs}" PointSize="{sz}" FillColor="{C(c)}" Tracking="{tr}" SpaceBefore="0" SpaceAfter="{af}" Justification="{AL[al]}" Hyphenation="false" AppliedLanguage="$ID/[No Language]"><Properties><BasedOn type="string">$ID/[No paragraph style]</BasedOn><Leading type="unit">{ld}</Leading><AppliedFont type="string">{f}</AppliedFont></Properties></ParagraphStyle>' for k, (f, fs, sz, ld, c, tr, af, al) in S.items())
    styles = (f'{HEAD}<idPkg:Styles {NS}><RootCharacterStyleGroup Self="rcs"><CharacterStyle Self="CharacterStyle/$ID/[No character style]" Name="$ID/[No character style]"/></RootCharacterStyleGroup><RootParagraphStyleGroup Self="rps"><ParagraphStyle Self="ParagraphStyle/$ID/[No paragraph style]" Name="$ID/[No paragraph style]"/>{ps}</RootParagraphStyleGroup>'
              '<RootObjectStyleGroup Self="ros"><ObjectStyle Self="ObjectStyle/$ID/[None]" Name="$ID/[None]"/></RootObjectStyleGroup></idPkg:Styles>')
    graphic = f'{HEAD}<idPkg:Graphic {NS}>' + "".join(f'<Color Self="{C(k)}" Model="Process" Space="RGB" ColorValue="{r} {g} {b}" Name="{k}" ColorEditable="true" ColorRemovable="true" Visible="true"/>' for k, (r, g, b) in COL.items()) + '<Swatch Self="Swatch/None" Name="None" ColorEditable="false" ColorRemovable="false" Visible="true"/><StrokeStyle Self="StrokeStyle/$ID/Solid" Name="$ID/Solid"/></idPkg:Graphic>'
    fonts = f'{HEAD}<idPkg:Fonts {NS}>' + "".join(f'<FontFamily Self="ff{i}" Name="{f}">' + "".join(f'<Font Self="ff{i}Fontn{f} {s}" FontFamily="{f}" Name="{f} {s}" PostScriptName="{f.replace(" ", "")}-{s}" Status="Installed" FontStyleName="{s}" FontType="TrueType"/>' for s in ss) + "</FontFamily>" for i, (f, ss) in enumerate([(m.B, ["Light", "Regular", "Medium"]), (m.SS, ["Regular"])])) + "</idPkg:Fonts>"
    bl = " ".join(f'DocumentBleed{s}Offset="{3 * MM:.3f}"' for s in ("Top", "Bottom", "InsideOrLeft", "OutsideOrRight"))
    prefs = f'{HEAD}<idPkg:Preferences {NS}><DocumentPreference PageHeight="{H:.3f}" PageWidth="{W:.3f}" PagesPerDocument="{num}" FacingPages="false" {bl} DocumentBleedUniformSize="true" PageOrientation="Portrait" Intent="PrintIntent"/>{MAR}</idPkg:Preferences>'
    dm = (f'{HEAD}<?aid style="50" type="document" readerVersion="6.0" featureSet="257" product="16.0(32)" ?>\n<Document {NS} Self="d" StoryList="{" ".join(stories)}" Name="Lo May" ActiveLayer="L1">' + "".join(f'<idPkg:{t} src="Resources/{t}.xml"/>' for t in ("Graphic", "Fonts", "Styles", "Preferences")) + '<Layer Self="L1" Name="Layout" Visible="true" Locked="false" Printable="true"/>' + "".join(f'<idPkg:Spread src="Spreads/Spread_{s}.xml"/>' for s, _ in sp)
          + f'<Section Self="sec" Length="{num}" Name="" ContinueNumbering="true" IncludeSectionPrefix="false" PageNumberStart="1" Marker="" PageStart="{first}" AlternateLayout="A4 V"><Properties><PageNumberStyle type="enumeration">Arabic</PageNumberStyle></Properties></Section>' + "".join(f'<idPkg:Story src="Stories/Story_{i}.xml"/>' for i in stories) + "</Document>")
    files = {"META-INF/container.xml": f'{HEAD}<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="designmap.xml" media-type="text/xml"/></rootfiles></container>', "designmap.xml": dm, "Resources/Graphic.xml": graphic, "Resources/Fonts.xml": fonts, "Resources/Styles.xml": styles, "Resources/Preferences.xml": prefs}
    files |= {f"Spreads/Spread_{s}.xml": x for s, x in sp} | {f"Stories/Story_{i}.xml": x for i, x in stories.items()}
    for x in files.values(): dom.parseString(x.encode())
    with zipfile.ZipFile(out, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/vnd.adobe.indesign-idml-package", zipfile.ZIP_STORED)
        for k, x in files.items(): z.writestr(k, x.encode(), zipfile.ZIP_DEFLATED)
    return out

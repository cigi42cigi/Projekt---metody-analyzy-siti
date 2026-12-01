"""Sestaveni PDF zpravy z vystupu notebooku analyza.ipynb.

Spusteni (z korene projektu, v conda prostredi `mas`):
    python zprava/build_report.py

Vstupy:  vystupy/*.csv, vystupy/*.png (vytvori notebook), zprava/interpretace.md (texty interpretace)
Vystup:  zprava/MAS1 analýza CIG0041.docx  a  MAS1 analýza CIG0041.pdf (prevod pres LibreOffice)
"""
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
VYSTUP = ROOT / "vystupy"
ZPRAVA = ROOT / "zprava"
LOGIN = "CIG0041"
AUTOR = "Jan Cigánek"
NAZEV = f"MAS1 analýza {LOGIN}"
ROZLOZENI = "OpenOrd"   # rozlozeni pouzite v Gephi (napr. "OpenOrd") – objevi se v popiscich obrazku

# ---------------------------------------------------------------- texty interpretace
parts = re.split(r"^<!-- (\w+) -->\s*$", (ZPRAVA / "interpretace.md").read_text(encoding="utf-8"), flags=re.M)
TEXTY = {k: v.strip() for k, v in zip(parts[1::2], parts[2::2])}


# ---------------------------------------------------------------- pomocne funkce
def cz(x, digits=3):
    """Cislo v ceskem formatu (desetinna carka, mezera jako oddelovac tisicu)."""
    if isinstance(x, str):
        return x
    if pd.isna(x):
        return "–"
    if float(x).is_integer():
        return f"{int(x):,}".replace(",", "\u00a0").replace("-", "−")
    if x != 0 and (abs(x) < 1e-3 or abs(x) >= 1e6):
        mant, exp = f"{x:.{digits - 1}e}".split("e")
        return f"{mant.replace('.', ',')} · 10^{int(exp)}"
    s = f"{x:.{digits}f}" if abs(x) < 1 else f"{x:,.{digits}f}".rstrip("0").rstrip(".")
    return s.replace(",", "\u00a0").replace(".", ",").replace("-", "−")


doc = Document()
doc.core_properties.author = f"{AUTOR} ({LOGIN})"
doc.core_properties.title = "MAS1 – Analýza sítě fb-pages-sport"
for s in doc.sections:
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    s.orientation = WD_ORIENT.PORTRAIT
    s.left_margin = s.right_margin = Cm(2.0)
    s.top_margin = s.bottom_margin = Cm(2.0)

normal = doc.styles["Normal"]
normal.font.name = "Carlito"
normal.font.size = Pt(10.5)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Carlito")
normal.paragraph_format.space_after = Pt(4)
for lvl, size in ((1, 15), (2, 12.5), (3, 11)):
    st = doc.styles[f"Heading {lvl}"]
    st.font.name = "Carlito"
    st.font.size = Pt(size)
    st.font.color.rgb = RGBColor(0x1F, 0x3A, 0x60)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Carlito")

cislo_obr = [0]
cislo_tab = [0]


def add_runs(p, text):
    """Vlozi text s jednoduchym markdownem (**tucne**, *kurziva*) a 10^x jako horni index."""
    for chunk in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not chunk:
            continue
        bold = chunk.startswith("**")
        italic = not bold and chunk.startswith("*")
        chunk = chunk.strip("*") if (bold or italic) else chunk
        for piece in re.split(r"(\^\(?[−\-0-9,]+\)?)", chunk):
            if not piece:
                continue
            r = p.add_run(piece[1:].strip("()") if piece.startswith("^") else piece)
            r.bold, r.italic = bold or None, italic or None
            if piece.startswith("^"):
                r.font.superscript = True


def para(text, style=None, align=None):
    p = doc.add_paragraph(style=style)
    add_runs(p, text)
    if align:
        p.alignment = align
    return p


def markdown(text):
    """Odstavce oddelene prazdnym radkem, radky '- ' jako odrazky."""
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().split("\n")
        if all(l.startswith("- ") for l in lines):
            for l in lines:
                para(l[2:], style="List Bullet")
        else:
            p = para(" ".join(l.strip() for l in lines))
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def bloky(key, *idx):
    """Vybrane odstavce (bloky oddelene prazdnym radkem) interpretace – pro vlozeni textu mezi obrazky."""
    b = [x.strip() for x in re.split(r"\n\s*\n", TEXTY[key].strip())]
    markdown("\n\n".join(b[i] for i in idx))


def caption(text, kind):
    counter = cislo_obr if kind == "Obrázek" else cislo_tab
    counter[0] += 1
    p = doc.add_paragraph()
    r = p.add_run(f"{kind} {counter[0]}: ")
    r.bold = True
    r.font.size = Pt(9)
    add_runs(p, text)
    for r in p.runs[1:]:
        r.font.size = Pt(9)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER if kind == "Obrázek" else WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.keep_with_next = kind == "Tabulka"
    return p


def figure(path, text, width_cm=17.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(text, "Obrázek")


def gephi_figure(path, text, width_cm=15.0):
    """Obrazek z Gephi; dokud neexistuje, vlozi se zastupne misto s nazvem souboru."""
    if path.exists():
        figure(path, text, width_cm)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(f"[DOPLNIT OBRÁZEK Z GEPHI: vystupy/{path.name} – postup viz zprava/postup_gephi.md]")
    r.bold = True
    r.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
    caption(text, "Obrázek")


def shade(cell, color="D9E2F3"):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def table(df, text, digits=3, col_widths=None, font=9, index=False):
    caption(text, "Tabulka")
    if index:
        df = df.reset_index()
    t = doc.add_table(rows=1, cols=len(df.columns))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    t._tbl.tblPr.append(layout)
    for i, col in enumerate(df.columns):
        c = t.rows[0].cells[i]
        c.text = ""
        r = c.paragraphs[0].add_run(str(col))
        r.bold = True
        r.font.size = Pt(font)
        shade(c)
    for _, row in df.iterrows():
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            add_runs(cells[i].paragraphs[0], cz(val, digits))
            for r in cells[i].paragraphs[0].runs:
                r.font.size = Pt(font)
            if not isinstance(val, str):
                cells[i].paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for i, row in enumerate(t.rows):   # radek se nedeli a tabulka drzi pohromade na jedne strance
        trPr = row._tr.get_or_add_trPr()
        trPr.append(OxmlElement("w:cantSplit"))
        if i == 0:
            trPr.append(OxmlElement("w:tblHeader"))   # zahlavi se opakuje na kazde strance
        if i < len(t.rows) - 1 and (len(t.rows) <= 16 or i == 0):   # dlouhe tabulky se smi delit
            for c in row.cells:
                for p in c.paragraphs:
                    p.paragraph_format.keep_with_next = True
    if col_widths is None:
        col_widths = [17.0 / len(df.columns)] * len(df.columns)
    grid = t._tbl.tblGrid
    for gc, w in zip(grid.findall(qn("w:gridCol")), col_widths):
        gc.set(qn("w:w"), str(int(w * 567)))
    for row in t.rows:
        for c, w in zip(row.cells, col_widths):
            c.width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


def rows(df, names):
    return df.set_index("vlastnost").loc[names].reset_index()


# ---------------------------------------------------------------- data
souhrn = pd.read_csv(VYSTUP / "souhrn_globalnich_vlastnosti.csv")
predzpr = pd.read_csv(VYSTUP / "predzpracovani.csv")
top10 = pd.read_csv(VYSTUP / "top10_centrality.csv", header=[0, 1], index_col=0)
komunity = pd.read_csv(VYSTUP / "komunity_souhrn.csv", index_col=0)
popis_lv = pd.read_csv(VYSTUP / "komunity_louvain_popis.csv")

# ---------------------------------------------------------------- titulni cast
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Metody analýzy sítí I – projekt")
r.font.size = Pt(12)
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = t.add_run("Analýza sítě sportovních stránek na Facebooku (fb-pages-sport)")
r.bold = True
r.font.size = Pt(18)
r.font.color.rgb = RGBColor(0x1F, 0x3A, 0x60)
t = doc.add_paragraph()
t.alignment = WD_ALIGN_PARAGRAPH.CENTER
t.add_run(f"{AUTOR}, {LOGIN} · VŠB – TU Ostrava · prosinec 2026").font.size = Pt(11)


# ---------------------------------------------------------------- 1 data
doc.add_heading("1  Datový soubor", level=1)
markdown(f"""
Analyzována je síť **fb-pages-sport** stažená z Network Data Repository (https://networkrepository.com/fb-pages-sport.php; Rossi & Ahmed, 2015), kategorie *Facebook pages*. Původním zdrojem je datová sada GEMSEC (Rozemberczki et al., 2019, podmnožina „Athletes“). Autoři v listopadu 2017 sesbírali veřejně dostupné údaje o **ověřených (blue verified) stránkách na Facebooku** z několika kategorií. Pro každou kategorii vytvořili síť, ve které jsou stránky spojeny, pokud se navzájem označily „To se mi líbí“. Tento projekt analyzuje kategorii sportovních stránek.

- **Vrchol** = facebooková stránka (sportovec, tým, klub, liga, svaz, sportovní médium nebo značka).
- **Hrana** = stránky se navzájem označily „To se mi líbí“ (vzájemný like). Síť je **neorientovaná a neohodnocená**.

Síť se sestavuje ze souboru hran **fb-pages-sport.edges** ({cz(int(predzpr.hodnota[0]))} dvojic vrcholů). Soubor uzlů **fb-pages-sport.nodes** (sloupce *id*, *name*, *new_id*) slouží jen k pojmenování vrcholů, aby bylo možné výsledky interpretovat. Při předzpracování bylo odstraněno {cz(int(predzpr.hodnota[1]))} smyček (stránka „lajkující“ sama sebe). Duplicitní hrany se nevyskytly. Dva vrcholy (5257 a 6441) nemají záznam v souboru uzlů, v síti jsou ponechány bez jména. Výsledná síť má **{cz(int(souhrn.hodnota[0]))} vrcholů a {cz(int(souhrn.hodnota[1]))} hran**, splňuje tedy požadavek alespoň 10 000 vrcholů.
""")

# ---------------------------------------------------------------- 2 nastroje
doc.add_heading("2  Použité nástroje a postup", level=1)
markdown("""
Analýza je v jazyce **Python** (notebook *analyza.ipynb*).

- **NetworkX** – reprezentace sítě, stupně, centrality (stejně jako na cvičení 7), kontrola vlastních výpočtů, komunity Louvain a label propagation (stejně jako na cvičení 4).
- Vlastní implementace ze cvičení – načtení hran, četnosti stupňů, lokální shlukovací koeficient (ověřený proti NetworkX) a shlukovací efekt.
- **pandas, matplotlib** – tabulky a grafy distribucí.
- **Gephi** – vizualizace sítě (notebook do ní exportuje spočítané vlastnosti a komunity).
""")

# ---------------------------------------------------------------- 3 strukturni vlastnosti
doc.add_heading("3  Strukturní vlastnosti sítě (2a)", level=1)

doc.add_heading("3.1  Počet vrcholů, hran, hustota (2a-i)", level=2)
table(rows(souhrn, ["Počet vrcholů", "Počet hran", "Hustota"]), "Základní globální vlastnosti", digits=4, col_widths=[9, 4])
markdown(TEXTY["INTERPRETACE_2A_I"])

doc.add_heading("3.2  Stupně a jejich distribuce (2a-ii)", level=2)
table(rows(souhrn, ["Minimální stupeň", "Maximální stupeň", "Průměrný stupeň", "Medián stupně",
                    "Směrodatná odchylka stupně"]), "Statistiky stupňů", digits=2, col_widths=[9, 4])
bloky("INTERPRETACE_2A_II", 0)
figure(VYSTUP / "distribuce_stupnu.png",
       "Distribuce stupňů: histogram (lineární osy, oříznuto na k ≤ 120) a relativní četnost P(k) v log-log měřítku.",
       width_cm=15)
bloky("INTERPRETACE_2A_II", 1, 2)

doc.add_heading("3.3  Centrality (2a-iii)", level=2)
markdown("""
Počítány jsou čtyři normalizované centrality. **Stupňová** je podíl ostatních vrcholů, se kterými je vrchol spojen. **Closeness** je převrácená hodnota průměrné vzdálenosti k ostatním vrcholům. **Betweenness** je podíl nejkratších cest mezi dvojicemi vrcholů, které vrcholem procházejí. **Eigenvector** vychází z toho, že vrchol je důležitý, pokud je spojen s jinými důležitými vrcholy.
""")
top_tab = pd.DataFrame({"#": top10.index})
for c in ["stupnova", "closeness", "betweenness", "eigenvector"]:
    top_tab[c] = [f"{s} ({cz(v, 3)})" for s, v in zip(top10[(c, "stránka")], top10[(c, "hodnota")])]
top_tab.columns = ["#", "stupňová", "closeness", "betweenness", "eigenvector"]
table(top_tab, "10 stránek s nejvyšší hodnotou každé centrality (v závorce hodnota)", font=8,
      col_widths=[0.7, 4.1, 4.1, 4.1, 4.1])
bloky("INTERPRETACE_2A_III", 0, 1)
figure(VYSTUP / "distribuce_centralit.png",
       "Distribuce hodnot čtyř centralit (osa y v logaritmickém měřítku).", width_cm=14)
bloky("INTERPRETACE_2A_III", 2)

doc.add_heading("3.4  Shlukovací koeficient a shlukovací efekt (2a-iv)", level=2)
bloky("INTERPRETACE_2A_IV", 0)
figure(VYSTUP / "shlukovaci_efekt.png",
       "Vlevo shlukovací efekt – průměrný CC vrcholů daného stupně k (osa x logaritmicky) s průměrným CC sítě "
       "(červeně) a hustotou sítě (oranžově). Vpravo histogram lokálních shlukovacích koeficientů vrcholů se "
       "stupněm ≥ 2.", width_cm=15)
bloky("INTERPRETACE_2A_IV", 1, 2)

doc.add_heading("3.5  Souvislost (2a-v)", level=2)
markdown(TEXTY["INTERPRETACE_2A_V"])

doc.add_heading("3.6  Vizualizace se zvýrazněním hubů (2a-vi)", level=2)
gephi_figure(VYSTUP / "gephi_huby.png",
             f"Vizualizace sítě v Gephi (rozložení {ROZLOZENI}). Velikost a barva vrcholu podle stupně, "
             "popisky u 10 vrcholů s nejvyšším stupněm. Leo Messi a UEFA Champions League leží těsně u Ronalda "
             "a John Doomsday Howard MMA u UFC, proto mají společný popisek.", width_cm=15)
markdown(TEXTY["INTERPRETACE_2A_VI"])

# ---------------------------------------------------------------- 4 komunity
doc.add_heading("4  Komunitní struktura (2b)", level=1)
markdown("""
Použity jsou dva algoritmy založené na různých principech (oba jako na cvičení 4):

- **Louvain** (Blondel et al., 2008; NetworkX) – hladová optimalizace modularity. Vrcholy se přesouvají do komunity souseda, pokud to zvýší modularitu, potom se komunity sloučí do supervrcholů a postup se opakuje. Použit je pevný seed 42.
- **Label propagation** (Raghavan et al., 2007; NetworkX) – vrcholy opakovaně přebírají nejčastější značku sousedů. Modularitu přímo neoptimalizuje a je citlivý na lokální strukturu.

Kvalita rozdělení se měří **modularitou** Q: podíl hran uvnitř komunit minus očekávaný podíl v náhodné síti se stejnými stupni.
""")

doc.add_heading("4.1  Počet komunit, velikosti a modularita (2b-i)", level=2)
komunity["průměrná velikost"] = komunity["průměrná velikost"].round(1)
kt = komunity.T
kt.index.name = "vlastnost"
table(kt, "Výsledky detekce komunit", digits=3, index=True, col_widths=[6, 3.5, 3.5])
markdown(TEXTY["INTERPRETACE_2B_I"])

doc.add_heading("4.2  Distribuce velikostí komunit a jejich obsah (2b-ii)", level=2)
figure(VYSTUP / "distribuce_komunit.png",
       "Distribuce velikostí komunit jako doplňková kumulativní distribuce (CCDF): podíl komunit s velikostí "
       "alespoň s, log-log měřítko.", width_cm=11)
bloky("INTERPRETACE_2B_II", 0)
pl = popis_lv.rename(columns={"komunita": "č."})[["č.", "téma", "velikost", "nejvýznamnější stránky"]].copy()
pl["nejvýznamnější stránky"] = pl["nejvýznamnější stránky"].str.split(", ").str[:3].str.join(", ")
table(pl, "Komunity Louvain: velikost, tři stránky s nejvyšším stupněm a téma přiřazené ručně podle nich "
          "(orientační)", font=8, col_widths=[1.0, 5.2, 1.6, 9.2])
bloky("INTERPRETACE_2B_II", 1, 2)

doc.add_heading("4.3  Vizualizace podle komunitní struktury (2b-iii)", level=2)
gephi_figure(VYSTUP / "gephi_komunity_louvain.png",
             f"Komunity Louvain v Gephi (stejné rozložení {ROZLOZENI} jako v části 3.6). Barevně 12 největších "
             "komunit (popisek = číslo a téma komunity), ostatní šedě.", width_cm=15)
gephi_figure(VYSTUP / "gephi_komunity_lpa.png",
             "Komunity label propagation ve stejném rozložení. Barevně 12 největších komunit (popisek = číslo komunity "
             "a stránka s nejvyšším stupněm), ostatní šedě.", width_cm=15)
markdown(TEXTY["INTERPRETACE_2B_III"])

# ---------------------------------------------------------------- 5 shrnuti
doc.add_heading("5  Shrnutí", level=1)
markdown(TEXTY["INTERPRETACE_SHRNUTI"])

doc.add_heading("Literatura a zdroje", level=1)
for ref in [
    "Rossi, R. A., Ahmed, N. K. (2015). The Network Data Repository with Interactive Graph Analytics and "
    "Visualization. AAAI. https://networkrepository.com (dataset fb-pages-sport).",
    "Rozemberczki, B., Davies, R., Sarkar, R., Sutton, C. (2019). GEMSEC: Graph Embedding with Self Clustering. "
    "Proc. IEEE/ACM ASONAM 2019, 65–72 (původní zdroj dat).",
    "Blondel, V. D. et al. (2008). Fast unfolding of communities in large networks. J. Stat. Mech., P10008.",
    "Raghavan, U. N., Albert, R., Kumara, S. (2007). Near linear time algorithm to detect community structures "
    "in large-scale networks. Physical Review E 76, 036106.",
]:
    para(ref, style="List Number").paragraph_format.space_after = Pt(2)

# ---------------------------------------------------------------- cisla stranek v zapati
for s in doc.sections:
    p = s.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for tag, text in (("begin", None), (None, "PAGE"), ("end", None)):
        if tag:
            el = OxmlElement("w:fldChar")
            el.set(qn("w:fldCharType"), tag)
        else:
            el = OxmlElement("w:instrText")
            el.set(qn("xml:space"), "preserve")
            el.text = text
        run._r.append(el)

docx_path = ZPRAVA / f"{NAZEV}.docx"
doc.save(docx_path)
print("DOCX:", docx_path)

soffice = shutil.which("soffice") or shutil.which("libreoffice")
if soffice:
    subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(ROOT), str(docx_path)],
                   check=True, capture_output=True)
    print("PDF: ", ROOT / f"{NAZEV}.pdf")
else:
    print("LibreOffice nenalezen – PDF vytvořte z DOCX ručně.")

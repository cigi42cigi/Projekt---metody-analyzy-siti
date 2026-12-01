"""Sestaveni protokolu v LaTeXu (sablona jako protokol IQC) z vystupu notebooku analyza.ipynb.

Spusteni (z korene projektu, v conda prostredi `mas`):
    python zprava/build_latex.py

Vstupy:  vystupy/*.csv, vystupy/*.png (notebook + Gephi), zprava/interpretace.md (texty interpretace)
Vystup:  zprava/latex/  (main.tex, titulni_strana.tex, figures/, logo)  – lze nahrat primo do Overleafu (pdfLaTeX)
         MAS1 analýza CIG0041.pdf  v koreni projektu, pokud je k dispozici tectonic (conda env `tex`)
"""
import re
import shutil
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
VYSTUP = ROOT / "vystupy"
ZPRAVA = ROOT / "zprava"
LATEX = ZPRAVA / "latex"
LOGIN = "CIG0041"
AUTOR = "Jan Cigánek"
NAZEV = f"MAS1 analýza {LOGIN}"
ROZLOZENI = "OpenOrd"   # rozlozeni pouzite v Gephi – objevi se v popiscich obrazku
TECTONIC = Path.home() / ".conda/envs/tex/bin/tectonic"

parts = re.split(r"^<!-- (\w+) -->\s*$", (ZPRAVA / "interpretace.md").read_text(encoding="utf-8"), flags=re.M)
TEXTY = {k: v.strip() for k, v in zip(parts[1::2], parts[2::2])}


# ---------------------------------------------------------------- prevod textu do LaTeXu
def cz(x, digits=3):
    """Cislo v ceskem formatu (desetinna carka, nezlomitelna mezera jako oddelovac tisicu)."""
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


NAHRADY = {  # znaky, ktere pdfLaTeX (Overleaf) bez dalsich balicku nevysadi
    "≈": r"$\approx$", "×": r"$\times$", "≥": r"$\geq$", "≤": r"$\leq$", "−": r"$-$", "·": r"$\cdot$",
    "西宮ストークス": "Nishinomiya Storks",
}


def tex(s):
    """Text s jednoduchym markdownem (**tucne**, *kurziva*, 10^x) -> LaTeX."""
    s = re.sub(r"([&%$#_{}])", r"\\\1", str(s))
    s = re.sub(r"([\d,]+)[ \u00a0]·[ \u00a0]10\^\(?([−\-]?\d+)\)?",
               lambda m: f"${m.group(1).replace(',', '{,}')}\\cdot 10^{{{m.group(2).replace('−', '-')}}}$", s)
    for a, b in NAHRADY.items():
        s = s.replace(a, b)
    s = re.sub(r"\*\*(.+?)\*\*", r"\\textbf{\1}", s)
    s = re.sub(r"\*(.+?)\*", r"\\emph{\1}", s)
    return s.replace("\u00a0", "~")


def markdown(text):
    """Odstavce oddelene prazdnym radkem, radky '- ' jako odrazky (itemize)."""
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.strip().split("\n")
        if all(l.startswith("- ") for l in lines):
            out.append("\\begin{itemize}\n" + "\n".join(f"  \\item {tex(l[2:])}" for l in lines) + "\n\\end{itemize}")
        else:
            out.append(tex(" ".join(l.strip() for l in lines)))
    return "\n\n".join(out)


def bloky(key, *idx):
    b = [x.strip() for x in re.split(r"\n\s*\n", TEXTY[key].strip())]
    return markdown("\n\n".join(b[i] for i in idx))


def figure(name, caption, width=r"\linewidth"):
    if name.startswith("gephi_"):   # export z Gephi ma siroke bile okraje – oriznout
        from PIL import Image, ImageChops
        im = Image.open(VYSTUP / name).convert("RGB")
        x0, y0, x1, y1 = ImageChops.difference(im, Image.new("RGB", im.size, "white")).getbbox()
        pad = 40
        im.crop((max(x0 - pad, 0), max(y0 - pad, 0), min(x1 + pad, im.width), min(y1 + pad, im.height))
                ).save(LATEX / "figures" / name)
    else:
        shutil.copy(VYSTUP / name, LATEX / "figures" / name)
    return (f"\\begin{{figure}}[H]\n  \\centering\n  \\includegraphics[width={width}]{{figures/{name}}}\n"
            f"  \\caption{{{caption}}}\n\\end{{figure}}")


def table(df, caption, colspec, digits=3, size=None):
    head = " & ".join(f"\\textbf{{{tex(c)}}}" for c in df.columns) + r" \\"
    body = "\n".join("    " + " & ".join(tex(cz(v, digits)) for v in row) + r" \\" for row in df.itertuples(index=False))
    sz = f"  \\{size}\\setlength{{\\tabcolsep}}{{3pt}}\n" if size else ""
    return (f"\\begin{{table}}[H]\n  \\centering\n{sz}  \\caption{{{caption}}}\n"
            f"  \\begin{{tabular}}{{{colspec}}}\n    \\toprule\n    {head}\n    \\midrule\n{body}\n"
            f"    \\bottomrule\n  \\end{{tabular}}\n\\end{{table}}")


def rows(df, names):
    return df.set_index("vlastnost").loc[names].reset_index()


# ---------------------------------------------------------------- data
souhrn = pd.read_csv(VYSTUP / "souhrn_globalnich_vlastnosti.csv")
predzpr = pd.read_csv(VYSTUP / "predzpracovani.csv")
top10 = pd.read_csv(VYSTUP / "top10_centrality.csv", header=[0, 1], index_col=0)
komunity = pd.read_csv(VYSTUP / "komunity_souhrn.csv", index_col=0)
popis_lv = pd.read_csv(VYSTUP / "komunity_louvain_popis.csv")

if LATEX.exists():
    shutil.rmtree(LATEX / "figures", ignore_errors=True)
(LATEX / "figures").mkdir(parents=True, exist_ok=True)

n, m = int(souhrn.hodnota[0]), int(souhrn.hodnota[1])

top_tab = pd.DataFrame({"#": top10.index})
for c, nazev in [("stupnova", "stupňová"), ("closeness", "closeness"), ("betweenness", "betweenness"),
                 ("eigenvector", "eigenvector")]:
    top_tab[nazev] = [f"{s} ({cz(v, 3)})" for s, v in zip(top10[(c, "stránka")], top10[(c, "hodnota")])]
top_tex = table(top_tab, "10 stránek s nejvyšší hodnotou každé centrality (v závorce hodnota).",
                r">{\raggedleft}p{0.3cm}*{4}{>{\raggedright\arraybackslash}p{2.95cm}}", size="footnotesize")

komunity["průměrná velikost"] = komunity["průměrná velikost"].round(1)
kt = komunity.T.reset_index().rename(columns={"index": "vlastnost"})

pl = popis_lv.rename(columns={"komunita": "č."})[["č.", "téma", "velikost", "nejvýznamnější stránky"]].copy()
pl["nejvýznamnější stránky"] = pl["nejvýznamnější stránky"].str.split(", ").str[:3].str.join(", ")
lv_rows = "\n".join(
    f"    {r['č.']} & {tex(r['téma'])} & {tex(cz(r['velikost']))} & {tex(r['nejvýznamnější stránky'])} \\\\"
    for _, r in pl.iterrows())
lv_tex = rf"""{{\footnotesize
\begin{{longtable}}{{>{{\raggedleft}}p{{0.4cm}}>{{\raggedright}}p{{3.9cm}}>{{\raggedleft}}p{{1.1cm}}>{{\raggedright\arraybackslash}}p{{6.3cm}}}}
  \caption{{Komunity Louvain: velikost, tři stránky s nejvyšším stupněm a téma přiřazené ručně podle nich (orientační).}}\\
  \toprule
  \textbf{{č.}} & \textbf{{téma}} & \textbf{{velikost}} & \textbf{{nejvýznamnější stránky}} \\
  \midrule
  \endfirsthead
  \toprule
  \textbf{{č.}} & \textbf{{téma}} & \textbf{{velikost}} & \textbf{{nejvýznamnější stránky}} \\
  \midrule
  \endhead
  \bottomrule
  \endlastfoot
{lv_rows}
\end{{longtable}}}}"""

# ---------------------------------------------------------------- titulni strana (stejna jako IQC)
titulni = r"""% Titulní strana – stejná šablona jako protokol IQC. Logo je vyříznuté z protokolu IQC.
\begin{titlepage}
  \centering
  \includegraphics[width=0.75\textwidth]{logo_vsb_fei.png}

  \vspace{1.5cm}
  {\Large Vysoká škola báňská -- Technická univerzita Ostrava\par}
  \vspace{0.3cm}
  {\large Fakulta elektrotechniky a informatiky\par}

  \vspace{3cm}
  {\Large Metody analýzy sítí I\par}
  \vspace{0.8cm}
  {\huge\bfseries Analýza sítě sportovních\\[0.2cm] stránek na Facebooku\par}
  \vspace{0.5cm}
  {\large Projekt\par}

  \vfill
  {\large
  \begin{tabular}{l@{\hspace{3cm}}l}
    \textbf{Vypracoval:} AUTOR & \textbf{Osobní číslo:} LOGIN
  \end{tabular}\par}
  \vspace{1cm}
\end{titlepage}
""".replace("AUTOR", AUTOR).replace("LOGIN", LOGIN)

# ---------------------------------------------------------------- hlavni dokument
main = rf"""% Protokol MAS1 – generuje zprava/build_latex.py (needitovat ručně, texty interpretace jsou v zprava/interpretace.md).
% Překlad: pdfLaTeX (Overleaf) nebo tectonic.
\documentclass[12pt,a4paper]{{article}}
\usepackage{{iftex}}
\ifPDFTeX                       % Overleaf (pdfLaTeX) – stejné písmo jako protokol IQC
  \usepackage[utf8]{{inputenc}}
  \usepackage[T1]{{fontenc}}
  \usepackage{{mathptmx}}
\else                           % XeLaTeX / LuaLaTeX / tectonic
  \usepackage{{mathptmx}}
  \usepackage{{fontspec}}
  \setmainfont{{texgyretermes}}[Extension=.otf, UprightFont=*-regular, BoldFont=*-bold, ItalicFont=*-italic, BoldItalicFont=*-bolditalic]
\fi
\usepackage[czech]{{babel}}
\usepackage{{amsmath}}
\usepackage{{graphicx}}
\usepackage{{booktabs}}
\usepackage{{array}}
\usepackage{{longtable}}
\usepackage{{float}}
\usepackage{{xurl}}
\usepackage{{microtype}}
\usepackage[hidelinks]{{hyperref}}
\usepackage[font=small]{{caption}}

\begin{{document}}
\input{{titulni_strana}}
\setlength{{\LTcapwidth}}{{\textwidth}}
\setlength{{\emergencystretch}}{{1.5em}}

\section*{{Datový soubor}}
Analyzována je síť \textbf{{fb-pages-sport}} z Network Data Repository
(\url{{https://networkrepository.com/fb-pages-sport.php}}), kategorie \emph{{Facebook pages}}.
Původním zdrojem je datová sada GEMSEC (podmnožina „Athletes“). Autoři v listopadu 2017 sesbírali veřejně
dostupné údaje o \textbf{{ověřených stránkách na Facebooku}} z několika kategorií a pro každou kategorii vytvořili
síť, ve které jsou stránky spojeny, pokud se navzájem označily „To se mi líbí“. Tento projekt analyzuje
kategorii sportovních stránek.
\begin{{itemize}}
  \item \textbf{{Vrchol}} = facebooková stránka (sportovec, tým, klub, liga, svaz, sportovní médium nebo značka).
  \item \textbf{{Hrana}} = stránky se navzájem označily „To se mi líbí“. Síť je \textbf{{neorientovaná a neohodnocená}}.
\end{{itemize}}
Síť se sestavuje ze souboru hran \texttt{{fb-pages-sport.edges}} ({tex(cz(int(predzpr.hodnota[0])))} dvojic vrcholů).
Soubor uzlů \texttt{{fb-pages-sport.nodes}} (sloupce \emph{{id}}, \emph{{name}}, \emph{{new\_id}}) slouží jen
k pojmenování vrcholů, aby bylo možné výsledky interpretovat. Při předzpracování bylo odstraněno
{tex(cz(int(predzpr.hodnota[1])))} smyček (stránka „lajkující“ sama sebe), duplicitní hrany se nevyskytly.
Dva vrcholy (5257 a 6441) nemají záznam v souboru uzlů, v síti jsou ponechány bez jména. Výsledná síť má
\textbf{{{tex(cz(n))} vrcholů a {tex(cz(m))} hran}}, splňuje tedy požadavek alespoň 10~000 vrcholů.

\section*{{Použité nástroje}}
Analýzu jsem provedl v jazyce Python v~Jupyter notebooku \texttt{{analyza.ipynb}}.
\begin{{itemize}}
  \item \textbf{{NetworkX}} -- reprezentace sítě, stupně, centrality (stejně jako na cvičení 7), kontrola vlastních
        výpočtů, komunity Louvain a label propagation (stejně jako na cvičení 4).
  \item \textbf{{Vlastní implementace ze cvičení}} -- načtení hran, četnosti stupňů, lokální shlukovací koeficient
        (ověřený proti NetworkX) a shlukovací efekt.
  \item \textbf{{pandas, matplotlib}} -- tabulky a grafy distribucí.
  \item \textbf{{Gephi}} -- vizualizace sítě (notebook do ní exportuje spočítané vlastnosti a komunity).
\end{{itemize}}

\section*{{Strukturní vlastnosti sítě (2a)}}

\subsection*{{Počet vrcholů, hran a hustota (2a-i)}}
{table(rows(souhrn, ["Počet vrcholů", "Počet hran", "Hustota"]), "Základní globální vlastnosti.", "lr", digits=4)}

{markdown(TEXTY["INTERPRETACE_2A_I"])}

\subsection*{{Stupně a jejich distribuce (2a-ii)}}
{table(rows(souhrn, ["Minimální stupeň", "Maximální stupeň", "Průměrný stupeň", "Medián stupně",
                     "Směrodatná odchylka stupně"]), "Statistiky stupňů.", "lr", digits=2)}

{bloky("INTERPRETACE_2A_II", 0)}

{figure("distribuce_stupnu.png", "Distribuce stupňů: histogram (lineární osy, oříznuto na $k \\le 120$) a relativní četnost $P(k)$ v log-log měřítku.")}

{bloky("INTERPRETACE_2A_II", 1, 2)}

\subsection*{{Centrality (2a-iii)}}
Počítám čtyři normalizované centrality. \textbf{{Stupňová}} je podíl ostatních vrcholů, se kterými je vrchol
spojen. \textbf{{Closeness}} je převrácená hodnota průměrné vzdálenosti k ostatním vrcholům.
\textbf{{Betweenness}} je podíl nejkratších cest mezi dvojicemi vrcholů, které vrcholem procházejí.
\textbf{{Eigenvector}} vychází z toho, že vrchol je důležitý, pokud je spojen s jinými důležitými vrcholy.

{top_tex}

{bloky("INTERPRETACE_2A_III", 0, 1)}

{figure("distribuce_centralit.png", "Distribuce hodnot čtyř centralit (osa $y$ v logaritmickém měřítku).", r"0.9\linewidth")}

{bloky("INTERPRETACE_2A_III", 2)}

\subsection*{{Shlukovací koeficient a shlukovací efekt (2a-iv)}}
{bloky("INTERPRETACE_2A_IV", 0)}

{figure("shlukovaci_efekt.png", "Vlevo shlukovací efekt -- průměrný CC vrcholů daného stupně $k$ (osa $x$ logaritmicky) s průměrným CC sítě (červeně) a hustotou sítě (oranžově). Vpravo histogram lokálních shlukovacích koeficientů vrcholů se stupněm $k \\ge 2$.")}

{bloky("INTERPRETACE_2A_IV", 1, 2)}

\subsection*{{Souvislost (2a-v)}}
{markdown(TEXTY["INTERPRETACE_2A_V"])}

\subsection*{{Vizualizace se zvýrazněním hubů (2a-vi)}}
{figure("gephi_huby.png", f"Vizualizace sítě v Gephi (rozložení {ROZLOZENI}). Velikost a barva vrcholu podle stupně, popisky u 10 vrcholů s nejvyšším stupněm. Leo Messi a UEFA Champions League leží těsně u Ronalda a John Doomsday Howard MMA u UFC, proto mají společný popisek.")}

{markdown(TEXTY["INTERPRETACE_2A_VI"])}

\section*{{Komunitní struktura (2b)}}
Použil jsem dva algoritmy založené na různých principech (oba jako na cvičení 4, implementace NetworkX):
\begin{{itemize}}
  \item \textbf{{Louvain}} -- hladová optimalizace modularity. Vrcholy se přesouvají do komunity souseda, pokud to
        zvýší modularitu, potom se komunity sloučí do supervrcholů a postup se opakuje. Použit je pevný seed 42.
  \item \textbf{{Label propagation}} -- vrcholy opakovaně přebírají nejčastější značku sousedů. Modularitu přímo
        neoptimalizuje a je citlivý na lokální strukturu.
\end{{itemize}}
Kvalitu rozdělení měří \textbf{{modularita}} $Q$: podíl hran uvnitř komunit minus očekávaný podíl v náhodné síti se
stejnými stupni.

\subsection*{{Počet komunit, velikosti a modularita (2b-i)}}
{table(kt, "Výsledky detekce komunit.", "lrr", digits=3)}

{markdown(TEXTY["INTERPRETACE_2B_I"])}

\subsection*{{Distribuce velikostí komunit a jejich obsah (2b-ii)}}
{figure("distribuce_komunit.png", "Distribuce velikostí komunit jako doplňková kumulativní distribuce (CCDF): podíl komunit s velikostí alespoň $s$, log-log měřítko.", r"0.7\linewidth")}

{bloky("INTERPRETACE_2B_II", 0)}

{lv_tex}

{bloky("INTERPRETACE_2B_II", 1, 2)}

\subsection*{{Vizualizace podle komunitní struktury (2b-iii)}}
{figure("gephi_komunity_louvain.png", f"Komunity Louvain v Gephi (stejné rozložení {ROZLOZENI} jako u vizualizace hubů). Barevně 12 největších komunit (popisek = číslo a téma komunity), ostatní šedě.")}

{figure("gephi_komunity_lpa.png", "Komunity label propagation ve stejném rozložení. Barevně 12 největších komunit (popisek = číslo komunity a stránka s nejvyšším stupněm), ostatní šedě.")}

{markdown(TEXTY["INTERPRETACE_2B_III"])}

\section*{{Závěr}}
{markdown(TEXTY["INTERPRETACE_SHRNUTI"])}

\end{{document}}
"""

(LATEX / "titulni_strana.tex").write_text(titulni, encoding="utf-8")
(LATEX / "main.tex").write_text(main, encoding="utf-8")

# samotny obsah (bez preambule a titulni strany) pro vlozeni do vlastni sablony v Overleafu
telo = main.split("\\input{titulni_strana}\n", 1)[1].rsplit("\\end{document}", 1)[0]
hlavicka = r"""% Obsah protokolu MAS1 pro vložení do vlastní šablony:  \input{obsah}  (za titulní stranu)
% Do preambule šablony musí být (kromě češtiny) tyto balíčky – chybějící doplňte:
%   \usepackage{graphicx}   % obrázky
%   \usepackage{booktabs}   % čáry v tabulkách (\toprule, \midrule, \bottomrule)
%   \usepackage{array}      % typy sloupců >{\raggedright}p{...}
%   \usepackage{longtable}  % tabulka komunit přes více stran
%   \usepackage{float}      % umístění [H]
%   \usepackage{amsmath}
%   \usepackage{url}        % (nebo hyperref, které \url obsahuje)
% Obrázky jsou ve složce figures/.
"""
(LATEX / "obsah.tex").write_text(hlavicka + telo, encoding="utf-8")
print("LaTeX:", LATEX / "main.tex")

zip_path = shutil.make_archive(str(ZPRAVA / "protokol_overleaf"), "zip", LATEX)   # k nahrani do Overleafu
print("ZIP:  ", zip_path)

# volitelna kontrola prekladu (PDF pro odevzdani se exportuje z Overleafu)
if TECTONIC.exists():
    kontrola = ZPRAVA / "latex_kontrola"
    shutil.rmtree(kontrola, ignore_errors=True)
    shutil.copytree(LATEX, kontrola)
    r = subprocess.run([str(TECTONIC), "main.tex"], cwd=kontrola, capture_output=True, text=True)
    print("kontrola překladu:", "OK" if r.returncode == 0 else "CHYBA\n" + r.stderr[-3000:])

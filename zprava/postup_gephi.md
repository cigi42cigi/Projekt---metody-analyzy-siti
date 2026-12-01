# Postup v Gephi pro protokol MAS1

V Gephi se dělají jen **tři obrázky sítě**. Všechny výpočty a grafy distribucí jsou v notebooku.

| # | Obrázek | Soubor (přesně takto) | Kde je v protokolu |
|---|---|---|---|
| 1 | Síť se zvýrazněnými huby | `vystupy/gephi_huby.png` | 3.6 Vizualizace se zvýrazněním hubů (2a-vi) |
| 2 | Komunity Louvain | `vystupy/gephi_komunity_louvain.png` | 4.3 Vizualizace podle komunitní struktury (2b-iii) |
| 3 | Komunity label propagation | `vystupy/gephi_komunity_lpa.png` | 4.3 Vizualizace podle komunitní struktury (2b-iii) |

Projekt Gephi si ulož jako `vystupy/gephi_protokol.gephi`. Starý `gephi_projekt.gephi` nepoužívej, je ze starého exportu bez potřebných sloupců.

Až budou všechny tři obrázky ve složce `vystupy/`, vygeneruj protokol znovu (z kořene projektu):

```bash
/home/cigi/.conda/envs/mas/bin/python zprava/build_report.py
```

Dokud obrázek chybí, je v PDF na jeho místě červený text „DOPLNIT OBRÁZEK Z GEPHI“.

---

## 1. Import dat

Importuje se jediný soubor: **`vystupy/graf.gexf`** (vytvoří ho notebook `analyza.ipynb` v poslední buňce).

1. *File → Open…* → `vystupy/graf.gexf`.
2. V okně *Import report*:
   - *Graph Type*: **Undirected**,
   - zvol *New workspace* a dej *OK*.
3. Vpravo nahoře (*Context*) zkontroluj **Nodes: 13866, Edges: 86811**.

Sloupce v souboru (*Data Laboratory → Nodes*):

| Sloupec | Obsah | Použití |
|---|---|---|
| `Label` | název stránky **jen u 10 hubů**, jinak prázdný | popisky v obrázku 1 |
| `nazev` | název každé stránky | jen pro prohlížení |
| `stupen` | stupeň vrcholu | velikost a barva v obrázku 1, velikost v obrázcích 2–3 |
| `closeness`, `betweenness`, `eigenvector`, `shlukovaci_koeficient` | lokální vlastnosti z notebooku | nepovinné |
| `komunita_louvain`, `komunita_lpa` | číslo komunity (všechny komunity) | nepovinné |
| `louvain_top12` | „číslo: téma“ pro 12 největších komunit Louvain, ostatní „ostatní“ | barva v obrázku 2 |
| `lpa_top12` | „číslo: stránka“ pro 12 největších komunit LPA, ostatní „ostatní“ | barva v obrázku 3 |
| `popisek_louvain` | popisek komunity jen u její stránky s nejvyšším stupněm | popisky v obrázku 2 |
| `popisek_lpa` | totéž pro label propagation | popisky v obrázku 3 |

## 2. Rozložení (jednou, pro všechny tři obrázky)

Na 14 tisíc vrcholů je potřeba rozložení nechat **doběhnout**. Nedoběhlé rozložení vypadá jako rovnoměrná šedá „mlha“ bez barevných shluků. Výsledek kontroluj v záložce *Overview* s už nastavenými barvami komunit (krok 5.2), ne v Preview.

**Varianta A – OpenOrd (doporučeno, nejspolehlivější pro velké sítě)**

1. Panel *Layout* (*Window → Layout*) → **OpenOrd**.
2. Nastavení:
   - Edge cut **0.8**,
   - Num threads = počet jader,
   - Num iterations 750,
   - ostatní výchozí.
3. *Run*. OpenOrd skončí sám (1–3 minuty) a komunity vytvoří zřetelné oddělené shluky.
4. V `zprava/build_report.py` změň řádek `ROZLOZENI = "ForceAtlas 2"` na `ROZLOZENI = "OpenOrd"`.

**Varianta B – ForceAtlas 2 (ve dvou fázích)**

1. **Fáze 1 – rozmotání:**
   - LinLog mode **☐**, Scaling **2**, Gravity 1.0,
   - Approximate Repulsion ✓, Approximation 1.2, Threads = počet jader,
   - *Run* 3–5 minut, dokud se tvar neustálí.
2. **Fáze 2 – oddělení komunit:** zapni **LinLog mode ✓** a nech běžet dalších 5–10 minut, dokud se v Overview neobjeví barevné shluky. Pak *Stop*.

**Pro obě varianty:**

- Mezi obrázky už rozložení **nespouštěj znovu**, všechny tři obrázky musí mít stejné rozložení.
- *File → Save as…* → `vystupy/gephi_protokol.gephi`.

## 3. Společné nastavení Preview

Záložka *Preview*, vlevo *Settings*:

- **Nodes:** Border Width 0.
- **Node Labels:**
  - Show Labels ✓, Font Arial **Bold**, velikost 16–24 (podle výsledku),
  - Proportional size ☐,
  - Outline size 3, Outline color bílá, Outline opacity 80.
- **Nodes:** Opacity 100.
- **Edges:**
  - Show Edges ✓, Thickness 0.1,
  - Rescale weight ✓,
  - Color: *custom*, šedá, **Opacity 3–5**. Při opacitě 15 a víc vytvoří 87 tisíc hran šedý závoj, který přebije barvy vrcholů.
  - U obrázků komunit (2 a 3) hrany klidně vypni (*Show Edges ☐*), komunity jsou vidět z barev.

Po každé změně klikni *Refresh*.

Export vždy přes tlačítko *Export: SVG/PDF/PNG* vlevo dole:
- formát **PNG**,
- *Options…*: šířka **4000 px** (výška se dopočítá), Margin 4 %, průhledné pozadí vypnuté.

## 4. Obrázek 1 – huby → `vystupy/gephi_huby.png`

Panel *Appearance → Nodes*:

1. **Velikost** (ikona kroužků) → *Ranking* → `stupen` → Min size **15–20**, Max size **200** → *Apply*. Velikost vrcholů je relativní k rozsahu rozložení. Když jsou vrcholy v Preview jen tečky, zvětši Min i Max.
2. **Barva** (ikona palety) → *Ranking* → `stupen` → klikni na barevný přechod a nastav body:
   - vlevo **šedomodrá `#8DA0B3`** (ne světle žlutá!),
   - uprostřed oranžová `#F28E2B`,
   - vpravo tmavě červená `#B2182B`,
   - → *Apply*.

   Stupně mají těžký chvost: 95 % stránek má stupeň pod 30, tedy na samém začátku škály. Paleta začínající světle žlutou je proto obarví skoro do bílé a obrázek působí vybledle. Se šedomodrým začátkem jsou běžné stránky vidět a do oranžové a červené se zbarví jen huby.
3. **Hrany v Preview:** *Color* → **custom**, šedá `#A0A0A0`, Opacity 5–8. Volba *mixed* bere barvu z vrcholů a hrany pak splývají s vrcholy do béžové mlhy.

**Popisky, které se překrývají:** OpenOrd stahuje husté shluky do jednoho bodu, takže LeBron James leží přímo pod NBA, Leo Messi a UEFA Champions League pod Ronaldem a John Doomsday Howard MMA pod UFC. Jejich popisky pak nejsou vidět. Oprava:
1. *Data Laboratory* → do vyhledávání napiš název stránky → pravým tlačítkem na řádek → *Select in Overview*.
2. V *Overview* zapni popisky (ikona **T** ve spodní liště) a nástrojem **Drag** (levá lišta) vrchol kousek odtáhni, aby se popisky nepřekrývaly.
3. Totéž pro ostatní tři stránky. Posun čtyř vrcholů rozložení prakticky nezmění.

V Preview musí být popsaných jen 10 hubů: NBA, UFC, Cristiano Ronaldo, NFL, LeBron James, UEFA Champions League, John Doomsday Howard MMA, Leo Messi, Martyn Ashton, Team USA. Pokud se místo prázdných popisků zobrazují čísla vrcholů:
- *Data Laboratory → Nodes* → dole *Copy data to other column*,
- zdroj `popisek_hub` → cíl `Label`.

Export: **`vystupy/gephi_huby.png`**.

## 5. Obrázek 2 – komunity Louvain → `vystupy/gephi_komunity_louvain.png`

1. *Data Laboratory → Nodes* → dole *Copy data to other column* → zdroj **`popisek_louvain`** → cíl **`Label`**.
2. *Appearance → Nodes*:
   - **Barva** → *Partition* → **`louvain_top12`** → *Palette…* → *Generate…* → preset s výraznými barvami (např. *Intense*), počet barev 13. Pak klikni na barevný čtvereček u hodnoty **„ostatní“** a nastav světle šedou (`#DDDDDD`) → *Apply*.
   - **Velikost** → *Ranking* → `stupen` → Min 10, Max 100 → *Apply*. Malé vrcholy musí být vidět, jinak barvy komunit zaniknou.
3. V Preview zkontroluj 12 popisků „0: Mezinárodní fotbal“ … „11: Kriket“, *Refresh*. Pokud některý chybí (typicky „1: Olympijské a paralympijské týmy…“ u stránky Paralympic Games), překrývá ho jiný popisek. Vrchol odtáhni stejně jako u obrázku 1.
4. Export: **`vystupy/gephi_komunity_louvain.png`**.

## 6. Obrázek 3 – komunity label propagation → `vystupy/gephi_komunity_lpa.png`

1. *Data Laboratory → Nodes* → *Copy data to other column* → zdroj **`popisek_lpa`** → cíl **`Label`**.
2. *Appearance → Nodes → Barva* → *Partition* → **`lpa_top12`** → *Generate…*, „ostatní“ světle šedě → *Apply*. Velikost nech jako u obrázku 2.
3. *Refresh* v Preview.
4. Export: **`vystupy/gephi_komunity_lpa.png`**.

## 7. Dokončení

1. *File → Save* (`vystupy/gephi_protokol.gephi`).
2. Spusť `zprava/build_report.py` (příkaz nahoře) a zkontroluj, že v PDF nezůstal žádný červený text „DOPLNIT OBRÁZEK Z GEPHI“.
3. Texty interpretace v kapitolách 3.6 a 4.3 popisují, co by obrázky měly ukazovat (huby uprostřed oblastí svého sportu, komunity Louvain jako samostatné oblasti, příbuzné komunity vedle sebe). Po exportu zkontroluj, že to na obrázcích opravdu platí, případně uprav `zprava/interpretace.md` a protokol vygeneruj znovu.

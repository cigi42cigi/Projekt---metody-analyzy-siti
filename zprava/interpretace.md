<!-- Interpretace výsledků. Každý blok začíná řádkem <!-- KLIC -->. Stejné texty se vkládají do notebooku i do PDF zprávy. -->

<!-- INTERPRETACE_2A_I -->
**Interpretace.** Z přibližně 96 milionů možných dvojic stránek je propojeno jen 0,09 %, síť je tedy **velmi řídká**. Průměrná stránka je spojena s 12,5 z 13 865 ostatních stránek. To je u reálných sociálních sítí běžné: stránka označí „To se mi líbí“ jen u desítek jiných stránek a s rostoucím počtem uzlů se tento počet nezvětšuje.

<!-- INTERPRETACE_2A_II -->
**Interpretace.** Stupně jsou **silně nerovnoměrné**: medián je 7, průměr 12,5 a maximum 468, směrodatná odchylka (18,0) je větší než průměr. 1 240 stránek (8,9 %) má jen jednoho souseda, zatímco 86 stránek má stupeň alespoň 100.

V log-log grafu klesá P(k) od k ≈ 10 až do stovek přibližně lineárně. Distribuce má tedy **těžký chvost**: na rozdíl od náhodného grafu, kde by se stupně soustředily kolem průměru, se zde vyskytují stránky se stupněm desetkrát až čtyřicetkrát vyšším, než je průměr. Pro malé stupně (k < 5) je rozdělení ploché, nejde tedy o čistý mocninný zákon, ale o heterogenní rozdělení s těžkým chvostem typické pro sociální sítě.

Huby jsou zastřešující ligy a organizace (NBA 468, UFC 402, NFL 292, UEFA Champions League 260, Team USA 219) a globální hvězdy (Cristiano Ronaldo 308, LeBron James 268, Leo Messi 234). Stránky lig a svazů se vzájemně označují se stránkami svých klubů a hráčů, proto mají nejvíce vazeb.

<!-- INTERPRETACE_2A_III -->
**Interpretace.** Ve všech čtyřech žebříčcích je na prvním místě **NBA**, pořadí se ale liší a každá centralita zachycuje jinou roli.

- **Stupňová centralita** ukazuje popularitu: ligy (NBA, UFC, NFL, UEFA Champions League) a hvězdy (Ronaldo, LeBron James, Messi).
- **Closeness** má úzký rozsah (0,12–0,35). Medián 0,237 odpovídá průměrné vzdálenosti asi 4,2 kroku, NBA (0,350) má k ostatním v průměru 2,9 kroku. I okrajové stránky jsou tedy jen několik kroků od středu sítě.
- **Betweenness** je extrémně zešikmená (medián 2,5 · 10^−5, maximum 0,057). Přes NBA vede 5,7 % všech nejkratších cest. Do top 10 se dostávají i **Paralympic Games** a **Monster Energy** (sponzor adrenalinových sportů i motorsportu), které v top 10 podle stupně nejsou. Leží na rozhraní různých sportů, takže přes ně vedou cesty mezi nimi.
- **Eigenvector** je soustředěna do basketbalového jádra (NBA, LeBron James, Kobe Bryant, Kevin Durant, Stephen Curry). Stránky hvězd NBA jsou navzájem hustě propojené a svou důležitost si vzájemně zesilují.

Histogramy ukazují, že u stupňové, betweenness i eigenvector centrality má drtivá většina stránek hodnotu blízkou nule a jen několik desítek stránek vysoké hodnoty. Closeness je naopak rozložena přibližně symetricky kolem mediánu.

<!-- INTERPRETACE_2A_IV -->
**Interpretace.** Průměrný shlukovací koeficient je **0,276**, tedy asi 300× víc než hustota sítě (0,0009), která odpovídá očekávanému CC náhodného grafu stejné hustoty. Když dvě stránky sousedí se stejnou třetí, je velká šance, že sousedí i navzájem (spoluhráči, kluby jedné ligy). Histogram lokálních CC (pravý graf) ukazuje široké rozdělení, část vrcholů má CC = 1 (malé úplné skupinky).

**Shlukovací efekt** (levý graf): průměrný CC s rostoucím stupněm klesá. Vrcholy se stupněm 2 mají průměrně CC 0,42, se stupněm 10 asi 0,29. Od stupně kolem 20 klesá CC výrazně rychleji a největší huby mají CC jen 0,01–0,04 (NBA 0,029, Ronaldo 0,014).

Stránky s malým stupněm tedy leží uvnitř malých hustých skupin (tým a jeho hráči), kdežto huby spojují mnoho skupin, které spolu jinak nesouvisí. To předznamenává výraznou komunitní strukturu v části 2b. V náhodném grafu by CC na stupni nezávisel.

<!-- INTERPRETACE_2A_V -->
**Interpretace.** Síť je **souvislá**: má jedinou komponentu, ve které leží všech 13 866 stránek. Distribuce velikostí komponent je proto triviální a graf distribuce by obsahoval jediný bod. Mezi jakýmikoli dvěma stránkami, i z různých sportů a zemí, existuje cesta.

<!-- INTERPRETACE_2A_VI -->
**Interpretace.** Síť tvoří jeden souvislý celek bez oddělených ostrovů, což odpovídá jediné komponentě. Huby leží uprostřed oblastí tvořených stránkami jejich sportu (NBA a NFL u amerických lig, Ronaldo u fotbalu, UFC u bojových sportů) a menší stránky jsou s nimi spojené. Síť tedy drží pohromadě hlavně přes několik desítek velmi propojených stránek.

<!-- INTERPRETACE_2B_I -->
**Interpretace.** Oba algoritmy našly **výraznou komunitní strukturu**: modularita 0,65–0,72 je vysoko nad hranicí 0,3, od které se struktura obvykle považuje za výraznou. Louvain dělí síť na 29 komunit o průměrně 478 vrcholech. Label propagation modularitu přímo neoptimalizuje, proto je Q nižší a vzniká jedna obří komunita (2 596 vrcholů) a stovky malých skupin (průměrně 30 vrcholů).

<!-- INTERPRETACE_2B_II -->
**Interpretace.** Louvain má několik velkých komunit (1 000–2 000 stránek), které odpovídají hlavním sportům, a desítky menších (10–400) pro národní nebo specializované skupiny. Label propagation má rozdělení **s těžkým chvostem** (CCDF klesá přes dva řády): jedna obří komunita (2 596 stránek, mezinárodní fotbal včetně amerického soccer) a stovky skupin o 2–10 stránkách.

**Obsah komunit** Louvain (tabulka výše) odpovídá **kombinaci sportu a země nebo jazyka**. Vedle velkých sportovních komunit (mezinárodní fotbal, olympijské týmy, profesionální ligy USA, adrenalinové sporty, NCAA, bojové sporty, motorsport) jsou zde národní komunity (německý, francouzský, mexický a indický fotbal, polský sport, japonský a německý basketbal). Dvě malé komunity jsou převážně mimo sport (kariérní stránky P&G, přehrady US Army Corps of Engineers), jde o šum v kategorizaci původních dat.

Huby z části 2a patří do různých komunit: NBA, NFL a LeBron James do profi lig USA, Ronaldo, Messi a UEFA CL do mezinárodního fotbalu, UFC do bojových sportů, Paralympic Games do olympijské komunity a Monster Energy do adrenalinových sportů. Každá velká komunita má tedy vlastní centrum.

<!-- INTERPRETACE_2B_III -->
**Interpretace.** Největší komunity Louvain tvoří v rozložení samostatné oblasti sítě, což odpovídá vysoké modularitě. Příbuzné komunity leží vedle sebe, například mezinárodní a německý fotbal nebo olympijské týmy a adrenalinové sporty.

Label propagation najde stejné jádro fotbalu jako Louvain, ale americké ligy rozdělí na samostatnou komunitu NFL a NBA, spojí baseball s hokejem a olympijskou komunitu rozdrobí na desítky malých skupin. Ty jsou v obrázku šedé („ostatní“), protože nepatří mezi 12 největších.

<!-- INTERPRETACE_SHRNUTI -->
- Síť 13 866 ověřených sportovních stránek Facebooku a 86 811 vzájemných „To se mi líbí“ je **řídká** (hustota 0,0009) a **souvislá**.
- Distribuce stupňů má **těžký chvost**: několik desítek hubů (NBA, NFL, UFC, UEFA, Ronaldo, LeBron James, Messi) proti tisícům stránek s několika vazbami.
- Shlukovací koeficient (0,28) je asi 300× vyšší než hustota a s rostoucím stupněm klesá: malé husté skupiny stránek jsou propojené přes huby.
- Komunitní struktura je **výrazná** (Q = 0,715 pro Louvain, 0,649 pro label propagation). Komunity Louvain odpovídají sportům a zemím a každá velká komunita má vlastní hub, label propagation dělí síť jemněji.

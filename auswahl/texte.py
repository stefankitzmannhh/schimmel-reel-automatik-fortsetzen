import json,os,datetime
CTA="Mehr Schimmel-Tipps? Dann folg mir."
# nr, slug, titel, [(Titel weiß, Titel Farbe, Sprechtext)x3], caption, zusatz-hashtags, fakten
R=[
(25,"stosslueften_vorsatz","Fünf Minuten",[("DER BESTE VORSATZ","FÜNF MINUTEN","Ein Vorsatz fürs neue Jahr, der nur fünf Minuten dauert."),
("FENSTER","GANZ AUF","Fenster ganz auf, am besten gegenüber auch eins, und Durchzug machen. Nach fünf Minuten ist die feuchte Luft draußen, und die Wände sind noch warm."),
("MORGENS","UND ABENDS","Mach das morgens und abends. Und während du lüftest, dreh die Heizung kurz runter.")],
"Frohes neues Jahr! 🎆\nMein Vorschlag für einen Vorsatz, den man wirklich durchhält: morgens und abends fünf Minuten Durchzug.\nDie Luft ist schnell getauscht, Wände und Möbel bleiben warm. Darum wird es danach auch fix wieder gemütlich.\nWer macht mit? 👇",["#neujahr","#stoßlüften"],
["UBA: im Winter reichen bei weit geöffnetem Fenster etwa 5 Minuten, Querlüften ist am wirksamsten; Heizkörper beim Lüften zudrehen."]),
(26,"taupunkt_einfach","Die kalte Flasche",[("DIE KALTE FLASCHE","ERKLÄRT SCHIMMEL","Eine kalte Flasche erklärt dir, warum Schimmel entsteht."),
("WARME LUFT","TRIFFT KALT","Kaum steht sie im warmen Zimmer, wird sie außen nass. Das Wasser kommt aus der Luft. Genau das passiert im Winter an deiner kalten Außenwand, nur siehst du es dort oft nicht."),
("WAND WARM","LUFT TROCKEN","Halt die Wand warm und die Luft trocken, dann bleibt auch die Wand trocken. Also heizen und lüften, beides.")],
"Taupunkt klingt nach Physikstunde, ist aber ganz einfach. 🍾\nWarme Luft trägt viel Wasser. Trifft sie auf etwas Kaltes, bleibt das Wasser dort hängen. An der Flasche siehst du es, an der kalten Zimmerecke meist erst, wenn sie schwarz wird.\nWo beschlägt es bei dir zuerst? 👇",["#taupunkt","#physik"],
["Taupunkt bei 20 °C und 50 % r. F.: rund 9,3 °C; bei 60 % rund 12 °C."]),
(27,"scheiben_beschlagen","Nasse Scheibe am Morgen",[("MORGENS","NASSE SCHEIBE?","Morgens läuft das Wasser an der Scheibe runter?"),
("ERST WISCHEN","DANN LÜFTEN","Lass es nicht stehen. Es zieht in die Dichtung und in den Rahmen, und da fängt der Schimmel an. Einmal abwischen, dann das Fenster ganz auf."),
("JEDEN MORGEN?","URSACHE SUCHEN","Passiert das jeden Morgen, ist zu viel Feuchte im Raum oder es ist zu kalt. Stell dir ein Hygrometer hin, dann weißt du es.")],
"Beschlagene Scheiben sind erst mal kein Drama. Stehen lassen solltest du das Wasser trotzdem nicht. 💧\nEin Tuch auf der Fensterbank, morgens einmal drüber, danach durchlüften. Dauert keine Minute und rettet dir die Dichtung.\nKommt es jeden Tag wieder, schau auf Luftfeuchte und Temperatur.\nWie sieht's bei dir morgens aus? 👇",["#fenster","#kondenswasser"],
["UBA: Tauwasser an Fenstern zeitnah entfernen; regelmäßiges Tauwasser ist ein Hinweis auf zu hohe Raumluftfeuchte oder zu kalte Flächen."]),
(28,"lueften_bei_regen","Lüften bei Regen",[("ES REGNET","TROTZDEM LÜFTEN?","Es regnet. Lüften bringt dann doch nichts, oder?"),
("KALTE LUFT","IST TROCKENER","Doch. Kalte Luft enthält viel weniger Wasser als warme, auch wenn es draußen schüttet. Wird sie bei dir im Zimmer warm, ist sie richtig trocken und nimmt Feuchte auf."),
("IM WINTER","GEHT IMMER","Also im Winter auch bei Hamburger Schietwetter fünf Minuten lüften. Nur reinregnen sollte es nicht.")],
"Den Satz höre ich ständig: Bei Regen kann ich ja nicht lüften. 🌧️\nKannst du. Fünf Grad kalte Regenluft hat, auf zwanzig Grad erwärmt, nur noch rund 40 Prozent Luftfeuchte. Trockener kriegst du sie kaum.\nIm Winter also ruhig auf das Fenster, auch bei Schietwetter.\nHättest du's gewusst? 👇",["#regen","#schietwetter"],
["Luft mit 5 °C und 100 % r. F. enthält ca. 6,8 g/m³; auf 20 °C erwärmt (Sättigung ca. 17,3 g/m³) ergibt das knapp 40 % r. F."]),
(29,"heizung_nicht_aus","Heizung aus?",[("HEIZUNG AUS","SPART GELD?","Du gehst zur Arbeit und drehst die Heizung ganz ab?"),
("WÄNDE KÜHLEN AUS","FEUCHTE BLEIBT","Dann kühlen über den Tag die Wände aus. Abends kochst und duschst du, und die Feuchtigkeit setzt sich auf die kalten Flächen. Da hat der Schimmel leichtes Spiel."),
("RUNTER JA","AUS NEIN","Runterdrehen ist in Ordnung, ganz aus nicht. Etwa siebzehn Grad sollten es bleiben, auch in Räumen, die du kaum nutzt.")],
"Sparen will jeder, ich auch. Aber die Heizung den ganzen Tag auszumachen, ist im Winter die falsche Ecke. 🌡️\nKalte Wände brauchen lange, bis sie wieder warm sind, und in der Zeit schlägt sich die Feuchte darauf nieder.\nRunterdrehen ja, abdrehen nein. Um die 17 Grad sollten bleiben.\nWie machst du's, wenn du aus dem Haus gehst? 👇",["#energiesparen"],
["UBA: Räume nicht auskühlen lassen, bei Abwesenheit absenken statt abschalten; Richtwert ca. 16 bis 18 °C."]),
(30,"weihnachtsbaum_ecke","Baum raus",[("DER BAUM IST RAUS","SCHAU DAHINTER","Der Weihnachtsbaum fliegt raus? Dann guck dir gleich mal die Ecke an."),
("WOCHENLANG","KEINE WARME LUFT","Da stand wochenlang ein Baum mit Wasser im Ständer, oft direkt an der Außenwand. Die warme Luft kam kaum noch hin."),
("ECKE CHECKEN","SOFA ZURÜCK","Fühl unten an der Fußleiste, ob es klamm ist. Und wenn das Sofa zurückkommt, lass zur Außenwand zehn Zentimeter Platz.")],
"Heute oder in den nächsten Tagen fliegt bei vielen der Baum raus. 🎄\nBevor du alles wieder zurückschiebst: einmal in die Ecke schauen. Dunkle Punkte, muffiger Geruch, klamme Tapete? Dann erst mal trocknen lassen und frei halten.\nSteht dein Baum noch? 👇",["#weihnachtsbaum","#dreikönige"],
["UBA: Möbel mit Abstand (mind. 5 bis 10 cm) zur Außenwand stellen, damit Raumluft zirkulieren kann."]),
(31,"chlorreiniger","Chlor gegen Schimmel",[("CHLOR","GEGEN SCHIMMEL?","Chlorspray drauf, Fleck weg, Problem gelöst? Schön wär's."),
("NUR GEBLEICHT","NICHT GELÖST","Das Chlor bleicht den Schimmel vor allem aus. Du siehst ihn nicht mehr, aber die Wand ist immer noch feucht. Dazu reizen die Dämpfe Augen und Atemwege."),
("BESSER","ACHTZIG PROZENT","Für kleine Stellen nimm achtzigprozentigen Alkohol, bei offenem Fenster und ohne offene Flamme. Und such die Ursache, sonst kommt er wieder.")],
"Der Fleck ist weg, das Problem ist noch da. 🧴\nChlorhaltige Sprays gehören für mich nicht in Wohn- und Schlafräume. Die Dämpfe reizen, und die feuchte Wand trocknet davon auch nicht.\nKleine Stelle: 80-prozentiger Alkohol, Handschuhe, Fenster auf, keine Zigarette und keine Kerze in der Nähe.\nWas hast du bisher genommen? 👇",["#schimmelentfernen","#chlor"],
["UBA: chlorhaltige Mittel werden für Wohnräume wegen gesundheitlicher Belastung nicht empfohlen; Alkohol ist brennbar, daher nur kleine Flächen, lüften, keine Zündquellen."]),
(32,"luftentfeuchter","Luftentfeuchter",[("LUFTENTFEUCHTER","KAUFEN?","Luftentfeuchter kaufen, und der Schimmel ist weg?"),
("HOLT WASSER","ABER NICHT DEN GRUND","So ein Gerät holt Wasser aus der Luft, das stimmt. Aber warum es feucht ist, ändert es nicht. Und Strom frisst es jeden Tag."),
("GUT NACH","WASSERSCHADEN","Nach einem Wasserschaden ist er Gold wert. Als Dauerlösung nicht. Da gehört erst mal geklärt, wo die Feuchte herkommt.")],
"Werde ich oft gefragt: Lohnt sich ein Luftentfeuchter? 🤔\nZum Trocknen nach einem Wasserschaden auf jeden Fall. Im normalen Wohnraum doktert er nur am Symptom herum. Steht die Luft trotz Heizen und Lüften ständig über 60 Prozent, muss jemand nach der Ursache schauen.\nHast du einen im Einsatz? 👇",["#luftentfeuchter"],
["UBA: Luftentfeuchter sind eine Übergangslösung bzw. Hilfe bei technischer Trocknung, keine dauerhafte Ursachenbeseitigung."]),
(33,"bad_ohne_fenster","Bad ohne Fenster",[("BAD OHNE FENSTER","UND JETZT?","Dein Bad hat kein Fenster? Dann hängt alles am Lüfter."),
("LÜFTER","NACHLAUFEN LASSEN","Lass ihn nach dem Duschen noch mindestens eine halbe Stunde laufen. Und unter der Tür muss Luft nachströmen können, sonst zieht er nichts raus."),
("PAPIER-TEST","HÄLT ES?","Halt mal ein Blatt Klopapier dran. Bleibt es hängen, zieht er. Fällt es runter, ist meistens der Filter dicht.")],
"Kleiner Test für alle mit innenliegendem Bad: ein Blatt Klopapier an den Lüfter halten. 🧻\nBleibt es hängen, ist gut. Fällt es runter, schau nach dem Filter. Der sitzt oft voller Staub. Ist er sauber und es zieht trotzdem nicht, sag deinem Vermieter Bescheid.\nHat dein Lüfter bestanden? 👇",["#badezimmer","#lüfter"],
["Innenliegende Bäder brauchen eine funktionierende Abluft und Nachströmöffnung (Türspalt/Gitter), vgl. DIN 18017-3; Filter regelmäßig reinigen oder tauschen."]),
(34,"wasserschaden_schnell","Wasserschaden",[("WASSERSCHADEN?","DIE UHR LÄUFT","Wasser in der Wohnung? Dann läuft die Uhr."),
("SCHON NACH TAGEN","KANN ES LOSGEHEN","Schimmel braucht nur ein paar Tage Feuchtigkeit, dann geht es los. Unter dem Boden und hinter der Fußleiste siehst du davon erst mal nichts."),
("WASSER STOPPEN","SOFORT MELDEN","Wasser abdrehen, aufwischen, Fotos machen. Dann sofort Vermieter und Versicherung anrufen. Und lass messen, ob der Boden wirklich trocken ist.")],
"Oben trocken heißt noch lange nicht unten trocken. 💦\nNach einem Wasserschaden sitzt die Nässe oft in der Dämmschicht unter dem Estrich. Das sieht man nicht, das muss man messen. Darum gleich melden und nicht erst abwarten, ob es von allein weggeht.\nWeißt du, wo dein Absperrhahn sitzt? 👇",["#wasserschaden","#versicherung"],
["UBA: Feuchteschäden zügig trocknen, Schimmelwachstum ist bereits nach wenigen Tagen möglich; Fußbodenaufbau auf Feuchte prüfen."]),
(35,"schimmel_gesundheit","Schimmel und Gesundheit",[("HUSTEN","ZU HAUSE?","Zu Hause hustest du, im Urlaub nicht?"),
("KANN SCHIMMEL SEIN","MUSS ABER NICHT","Dahinter kann Schimmel stecken. Er kann Allergien auslösen und Asthma schlimmer machen. Beweisen lässt sich das aber nur beim Arzt, nicht aus dem Internet."),
("ZUM ARZT","UND SCHIMMEL WEG","Also geh zum Arzt und erzähl von dem Schimmel. Und der muss weg, egal ob du schon etwas merkst oder nicht.")],
"Ich bin Schimmelberater und kein Arzt. Deshalb ohne Panikmache: 🩺\nNicht jeder wird von Schimmel krank. Für Allergiker, Asthmatiker und Menschen mit schwachem Immunsystem kann er aber richtig unangenehm werden. In Wohnräumen gehört er immer beseitigt, vorsorglich.\nHast du so was bei dir schon mal bemerkt? 👇",["#gesundheit","#allergie"],
["UBA/RKI: Schimmel kann allergische Reaktionen und Atemwegsbeschwerden auslösen oder verstärken; Befall in Innenräumen ist vorsorglich zu beseitigen."]),
(36,"schwarzer_schimmel","Schwarzer Schimmel",[("SCHWARZ","GLEICH GIFTIG?","Schwarzer Schimmel ist der giftige, und weißer ist harmlos? Stimmt so nicht."),
("FARBE","SAGT NICHTS","An der Farbe erkennst du nicht, welche Art das ist. Das kann nur ein Labor. Und für dich ändert es erst mal gar nichts."),
("WEG MUSS","JEDER","Weg muss er immer, ob schwarz, grün oder weiß. Wichtiger ist, wie groß die Stelle ist und wo die Feuchte herkommt.")],
"Schwarz gleich giftig, das hält sich hartnäckig. ⚫\nEs gibt viele dunkle Schimmelarten, und mit bloßem Auge kann sie keiner auseinanderhalten. Ich auch nicht. Den Testkasten aus dem Baumarkt kannst du dir sparen, wenn du den Fleck schon siehst. Steck das Geld lieber in die Ursachensuche.\nWelche Farbe hatte deiner? 👇",["#schwarzerschimmel","#mythos"],
["UBA: Bei sichtbarem Befall ist eine Artbestimmung in der Regel nicht nötig; entscheidend sind Ausmaß und Ursache."]),
(37,"keller_lueften","Keller lüften",[("KELLER LÜFTEN","ABER WANN?","Den Keller lüftest du im Winter, nicht im Sommer."),
("SOMMERLUFT","MACHT IHN NASS","Im Sommer kommt warme, feuchte Luft auf kalte Wände, und schon wird es nass. Viele machen da den ganzen Tag das Fenster auf und wundern sich."),
("JETZT IST","DIE BESTE ZEIT","Jetzt ist die Luft draußen kalt und trocken. Also kurz und kräftig lüften. Und Kartons nicht direkt an die Außenwand oder auf den Boden stellen.")],
"Im Sommer Kellerfenster auf, damit es trocknet. Klingt logisch, geht aber nach hinten los. 📦\nWarme Luft bringt Wasser mit, und das bleibt an den kühlen Wänden hängen. Im Sommer also nur nachts oder früh morgens lüften, wenn es draußen kühler ist als im Keller. Jetzt im Winter hast du freie Bahn.\nWas lagert bei dir unten im Karton? 👇",["#keller","#kellerlüften"],
["UBA: Kellerräume im Sommer nicht tagsüber lüften, sondern nur, wenn die Außenluft kühler ist als der Keller; Lagergut mit Abstand zu Wand und Boden."]),
(38,"zwoelf_komma_sechs","12,6 Grad",[("DIESE ZAHL","12,6 GRAD","Zwölf Komma sechs Grad. Die Zahl solltest du dir merken."),
("KÄLTER ALS DAS","WIRD ES KRITISCH","So warm sollte deine Wand auch in der kältesten Ecke mindestens sein. Bei zwanzig Grad im Zimmer und fünfzig Prozent Luftfeuchte wird es darunter kritisch."),
("EINFACH","NACHMESSEN","Messen kannst du das mit einem Infrarot-Thermometer aus dem Baumarkt. Geh morgens ran, vor dem Heizen, und miss die Zimmerecken an der Außenwand.")],
"12,6 Grad: Mit dieser Zahl arbeite ich ständig. 🌡️\nWird die Wand kälter, steigt die Feuchte direkt an der Oberfläche auf über 80 Prozent. Das reicht dem Schimmel schon, nass muss die Wand dafür gar nicht sein.\nMiss mal deine kälteste Ecke und schreib mir den Wert. 👇",["#wärmebrücke","#bauphysik"],
["DIN 4108-2: fRsi ≥ 0,70 bzw. Oberflächentemperatur ≥ 12,6 °C bei 20 °C innen, 50 % r. F. und -5 °C außen; Kriterium 80 % r. F. an der Oberfläche."]),
]
B=["#schimmel","#schimmelvermeiden","#richtiglüften","#raumklima","#wohnungstipps","#mietwohnung","#hamburg","#luftfeuchtigkeit","#fyp"]
T=["Mo","Di","Mi","Do","Fr","Sa","So"]
if __name__=="__main__":
    n=0
    for i,(nr,sl,ti,sc,cap,ht,fk) in enumerate(R):
        d=datetime.date(2027,1,1+i); o=f"woche/{nr}"; os.makedirs(o,exist_ok=True); p=o+"/spec.json"
        s={"slug":f"{nr}_{sl}","title":f"Reel #{nr} – {ti}","date":f"{T[d.weekday()]} {d:%d.%m.%Y}","when":f"{d}T18:00","series":"schimmel","number":16+i,
         "scenes":[{"type":"emoji","title":[[a,"ink"],[b,"accent"]],"say":c} for a,b,c in sc]+[{"type":"cta","title":[["MEHR","ink"],["SCHIMMEL-TIPPS?","accent"]],"button":"FOLGEN","sub":"Schimmelberater aus Hamburg","say":CTA}],
         "caption":cap,"hashtags":B[:-1]+ht+B[-1:],"facts":fk}
        if os.path.exists(p):
            for a,b in zip(s["scenes"],json.load(open(p))["scenes"]):
                if "clips" in b: a["clips"]=b["clips"]
        json.dump(s,open(p,"w"),ensure_ascii=False,indent=1); c=sum(len(x["say"])+1 for x in s["scenes"]); n+=c; print(nr,s["date"],c)
    print("Zeichen",n)

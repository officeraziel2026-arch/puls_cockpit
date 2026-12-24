"""Studienliste der App: jede Zahl mit Rechenweg, Genauigkeit und Quellen (Metadaten aus PubMed, geprüft)."""
import json
db=json.load(open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'studien_db.json'),encoding='utf-8'))
T=[
('Puls & Belastung',[
 ('Max-Puls','208 − 0,7 × Alter. Misst die App höhere Werte über 20 Sekunden, nimmt sie diese. Ein eigener Wert im Profil geht vor.','Im Einzelfall etwa ± 10 Schläge',['tanaka']),
 ('Belastung 0–21','Trainingsimpuls nach Banister: Minuten × Anteil der Herzfrequenzreserve × Gewichtung für Mann oder Frau. Die Umrechnung auf 0–21 ist eine eigene, Whoop-ähnliche Skala. Aus den Zonenminuten deines Armbands gerechnet, sonst aus dem Ø Puls.','Handgelenk-Puls im Mittel ± 3 %, im Einzeltest je nach Modell und Bewegung 5–16 %. Für das Fitbit Air gibt es noch keine Prüfung',['morton1990','garber2011','doherty2024','gielen2026','fuller2020']),
 ('Training ohne Puls','Aus Dauer und Anstrengung von 1 bis 10 (Session-RPE), zugeordnet zu Prozent der Herzfrequenzreserve. Krafttraining und Yoga zählen niedriger, weil der Puls dort weniger steigt (eigene Annahme).','Grobe Schätzung, gut für den Vergleich mit dir selbst',['foster2001','haddad2017','garber2011']),
 ('Kalorien beim Training','Mit Puls: Formel aus Puls, Gewicht, Alter und Geschlecht, mit VO₂max genauer. Ohne Puls und beim Krafttraining: im Labor gemessener Verbrauch der Sportart aus dem Compendium 2024, je nach Anstrengung. Gezählt wird nur, was über deinen Alltag hinausgeht, beim Krafttraining höchstens das Sechsfache deines Ruheverbrauchs.','Bei Armbändern und Formeln oft 20 % und mehr daneben, beim Krafttraining noch deutlich mehr',['keytel','herrmann2024','fuller2020','odriscoll2020','doherty2024','yun2026','leeth2026']),
 ('Bewegungsziel','150 Minuten moderat oder 75 Minuten intensiv pro Woche, dazu zweimal Krafttraining.','Leitlinie der WHO',['who2020','garber2011','stamatakis2022']),
]),
('Krafttraining',[
 ('Kraftwerte','Geschätztes Maximum: Gewicht × (1 + Wiederholungen ÷ 30), höchstens 12 Wiederholungen.','Unter 10 Wiederholungen brauchbar, Einzelne weichen ab',['epley','nuzzo2024']),
 ('Sätze pro Muskel','Ein Satz zählt für den trainierten Muskel ganz, für Helfer halb. Ziel sind mindestens 10 Sätze pro Muskel in 7 Tagen.','Leitlinie der US-Sportmediziner aus 137 Übersichtsarbeiten. Auch weniger bringt schon etwas, jeder weitere Satz bringt weniger als der davor',['currier2026','pelland2026','schoenfeld2017vol']),
 ('Nächster Schritt','Erst mehr Wiederholungen, ab 12 dann mehr Gewicht und wieder mit 8 beginnen. Bei schweren Sätzen bis 5 Wiederholungen entsprechend früher.','Im Versuch wuchs der Muskel mit Steigerung rund doppelt so stark wie ohne. Ob über Gewicht oder Wiederholungen, war egal',['kassiano2026','chaves2024','plotkin2022']),
 ('Vorschlag für heute','Zuerst kommen Muskeln, denen in den letzten 7 Tagen am meisten auf 10 Sätze fehlt. Was gestern dran war, bekommt Pause. Deine eigenen Übungen gehen vor, Gewicht und Wiederholungen kommen aus dem nächsten Schritt.','Die Menge pro Woche ist gut belegt. Auf wie viele Tage du sie verteilst, machte bei gleicher Menge kaum einen Unterschied',['schoenfeld2019','currier2026']),
 ('Satzpause','Voreingestellt sind 2 Minuten.','Mehr als 60 Sekunden bringen einen kleinen Vorteil beim Muskelaufbau, über 90 Sekunden war kein Unterschied mehr messbar',['singer2024']),
]),
('Auf der Piste',[
 ('Tempo','Gemessen mit dem GPS deines iPhones, etwa einmal pro Sekunde. Als Spitze zählt nur, was im Schnitt über zwei Sekunden gehalten wurde. Einzelne Ausreißer fallen heraus.','Smartphones lagen beim Skifahren im Mittel weniger als 2 km/h daneben, bei hohem Tempo mehr. Am genauesten ist es in offenem Gelände',['petrella2025']),
 ('Zum Vergleich','Mit einer Radarpistole gemessen fuhren 416 Freizeitfahrer im Mittel 48 km/h.','Tempo an einer Stelle der Piste, keine Spitzenwerte. Streuung ± 14 km/h',['brunner2015']),
 ('Abfahrten, Lifte und Höhenmeter','Die App erkennt sie an Höhe und Tempo. Höhenmeter zählen nur in Abfahrten, das Gefälle gilt für jeweils mindestens 100 Meter.','Eigenes Verfahren, bisher nur an nachgemachten Tagen mit absichtlichen GPS-Fehlern geprüft. Höhen aus dem iPhone sind auf einige Meter ungenau',[]),
 ('Sprünge und Schwünge','In der Luft spüren die Bewegungssensoren fast nichts. Ein Sprung zählt, wenn das mindestens 0,35 Sekunden dauert und eine Landung folgt. Schwünge erkennt die App an der Drehung.','Mit Sensoren am Skischuh fand ein ähnlich einfaches Verfahren Sprünge ab einer halben Sekunde zu 94 %, kleinere nur zu 44 %. In der Tasche ist es ungenauer',['kranzinger2024','gorges2024']),
 ('Kalorien und Belastung auf der Piste','Nur die reine Fahrzeit zählt, Lift und Pausen gelten als Alltag. Je nach Anstrengung sind es 4,3 bis 8 MET. Ohne Puls nimmt die App bei mittlerer Anstrengung 56 % deiner Herzfrequenzreserve an, auf Ski 65 %.','Gemessen: 7,4 MET mit dem Snowboard und 7,8 auf Ski, je 13 junge Erwachsene. Mindestens 2½ Stunden Skifahren verbrauchen so viel wie eine Stunde Radtraining',['li2026ski','herrmann2024','stoeggl2016']),
 ('Helm und Handgelenkschützer','Ein Helm senkte das Risiko für Kopfverletzungen um rund ein Drittel, Schützer beim Snowboarden das für Handgelenksverletzungen um rund drei Viertel.','Auswertungen aus 12 und 6 Studien. Mehr Nackenverletzungen gab es mit Helm nicht. Ob Schützer Finger, Ellenbogen und Schulter stärker belasten, ist offen',['russell2010','russell2007']),
]),
('Erholung & Schlaf',[
 ('Erholung in %','Nächtliche HRV (halbe Gewichtung), Ruhepuls und Schlaf (je ein Viertel), verglichen mit deinen letzten 30 Tagen. Die Gewichtung ist eine eigene Annahme. HRV-Werte aus Armband, Kamera und Bluetooth werden nie gemischt.','Zeigt Trends. Training nach HRV war in Studien im Mittel nur leicht besser als ein fester Plan, sicher belegt ist der Vorteil nicht',['plews2012','plews2013','buchheit2014','granero2020','manresa2021b','duking2021']),
 ('Normalbereich der HRV','Dein 7-Tage-Schnitt sollte innerhalb von ± 0,5 Standardabweichungen deiner Basis liegen.','Andere Wearables trafen die nächtliche HRV auf 6–16 % genau, für dein Armband gibt es noch keine Prüfung',['plews2013','nocthrv','natarajan2020','dobbs2019']),
 ('Puls und HRV mit der Kamera','60 Sekunden Fingermessung. Ausgewertet wird der steilste Punkt jeder Pulswelle, unsaubere Schläge fallen heraus.','Puls etwa ± 1 Schlag, HRV je nach App 6–17 % daneben',['plews2017','johansson2025','deridder2018','elgendi2013','ferrer2015','esco']),
 ('Stress jetzt','Puls über deinem Ruhepuls und, wenn vorhanden, die HRV der letzten Minute.','Grobe Schätzung. Kaffee, Treppen und Wärme zählen mit',['kim2018']),
 ('Schlafdauer','7 bis 9 Stunden sind das Ziel, dein Bedarf steht im Profil.','Neuere Fitbits treffen die Gesamtdauer im Mittel gut. Schlafphasen sind grob: Leichtschlaf eher zu lang, Tiefschlaf zu kurz',['watson2015','sleepneed','haghayegh2019','schyvens2024','robbins2024']),
 ('Schlafrhythmus','Sleep Regularity Index: Wie oft bist du an zwei Tagen zur gleichen Uhrzeit im gleichen Zustand, 0 bis 100.','Aus Einschlaf- und Aufwachzeit, daher leicht vereinfacht',['phillips2017','windred2024','cribb2023']),
 ('Letzter Kaffee','Eine Tasse (107 mg) mindestens 8,8 Stunden vor dem Schlafen, starke Dosen (217 mg) 13 Stunden vorher. Gerechnet ab der Zeit, zu der du für deinen Schlafbedarf ins Bett solltest.','Mittelwert, manche vertragen mehr',['gardiner2023']),
 ('Alkohol und Erholung','Schon wenig Alkohol senkt die nächtliche Erholung um rund 9 Prozentpunkte, viel um 39. Auch der REM-Schlaf leidet.','Gemessen an rund 4.100 Menschen im Alltag',['pietila2018','gardiner2025']),
 ('Körpersignale','Ruhepuls, HRV, Atmung, Sauerstoff und Hauttemperatur gegen deinen eigenen Bereich. Auffällig ab 1,5 Standardabweichungen.','Kein Test auf Krankheiten',['mishra2020','radin2020','quer2020']),
 ('Atemübungen','Langsames Atmen mit rund 6 Zügen pro Minute hebt die HRV. Fünf Minuten zyklisches Seufzen am Tag besserten die Stimmung mehr als Meditation.','HRV-Effekt gut belegt, beim Seufzen eine Studie',['lehrer2014','laborde2022','zaccaro','balban']),
 ('Training am Abend','Abends trainieren ist in Ordnung, im Mittel war der Schlaf danach sogar etwas tiefer. Nur hartes Training, das höchstens eine Stunde vor dem Schlafen endet, kann ihn stören.','23 Studien mit gesunden Erwachsenen',['stutz2019']),
 ('Deine Muster','Die App vergleicht Tage mit und ohne ein Merkmal, ab vier Tagen auf jeder Seite und aus höchstens 120 Tagen. Wie leicht so ein Unterschied durch Zufall entsteht, prüft sie mit 2.000 zufälligen Verteilungen. „Deutlich“ heißt: Er hält auch, wenn man berücksichtigt, dass viele Merkmale gleichzeitig geprüft werden.','Zusammenhänge in deinen Daten, keine Beweise für Ursachen',[]),
 ('Morgen- und Abend-Check','Gesunde Gewohnheiten saßen im Mittel nach rund zwei Monaten, bei manchen schon nach Tagen, bei anderen erst nach fast einem Jahr. Morgens und selbst ausgesucht klappte es besser.','20 Studien mit 2.601 Menschen, viele mit Schwächen',['singh2024']),
]),
('Blut- und Plasmaspende',[
 ('Trinken nach der Spende','Am Spendetag steigt dein Trinkziel um die gespendete Menge: bei Plasma 650, 750 oder 850 ml je nach Gewicht, bei Vollblut 500 ml.','Das sind die Höchstmengen der Richtlinie Hämotherapie 2023, einschließlich Gerinnungshemmer. Kennst du deine genaue Menge, trag sie ein',[]),
 ('Eiweiß nach der Spende','Plasma enthält laut Europäischem Arzneibuch mindestens 50 g Eiweiß je Liter. So viel kommt zu deinem Ziel dazu, je zur Hälfte am Spendetag und am Tag danach.','Die Verteilung auf zwei Tage ist eine eigene Annahme. Wer über Monate sehr oft spendete, hatte im Versuch weniger Gesamteiweiß und Antikörper im Blut',['haugen2025','mortier2024']),
 ('Training nach einer Plasmaspende','Am Spendetag höchstens Belastung 10, am Tag danach 14, dann wieder normal.','Kleine Studie: zwei Stunden nach der Spende 11 % kürzer durchgehalten, nach zwei Tagen kein Unterschied. Regelmäßige Spenden änderten die Leistung nicht. Die Grenzen auf der Skala sind eine eigene Übersetzung',['hill2013','steele2026','mortier2024']),
 ('Training nach einer Blutspende','Am Spendetag höchstens Belastung 8, zwei Tage lang 10, bis Tag 7 höchstens 14.','In den ersten Tagen ist die VO₂max 6 bis 10 % niedriger. Bei Männern war sie nach 14 Tagen wieder da, bei Frauen dauert es länger',['vanremoortel2017','ziegler2015','hill2013','wachsmuth2024']),
 ('Eisen nach einer Blutspende','Mit einer Spende gehen 200 bis 250 mg Eisen verloren. Die App schlägt acht Wochen lang gute Quellen vor, wenn dein Eisen unter dem Ziel liegt.','Der Blutfarbstoff war bei Männern im Mittel nach 36 Tagen ersetzt, die Eisenspeicher brauchen ohne Tabletten oft über 24 Wochen',['pottgiesser2008','kiss2015','wachsmuth2024']),
 ('Wie oft spenden','Plasma: zwei spendefreie Tage dazwischen, höchstens 60 in 12 Monaten. Vollblut: in der Regel 12, mindestens 8 Wochen Pause, höchstens 6 (Männer) oder 4 (Frauen) in 12 Monaten.','Richtlinie Hämotherapie der Bundesärztekammer 2023. Dein Spendezentrum kann strenger sein',['haugen2025','mortier2024']),
]),
('Sauna',[
 ('Trinken nach der Sauna','Heiße, trockene Sauna: 16 ml je Minute, rund 240 ml pro Viertelstunde. Dampfbad, Sanarium und Infrarot: 8 ml je Minute. So viel kommt zu deinem Trinkziel dazu.','Gewogen: 0,72 kg weniger nach 3 × 15 Minuten bei 91 °C, 0,36 kg in der feuchten Sauna, 0,46 Liter pro Stunde im Infrarot. Einzelne schwitzen deutlich mehr. Das Sanarium rechne ich wie die feuchte Sauna (eigene Annahme)',['pilch2014','podstawski2019','reed2025']),
 ('Belastung in der Sauna','Das Herz arbeitet wie bei 60 bis 100 Watt auf dem Fahrrad. Jede Minute zählt mit 30 % deiner Herzfrequenzreserve, im Sanarium mit 20 %, im Infrarot mit 15 %. Aktive Minuten werden daraus nicht.','Abgeleitet aus gemessenen Pulsen, für Sanarium und Infrarot geschätzt',['ketelhut2019','podstawski2021','shoenfeld1976','atencio2025']),
 ('Kalorien in der Sauna','Keine extra. Der Energieumsatz stieg um 25 bis 33 %, das sind in 15 Minuten nicht einmal 10 kcal.','Zehn Männer, eine Woche lang täglich in der Sauna. Der Gewichtsverlust ist Wasser',['leppaluoto1986','pilch2014']),
 ('Sauna nach dem Training','15 Minuten nach dem Training brachten in 8 Wochen mehr VO₂max (+2,7) und 8 mmHg weniger Blutdruck als Training allein. Infrarot nach dem Krafttraining linderte den Muskelkater.','Kleine Versuche mit 47 und 16 Teilnehmern. Auf die HRV hatte regelmäßige Sauna keinen Einfluss, auf den Muskelaufbau auch nicht',['lee2022sauna','ahokas2023','ahokas2025','lee2025hrv']),
 ('Keine Sauna vor dem Wettkampf','Nach 3 × 8 Minuten bei 80 bis 85 °C waren Schwimmer am nächsten Morgen langsamer als ohne Sauna.','20 Leistungssportler',['skorski2020']),
 ('Sauna und Herz auf lange Sicht','Männer mit 4 bis 7 Saunatagen pro Woche starben in rund 21 Jahren seltener an Herz-Kreislauf-Krankheiten als Männer mit einem. Ins Körperalter rechnet die App das nicht ein.','Beobachtung aus Finnland, kein Beweis. Direkt nach der Sauna ist der Blutdruck niedriger, aber 8 Wochen Sauna änderten bei Herzpatienten nichts an den Gefäßen',['laukkanen2015','laukkanen2018','debray2023']),
 ('Sicher in die Sauna','8 bis 15 Minuten pro Gang, höchstens drei Gänge, dazwischen abkühlen. Nie mit Alkohol.','Dauer und Zahl der Gänge nach dem Deutschen Sauna-Bund. Alkohol erhöht das Risiko für Kreislaufkollaps und Herztod, kaltes Wasser zwischen den Gängen senkt Puls und Körpertemperatur',['hannuksela2001','owen2026']),
 ('Sauna und Kinderwunsch','Zwei Saunagänge pro Woche mit 15 Minuten bei 80 bis 90 °C verschlechterten nach 3 Monaten Zahl und Beweglichkeit der Spermien. Sechs Monate nach dem Ende war alles wieder wie vorher.','Zehn Männer',['garolla2013']),
 ('Wärme vor dem Schlafen','Ein warmes Bad oder eine warme Dusche 1 bis 2 Stunden vor dem Schlafen verkürzt das Einschlafen.','Metaanalyse zu Wasser bei 40 bis 42,5 °C. Für die Sauna selbst fehlen gute Daten',['haghayegh2019bad']),
]),
('Körperalter',[
 ('So wird gerechnet','Jeder Wert hat laut Studien ein bestimmtes Sterberisiko. Da sich das Risiko etwa alle 8 Jahre verdoppelt, lässt es sich in Jahre umrechnen: ln(Risiko) ÷ 0,085, höchstens ± 5 Jahre pro Wert.','Beobachtungsstudien, die Faktoren überschneiden sich. Unsicherheit: mehrere Jahre',[]),
 ('Ausdauer (VO₂max)','12 % weniger Risiko je 3,5 ml/kg/min, verglichen mit der Mitte deines Alters.','Armband-Schätzung liegt im Mittel 10–15 % zu hoch',['kodama','laukkanen2022','lang2024','friend2015','friend2022','rapp2018','doherty2024']),
 ('Ruhepuls','13 % mehr Risiko je 10 Schläge über 60.','Mittel aus zwei großen Metaanalysen',['zhang2016','aune2017']),
 ('Schritte','Das Risiko sinkt bis etwa 8.000–10.000 Schritte, ab 60 Jahren bis 6.000–8.000. Danach bringt mehr kaum noch etwas. Als Ziel gelten hier 8.000, ab 60 Jahren 7.000.','Armbänder zählen meist auf rund 10 % genau',['paluch2022','ding2025']),
 ('Moderate und intensive Bewegung','Mittel aus zwei Auswertungen mit zusammen über 700.000 Menschen. Gezählt wird dein Wochenschnitt aus bis zu 4 Wochen.','Selbst angegebene Bewegung in den Studien',['arem2015','lee2022']),
 ('Krafttraining','Bester Wert bei rund 40 Minuten pro Woche, darüber ist die Datenlage unsicher. Eine zweite Auswertung sieht ihn bei etwa 60 Minuten.','17 % weniger Risiko, in der zweiten Auswertung bis 27 %',['momma2022','shailendra2022']),
 ('Schlaf','6 % mehr Risiko je Stunde unter 7, 13 % je Stunde über 9. Regelmäßigkeit wiegt schwerer als die Dauer.','In der Studie steigt das Risiko schon über 7 Stunden. Weil 7–9 Stunden empfohlen sind und langer Schlaf oft eine Folge von Krankheit ist, zählt er hier erst ab 9',['yin2017','cappuccio2010','windred2024','cribb2023']),
 ('Körperbau','Mit gemessenem Körperfett zählt die Fettmasse je m² Körpergröße, sonst der BMI.','Der BMI erkennt keine Muskeln. Wer viel davon hat, misst besser das Körperfett',['gbmc2016','jayedi2022','kelly2009']),
 ('Nicht eingerechnet','Die HRV sagt das Sterberisiko in Studien ebenfalls voraus, die Messmethoden sind aber zu verschieden für eine ehrliche Umrechnung.','',['jarczok2022','nunan2010']),
]),
('Essen & Energie',[
 ('Grundumsatz','Mifflin-St Jeor aus Gewicht, Größe, Alter und Geschlecht.','Trifft häufiger auf 10 % genau als andere Formeln, einzelne Menschen weichen stärker ab',['mifflin','frankenfield']),
 ('Echter Verbrauch','Ab zehn Tagen Essen und fünf Gewichtswerten in vier Wochen: gegessene Kalorien minus Gewichtstrend × Energie pro Kilo.','Fehler wird angezeigt. Vergessene Einträge machen ihn zu niedrig',['hall2008','hall2011','sanghvi2015','lichtman1992']),
 ('Aktivität im Alltag','Faktor 1,4 bis 2,0 auf den Grundumsatz (DGE), nur bis dein echter Verbrauch feststeht.','Grob',['westerterp2013','ainsworth2024']),
 ('Eiweiß','0,8 g pro kg (DGE), bei Krafttraining 1,6 g. Mehr bringt im Mittel keinen weiteren Muskelzuwachs. Pro Mahlzeit etwa 0,4 g pro kg.','Gut belegt',['morton2018','nunes2022','schoenfeldmeal']),
 ('Ballaststoffe','30 g am Tag (DGE). In Studien hatten Menschen mit viel Ballaststoffen seltener Herzkrankheiten, Diabetes und Darmkrebs.','Belege mittel, Dosis-Wirkung deutlich',['reynoldsfib']),
 ('Foto-Erkennung','Die KI schätzt Bestandteile und Gramm, die Nährwerte kommen aus der Datenbank. Bei Vitamin D, Folat und Eisen lagen KI-Modelle im Vergleich oft daneben.','Kalorien im Mittel 30–40 % daneben, große Portionen werden eher unterschätzt. Mit der Küchenwaage wird es genauer',['sterling2026','mu2025','nakagawa2026','lawabni2026','llmfood']),
 ('Nahrungsergänzung','Präparate zählen mit den Mengen von der Packung bei den Nährstoffen mit. Ab den Obergrenzen der EFSA warnt die App. Bei Magnesium, Vitamin A und Folsäure zählt dafür nur, was aus Präparaten (oder Leber) kommt.','Die Obergrenzen gelten für gesunde Erwachsene und auf Dauer, nicht für einen einzelnen Tag',['efsavd','efsab6','efsave','efsafe','efsava','efsafol','efsaca']),
 ('Kreatin','3 bis 5 g am Tag, zusammen mit Krafttraining.','Im Mittel rund 1 kg mehr Magermasse als mit Training allein, dazu etwas mehr Kraft',['desai2024','wang2026']),
 ('Trinken','DGE-Richtwert nach Gewicht, dazu 0,6 Liter je Stunde Training.','Richtwert, Durst und Hitze gehen vor',['sawka2007']),
]),
('Körper & Abnehmen',[
 ('Körperfett per Maßband','US-Navy-Formel aus Taille, Hals (und Hüfte) und Größe.','Etwa ± 4 Prozentpunkte. Schlanke werden eher zu hoch, Beleibte zu niedrig geschätzt',['potter2022']),
 ('Körperfett nur mit Taille','Relative Fat Mass: 64 − 20 × Größe ÷ Taille, Frauen 76.','Etwa ± 4 Prozentpunkte, bei Schlanken ungenauer',['woolcott2018']),
 ('Taille zu Größe','Unter 0,5 bleiben: Das sagt Herz- und Stoffwechselrisiken besser voraus als der BMI.','Gut belegt',['ashwell2012b']),
 ('Körper-Scan per Foto','Die KI nennt einen Bereich in Prozent, keine genaue Zahl. Eine Messung mit dem Maßband oder per DXA geht immer vor.','Spezielle Foto-Apps lagen im Test im Schnitt 1–2 Punkte unter der DXA-Messung, bei Einzelnen deutlich weiter weg. Allgemeine KI ist dafür noch nicht geprüft',['encarnacao2026']),
 ('FFMI','Magermasse ÷ Größe². Mittelwerte Erwachsener: Männer 18,9, Frauen 15,4.','So genau wie das gemessene Körperfett',['schutz2002','kouri1995']),
 ('Tempo beim Abnehmen','Höchstens rund 0,7 % des Gewichts pro Woche und 500 kcal am Tag. Langsames Abnehmen baute im Versuch sogar Muskeln auf.','Kleine Studie mit Sportlern',['garthe2011','helms2014']),
 ('Zieltermin','Zielgewicht bei gleicher Magermasse, geteilt durch deinen Trend der letzten drei Wochen. Er erscheint nur, wenn der Trend klar nach unten zeigt.','Grobe Vorhersage: Meist wird das Abnehmen mit der Zeit langsamer',['garthe2011']),
 ('Schlaf beim Abnehmen','Zehn Menschen machten zweimal 14 Tage Diät: Mit 8,5 Stunden im Bett verloren sie 1,4 kg Fett, mit 5,5 Stunden nur 0,6 kg, dafür mehr Magermasse. Eine Stunde weniger Schlaf an fünf Nächten pro Woche senkte in einer zweiten Studie den Fettanteil am verlorenen Gewicht.','Zwei kleine Studien',['nedeltcheva2010','wang2018schlaf']),
 ('Regelmäßig wiegen','Als Teil eines Programms brachte es 1,7 kg mehr Verlust, allein war kein sicherer Effekt zu sehen. Täglich oder wöchentlich machte keinen Unterschied.','Metaanalysen, Belege mittel',['madigan2015','zheng2015wiegen','patel2021']),
 ('Untergrenzen','Ziele unter 10 % (Männer) und 18 % (Frauen) rechnet die App nicht. Das ist eine vorsichtige eigene Annahme: Zu wenig Energie schadet Hormonen, Knochen und Immunsystem.','',['mountjoy2023','gallagher2000']),
]),
('Haut',[
 ('Sonnenschutz','Tägliches Eincremen: 24 % weniger Hautalterung nach 4,5 Jahren als beim Eincremen nach Lust und Laune.','Große randomisierte Studie aus Australien',['hughes2013']),
 ('Sonnenschutz auf der Piste','199 Menschen trugen einen Skitag lang in Vail (Colorado) auf der einen Gesichtshälfte LSF 50+, auf der anderen LSF 100+. Mehr Sonnenbrand gab es bei 55 % auf der Seite mit LSF 50+, bei 5 % auf der anderen. Darum: hohen Schutz nehmen, dick auftragen, nachcremen.','Ein einzelner Tag, Hersteller geprüft',['williams2018','petersen2014']),
 ('Dein Hautplan','Ziele aus dem Gesichts-Scan oder von dir gewählt, dazu deine Produkte. Retinoid oder Säure an zwei, später drei Abenden, nie beides am selben Abend und nie an zwei Abenden nacheinander. Mit deutlicher Trockenheit oder Rötung macht der Plan Pause.','Der Wechsel ist ein Erfahrungswert, eine Studie dazu habe ich nicht gefunden',['reynolds2024']),
 ('Pickel und Mitesser','Stark empfohlen: Benzoylperoxid, Retinoide wie Adapalen. Bedingt empfohlen: Salicylsäure, Azelainsäure. Benzoylperoxid wirkte wahrscheinlich etwas besser als Azelainsäure.','Leitlinie der US-Hautärzte 2024, Cochrane-Übersichten',['reynolds2024','yang2020bpo','liu2020akne']),
 ('Azelainsäure','Gegen Rötungen bei Rosazea, Pickel und dunkle Flecken besser als eine Creme ohne Wirkstoff.','43 randomisierte Studien, meist mit 15 bis 20 %. Die Auswertung bezahlte ein Anbieter solcher Cremes',['king2023']),
 ('Retinol und Retinal','Frei verkäufliches Retinol: Vier von neun Studien fanden keinen Unterschied zur Creme ohne Wirkstoff, die anderen fünf hatten grobe Mängel. Retinal besserte in einer kleinen Studie die Hautstruktur, aber ohne Vergleichscreme.','Belege gering',['spierings2021','kafi2007','kwon2018']),
 ('Niacinamid','Hellere Flecken, weniger Rötung, etwas weniger Talg.','Kleinere Studien, an denen ein Hersteller beteiligt war',['hakozaki2002','bissett2005','draelos2006']),
 ('Pickelmale','Sie verblassen meist langsam. Mit Cremes waren sie bei 5 von 100 ganz weg und bei 72 von 100 teilweise.','41 Studien mit 877 Menschen, meist klein',['kashetsky2024']),
 ('Vitamin C und Feuchtigkeit','Vitamin C: sieben kleine Studien mit 139 Menschen, die Haut wurde glatter und heller. Glycerin und Ceramide stärken die Hautbarriere. Neben einer Aknebehandlung half eine Creme mit Ceramiden und Niacinamid mehr als eine einfache.','Belege gering bis mittel',['correia2023','alniaimi2017','purnamawati2017','tempark2024']),
 ('Essen und Pickel','Junge Menschen, die Milchprodukte aßen, hatten eine 25 % höhere Chance auf Akne (78.529 Teilnehmende). Mit wenig schnellen Kohlenhydraten gingen Pickel in zwölf Wochen doppelt so stark zurück (43 junge Männer). Zu Whey gibt es nur einzelne Hinweise.','Beobachtungen und eine kleine Studie, kein Beweis für jeden',['juhl2018','smith2007','dalloglio2021','vasconcelos2021']),
 ('Schlaf und Haut','Wer gut schlief, dessen Hautbarriere erholte sich 30 % besser, und Rötungen nach UV-Licht gingen schneller weg.','60 Frauen, Vergleich guter und schlechter Schläferinnen',['oyetakin2015']),
 ('Sauna und Haut','Wer regelmäßig in die Sauna ging, hatte eine stabilere Hautbarriere, mehr Feuchtigkeit und weniger Talg auf der Stirn.','41 gesunde Menschen, Vergleich zweier Gruppen',['kowatzki2008']),
 ('Haut-Index','100 minus die Summe der sichtbaren Stufen. Eigene Skala zum Vergleich mit dir selbst, keine Diagnose.','Hängt stark von Licht und Kamera ab. Im Test nannte ein KI-Modell bei 93 % der Fotos Akne oder Rosazea richtig, die genaue Form nur bei gut der Hälfte',['boostani2025']),
]),
('Leons Tipps im Studien-Check',[
 ('Jeden Tag Sonnenschutz','Wer sich täglich eincremte, dessen Haut war nach viereinhalb Jahren 24 % weniger gealtert als in der Gruppe, die es nur ab und zu tat.','Bestätigt: große randomisierte Studie',['hughes2013']),
 ('Viel davon, rund eine Fingerlänge fürs Gesicht','Getestet wird der Lichtschutzfaktor mit 2 mg Creme je Quadratzentimeter. Im Alltag landen nur etwa 0,4 bis 1 mg auf der Haut, der Schutz ist dann viel kleiner als auf der Tube.','Bestätigt: die meisten nehmen zu wenig',['petersen2014','ouyang2012']),
 ('Azelainsäure, sein Favorit','Gegen Rötungen bei Rosazea, Pickel und dunkle Flecken besser als eine Creme ohne Wirkstoff. Geprüft wurden meist 15 bis 20 %, in Kosmetik stecken oft nur 10 %. Gegen Falten gibt es keine Studie.','Bestätigt: 43 Studien, ausgewertet von einem Anbieter solcher Cremes',['king2023','liu2020akne']),
 ('Cremes löschen keine Falten','Frei verkäufliches Retinol zeigte in neun Studien kaum einen verlässlichen Nutzen. Sonnenschutz beugt vor.','Bestätigt',['spierings2021','hughes2013']),
 ('Pickel nicht ausdrücken','Herumdrücken gehört zu den vier Merkmalen, mit denen Hautärzte das Risiko für Aknenarben abschätzen. Die anderen: wie stark, wie lange und Narben in der Familie.','Bestätigt',['tan2017']),
 ('Im Winter reichhaltiger cremen','Kälte und trockene Luft schwächen die Hautbarriere, die Haut reagiert dann auch schneller gereizt.','Bestätigt',['engebretsen2016','purnamawati2017']),
 ('Duft und ätherische Öle können reizen','Etwa 2 von 100 Erwachsenen haben eine Duftstoff-Allergie. In Hautkliniken reagierten 8 von 100 gezielt getesteten Patienten auf mindestens ein ätherisches Öl.','Bestätigt: wichtig vor allem bei empfindlicher Haut',['diepgen2015','geier2022']),
 ('Niacinamid jeden Tag','Mit 2 bis 5 % wurden Flecken heller, Rötungen schwächer, und die Haut fettete etwas weniger.','Teils: kleine Studien mit Beteiligung eines Herstellers',['hakozaki2002','bissett2005','draelos2006']),
 ('Salicylsäure (BHA) gegen Mitesser','Die US-Leitlinie empfiehlt sie bedingt. Die Cochrane-Übersicht fand nur wenige kleine Studien von niedriger Qualität.','Teils',['reynolds2024','liu2020akne']),
 ('Glykolsäure (AHA) mit 5 bis 10 %','120 Menschen mit leichter Akne: Eine Creme mit 10 % war nach 45 Tagen besser als dieselbe ohne Wirkstoff.','Teils: eine Studie mit dem Produkt eines Herstellers',['abels2011']),
 ('Vitamin C am Morgen','Die Haut wurde glatter und heller. Welche Menge am besten wirkt, ist offen.','Teils: sieben kleine Studien',['correia2023']),
 ('Mild reinigen, nicht rubbeln','Bei Männern mit Akne besserten sich Mitesser mit zweimal Waschen am Tag, mit einmal Waschen wurden die Pickel mehr. Zwischen den Gruppen war der Unterschied aber nicht eindeutig.','Teils: kleine Studie',['choi2006']),
 ('Pickelmale gehen von allein, Cremes helfen nach','Mit Cremes waren sie bei 5 von 100 ganz weg und bei 72 von 100 teilweise.','Teils: ganz weg gehen sie selten schnell',['kashetsky2024']),
 ('Poren kann man nicht kleiner machen','Eine Übersicht von 19 Studien sieht das milder: Behandlungen wie Laser und Medikamente machten Poren kleiner und weniger, am besten mehrere zusammen.','Teils: etwas zu streng',['poren2023']),
 ('Retinol oder Retinal am Abend','Für Retinol gibt es kaum verlässliche Belege. Retinal glättete die Haut in einer Studie mit 40 Frauen, aber ohne Vergleichscreme. Stark belegt ist nur Adapalen gegen Akne, das verschreibt die Hautärztin.','Schwach belegt',['spierings2021','kwon2018','reynolds2024']),
 ('Wirkstoffe nur an zwei bis drei Abenden','Eine Studie zu diesem Wechsel habe ich nicht gefunden, er soll die Haut schonen. Dass sie auch mehr verträgt, zeigt ein Versuch: 0,1 % Retinal mit 6 % Glykolsäure besserte Akne deutlich öfter als die Creme ohne Wirkstoff und wurde gut vertragen.','Erfahrung: kein direkter Beleg',['poli2005']),
 ('Pickel am Rücken: Duschgel mit Benzoylperoxid','Ein Waschgel mit 8 %, das nach 20 Sekunden abgespült wurde, senkte die Aknebakterien am Rücken nicht. Ein Schaum mit 9,8 %, der zwei Minuten drauf blieb, schon.','Besser anders: zwei Minuten einwirken lassen',['leyden2010','leyden2012']),
]),
('Zähne',[
 ('Fluorid','Zahnpasta mit 1000–1500 ppm Fluorid schützt vor Karies. Ausspucken, nicht nachspülen.','Gut belegt, bei Erwachsenen mittel',['walsh2019']),
 ('Elektrische Zahnbürste','21 % weniger Belag und 11 % weniger Zahnfleischentzündung nach drei Monaten.','Belege mittel, praktische Bedeutung unklar',['yaacob2014']),
 ('Zwischenräume','Bürstchen und Zahnseide senken Zahnfleischentzündung womöglich etwas.','Belege gering bis sehr gering',['worthington2019']),
 ('Zahnfarbe vom Foto','Die KI ordnet deine Zahnfarbe einer der 16 VITA-Stufen zu.','ChatGPT und Gemini trafen die gemessene Farbe im Test auch bei Studiolicht nicht genau. Taugt nur für den Vergleich mit dir selbst',['haberal2026']),
 ('Aufhellen','Schienen mit Peroxid wirken in kurzen Studien besser als ein Scheinmittel.','Belege gering. Zähne werden oft vorübergehend empfindlich',['eachempati2018']),
 ('Aktivkohle','Nutzen und Sicherheit sind nicht ausreichend belegt.','',['brooks2017']),
]),
]
used=[];out=[]
for g,ts in T:
    o=[]
    for t,how,acc,refs in ts:
        for r in refs:
            assert r in db,('fehlt',r)
            if r not in used: used.append(r)
        o.append([t,how,acc,[used.index(r) for r in refs]])
    out.append([g,o])
def au(r):
    a=r['au'];f=a[0]
    if f=='Consensus Conference Panel': f='Watson'
    if f=='American College of Sports Medicine': f='Sawka'
    if f.startswith('EFSA Panel'): return 'EFSA'
    return f+(' u. a.' if len(a)>2 else ' & '+a[1] if len(a)==2 else '')
R=[[au(db[k]),int(db[k]['yr']),db[k]['jo'],db[k]['doi'] or 'pmid:'+db[k]['pmid'],db[k]['ti'].rstrip('.')] for k in used]
json.dump({'g':out,'r':R},open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'studies.json'),'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(used),'Studien',sum(len(t) for _,t in T),'Themen');print('unbenutzt:',[k for k in db if k not in used])
for x in R[:6]: print(x)

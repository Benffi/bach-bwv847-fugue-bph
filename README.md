# Johann Sebastian Bach · Fuge c-Moll BWV 847.2

Lokale Wiederholung der CAMAT Lecture 3 für die dreistimmige zweite Fuge aus dem Wohltemperierten Klavier I. Der Ausschnitt umfasst ausschließlich die Fuge.

## Quellen

- [Humdrum/Kern](https://raw.githubusercontent.com/humdrum-tools/bach-wtc-fugues/master/kern/wtc1f02.krn), kodiert von David Huron, mit Bearbeitungen von Craig Stuart Sapp. Die Metadaten nennen die Bach-Gesellschaft-Ausgabe als Vorlage und enthalten `Copyright 1994, David Huron` sowie `Rights to all derivative electronic formats reserved.` Eine Freigabe zur Weitergabe dieser Kodierung oder der daraus erzeugten MEI ist nicht belegt.
- [IMSLP 02207](https://imslp.org/wiki/Special:ImagefromIndex/02207), Bach-Gesellschaft Ausgabe, Band 14, hrsg. Franz Kroll, Leipzig, Breitkopf und Härtel 1866, Platte B.W. XIV. IMSLP kennzeichnet den Scan als Public Domain. [PDF](https://s9.imslp.org/files/imglnks/usimg/5/52/IMSLP02207-BWV0847.pdf). Die vierseitige Vorlage liegt als lokale Referenz unter `sources/imslp-02207-bga.pdf`. Der Fugen-Ausschnitt `sources/bwv847-fugue.pdf` enthält PDF-Seiten 3–4, gedruckte Seiten 8–9.
- [Bach digital](https://www.bach-digital.de/receive/BachDigitalWork_work_00000988) führt die Werknummern BWV 847.2 (BWV³) und BWV 847 (BWV²) und nennt unter den Originalquellen D-B Mus.ms. Bach P 415.
- [CAMAT-Seminar](https://egorpol.github.io/camat_lectures/). Für die Umsetzung dienten die vier lokal vorliegenden Grieg-Notebooks.

## Die vier Blöcke

| Grieg-Notebook | Verarbeitung für Bach |
| --- | --- |
| Linking | Verovio importiert die Kern-Datei. PyMuPDF rendert den Fugen-Ausschnitt. CAMAT prüft die Systemfolge, ordnet gemessene Boxen den Takten zu, zeichnet Kontrollbilder und schreibt Zonen, Taktlinks sowie Seiten- und Systembrüche. |
| Editing | Der MEI-Header behält den Herkunfts- und Rechtevermerk der Konvertierung und enthält anklickbare Quellenangaben. CAMAT normalisiert Verovios Ausgabe auf MEI 5.1. Die Ergebnisse der Kollation sind im Prüfprotokoll und als Taktkommentare in der MEI erfasst. |
| Repository | Privates Repository unter `Benffi/bach-bwv847-fugue-bph`. Der Viewer wird aus der verlinkten MEI und den Faksimileseiten gebaut. |
| Live Page | CAMAT baut den Viewer in `_site` mit Faksimile, digitalem Notentext und direkten Takt-URLs. |

Die vier Bach-Notebooks führen durch diese Blöcke. Der lokale Build lässt sich mit `python build.py` reproduzieren (Abhängigkeiten in `requirements.txt`). Er erzeugt die Arbeitsdateien neu. `inputs/settings.json` enthält Prüfsummen und die Seitentabelle. Die Boxen wurden an den gerenderten Taktstrichen und den sichtbaren Notationsgrenzen gemessen. `edition/overlays` zeigt alle Zuordnungen.

## Prüfstand

- Der Druck trägt den Kopftitel *Fuga II. a 3*. Die Systemfolge umfasst Takte 1–15 auf S. 8 und 16–31 auf S. 9. Der referenzierte Druck und der Scan nennen dieselbe Ausgabe. CAMAT ordnet 31 Takten 31 Zonen auf zwei Seiten zu. Die Kontrollbilder zeigen die Positionen über dem Originalscan.
- CAMAT meldete für Eingabe und verlinkte Fassung keine Befunde. Relax NG, Schematron, XML-Verweise, Ressourcen, Eingabe-Hashes, Verovio-Rendering und der CAMAT-Parser bestanden. Der vollständige Lauf liegt lokal unter `edition/validation-final/run.json`. Die optionale Netzwerk-Bildprüfung war deaktiviert, da der Viewer lokale Bilddateien verwendet.
- Ein Build aus dem Git-Bestand war erfolgreich. Chrome öffnete Takt 16 über den Direktlink, zeigte Druckseite 9 und wählte nach einem Klick auf die zweite Zone Takt 17. Ein Klick auf den Kommentar zur Stimmverteilung sprang auf Druckseite 8 und markierte Takt 13.
- Die [Kollation aller zehn Systeme](edition/reviews/kollation.md) ergab im visuellen Vergleich keine sicher identifizierte Abweichung im klingenden Notentext. Die Hinweise zu Taktzeichen, MIDI-Tempo und Stimmverteilung erscheinen im Viewer. Das unabhängige Peer-Review beider Seiten bleibt offen.

## GitHub Pages

Die Website ist lokal unter `http://127.0.0.1:8473/` verfügbar, solange der lokale Server läuft. Der GitHub-Actions-Workflow **Live Page** ist für einen manuellen Start eingerichtet.

Für eine zugriffsbeschränkte Veröffentlichung muss das Repository zu einer GitHub-Enterprise-Cloud-Organisation mit privaten Pages gehören. Dort in **Settings → Pages** die Quelle **GitHub Actions** und die Sichtbarkeit **Private** einstellen. Danach in **Actions → Live Page → Run workflow** den Build und das Deployment starten. Die URL steht im Deployment. Wenn keine private Pages-Sichtbarkeit angeboten wird, bleibt die lokale Vorschau verfügbar. [GitHub-Dokumentation](https://docs.github.com/en/enterprise-cloud@latest/pages/getting-started-with-github-pages/about-privately-published-github-pages-sites)

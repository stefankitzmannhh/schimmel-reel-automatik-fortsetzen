# schimmel-reel-automatik-fortsetzen

Baut täglich ein Schimmel-Reel für TikTok: Text, Stimme (ElevenLabs), Clips (Pixabay), Untertitel, Einplanen über Publer.

## Ablauf für ein neues Reel

1. `woche/<nr>/spec.json` schreiben (Vorlage: ein vorhandenes Reel). `auswahl/texte.py` zeigt, wie mehrere auf einmal entstehen.
2. `python3 engine/vertonen.py <nr> ...` erzeugt Stimme und Wortzeiten.
3. `python3 engine/pixabay_auswahl.py <bogen.jpg> "suche" ...` zeigt Clips mit ID. Passende IDs je Szene unter `clips` eintragen. Immer nur einen Aufruf gleichzeitig, sonst sperrt Pixabay.
4. `engine/woche_bauen.sh <nr> ...` baut die Filme und je einen Kontrollbogen `sheet.png`. Den immer ansehen.
5. `python3 engine/post_reel.py <film.mp4> <caption.txt> <JJJJ-MM-TTTHH:MM>` plant für TikTok ein (Berliner Zeit, KI-Kennzeichnung an).

`engine/video_tauschen.py <post_id> <film.mp4>` ersetzt das Video eines schon geplanten Beitrags.

Alle Befehle aus dem Hauptordner starten. Was schon gelaufen und was eingeplant ist, steht in `reels_status.json`.

## Zugänge

Im Repo liegen keine Schlüssel. Gebraucht werden `PIXABAY_KEY` als Umgebungsvariable sowie die Zugänge zu ElevenLabs und Publer als Netzwerk-Geheimnis der Umgebung.

## Nicht im Repo

Filme, Clips, Tonspuren und Vorschaubilder. Die fertigen Filme und Tonspuren liegen im Drive-Ordner „Reels Schimmel & Sicherheit“.

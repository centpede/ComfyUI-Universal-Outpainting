# Universal Outpainting für ComfyUI

**Version 1.0.0 · 1920 × 1080 Pixel · GPL-3.0-only** · [English](../README.md)

Mit diesem Workflow lässt sich ein Hochformat seitlich erweitern, ein Panorama um Himmel und Boden ergänzen oder Raum für eine angeschnittene Person schaffen. Die sechs Nodes arbeiten lokal. Die Bildanalyse über Ollama ist optional. Das Ergebnis hat immer das Format 16:9.

## Vom Hochformat zum Breitbild

![Links der enge Bildausschnitt eines Hundes auf dem Bett, rechts die erweiterte Szene mit beiden Vorderpfoten, Schwanz und Bett.](../examples/dog/comparison.webp)

[Vorher · Originalfoto](../examples/dog/before.webp) · [Nachher · Mit KI auf 16:9 erweitert](../examples/dog/after.webp)

## Voraussetzungen und Installation

Benötigt werden eine funktionierende ComfyUI-Umgebung mit Python ab 3.10, PyTorch, NumPy und Pillow ab 9.1 sowie die eingebauten Nodes ModelPatchLoader, ZImageFunControlnet und ModelSamplingAuraFlow. ComfyUI selbst kann eine neuere Python-Version verlangen.

Die bisherige Entwicklung fand unter Windows 11 mit einer NVIDIA RTX 4000 Ada Generation Laptop GPU, 12 GB VRAM und 64 GB RAM statt. Diese Konfiguration dient zur Orientierung. Der tatsächliche Speicherbedarf hängt unter anderem von Modellpräzision und Speicherauslagerung ab. Linux ist bei der Pfadverarbeitung berücksichtigt, ein praktischer Linux-Test steht aus.

1. **Git** · Im ComfyUI-Unterordner `custom_nodes` den Befehl `git clone https://github.com/centpede/ComfyUI-Universal-Outpainting.git` ausführen.
2. **Alternativ ZIP** · Das Archiv entpacken. Den Projektordner unter `custom_nodes/ComfyUI-Universal-Outpainting` ablegen. Direkt darin müssen `__init__.py` und `core` liegen. Nur eine Kopie installieren.
3. **Python** · Im Projektordner mit dem ComfyUI-Interpreter `python -c "import torch, numpy, PIL"` ausführen. Bei fehlendem NumPy oder Pillow dort `python -m pip install -r requirements.txt` verwenden. Das vorhandene PyTorch beibehalten.
4. **Start** · Bei Verwendung von `--disable-all-custom-nodes` den Ordnernamen an die bestehende Liste hinter `--whitelist-custom-nodes` anhängen. Vorhandene Einträge beibehalten. Nach der Modelleinrichtung ComfyUI neu starten und die Oberfläche neu laden.

## Modelle einrichten

Alle vier Dateien müssen für die Validierung des mitgelieferten Workflows auswählbar sein. Pfade gelten ab dem ComfyUI-Hauptordner. Bei abweichenden Modellpfaden die Dateien in den jeweiligen Loadern neu auswählen.

| Datei | Ordner | Aufgabe |
| --- | --- | --- |
| `z_image_turbo_bf16.safetensors` | `models/diffusion_models/` | Bildgenerierung |
| `qwen_3_4b.safetensors` | `models/text_encoders/` | Textencoder mit Typ lumina2, auch ohne Vision erforderlich |
| `ae.safetensors` | `models/vae/` | Umwandlung zwischen Bild und latentem Raum |
| `Z-Image-Turbo-Fun-Controlnet-Union-2.1-lite-2601-8steps.safetensors` | `models/model_patches/` | Steuerung anhand von Bild und Maske |

[Downloadquellen und Lizenzangaben](MODELS.md) sind für jede Datei und beide Vision-Modelle aufgeführt. Die jeweiligen Anbieter nennen Apache-2.0. Gleichnamige Dateien können unterschiedliche Herkunft haben. Es werden keine Gewichte mitgeliefert.

### Optionale lokale Bildanalyse

Ollama mit Unterstützung für Bilder und strukturierte Antworten verwenden. Mit `ollama pull qwen3.5:4b` das voreingestellte Modell oder mit `ollama pull qwen3.5:9b` die Alternative beziehen. `ollama list` zeigt installierte Modelle. Bei Bedarf die App starten oder `ollama serve` ausführen. Die erstmalige Beschaffung erfordert Netzwerkzugriff. **No Vision** funktioniert ohne Ollama.

## Erster Durchlauf

Die [Workflow-Datei](../workflows/Universal_Outpainting_16x9.json) auf die Arbeitsfläche ziehen. Unter **01** ein eigenes quadratisches Foto auswählen. Unter **02** zunächst **Original** und **No Vision** einstellen. Als Anweisung eignet sich beispielsweise *Continue the garden path and match the soft afternoon light.* In **03** die vier Loader prüfen. Auf **Run** klicken.

**04** ergänzt den Nahbereich und gegebenenfalls fehlende Körperteile. **05** erweitert die Umgebung, wenn der erste Durchgang die Fläche noch nicht ausfüllt. **06** bearbeitet Übergänge und erkannte Defekte. **07** blendet die skalierte Vorlage mit weichen Masken ein und setzt vollständig geschützte Pixel exakt zurück. **08** speichert unter dem Präfix `output/UniversalOutpainting/Result_16x9`. **09** zeigt Masken, Messwerte und verwendete Prompts.

## Betriebsarten

| Outpainting Mode | Wirkung |
| --- | --- |
| Original | Standard. Passt das Bild proportional ein. Auf Wunsch bis zu 25 % Platz je erkannter Schnittkante. Ohne erkannte Kante entsteht kein zusätzlicher Rand. |
| Automatic | Ignoriert den Platzregler. Reserviert unten Platz, wenn Vision eine bekannte Schnitthöhe an der Unterkante erkennt. Ohne Vision normale Einpassung. |
| Full Body | Für eine stehende Person mit sichtbarem Kopf. Verwendet den manuellen Prozentwert. Bei null gilt die Schätzung oder ersatzweise 50 %, auch bei vollständig sichtbarer Person. |
| Manual | Reserviert den eingestellten Anteil unten ohne besondere Ganzkörperanweisung. Null bedeutet keine Reserve. Hilfreich für Objekte und Vordergrund. |

Schätzwerte nach Schnitthöhe sind Kopf 70 %, Brust 62 %, Taille 50 %, Hüfte 43 %, Oberschenkel 35 %, Knie 27 %, Wade 17 %, Knöchel 9 % und angeschnittene Füße 6 %. Mit Reserve steht die Vorlage oben. Bei sehr breiten Bildern kann unten mehr Platz bleiben. Die erste Stufe umfasst dann den gesamten Boden. Spätere Stufen schützen die ergänzte untere Bildregion.

## Eingaben und Standardwerte

- **Image** erwartet ein einzelnes RGB-Bild mit mindestens acht Pixeln je Seite. Beim ersten Öffnen ist kein privates Beispiel ausgewählt.
- **Vision Model** ist auf `qwen3.5:4b` voreingestellt. Alternativ sind `qwen3.5:9b` und **No Vision** verfügbar. Ohne Vision entfallen Motivrahmen und automatische Körperanalyse. Die geometrische Ergänzung von Schnittkanten benötigt einen geschätzten Motivrahmen.
- **Detect White Corners** sucht mit **Detect** nach gleichmäßig hellen Rechtecken in den Ecken mit scharfen Innenkanten. **Keep** erhält gewollte weiße Flächen.
- **Additional Space (%)** erlaubt ganze Zahlen von 0 bis 70. Standard ist 0. Die Auswertung hängt vom Modus ab.
- **Aspect Ratio Tolerance (%)** reicht von 0 bis 1 in 0,1er-Schritten. Standard ist 1. Bei passendem Bild ohne erkannte Löcher oder erforderliche Ränder skaliert der Workflow direkt oder beschneidet mittig. Die Nahtsuche und die Sampler entfallen. Null erlaubt diesen Weg nur bei exaktem 16:9. Automatic kann vorher Vision benötigen.
- **Additional Instructions** bleibt normalerweise leer. Der Text ergänzt den ersten Prompt und ohne untere Reserve auch die Hintergrund- und Korrekturprompts. Für ein Porträt etwa *Continue the dark trousers and shoes on the same wooden floor.*
- **Seam Detection** sucht mit **Automatic** nach schmalen horizontalen und vertikalen Kontrastbändern am Rand. **Off** schaltet die Suche in der Vorlage ab. Die Maskierung neuer Übergänge bleibt aktiv.
- **Save Diagnostic Report** ist unter **09** standardmäßig aus. Aktiviert schreibt die Node beim Ausführen eine neue UTF-8-Textdatei mit den Beschreibungen.

Die drei festen Seeds 537155, 882572 und 340267 bestimmen das Ausgangsrauschen. Für Vergleiche auf **fixed** lassen. Pro Durchgang gelten 8 Schritte, CFG 1 für die Textführung, Sampler `res_multistep`, Zeitplan `simple` und Bearbeitungsstärke Denoise 1 / 1 / 0,55. Der Sampling-Shift ist 3. ControlNet wirkt mit Stärke 1 von 0 bis 1. Unterschiedliche Modelle, Software und Hardware können trotz gleicher Seeds zu Abweichungen führen.

## Diagnose und Datenschutz

Weiß markiert die generierten Bereiche, Schwarz die geschützten. Die Vorschau zeigt harte Samplermasken. Die Endmontage nutzt zusätzlich weiche Übergänge. **Skipped** markiert entfallene Durchgänge, **Cached** einen Messwert mit anderer Auftragskennung, **last measurement** einen Wert ohne sichere Cache-Zuordnung. Die Vision-Zeit umfasst die Anfrage inklusive Modellladen. Die Samplerzeiten enthalten weder CLIP noch VAE oder Dateiausgabe. Sie ergeben keine Gesamtlaufzeit.

Mit Vision sendet die Erweiterung eine PNG-Vorschau mit maximal 1024 Pixeln je Seite und eine feste Anweisung ausschließlich an `http://127.0.0.1:11434/api/chat`. Antworten werden strukturell geprüft und als Daten behandelt. `keep_alive=0` fordert das Entladen an. Ohne Vision gibt es keine Netzwerkanfrage der Erweiterung. Kein automatischer Download, keine Telemetrie und keine automatische Installation.

Optionale Berichte liegen unter `UniversalOutpainting/Diagnostics/` im konfigurierten Ausgabeordner. Sie enthalten Bildbeschreibungen und Prompts. Alte Dateien bei Bedarf selbst löschen. Auch bei abgeschalteten Berichten können Vorschau, Verlauf, temporäre Bilder, lokale Dienstprotokolle und PNG-Metadaten Informationen enthalten. Vor Weitergabe prüfen.

## Fehler und Grenzen

- **Fehlende Nodes oder Modelle** · Ordnerstruktur, Startprotokoll, Freigabeliste und Dateinamen prüfen. Loader nach einem Neustart neu auswählen.
- **Ollama nicht erreichbar oder ungültige Antwort** · Dienst, Modelltag und Bildunterstützung prüfen oder No Vision wählen. Bei unbrauchbarer Antwort bricht die Analyse mit einer Meldung ab.
- **Speicher reicht nicht** · Andere Lasten reduzieren, No Vision wählen und Speicheroptionen des Hosts prüfen.
- **Keine Erweiterung** · Toleranz und reservierten Platz prüfen. Zum Test Manual mit 15 % verwenden.
- **Falsche Kanten** · Keep oder Off testen. Bei sichtbaren Übergängen Masken ansehen und einen anderen Seed für die betroffene Stufe probieren.

Fehlende Inhalte entstehen generativ. Unbekannte Details lassen sich nicht exakt rekonstruieren. Anatomie und Schrift können fehlerhaft sein. Die automatische Motivschätzung kann scheitern. Sichtbare Übergänge sind möglich. Ergebnisse in voller Größe kontrollieren.

## Lizenz und Entfernung

Der eigene Code steht unter [GPL-3.0-only](../LICENSE). Für ComfyUI, PyTorch, NumPy, Pillow, Ollama und die Modelle gelten die jeweiligen [Drittbedingungen](../THIRD_PARTY_NOTICES.md). Zum Entfernen ComfyUI beenden und nur den Projektordner sowie dessen Freigabeeintrag entfernen. Gemeinsam genutzte Modelle behalten.

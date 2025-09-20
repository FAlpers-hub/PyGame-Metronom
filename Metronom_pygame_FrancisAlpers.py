"""Datei Doc-String:
Dieses Skript enthält alle Elemente eines voll lauffähigen Metronoms. Die Basisannahme ist die Umrechnung des Tempos
des Metronoms in FPS (Frames per second). Das Skript erstellt mit dem Modul pygame eine graphische Benutzeroberfläche (GUI),
die wesentliche grafische Darstellungen und eine Möglichkeit der Anpassung des Tempos über die Pfeiltasten enthält.
Die Benutzeroberfläche aktualisiert sich in der Häufigkeit der aus den BPM (Beats per minute) berechneten FPS und erzeugt
bei jeder Aktualisierung einen Ton. Das Programm baut im Wesentlichen auf zwei großen Klassen auf. Über die Klasse Ausgabefenster
können diverse Einstellungsmöglichkeiten vorgenommen werden - diese sind jedoch durchweg optional und mit einem
Standardwert belegt. Die zweite Klasse Metronom übernimmt die Einstellungen des Ausgabefensters und enthält die Hauptfunktion,
mit der das Metronom läuft. Details sind den Multiline-Strings zu den Klassen und Methoden sowie
den einzelnen Kommentaren zu entnehmen.
"""

# https://www.flaticon.com/de/kostenloses-icon/metronom_176563 #Bildquelle für Metronomanzeige
import pygame as pg  # Hauptmodul für die Erstellung des GUI
from pygame.locals import *
from math import ceil  # benötigt um Werte nach oben aufzurunden
import time  # mit Hilfe time.time() Funktion wird die Zeitanzeige des Metronoms erstellt


# ----------------Definition der Klassen--------------------
class Ausgabefenster:
    """Klasse Ausgabefenster:
    Diese Klasse enthält diverse Einstellungsmöglichkeiten für die optische und akkustische Darstellung des Metronoms.
    Methoden:
        def __init__: initialisiert und prüft alle eingegebenen Parameter. Übergibt die default-Werte der Eingabeparameter.
        def validate_parameters: wird von der _init_ Methode aufgerufen und enthält die spezifischen Bedingugen für die Prüfung der Eingabeparameter.
        """

    def __init__(self, bet_taktanfang=True, metro_dauer_min=10, metro_dauer_takte=None,
                 sound_ausgabe=True, punkt_anzeige=True, bet_beats=True,
                 bet_individuell=None, nur_individuelle_bet=False, anzeige_viertel=True, rotate_bild=False):

        # --------Initialisierende Funktionen-----------------------------------------------
        # die erste Funktion prüft zunächst alle eingegebenen Parameter auf Gültigkeit
        # für Details siehe Instanzattribute und Methode def validate_parameters
        self.validate_parameters(bet_taktanfang, metro_dauer_min, metro_dauer_takte, sound_ausgabe, punkt_anzeige,
                                 bet_beats, bet_individuell, nur_individuelle_bet, anzeige_viertel, rotate_bild)

        # Konstanten und Parameter für das Ausgabefenster setzen (Klassenattribute)
        self.W, self.H = 800, 600  # Breite und Höhe
        self.SCHWARZ, self.WEISS, self.HGFARBE, self.GRÜN, self.ROT, self.ORANGE = ((0, 0, 0), (255, 255, 255),
                                                                                    (155, 155, 155),
                                                                                    (0, 255, 0), (255, 0, 0),
                                                                                    (255, 165, 0))  # Farben setzen

        # Grundeinstlelungen für das Ausgabefenster
        self.fenster = pg.display.set_mode((self.W, self.H))  # Fenster definieren
        self.clock = pg.time.Clock()  # Uhr für Einstellung der Häufigkeit der Aktualisierung

        # Grafiken laden
        self.metronom_bild = pg.image.load('metronom.png').convert_alpha()  # Grafik laden
        # weiß_RGB = metronom_bild.get_at((100,50)) #RGB Wert der weißen Pixel ermitteln
        # print("RGB-Werte der weißen Pixel: ", weiß_RGB[:3])
        # metronom_bild.set_colorkey((255, 255, 255)) #stellt weiß als transparent ein (convert_alpha entfernt dann transparenten Bereich)
        self.metronom_bild = pg.transform.scale(self.metronom_bild, (150, 150))  # Anzeigegröße
        self.gradzahl = 0  # Initialisierung für den Winkel von rotierenden Grafiken

        # Instanzattribute
        self.bet_taktanfang = bet_taktanfang  # Einstellung für die Betonung des ersten Schlages ja/nein
        self.metro_dauer_min = metro_dauer_min  # Einstellung, wie lange das Metronom laufen soll in Minuten
        self.metro_dauer_takte = metro_dauer_takte  # Einstellung, wie viele Takte das Metronom laufen soll
        self.sound_ausgabe = sound_ausgabe  # Einstellung, ob Metronom stumm sein soll ja/nein
        self.punkt_anzeige = punkt_anzeige  # Einstellung für Punktanzeige Ja/Nein
        self.bet_beats = bet_beats  # Einstellung, ob reguläre Beats anders betont werden als Zwischenschläge
        self.bet_individuell = bet_individuell  # Einstellung, ob bestimmte Schläge betont sein sollen
        self.nur_individuelle_bet = nur_individuelle_bet  # Einstellung, ob nur die festgelegten Schläge betont werden sollen oder auch andere
        self.anzeige_viertel = anzeige_viertel  # Einstellung, ob die Viertel Beats oder die genauen Beats angezeigt werden sollen
        self.rotate_bild = rotate_bild  # Einstellung, ob Bild rotieren soll

        # Caption Text
        pg.display.set_caption('Metronom_Francis Alpers')  # Fenstertitel setzen

    def validate_parameters(self, bet_taktanfang, metro_dauer_min, metro_dauer_takte,
                            sound_ausgabe, punkt_anzeige, bet_beats,
                            bet_individuell, nur_individuelle_bet, anzeige_viertel, rotate_bild):

        # Validität der Eingaben prüfen
        if not isinstance(bet_taktanfang, bool):
            raise ValueError("Die Betonung des ersten Schlags muss auf True/False gesetzt sein.")

        if not isinstance(metro_dauer_min, int) or not (1 <= metro_dauer_min <= 1000):
            raise ValueError("Die Dauer muss als ganze Zahl in Minuten angegeben werden.")

        if not (isinstance(metro_dauer_takte,
                           int) and 1 <= metro_dauer_takte <= 1000) and metro_dauer_takte is not None:
            raise ValueError("Die Dauer muss als ganze Zahl in Takten angegeben werden.")

        if not isinstance(sound_ausgabe, bool):
            raise ValueError("Die Soundausgabe muss auf True/False gesetzt sein.")

        if not isinstance(punkt_anzeige, bool):
            raise ValueError("Die Punktanzeige muss auf True/False gesetzt sein.")

        if not isinstance(bet_beats, bool):
            raise ValueError("Die Betonung der regulären Beats muss auf True/False gesetzt sein.")

        if bet_individuell is not None and not all(isinstance(x, int) and 1 <= x <= 128 for x in bet_individuell):
            raise ValueError("Die betonten Schläge müssen ganze Zahlen zwischen 1 und 128 sein.")

        if not isinstance(nur_individuelle_bet, bool):
            raise ValueError("Die ausschließliche Betonung bestimmter Schläge muss auf True/False gesetzt sein.")

        if not isinstance(anzeige_viertel, bool):
            raise ValueError("Die Anzeige von Viertelnoten muss auf True/False gesetzt sein.")

        if not isinstance(rotate_bild, bool):
            raise ValueError("Die Bildrotation muss auf True/False gesetzt sein.")


# ------------------------------------------------------------------------------------------------------------
class Metronom:
    """Klasse Metronom:
    Diese Klasse enthält neben der Prüfung der Eingabeparameter die Hauptfunktion für die Ausführung des Metronoms.
    Methoden:
        def __init__: initialisiert und prüft die Eingabeparameter
        def validate_parameters: enthält die spezifischen Prüfbedingungen
        def run_metronom: Hauptfunktion für Ausführung des Metronms. Greift auf Instanzattribute der Klasse
                          Ausgabefenster zu.
    """

    def __init__(self, bpm=60, taktart=4, subdivisions=None, ausgabefenster=None):

        # --------Initialisierende Funktionen-----------------------------------------------
        # die erste Funktion prüft zunächst alle eingegebenen Parameter auf Gültigkeit
        self.validate_parameters(bpm, taktart, subdivisions)

        # Ausgabefensterinstanz festlegen, um auf Instanzattribute zugreifen zu können
        self.ausgabefenster = ausgabefenster or Ausgabefenster()  # falls nicht anders angegeben, wird die Default-Instanz aufgerufen

        # notwendige Argumente
        self.bpm = bpm  # Tempo des Metronoms in Beats per Minute (BPM)
        self.taktart = taktart  # Einstellung, wie viele Beats jeder Takt haben soll

        # optionale Argumente
        self.subdivisions = subdivisions  # Einstellung für Zwischenschläge der Beats

        # Hilfsargumente
        if self.ausgabefenster.metro_dauer_takte is None:  # falls die Laufzeit in Minuten angegeben wird, wird intern in Anzahl der Takte umgerechnet
            self.ausgabefenster.metro_dauer_takte = int(
                ceil((
                                 self.ausgabefenster.metro_dauer_min * self.bpm) / self.taktart))  # Anzahl der Takte muss gerade sein, da das Programm sonst mitten im Takt abbrechen würde
        self.FPS = self.bpm / 60  # Intervall für Aktualisierung des Fensters (1 FPS = 1 Aktualisierung pro Sekunde = 60 BPM)
        self.SOUND_BUFFER_SIZE = 1024  # benötigt um Latenzen in der Soundausgabe zu justieren

    # -----------------------------------------------------------------------

    def validate_parameters(self, bpm, taktart, subdivisions):
        # Validität der Eingaben prüfen
        if not isinstance(bpm, int) or not (1 <= bpm <= 1200):
            raise ValueError("Die BPM Eingabe muss eine ganze Zahl zwischen 1 und 1200 sein.")

        if not isinstance(taktart, int) or not (1 <= taktart <= 16):
            raise ValueError("Die Taktart muss eine ganze Zahl zwischen 1 und 16 sein.")

        if subdivisions is not None:  # Prüfen ob Subdivisions (Zwischenschläge) zwischen 1 und 8 sind (2 = Achtelnoten, 8 = 32tel Noten)
            if not isinstance(subdivisions, int) or not (
                    1 <= subdivisions <= 8):
                raise ValueError("Die Zwischenschläge müssen eine ganze Zahl zwischen 1 und 8 sein.")

        """
            if self.ausgabefenster.bet_individuell is not None:  # Prüfen, ob betonte Schläge zu der Anzahl von Taktart * Subdivions passen
                max_value = taktart * subdivisions
                if not all(isinstance(x, int) and 1 <= x <= max_value for x in self.ausgabefenster.bet_individuell):
                    raise ValueError(f"Die betonten Schläge müssen ganze Zahlen zwischen 1 und {max_value} sein.")
        else:  # Prüfen, ob betonte Schläge zu der Taktart passen (falls keine Subdivisions angegeben)
            if self.ausgabefenster.metro_dauer_takte is not None:
                if any(not isinstance(x, int) or not (1 <= x <= taktart) for x in self.ausgabefenster.bet_individuell):
                    raise ValueError(f"Die betonten Schläge müssen ganze Zahlen zwischen 1 und {taktart} sein.")
        """

    # ------------------------------------------------------------------------------------------
    def run_metronom(self):
        """------Die Hauptfunktion des Metronoms-----
        Main features:
            - Anzeige der Beats als optische Zahl
            - Anzeige der Gesamttakte und der verbleibenden Takte
            - Anzeige der Gesamtlaufzeit und der verbleibenden Laufzeit
            - optische Darstellung des Metronoms durch Punkte in verschiedenen Farben
            - akkustische Darstellung des Metronoms durch Töne in verschiedenen Frequenzen
            - Anpassung des Tempos über Pfeiltasten während der Ausführung"""

        # Metronom starten
        pg.mixer.pre_init(buffer=self.SOUND_BUFFER_SIZE)  # Initialsierung der Soundausgabe des pygame Moduls
        pg.init()  # pygame initialisieren bzw. starten

        # Startzeit und maximale Laufzeit speichern
        start_zeit = time.time()
        if self.ausgabefenster.metro_dauer_takte is not None:  # Laufzeit in Sekunden umrechnen, je nachdem ob Dauer in Takten oder Minuten angegeben wurde
            max_laufzeit = int(((self.ausgabefenster.metro_dauer_takte * self.taktart) / self.bpm) * 60)
        else:
            max_laufzeit = self.ausgabefenster.metro_dauer_min * 60

        # Grundeinstellungen für die Soundausgabe
        strong_beat = pg.mixer.Sound('strong_beat.wav')  # 1000Hz für betonte Beats
        weak_beat = pg.mixer.Sound('weak_beat.wav')  # 750Hz für reguläre Beats
        sub_beat = pg.mixer.Sound('sub_beat.wav')  # 500Hz für Zwischenschläge

        # Grundeinstellunge für die Textausgabe
        font_size = 36
        font_color = self.ausgabefenster.GRÜN
        font = pg.font.Font(None, font_size)

        # Einstellung der Zwischenschläge prüfen und ggf. Tempo + Anzahl an Beats anpassen
        if self.subdivisions is not None and self.subdivisions != 1:  # falls Zwischenschläge eingestellt sind, ändert sich die Anzahl an Beats und das Tempo
            self.taktart *= self.subdivisions
            self.FPS *= self.subdivisions
            print('Zwischenschläge werden dargestellt.')

        # Ausgabe von Kontrollwerten
        print('Metronominstanz läuft...')
        print(f'Anzahl an Schlägen pro Takt: {self.taktart}')
        print(f'Fensteraktualisierungen: {self.FPS} pro Sekunde')

        # Indizes um while loop zu kontrollieren
        aktueller_takt = 0
        aktueller_beat = 1

        # Schleife für das Hauptprogramm (MAIN LOOP)
        while aktueller_takt < self.ausgabefenster.metro_dauer_takte:  # Loop läuft solange, bis Anzahl der Takte durchgelaufen ist (per default = 10 Minuten)
            # Prüfung, ob Nutzer über ESC oder Fenster schließen ('X') das Programm beendet hat
            for event in pg.event.get():
                if event.type == QUIT or (
                        event.type == KEYDOWN and event.key == K_ESCAPE):  # Beenden bei [ESC] oder [X]
                    print('Metronom Session wurde beendet')
                    print(f'Anzahl der dargestellten Takte: {aktueller_takt}')
                    pg.quit()
                elif event.type == pg.KEYUP:  # rechte Pfeiltaste um BPM um 1 zu erhöhen, linke um um 1 zu verringern
                    if event.key == pg.K_LEFT:
                        self.bpm = max(1, self.bpm - 1)  # Minimum-Wert für BPM ist 1
                    elif event.key == pg.K_RIGHT:
                        self.bpm = min(1200, self.bpm + 1)  # Maximum-Wert für BPM ist 1200
                    self.FPS = self.bpm / 60  # Tempo updaten, wenn linke oder rechte Pfeiltaste gedrückt wurde
                    if self.subdivisions is not None and self.subdivisions != 1:  # Tempoanpassung durch Subdivions beachten
                        self.FPS *= self.subdivisions

            # Metronom zurücksetzen
            # das Ausgabefenster wird nach jeder Anzeige neu geladen. Über die FPS werden alle Elemente des
            # Ausgabefensters in dem Tempo des Metronoms aktualisiert.
            self.ausgabefenster.fenster.fill(self.ausgabefenster.HGFARBE)

            # BPM anzeigen
            bpm_text = font.render(f'BPM: {self.bpm} (Tempo mit rechter und linker Pfeiltaste anpassen)', True,
                                   font_color)
            self.ausgabefenster.fenster.blit(bpm_text, (10, 550))

            # Anzeige der Viertel Beats
            font_size_beat = 150  # Schriftgröße
            font_color_beat = self.ausgabefenster.ORANGE  # Farbe
            font_beat = pg.font.Font(None, font_size_beat)
            x_beat = 180  # x-Position der Anzeige
            y_beat = 300  # y-Position der Anzeige

            # bestimmt den 'richtigen' Beat (in einem 4/4 Takt mit Achtelnoten also: 1,3,5,7)
            beat_zahl = font_beat.render(f'{aktueller_beat}', True, font_color_beat)
            # bestimmt die Beats als Viertelnoten (in einem 4/4 Takt mit Achtelnoten also: 1,2,3,4)
            if self.subdivisions is not None and self.subdivisions > 1:
                viertel_note = (aktueller_beat // self.subdivisions) + 1
            else:
                viertel_note = aktueller_beat

            if aktueller_beat == 1 or (self.subdivisions is not None and aktueller_beat % self.subdivisions != 0):
                # wenn aktueller Durchlauf auf dem Beat liegt, wird dieser je nach Einstellung
                # entweder in Viertelschreibweise oder Zwischenschlägen zurückgegeben
                if self.ausgabefenster.anzeige_viertel:
                    beat_zahl_viertel = font_beat.render(f'{viertel_note}', True, font_color_beat)
                    self.ausgabefenster.fenster.blit(beat_zahl_viertel, (x_beat, y_beat))
                else:
                    self.ausgabefenster.fenster.blit(beat_zahl, (x_beat, y_beat))
            elif self.subdivisions is None or self.subdivisions == 1:
                self.ausgabefenster.fenster.blit(beat_zahl, (x_beat, y_beat))

            # Takte anzeigen
            gesamt_takte = font.render(f'Gesamttakte: {self.ausgabefenster.metro_dauer_takte}', True, font_color)
            verbleibende_takte = font.render(
                f'Verbleibende Takte: {self.ausgabefenster.metro_dauer_takte - aktueller_takt}', True, font_color)
            self.ausgabefenster.fenster.blit(gesamt_takte, (450, 265))
            self.ausgabefenster.fenster.blit(verbleibende_takte, (450, 300))

            # ----- Zeit anzeigen -----------------------------
            # vergangene Zeit berechnen
            zeit_vergangen = time.time() - start_zeit
            stunden, rest = divmod(int(zeit_vergangen), 3600)  # divmod konvertiert Sekunden in Stunden und Minuten)
            minuten, sekunden = divmod(rest, 60)
            zeit_text = f'{stunden}:{minuten:02}:{sekunden:02}'

            # verbleibende Zeit berechnen
            zeit_verbleibend = max_laufzeit - zeit_vergangen
            stunden_verbleibend, rest_verbleibend = divmod(int(zeit_verbleibend), 3600)
            minuten_verbleibend, sekunden_verbleibend = divmod(rest_verbleibend, 60)
            restzeit_text = f'{stunden_verbleibend}:{minuten_verbleibend:02}:{sekunden_verbleibend:02}'

            # Zeitanzeige erstellen
            laufzeit_anzeige = font.render(f'Laufzeit: {zeit_text}', True, font_color)
            restzeit_anzeige = font.render(f'Restzeit: {restzeit_text}', True, font_color)
            self.ausgabefenster.fenster.blit(laufzeit_anzeige, (450, 365))
            self.ausgabefenster.fenster.blit(restzeit_anzeige, (450, 400))

            # Bild rotieren und anzeigen
            if self.ausgabefenster.rotate_bild:
                self.ausgabefenster.gradzahl -= 90  # Bild dreht sich bei jeder Rotation um 90 Grad im Uhrzeigersinn
                if self.ausgabefenster.gradzahl <= -360:
                    self.ausgabefenster.gradzahl = 0
                self.ausgabefenster.metronom_bild = pg.transform.rotate(self.ausgabefenster.metronom_bild,
                                                                        self.ausgabefenster.gradzahl)
            self.ausgabefenster.fenster.blit(self.ausgabefenster.metronom_bild,
                                             (10, 10))  # Anzeigeposition der Grafik oben links

            # ----------Metronom darstellen----------------------------------------

            # Metronom als Punktdarstellung
            x_punkt = 200  # Position des ersten Punktes
            y_punkt = 40  # Position des ersten y-Punktes (bei vielen Punkten müssen diese umbrechen)

            for i in range(aktueller_beat):
                if i % 16 == 0 and i != 0:  # alle 16 Punkte erfolgt ein Zeilenumbruch
                    y_punkt += 35  # neue Zeile
                    x_punkt = 200  # x_punkt zurücksetzen
                else:
                    x_punkt = 200 + (i % 16) * 35  # x_punkt des aktuellen Beats berechnen
                if self.ausgabefenster.punkt_anzeige:  # Prüfen, ob Punktanzeige generell auf True/False gesetzt ist
                    if i == (range(aktueller_beat))[-1]: # individuelle Farbe nur für jeweils letzten Beat
                        if (aktueller_beat == 1 and self.ausgabefenster.bet_taktanfang) or (self.ausgabefenster.bet_individuell is not None
                                   and aktueller_beat in self.ausgabefenster.bet_individuell):
                            pg.draw.circle(self.ausgabefenster.fenster, self.ausgabefenster.ROT, (x_punkt, y_punkt), 10)
                        elif (self.subdivisions is not None and i % self.subdivisions == 0) and self.ausgabefenster.bet_beats\
                                and not self.ausgabefenster.nur_individuelle_bet:
                            pg.draw.circle(self.ausgabefenster.fenster, self.ausgabefenster.ORANGE, (x_punkt, y_punkt),
                                           10)  # Betonung regulärer Beats, wenn entsprechend eingestellt und Zwischenschläge eingestellt
                        else:
                            pg.draw.circle(self.ausgabefenster.fenster, self.ausgabefenster.GRÜN, (x_punkt, y_punkt),10)
                    else:
                        pg.draw.circle(self.ausgabefenster.fenster, self.ausgabefenster.GRÜN, (x_punkt, y_punkt), 10)

            # Metronom als Soundausgabe
            if self.ausgabefenster.sound_ausgabe:  # Prüfen, ob Soundausgabe generell auf True/False gesetzt ist
                if self.ausgabefenster.nur_individuelle_bet:
                    if aktueller_beat in self.ausgabefenster.bet_individuell:
                        strong_beat.play()  # Betonung nur der individuell eingestellten Schläge
                elif ((aktueller_beat == 1 and self.ausgabefenster.bet_taktanfang) or
                      (self.ausgabefenster.bet_individuell is not None
                       and aktueller_beat in self.ausgabefenster.bet_individuell)):
                    # Betonung erster Schlag oder nutzer-definierte
                    strong_beat.play()
                elif ((self.subdivisions is not None and aktueller_beat % self.subdivisions != 0)
                      and self.ausgabefenster.bet_beats):
                    weak_beat.play()  # Betonung regulärer Beats, wenn entsprechend eingestellt und Zwischenschläge eingestellt
                # Zwischenschläge ausgeben
                elif ((self.subdivisions is not None and aktueller_beat % self.subdivisions == 0)
                      or not self.ausgabefenster.bet_beats):
                    # der Moduli eines Zwischenschlags mit dem jeweiligen Laufindex kann niemals 0 sein
                    # der Moduli des ersten Schlags (Laufindex 0) zu den Zwischenschlägen ist immer 0
                    sub_beat.play()  # Zwischenschläge erhalten besonderen Sound
                else:  # gewöhnliche Beat Töne
                    weak_beat.play()

            # Indizes für den while loop aktualisieren
            aktueller_beat += 1
            if aktueller_beat > self.taktart:
                aktueller_beat = 1
                aktueller_takt += 1

            # Metronom aktualisieren
            pg.display.flip()  # lädt das Ausgabefenster neu
            self.ausgabefenster.clock.tick(
                self.FPS)  # bestimmt, wie oft das Fenster aktualisiert werden soll -> über die FPS wird das Tempo festgelegt (1 FPS = 60 BPM)
            # Rückgabe bei Beendung durch Taktablauf
            if aktueller_takt == self.ausgabefenster.metro_dauer_takte:
                print('Metronom Session wurde beendet')
                print(f'Anzahl der dargestellten Takte: {aktueller_takt}')


# --------------------------------------------------------------------
# RUNNING THE PROGRAM
# --------------------------------------------------------------------
# Erstellung der Klasseninstanzen-------------------------------------
# Festlegung des Ausgabefensters (falls gewünscht, sonst werden Default Einstellungen geladen)
try:
    # ausgabe_fehlermeldung = Ausgabefenster(sound_ausgabe=1000) # gibt Fehlermeldung aus der Klasse Ausgabefenster zurück
    ausgabe_stumm = Ausgabefenster(sound_ausgabe=False, bet_taktanfang=True,
                                   bet_beats=False)  # Metronom ohne Ton, nur Taktanfang betont
    ausgabe_ohne_Anzeige = Ausgabefenster(punkt_anzeige=False, rotate_bild=True,
                                          metro_dauer_takte=4)  # Metronom ohne Punktanzeige, rotierendes Bild, Laufzeit 4 Takte)
    ausgabe_bestimmte_beats = Ausgabefenster(bet_individuell=[1, 4, 7],
                                             bet_beats=False)  # Ausgabe bestimmter Beats,
    # die anderen Töne sind stumm, die Betonung der regulären Beats (orange) über die Punktanzeige ebenfalls
    ausgabe_ungerade = Ausgabefenster(bet_individuell=[1, 3, 5], nur_individuelle_bet=True, bet_beats=False,
                                      anzeige_viertel=False)

    # Einstellung für 7/8 Takt, der Puls von ungeraden Taktarten kann individuell engestellt werden
    # über anzeige_viertel=False zeigt die Anzeige die richtigen Achtelschläge
    print("Ausgabefensterinstanz erfolgreich erstellt.")
except ValueError as e:
    print(f"Fehler in der Erstellung der Ausgabefensterinstanz: {e}")

# Festlegung der Metronomeinstellungen (bpm, Taktart, Zwischenschläge, ggf. Instanz für das Ausgabefenster)
try:
    # metro_instance = Metronom(90, 4, 2, ausgabe_fehlermeldung) # Fehlermeldung wird in der Instantialisierung der Klasse Ausgabefenster erzeugt
    # metro_instance = Metronom(90.8, 4, 2)  # Fehlermeldung wird in der Instantialisierung der Klasse Metronom erzeugt
    #metro_instance = Metronom(70, 4, 2)  # 90BPM in 4/4 (Ausgabefenster hat alle default Einstellungen)
    #metro_instance = Metronom(70, 16, 4)  # Metronom bricht alle 16 Punkte um (16/4 Takt mit 16tel Noten)
    #metro_instance = Metronom(90, 4, 2, ausgabefenster=ausgabe_stumm) #stummes Metronom mit Achtelnoten
    #metro_instance = Metronom(70, 4, 3, ausgabefenster=ausgabe_ohne_Anzeige) #Metronom ohne visuelle Darstellung (nur Ton), 4 Takte
    metro_instance = Metronom(100, 4,2, ausgabefenster=ausgabe_bestimmte_beats) # Betonung der festgelegten Beats ergibt ein sehr häufiges Rhytmus Pattern (Clave)
    #metro_instance = Metronom(200, 7, 1, ausgabe_ungerade) # 7/8 Takt in 100BPM, Puls von ungeradem Takt festgelegt, Anzeige der Achtel
    # metro_instance = Metronom(360 , 7, 1, ausgabe_ungerade)  # Vorteile der Klassenverflechtung (nur anderes Tempo, alle anderen Einstellungen gleich)
    #metro_instance = Metronom(240 , 10)  # 10/16 in 60 BPM (Anzeige und Betonung aller 16tel Schläge)
    #metro_instance = Metronom(120, 5, 2)  # "10/16" in 60 BPM (Anzeige und Betonung aller 8tel Schläge)

    print("Metronominstanz erfolgreich erstellt.")
except ValueError as e:
    print(f"Fehler in der Erstellung der Metronominstanz: {e}")

# finaler Aufruf des Metronoms
if metro_instance is not None:
    metro_instance.run_metronom()
else:
    print('Metronom konnte nicht geladen werden.')

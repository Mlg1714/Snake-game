import os
import random
import sys

import pygame

import Buttons
from Slider import Slider
import json, threading, urllib.request, urllib.parse

pygame.init()
pygame.mixer.init()

screen_info = pygame.display.Info()
bildschirm = pygame.display.set_mode((screen_info.current_w, screen_info.current_h), pygame.FULLSCREEN)
Game = pygame.Surface((screen_info.current_w, screen_info.current_h))
Game_Over = pygame.Surface((screen_info.current_w, screen_info.current_h))
Settings = pygame.Surface((screen_info.current_w, screen_info.current_h))
pygame.display.set_caption("Snakegame")

# Icons finden
ordner = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
if getattr(sys, "frozen", False):
    basis_ordner = os.path.dirname(sys.executable)
else:
    basis_ordner = os.path.dirname(os.path.abspath(__file__))

highscore_datei = os.path.join(basis_ordner, "highscore.txt")
Bilder_ordner = os.path.join(ordner, "Bilder_ordner")
Sounds_ordner = os.path.join(ordner, "Sounds")
Musik_ordner = os.path.join(ordner, "Musik")


# Bilder laden
beenden_button_pic = pygame.image.load(os.path.join(Bilder_ordner, "beenden.png")).convert_alpha()
einstellungen_button_pic = pygame.image.load(os.path.join(Bilder_ordner, "einstellungen.png")).convert_alpha()
start_button_pic = pygame.image.load(os.path.join(Bilder_ordner, "start.png")).convert_alpha()
zurück = pygame.image.load(os.path.join(Bilder_ordner, "zurueck.png")).convert_alpha()
neues_spiel = pygame.image.load(os.path.join(Bilder_ordner, "neues_spiel.png")).convert_alpha()
Speaker_pic = pygame.image.load(os.path.join(Bilder_ordner, "speaker.png")).convert_alpha()
Mute_pic = pygame.image.load(os.path.join(Bilder_ordner, "mute.png")).convert_alpha()
Ein_pic = pygame.image.load(os.path.join(Bilder_ordner, "einfach.png")).convert_alpha()
Fort_Pic = pygame.image.load(os.path.join(Bilder_ordner, "fortgeschritten.png")).convert_alpha()
Schw_Pic = pygame.image.load(os.path.join(Bilder_ordner, "schwer.png")).convert_alpha()
Wei_pic = pygame.image.load(os.path.join(Bilder_ordner, "weiter.png")).convert_alpha()
Pau_Pic = pygame.image.load(os.path.join(Bilder_ordner, "pause.png")).convert_alpha()

# Sounds
essen = pygame.mixer.Sound(os.path.join(Sounds_ordner, "essen.mp3"))
gameover = pygame.mixer.Sound(os.path.join(Sounds_ordner, "gameover.mp3"))
start = pygame.mixer.Sound(os.path.join(Sounds_ordner, "start.mp3"))
high = pygame.mixer.Sound(os.path.join(Sounds_ordner, "highscore.mp3"))

mitte_x = screen_info.current_w // 2
mitte_y = screen_info.current_h // 2

# Musik randomizer
musik_datei = os.listdir(Musik_ordner)
Musik_ende = pygame.USEREVENT + 1
pygame.mixer.music.set_endevent(Musik_ende)

letzter_song = None
def next_song():
    global letzter_song
    auswahl = [song for song in musik_datei if song != letzter_song]
    neuer_song = random.choice(auswahl)
    letzter_song = neuer_song
    pygame.mixer.music.load(os.path.join(Musik_ordner, neuer_song))
    pygame.mixer.music.play()
next_song()

# Lautstärke
essen.set_volume(0.45)
gameover.set_volume(0.75)
start.set_volume(0.75)
pygame.mixer.music.set_volume(0.1125)
Mute_Status = False

def sound_abspielen(sound):
    if not Mute_Status:
        sound.play()
lautstärke_slider = Slider(
    x= mitte_x - 650,           
    y= 185,           
    breite= 1300,      
    hoehe= 30,        
    min_wert= 0,
    max_wert= 100,
    startwert= 10     
)

# Mitte des Bildschirms berechnen
button_width = start_button_pic.get_width() * 1.5
button_height = start_button_pic.get_height() * 1.5
button_x = screen_info.current_w // 2 - button_width // 2
button_y = screen_info.current_h // 2 - button_height // 2

# Buttons erstellen
start_button = Buttons.Button(button_x, 300, start_button_pic, 1.5)
einstellungen_button = Buttons.Button(button_x, 500 ,einstellungen_button_pic, 1.5)
beenden_button = Buttons.Button(button_x, 700,beenden_button_pic, 1.5)
neues_spiel_button = Buttons.Button(640 - button_width // 2, 660, neues_spiel, 1.5)
zurück_button = Buttons.Button(1280 - button_width // 2, 660, zurück, 1.5)
speaker_button = Buttons.Button(1500, 70, Speaker_pic, 0.125)
mute_button = Buttons.Button(1500, 70, Mute_pic, 0.125)
Einfach_button = Buttons.Button(button_x, 300, Ein_pic, 1.5)
Fortgeschritten_button = Buttons.Button(button_x, 500, Fort_Pic, 1.5)
Schwer_button = Buttons.Button(button_x, 700, Schw_Pic, 1.5)
Weiter_button = Buttons.Button(640 - button_width // 2, 660, Wei_pic, 1.5)
zurück_button_settings = Buttons.Button(button_x, 900, zurück, 1.5)
pause_einstellungen_button = Buttons.Button(button_x // 2, 500 ,einstellungen_button_pic, 1.5)
pause_Weiter_button = Buttons.Button(button_x // 2, 300, Wei_pic, 1.5)
pause_zurück_button = Buttons.Button(button_x // 2, 700, zurück, 1.5)
pause_Pic = Buttons.Button(350, 70, Pau_Pic, 0.125)

# Farbe
blau = (30, 30, 150) 
rot =  (255, 0, 0, 255) 
hell = (120, 168, 60)
dunkel = (112, 156, 54) 
weiß = (255, 255, 255) 
Schwarz = (0, 0, 0, 255)
Gold = (255, 215, 0, 255) 

kleiner_font = pygame.font.SysFont("arialblack", 50)
font = pygame.font.SysFont("arialblack", 80)  # Schriftart und Größe
def draw_text(text, font, farbe, x, y):
    text_surface = font.render(text, True, farbe)  
    bildschirm.blit(text_surface, (x, y))

mitte_x = screen_info.current_w // 2
mitte_y = screen_info.current_h // 2

text_surface_Mu = font.render("Music", 60, (weiß))
text_rect_Mu = text_surface_Mu.get_rect(center=(mitte_x, 130))

text_surface_Pa = font.render("Pause", True, (weiß))
text_rect_Pa = text_surface_Pa.get_rect(center=(mitte_x, 100))

text_surface_ST = font.render("Snakegame", True, (weiß))
text_rect_ST = text_surface_ST.get_rect(center=(mitte_x, 100))

text_surface_GM = font.render("Game Modes", True, (weiß))
text_rect_GM = text_surface_GM.get_rect(center=(mitte_x, 100))

text_surface_GO = font.render("Game Over", True, (rot))
text_rect_GO = text_surface_GO.get_rect(center=(mitte_x, 90))

# Bestenliste
def knopf_bild(text, breite, hoehe):
    bild = pygame.Surface((breite, hoehe), pygame.SRCALPHA)
    pygame.draw.rect(bild, (138, 143, 154), (0, 0, breite, hoehe), border_radius=16)
    pygame.draw.rect(bild, (43, 47, 56), (4, 4, breite - 8, hoehe - 8), border_radius=13)
    t = knopf_font.render(text, True, weiß)
    bild.blit(t, t.get_rect(center=(breite // 2, hoehe // 2)))
    return bild

knopf_font = pygame.font.SysFont("arialblack", 34)
bestenliste_button = Buttons.Button(screen_info.current_w - 360, 40, knopf_bild("Bestenliste", 320, 90), 1)
zurück_button_bestenliste = Buttons.Button(button_x, 900, zurück, 1.5)
text_surface_BL = font.render("Bestenliste", True, (weiß))
text_rect_BL = text_surface_BL.get_rect(center=(mitte_x, 100))
bestenliste_daten = []

# Spielzustände
main_menu = "Name"
Pause = True
Spiel = True
gespeichert = False
stop = False

# Spielfeld
zellgroesse = 40
spielfeld_breite = 800
spielfeld_hoehe = 800
feld_x = (screen_info.current_w - spielfeld_breite) // 2
feld_y = (screen_info.current_h - spielfeld_hoehe) // 2

mitte_spalte = (spielfeld_breite // zellgroesse) // 2
mitte_zeile = (spielfeld_hoehe // zellgroesse) // 2

# Movement
Richtung = "Stop"
letzte_bewegungsrichtung = "Rechts"
bewegungs_zaehler = 0
bewegungs_verzoegern = 7
kopf_x = feld_x + mitte_spalte * zellgroesse
kopf_y = feld_y + mitte_zeile * zellgroesse

# Start pos der Schlange
start_x = feld_x + mitte_spalte * zellgroesse
start_y = feld_y + mitte_zeile * zellgroesse

name = ""

# Alle 3 segmente
schlange = [
    (start_x, start_y),
    (start_x - zellgroesse, start_y),
    (start_x - zellgroesse * 2, start_y)]
soll_wachsen = False

# Fruchtrandomizer
def neue_frucht_position():
    while True:
        spalte = random.randint(0, (spielfeld_breite // zellgroesse) - 1)
        zeile = random.randint(0, (spielfeld_hoehe // zellgroesse) - 1)
        pos_x = feld_x + spalte * zellgroesse
        pos_y = feld_y + zeile * zellgroesse
        if (pos_x, pos_y) not in schlange:
            return pos_x, pos_y
frucht_x, frucht_y = neue_frucht_position()



DB = "https://snake-9eb93-default-rtdb.europe-west1.firebasedatabase.app"

def online_laden():
    try:
        with urllib.request.urlopen(DB + "/scores.json", timeout=3) as r:
            daten = json.loads(r.read().decode()) or {}
        return {n: int(s) for n, s in daten.items() if isinstance(s, (int, float))}
    except Exception:
        return {}

def online_senden(name, score):
    def senden():
        try:
            url = DB + "/scores/" + urllib.parse.quote(name) + ".json"
            req = urllib.request.Request(url, data=json.dumps(score).encode(), method="PUT")
            urllib.request.urlopen(req, timeout=3)
        except Exception:
            pass
    threading.Thread(target=senden, daemon=True).start()

def lade_lokal(filename):
    frucht_scores = {}
    if not os.path.exists(filename):
        with open(filename, "w") as f:
            pass
    with open(filename, "r") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) == 2:
                frucht_scores[parts[0]] = int(parts[1])
    return frucht_scores

def load_highscores(filename):
    frucht_scores = lade_lokal(filename)
    for n, s in online_laden().items():
        if s > frucht_scores.get(n, 0):
            frucht_scores[n] = s
    return frucht_scores

def save_highscore(filename, name, score):
    frucht_scores = lade_lokal(filename)
    if frucht_scores.get(name, 0) < score:
        frucht_scores[name] = score
        with open(filename, "w") as f:
            for n, s in sorted(frucht_scores.items(), key=lambda x: x[1], reverse=True):
                f.write(f"{n} {s}\n")
        online_senden(name, score)

def get_best_overall(filename):
    frucht_scores = load_highscores(filename)
    if not frucht_scores:
        return None, 0
    bester_name = max(frucht_scores, key=frucht_scores.get)
    return bester_name, frucht_scores[bester_name]

frucht_score = 0
bester_name, highscore = get_best_overall(highscore_datei)
neuer_rekord = False

# Hauptschleife
while Spiel:

    events = pygame.event.get()
    # Hintergrundfarbe Main Menü
    bildschirm.fill(Schwarz)

    # Menüs
    if main_menu == "Name": 
        draw_text("Snakegame", font, weiß, mitte_x - 300, 100)
        draw_text("Gib deinen Namen ein: " + name, kleiner_font, weiß, mitte_x - 900, 400)
    elif main_menu == "main": 
        bildschirm.blit(text_surface_ST, text_rect_ST)
        if start_button.draw(bildschirm, events):
            gespeichert = False
            neuer_rekord = False
            stop = False
            sound_abspielen(start)
            main_menu = "Game_Modes"
            frucht_x, frucht_y = neue_frucht_position()
            schlange = [
                (start_x, start_y),
                (start_x - zellgroesse, start_y),
                (start_x - zellgroesse * 2, start_y)]
            frucht_score = 0
            Richtung = "Stop"
            letzte_bewegungsrichtung = Richtung
        if einstellungen_button.draw(bildschirm, events):
            main_menu = "settings"
        if beenden_button.draw(bildschirm, events):
            Spiel = False
        if bestenliste_button.draw(bildschirm, events):
            bestenliste_daten = sorted(load_highscores(highscore_datei).items(), key=lambda x: x[1], reverse=True)
            main_menu = "Bestenliste"

    elif main_menu == "settings":
        pygame.draw.line(bildschirm, weiß, (mitte_x - 650, 200), (mitte_x + 650, 200), 10)
        pygame.draw.circle(bildschirm, weiß, (int(lautstärke_slider.griff_x), 200), 15)
        bildschirm.blit(text_surface_Mu, text_rect_Mu)
        draw_text(f"{lautstärke_slider.get_value()}%", kleiner_font, weiß, mitte_x + 680, 185)
        if zurück_button_settings.draw(bildschirm, events):
            main_menu = "main"
 
    elif main_menu == "Game_Modes":
        bildschirm.blit(text_surface_GM, text_rect_GM)
        if Einfach_button.draw(bildschirm, events):
            bewegungs_verzoegern = 8
            main_menu = "game"
        if Fortgeschritten_button.draw(bildschirm, events):
            bewegungs_verzoegern = 6
            main_menu = "game"
        if Schwer_button.draw(bildschirm, events):
            bewegungs_verzoegern = 4
            main_menu = "game"
            
    elif main_menu == "Bestenliste":
        bildschirm.blit(text_surface_BL, text_rect_BL)
        if not bestenliste_daten:
            draw_text("Noch keine Einträge", kleiner_font, weiß, mitte_x - 250, 450)
        for i, (n, s) in enumerate(bestenliste_daten[:10]):
            if i == 0:
                farbe = Gold
            elif n == name:
                farbe = (143, 209, 79)
            else:
                farbe = weiß
            platz = kleiner_font.render(f"{i + 1}.", True, farbe)
            n_surf = kleiner_font.render(n, True, farbe)
            s_surf = kleiner_font.render(str(s), True, farbe)
            y = 220 + i * 62
            bildschirm.blit(platz, (mitte_x - 500 - platz.get_width(), y))
            bildschirm.blit(n_surf, (mitte_x - 460, y))
            bildschirm.blit(s_surf, (mitte_x + 500 - s_surf.get_width(), y))
        if zurück_button_bestenliste.draw(bildschirm, events):
            main_menu = "main"

    elif main_menu == "Pause":
        bildschirm.blit(text_surface_Pa, text_rect_Pa)
        Richtung = "Stop"
        if pause_zurück_button.draw(bildschirm, events):
            main_menu = "main"
        if pause_Weiter_button.draw(bildschirm, events):
            main_menu = "game"
        if pause_einstellungen_button.draw(bildschirm, events):
            main_menu = "settings"
        if highscore > 0:
            draw_text("High Score: " + str(highscore), font, Gold, mitte_x + 100, 280)
            draw_text("von " + str(bester_name), font, Gold, mitte_x + 100, 360)
        draw_text("Score:" + str(frucht_score), font, weiß, mitte_x + 100, 600)

        
    elif main_menu == "Game_Over":
        if neuer_rekord:
            draw_text("Neuer High Score: " + str(frucht_score), font, Gold, mitte_x + 50, 400)
            draw_text("von " + str(bester_name), font, Gold, mitte_x + 50, 500)
        else:
            draw_text("High Score: " + str(highscore), font, Gold, mitte_x + 100, 400)
            draw_text("von " + str(bester_name), font, Gold, mitte_x + 100, 500)
        draw_text("Score:" + str(frucht_score), font, weiß, mitte_x - 500, 400)
        if not gespeichert:
            save_highscore(highscore_datei, name, frucht_score)
            gespeichert = True
        bildschirm.blit(text_surface_GO, text_rect_GO)

        

        if neues_spiel_button.draw(bildschirm, events):
            gespeichert = False
            neuer_rekord = False
            stop = False
            sound_abspielen(start)
            main_menu = "game"
            frucht_x, frucht_y = neue_frucht_position()
            schlange = [
                (start_x, start_y),
                (start_x - zellgroesse, start_y),
                (start_x - zellgroesse * 2, start_y)]
            frucht_score = 0
            Richtung = "Stop"
            letzte_bewegungsrichtung = Richtung
        if zurück_button.draw(bildschirm, events):
            main_menu = "main"

    elif main_menu == "game":
        
        # Hintergrundfarbe Game
        Game.fill(blau)
        if frucht_score > highscore:
            if stop == False:
                sound_abspielen(high)
                stop = True
            highscore = frucht_score
            bester_name = name
            neuer_rekord = True
        # Mute Button
        if Mute_Status == False:
            if speaker_button.draw(Game, events):
                Mute_Status = True
                pygame.mixer.music.pause()
        elif Mute_Status == True and mute_button.draw(Game, events):
            Mute_Status = False
            pygame.mixer.music.unpause()

        if pause_Pic.draw(Game, events):
            main_menu = "Pause"
            Richtung = "Stop"
        bildschirm.blit(Game, (0, 0))

        # Spiefeld
        for spalte in range(spielfeld_breite // zellgroesse):
            for zeile in range(spielfeld_hoehe // zellgroesse):
                pos_x = feld_x + spalte * zellgroesse
                pos_y = feld_y + zeile * zellgroesse
        
                if (spalte + zeile) % 2 == 0:
                    farbe = hell
                else:
                    farbe = dunkel

                pygame.draw.rect(Game, farbe, (pos_x, pos_y, zellgroesse, zellgroesse))

        # Player
        for segment in schlange:
            pygame.draw.rect(Game, (255, 255, 255), (int(segment[0]), int(segment[1]), 40, 40))

        # Fruchtrandomizer
        pygame.draw.circle(Game, (255, 0, 0), (int(frucht_x + zellgroesse // 2), int(frucht_y + zellgroesse // 2)), 20)
        if pygame.Rect(schlange[0][0], schlange[0][1], 40, 40).colliderect(pygame.Rect(frucht_x, frucht_y, 40, 40)):
            sound_abspielen(essen)
            frucht_x, frucht_y = neue_frucht_position()
            frucht_score = frucht_score + 1
            soll_wachsen = True

        # Geschwindigkeit der Schlange
        bewegungs_zaehler += 1
        if bewegungs_zaehler >= bewegungs_verzoegern:
            bewegungs_zaehler = 0

            # Bewegung der Schlange
            kopf_x, kopf_y = schlange[0]

            if Richtung == "Rechts":
                neuer_kopf = (kopf_x + zellgroesse, kopf_y)
            elif Richtung == "Links":
                neuer_kopf = (kopf_x - zellgroesse, kopf_y)
            elif Richtung == "Oben":
                neuer_kopf = (kopf_x, kopf_y - zellgroesse)
            elif Richtung == "Unten":
                neuer_kopf = (kopf_x, kopf_y + zellgroesse)
            else:
                neuer_kopf = (kopf_x, kopf_y)

            # Wachsen der Schlange
            if Richtung != "Stop":
                schlange.insert(0, neuer_kopf)
                if soll_wachsen:
                    soll_wachsen = False
                else:
                    schlange.pop()

                letzte_bewegungsrichtung = Richtung

            # Collition mit dem Body
            if Richtung != "Stop" and schlange[0] in schlange[1:]:
                main_menu = "Game_Over"
                sound_abspielen(gameover)
                schlange = [
                (start_x, start_y),
                (start_x - zellgroesse, start_y),
                (start_x - zellgroesse * 2, start_y)]
                Richtung = "Stop"

        bildschirm.blit(Game, (0, 0))

        # Bildschirmgrenzen überprüfen
        kopf_x, kopf_y = schlange[0]
        if kopf_x < feld_x or kopf_x > feld_x + spielfeld_breite - 40 or kopf_y < feld_y or kopf_y > feld_y + spielfeld_hoehe - 40:
            main_menu = "Game_Over"
            sound_abspielen(gameover)
            schlange = [
            (start_x, start_y),
            (start_x - zellgroesse, start_y),
            (start_x - zellgroesse * 2, start_y)]
            Richtung = "Stop"

        
        if neuer_rekord:
            draw_text("High Score: " + str(frucht_score), font, Gold, mitte_x - 300, 30)
        else:
            draw_text("Score:" + str(frucht_score), font , weiß, mitte_x - 200, 40)

    # Events abfragen (z.B. Fenster schließen)  
    for event in events:
        if main_menu == "settings":
            lautstärke_slider.handle_event(event)
            lautstärke_slider.griff_x = max(lautstärke_slider.griff_x, mitte_x - 650)
            lautstärke_slider.griff_x = min(lautstärke_slider.griff_x, mitte_x + 650)
        if event.type == Musik_ende:
            next_song()
        if event.type == pygame.KEYDOWN:
            if main_menu == "Name":
                if event.key == pygame.K_RETURN:
                    if name.strip() != "":
                        main_menu = "main"  
                elif event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif event.unicode.isalpha() and len(name) < 12:
                    name += event.unicode
            elif main_menu == "game":
                if event.key == pygame.K_ESCAPE and main_menu == "game":
                    main_menu = "Pause"
                if event.key == pygame.K_RIGHT and letzte_bewegungsrichtung != "Links":
                    Richtung = "Rechts"
                if event.key == pygame.K_LEFT and letzte_bewegungsrichtung != "Rechts" and letzte_bewegungsrichtung != "Stop":
                    Richtung = "Links"
                if event.key == pygame.K_UP and letzte_bewegungsrichtung != "Unten":
                    Richtung = "Oben"
                if event.key == pygame.K_DOWN and letzte_bewegungsrichtung != "Oben":
                    Richtung = "Unten"
        if event.type == pygame.QUIT:
            Spiel = False


    lautstärke = lautstärke_slider.get_value() / 100
    pygame.mixer.music.set_volume(lautstärke)   

    # Alles anzeigen
    pygame.display.flip()

    # FPS
    uhr = pygame.time.Clock()
    uhr.tick(60)

pygame.quit()
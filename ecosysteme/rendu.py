"""Tout ce qui sert a DESSINER. Aucune regle de la simulation ici."""
import random
import numpy as np
import pygame
import agents
from environment import ARIDE, PRAIRIE, FORET, EAU, NOURRITURE_MAX, Meteo

TAILLE_CASE = 16
LARGEUR_PANNEAU = 260

# Defini par la reproduction dans agents.py ; 50 en attendant
AGE_ADULTE = getattr(agents, "AGE_ADULTE", 50)

# --- Couleurs ---
COULEURS = {
    ARIDE: (222, 196, 142),
    PRAIRIE: (134, 192, 96),
    FORET: (74, 140, 80),
    EAU: (74, 144, 200),
}
COULEURS_VIDE = {
    ARIDE: (232, 216, 180),
    PRAIRIE: (198, 192, 142),
    FORET: (158, 158, 118),
    EAU: (74, 144, 200),
}
RIVE = (238, 222, 170)
FOND = (30, 38, 44)
CARTE_PANNEAU = (44, 54, 62)
TEXTE = (240, 240, 235)
TEXTE_DOUX = (160, 172, 178)
BLANC_LAPIN = (250, 248, 244)
ORANGE_RENARD = (238, 124, 42)
ROUGE_FAIM = (214, 70, 60)
NOIR = (35, 30, 30)

COULEURS_METEO = {
    Meteo.PLUIE: (74, 144, 200),
    Meteo.NORMALE: (96, 160, 90),
    Meteo.SECHERESSE: (208, 120, 50),
}
NOMS_METEO = {
    Meteo.PLUIE: "Pluie",
    Meteo.NORMALE: "Normale",
    Meteo.SECHERESSE: "Sécheresse",
}


def melanger(c1, c2, ratio):
    ratio = max(0, min(ratio, 1))
    return (
        int(c1[0] + (c2[0] - c1[0]) * ratio),
        int(c1[1] + (c2[1] - c1[1]) * ratio),
        int(c1[2] + (c2[2] - c1[2]) * ratio),
    )


# --- La carte ---
def creer_decor(largeur, hauteur):
    # un nombre fixe entre 0 et 1 par case : nuance de couleur et position des arbres
    return np.random.rand(hauteur, largeur)


def dessiner_carte(fenetre, terrain, nourriture, decor):
    hauteur, largeur = terrain.shape
    t = TAILLE_CASE

    for y in range(hauteur):
        for x in range(largeur):
            type_terrain = terrain[y, x]
            maximum = NOURRITURE_MAX[type_terrain]
            ratio = nourriture[y, x] / maximum if maximum > 0 else 0
            couleur = melanger(COULEURS_VIDE[type_terrain], COULEURS[type_terrain], ratio)
            couleur = melanger(couleur, (0, 0, 0), decor[y, x] * 0.06)
            pygame.draw.rect(fenetre, couleur, (x * t, y * t, t, t))

            if type_terrain == EAU:
                dessiner_rives(fenetre, terrain, x, y)

    # les arbres apres toutes les cases, pour ne pas etre recouverts
    for y in range(hauteur):
        for x in range(largeur):
            if terrain[y, x] == FORET and decor[y, x] > 0.55:
                dessiner_arbre(fenetre, x * t + t // 2, y * t + t // 2,
                               nourriture[y, x] / NOURRITURE_MAX[FORET])


def dessiner_rives(fenetre, terrain, x, y):
    hauteur, largeur = terrain.shape
    t = TAILLE_CASE
    bords = [
        (0, -1, (x * t, y * t, t, 3)),
        (0, 1, (x * t, y * t + t - 3, t, 3)),
        (-1, 0, (x * t, y * t, 3, t)),
        (1, 0, (x * t + t - 3, y * t, 3, t)),
    ]
    for dx, dy, rectangle in bords:
        vx, vy = x + dx, y + dy
        if 0 <= vx < largeur and 0 <= vy < hauteur and terrain[vy, vx] != EAU:
            pygame.draw.rect(fenetre, RIVE, rectangle)


def dessiner_arbre(fenetre, cx, cy, ratio):
    feuillage = melanger((150, 140, 90), (38, 98, 54), ratio)
    pygame.draw.rect(fenetre, (104, 76, 50), (cx - 1, cy + 3, 3, 5))
    pygame.draw.circle(fenetre, feuillage, (cx, cy - 1), 6)
    pygame.draw.circle(fenetre, melanger(feuillage, (255, 255, 255), 0.15), (cx - 2, cy - 3), 2)


# --- Les animaux ---
def taille_animal(animal):
    # un bebe est dessine plus petit ; sans attribut age, c'est un adulte
    age = getattr(animal, "age", AGE_ADULTE)
    return 0.6 if age < AGE_ADULTE else 1.0


def position_ecran(animal, progression):
    # progression va de 0 (ancienne case) a 1 (nouvelle case)
    ancien_x = getattr(animal, "ancien_x", animal.x)
    ancien_y = getattr(animal, "ancien_y", animal.y)
    x = ancien_x + (animal.x - ancien_x) * progression
    y = ancien_y + (animal.y - ancien_y) * progression
    return (
        int(x * TAILLE_CASE + TAILLE_CASE // 2),
        int(y * TAILLE_CASE + TAILLE_CASE // 2),
    )


def dessiner_lapin(fenetre, lapin, progression=1):
    cx, cy = position_ecran(lapin, progression)
    e = taille_animal(lapin)
    couleur = melanger(ROUGE_FAIM, BLANC_LAPIN, lapin.energie / 100)

    for cote in (-1, 1):
        oreille = pygame.Rect(0, 0, int(5 * e), int(11 * e))
        oreille.center = (cx + cote * int(3 * e), cy - int(7 * e))
        pygame.draw.ellipse(fenetre, NOIR, oreille.inflate(2, 2))
        pygame.draw.ellipse(fenetre, couleur, oreille)
    pygame.draw.circle(fenetre, NOIR, (cx, cy + 1), int(7 * e) + 1)
    pygame.draw.circle(fenetre, couleur, (cx, cy + 1), int(7 * e))
    for cote in (-1, 1):
        pygame.draw.circle(fenetre, NOIR, (cx + cote * int(3 * e), cy), 1)
    pygame.draw.circle(fenetre, (236, 140, 150), (cx, cy + int(3 * e)), 1)


def dessiner_renard(fenetre, renard, progression=1):
    cx, cy = position_ecran(renard, progression)
    e = taille_animal(renard)
    couleur = melanger((120, 62, 30), ORANGE_RENARD, renard.energie / 100)

    def p(dx, dy):
        return (cx + int(dx * e), cy + int(dy * e))

    # tete en pointe vers le bas, avec deux oreilles
    tete = [p(-9, -10), p(-3, -5), p(3, -5), p(9, -10), p(9, 0), p(0, 10), p(-9, 0)]
    pygame.draw.polygon(fenetre, couleur, tete)
    pygame.draw.polygon(fenetre, (252, 240, 226), [p(-7, 2), p(0, 4), p(7, 2), p(0, 10)])
    pygame.draw.polygon(fenetre, NOIR, tete, 1)
    pygame.draw.circle(fenetre, NOIR, p(-4, -1), 1)
    pygame.draw.circle(fenetre, NOIR, p(4, -1), 1)
    pygame.draw.circle(fenetre, NOIR, p(0, 8), 2)


# --- Les effets de la meteo ---
class EffetsMeteo:
    def __init__(self, largeur, hauteur, nombre_gouttes=220):
        self.largeur = largeur
        self.hauteur = hauteur
        self.pluie = 0.0         # intensite entre 0 et 1
        self.secheresse = 0.0
        self.voile = pygame.Surface((largeur, hauteur))
        self.gouttes = []        # chaque goutte : [x, y, vitesse]
        for _ in range(nombre_gouttes):
            self.gouttes.append([
                random.uniform(0, largeur), random.uniform(0, hauteur), random.uniform(9, 15),
            ])

    def mettre_a_jour(self, meteo):
        # les effets apparaissent et disparaissent en douceur
        cible_pluie = 1 if meteo == Meteo.PLUIE else 0
        cible_secheresse = 1 if meteo == Meteo.SECHERESSE else 0
        self.pluie += (cible_pluie - self.pluie) * 0.04
        self.secheresse += (cible_secheresse - self.secheresse) * 0.04

        for goutte in self.gouttes:
            goutte[0] -= goutte[2] * 0.25
            goutte[1] += goutte[2]
            if goutte[1] > self.hauteur or goutte[0] < 0:
                goutte[0] = random.uniform(0, self.largeur * 1.2)
                goutte[1] = random.uniform(-40, 0)

    def dessiner(self, fenetre):
        self.dessiner_voile(fenetre, (30, 60, 110), 70 * self.pluie)
        self.dessiner_voile(fenetre, (240, 140, 40), 60 * self.secheresse)

        # plus la pluie est intense, plus on dessine de gouttes
        fenetre.set_clip((0, 0, self.largeur, self.hauteur))    # pas sur le panneau
        for x, y, vitesse in self.gouttes[:int(len(self.gouttes) * self.pluie)]:
            pygame.draw.line(fenetre, (190, 215, 240), (x, y), (x - 3, y + vitesse))
        fenetre.set_clip(None)

    def dessiner_voile(self, fenetre, couleur, transparence):
        if transparence < 1:
            return
        self.voile.fill(couleur)
        self.voile.set_alpha(int(transparence))
        fenetre.blit(self.voile, (0, 0))


# --- Textes et boutons ---
POLICES = {}


def police(taille):
    # on garde chaque police en memoire au lieu de la recharger a chaque image
    if taille not in POLICES:
        POLICES[taille] = pygame.font.Font(None, taille)
    return POLICES[taille]


def ecrire(fenetre, texte, x, y, taille=22, couleur=TEXTE):
    fenetre.blit(police(taille).render(texte, True, couleur), (x, y))


def ecrire_centre(fenetre, texte, centre, taille=22, couleur=TEXTE):
    image = police(taille).render(texte, True, couleur)
    fenetre.blit(image, image.get_rect(center=centre))


def dessiner_bouton(fenetre, rectangle, texte, fond=CARTE_PANNEAU, couleur=TEXTE):
    if rectangle.collidepoint(pygame.mouse.get_pos()):
        fond = melanger(fond, (255, 255, 255), 0.12)    # plus clair au survol
    pygame.draw.rect(fenetre, fond, rectangle, border_radius=8)
    ecrire_centre(fenetre, texte, rectangle.center, 22, couleur)


# --- Le panneau ---
def boutons_meteo(x_panneau):
    # un rectangle cliquable par meteo
    return {
        meteo: pygame.Rect(x_panneau + 16, 202 + i * 34, LARGEUR_PANNEAU - 32, 30)
        for i, meteo in enumerate(Meteo)
    }


def boutons_commandes(x_panneau):
    x = x_panneau + 16
    return {
        "pause": pygame.Rect(x, 532, 100, 32),
        "moins": pygame.Rect(x + 108, 532, 32, 32),
        "plus": pygame.Rect(x + 196, 532, 32, 32),
        "recommencer": pygame.Rect(x, 570, LARGEUR_PANNEAU - 32, 32),
    }


def dessiner_panneau(fenetre, x, simulation, en_pause, vitesse):
    largeur = LARGEUR_PANNEAU - 32
    pygame.draw.rect(fenetre, FOND, (x, 0, LARGEUR_PANNEAU, fenetre.get_height()))
    ecrire(fenetre, "Écosystème", x + 16, 14, 34)
    ecrire(fenetre, f"Tour {simulation.tour}", x + 16, 42, 20, TEXTE_DOUX)

    # populations
    demi = (largeur - 10) // 2
    compteurs = [
        ("Lapins", len(simulation.lapins), BLANC_LAPIN),
        ("Renards", len(simulation.renards), ORANGE_RENARD),
    ]
    for i, (nom, nombre, couleur) in enumerate(compteurs):
        cx = x + 16 + i * (demi + 10)
        pygame.draw.rect(fenetre, CARTE_PANNEAU, (cx, 64, demi, 74), border_radius=8)
        ecrire(fenetre, nom, cx + 12, 74, 20, TEXTE_DOUX)
        ecrire(fenetre, str(nombre), cx + 12, 94, 46, couleur)
    ecrire(fenetre, f"Naissances : {simulation.naissances}", x + 16, 148, 20, TEXTE_DOUX)

    # meteo
    ecrire(fenetre, "Météo", x + 16, 178, 24)
    for i, (meteo, rectangle) in enumerate(boutons_meteo(x).items()):
        active = meteo == simulation.meteo
        dessiner_bouton(
            fenetre, rectangle, f"{i + 1}   {NOMS_METEO[meteo]}",
            COULEURS_METEO[meteo] if active else CARTE_PANNEAU,
            TEXTE if active else TEXTE_DOUX,
        )
    ecrire(fenetre, f"Température : {simulation.temperature:.1f} °C", x + 16, 312, 20, TEXTE_DOUX)
    ecrire(fenetre, f"Humidité du sol : {np.mean(simulation.eau):.0f} %", x + 16, 331, 20, TEXTE_DOUX)

    # courbe
    ecrire(fenetre, "Populations", x + 16, 360, 24)
    dessiner_courbes(fenetre, pygame.Rect(x + 16, 382, largeur, 138), simulation.historique)

    # commandes
    boutons = boutons_commandes(x)
    dessiner_bouton(fenetre, boutons["pause"], "Reprendre" if en_pause else "Pause")
    dessiner_bouton(fenetre, boutons["moins"], "-")
    dessiner_bouton(fenetre, boutons["plus"], "+")
    ecrire_centre(fenetre, str(vitesse), (x + 184, 542), 24)
    ecrire_centre(fenetre, "tours/s", (x + 184, 557), 16, TEXTE_DOUX)
    dessiner_bouton(fenetre, boutons["recommencer"], "Recommencer")
    ecrire_centre(fenetre, "Échap : retour à l'accueil", (x + LARGEUR_PANNEAU // 2, 620), 18, TEXTE_DOUX)


def dessiner_courbes(fenetre, zone, historique):
    pygame.draw.rect(fenetre, CARTE_PANNEAU, zone, border_radius=8)
    if len(historique) < 2:
        return
    maximum = max(max(lapins, renards) for lapins, renards in historique)
    maximum = max(maximum, 10)
    ecrire(fenetre, f"max {maximum}", zone.x + 8, zone.y + 6, 18, TEXTE_DOUX)

    interieur = zone.inflate(-16, -44)
    interieur.y += 14
    for espece, couleur in [(0, BLANC_LAPIN), (1, ORANGE_RENARD)]:
        points = []
        for i, valeurs in enumerate(historique):
            px = interieur.x + i * interieur.width / (len(historique) - 1)
            py = interieur.bottom - valeurs[espece] / maximum * interieur.height
            points.append((px, py))
        pygame.draw.lines(fenetre, couleur, False, points, 2)


# --- Accueil et pause ---
def dessiner_pause(fenetre, largeur_carte):
    cadre = pygame.Rect(0, 0, 150, 40)
    cadre.midtop = (largeur_carte // 2, 16)
    pygame.draw.rect(fenetre, FOND, cadre, border_radius=20)
    ecrire_centre(fenetre, "En pause", cadre.center, 26)


def bouton_commencer(fenetre):
    rectangle = pygame.Rect(0, 0, 220, 50)
    rectangle.center = (fenetre.get_width() // 2, 330)
    return rectangle


def dessiner_accueil(fenetre):
    # un voile sombre sur la carte, puis les textes par-dessus
    voile = pygame.Surface(fenetre.get_size())
    voile.fill(FOND)
    voile.set_alpha(215)
    fenetre.blit(voile, (0, 0))

    milieu = fenetre.get_width() // 2
    ecrire_centre(fenetre, "Écosystème artificiel", (milieu, 175), 76)
    ecrire_centre(fenetre, "Émergence et adaptation dans un système complexe", (milieu, 235), 28, TEXTE_DOUX)
    dessiner_bouton(fenetre, bouton_commencer(fenetre), "Commencer", COULEURS_METEO[Meteo.NORMALE])

    commandes = [
        ("Espace", "pause / reprendre"),
        ("Flèches gauche et droite", "vitesse"),
        ("1   2   3", "pluie, normale, sécheresse"),
        ("R", "recommencer avec une nouvelle carte"),
        ("Échap", "retour à l'accueil"),
    ]
    for i, (touche, role) in enumerate(commandes):
        y = 420 + i * 30
        image = police(22).render(touche, True, TEXTE)
        fenetre.blit(image, image.get_rect(topright=(milieu - 20, y)))
        ecrire(fenetre, role, milieu + 20, y, 22, TEXTE_DOUX)
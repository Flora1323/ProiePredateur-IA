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


# --- Le panneau ---
def ecrire(fenetre, texte, x, y, taille=22, couleur=TEXTE):
    police = pygame.font.Font(None, taille)
    fenetre.blit(police.render(texte, True, couleur), (x, y))


def boutons_meteo(x_panneau):
    # un rectangle cliquable par meteo
    return {
        meteo: pygame.Rect(x_panneau + 16, 222 + i * 38, LARGEUR_PANNEAU - 32, 32)
        for i, meteo in enumerate(Meteo)
    }


def dessiner_panneau(fenetre, x, infos):
    hauteur = fenetre.get_height()
    largeur = LARGEUR_PANNEAU - 32
    pygame.draw.rect(fenetre, FOND, (x, 0, LARGEUR_PANNEAU, hauteur))
    ecrire(fenetre, "Écosystème", x + 16, 16, 34)
    ecrire(fenetre, f"Tour {infos['tour']}", x + 16, 44, 20, TEXTE_DOUX)

    # populations
    demi = (largeur - 10) // 2
    compteurs = [("Lapins", infos["lapins"], BLANC_LAPIN), ("Renards", infos["renards"], ORANGE_RENARD)]
    for i, (nom, nombre, couleur) in enumerate(compteurs):
        cx = x + 16 + i * (demi + 10)
        pygame.draw.rect(fenetre, CARTE_PANNEAU, (cx, 70, demi, 74), border_radius=8)
        ecrire(fenetre, nom, cx + 12, 80, 20, TEXTE_DOUX)
        ecrire(fenetre, str(nombre), cx + 12, 100, 46, couleur)
    ecrire(fenetre, f"Naissances : {infos['naissances']}", x + 16, 156, 20, TEXTE_DOUX)

    # meteo
    ecrire(fenetre, "Météo", x + 16, 194, 24)
    for i, (meteo, rectangle) in enumerate(boutons_meteo(x).items()):
        active = meteo == infos["meteo"]
        fond = COULEURS_METEO[meteo] if active else CARTE_PANNEAU
        pygame.draw.rect(fenetre, fond, rectangle, border_radius=8)
        ecrire(fenetre, f"{i + 1}   {NOMS_METEO[meteo]}", rectangle.x + 12, rectangle.y + 9, 22,
               TEXTE if active else TEXTE_DOUX)

    ecrire(fenetre, f"Température : {infos['temperature']:.1f} °C", x + 16, 346, 20, TEXTE_DOUX)
    ecrire(fenetre, f"Humidité du sol : {infos['humidite']:.0f} %", x + 16, 366, 20, TEXTE_DOUX)

    # courbe
    ecrire(fenetre, "Populations", x + 16, 404, 24)
    dessiner_courbes(fenetre, pygame.Rect(x + 16, 430, largeur, hauteur - 446), infos["historique"])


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

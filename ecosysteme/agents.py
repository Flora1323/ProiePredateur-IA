import random
import numpy as np
from environment import TEMPERATURE_OPTIMALE, calcul_penalite_energie_temperature, EAU

EAU_MAX = 200

def distance(x1, y1, x2, y2): #distance de Manhattan
    return abs(x1 - x2) + abs(y1 - y2)


def signe(n):
    if n > 0:
        return 1
    if n < 0:
        return -1
    return 0


def est_libre(x, y, terrain):
    hauteur, largeur = terrain.shape
    return 0 <= x < largeur and 0 <= y < hauteur and terrain[y, x] != EAU


def chercher_eau(x, y, terrain, vision):
    haut = max(0, y - vision)
    gauche = max(0, x - vision)
    zone = terrain[haut:y + vision + 1, gauche:x + vision + 1]
    cases = [(gauche + cx, haut + cy) for cy, cx in np.argwhere(zone == EAU)]
    if not cases:
        return None
    return min(cases, key=lambda c: distance(x, y, c[0], c[1]))


class Animal:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.energie = 100
        self.eau = EAU_MAX
        self.vision = 5

    def avancer(self, dx, dy, terrain):
        # on essaie la diagonale, puis seulement x, puis seulement y
        for pas_x, pas_y in [(dx, dy), (dx, 0), (0, dy)]:
            if est_libre(self.x + pas_x, self.y + pas_y, terrain):
                self.x += pas_x
                self.y += pas_y
                return

    def aller_vers(self, x, y, terrain):
        self.avancer(signe(x - self.x), signe(y - self.y), terrain)

    def avancer_au_hasard(self, terrain):
        self.avancer(random.choice([-1, 0, 1]), random.choice([-1, 0, 1]), terrain)

    def eau_visible(self, terrain):
        if self.eau < EAU_MAX / 2:      # il a soif
            return chercher_eau(self.x, self.y, terrain, self.vision)
        return None

    def boire(self, terrain):
        if chercher_eau(self.x, self.y, terrain, 1):    # eau sur une case voisine
            self.eau = EAU_MAX

    def est_vivant(self):
        return self.energie > 0 and self.eau > 0
    
    def fuir_inondation(self, terrain):
        if terrain[self.y, self.x] == EAU:
            cases = np.argwhere(terrain != EAU)
            y, x = min(cases, key=lambda c: distance(self.x, self.y, c[1], c[0]))
            self.x = int(x)
            self.y = int(y)


class Lapin(Animal):
    def agir(self, terrain, temperature=TEMPERATURE_OPTIMALE):
        point_eau = self.eau_visible(terrain)
        if point_eau:
            self.aller_vers(point_eau[0], point_eau[1], terrain)
        else:
            self.avancer_au_hasard(terrain)
        self.energie -= 2 + calcul_penalite_energie_temperature(temperature)
        self.eau -= 1
        
    def manger(self, nourriture):
        quantite = min(10, nourriture[self.y, self.x])
        nourriture[self.y, self.x] -= quantite
        self.energie += quantite

class Renard(Animal):
    def agir(self, lapins, terrain, temperature=TEMPERATURE_OPTIMALE):
        point_eau = self.eau_visible(terrain)
        proches = [l for l in lapins if distance(self.x, self.y, l.x, l.y) <= self.vision]

        if point_eau:
            self.aller_vers(point_eau[0], point_eau[1], terrain)
        elif proches:
            cible = min(proches, key=lambda l: distance(self.x, self.y, l.x, l.y))
            self.aller_vers(cible.x, cible.y, terrain)
        else:
            self.avancer_au_hasard(terrain)
        self.energie -= 1 + calcul_penalite_energie_temperature(temperature) # idem pour le renard, il perd de l'énergie à chaque déplacement, plus une pénalité si la température est mauvaise
        self.eau -= 1

    def manger(self, lapins):
        for lapin in lapins:
            if lapin.x == self.x and lapin.y == self.y and lapin.est_vivant():
                self.energie += 40
                lapin.energie = 0
    
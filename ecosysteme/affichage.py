import random
import numpy as np
import pygame
from environment import (
    creer_terrain_lisse, creer_nourriture, faire_repousser,
    Meteo, mettre_a_jour_meteo,
    creer_relief, placer_lacs, mettre_a_jour_part_eau, PART_EAU_NORMALE,
)
from agents import Lapin, Renard, est_libre
from rendu import (
    TAILLE_CASE, LARGEUR_PANNEAU, creer_decor, dessiner_carte,
    dessiner_lapin, dessiner_renard, dessiner_panneau, boutons_meteo,
    EffetsMeteo,
)

LARGEUR = 60
HAUTEUR = 40
TOURS_PAR_SECONDE = 10
IMAGES_PAR_TOUR = 6        # images dessinees pour glisser d'une case a l'autre
POPULATION_MAX = 600      # securite pour que la fenetre reste fluide

LARGEUR_CARTE = LARGEUR * TAILLE_CASE

pygame.init()
pygame.display.set_caption("Écosystème proie-prédateur")
horloge = pygame.time.Clock()
fenetre = pygame.display.set_mode((LARGEUR_CARTE + LARGEUR_PANNEAU, HAUTEUR * TAILLE_CASE))

terrain_sec = creer_terrain_lisse(LARGEUR, HAUTEUR)
relief = creer_relief(LARGEUR, HAUTEUR)
part_eau = PART_EAU_NORMALE
terrain = placer_lacs(terrain_sec, relief, part_eau)
nourriture = creer_nourriture(terrain)
decor = creer_decor(LARGEUR, HAUTEUR)
eau = np.full(terrain.shape, 100.0)
temperature = 20.0
meteo = Meteo.NORMALE

tour = 0
naissances = 0
historique = []           # une paire (lapins, renards) par tour

fond = pygame.Surface(fenetre.get_size())     # carte + panneau, redessines une fois par tour
effets = EffetsMeteo(LARGEUR_CARTE, HAUTEUR * TAILLE_CASE)
image = 0                 # numero de l'image dans le tour en cours


def position_libre():
    while True:
        x = random.randint(0, LARGEUR - 1)
        y = random.randint(0, HAUTEUR - 1)
        if est_libre(x, y, terrain):
            return x, y


def faire_naitre(animaux):
    # utilise la reproduction des qu'elle existe dans agents.py
    bebes = []
    for animal in animaux:
        if len(animaux) + len(bebes) >= POPULATION_MAX:
            break
        if hasattr(animal, "peut_se_reproduire") and animal.peut_se_reproduire():
            bebes.append(animal.se_reproduire())
    return bebes


lapins = []
for _ in range(50):
    x, y = position_libre()
    lapins.append(Lapin(x, y))

renards = []
for _ in range(10):
    x, y = position_libre()
    renards.append(Renard(x, y))

TOUCHES_METEO = {
    pygame.K_1: Meteo.PLUIE,
    pygame.K_2: Meteo.NORMALE,
    pygame.K_3: Meteo.SECHERESSE,
}

en_cours = True
while en_cours:
    # 1. Clavier et souris
    for evenement in pygame.event.get():
        if evenement.type == pygame.QUIT:
            en_cours = False
        elif evenement.type == pygame.KEYDOWN and evenement.key in TOUCHES_METEO:
            meteo = TOUCHES_METEO[evenement.key]
        elif evenement.type == pygame.MOUSEBUTTONDOWN:
            for choix, rectangle in boutons_meteo(LARGEUR_CARTE).items():
                if rectangle.collidepoint(evenement.pos):
                    meteo = choix

    # 2. Un tour de simulation, seulement quand le mouvement precedent est fini
    if image == 0:
        for animal in lapins + renards:
            animal.ancien_x = animal.x
            animal.ancien_y = animal.y

        eau, temperature = mettre_a_jour_meteo(eau, temperature, meteo)
        part_eau = mettre_a_jour_part_eau(part_eau, meteo)
        terrain = placer_lacs(terrain_sec, relief, part_eau)
        for animal in lapins + renards:
            animal.fuir_inondation(terrain)
        nourriture = faire_repousser(
            nourriture, terrain, meteo.facteur_meteo, eau, temperature
        )

        for lapin in lapins:
            lapin.agir(terrain, temperature)
            lapin.manger(nourriture)
            lapin.boire(terrain)

        for renard in renards:
            renard.agir(lapins, terrain, temperature)
            renard.manger(lapins)
            renard.boire(terrain)

        lapins = [lapin for lapin in lapins if lapin.est_vivant()]
        renards = [renard for renard in renards if renard.est_vivant()]

        bebes_lapins = faire_naitre(lapins)
        bebes_renards = faire_naitre(renards)
        lapins += bebes_lapins
        renards += bebes_renards
        naissances += len(bebes_lapins) + len(bebes_renards)

        tour += 1
        historique.append((len(lapins), len(renards)))
        historique = historique[-300:]      # on garde les 300 derniers tours

        dessiner_carte(fond, terrain, nourriture, decor)
        dessiner_panneau(fond, LARGEUR_CARTE, {
            "tour": tour,
            "lapins": len(lapins),
            "renards": len(renards),
            "naissances": naissances,
            "meteo": meteo,
            "temperature": temperature,
            "humidite": np.mean(eau),
            "historique": historique,
        })

    # 3. Le dessin, a chaque image
    image += 1
    progression = image / IMAGES_PAR_TOUR
    fenetre.blit(fond, (0, 0))
    for lapin in lapins:
        dessiner_lapin(fenetre, lapin, progression)
    for renard in renards:
        dessiner_renard(fenetre, renard, progression)
    effets.mettre_a_jour(meteo)
    effets.dessiner(fenetre)
    if image == IMAGES_PAR_TOUR:
        image = 0

    pygame.display.flip()
    horloge.tick(TOURS_PAR_SECONDE * IMAGES_PAR_TOUR)

pygame.quit()
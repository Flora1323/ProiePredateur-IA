"""Les regles du monde, tour par tour. Aucun dessin ici."""
import random
import numpy as np
from environment import (
    creer_terrain_lisse, creer_nourriture, faire_repousser,
    Meteo, mettre_a_jour_meteo,
    creer_relief, placer_lacs, mettre_a_jour_part_eau, PART_EAU_NORMALE,
)
from agents import Lapin, Renard, est_libre

LARGEUR = 60
HAUTEUR = 40
NOMBRE_LAPINS = 50
NOMBRE_RENARDS = 10
POPULATION_MAX = 600      # par espece, pour que la fenetre reste fluide


class Simulation:
    def __init__(self):
        self.terrain_sec = creer_terrain_lisse(LARGEUR, HAUTEUR)
        self.relief = creer_relief(LARGEUR, HAUTEUR)
        self.part_eau = PART_EAU_NORMALE
        self.terrain = placer_lacs(self.terrain_sec, self.relief, self.part_eau)
        self.nourriture = creer_nourriture(self.terrain)
        self.eau = np.full(self.terrain.shape, 100.0)
        self.temperature = 20.0
        self.meteo = Meteo.NORMALE

        self.lapins = [Lapin(*self.position_libre()) for _ in range(NOMBRE_LAPINS)]
        self.renards = [Renard(*self.position_libre()) for _ in range(NOMBRE_RENARDS)]

        self.tour = 0
        self.naissances = 0
        self.historique = [(len(self.lapins), len(self.renards))]

    def position_libre(self):
        while True:
            x = random.randint(0, LARGEUR - 1)
            y = random.randint(0, HAUTEUR - 1)
            if est_libre(x, y, self.terrain):
                return x, y

    def avancer(self):
        """Fait passer un tour."""
        # on retient les anciennes positions, pour que le dessin puisse glisser
        for animal in self.lapins + self.renards:
            animal.ancien_x = animal.x
            animal.ancien_y = animal.y

        self.faire_evoluer_monde()
        self.faire_agir_animaux()

        self.tour += 1
        self.historique.append((len(self.lapins), len(self.renards)))
        self.historique = self.historique[-300:]    # les 300 derniers tours

    def faire_evoluer_monde(self):
        self.eau, self.temperature = mettre_a_jour_meteo(self.eau, self.temperature, self.meteo)
        self.part_eau = mettre_a_jour_part_eau(self.part_eau, self.meteo)
        self.terrain = placer_lacs(self.terrain_sec, self.relief, self.part_eau)
        for animal in self.lapins + self.renards:
            animal.fuir_inondation(self.terrain)
        self.nourriture = faire_repousser(
            self.nourriture, self.terrain, self.meteo.facteur_meteo, self.eau, self.temperature
        )

    def faire_agir_animaux(self):
        for lapin in self.lapins:
            lapin.agir(self.terrain, self.temperature)
            lapin.manger(self.nourriture)
            lapin.boire(self.terrain)

        for renard in self.renards:
            renard.agir(self.lapins, self.terrain, self.temperature)
            renard.manger(self.lapins)
            renard.boire(self.terrain)

        self.lapins = [lapin for lapin in self.lapins if lapin.est_vivant()]
        self.renards = [renard for renard in self.renards if renard.est_vivant()]

        bebes_lapins = self.faire_naitre(self.lapins)
        bebes_renards = self.faire_naitre(self.renards)
        self.lapins += bebes_lapins
        self.renards += bebes_renards
        self.naissances += len(bebes_lapins) + len(bebes_renards)

    def faire_naitre(self, animaux):
        # utilise la reproduction des qu'elle existe dans agents.py
        bebes = []
        for animal in animaux:
            if len(animaux) + len(bebes) >= POPULATION_MAX:
                break
            if hasattr(animal, "peut_se_reproduire") and animal.peut_se_reproduire():
                bebes.append(animal.se_reproduire())
        return bebes
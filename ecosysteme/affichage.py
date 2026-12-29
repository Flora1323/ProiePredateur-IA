import pygame
from environment import Meteo
from simulation import Simulation, LARGEUR, HAUTEUR
from rendu import (
    TAILLE_CASE, LARGEUR_PANNEAU, EffetsMeteo, creer_decor, dessiner_carte,
    dessiner_lapin, dessiner_renard, dessiner_panneau, dessiner_accueil, dessiner_pause,
    boutons_meteo, boutons_commandes, bouton_commencer,
)

IMAGES_PAR_SECONDE = 60
VITESSES = [2, 5, 10, 20]      # tours par seconde
VITESSE_DEPART = 2             # position dans la liste, donc 10

LARGEUR_CARTE = LARGEUR * TAILLE_CASE
HAUTEUR_FENETRE = HAUTEUR * TAILLE_CASE

TOUCHES_METEO = {
    pygame.K_1: Meteo.PLUIE,
    pygame.K_2: Meteo.NORMALE,
    pygame.K_3: Meteo.SECHERESSE,
}
TOUCHES_COMMANDES = {
    pygame.K_SPACE: "pause",
    pygame.K_LEFT: "moins",
    pygame.K_RIGHT: "plus",
    pygame.K_r: "recommencer",
}


class Application:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Écosystème proie-prédateur")
        self.fenetre = pygame.display.set_mode((LARGEUR_CARTE + LARGEUR_PANNEAU, HAUTEUR_FENETRE))
        self.horloge = pygame.time.Clock()
        self.fond = pygame.Surface((LARGEUR_CARTE, HAUTEUR_FENETRE))    # la carte, redessinee a chaque tour
        self.en_cours = True
        self.ecran = "accueil"            # "accueil" ou "simulation"
        self.vitesse = VITESSE_DEPART
        self.recommencer()

    def recommencer(self):
        self.simulation = Simulation()
        self.decor = creer_decor(LARGEUR, HAUTEUR)
        self.effets = EffetsMeteo(LARGEUR_CARTE, HAUTEUR_FENETRE)
        self.en_pause = False
        self.progression = 0.0            # avancement du mouvement, de 0 a 1
        self.dessiner_fond()

    def dessiner_fond(self):
        dessiner_carte(self.fond, self.simulation.terrain, self.simulation.nourriture, self.decor)

    # --- Clavier et souris ---
    def commander(self, commande):
        if commande == "pause":
            self.en_pause = not self.en_pause
        elif commande == "moins":
            self.vitesse = max(self.vitesse - 1, 0)
        elif commande == "plus":
            self.vitesse = min(self.vitesse + 1, len(VITESSES) - 1)
        elif commande == "recommencer":
            self.recommencer()

    def gerer_evenement(self, evenement):
        if evenement.type == pygame.QUIT:
            self.en_cours = False
        elif self.ecran == "accueil":
            self.gerer_accueil(evenement)
        elif evenement.type == pygame.KEYDOWN:
            if evenement.key in TOUCHES_METEO:
                self.simulation.meteo = TOUCHES_METEO[evenement.key]
            elif evenement.key in TOUCHES_COMMANDES:
                self.commander(TOUCHES_COMMANDES[evenement.key])
            elif evenement.key == pygame.K_ESCAPE:
                self.recommencer()
                self.ecran = "accueil"
        elif evenement.type == pygame.MOUSEBUTTONDOWN and evenement.button == 1:
            for meteo, rectangle in boutons_meteo(LARGEUR_CARTE).items():
                if rectangle.collidepoint(evenement.pos):
                    self.simulation.meteo = meteo
            for commande, rectangle in boutons_commandes(LARGEUR_CARTE).items():
                if rectangle.collidepoint(evenement.pos):
                    self.commander(commande)

    def gerer_accueil(self, evenement):
        touche = evenement.type == pygame.KEYDOWN and evenement.key in (pygame.K_SPACE, pygame.K_RETURN)
        clic = (
            evenement.type == pygame.MOUSEBUTTONDOWN
            and bouton_commencer(self.fenetre).collidepoint(evenement.pos)
        )
        if touche or clic:
            self.ecran = "simulation"

    # --- Le temps qui passe ---
    def mettre_a_jour(self):
        if self.ecran == "accueil" or self.en_pause:
            return
        self.progression += VITESSES[self.vitesse] / IMAGES_PAR_SECONDE
        if self.progression >= 1:
            self.progression -= 1
            self.simulation.avancer()
            self.dessiner_fond()
        self.effets.mettre_a_jour(self.simulation.meteo)

    # --- Le dessin ---
    def dessiner(self):
        self.fenetre.blit(self.fond, (0, 0))
        for lapin in self.simulation.lapins:
            dessiner_lapin(self.fenetre, lapin, self.progression)
        for renard in self.simulation.renards:
            dessiner_renard(self.fenetre, renard, self.progression)
        self.effets.dessiner(self.fenetre)
        if self.en_pause:
            dessiner_pause(self.fenetre, LARGEUR_CARTE)
        dessiner_panneau(
            self.fenetre, LARGEUR_CARTE, self.simulation, self.en_pause, VITESSES[self.vitesse]
        )
        if self.ecran == "accueil":
            dessiner_accueil(self.fenetre)
        pygame.display.flip()

    def lancer(self):
        while self.en_cours:
            for evenement in pygame.event.get():
                self.gerer_evenement(evenement)
            self.mettre_a_jour()
            self.dessiner()
            self.horloge.tick(IMAGES_PAR_SECONDE)
        pygame.quit()


if __name__ == "__main__":
    Application().lancer()
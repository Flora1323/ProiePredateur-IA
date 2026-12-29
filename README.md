# ProiePredateur-IA

Simulation d'un écosystème artificiel : des lapins et des renards vivent sur une île avec de la nourriture, de l'eau et une météo changeante.

**Problématique :** comment des comportements individuels simples, associés à l'apprentissage et à l'évolution, peuvent-ils permettre à un écosystème artificiel de s'adapter aux changements de son environnement et de maintenir un certain équilibre ?

## Installer et lancer le projet

```bash
python3 -m venv venv ou python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
python ecosysteme/affichage.py
```

**Déjà installé avec l'ancien pygame ?** Le projet utilise maintenant `pygame-ce`, car `pygame` plante avec Python 3.14 :

```bash
pip uninstall -y pygame
pip install -r requirements.txt
```

## Commandes

| Touche | Effet |
|---|---|
| Espace | pause / reprendre |
| Flèches gauche et droite | vitesse : 2, 5, 10 ou 20 tours par seconde |
| 1 | pluie |
| 2 | météo normale |
| 3 | sécheresse |
| R | recommencer avec une nouvelle carte |
| Échap | retour à l'accueil |

Sauf le retour à l'accueil, toutes ces commandes ont aussi un bouton dans le panneau de droite.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `environment.py` | terrain, lacs, nourriture, météo |
| `agents.py` | comportement des lapins et des renards |
| `simulation.py` | fait avancer le monde, tour par tour |
| `rendu.py` | dessine la carte, les animaux, le panneau et les effets |
| `affichage.py` | fenêtre, clavier et souris (fichier à lancer) |

La simulation peut tourner sans fenêtre, par exemple pour faire des statistiques :

```python
from simulation import Simulation

simulation = Simulation()
for _ in range(500):
    simulation.avancer()
print(simulation.historique)    # (lapins, renards) des 300 derniers tours
```

## Fonctionnement

### Terrain

La carte fait 60 x 40 cases et elle est différente à chaque partie.

| Terrain | Nourriture maximale | Repousse par tour |
|---|---|---|
| Aride | 20 | 0.1 |
| Prairie | 60 | 0.3 |
| Forêt | 100 | 0.6 |
| Eau | 0 | 0 |

### Animaux

| | Lapin | Renard |
|---|---|---|
| Nombre au départ | 50 | 10 |
| Énergie au départ | 100 | 100 |
| Énergie perdue par tour | 2 | 1 |
| Énergie gagnée en mangeant | jusqu'à 10 par tour | 40 par lapin |
| Vision | 5 cases | 5 cases |

- **Lapin :** s'il a soif et voit de l'eau, il y va. Sinon, il se déplace au hasard. Il mange la nourriture de sa case.
- **Renard :** s'il a soif et voit de l'eau, il y va. Sinon, il chasse le lapin visible le plus proche, ou explore au hasard.
- Un animal meurt quand son énergie ou son eau tombe à 0.

### Eau

- Chaque animal a une réserve de 200, qui baisse de 1 par tour. Il cherche à boire sous 100.
- Il boit dès qu'il est à côté d'un lac, ce qui remplit sa réserve.
- Les animaux ne peuvent pas marcher sur l'eau. Si un lac s'agrandit sous leurs pattes, ils se réfugient sur la case sèche la plus proche.

### Météo

| | 1. Pluie | 2. Normale | 3. Sécheresse |
|---|---|---|---|
| Lacs (part de la carte) | montent vers 12 % | redescendent vers 6 % | descendent vers 1 % |
| Vitesse de repousse | x 1.5 | x 1 | x 0.25 |
| Humidité du sol | augmente | stable | diminue |
| Température | baisse doucement | stable | augmente |

- **Après une sécheresse, seule la pluie remplit les lacs :** repasser en météo normale ne suffit pas.
- L'humidité du sol ralentit aussi la repousse. À 0 %, plus rien ne pousse.
- La végétation pousse mieux entre 15 et 25 °C et s'arrête de pousser en dessous de -5 °C et au-dessus de 45 °C.
- Hors de la plage de 15 à 25 °C, chaque degré d'écart ajoute 0,05 point à la perte d'énergie par tour. À 30 °C, un lapin perd donc 2,25 points au lieu de 2, et un renard 1,25 au lieu de 1.

### Interface

- Les lapins rougissent et les renards s'assombrissent quand ils manquent d'énergie.
- Les cases pâlissent quand leur nourriture est mangée.
- Le panneau affiche les populations, les naissances, la météo et la courbe des 300 derniers tours.

## Ajouter la reproduction

Tout se passe dans `agents.py`. Le reste est déjà branché, à condition d'utiliser exactement ces noms :

| Nom | Type | Rôle |
|---|---|---|
| `AGE_ADULTE` | constante | âge adulte en tours, par exemple 50 |
| `self.age` | attribut | 0 à la naissance, +1 à chaque `agir`. Les animaux de départ commencent à `AGE_ADULTE` |
| `peut_se_reproduire(self)` | méthode | renvoie `True` ou `False` |
| `se_reproduire(self)` | méthode | enlève de l'énergie au parent et renvoie le bébé (`Lapin` ou `Renard`) |

Les bébés sont alors ajoutés, comptés et dessinés en plus petit. Chaque espèce est limitée à 600 animaux (`POPULATION_MAX` dans `simulation.py`).

## Premiers résultats

Observations faites sans reproduction :

- Avec la pluie, les lapins ont tendance à survivre plus longtemps qu'en météo normale.
- En sécheresse, les lapins meurent plus vite et les renards restent plus longtemps.
- Les renards mangent presque tous les lapins, puis meurent de faim.


## Avancement

- [x] Terrain, nourriture et lacs
- [x] Lapins et renards
- [x] Soif et obstacles
- [x] Météo liée aux lacs, à la repousse et à l'énergie
- [x] Interface, animations et commandes
- [ ] Reproduction
- [ ] Fuite des lapins
- [ ] Indicateurs et courbes (biodiversité, extinctions, stabilité)
- [ ] Évolution (gènes et mutations)
- [ ] Agents apprenants (apprentissage par renforcement)
- [ ] Scénario final : longue sécheresse
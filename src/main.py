"""
Główna pętla uruchamiająca symulację gry w życie.

Tworzy instancje modelu, widoku i kontrolera,
a następnie wywołuje metodę `play()`, która uruchamia grę.

Autorzy:
- Mateusz Słomka (s31035)
- Aleksandra Sutyniec (s30621)

Projekt wykonany wspólnie za zgodą prowadzącego.
"""

from pygame import Vector2

from Controller import GameController
from Model import GameModel, TorusCellGrid
from View import PygameView

# Inicjalizacja komponentów gry
size = Vector2(60, 40)
model = GameModel(TorusCellGrid(size))
view = PygameView(size)
controller = GameController(model, view)

# Uruchomienie gry
controller.play()

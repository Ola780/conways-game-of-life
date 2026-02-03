"""
Moduł zawierający klasę `SimulationOptionsMenu`, czyli panel GUI
z przyciskami sterującymi symulacją i podmenu reguł.
"""

import pygame
from pygame import Vector2
from pygame_gui import UIManager
import pygame_gui

from EventEmitter import EventEmitter
from Model import GameModel
from SimulationRulesMenu import SimulationRulesMenu


class SimulationOptionsMenu(EventEmitter):
    """
    Panel GUI zawierający przyciski "Play"/"Pause", "Reset"
    oraz podmenu reguł symulacji. Emituje zdarzenia do kontrolera.
    """

    def __init__(self, ui_manager: UIManager):
        """
        Inicjalizuje panel z przyciskami oraz menu reguł.

        :param ui_manager: menedżer UI wykorzystywany przez pygame_gui
        """
        super().__init__()
        container_size = Vector2(250, 300)
        menu_rect = pygame.Rect(0, 0, container_size.x, container_size.y)
        menu_rect.bottomright = (0, 0)

        self.container = pygame_gui.elements.UIPanel(
            relative_rect=menu_rect,
            anchors={'right': 'right', 'bottom': 'bottom'},
            manager=ui_manager
        )

        self.play_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((0, 0), (container_size.x, 50)),
            text='Play',
            container=self.container,
            manager=ui_manager
        )

        self.reset_button = pygame_gui.elements.UIButton(
            relative_rect=pygame.Rect((0, 160), (container_size.x, 50)),
            text='Reset',
            container=self.container,
            manager=ui_manager
        )

        self.simulation_rules_menu = SimulationRulesMenu(ui_manager, self.container, container_size)

        self.simulation_rules_menu.on("rule_change", lambda event: self.emit("rule_change", event))
        self.simulation_rules_menu.on("update_text_rule", lambda event: self.emit("update_text_rule", event))

    def render(self, model: GameModel):
        """
        Rysuje aktualny stan menu, w tym tekst przycisku Play/Pause.

        :param model: model symulacji, z którego pobierany jest stan
        """
        self.simulation_rules_menu.render(model)
        self.play_button.set_text("Pause" if model.is_simulating else "Play")

    def handle_button_press_event(self, event):
        """
        Obsługuje naciśnięcia przycisków UI i emituje odpowiednie zdarzenia.

        :param event: zdarzenie pygame_gui z kliknięciem
        """
        self.simulation_rules_menu.handle_button_press_event(event)

        if event.ui_element == self.reset_button:
            self.emit("reset", None)
        elif event.ui_element == self.play_button:
            self.emit("toggle_play", None)

    def handle_text_entry_event(self, event):
        """
        Obsługuje wpisywanie tekstu w polu do reguł gry.

        :param event: zdarzenie pygame_gui z tekstem
        """
        self.simulation_rules_menu.handle_text_entry_event(event)

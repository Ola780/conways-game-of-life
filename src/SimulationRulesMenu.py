"""
Moduł z klasą SimulationRulesMenu – podmenu do ustawiania reguł symulacji
w grze w życie. Umożliwia zmianę reguł poprzez kliknięcia oraz wpisywanie tekstu.
"""

import pygame_gui
from pygame import Vector2
import pygame
from pygame_gui import UIManager
from pygame_gui.core import ObjectID
from pygame_gui.elements import UIPanel, UIButton

from EventEmitter import EventEmitter
from Model import GameModel


class SimulationRulesMenu(EventEmitter):
    """
    Panel GUI pozwalający użytkownikowi edytować reguły symulacji
    poprzez przyciski oraz wpisywanie tekstu (np. '23/3').
    Emituje zdarzenia do kontrolera.
    """

    def __init__(self, ui_manager: UIManager, container: UIPanel, container_size: Vector2):
        """
        Tworzy podmenu z przyciskami do edycji reguł oraz polem tekstowym.

        :param ui_manager: menedżer UI z pygame_gui
        :param container: kontener nadrzędny (UIPanel)
        :param container_size: rozmiar kontenera
        """
        super().__init__()
        self.buttons: list[UIButton] = []

        element_size_x = (container_size.x - 5) / 9
        self.wrapper = pygame_gui.elements.UIPanel(
            relative_rect=pygame.Rect((0, 60), (container_size.x, 70)),
            container=container,
            manager=ui_manager,
            object_id=ObjectID(class_id='@no_style')
        )

        self.text_label = pygame_gui.elements.UILabel(
            relative_rect=pygame.Rect((0, 0), (container_size.x, 20)),
            container=self.wrapper,
            manager=ui_manager,
            text="Simulation rules"
        )

        for i in range(2):
            for j in range(9):
                button = pygame_gui.elements.UIButton(
                    relative_rect=pygame.Rect((element_size_x * j, 20 * i + 20), (element_size_x, 20)),
                    text='0',
                    container=self.wrapper,
                    manager=ui_manager,
                )
                button.neighbour_index = (i, j)
                self.buttons.append(button)

        self.text_input = pygame_gui.elements.UITextEntryLine(
            relative_rect=pygame.Rect((0, 130), (container_size.x, 25)),
            container=container,
            manager=ui_manager
        )

    def render(self, model: GameModel):
        """
        Aktualizuje przyciski zgodnie z aktualną regułą w modelu.

        :param model: instancja GameModel
        """
        rule = model.get_rule()
        for i in range(9):
            self.buttons[i].set_text("1" if i in rule.survive else "0")
        for i in range(9):
            self.buttons[i + 9].set_text("1" if i in rule.born else "0")

    def handle_button_press_event(self, event):
        """
        Obsługuje kliknięcia w przyciski reguł i emituje zdarzenie "rule_change".

        :param event: zdarzenie kliknięcia z pygame_gui
        """
        if hasattr(event.ui_element, "neighbour_index"):
            self.emit("rule_change", event.ui_element.neighbour_index)

    def handle_text_entry_event(self, event):
        """
        Obsługuje wpisanie tekstu w pole reguł i emituje zdarzenie "update_text_rule".

        :param event: zdarzenie wpisania tekstu
        """
        self.emit("update_text_rule", event.text)
        self.text_input.set_text("")

"""
Moduł `PygameView` odpowiedzialny za graficzne wyświetlanie stanu gry
oraz przekazywanie zdarzeń wejściowych użytkownika do kontrolera.
"""

from typing import Callable
from pygame import color
from pygame.math import Vector2
import pygame
import pygame_gui
from pygame_gui import UIManager

from EventEmitter import EventEmitter
from Model import GameModel
from SimulationOptionsMenu import SimulationOptionsMenu


class PygameView(EventEmitter):
    """
    Klasa odpowiedzialna za wyświetlanie symulacji gry w życie w oknie Pygame.
    Obsługuje rysowanie siatki, komórek, oraz przekazywanie zdarzeń do kontrolera.

    Emitowane zdarzenia:
    - "rule_change"
    - "toggle_play"
    - "toggle_cell"
    - "reset"
    - "update_text_rule"
    - "exit"
    """

    def __init__(self, grid_size: Vector2, window_size=Vector2(1280, 720)):
        """
        Inicjalizuje okno, GUI, zegar oraz menu opcji symulacji.

        :param grid_size: rozmiar planszy (w komórkach)
        :param window_size: rozmiar okna (w pikselach)
        """
        super().__init__()
        pygame.init()
        pygame.display.set_caption("Cellular automata engine")

        self.grid_size = grid_size
        self.board_size, self.cell_size = self.__get_board_size(window_size)
        self.screen = pygame.display.set_mode(window_size)
        self.clock = pygame.time.Clock()

        self.gui_manager = pygame_gui.UIManager(
            (int(window_size.x), int(window_size.y)), 'theme.json'
        )
        self.simulation_options_menu = SimulationOptionsMenu(self.gui_manager)

        self.simulation_options_menu.on("rule_change", lambda event: self.emit("rule_change", event))
        self.simulation_options_menu.on("toggle_play", lambda event: self.emit("toggle_play", event))
        self.simulation_options_menu.on("reset", lambda event: self.emit("reset", event))
        self.simulation_options_menu.on("update_text_rule", lambda event: self.emit("update_text_rule", event))

        self.prev_frame_mouse_click_event = None

    def render(self, model: GameModel):
        """
        Rysuje bieżący stan gry: siatkę, komórki oraz GUI.

        :param model: obiekt GameModel reprezentujący aktualny stan symulacji
        """
        time_delta = self.clock.tick(60) / 1000
        self.__handle_events()
        self.simulation_options_menu.render(model)
        self.screen.fill("black")

        for i in range(int(self.grid_size.x) + 1):
            pos_x = i * self.cell_size.x
            pygame.draw.line(self.screen, "#303040", (pos_x, 0), (pos_x, self.board_size.y))

        for i in range(int(self.grid_size.y) + 1):
            pos_y = i * self.cell_size.y
            pygame.draw.line(self.screen, "#303040", (0, pos_y), (self.board_size.x, pos_y))

        for y in range(int(self.grid_size.y)):
            for x in range(int(self.grid_size.x)):
                cell_position = Vector2(x, y)
                if model.get_cell(cell_position):
                    screen_position = cell_position.elementwise() * self.cell_size
                    pygame.draw.rect(self.screen, color="#ffffff", rect=pygame.Rect(screen_position, self.cell_size))

        self.gui_manager.update(time_delta)
        self.gui_manager.draw_ui(self.screen)
        pygame.display.flip()

    def on_set_cell(self, cb: Callable):
        """(Metoda niezaimplementowana)"""
        pass

    def dispose(self):
        """
        Zamyka okno gry i kończy działanie Pygame.
        """
        pygame.quit()

    def __get_board_size(self, window_size: Vector2):
        """
        Wylicza rzeczywisty rozmiar planszy i komórek na podstawie rozmiaru okna.

        :param window_size: wymiary okna (piksele)
        :return: (board_size, cell_size)
        """
        ratio = window_size.elementwise() / self.grid_size
        cell_size = Vector2(min(ratio.x, ratio.y), min(ratio.x, ratio.y))
        board_size = cell_size.elementwise() * self.grid_size
        print(f"{board_size=}")
        return board_size, cell_size

    def __handle_resize(self, event):
        """
        Obsługuje zdarzenie zmiany rozmiaru okna i przelicza siatkę.

        :param event: zdarzenie typu VIDEORESIZE
        """
        self.board_size, self.cell_size = self.__get_board_size(Vector2(*event.dict['size']))
        self.gui_manager.set_window_resolution(event.dict['size'])

    def __handle_left_click(self, event):
        """
        Obsługuje kliknięcia myszą i zamienia współrzędne na komórki.

        :param event: zdarzenie kliknięcia
        """
        mouse_pos = Vector2(*event.dict['pos'])
        cell_pos = mouse_pos.elementwise() // self.cell_size
        if cell_pos.x >= self.grid_size.x or cell_pos.y >= self.grid_size.y:
            return
        self.emit("toggle_cell", cell_pos)

    def __handle_events(self):
        """
        Obsługuje wszystkie zdarzenia Pygame i przekazuje odpowiednie dalej.
        """
        events = pygame.event.get()

        if self.prev_frame_mouse_click_event:
            has_button_event = any(e.type == pygame_gui.UI_BUTTON_PRESSED for e in events)
            if not has_button_event:
                self.__handle_left_click(self.prev_frame_mouse_click_event)

        self.prev_frame_mouse_click_event = None

        for event in events:
            if event.type == pygame.QUIT:
                self.emit("exit", None)
            elif event.type == pygame_gui.UI_BUTTON_PRESSED:
                self.simulation_options_menu.handle_button_press_event(event)
            elif event.type == pygame.VIDEORESIZE:
                self.__handle_resize(event)
            elif event.type == pygame.MOUSEBUTTONUP:
                self.prev_frame_mouse_click_event = event
            elif event.type == pygame_gui.UI_TEXT_ENTRY_FINISHED:
                self.simulation_options_menu.handle_text_entry_event(event)

            self.gui_manager.process_events(event)

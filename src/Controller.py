from pygame import Vector2

from Model import GameModel, Rule
from View import PygameView


class GameController:
    """
    Główna klasa kontrolera, która zarządza logiką symulacji
    oraz komunikacją pomiędzy modelem a widokiem.
    """

    def __init__(self, model: GameModel, view: PygameView):
        """
        Inicjalizuje kontroler z podanym modelem i widokiem.

        :param model: instancja klasy GameModel zawierająca logikę gry
        :param view: instancja klasy PygameView odpowiedzialna za interfejs graficzny
        """
        self.model = model
        self.view = view
        self.is_running = True
        self.model.set_rule(Rule.create_rule("23/3"))

    def __handle_exit(self, event):
        """
        Obsługuje zdarzenie wyjścia z aplikacji.
        """
        self.is_running = False

    def __handle_toggle_play(self, event):
        """
        Przełącza stan symulacji: gra/stop.
        """
        self.model.set_is_simulating(not self.model.is_simulating)

    def __handle_rule_change(self, rule_index):
        """
        Przełącza aktywność reguły na wskazanym indeksie.

        :param rule_index: indeks reguły do przełączenia
        """
        print(f"Toggled rule {rule_index=}")
        self.model.get_rule().toggle_rule_item(rule_index)

    def __handle_toggle_cell(self, cell_position: Vector2):
        """
        Zmienia stan (żywa/martwa) komórki na podanej pozycji.

        :param cell_position: współrzędne komórki (Vector2)
        """
        print(f"Toggled cell: {cell_position}")
        self.model.set_cell(cell_position, not self.model.get_cell(cell_position))

    def __handle_reset(self, event):
        """
        Resetuje siatkę komórek w modelu.
        """
        self.model.cell_grid.reset()

    def __handle_update_text_rule(self, text: str):
        """
        Aktualizuje regułę gry na podstawie wpisanego tekstu.

        :param text: nowa reguła w formacie np. "23/3"
        """
        self.model.set_rule(Rule.create_rule(text))

    def play(self):
        """
        Główna pętla gry. Rejestruje obsługiwane zdarzenia
        i uruchamia symulację do momentu zamknięcia aplikacji.
        """
        self.view.on("exit", self.__handle_exit)
        self.view.on("toggle_play", self.__handle_toggle_play)
        self.view.on("rule_change", self.__handle_rule_change)
        self.view.on("toggle_cell", self.__handle_toggle_cell)
        self.view.on("reset", self.__handle_reset)
        self.view.on("update_text_rule", self.__handle_update_text_rule)

        while self.is_running:
            self.model.simulate()
            self.view.render(self.model)
        self.view.dispose()

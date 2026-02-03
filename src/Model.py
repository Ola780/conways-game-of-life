"""
Moduł zawierający model logiki gry w życie:
- struktury danych do przechowywania siatki komórek,
- klasy reguł (Rule),
- główną klasę modelu symulacji (GameModel).
"""

from abc import ABC, abstractmethod
import copy
from pygame import Vector2


class CellGrid(ABC):
    """
    Abstrakcyjna klasa bazowa reprezentująca siatkę komórek.
    """

    @abstractmethod
    def get_cell_at(self, pos: Vector2) -> bool:
        """
        Zwraca stan komórki w danej pozycji.

        :param pos: pozycja komórki (Vector2)
        :return: True jeśli komórka żyje, False w przeciwnym razie
        """
        pass

    @abstractmethod
    def count_alive_neighbours(self, pos: Vector2) -> int:
        """
        Zlicza żyjących sąsiadów komórki.

        :param pos: pozycja komórki (Vector2)
        :return: liczba żyjących sąsiadów
        """
        pass

    @abstractmethod
    def set_cell_at(self, pos: Vector2, new_val) -> None:
        """
        Ustawia stan komórki w danej pozycji.

        :param pos: pozycja komórki (Vector2)
        :param new_val: True jeśli komórka ma żyć, False jeśli umrzeć
        """
        pass

    @abstractmethod
    def copy(self):
        """
        Zwraca głęboką kopię siatki komórek.
        """
        pass

    @abstractmethod
    def get_size(self) -> Vector2:
        """
        Zwraca rozmiar siatki.

        :return: wektor (Vector2) z szerokością i wysokością
        """
        pass

    @abstractmethod
    def reset(self) -> None:
        """
        Resetuje stan wszystkich komórek do wartości False (martwe).
        """
        pass


class TorusCellGrid(CellGrid):
    """
    Konkretna implementacja CellGrid z topologią torusa (zapętlenie brzegów).
    """

    def __init__(self, size: Vector2):
        """
        Tworzy nową siatkę o zadanym rozmiarze.

        :param size: rozmiar siatki (Vector2)
        """
        self.size = size
        self.elements = [[False for _ in range(int(size.x))] for _ in range(int(size.y))]

    def get_cell_at(self, pos: Vector2) -> bool:
        """
        Zwraca stan komórki w pozycji (z zapętleniem).

        :param pos: pozycja komórki
        :return: True jeśli żywa, False jeśli martwa
        """
        cell_pos = pos.elementwise() % self.size
        return self.elements[int(cell_pos.y)][int(cell_pos.x)]

    def set_cell_at(self, pos: Vector2, new_val) -> None:
        """
        Ustawia stan komórki w pozycji (z zapętleniem).

        :param pos: pozycja komórki
        :param new_val: nowy stan (bool)
        """
        cell_pos = pos.elementwise() % self.size
        self.elements[int(cell_pos.y)][int(cell_pos.x)] = new_val

    def get_size(self) -> Vector2:
        """
        Zwraca rozmiar siatki.
        """
        return self.size

    def copy(self):
        """
        Tworzy kopię tej siatki.
        """
        return copy.deepcopy(self)

    def count_alive_neighbours(self, pos: Vector2) -> int:
        """
        Liczy sąsiadujące żywe komórki (z zapętleniem siatki).

        :param pos: pozycja komórki
        :return: liczba żywych sąsiadów
        """
        neighbours_indexes = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1), (1, 0),  (1, 1)
        ]
        count = 0
        for x_ind, y_ind in neighbours_indexes:
            new_x = (int(pos.x) + x_ind) % int(self.size.x)
            new_y = (int(pos.y) + y_ind) % int(self.size.y)
            if self.elements[new_y][new_x]:
                count += 1
        return count

    def reset(self):
        """
        Ustawia wszystkie komórki jako martwe.
        """
        for y in range(int(self.size.y)):
            for x in range(int(self.size.x)):
                self.elements[y][x] = False


class Rule:
    """
    Klasa reprezentująca regułę gry (np. 23/3).
    """

    def __init__(self, survive_str: str, born_str: str):
        """
        Tworzy nową regułę na podstawie ciągów znaków.

        :param survive_str: cyfry określające przetrwanie (np. '23')
        :param born_str: cyfry określające narodziny (np. '3')
        """
        self.survive = set(int(d) for d in survive_str)
        self.born = set(int(d) for d in born_str)

    def __call__(self, state: bool, alive_neighbours: int) -> bool:
        """
        Zwraca nowy stan komórki w zależności od reguły i sąsiadów.

        :param state: aktualny stan komórki (True/False)
        :param alive_neighbours: liczba żywych sąsiadów
        :return: True jeśli komórka żyje dalej lub się narodzi
        """
        return alive_neighbours in (self.survive if state else self.born)

    def toggle_rule_item(self, rule_index: tuple[int, int]):
        """
        Włącza/wyłącza daną wartość reguły (narodziny lub przeżycie).

        :param rule_index: (0 lub 1, wartość), gdzie 0 – przeżycie, 1 – narodziny
        """
        row, val = rule_index
        if row == 1:
            self.born ^= {val}
        elif row == 0:
            self.survive ^= {val}

    def to_text(self):
        """
        Zwraca regułę w formacie tekstowym (np. '23/3').
        """
        return f"{''.join(str(i) for i in self.survive)}/{''.join(str(i) for i in self.born)}"

    @staticmethod
    def create_rule(rule_str: str):
        """
        Tworzy nową regułę na podstawie tekstu (np. '23/3').

        :param rule_str: reguła w formacie 'survive/born'
        :return: instancja klasy Rule
        """
        survive_string, born_string = rule_str.split('/')
        return Rule(survive_string, born_string)


class GameModel:
    """
    Główna klasa modelu gry – przechowuje siatkę, stan i reguły symulacji.
    """

    def __init__(self, cell_grid: CellGrid):
        """
        Inicjalizuje model z daną siatką komórek.

        :param cell_grid: instancja klasy CellGrid
        """
        self.current_rule = None
        self.cell_grid = cell_grid
        self.is_simulating = False

    def set_rule(self, rule: Rule):
        """
        Ustawia regułę gry.

        :param rule: instancja klasy Rule
        """
        self.current_rule = rule

    def get_rule(self) -> Rule:
        """
        Zwraca bieżącą regułę.
        """
        return self.current_rule

    def simulate(self):
        """
        Wykonuje jedną iterację symulacji.
        """
        if not self.is_simulating:
            return

        new_grid = self.cell_grid.copy()
        size = self.cell_grid.get_size()

        for y in range(int(size.y)):
            for x in range(int(size.x)):
                pos = Vector2(x, y)
                current_state = self.cell_grid.get_cell_at(pos)
                alive_neighbours = self.cell_grid.count_alive_neighbours(pos)
                new_state = self.current_rule(current_state, alive_neighbours)
                new_grid.set_cell_at(pos, new_state)

        self.cell_grid = new_grid

    def set_state(self, state: CellGrid):
        """
        Ustawia nowy stan siatki komórek.

        :param state: nowa siatka komórek
        """
        self.cell_grid = state

    def set_cell(self, pos: Vector2, cell_value: bool):
        """
        Ustawia pojedynczą komórkę w danej pozycji.

        :param pos: pozycja komórki
        :param cell_value: True jeśli żywa, False jeśli martwa
        """
        self.cell_grid.set_cell_at(pos, cell_value)

    def get_cell(self, pos: Vector2) -> bool:
        """
        Zwraca stan komórki w danej pozycji.

        :param pos: pozycja komórki
        :return: True jeśli żywa
        """
        return self.cell_grid.get_cell_at(pos)

    def set_is_simulating(self, is_playing: bool):
        """
        Ustawia, czy symulacja ma być aktualnie aktywna.

        :param is_playing: True jeśli gra ma się toczyć
        """
        self.is_simulating = is_playing

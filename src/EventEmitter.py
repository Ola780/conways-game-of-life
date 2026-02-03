from collections.abc import Callable


class EventEmitter:
    """
    Prosta implementacja systemu zdarzeń (eventów).
    Pozwala rejestrować funkcje jako nasłuchujące zdarzenia
    i wywoływać je przy emisji danego zdarzenia.
    """

    def __init__(self):
        """
        Inicjalizuje pustą listę nasłuchujących zdarzeń.
        """
        self.events_listeners = []

    def emit(self, event_name: str, event):
        """
        Emituje zdarzenie o podanej nazwie i przekazuje je do odpowiednich nasłuchujących funkcji.

        :param event_name: nazwa zdarzenia do wywołania
        :param event: obiekt zdarzenia, przekazywany jako argument do funkcji nasłuchującej
        """
        for event_listener in self.events_listeners:
            if event_listener[0] == event_name:
                event_listener[1](event)

    def on(self, event_name: str, listener: Callable):
        """
        Rejestruje nową funkcję nasłuchującą na dane zdarzenie.

        :param event_name: nazwa zdarzenia
        :param listener: funkcja (Callable), która ma zostać wywołana przy emisji tego zdarzenia
        """
        self.events_listeners.append((event_name, listener))

    def off(self, event_name: str, event_listener: Callable):
        """
        Usuwa wcześniej zarejestrowaną funkcję nasłuchującą.

        :param event_name: nazwa zdarzenia
        :param event_listener: funkcja, która ma zostać usunięta z nasłuchujących
        """
        self.events_listeners.remove((event_name, event_listener))

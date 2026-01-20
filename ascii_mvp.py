import os
import sys
from typing import Callable
from typing import Type, TypeVar

class AsciiIndexer:
    index: int
    sequence: list[str]

    def __init__(self, sequence = [('0', '9'), ('a', 'z'), ('A', 'Z')]) -> None:
        self.index = 0
        self.sequence = []
        
        for t in sequence:
            self.sequence.extend(range(ord(t[0]), ord(t[1])+1))
        self.sequence = [chr(c) for c in self.sequence]
    
    def reset(self):
        self.index = 0

    def set_curr_index(self, index: int):
        self.index = index

    def set_curr_ascii(self, char: str):
        self.index = self.get_index_by_ascii(char)

    def curr_index(self) -> int:
        return self.index

    def curr_ascii(self) -> str:
        return self.sequence[self.index]

    def next_index(self) -> int:
        return self.index + 1

    def next_ascii(self) -> str:
        return self.sequence[self.index + 1]
    
    def inc(self) -> 'AsciiIndexer':
        self.index += 1
        return self

    def get_index_by_ascii(self, char: str) -> int:
        return self.sequence.index(char)

class ColumnsPrinter:
    columns: list[list[str]]

    def __init__(self) -> None:
        self.columns = [[]]
        self.current_column = 0

    def insert(self, text: str) -> None:
        self.columns[-1].append(text)

    def shift_to_next_column(self) -> None:
        if len(self.columns) > 0 and len(self.columns[-1]) == 0:
            return
        self.columns.append([])

    def print(self, f = sys.stdout, padding = 5):
        widths = []
        rows_count = 0

        for col in self.columns:
            w = 0
            rows_count = max(rows_count, len(col))
            for text in col:
                w = max(w, len(text))
            widths.append(w)
        
        for row_index in range(rows_count):
            for col_index, col in enumerate(self.columns):
                text = col[row_index] if row_index < len(col) else ''
                pad = widths[col_index] - len(text) + padding

                f.write(f'{text}{" " * pad}')
            f.write('\n')

class Screen:
    BACK_CHAR = '0'
    BACK_ACTION_TEXT = f'{BACK_CHAR}. Back'

    HOR_LINE_DOTS_N = 20
    HOR_LINE = f'{"." * HOR_LINE_DOTS_N}\n\n'

    def __init__(self) -> None:
        self.ascii_indexer = AsciiIndexer([('1', '9'), ('a', 'z'), ('A', 'Z')])
        self.columns_printer = ColumnsPrinter()

        self.title = ''
        self.content = ''

        self.callbacks = []
        self.screen_transitions = []

        self.back_action_allowed = True
        self.participate_in_history = True
        self.auto_back_enabled = False

    @staticmethod
    def clear_screen():
        os.system('cls')
        os.system('clear')
    
    def set_title(self, title: str) -> 'Screen':
        self.title = title
        return self

    def set_content(self, content: str) -> 'Screen':
        self.content = content
        return self

    def set_ascii_options(self, options: list[tuple[str, str]]):
        self.ascii_indexer = AsciiIndexer(sequence = options)

    def add_action(self, name: str, callback: Callable | None, screen_transition: 'Screen | None' = None) -> 'Screen':
        self.columns_printer.insert(f'{self.ascii_indexer.curr_ascii()}. {name}')
        self.ascii_indexer.inc()

        self.callbacks.append(callback)
        self.screen_transitions.append(screen_transition)

        return self

    def no_back_action(self):
        self.back_action_allowed = False

    def do_not_participate_in_history(self):
        self.participate_in_history = False
    
    def auto_back(self):
        self.auto_back_enabled = True
        self.back_action_allowed = False

    def new_column(self, column_name: str = '') -> 'Screen':
        self.columns_printer.shift_to_next_column()
        if column_name:
            self.columns_printer.insert(column_name)
        return self
    
    def clear_actions(self):
        self.ascii_indexer = AsciiIndexer([('1', '9'), ('a', 'z'), ('A', 'Z')])
        self.columns_printer = ColumnsPrinter()

        self.callbacks = []
        self.screen_transitions = []

    def update(self):
        pass
    
    def post_update(self):
        pass
    
    def display(self, stream = sys.stdout):
        if self.back_action_allowed:
            if len(self.columns_printer.columns) == 0 or len(self.columns_printer.columns[-1]) == 0 or self.columns_printer.columns[-1][-1] != Screen.BACK_ACTION_TEXT:
                self.columns_printer.insert(Screen.BACK_ACTION_TEXT)

        self.clear_screen()
        stream.write(f'> {self.title}\n')
        stream.write(Screen.HOR_LINE)
        stream.write(f'{self.content}\n\n')
        stream.write(Screen.HOR_LINE)
        self.columns_printer.print(f=stream)

class YesNoScreen(Screen):
    def __init__(self, yes_transition: Screen | None, no_transition: Screen | None, yes_cb: Callable, no_cb: Callable | None = None) -> None:
        super().__init__()

        self.add_action('Yes', yes_cb, yes_transition)
        self.add_action('No', no_cb, no_transition)
        self.no_back_action()
        self.do_not_participate_in_history()

class OkScreen(Screen):
    def __init__(self, message: str | Callable[[], str])-> None:
        super().__init__()
        
        if isinstance(message, str):
            self.set_content(message)
        else:
            self.message_cb = message
        self.do_not_participate_in_history()

    def update(self):
        if hasattr(self, 'message_cb') and self.message_cb:
            self.set_content(self.message_cb())

TScreen = TypeVar("TScreen", bound="Screen")

class ScreensStateMachine:
    current_screen: Screen | None
    history: list[Screen]
    
    def __init__(self) -> None:
        self.current_screen = None
        self.history = []

    def create_screen(
        self,
        screen_type: Type[TScreen] = Screen,
        *args,
        **kwargs,
    ) -> TScreen:
        screen = screen_type(*args, **kwargs)
        return screen
    
    def create_message(self, message: str | Callable[[], str]) -> OkScreen:
        screen = OkScreen(message)
        return screen

    def launch_main_loop(self):
        while self.current_screen: # loop until exit
            self.current_screen.update()
            self.current_screen.display()
            self.current_screen.post_update()

            if self.current_screen.auto_back_enabled:
                if not self.history: # back with no history is exit
                    self.current_screen = None
                    return
                self.current_screen = self.history.pop()
                continue

            back_signal = False

            while True: # loop for valid input
                char = sys.stdin.read(1)
                if self.current_screen.back_action_allowed and char == Screen.BACK_CHAR:
                    if not self.history: # back with no history is exit
                        self.current_screen = None
                        return
                    print(self.history)
                    self.current_screen = self.history.pop()
                    back_signal = True
                    break
                try:
                    index = self.current_screen.ascii_indexer.get_index_by_ascii(char)
                except ValueError:
                    continue

                break
            
            if back_signal:
                continue

            action = self.current_screen.callbacks[index] if index < len(self.current_screen.callbacks) else None
            transition = self.current_screen.screen_transitions[index] if index < len(self.current_screen.screen_transitions) else None
            if action:
                action()
            if transition:
                if self.current_screen.participate_in_history:
                    self.history.append(self.current_screen)
                self.current_screen = transition
                
                in_history = len(self.history) > 0 and self.history[-1] == self.current_screen
                if in_history:
                    self.history.pop()

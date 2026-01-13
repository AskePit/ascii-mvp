import sys
import enum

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

    def setCurrIndex(self, index: int):
        self.index = index

    def setCurrAscii(self, char: str):
        self.index = self.getIndexByAscii(char)

    def currIndex(self) -> int:
        return self.index

    def currAscii(self) -> str:
        return self.sequence[self.index]

    def nextIndex(self) -> int:
        return self.index + 1

    def nextAscii(self) -> str:
        return self.sequence[self.index + 1]
    
    def inc(self) -> 'AsciiIndexer':
        self.index += 1
        return self

    def getIndexByAscii(self, char: str) -> int:
        return self.sequence.index(char)

class ColumnsPrinter:
    columns: list[list[str]]

    def __init__(self) -> None:
        self.columns = [[]]
        self.currentColumn = 0

    def insert(self, text: str) -> None:
        self.columns[-1].append(text)

    def shiftToNextColumn(self) -> None:
        self.columns.append([])

    def print(self, f = sys.stdout, padding = 5):
        widths = []
        rowsCount = 0

        for col in self.columns:
            w = 0
            rowsCount = max(rowsCount, len(col))
            for text in col:
                w = max(w, len(text))
            widths.append(w)
        
        for rowIndex in range(rowsCount):
            for colIndex, col in enumerate(self.columns):
                text = col[rowIndex] if rowIndex < len(col) else ''
                pad = widths[colIndex] - len(text) + padding

                f.write(f'{text}{" " * pad}')
            f.write('\n')

class ScreenActionType(enum.Enum):
    STAY = 0
    BACK_TRANSITION = 1
    CHILD_TRANSITION = 2

class ScreenAction:
    def __init__(self, actionType: ScreenActionType, targetScreen: 'Screen' = None) -> None:
        self.actionType = actionType
        self.targetScreen = targetScreen

class Screen:
    def __init__(self, name: str) -> None:
        self.asciiIndexer = AsciiIndexer()
        self.columnsPrinter = ColumnsPrinter()

        self.name = name
        self.backChar = None
        self.title = ''
        self.content = ''

        self.callbacks = []
        self.screenTransitions = []

    @staticmethod
    def clear():
        sys.stdout.write('\033[2J\033[H')
    
    def setTitle(self, title: str) -> 'Screen':
        self.title = title
        return self
    
    def setContent(self, content: str) -> 'Screen':
        self.content = content
        return self

    def setAsciiOptions(self, options: list[tuple[str, str]]):
        self.asciiIndexer = AsciiIndexer(sequence = options)

    def addAction(self, name: str, callback: callable, screenTransition: 'Screen' = None) -> 'Screen':
        self.columnsPrinter.insert(f'{self.asciiIndexer.currAscii()}. {name}')
        self.asciiIndexer.inc()

        self.callbacks.append(callback)
        self.screenTransitions.append(screenTransition)

        return self
    
    def addBackAction(self, name: str = 'Back') -> 'Screen':
        self.columnsPrinter.insert(f'{self.asciiIndexer.currAscii()}. {name}')
        self.backChar = self.asciiIndexer.currAscii()
        self.asciiIndexer.inc()

        self.callbacks.append(None)
        self.screenTransitions.append(None)

        return self
    
    def newColumn(self) -> 'Screen':
        self.columnsPrinter.shiftToNextColumn()
        return self
    
    def display(self, stream = sys.stdout):
        DOTS_N = 20
        HOR_LINE = f'{"." * DOTS_N}\n\n'

        self.clear()
        stream.write(f'> {self.title}\n')
        stream.write(HOR_LINE)
        stream.write(f'{self.content}\n\n')
        stream.write(HOR_LINE)
        self.columnsPrinter.print(f=stream)

    def launchMainLoop(self):
        while True: # loop until exit
            self.display()
            good = self.waitUsersAction()
            if not good:
                break

    def waitUsersAction(self) -> bool:
        while True: # loop for valid input
            char = sys.stdin.read(1)
            if char == self.backChar:
                return False
            try:
                index = self.asciiIndexer.getIndexByAscii(char)
            except ValueError:
                continue
            
            action = self.callbacks[index] if index < len(self.callbacks) else None
            if action:
                action()
            break
        return True

class ScreensStateMachine:
    screens: list[Screen]
    currentScreen: Screen | None
    history: list[Screen]
    
    def __init__(self) -> None:
        self.screens = []
        self.currentScreen = None
        self.history = []

    def createScreen(self, name: str) -> 'Screen':
        screen = Screen(name)
        self.screens.append(screen)
        return screen

    def launchMainLoop(self):
        while self.currentScreen: # loop until exit
            self.currentScreen.display()

            backSignal = False

            while True: # loop for valid input
                char = sys.stdin.read(1)
                if char == self.currentScreen.backChar:
                    self.currentScreen = self.history.pop()
                    backSignal = True
                    break
                try:
                    index = self.currentScreen.asciiIndexer.getIndexByAscii(char)
                except ValueError:
                    continue

                break
            
            if backSignal:
                continue
                
            action = self.currentScreen.callbacks[index] if index < len(self.currentScreen.callbacks) else None
            transition = self.currentScreen.screenTransitions[index] if index < len(self.currentScreen.screenTransitions) else None
            if action:
                action()
            if transition:
                self.history.append(self.currentScreen)
                self.currentScreen = transition

if __name__ == '__main__':
    sm = ScreensStateMachine()
    main = sm.createScreen("Main")
    main.setTitle("Main Screen")
    main.setContent("Welcome to the main screen!")
    sm.currentScreen = main

    details = sm.createScreen("Details")
    details.setTitle("Details Screen")
    details.setContent("Here are some detailed information.")
    main.addAction("Go to Details", None, screenTransition=details)
    details.addAction("Show secret", lambda: details.setContent("Secret revealed!"))
    details.addBackAction()

    titles = sm.createScreen("Titles")
    titles.setTitle("Titles Screen")
    titles.setContent("List of Titles:\n1. Title One\n2. Title Two\n3. Title Three")
    main.addAction("View Titles", None, screenTransition=titles)
    titles.addBackAction()
    titles.newColumn()
    titles.addAction("Show project name", lambda: titles.setContent("ASCII UI Project"))
    titles.addAction("Show main programmer", lambda: titles.setContent("Askepit"))

    sm.launchMainLoop()

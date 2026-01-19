import sys, os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from ascii_mvp import Screen, ScreensStateMachine

TODOS_FILE = "todos.txt"

# Business Logic
class TodoList:
    def load(self):
        self.todos = []
        if os.path.exists(TODOS_FILE):
            with open(TODOS_FILE, "r") as file:
                self.todos = [line.strip() for line in file.readlines()]

    def save(self):
        with open(TODOS_FILE, "w") as file:
            for todo in self.todos:
                file.write(todo + "\n")

    def add(self, todo):
        self.todos.append(todo)

    def remove(self, todo_index):
        if 0 <= todo_index < len(self.todos):
            self.todos.pop(todo_index)

    def __repr__(self):
        s = ''
        for todo in self.todos:
            s += f"- {todo}\n"
        return s
    __str__ = __repr__

# MVP
def main():
    todo_list = TodoList()
    todo_list.load()

    class TodoListScreen(Screen):
        def update(self):
            self.set_title('Todo List')
            self.set_content(str(todo_list))
    
    class AddTodoScreen(Screen):
        def update(self):
            self.auto_back()
            self.set_content('Enter new todo:')
        
        def post_update(self):
            new_todo = input()
            todo_list.add(new_todo)

    class RemoveTodoScreen(Screen):
        def update(self):
            self.set_content('Enter todo to remove:')
            self.clear_actions()
            for i, todo in enumerate(todo_list.todos, 1):
                self.add_action(todo, lambda i=i: todo_list.remove(i - 1), None)
            self.new_column()
        
    sm = ScreensStateMachine()

    todo_list_screen = sm.create_screen(TodoListScreen)
    add_todo_screen = sm.create_screen(AddTodoScreen)
    remove_todo_screen = sm.create_screen(RemoveTodoScreen)

    todo_list_screen.add_action('Add Todo', None, screen_transition=add_todo_screen)
    todo_list_screen.add_action('Remove Todo', None, screen_transition=remove_todo_screen)
    todo_list_screen.add_action('Save', lambda: todo_list.save(), screen_transition=sm.create_message('Todos saved!'))
    
    sm.current_screen = todo_list_screen
    sm.launch_main_loop()

if __name__ == '__main__':
    main()
    
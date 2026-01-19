# Ascii-mvp

A minimal framework for rapid console-based MVP development in Python.

Ascii-mvp lets you define screens with arbitrary content and actions, and navigate between them using ASCII character input.

It removes the need for GUI libraries so you can focus on the core logic of your product. The console view is intentionally simple and robust, helping you avoid getting stuck in layout work. Its schematic nature makes it easy to design a solid skeleton of screens and flows that can later be reused when moving from an MVP to a full GUI application.

## How to use

Copy ascii_mvp.py to your project and do imports like:

```python
from ascii_mvp import Screen, ScreensStateMachine
```

There are two core entities in the framework:

- `Screen`. Defines a single screen, including its content and available actions.
- `ScreensStateMachine`. Runs the main loop, updates the active screen, and switches between screens based on user input.

### `ScreensStateMachine`

A typical workflow looks like this:

You create a `ScreensStateMachine`, instantiate the required screens, set the startup screen, and then start the state machine.

```python
sm = ScreensStateMachine()

todo_list_screen = sm.create_screen(TodoListScreen)

# here you create more screens and describe their behaviour

sm.current_screen = todo_list_screen
sm.launch_main_loop()
```

That's it.

### `Screen`

`ScreensStateMachine.create_screen()` creates instances of `Screen`. The main `Screen` methods are:

- `Screen.set_title(...)` — sets the screen title.
- `Screen.set_content(...)` — sets the main screen content.
- `Screen.add_action(...)` — defines actions that let the user execute logic and/or switch to other screens.

Example of an add_action call:

```python
todo_list_screen.add_action('Add Todo', callback=None, screen_transition=add_todo_screen)
```

This means the user can trigger the "Add Todo" action, which switches the application to `add_todo_screen` without executing any additional logic.

For more advanced behavior, you can create your own class inheriting from `Screen` and override `__init__`, `update`, or `post_update` to generate dynamic screen content.

### State machine life cycle

The state machine starts from the startup screen and, on each iteration of the main loop, does the following:

- Calls `update` - does nothing by default and is intended to be overridden.
- Calls `display` - renders the screen to the console.
- Calls `post_update` - runs post-render logic; does nothing by default and is intended to be overridden.

Reads user input and executes the selected screen action.

### Example project

For a complete, self-contained example, see the `example_project/` directory, which implements a simple TODO list application.

Example project "screenshots":

*Start application*

```
> Todo List
....................

- Generate documentation
- Buy a lettuce
- Be a good boy
- Fix the window

....................

1. Add Todo
2. Remove Todo
3. Save
0. Back
```

*Choose "Add Todo"*

```
>
....................

Enter new todo:

....................

Save the world!█
```

*Enter new todo*

```
> Todo List
....................

- Generate documentation
- Buy a lettuce
- Be a good boy
- Fix the window
- Save the world!

....................

1. Add Todo
2. Remove Todo
3. Save
0. Back
```

*Choose "Remove Todo"*

```
>
....................

Enter todo to remove:

....................

1. Generate documentation     0. Back
2. Buy a lettuce
3. Be a good boy
4. Fix the window
5. Save the world!
```

*Choose 2 (Buy a lettuce)*

```
> Todo List
....................

- Generate documentation
- Be a good boy
- Fix the window
- Save the world!

....................

1. Add Todo
2. Remove Todo
3. Save
0. Back
```

*Choose "Save"*

```
>
....................

Todos saved!

....................

0. Back
```
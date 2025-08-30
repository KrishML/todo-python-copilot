# Todo Python AI

This project is a simple todo application built with Python. It includes a GUI and web interface, and stores todos in both SQLite and JSON formats.

## Features
- Add, edit, and delete todos
- GUI interface (todo_gui.py)
- Web interface (app.py, Flask)
- Data storage in SQLite (todos.db) and JSON (todos.json)

## File Structure
- app.py: Flask web app
- todo_gui.py: GUI application
- todo.py: Core todo logic
- todos.db: SQLite database
- todos.json: JSON data file
- templates/: HTML templates for web app

## Getting Started
1. Install dependencies:
   ```bash
   pip install flask
   ```
2. Run the web app:
   ```bash
   python app.py
   ```
3. Run the GUI app:
   ```bash
   python todo_gui.py
   ```

## License
MIT


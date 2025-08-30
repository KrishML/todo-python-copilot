# Simple Python Todo Application

import sqlite3
DB_FILE = 'todos.db'

class Todo:
    def __init__(self, id, title, completed):
        self.id = id
        self.title = title
        self.completed = completed

class TodoApp:
    def __init__(self, db_file=DB_FILE):
        self.conn = sqlite3.connect(db_file)
        self.create_table()

    def create_table(self):
        with self.conn:
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS todos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0
                )
            ''')

    def add_todo(self, title):
        with self.conn:
            self.conn.execute('INSERT INTO todos (title, completed) VALUES (?, 0)', (title,))

    def list_todos(self):
        cursor = self.conn.execute('SELECT id, title, completed FROM todos')
        todos = [Todo(id, title, bool(completed)) for id, title, completed in cursor]
        for idx, todo in enumerate(todos, 1):
            status = '✔' if todo.completed else '✗'
            print(f'{idx}. [{status}] {todo.title} (ID: {todo.id})')
        return todos

    def complete_todo(self, index):
        todos = self.list_todos()
        if 0 <= index < len(todos):
            todo_id = todos[index].id
            with self.conn:
                self.conn.execute('UPDATE todos SET completed = 1 WHERE id = ?', (todo_id,))

    def delete_todo(self, index):
        todos = self.list_todos()
        if 0 <= index < len(todos):
            todo_id = todos[index].id
            with self.conn:
                self.conn.execute('DELETE FROM todos WHERE id = ?', (todo_id,))

    def run(self):
        while True:
            print('\nTodo Application')
            print('1. List todos')
            print('2. Add todo')
            print('3. Complete todo')
            print('4. Delete todo')
            print('5. Exit')
            choice = input('Choose an option: ')
            if choice == '1':
                self.list_todos()
            elif choice == '2':
                title = input('Enter todo title: ')
                self.add_todo(title)
            elif choice == '3':
                todos = self.list_todos()
                idx = int(input('Enter todo number to complete: ')) - 1
                self.complete_todo(idx)
            elif choice == '4':
                todos = self.list_todos()
                idx = int(input('Enter todo number to delete: ')) - 1
                self.delete_todo(idx)
            elif choice == '5':
                break
            else:
                print('Invalid choice. Try again.')

if __name__ == '__main__':
    app = TodoApp()
    app.run()

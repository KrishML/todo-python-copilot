import tkinter as tk
from tkinter import messagebox, filedialog
import sqlite3
import csv
import json

DB_FILE = 'todos.db'

class TodoAppGUI:
    def __init__(self, root):
        self.root = root
        self.root.title('Todo Application')
        self.conn = sqlite3.connect(DB_FILE)
        self.create_table()
        self.setup_ui()
        self.refresh_list()

    def create_table(self):
        with self.conn:
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS todos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    completed INTEGER NOT NULL DEFAULT 0,
                    due_date TEXT,
                    priority TEXT,
                    recurring TEXT
                )
            ''')

    def setup_ui(self):
        # Soothing color palette
        bg_main = '#e3f2fd'  # light blue
        bg_entry = '#f8fafc' # very light
        bg_button = '#90caf9' # soft blue
        fg_text = '#37474f'  # deep gray
        fg_label = '#1565c0' # blue accent

        self.root.configure(bg=bg_main)
        self.frame = tk.Frame(self.root, bg=bg_main)
        self.frame.pack(padx=10, pady=10)

        # Search Bar
        tk.Label(self.frame, text='Search:', bg=bg_main, fg=fg_label).grid(row=0, column=0, sticky='e')
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(self.frame, textvariable=self.search_var, width=30, bg=bg_entry, fg=fg_text)
        self.search_entry.grid(row=0, column=1, padx=5)
        self.search_var.trace('w', lambda *args: self.refresh_list())

        # Filter and Sort Dropdowns
        tk.Label(self.frame, text='Status:', bg=bg_main, fg=fg_label).grid(row=0, column=2, padx=2)
        self.filter_status = tk.StringVar(value='All')
        tk.OptionMenu(self.frame, self.filter_status, 'All', 'Completed', 'Incomplete').grid(row=0, column=3, padx=2)
        tk.Label(self.frame, text='Sort by:', bg=bg_main, fg=fg_label).grid(row=0, column=4, padx=2)
        self.sort_by = tk.StringVar(value='ID')
        tk.OptionMenu(self.frame, self.sort_by, 'ID', 'Title').grid(row=0, column=5, padx=2)
        self.filter_status.trace('w', lambda *args: self.refresh_list())
        self.sort_by.trace('w', lambda *args: self.refresh_list())

        # Title
        tk.Label(self.frame, text='Title:', bg=bg_main, fg=fg_label).grid(row=1, column=0, sticky='e')
        self.todo_entry = tk.Entry(self.frame, width=30, bg=bg_entry, fg=fg_text)
        self.todo_entry.grid(row=1, column=1, padx=5)

        # Due Date
        tk.Label(self.frame, text='Due Date (YYYY-MM-DD):', bg=bg_main, fg=fg_label).grid(row=1, column=2, sticky='e')
        self.due_entry = tk.Entry(self.frame, width=15, bg=bg_entry, fg=fg_text)
        self.due_entry.grid(row=1, column=3, padx=5)

        # Priority
        tk.Label(self.frame, text='Priority:', bg=bg_main, fg=fg_label).grid(row=1, column=4, sticky='e')
        self.priority_var = tk.StringVar(value='Medium')
        self.priority_menu = tk.OptionMenu(self.frame, self.priority_var, 'High', 'Medium', 'Low')
        self.priority_menu.grid(row=1, column=5, padx=5)

        # Recurring
        tk.Label(self.frame, text='Recurring:', bg=bg_main, fg=fg_label).grid(row=1, column=6, sticky='e')
        self.recurring_var = tk.StringVar(value='None')
        self.recurring_menu = tk.OptionMenu(self.frame, self.recurring_var, 'None', 'Daily', 'Weekly', 'Monthly')
        self.recurring_menu.grid(row=1, column=7, padx=5)

        # Add Button
        self.add_btn = tk.Button(self.frame, text='Add Todo', command=self.add_todo, bg=bg_button, fg=fg_text)
        self.add_btn.grid(row=1, column=8, padx=5)

        # Listbox
        self.listbox = tk.Listbox(self.frame, width=100, height=10, bg=bg_entry, fg=fg_text, selectbackground='#bbdefb')
        self.listbox.grid(row=2, column=0, columnspan=9, pady=5)
        self.listbox.bind('<Double-Button-1>', self.on_listbox_double_click)

        # Complete and Delete Buttons
        self.complete_btn = tk.Button(self.frame, text='Complete', command=self.complete_todo, bg=bg_button, fg=fg_text)
        self.complete_btn.grid(row=3, column=0, pady=5)
        self.delete_btn = tk.Button(self.frame, text='Delete', command=self.delete_todo, bg=bg_button, fg=fg_text)
        self.delete_btn.grid(row=3, column=1, pady=5)

    def refresh_list(self):
        self.listbox.delete(0, tk.END)
        query = 'SELECT id, title, completed, due_date, priority, recurring FROM todos WHERE 1=1'
        params = []
        status = self.filter_status.get()
        if status == 'Completed':
            query += ' AND completed=1'
        elif status == 'Incomplete':
            query += ' AND completed=0'
        search = self.search_var.get().strip()
        if search:
            query += ' AND title LIKE ?'
            params.append(f'%{search}%')
        sort_field = 'id' if self.sort_by.get() == 'ID' else 'title'
        query += f' ORDER BY {sort_field} ASC'
        cursor = self.conn.execute(query, params)
        for id, title, completed, due_date, priority, recurring in cursor:
            status = '✔' if completed else '✗'
            info = f'{id}: [{status}] {title} | Due: {due_date or "-"} | Priority: {priority or "-"} | Recurring: {recurring or "None"}'
            self.listbox.insert(tk.END, info)

    def add_todo(self):
        title = self.todo_entry.get().strip()
        due_date = self.due_entry.get().strip()
        priority = self.priority_var.get()
        recurring = self.recurring_var.get()
        if title:
            with self.conn:
                self.conn.execute(
                    'INSERT INTO todos (title, completed, due_date, priority, recurring) VALUES (?, 0, ?, ?, ?)',
                    (title, due_date, priority, recurring)
                )
            self.todo_entry.delete(0, tk.END)
            self.due_entry.delete(0, tk.END)
            self.priority_var.set('Medium')
            self.recurring_var.set('None')
            self.refresh_list()
        else:
            messagebox.showwarning('Input Error', 'Please enter a todo title.')

    def on_listbox_double_click(self, event):
        selection = self.listbox.curselection()
        if not selection:
            return
        item = self.listbox.get(selection[0])
        todo_id = int(item.split(':')[0])
        cursor = self.conn.execute('SELECT title, due_date, priority, recurring FROM todos WHERE id = ?', (todo_id,))
        row = cursor.fetchone()
        if row:
            self.edit_todo_id = todo_id
            self.todo_entry.delete(0, tk.END)
            self.todo_entry.insert(0, row[0])
            self.due_entry.delete(0, tk.END)
            self.due_entry.insert(0, row[1] if row[1] else '')
            self.priority_var.set(row[2] if row[2] else 'Medium')
            self.recurring_var.set(row[3] if row[3] else 'None')
            self.add_btn.config(text='Save Changes', command=self.save_edited_todo)

    def save_edited_todo(self):
        title = self.todo_entry.get().strip()
        due_date = self.due_entry.get().strip()
        priority = self.priority_var.get()
        recurring = self.recurring_var.get()
        if title and hasattr(self, 'edit_todo_id'):
            with self.conn:
                self.conn.execute(
                    'UPDATE todos SET title=?, due_date=?, priority=?, recurring=? WHERE id=?',
                    (title, due_date, priority, recurring, self.edit_todo_id)
                )
            self.todo_entry.delete(0, tk.END)
            self.due_entry.delete(0, tk.END)
            self.priority_var.set('Medium')
            self.recurring_var.set('None')
            self.add_btn.config(text='Add Todo', command=self.add_todo)
            del self.edit_todo_id
            self.refresh_list()
        else:
            messagebox.showwarning('Input Error', 'Please enter a todo title.')

    def complete_todo(self):
        selection = self.listbox.curselection()
        if selection:
            item = self.listbox.get(selection[0])
            todo_id = int(item.split(':')[0])
            with self.conn:
                self.conn.execute('UPDATE todos SET completed = 1 WHERE id = ?', (todo_id,))
            self.refresh_list()
        else:
            messagebox.showwarning('Selection Error', 'Please select a todo to complete.')

    def delete_todo(self):
        selection = self.listbox.curselection()
        if selection:
            item = self.listbox.get(selection[0])
            todo_id = int(item.split(':')[0])
            with self.conn:
                self.conn.execute('DELETE FROM todos WHERE id = ?', (todo_id,))
            self.refresh_list()
        else:
            messagebox.showwarning('Selection Error', 'Please select a todo to delete.')

if __name__ == '__main__':
    root = tk.Tk()
    app = TodoAppGUI(root)
    root.mainloop()

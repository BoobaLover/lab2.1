import tkinter as tk
from pathlib import Path
from tkinter import messagebox, simpledialog

from note_repository import JsonNoteRepository
from note_service import NoteService


class NotesApp:
    def __init__(self, root, service):
        self.root = root
        self.service = service

        self.current_note_id = None
        self.is_dirty = False
        self.loading = False
        self.visible_notes = []

        self.root.title("Мои заметки")
        self.root.geometry("900x600")
        self.root.minsize(600, 400)

        self.create_menu()
        self.create_widgets()
        self.refresh_notes()

        self.root.protocol("WM_DELETE_WINDOW", self.close_app)

    def create_menu(self):
        menu_bar = tk.Menu(self.root)

        file_menu = tk.Menu(menu_bar, tearoff=0)
        file_menu.add_command(
            label="Новая заметка",
            command=self.new_note
        )
        file_menu.add_command(
            label="Сохранить",
            command=self.save_current
        )
        file_menu.add_separator()
        file_menu.add_command(
            label="Выход",
            command=self.close_app
        )

        edit_menu = tk.Menu(menu_bar, tearoff=0)
        edit_menu.add_command(
            label="Удалить заметку",
            command=self.delete_note
        )

        view_menu = tk.Menu(menu_bar, tearoff=0)
        view_menu.add_command(
            label="Изменить размер окна",
            command=self.change_window_size
        )

        menu_bar.add_cascade(label="Файл", menu=file_menu)
        menu_bar.add_cascade(label="Правка", menu=edit_menu)
        menu_bar.add_cascade(label="Вид", menu=view_menu)

        self.root.config(menu=menu_bar)

    def create_widgets(self):
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        left_frame = tk.Frame(main_frame, width=250)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        left_frame.pack_propagate(False)

        search_label = tk.Label(
            left_frame,
            text="Поиск заметок:"
        )
        search_label.pack(anchor=tk.W)

        self.search_entry = tk.Entry(left_frame)
        self.search_entry.pack(fill=tk.X, pady=(5, 10))
        self.search_entry.bind(
            "<KeyRelease>",
            lambda event: self.refresh_notes()
        )

        self.notes_list = tk.Listbox(left_frame)
        self.notes_list.pack(fill=tk.BOTH, expand=True)
        self.notes_list.bind(
            "<<ListboxSelect>>",
            self.on_note_select
        )

        buttons_frame = tk.Frame(left_frame)
        buttons_frame.pack(fill=tk.X, pady=10)

        tk.Button(
            buttons_frame,
            text="Новая",
            command=self.new_note
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        tk.Button(
            buttons_frame,
            text="Удалить",
            command=self.delete_note
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        right_frame = tk.Frame(main_frame)
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(
            right_frame,
            text="Заголовок:"
        ).pack(anchor=tk.W)

        self.title_entry = tk.Entry(right_frame)
        self.title_entry.pack(fill=tk.X, pady=(5, 10))
        self.title_entry.bind(
            "<KeyRelease>",
            self.mark_dirty
        )

        tk.Label(
            right_frame,
            text="Содержание:"
        ).pack(anchor=tk.W)

        self.content_text = tk.Text(
            right_frame,
            wrap=tk.WORD,
            undo=True
        )
        self.content_text.pack(fill=tk.BOTH, expand=True, pady=5)
        self.content_text.bind(
            "<<Modified>>",
            self.on_content_change
        )

        bottom_frame = tk.Frame(right_frame)
        bottom_frame.pack(fill=tk.X, pady=5)

        tk.Button(
            bottom_frame,
            text="Сохранить",
            command=self.save_current
        ).pack(side=tk.RIGHT)

        self.status_label = tk.Label(
            bottom_frame,
            text="",
            anchor=tk.W
        )
        self.status_label.pack(side=tk.LEFT)

    def mark_dirty(self, event=None):
        if not self.loading:
            self.is_dirty = True
            self.status_label.config(text="Есть несохранённые изменения")

    def on_content_change(self, event=None):
        if self.content_text.edit_modified():
            self.content_text.edit_modified(False)

            if not self.loading:
                self.mark_dirty()

    def get_editor_content(self):
        title = self.title_entry.get()
        content = self.content_text.get("1.0", tk.END).rstrip()
        return title, content

    def set_editor_content(self, title="", content=""):
        self.loading = True

        self.title_entry.delete(0, tk.END)
        self.title_entry.insert(0, title)

        self.content_text.delete("1.0", tk.END)
        self.content_text.insert("1.0", content)
        self.content_text.edit_modified(False)

        self.loading = False
        self.is_dirty = False
        self.status_label.config(text="")

    def refresh_notes(self, select_id=None):
        try:
            query = self.search_entry.get()
            notes = self.service.search_notes(query)

            self.visible_notes = notes
            self.notes_list.delete(0, tk.END)

            selected_index = None

            for index, note in enumerate(notes):
                self.notes_list.insert(tk.END, note.title)

                if note.id == select_id:
                    selected_index = index

            if selected_index is not None:
                self.notes_list.selection_set(selected_index)
                self.notes_list.activate(selected_index)

        except (ValueError, OSError) as error:
            messagebox.showerror("Ошибка", str(error))

    def ask_save_changes(self):
        if not self.is_dirty:
            return True

        answer = messagebox.askyesnocancel(
            "Несохранённые изменения",
            "Сохранить изменения перед продолжением?"
        )

        if answer is None:
            return False

        if answer:
            return self.save_current()

        return True

    def on_note_select(self, event=None):
        selection = self.notes_list.curselection()

        if not selection:
            return

        index = selection[0]

        if index >= len(self.visible_notes):
            return

        selected_note = self.visible_notes[index]

        if selected_note.id == self.current_note_id:
            return

        if not self.ask_save_changes():
            self.restore_selection()
            return

        try:
            note = self.service.get_note_by_id(selected_note.id)

            if note is None:
                raise ValueError("Заметка не найдена.")

            self.current_note_id = note.id
            self.set_editor_content(note.title, note.content)

        except (ValueError, OSError) as error:
            messagebox.showerror("Ошибка", str(error))
            self.restore_selection()

    def restore_selection(self):
        self.notes_list.selection_clear(0, tk.END)

        for index, note in enumerate(self.visible_notes):
            if note.id == self.current_note_id:
                self.notes_list.selection_set(index)
                self.notes_list.activate(index)
                break

    def new_note(self):
        if not self.ask_save_changes():
            return

        self.current_note_id = None
        self.notes_list.selection_clear(0, tk.END)
        self.set_editor_content()
        self.title_entry.focus_set()

    def save_current(self):
        title, content = self.get_editor_content()

        try:
            if self.current_note_id is None:
                note = self.service.create_note(title, content)
                self.current_note_id = note.id
            else:
                note = self.service.update_note(
                    self.current_note_id,
                    title,
                    content
                )

            self.is_dirty = False
            self.status_label.config(text="Изменения сохранены")
            self.refresh_notes(select_id=note.id)
            return True

        except (ValueError, OSError) as error:
            messagebox.showerror("Ошибка сохранения", str(error))
            return False

    def delete_note(self):
        if not self.ask_save_changes():
            return

        if self.current_note_id is None:
            messagebox.showinfo(
                "Удаление",
                "Сначала выберите сохранённую заметку."
            )
            return

        answer = messagebox.askyesno(
            "Удаление заметки",
            "Вы действительно хотите удалить заметку?"
        )

        if not answer:
            return

        try:
            self.service.delete_note(self.current_note_id)
            self.current_note_id = None
            self.set_editor_content()
            self.refresh_notes()

        except (ValueError, OSError) as error:
            messagebox.showerror("Ошибка", str(error))

    def change_window_size(self):
        width = simpledialog.askinteger(
            "Размер окна",
            "Введите ширину окна:",
            parent=self.root,
            minvalue=600,
            maxvalue=3000
        )

        if width is None:
            return

        height = simpledialog.askinteger(
            "Размер окна",
            "Введите высоту окна:",
            parent=self.root,
            minvalue=400,
            maxvalue=2000
        )

        if height is None:
            return

        self.root.geometry(f"{width}x{height}")

    def close_app(self):
        if self.ask_save_changes():
            self.root.destroy()


def main():
    root = tk.Tk()
    repository = JsonNoteRepository(
        Path(__file__).parent / "notes.json"
    )
    service = NoteService(repository)

    NotesApp(root, service)
    root.mainloop()


if __name__ == "__main__":
    main()
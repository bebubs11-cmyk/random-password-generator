import random
import string
import json
import os
from tkinter import *
from tkinter import ttk, messagebox

class PasswordGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("Random Password Generator")
        self.root.geometry("700x600")
        self.root.resizable(False, False)

        # История паролей
        self.history_file = "password_history.json"
        self.history = self.load_history()

        # Переменные
        self.password_length = IntVar(value=12)
        self.use_digits = BooleanVar(value=True)
        self.use_letters = BooleanVar(value=True)
        self.use_symbols = BooleanVar(value=False)

        # Создание интерфейса
        self.create_widgets()
        self.update_history_table()

    def create_widgets(self):
        # Рамка настроек
        settings_frame = LabelFrame(self.root, text="Настройки пароля", padx=10, pady=10)
        settings_frame.pack(pady=10, padx=10, fill="x")

        # Ползунок длины
        Label(settings_frame, text="Длина пароля:").grid(row=0, column=0, sticky="w")
        self.length_scale = Scale(settings_frame, from_=4, to=32, orient=HORIZONTAL,
                                  variable=self.password_length, length=300)
        self.length_scale.grid(row=0, column=1, padx=10)
        self.length_label = Label(settings_frame, text="12")
        self.length_label.grid(row=0, column=2)
        self.length_scale.config(command=lambda x: self.length_label.config(text=str(int(x))))

        # Чекбоксы
        self.digits_check = Checkbutton(settings_frame, text="Цифры (0-9)", variable=self.use_digits)
        self.digits_check.grid(row=1, column=0, sticky="w")
        self.letters_check = Checkbutton(settings_frame, text="Буквы (A-Z, a-z)", variable=self.use_letters)
        self.letters_check.grid(row=2, column=0, sticky="w")
        self.symbols_check = Checkbutton(settings_frame, text="Спецсимволы (!@#$%^&*)", variable=self.use_symbols)
        self.symbols_check.grid(row=3, column=0, sticky="w")

        # Кнопка генерации
        self.generate_btn = Button(settings_frame, text="Сгенерировать пароль", command=self.generate_password,
                                   bg="lightblue", font=("Arial", 10, "bold"))
        self.generate_btn.grid(row=4, column=0, columnspan=3, pady=10)

        # Поле вывода пароля
        self.password_var = StringVar()
        self.password_entry = Entry(self.root, textvariable=self.password_var, font=("Courier", 14),
                                    state="readonly", justify="center")
        self.password_entry.pack(pady=10, padx=10, fill="x")

        # Кнопка копирования
        self.copy_btn = Button(self.root, text="Копировать в буфер", command=self.copy_to_clipboard)
        self.copy_btn.pack(pady=5)

        # Таблица истории
        history_frame = LabelFrame(self.root, text="История паролей", padx=10, pady=10)
        history_frame.pack(pady=10, padx=10, fill="both", expand=True)

        columns = ("#", "Пароль", "Длина", "Цифры", "Буквы", "Спецсимволы")
        self.tree = ttk.Treeview(history_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100 if col != "Пароль" else 200)

        scrollbar = ttk.Scrollbar(history_frame, orient=VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side=LEFT, fill=BOTH, expand=True)
        scrollbar.pack(side=RIGHT, fill=Y)

        # Кнопки управления историей
        btn_frame = Frame(self.root)
        btn_frame.pack(pady=10)
        Button(btn_frame, text="Очистить историю", command=self.clear_history).pack(side=LEFT, padx=5)
        Button(btn_frame, text="Экспорт истории", command=self.export_history).pack(side=LEFT, padx=5)

    def generate_password(self):
        length = self.password_length.get()
        use_digits = self.use_digits.get()
        use_letters = self.use_letters.get()
        use_symbols = self.use_symbols.get()

        # Проверка выбора хотя бы одного типа символов
        if not (use_digits or use_letters or use_symbols):
            messagebox.showerror("Ошибка", "Выберите хотя бы один тип символов!")
            return

        # Проверка длины
        if length < 4:
            messagebox.showerror("Ошибка", "Минимальная длина пароля — 4 символа!")
            return
        if length > 32:
            messagebox.showerror("Ошибка", "Максимальная длина пароля — 32 символа!")
            return

        # Формирование пула символов
        chars = ""
        if use_digits:
            chars += string.digits
        if use_letters:
            chars += string.ascii_letters
        if use_symbols:
            chars += "!@#$%^&*"

        # Генерация пароля
        password = ''.join(random.choice(chars) for _ in range(length))

        # Проверка, что пароль содержит хотя бы один символ из каждого выбранного типа (для надёжности)
        # (необязательно, но улучшает качество)
        self.password_var.set(password)

        # Сохранение в историю
        self.save_to_history(password, length, use_digits, use_letters, use_symbols)

    def save_to_history(self, password, length, digits, letters, symbols):
        self.history.append({
            "password": password,
            "length": length,
            "digits": digits,
            "letters": letters,
            "symbols": symbols
        })
        self.save_history()
        self.update_history_table()

    def update_history_table(self):
        # Очистка таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)

        # Заполнение
        for idx, entry in enumerate(self.history[::-1], start=1):  # Новые сверху
            self.tree.insert("", END, values=(
                idx,
                entry["password"],
                entry["length"],
                "Да" if entry["digits"] else "Нет",
                "Да" if entry["letters"] else "Нет",
                "Да" if entry["symbols"] else "Нет"
            ))

    def copy_to_clipboard(self):
        pwd = self.password_var.get()
        if pwd:
            self.root.clipboard_clear()
            self.root.clipboard_append(pwd)
            messagebox.showinfo("Успех", "Пароль скопирован в буфер обмена!")
        else:
            messagebox.showwarning("Внимание", "Нет сгенерированного пароля.")

    def load_history(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except:
                return []
        return []

    def save_history(self):
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)

    def clear_history(self):
        if messagebox.askyesno("Подтверждение", "Очистить всю историю?"):
            self.history = []
            self.save_history()
            self.update_history_table()
            messagebox.showinfo("Готово", "История очищена.")

    def export_history(self):
        if not self.history:
            messagebox.showwarning("Нет данных", "История пуста.")
            return
        file_path = "password_export.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("Экспорт", f"История сохранена в {file_path}")

if __name__ == "__main__":
    root = Tk()
    app = PasswordGenerator(root)
    root.mainloop()
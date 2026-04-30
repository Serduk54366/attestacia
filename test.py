import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

DATA_FILE = "expenses.json"

class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker — Личные финансы")
        self.root.geometry("1000x600")

        # Данные
        self.expenses = []
        self.load_data()

        # Категории
        self.categories = ["Еда", "Транспорт", "Развлечения", "Здоровье", "Связь", "Одежда", "Другое"]

        # Интерфейс
        self.create_widgets()
        self.refresh_table()

    # ================== Работа с JSON ==================
    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    self.expenses = json.load(f)
            except (json.JSONDecodeError, IOError):
                self.expenses = []
        else:
            self.expenses = []

    def save_data(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.expenses, f, indent=4, ensure_ascii=False)

    # ================== Проверка ввода ==================
    def validate_amount(self, amount_str):
        try:
            amount = float(amount_str)
            if amount <= 0:
                raise ValueError
            return amount
        except ValueError:
            messagebox.showerror("Ошибка", "Сумма должна быть положительным числом.")
            return None

    def validate_date(self, date_str):
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
            return date_str
        except ValueError:
            messagebox.showerror("Ошибка", "Дата должна быть в формате ГГГГ-ММ-ДД (например, 2025-03-30).")
            return None

    # ================== Добавление расхода ==================
    def add_expense(self):
        amount_str = self.entry_amount.get()
        category = self.combo_category.get()
        date_str = self.entry_date.get()

        amount = self.validate_amount(amount_str)
        if amount is None:
            return
        date = self.validate_date(date_str)
        if date is None:
            return
        if not category:
            messagebox.showerror("Ошибка", "Выберите категорию.")
            return

        expense = {
            "amount": amount,
            "category": category,
            "date": date
        }
        self.expenses.append(expense)
        self.save_data()
        self.refresh_table()

        # Очистка полей
        self.entry_amount.delete(0, tk.END)
        self.entry_date.delete(0, tk.END)
        self.combo_category.set("")

    # ================== Фильтрация ==================
    def filter_expenses(self):
        category_filter = self.filter_category.get()
        date_filter = self.filter_date.get()

        filtered = self.expenses

        if category_filter:
            filtered = [e for e in filtered if e["category"] == category_filter]
        if date_filter:
            filtered = [e for e in filtered if e["date"] == date_filter]

        return filtered

    def refresh_table(self):
        # Очистка таблицы
        for row in self.tree.get_children():
            self.tree.delete(row)

        filtered = self.filter_expenses()
        for exp in filtered:
            self.tree.insert("", tk.END, values=(exp["amount"], exp["category"], exp["date"]))

        self.update_total()

    def update_total(self):
        filtered = self.filter_expenses()
        total = sum(e["amount"] for e in filtered)
        self.label_total_value.config(text=f"{total:.2f} ₽")

    # ================== Очистка фильтров ==================
    def clear_filters(self):
        self.filter_category.set("")
        self.filter_date.delete(0, tk.END)
        self.refresh_table()

    # ================== Интерфейс ==================
    def create_widgets(self):
        # --- Верхняя панель (добавление) ---
        input_frame = ttk.LabelFrame(self.root, text="Добавить расход", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.entry_amount = ttk.Entry(input_frame, width=15)
        self.entry_amount.grid(row=0, column=1, padx=5, pady=5)

        ttk.Label(input_frame, text="Категория:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.combo_category = ttk.Combobox(input_frame, values=self.categories, width=15)
        self.combo_category.grid(row=0, column=3, padx=5, pady=5)

        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=4, padx=5, pady=5, sticky="e")
        self.entry_date = ttk.Entry(input_frame, width=12)
        self.entry_date.grid(row=0, column=5, padx=5, pady=5)

        btn_add = ttk.Button(input_frame, text="➕ Добавить расход", command=self.add_expense)
        btn_add.grid(row=0, column=6, padx=10, pady=5)

        # --- Фильтры ---
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)

        ttk.Label(filter_frame, text="Фильтр по категории:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.filter_category = ttk.Combobox(filter_frame, values=[""] + self.categories, width=15)
        self.filter_category.grid(row=0, column=1, padx=5, pady=5)
        self.filter_category.bind("<<ComboboxSelected>>", lambda e: self.refresh_table())

        ttk.Label(filter_frame, text="Фильтр по дате (ГГГГ-ММ-ДД):").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.filter_date = ttk.Entry(filter_frame, width=12)
        self.filter_date.grid(row=0, column=3, padx=5, pady=5)
        self.filter_date.bind("<KeyRelease>", lambda e: self.refresh_table())

        btn_clear = ttk.Button(filter_frame, text="Очистить фильтры", command=self.clear_filters)
        btn_clear.grid(row=0, column=4, padx=10, pady=5)

        # --- Сумма за период (динамически по фильтрам) ---
        total_frame = ttk.Frame(self.root)
        total_frame.pack(fill="x", padx=10, pady=5)

        self.label_total = ttk.Label(total_frame, text="Общая сумма (по фильтру):", font=("Arial", 11, "bold"))
        self.label_total.pack(side="left", padx=5)

        self.label_total_value = ttk.Label(total_frame, text="0.00 ₽", font=("Arial", 12, "bold"), foreground="green")
        self.label_total_value.pack(side="left", padx=5)

        # --- Таблица расходов ---
        table_frame = ttk.Frame(self.root)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)

        columns = ("amount", "category", "date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        self.tree.heading("amount", text="Сумма (₽)")
        self.tree.heading("category", text="Категория")
        self.tree.heading("date", text="Дата")

        self.tree.column("amount", width=120, anchor="center")
        self.tree.column("category", width=150, anchor="center")
        self.tree.column("date", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

# ================== Запуск ==================
if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
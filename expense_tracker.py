import json
import os
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry  # pip install tkcalendar


class ExpenseTracker:
    def __init__(self, root):
        self.root = root
        self.root.title("Expense Tracker - Личный трекер расходов")
        self.root.geometry("800x600")
        
        # Файл для хранения данных
        self.data_file = "data.json"
        self.expenses = self.load_data()
        
        # Создание интерфейса
        self.create_widgets()
        
        # Обновление таблицы
        self.refresh_table()
    
    def load_data(self):
        """Загружает расходы из JSON файла"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return []
        return []
    
    def save_data(self):
        """Сохраняет расходы в JSON файл"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.expenses, f, ensure_ascii=False, indent=4)
    
    def create_widgets(self):
        # === Фрейм для ввода данных ===
        input_frame = ttk.LabelFrame(self.root, text="Добавление расхода", padding=10)
        input_frame.pack(fill="x", padx=10, pady=5)
        
        # Сумма
        ttk.Label(input_frame, text="Сумма:").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.amount_var = tk.StringVar()
        self.amount_entry = ttk.Entry(input_frame, textvariable=self.amount_var, width=20)
        self.amount_entry.grid(row=0, column=1, padx=5, pady=5)
        
        # Категория
        ttk.Label(input_frame, text="Категория:").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.category_var = tk.StringVar()
        categories = ["Еда", "Транспорт", "Развлечения", "Здоровье", "Одежда", "Другое"]
        self.category_combo = ttk.Combobox(input_frame, textvariable=self.category_var, values=categories, width=15)
        self.category_combo.grid(row=0, column=3, padx=5, pady=5)
        self.category_combo.set("Еда")
        
        # Дата
        ttk.Label(input_frame, text="Дата (ГГГГ-ММ-ДД):").grid(row=0, column=4, padx=5, pady=5, sticky="w")
        self.date_var = tk.StringVar()
        self.date_entry = DateEntry(input_frame, textvariable=self.date_var, width=12, date_pattern='yyyy-mm-dd')
        self.date_entry.grid(row=0, column=5, padx=5, pady=5)
        
        # Кнопка добавления
        self.add_btn = ttk.Button(input_frame, text="➕ Добавить расход", command=self.add_expense)
        self.add_btn.grid(row=0, column=6, padx=10, pady=5)
        
        # === Фрейм для фильтрации ===
        filter_frame = ttk.LabelFrame(self.root, text="Фильтрация", padding=10)
        filter_frame.pack(fill="x", padx=10, pady=5)
        
        # Фильтр по категории
        ttk.Label(filter_frame, text="Фильтр по категории:").grid(row=0, column=0, padx=5, pady=5)
        self.filter_category_var = tk.StringVar()
        filter_categories = ["Все"] + categories
        self.filter_category_combo = ttk.Combobox(filter_frame, textvariable=self.filter_category_var, values=filter_categories, width=15)
        self.filter_category_combo.grid(row=0, column=1, padx=5, pady=5)
        self.filter_category_combo.set("Все")
        
        # Фильтр по дате (период)
        ttk.Label(filter_frame, text="Период с:").grid(row=0, column=2, padx=5, pady=5)
        self.date_from = DateEntry(filter_frame, width=12, date_pattern='yyyy-mm-dd')
        self.date_from.grid(row=0, column=3, padx=5, pady=5)
        
        ttk.Label(filter_frame, text="по:").grid(row=0, column=4, padx=5, pady=5)
        self.date_to = DateEntry(filter_frame, width=12, date_pattern='yyyy-mm-dd')
        self.date_to.grid(row=0, column=5, padx=5, pady=5)
        
        # Кнопка фильтрации
        self.filter_btn = ttk.Button(filter_frame, text="🔍 Применить фильтр", command=self.filter_expenses)
        self.filter_btn.grid(row=0, column=6, padx=10, pady=5)
        
        # Кнопка сброса фильтра
        self.reset_btn = ttk.Button(filter_frame, text="🔄 Сбросить фильтр", command=self.reset_filter)
        self.reset_btn.grid(row=0, column=7, padx=5, pady=5)
        
        # === Таблица для отображения расходов ===
        table_frame = ttk.LabelFrame(self.root, text="Список расходов", padding=10)
        table_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Создание таблицы
        columns = ("ID", "Дата", "Категория", "Сумма")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings", height=15)
        
        # Настройка колонок
        self.tree.heading("ID", text="ID")
        self.tree.heading("Дата", text="Дата")
        self.tree.heading("Категория", text="Категория")
        self.tree.heading("Сумма", text="Сумма (₽)")
        
        self.tree.column("ID", width=50, anchor="center")
        self.tree.column("Дата", width=120, anchor="center")
        self.tree.column("Категория", width=150, anchor="center")
        self.tree.column("Сумма", width=100, anchor="center")
        
        # Скроллбар
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # === Фрейм для итоговой суммы ===
        total_frame = ttk.Frame(self.root)
        total_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(total_frame, text="Общая сумма за выбранный период:", font=("Arial", 10, "bold")).pack(side="left", padx=5)
        self.total_label = ttk.Label(total_frame, text="0.00 ₽", font=("Arial", 12, "bold"), foreground="green")
        self.total_label.pack(side="left", padx=10)
        
        # Кнопка удаления выбранной записи
        self.delete_btn = ttk.Button(self.root, text="🗑 Удалить выбранную запись", command=self.delete_expense)
        self.delete_btn.pack(pady=5)
    
    def add_expense(self):
        """Добавляет новый расход"""
        # Проверка суммы
        try:
            amount = float(self.amount_var.get())
            if amount <= 0:
                messagebox.showerror("Ошибка", "Сумма должна быть положительным числом!")
                return
        except ValueError:
            messagebox.showerror("Ошибка", "Введите корректную сумму (число)!")
            return
        
        # Проверка категории
        category = self.category_var.get()
        if not category:
            messagebox.showerror("Ошибка", "Выберите категорию!")
            return
        
        # Проверка даты
        date_str = self.date_var.get()
        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except:
            messagebox.showerror("Ошибка", "Неверный формат даты! Используйте ГГГГ-ММ-ДД")
            return
        
        # Создание ID
        expense_id = len(self.expenses) + 1
        
        # Добавление расхода
        expense = {
            "id": expense_id,
            "date": date_str,
            "category": category,
            "amount": amount
        }
        
        self.expenses.append(expense)
        self.save_data()
        
        # Очистка полей
        self.amount_var.set("")
        self.category_combo.set("Еда")
        
        # Обновление таблицы
        self.refresh_table()
        
        messagebox.showinfo("Успех", "Расход добавлен!")
    
    def refresh_table(self, filtered_expenses=None):
        """Обновляет таблицу с расходами"""
        # Очищаем таблицу
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Определяем, какие расходы показывать
        if filtered_expenses is None:
            expenses_to_show = self.expenses
        else:
            expenses_to_show = filtered_expenses
        
        # Заполняем таблицу
        for expense in expenses_to_show:
            self.tree.insert("", "end", values=(
                expense["id"],
                expense["date"],
                expense["category"],
                f"{expense['amount']:.2f} ₽"
            ))
        
        # Подсчёт суммы
        total = sum(expense["amount"] for expense in expenses_to_show)
        self.total_label.config(text=f"{total:.2f} ₽")
    
    def filter_expenses(self):
        """Фильтрует расходы по категории и дате"""
        filtered = self.expenses.copy()
        
        # Фильтрация по категории
        category_filter = self.filter_category_var.get()
        if category_filter != "Все":
            filtered = [e for e in filtered if e["category"] == category_filter]
        
        # Фильтрация по дате (период)
        date_from_str = self.date_from.get()
        date_to_str = self.date_to.get()
        
        try:
            date_from = datetime.strptime(date_from_str, "%Y-%m-%d")
            date_to = datetime.strptime(date_to_str, "%Y-%m-%d")
            
            filtered = [
                e for e in filtered
                if date_from <= datetime.strptime(e["date"], "%Y-%m-%d") <= date_to
            ]
        except:
            pass
        
        self.refresh_table(filtered)
    
    def reset_filter(self):
        """Сбрасывает фильтры"""
        self.filter_category_combo.set("Все")
        self.date_from.set_date(datetime.now())
        self.date_to.set_date(datetime.now())
        self.refresh_table()
    
    def delete_expense(self):
        """Удаляет выбранный расход"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Предупреждение", "Выберите запись для удаления!")
            return
        
        # Получаем ID выбранной записи
        item = self.tree.item(selected[0])
        expense_id = item["values"][0]
        
        # Удаляем из списка
        self.expenses = [e for e in self.expenses if e["id"] != expense_id]
        
        # Перенумеровываем ID
        for i, expense in enumerate(self.expenses, 1):
            expense["id"] = i
        
        self.save_data()
        self.refresh_table()
        messagebox.showinfo("Успех", "Запись удалена!")


if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTracker(root)
    root.mainloop()
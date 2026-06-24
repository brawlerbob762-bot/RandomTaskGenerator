import tkinter as tk
from tkinter import messagebox, ttk
import json
import random

import os
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks_history.json")

# Предопределенные задачи по категориям
DEFAULT_TASKS = {
    "Учёба": ["Прочитать главу учебника", "Выучить 10 английских слов", "Решить 3 задачи по математике"],
    "Спорт": ["Сделать 20 отжиманий", "Пробежать 2 км", "Сделать зарядку 15 минут"],
    "Работа": ["Разобрать почту", "Обновить резюме", "Изучить новую библиотеку Python"]
}

class TaskGeneratorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎲 Random Task Generator")
        self.root.geometry("500x600")
        
        # Загрузка истории или создание пустой
        self.history = self.load_history()
        
        # --- Верхняя панель: Генерация ---
        gen_frame = tk.LabelFrame(root, text="Генератор задач", padx=10, pady=10)
        gen_frame.pack(fill="x", padx=10, pady=10)
        
        # Фильтр по категории
        tk.Label(gen_frame, text="Категория:").grid(row=0, column=0, sticky="w")
        self.category_var = tk.StringVar(value="Все")
        categories = ["Все"] + list(DEFAULT_TASKS.keys())
        self.category_combo = ttk.Combobox(gen_frame, textvariable=self.category_var, values=categories, state="readonly")
        self.category_combo.grid(row=0, column=1, padx=5, sticky="ew")
        
        # Кнопка генерации
        btn_gen = tk.Button(gen_frame, text="🎲 Сгенерировать задачу", bg="#4CAF50", fg="white", 
                            font=("Arial", 12, "bold"), command=self.generate_task)
        btn_gen.grid(row=1, column=0, columnspan=2, pady=10, sticky="ew")
        
        # Поле отображения текущей задачи
        self.current_task_label = tk.Label(gen_frame, text="Нажми кнопку выше!", 
                                           font=("Arial", 14, "bold"), wraplength=400, justify="center")
        self.current_task_label.grid(row=2, column=0, columnspan=2, pady=10)
        
        # --- Средняя панель: Добавление своей задачи ---
        add_frame = tk.LabelFrame(root, text="Добавить свою задачу", padx=10, pady=10)
        add_frame.pack(fill="x", padx=10, pady=10)
        
        tk.Label(add_frame, text="Текст задачи:").grid(row=0, column=0, sticky="w")
        self.new_task_entry = tk.Entry(add_frame, font=("Arial", 11))
        self.new_task_entry.grid(row=0, column=1, padx=5, sticky="ew", columnspan=2)
        
        tk.Label(add_frame, text="Категория:").grid(row=1, column=0, sticky="w", pady=(5,0))
        self.new_cat_combo = ttk.Combobox(add_frame, values=list(DEFAULT_TASKS.keys()), state="readonly")
        self.new_cat_combo.grid(row=1, column=1, padx=5, sticky="ew", pady=(5,0))
        self.new_cat_combo.set("Учёба") # Значение по умолчанию
        
        btn_add = tk.Button(add_frame, text="➕ Добавить", bg="#2196F3", fg="white", command=self.add_custom_task)
        btn_add.grid(row=1, column=2, padx=5, sticky="ew", pady=(5,0))
        
        # --- Нижняя панель: История ---
        hist_frame = tk.LabelFrame(root, text="История задач", padx=10, pady=10)
        hist_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        self.listbox = tk.Listbox(hist_frame, font=("Arial", 11))
        scrollbar = tk.Scrollbar(hist_frame, orient="vertical", command=self.listbox.yview)
        self.listbox.configure(yscrollcommand=scrollbar.set)
        
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Обновляем список при старте
        self.refresh_history()

    def load_history(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as f:
                    return json.load(f)
            except json.JSONDecodeError:
                return []
        return []

    def save_history(self):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump(self.history, f, ensure_ascii=False, indent=2)

    def refresh_history(self):
        self.listbox.delete(0, tk.END)
        # Показываем последние задачи сверху
        for task in reversed(self.history):
            self.listbox.insert(tk.END, f"[{task['category']}] {task['text']}")

    def generate_task(self):
        category = self.category_var.get()
        pool = []
        
        if category == "Все":
            for tasks in DEFAULT_TASKS.values():
                pool.extend(tasks)
        else:
            pool = DEFAULT_TASKS.get(category, [])
            
        if not pool:
            messagebox.showwarning("Внимание", "Нет задач в выбранной категории!")
            return
            
        task_text = random.choice(pool)
        self.current_task_label.config(text=task_text)
        
        # Сохраняем в историю
        self.history.append({"category": category if category != "Все" else "Смешанная", "text": task_text})
        self.save_history()
        self.refresh_history()

    def add_custom_task(self):
        text = self.new_task_entry.get().strip()
        cat = self.new_cat_combo.get()
        
        # Валидация: не пустая строка
        if not text:
            messagebox.showerror("Ошибка", "Поле задачи не может быть пустым!")
            return
            
        # Добавляем в пул задач (чтобы она могла выпасть при генерации)
        if cat not in DEFAULT_TASKS:
            DEFAULT_TASKS[cat] = []
        DEFAULT_TASKS[cat].append(text)
        
        # Добавляем в историю как "Пользовательская"
        self.history.append({"category": cat, "text": text})
        self.save_history()
        self.refresh_history()
        
        self.new_task_entry.delete(0, tk.END)
        messagebox.showinfo("Успех", f"Задача добавлена в категорию '{cat}'!")

if __name__ == "__main__":
    root = tk.Tk()
    app = TaskGeneratorApp(root)
    root.mainloop()
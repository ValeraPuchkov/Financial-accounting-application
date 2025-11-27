import sqlite3
from tkinter import *
from tkinter import messagebox
from collections import defaultdict
from unicodedata import category
from Calculator import Calculator
from tkcalendar import Calendar

class DATABASE:
    def __init__(self):
        self.conn = sqlite3.connect("mybooks.db")
        self.cur = self.conn.cursor()
        self.cur.execute("CREATE TABLE IF NOT EXISTS buy (id INTEGER PRIMARY KEY, product TEXT, price TEXT, comment TEXT, date TEXT, category TEXT)")

    def __del__(self):
        self.conn.close()

    def view(self):
        self.cur.execute("SELECT * FROM buy")
        rows = self.cur.fetchall()
        return rows

    def insert(self, product, price, comment, date, category,):
        self.cur.execute("INSERT INTO buy VALUES (NULL,?,?,?,?,?)", (product, price, comment, date, category,))
        self.conn.commit()

    def update(self, id, product, price, comment, date,):
        self.cur.execute("UPDATE buy SET product=?, price=?, comment=?,  date=?, category=? WHERE id=?", (product, price, comment, date, category, id, ))
        self.conn.commit()

    def delete(self, id):
        try:
            self.cur.execute("DELETE FROM buy WHERE id=?", (id,))
            self.conn.commit()
        except:
            messagebox.showwarning("Ошибка", "Сначала выберите запись!")

    def search(self, product="", price="", category=""):
        self.cur.execute("SELECT * FROM buy WHERE product=? AND price=? OR category=?",(product, price, category))
        rows = self.cur.fetchall()
        return rows
    def sort_by_category(self):
        self.cur.execute("SELECT * FROM buy ORDER BY category")
        return self.cur.fetchall()

DB = DATABASE()

def get_selected_row(event):
    global selected_tuple
    try:
        index = list1.curselection()[0]
        selected_tuple = list1.get(index)
        e1.delete(0, END)
        e1.insert(END, selected_tuple[1])
        e2.delete(0, END)
        e2.insert(END, selected_tuple[2])
        e3.delete(0, END)
        e3.insert(END, selected_tuple[3])
        e4.delete(0, END)
        e4.insert(END, selected_tuple[4])
        e5.delete(0, END)
        e5.insert(END, selected_tuple[5])
    except IndexError:
        pass

def sort_command():
    list1.delete(0, END)
    for row in DB.sort_by_category():
        list1.insert(END, row)

def view_command():
    list1.delete(0, END)
    for row in DB.view():
        list1.insert(END, row)

def search_command():
    if product_text.get().strip() == "" and price_text.get().strip() == "" or category_text.get().strip() == "":
        messagebox.showwarning("Ошибка", "Введите хотя бы одно поле для поиска!")
        return
    list1.delete(0, END)
    for row in DB.search(product_text.get(), price_text.get(), category_text.get()):
        list1.insert(END, row)

def add_command():
    if product_text.get().strip() == "" or price_text.get().strip() == "":
        messagebox.showwarning(title="Ошибка", message="Поля 'Название' и 'Стоимость' не должны быть пустыми!")
        return
    try:
        price = float(price_text.get())
    except ValueError:
        messagebox.showwarning("Ошибка", "Введите корректное число в поле 'Стоимость'!")
        return
    total_spent = sum(float(row[2]) for row in DB.view() if row[2])
    if spending_limit > 0 and total_spent + price > spending_limit:
        messagebox.showwarning("Превышен лимит", f"Добавление этой покупки превысит лимит расходов ({spending_limit})!")
        return
    DB.insert(product_text.get(), price_text.get(), comment_text.get(),  date_text.get(), category_text.get())
    view_command()

def delete_command():
    DB.delete(selected_tuple[0])
    view_command()

def update_command():
    if product_text.get().strip() == "" or price_text.get().strip() == "":
        messagebox.showwarning("Ошибка", "Поля 'Название' и 'Стоимость' не должны быть пустыми!")
        return
    DB.update(selected_tuple[0], product_text.get(), price_text.get(), comment_text.get(),  date_text.get(), category_text.get())
    view_command()

def open_calculator():
    Calculator()

def open_calendar():
    top = Toplevel(window)
    top.title("Выбор даты")
    cal = Calendar(top, date_pattern="dd.mm.yyyy")
    cal.pack(pady=10)
    def select_date():
        date_text.set(cal.get_date())
        top.destroy()
    Button(top, text="Выбрать", command=select_date).pack(pady=10)



spending_limit = 0.0
def set_limit():
    global spending_limit
    try:
        limit = float(limit_text.get())
        spending_limit = limit
        messagebox.showinfo("Лимит установлен", f"Лимит расходов установлен: {spending_limit}")
    except ValueError:
        messagebox.showwarning("Ошибка", "Введите корректное число для лимита!")

def get_monthly_stats():
    month = month_text.get().strip()
    if not month:
        messagebox.showwarning("Ошибка", "Введите месяц в формате ММ.ГГГГ!")
        return
    all_rows = DB.view()
    monthly_rows = []
    total = 0
    for row in all_rows:
        date = row[4]
        if date.endswith(month):
            monthly_rows.append(row)
            try:
                total += float(row[2])
            except ValueError:
                pass
    top_expenses = sorted(monthly_rows, key=lambda x: float(x[2]), reverse=True)[:5]
    stats_text = f"Общая сумма расходов за {month}: {total}\n\nСамая огромная покупка в этом месяце:\n"
    for r in top_expenses:
        stats_text += f"{r[1]} — {r[2]} ({r[4]})\n"
    messagebox.showinfo(f"Статистика за {month}", stats_text)

window = Tk()
window.title("Программа планирования финансов")
window.geometry("1200x650")

def on_closing():
    if messagebox.askokcancel("", "Закрыть программу?"):
        window.destroy()

window.protocol("WM_DELETE_WINDOW", on_closing)

l1 = Label(window, text="Название")
l1.grid(row=0, column=0)
l2 = Label(window, text="Стоимость")
l2.grid(row=0, column=2)
l3 = Label(window, text="Комментарий")
l3.grid(row=1, column=0)
l4 = Label(window, text="Календарь")
l4.grid(row=1, column=2)
l5 = Label(window, text="Категория")
l5.grid(row=0, column=4)
l6 = Label(window, text="Месяц (мм.гггг)")
l6.grid(row=1, column=4)
l7 = Label(window, text="Лимит расходов")
l7.grid(row=2, column=4)

product_text = StringVar()
date_text = StringVar()
category_text = StringVar()
month_text = StringVar()
limit_text = StringVar()
e1 = Entry(window, textvariable=product_text)
e1.grid(row=0, column=1)
price_text = StringVar()
e2 = Entry(window, textvariable=price_text)
e2.grid(row=0, column=3)
comment_text = StringVar()
e3 = Entry(window, textvariable=comment_text)
e3.grid(row=1, column=1)
e4 = Entry(window, textvariable=date_text)
e4.grid(row=1, column=3)
e5 = Entry(window, textvariable=category_text)
e5.grid(row=0, column=5)
e6 = Entry(window, textvariable=month_text)
e6.grid(row=1, column=5)
e7 = Entry(window, textvariable=limit_text)
e7.grid(row=2, column=5)

list1 = Listbox(window, height=25, width=65)
list1.grid(row=2, column=0, rowspan=6, columnspan=2)

sb1 = Scrollbar(window)
sb1.grid(row=2, column=2, rowspan=6)

list1.configure(yscrollcommand=sb1.set)
sb1.configure(command=list1.yview)
list1.bind('<<ListboxSelect>>', get_selected_row)

b1 = Button(window, text="Посмотреть все", width=12, command=view_command)
b1.grid(row=2, column=3)
b2 = Button(window, text="Поиск", width=12, command=search_command)
b2.grid(row=3, column=3)
b3 = Button(window, text="Добавить", width=12, command=add_command)
b3.grid(row=4, column=3)
b4 = Button(window, text="Обновить", width=12, command=update_command)
b4.grid(row=5, column=3)
b5 = Button(window, text="Удалить", width=12, command=delete_command)
b5.grid(row=6, column=3)
b6 = Button(window, text="Закрыть", width=12, command=on_closing)
b6.grid(row=7, column=3)
b7 = Button(window, text="Калькулятор", width=12, command=open_calculator)
b7.grid(row=8, column=3)
b8 = Button(window, text="Календарь", width=12, command=open_calendar)
b8.grid(row=3, column=4)
b9 = Button(window, text="Сортировать по категории", width=20, command=sort_command)
b9.grid(row=4, column=4)
b10 = Button(window, text="Статистика месяца", width=20, command=get_monthly_stats)
b10.grid(row=5, column=4)
b11 = Button(window, text="Установить лимит", width=20, command=set_limit)
b11.grid(row=6, column=4)
view_command()
window.mainloop()
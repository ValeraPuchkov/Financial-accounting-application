from tkinter import *

class Calculator:
    def __init__(self):
        root = Tk()
        root.geometry("800x700")
        root.title("Калькулятор")
        root.config(bg='#a39ea0')

        Label(root, text="Годовая ставка, %", font=('Arial,15,bold'), bg='#a39ea0').place(x=10, y=10)
        Label(root, text="Срок, лет", font=('Arial,15,bold'), bg='#a39ea0').place(x=10, y=50)
        Label(root, text="Сумма кредита", font=('Arial,15,bold'), bg='#a39ea0').place(x=10, y=90)
        Label(root, text="Досрочное погашение", font=('Arial,15,bold'), bg='#a39ea0').place(x=10, y=130)
        Label(root, text="Месяц досрочного погашения", font=('Arial,15,bold'), bg='#a39ea0').place(x=10, y=170)
        Label(root, text="Ежемесячный платеж:", font=('Arial,15,bold'), bg='#a39ea0').place(x=10, y=210)
        Label(root, text="Общая сумма выплаты:", font=('Arial,15,bold'), bg='#a39ea0').place(x=10, y=250)
        Label(root, text="Переплата:", font=('Arial,15,bold'), bg='#a39ea0').place(x=10, y=290)

        self.annualinterestVar = StringVar()
        Entry(root, textvariable=self.annualinterestVar, font=('Arial,15,bold')).place(x=300, y=10)
        self.numberofyearsVar = StringVar()
        Entry(root, textvariable=self.numberofyearsVar, font=('Arial,15,bold')).place(x=300, y=50)
        self.loanamountVar = StringVar()
        Entry(root, textvariable=self.loanamountVar, font=('Arial,15,bold')).place(x=300, y=90)
        self.prepaymentVar = StringVar()
        Entry(root, textvariable=self.prepaymentVar, font=('Arial,15,bold')).place(x=300, y=130)
        self.prepayment_monthVar = StringVar()
        Entry(root, textvariable=self.prepayment_monthVar, font=('Arial,15,bold')).place(x=300, y=170)
        self.monthlypaymentVar = StringVar()
        Label(root, textvariable=self.monthlypaymentVar, font=('Arial,15,bold')).place(x=300, y=210)
        self.totalpaymentVar = StringVar()
        Label(root, textvariable=self.totalpaymentVar, font=('Arial,15,bold')).place(x=300, y=250)
        self.overpaymentVar = StringVar()
        Label(root, textvariable=self.overpaymentVar, font=('Arial,15,bold')).place(x=300, y=290)

        Button(root, text="Рассчитать", font=('Arial,15,bold'), command=self.calculate).place(x=150, y=330)
        Button(root, text="Очистить", font=('Arial,15,bold'), command=self.clear_fields).place(x=350, y=330)

        self.schedule_text = Text(root, width=80, height=20, font=('Consolas', 10))
        self.schedule_text.place(x=10, y=380)

        root.mainloop()

    def calculate(self):
        self.schedule_text.delete(1.0, END)
        try:
            loan = float(self.loanamountVar.get())
            annual_rate = float(self.annualinterestVar.get())
            years = int(self.numberofyearsVar.get())
            months = years * 12
            monthly_rate = annual_rate / 1200
            prepayment = float(self.prepaymentVar.get() or 0)
            prepayment_month = int(self.prepayment_monthVar.get() or 0)
            monthly_payment = self.getmonthlypayment(loan, monthly_rate, years)
            total_payment = 0
            remaining_balance = loan
            self.schedule_text.insert(END, f"{'Месяц':>6} {'Платеж':>10} {'Проценты':>10} {'Основной долг':>15} {'Долг после доср. погаш.':>25}\n")
            self.schedule_text.insert(END, "-"*80 + "\n")
            for month in range(1, months + 1):
                interest_payment = remaining_balance * monthly_rate
                principal_payment = monthly_payment - interest_payment
                if month == prepayment_month:
                    principal_payment += prepayment
                    remaining_balance -= prepayment
                remaining_balance -= principal_payment
                if remaining_balance < 0:
                    principal_payment += remaining_balance
                    remaining_balance = 0
                total_payment += monthly_payment
                self.schedule_text.insert(END, f"{month:6d} {monthly_payment:10.2f} {interest_payment:10.2f} {principal_payment:15.2f} {remaining_balance:25.2f}\n")
                if remaining_balance <= 0:
                    break  # кредит погашен
            overpayment = total_payment - loan
            self.monthlypaymentVar.set(f"{monthly_payment:.2f}")
            self.totalpaymentVar.set(f"{total_payment:.2f}")
            self.overpaymentVar.set(f"{overpayment:.2f}")
        except ValueError:
            self.monthlypaymentVar.set("Ошибка ввода")
            self.totalpaymentVar.set("")
            self.overpaymentVar.set("")
            self.schedule_text.insert(END, "Ошибка ввода данных!\n")

    def clear_fields(self):
        self.annualinterestVar.set("")
        self.numberofyearsVar.set("")
        self.loanamountVar.set("")
        self.prepaymentVar.set("")
        self.prepayment_monthVar.set("")
        self.monthlypaymentVar.set("")
        self.totalpaymentVar.set("")
        self.overpaymentVar.set("")
        self.schedule_text.delete(1.0, END)

    def getmonthlypayment(self, loanamount, monthlyinterestrate, numberofyears):
        if monthlyinterestrate == 0:
            return loanamount / (numberofyears * 12)
        months = numberofyears * 12
        return loanamount * monthlyinterestrate / (1 - 1 / (1 + monthlyinterestrate) ** months)

Calculator()
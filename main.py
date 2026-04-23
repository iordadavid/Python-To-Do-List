import tkinter as tk
from tkinter import messagebox
import json
from abc import ABC, abstractmethod


# 1. Exceptie
class TaskError(Exception):
    def __str__(self):
        return "Numele sarcinii este invalid (prea scurt, minim 3 caractere)!"


# 2. Clasa abstracta
class InterfataElement(ABC):
    @abstractmethod
    def obtine_status(self):
        pass


# 3. Clasa de date
class Sarcina(InterfataElement):
    def __init__(self, titlu):
        if not Sarcina.este_valid(titlu):
            raise TaskError()
        self.titlu = titlu
        self.finalizata = False

    @staticmethod
    def este_valid(text):
        return len(text.strip()) > 2

    @classmethod
    def din_dictionar(cls, date):
        s = cls(date['titlu'])
        s.finalizata = date['finalizata']
        return s

    def obtine_status(self):
        return "Finalizat" if self.finalizata else "In lucru"

    def __str__(self):
        prefix = "[X]" if self.finalizata else "[ ]"
        return f"{prefix} {self.titlu}"


# 4. Clasa principala - interfata grafica
class AplicatieToDo(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Manager Sarcini")
        self.geometry("420x500")
        self.resizable(False, False)
        # Culori dark theme
        self.BG       = "#1e1e1e"
        self.BG2      = "#2d2d2d"
        self.FG       = "#e0e0e0"
        self.FG_DIM   = "#888888"
        self.ACCENT_G = "#4CAF50"
        self.ACCENT_B = "#2196F3"
        self.ACCENT_R = "#f44336"
        self.ACCENT_G2= "#455A64"
        self.SEL_BG   = "#3a3a3a"

        self.configure(bg=self.BG)

        self.sarcini = []
        self.incarca_date()
        self.creeaza_interfata()

    def creeaza_interfata(self):
        # Titlu
        tk.Label(
            self,
            text="Lista de Sarcini",
            font=("Courier", 16, "bold"),
            bg=self.BG, fg=self.FG
        ).pack(pady=(15, 5))

        # Input
        frame_input = tk.Frame(self, bg=self.BG)
        frame_input.pack(pady=5)

        tk.Label(frame_input, text="Sarcina noua:", bg=self.BG, fg=self.FG, font=("Courier", 10)).grid(row=0, column=0, padx=5)
        self.entry = tk.Entry(frame_input, width=25, font=("Courier", 10),
                              bg=self.BG2, fg=self.FG, insertbackground=self.FG,
                              relief="flat", highlightthickness=1,
                              highlightbackground="#444", highlightcolor=self.ACCENT_B)
        self.entry.grid(row=0, column=1, padx=5)
        self.entry.bind("<Return>", lambda e: self.adauga_sarcina())

        # Butoane principale
        frame_butoane = tk.Frame(self, bg=self.BG)
        frame_butoane.pack(pady=5)

        tk.Button(
            frame_butoane, text="Adauga",
            command=self.adauga_sarcina,
            width=12, font=("Courier", 10),
            bg=self.ACCENT_G, fg="white", relief="flat",
            activebackground="#388E3C", activeforeground="white"
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            frame_butoane, text="Finalizat",
            command=self.toggle_finalizat,
            width=12, font=("Courier", 10),
            bg=self.ACCENT_B, fg="white", relief="flat",
            activebackground="#1565C0", activeforeground="white"
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            frame_butoane, text="Sterge",
            command=self.sterge_sarcina,
            width=12, font=("Courier", 10),
            bg=self.ACCENT_R, fg="white", relief="flat",
            activebackground="#c62828", activeforeground="white"
        ).grid(row=0, column=2, padx=5)

        # Listbox
        frame_lista = tk.Frame(self, bg=self.BG)
        frame_lista.pack(pady=10)

        scrollbar = tk.Scrollbar(frame_lista, orient=tk.VERTICAL, bg=self.BG2, troughcolor=self.BG)
        self.lista_vizuala = tk.Listbox(
            frame_lista,
            width=45, height=14,
            font=("Courier", 10),
            bg=self.BG2, fg=self.FG,
            selectbackground=self.SEL_BG,
            selectforeground=self.FG,
            relief="flat",
            highlightthickness=0,
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=self.lista_vizuala.yview)
        self.lista_vizuala.pack(side=tk.LEFT)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Counter sarcini
        self.label_contor = tk.Label(self, text="", bg=self.BG, font=("Courier", 9), fg=self.FG_DIM)
        self.label_contor.pack()

        # Buton salvare
        tk.Button(
            self, text="Salveaza si Inchide",
            command=self.salveaza_si_inchide,
            width=20, font=("Courier", 10),
            bg=self.ACCENT_G2, fg="white", relief="flat",
            activebackground="#263238", activeforeground="white"
        ).pack(pady=10)

        self.actualizeaza_lista()

    def adauga_sarcina(self):
        text = self.entry.get().strip()
        try:
            noua_sarcina = Sarcina(text)
            self.sarcini.append(noua_sarcina)
            self.entry.delete(0, tk.END)
            self.actualizeaza_lista()
        except TaskError as e:
            messagebox.showwarning("Eroare Validare", str(e))

    def toggle_finalizat(self):
        try:
            index = self.lista_vizuala.curselection()[0]
            self.sarcini[index].finalizata = not self.sarcini[index].finalizata
            self.actualizeaza_lista()
        except IndexError:
            messagebox.showinfo("Info", "Selecteaza o sarcina mai intai!")

    def actualizeaza_lista(self):
        self.lista_vizuala.delete(0, tk.END)
        for s in self.sarcini:
            self.lista_vizuala.insert(tk.END, str(s))

        total = len(self.sarcini)
        finalizate = sum(1 for s in self.sarcini if s.finalizata)
        self.label_contor.config(text=f"Total: {total} | Finalizate: {finalizate} | Ramase: {total - finalizate}")

    def sterge_sarcina(self):
        try:
            index = self.lista_vizuala.curselection()[0]
            titlu = self.sarcini[index].titlu
            confirmare = messagebox.askyesno("Confirmare", f"Stergi sarcina '{titlu}'?")
            if confirmare:
                del self.sarcini[index]
                self.actualizeaza_lista()
        except IndexError:
            messagebox.showinfo("Info", "Selecteaza o sarcina pentru a o sterge!")

    def incarca_date(self):
        try:
            with open("date_to_do.json", "r", encoding="utf-8") as f:
                date_raw = json.load(f)
                self.sarcini = [Sarcina.din_dictionar(d) for d in date_raw]
        except (FileNotFoundError, json.JSONDecodeError):
            self.sarcini = []

    def salveaza_si_inchide(self):
        try:
            with open("date_to_do.json", "w", encoding="utf-8") as f:
                json.dump([s.__dict__ for s in self.sarcini], f, ensure_ascii=False, indent=2)
            self.destroy()
        except Exception as e:
            messagebox.showerror("Eroare Salvare", f"Nu s-a putut salva: {e}")


if __name__ == "__main__":
    app = AplicatieToDo()
    app.mainloop()
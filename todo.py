import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import xml.etree.ElementTree as ET
import os
from datetime import datetime

# ======================
# MODEL
# ======================

class Zadatak:
    """Osnovna klasa zadatka"""
    def __init__(self, opis, rok, dovrsen=False):
        self.opis = opis
        self.rok = rok
        self.dovrsen = dovrsen

    def oznaci_dovrsen(self):
        """Promijeni status dovršenosti"""
        self.dovrsen = not self.dovrsen

    def __str__(self):
        status = "✔️" if self.dovrsen else "❌"
        return f"{status} {self.opis} (due: {self.rok})"


class ObicanZadatak(Zadatak):
    """Zadatak bez prioriteta"""
    pass


class PrioritetniZadatak(Zadatak):
    """Zadatak s prioritetom"""
    def __init__(self, opis, rok, prioritet, dovrsen=False):
        super().__init__(opis, rok, dovrsen)
        self.prioritet = prioritet

    def __str__(self):
        status = "✔️" if self.dovrsen else "❌"
        return f"{status} {self.opis} (due: {self.rok}, priority: {self.prioritet})"


# ======================
# APLIKACIJA
# ======================

class TaskMasterPro:
    """Glavna klasa aplikacije TaskMaster Pro"""

    def __init__(self, root):
        self.root = root
        self.root.title("🧠 TaskMaster Pro")
        self.root.geometry("600x500")
        self.root.config(bg="#f3f4f6")

        self.zadaci = []

        # ========== LOGOTIP ==========
        logo = tk.Label(root, text="🧠 TaskMaster Pro", font=("Segoe UI", 18, "bold"), bg="#f3f4f6", fg="#333")
        logo.pack(pady=10)

        # ========== MENI ==========
        self.kreiraj_meni()

        # ========== OKVIRI ==========
        unos_frame = tk.Frame(root, bg="#f3f4f6")
        unos_frame.pack(pady=5)

        prikaz_frame = tk.Frame(root)
        prikaz_frame.pack(pady=5, fill="both", expand=True)

        gumbi_frame = tk.Frame(root, bg="#f3f4f6")
        gumbi_frame.pack(pady=10)

        # ========== POLJA ZA UNOS ==========
        tk.Label(unos_frame, text="Task description:", bg="#f3f4f6").grid(row=0, column=0)
        self.opis_entry = tk.Entry(unos_frame, width=35)
        self.opis_entry.grid(row=0, column=1, padx=5, pady=3)

        tk.Label(unos_frame, text="Due date (YYYY-MM-DD):", bg="#f3f4f6").grid(row=1, column=0)
        self.rok_entry = tk.Entry(unos_frame, width=35)
        self.rok_entry.grid(row=1, column=1, padx=5, pady=3)

        self.prioritet_var = tk.BooleanVar()
        tk.Checkbutton(unos_frame, text="Priority task", variable=self.prioritet_var,
                       command=self.toggle_prioritet, bg="#f3f4f6").grid(row=2, column=0, columnspan=2)

        tk.Label(unos_frame, text="Priority level:", bg="#f3f4f6").grid(row=3, column=0)
        self.combo_prioritet = ttk.Combobox(unos_frame, values=["High", "Medium", "Low"], state="disabled")
        self.combo_prioritet.grid(row=3, column=1, padx=5)

        tk.Button(unos_frame, text="➕ Add task", command=self.dodaj_zadatak, bg="#4caf50", fg="white").grid(
            row=4, column=0, columnspan=2, pady=5
        )

        # ========== LISTBOX ==========
        self.listbox = tk.Listbox(prikaz_frame, width=70, height=12)
        self.listbox.pack(side="left", fill="both", expand=True)
        scrollbar = tk.Scrollbar(prikaz_frame, orient="vertical", command=self.listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.listbox.config(yscrollcommand=scrollbar.set)

        # ========== GUMBI ==========
        tk.Button(gumbi_frame, text="✔ Mark done", command=self.oznaci_dovrsen, bg="#2196f3", fg="white").grid(row=0, column=0, padx=5)
        tk.Button(gumbi_frame, text="🗑 Delete", command=self.obrisi_zadatak, bg="#f44336", fg="white").grid(row=0, column=1, padx=5)
        tk.Button(gumbi_frame, text="💾 Save", command=self.spremi_xml, bg="#9c27b0", fg="white").grid(row=0, column=2, padx=5)
        tk.Button(gumbi_frame, text="📂 Load", command=self.ucitaj_xml, bg="#607d8b", fg="white").grid(row=0, column=3, padx=5)

        # ========== STATUSNA TRAKA ==========
        self.status_var = tk.StringVar()
        self.status_label = tk.Label(root, textvariable=self.status_var, anchor="w", bg="#e0e0e0", fg="#333")
        self.status_label.pack(fill="x", side="bottom")
        self.azuriraj_status("Welcome to TaskMaster Pro!")

        # Responzivni layout
        for i in range(2):
            unos_frame.grid_columnconfigure(i, weight=1)

        self.osvjezi_prikaz()

    # ----------------------
    # MENI
    # ----------------------
    def kreiraj_meni(self):
        meni = tk.Menu(self.root)
        self.root.config(menu=meni)

        file_menu = tk.Menu(meni, tearoff=0)
        file_menu.add_command(label="Save", command=self.spremi_xml)
        file_menu.add_command(label="Load", command=self.ucitaj_xml)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit)
        meni.add_cascade(label="File", menu=file_menu)

        help_menu = tk.Menu(meni, tearoff=0)
        help_menu.add_command(label="About", command=self.o_aplikaciji)
        meni.add_cascade(label="Help", menu=help_menu)

    # ----------------------
    # STATUS
    # ----------------------
    def azuriraj_status(self, tekst):
        ukupno = len(self.zadaci)
        dovrseni = sum(1 for z in self.zadaci if z.dovrsen)
        self.status_var.set(f"{tekst} | Tasks: {ukupno} | Done: {dovrseni}")

    # ----------------------
    # LOGIKA
    # ----------------------
    def toggle_prioritet(self):
        if self.prioritet_var.get():
            self.combo_prioritet.config(state="readonly")
        else:
            self.combo_prioritet.config(state="disabled")
            self.combo_prioritet.set("")

    def dodaj_zadatak(self):
        opis = self.opis_entry.get().strip()
        rok = self.rok_entry.get().strip()

        if not opis or not rok:
            messagebox.showwarning("Input error", "Please enter task description and due date.")
            return

        # Validacija datuma
        try:
            datetime.strptime(rok, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Invalid date", "Please use date format YYYY-MM-DD.")
            return

        if self.prioritet_var.get():
            prioritet = self.combo_prioritet.get()
            if not prioritet:
                messagebox.showwarning("Priority missing", "Please select a priority level.")
                return
            zad = PrioritetniZadatak(opis, rok, prioritet)
        else:
            zad = ObicanZadatak(opis, rok)

        self.zadaci.append(zad)
        self.osvjezi_prikaz()
        self.azuriraj_status("Task added.")
        self.opis_entry.delete(0, tk.END)
        self.rok_entry.delete(0, tk.END)
        self.combo_prioritet.set("")

    def osvjezi_prikaz(self):
        self.listbox.delete(0, tk.END)
        for zad in self.zadaci:
            prikaz = str(zad)
            self.listbox.insert(tk.END, prikaz)
            idx = self.listbox.size() - 1

            if isinstance(zad, PrioritetniZadatak):
                if zad.prioritet == "High":
                    self.listbox.itemconfig(idx, {'bg': '#ffcccc'})
                elif zad.prioritet == "Medium":
                    self.listbox.itemconfig(idx, {'bg': '#fff2cc'})
                else:
                    self.listbox.itemconfig(idx, {'bg': '#ccffcc'})
            if zad.dovrsen:
                self.listbox.itemconfig(idx, {'fg': 'gray'})

    def oznaci_dovrsen(self):
        indeks = self.listbox.curselection()
        if not indeks:
            messagebox.showwarning("Warning", "Select a task first.")
            return
        zad = self.zadaci[indeks[0]]
        zad.oznaci_dovrsen()
        self.osvjezi_prikaz()
        self.azuriraj_status("Task status changed.")

    def obrisi_zadatak(self):
        indeks = self.listbox.curselection()
        if not indeks:
            messagebox.showwarning("Warning", "Select a task to delete.")
            return
        del self.zadaci[indeks[0]]
        self.osvjezi_prikaz()
        self.azuriraj_status("Task deleted.")

    # ----------------------
    # XML FUNKCIJE
    # ----------------------
    def spremi_xml(self):
        putanja = filedialog.asksaveasfilename(defaultextension=".xml", filetypes=[("XML files", "*.xml")])
        if not putanja:
            return

        root_el = ET.Element("zadaci")
        for zad in self.zadaci:
            tip = "prioritetni" if isinstance(zad, PrioritetniZadatak) else "obican"
            zad_el = ET.SubElement(root_el, "zadatak", {"tip": tip})
            ET.SubElement(zad_el, "opis").text = zad.opis
            ET.SubElement(zad_el, "rok").text = zad.rok
            ET.SubElement(zad_el, "dovrsen").text = str(zad.dovrsen)
            if isinstance(zad, PrioritetniZadatak):
                ET.SubElement(zad_el, "prioritet").text = zad.prioritet

        tree = ET.ElementTree(root_el)
        try:
            tree.write(putanja, encoding="utf-8", xml_declaration=True)
            self.azuriraj_status("Tasks saved successfully.")
            messagebox.showinfo("Save", "Tasks saved successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save tasks.\n{e}")

    def ucitaj_xml(self):
        putanja = filedialog.askopenfilename(filetypes=[("XML files", "*.xml")])
        if not putanja or not os.path.exists(putanja):
            return

        try:
            tree = ET.parse(putanja)
            root = tree.getroot()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to read XML.\n{e}")
            return

        self.zadaci = []
        for z_el in root.findall("zadatak"):
            tip = z_el.attrib.get("tip", "obican")
            opis = z_el.findtext("opis")
            rok = z_el.findtext("rok")
            dovrsen = z_el.findtext("dovrsen") == "True"
            prioritet = z_el.findtext("prioritet")

            if tip == "prioritetni":
                zad = PrioritetniZadatak(opis, rok, prioritet, dovrsen)
            else:
                zad = ObicanZadatak(opis, rok, dovrsen)
            self.zadaci.append(zad)

        self.osvjezi_prikaz()
        self.azuriraj_status("Tasks loaded successfully.")
        messagebox.showinfo("Load", "Tasks loaded successfully!")

    # ----------------------
    # ABOUT WINDOW
    # ----------------------
    def o_aplikaciji(self):
        prozor = tk.Toplevel(self.root)
        prozor.title("About TaskMaster Pro")
        prozor.geometry("350x250")
        prozor.resizable(False, False)
        prozor.config(bg="#f3f4f6")

        logo = "TASK MASTER"
        tk.Label(prozor, text=logo, font=("Cambria", 32), bg="#f3f4f6", fg="#444").pack(pady=10)
        tk.Label(prozor, text="TaskMaster Pro v1.0", font=("Segoe UI", 11, "bold"), bg="#f3f4f6").pack()
        tk.Label(prozor, text="Author: Borna Lakoseljac 4.A", bg="#f3f4f6").pack(pady=5)
        tk.Label(prozor, text="A modern task organizer built with Tkinter.", bg="#f3f4f6").pack()


# ======================
# POKRETANJE
# ======================

if __name__ == "__main__":
    root = tk.Tk()
    app = TaskMasterPro(root)
    root.mainloop()

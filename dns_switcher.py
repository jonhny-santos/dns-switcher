import tkinter as tk
from tkinter import ttk, messagebox

DNS = {
    "Cloudflare": ("1.1.1.1", "1.0.0.1"),
    "Google": ("8.8.8.8", "8.8.4.4"),
    "AdGuard": ("94.140.14.14", "94.140.15.15"),
    "Quad9": ("9.9.9.9", "149.112.112.112"),
    "CleanBrowsing": ("185.228.168.9", "185.228.169.9"),
    "OpenDNS": ("208.67.222.222", "208.67.220.220")
}

def mostrar_dns():
    principal = combo_principal.get()
    secundario = combo_secundario.get()

    if principal and secundario:
        dns1 = DNS[principal][0]
        dns2 = DNS[secundario][1]

        messagebox.showinfo(
            "DNS Selecionado",
            f"DNS Primário: {dns1}\nDNS Secundário: {dns2}"
        )

janela = tk.Tk()
janela.title("DNS Switcher")
janela.geometry("500x250")

tk.Label(
    janela,
    text="Escolha o DNS Primário",
    font=("Segoe UI", 12)
).pack(pady=10)

combo_principal = ttk.Combobox(
    janela,
    values=list(DNS.keys()),
    state="readonly"
)
combo_principal.pack()

tk.Label(
    janela,
    text="Escolha o DNS Secundário",
    font=("Segoe UI", 12)
).pack(pady=10)

combo_secundario = ttk.Combobox(
    janela,
    values=list(DNS.keys()),
    state="readonly"
)
combo_secundario.pack()

tk.Button(
    janela,
    text="Confirmar",
    command=mostrar_dns
).pack(pady=20)

janela.mainloop()
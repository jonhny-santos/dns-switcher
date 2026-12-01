import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import re
import ctypes
import sys

DNS_PROVIDERS = {
    "Cloudflare": ("1.1.1.1", "1.0.0.1"),
    "Google": ("8.8.8.8", "8.8.4.4"),
    "Quad9": ("9.9.9.9", "149.112.112.112"),
    "OpenDNS": ("208.67.222.222", "208.67.220.220"),
    "AdGuard": ("94.140.14.14", "94.140.15.15"),
    "CleanBrowsing": ("185.228.168.9", "185.228.169.9")
}


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


if not is_admin():
    ctypes.windll.shell32.ShellExecuteW(
        None,
        "runas",
        sys.executable,
        " ".join(sys.argv),
        None,
        1
    )
    sys.exit()


def get_active_adapter():
    try:
        cmd = """
        Get-NetAdapter |
        Where-Object {
            $_.Status -eq 'Up' -and
            $_.HardwareInterface -eq $true
        } |
        Select-Object -First 1 -ExpandProperty Name
        """

        output = subprocess.check_output(
            ["powershell", "-Command", cmd],
            text=True,
            encoding="utf-8"
        )

        adapter_name = output.strip()

        if adapter_name:
            return adapter_name

    except Exception:
        pass

    return "Ethernet"


def apply_dns():
    provider = combo.get()

    if not provider:
        messagebox.showwarning(
            "Aviso",
            "Selecione um provedor DNS."
        )
        return

    dns1, dns2 = DNS_PROVIDERS[provider]

    try:
        subprocess.run(
            f'netsh interface ipv4 set dnsservers name="{adapter}" static {dns1} primary',
            shell=True,
            check=True
        )

        subprocess.run(
            f'netsh interface ipv4 add dnsservers name="{adapter}" {dns2} index=2',
            shell=True,
            check=True
        )

        subprocess.run(
            "ipconfig /flushdns",
            shell=True
        )

        update_current_dns()

        messagebox.showinfo(
            "Sucesso",
            f"DNS configurado com sucesso!\n\nPrimário: {dns1}\nSecundário: {dns2}"
        )

    except Exception as e:
        messagebox.showerror(
            "Erro",
            str(e)
        )


def restore_automatic():
    try:

        subprocess.run(
            f'netsh interface ipv4 set dnsservers name="{adapter}" source=dhcp',
            shell=True,
            check=True
        )

        subprocess.run(
            "ipconfig /flushdns",
            shell=True
        )

        update_current_dns()

        messagebox.showinfo(
            "Sucesso",
            "DNS restaurado para automático (DHCP)."
        )

    except Exception as e:
        messagebox.showerror(
            "Erro",
            str(e)
        )


def get_current_dns():
    try:

        result = subprocess.check_output(
            f'netsh interface ipv4 show dnsservers name="{adapter}"',
            shell=True,
            text=True,
            encoding="cp1252",
            errors="ignore"
        )

        ips = re.findall(
            r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
            result
        )

        if ips:
            return "\n".join(ips)

        if "DHCP" in result.upper():
            return "DHCP / Automático"

        return "DHCP / Automático"

    except Exception:
        return "Não identificado"


def update_current_dns():
    current_dns_var.set(
        get_current_dns()
    )


def ping_dns():

    result_text.delete(
        "1.0",
        tk.END
    )

    result_text.insert(
        tk.END,
        "Testando...\n\n"
    )

    root.update()

    resultados = []

    for provider, dns in DNS_PROVIDERS.items():

        ip = dns[0]

        try:

            output = subprocess.check_output(
                f"ping -n 3 {ip}",
                shell=True,
                text=True,
                encoding="cp1252",
                errors="ignore"
            )

            numeros = re.findall(r'(\d+)ms', output)

            if numeros:
                media = numeros[-1]
            else:
                media = "N/A"

            resultados.append(
                (provider, media)
            )

        except Exception:
            resultados.append(
                (provider, "Erro")
            )

    result_text.delete(
        "1.0",
        tk.END
    )

    result_text.insert(
        tk.END,
        "Resultado dos testes:\n\n"
    )

    for provider, media in resultados:

        result_text.insert(
            tk.END,
            f"{provider:<15} {media} ms\n"
        )


adapter = get_active_adapter()

root = tk.Tk()
root.title("DNS Switcher Pro")
root.geometry("650x550")
root.resizable(False, False)

title = tk.Label(
    root,
    text="DNS Switcher Pro",
    font=("Segoe UI", 18, "bold")
)

title.pack(pady=10)

adapter_label = tk.Label(
    root,
    text=f"Adaptador detectado: {adapter}",
    font=("Segoe UI", 9)
)

adapter_label.pack()

combo = ttk.Combobox(
    root,
    state="readonly",
    values=list(DNS_PROVIDERS.keys()),
    width=30
)

combo.pack(pady=10)

combo.current(0)

btn_apply = tk.Button(
    root,
    text="Aplicar DNS",
    command=apply_dns,
    width=35
)

btn_apply.pack(pady=5)

btn_restore = tk.Button(
    root,
    text="Restaurar DNS Automático",
    command=restore_automatic,
    width=35
)

btn_restore.pack(pady=5)

frame = tk.Frame(root)

frame.pack(pady=15)

tk.Label(
    frame,
    text="DNS Atual:",
    font=("Segoe UI", 10, "bold")
).pack()

current_dns_var = tk.StringVar()

current_dns = tk.Label(
    frame,
    textvariable=current_dns_var,
    font=("Consolas", 10)
)

current_dns.pack()

update_current_dns()

btn_ping = tk.Button(
    root,
    text="Testar Latência dos DNS",
    command=ping_dns,
    width=35
)

btn_ping.pack(pady=10)

result_text = tk.Text(
    root,
    height=12,
    width=55,
    font=("Consolas", 10)
)

result_text.pack(pady=10)

root.mainloop()
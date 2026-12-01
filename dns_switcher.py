"""
DNS Switcher Pro

Autor: Jonhny Santos
GitHub: https://github.com/jonhny-santos

Copyright © 2026 Jonhny Santos
Todos os direitos reservados.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import re
import ctypes
import sys

DNS_PROVIDERS = {
    "Cloudflare": {
        "ipv4": ("1.1.1.1", "1.0.0.1"),
        "ipv6": ("2606:4700:4700::1111", "2606:4700:4700::1001")
    },

    "Google": {
        "ipv4": ("8.8.8.8", "8.8.4.4"),
        "ipv6": ("2001:4860:4860::8888", "2001:4860:4860::8844")
    },

    "Quad9": {
        "ipv4": ("9.9.9.9", "149.112.112.112"),
        "ipv6": ("2620:fe::fe", "2620:fe::9")
    },

    "OpenDNS": {
        "ipv4": ("208.67.222.222", "208.67.220.220"),
        "ipv6": ("2620:119:35::35", "2620:119:53::53")
    },

    "AdGuard": {
        "ipv4": ("94.140.14.14", "94.140.15.15"),
        "ipv6": ("2a10:50c0::ad1:ff", "2a10:50c0::ad2:ff")
    },

    "CleanBrowsing": {
        "ipv4": ("185.228.168.9", "185.228.169.9"),
        "ipv6": ("2a0d:2a00:1::2", "2a0d:2a00:2::2")
    },

    "Agner DNS": {
        "ipv4": ("45.163.79.58", "45.163.79.59"),
        "ipv6": (
            "2804:52f0:810:2::58",
            "2804:52f0:810:2::59"
        )
    }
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
            "Selecione um DNS."
        )
        return

    ipv4_primary, ipv4_secondary = DNS_PROVIDERS[provider]["ipv4"]
    ipv6_primary, ipv6_secondary = DNS_PROVIDERS[provider]["ipv6"]

    try:

        subprocess.run(
            f'netsh interface ipv4 set dnsservers name="{adapter}" static {ipv4_primary} primary',
            shell=True,
            check=True
        )

        subprocess.run(
            f'netsh interface ipv4 add dnsservers name="{adapter}" {ipv4_secondary} index=2',
            shell=True,
            check=True
        )

        subprocess.run(
            f'netsh interface ipv6 set dnsservers "{adapter}" static {ipv6_primary} primary',
            shell=True,
            check=True
        )

        subprocess.run(
            f'netsh interface ipv6 add dnsservers "{adapter}" {ipv6_secondary} index=2',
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
            f"""DNS aplicado

IPv4:
{ipv4_primary}
{ipv4_secondary}

IPv6:
{ipv6_primary}
{ipv6_secondary}
"""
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
            f'netsh interface ipv6 delete dnsservers "{adapter}" all',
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
            "DNS restaurado para automático."
        )

    except Exception as e:
        messagebox.showerror(
            "Erro",
            str(e)
        )
def get_current_dns():

    try:

        ipv4 = subprocess.check_output(
            f'netsh interface ipv4 show dnsservers name="{adapter}"',
            shell=True,
            text=True,
            encoding="cp1252",
            errors="ignore"
        )

        ipv6 = subprocess.check_output(
            f'netsh interface ipv6 show dnsservers "{adapter}"',
            shell=True,
            text=True,
            encoding="cp1252",
            errors="ignore"
        )

        ips4 = re.findall(
            r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
            ipv4
        )

        ips6 = re.findall(
            r'(?:[0-9a-fA-F]{1,4}:){2,}[0-9a-fA-F:]*',
            ipv6
        )

        resultado = []

        if ips4:
            resultado.append(
                "IPv4:\n" + "\n".join(ips4)
            )

        ipv6_filtrado = []

        for ip in ips6:

            ip = ip.strip()

            if (
                ":" in ip
                and len(ip) > 3
                and ip not in ipv6_filtrado
            ):

                ipv6_filtrado.append(ip)

        if ipv6_filtrado:

            resultado.append(
                "IPv6:\n" + "\n".join(ipv6_filtrado)
            )

        if resultado:
            return "\n\n".join(resultado)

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

        ip = dns["ipv4"][0]

        try:

            output = subprocess.check_output(
                f"ping -n 3 {ip}",
                shell=True,
                text=True,
                encoding="cp1252",
                errors="ignore"
            )

            numeros = re.findall(
                r'(\d+)ms',
                output
            )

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

    # Melhor DNS
    validos = []

    for provider, media in resultados:

        if str(media).isdigit():

            validos.append(
                (
                    provider,
                    int(media)
                )
            )

    if validos:

        melhor = min(
            validos,
            key=lambda x: x[1]
        )

        result_text.insert(
            tk.END,
            f"\n\n🏆 Melhor DNS: {melhor[0]} ({melhor[1]} ms)"
        )

adapter = get_active_adapter()

root = tk.Tk()
root.title("DNS Switcher Pro")
root.geometry("850x700")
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
footer = tk.Label(
    root,
    text="© 2026 Jonhny Santos",
    font=("Segoe UI", 8)
)

footer.pack(
    side="bottom",
    pady=5
)

root.mainloop()

root.mainloop()
footer = tk.Label(
    root,
    text="© 2026 Jonhny Santos",
    font=("Segoe UI", 8)
)

footer.pack(side="bottom", pady=5)
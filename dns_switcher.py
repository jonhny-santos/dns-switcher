"""
DNS Switcher Pro

Autor: Jonhny Santos
GitHub: https://github.com/jonhny-santos

Copyright © 2026 Jonhny Santos
Todos os direitos reservados.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed
import ctypes
import ipaddress
import os
import re
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import messagebox, ttk

DNS_PROVIDERS = {
    "Cloudflare": {
        "ipv4": ("1.1.1.1", "1.0.0.1"),
        "ipv6": ("2606:4700:4700::1111", "2606:4700:4700::1001"),
        "icon": "icons/cloudflare.png",
        "desc": "Mais privacidade",
    },
    "Google": {
        "ipv4": ("8.8.8.8", "8.8.4.4"),
        "ipv6": ("2001:4860:4860::8888", "2001:4860:4860::8844"),
        "icon": "icons/google.png",
        "desc": "Confiável",
    },
    "AdGuard": {
        "ipv4": ("94.140.14.14", "94.140.15.15"),
        "ipv6": ("2a10:50c0::ad1:ff", "2a10:50c0::ad2:ff"),
        "icon": "icons/adguard.png",
        "desc": "Sem anúncios",
    },
    "Quad9": {
        "ipv4": ("9.9.9.9", "149.112.112.112"),
        "ipv6": ("2620:fe::fe", "2620:fe::9"),
        "icon": "icons/quad9.png",
        "desc": "Bloqueia ameaças",
    },
    "CleanBrowsing": {
        "ipv4": ("185.228.168.9", "185.228.169.9"),
        "ipv6": ("2a0d:2a00:1::2", "2a0d:2a00:2::2"),
        "icon": "icons/cleanbrowsing.png",
        "desc": "Navegação limpa",
    },
    "OpenDNS": {
        "ipv4": ("208.67.222.222", "208.67.220.220"),
        "ipv6": ("2620:119:35::35", "2620:119:53::53"),
        "icon": "icons/opendns.png",
        "desc": "Segurança familiar",
    },
    "Agner DNS": {
        "ipv4": ("45.163.79.58", "45.163.79.59"),
        "ipv6": ("2804:52f0:810:2::58", "2804:52f0:810:2::59"),
        "icon": "icons/agner.png",
        "desc": "Baixa latência",
    },
}

NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)
IGNORED_PREFIXES = ("loopback", "vethernet", "wsl", "vmware", "virtualbox")


def resource_path(relative_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base_path, relative_path)


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def elevate_without_console():
    """Reexecuta como administrador usando pythonw.exe (sem janela preta de terminal)."""
    exe = sys.executable
    if exe.lower().endswith("python.exe"):
        pythonw = exe[:-10] + "pythonw.exe"
        if os.path.exists(pythonw):
            exe = pythonw

    params = subprocess.list2cmdline(sys.argv)
    ctypes.windll.shell32.ShellExecuteW(None, "runas", exe, params, None, 0)
    sys.exit()


if not is_admin():
    elevate_without_console()


def run_cmd(args: list[str], encoding: str = "cp850") -> str:
    result = subprocess.run(
        args,
        capture_output=True,
        text=True,
        encoding=encoding,
        errors="ignore",
        creationflags=NO_WINDOW,
        check=True,
    )
    return result.stdout


def get_active_adapters() -> list[str]:
    """Lista interfaces físicas conectadas via netsh nativo (ignora adaptadores virtuais)."""
    try:
        output = run_cmd(["netsh", "interface", "show", "interface"])
        adapters = []
        for line in output.splitlines():
            match = re.match(
                r"^\s*\S+\s+(Conectado|Connected)\s+\S+\s+(.+?)\s*$",
                line,
                re.IGNORECASE,
            )
            if match:
                name = match.group(2).strip()
                if name and not name.lower().startswith(IGNORED_PREFIXES):
                    adapters.append(name)
        if adapters:
            return adapters
    except Exception:
        pass

    return ["Ethernet"]


def get_selected_adapter() -> str:
    return adapter_combo.get().strip()


def apply_dns():
    adapter = get_selected_adapter()
    provider = combo.get()

    if not adapter:
        messagebox.showwarning("Aviso", "Selecione um adaptador de rede.")
        return

    if not provider:
        messagebox.showwarning("Aviso", "Selecione um provedor DNS.")
        return

    ipv4_primary, ipv4_secondary = DNS_PROVIDERS[provider]["ipv4"]
    ipv6_primary, ipv6_secondary = DNS_PROVIDERS[provider]["ipv6"]

    try:
        run_cmd([
            "netsh", "interface", "ipv4", "set", "dnsservers",
            f"name={adapter}", "static", ipv4_primary, "primary",
        ])
        run_cmd([
            "netsh", "interface", "ipv4", "add", "dnsservers",
            f"name={adapter}", ipv4_secondary, "index=2",
        ])
        run_cmd([
            "netsh", "interface", "ipv6", "set", "dnsservers",
            f"name={adapter}", "static", ipv6_primary, "primary",
        ])
        run_cmd([
            "netsh", "interface", "ipv6", "add", "dnsservers",
            f"name={adapter}", ipv6_secondary, "index=2",
        ])
        run_cmd(["ipconfig", "/flushdns"])

        update_current_dns()

        messagebox.showinfo(
            "Sucesso",
            f"DNS ({provider}) aplicado em '{adapter}':\n\n"
            f"IPv4:\n{ipv4_primary}\n{ipv4_secondary}\n\n"
            f"IPv6:\n{ipv6_primary}\n{ipv6_secondary}",
        )
    except subprocess.CalledProcessError as e:
        err_msg = e.stderr.strip() if e.stderr else str(e)
        messagebox.showerror("Erro ao aplicar DNS", err_msg)
    except Exception as e:
        messagebox.showerror("Erro", str(e))


def restore_automatic():
    adapter = get_selected_adapter()
    if not adapter:
        messagebox.showwarning("Aviso", "Selecione um adaptador de rede.")
        return

    try:
        run_cmd([
            "netsh", "interface", "ipv4", "set", "dnsservers",
            f"name={adapter}", "source=dhcp",
        ])
        run_cmd([
            "netsh", "interface", "ipv6", "delete", "dnsservers",
            f"name={adapter}", "all",
        ])
        run_cmd(["ipconfig", "/flushdns"])

        update_current_dns()

        messagebox.showinfo(
            "Sucesso",
            f"DNS restaurado para automático (DHCP) em '{adapter}'.",
        )
    except subprocess.CalledProcessError as e:
        err_msg = e.stderr.strip() if e.stderr else str(e)
        messagebox.showerror("Erro ao restaurar DNS", err_msg)
    except Exception as e:
        messagebox.showerror("Erro", str(e))


def get_current_dns(adapter: str) -> str:
    if not adapter:
        return "Nenhum adaptador selecionado"

    try:
        ipv4_out = run_cmd([
            "netsh", "interface", "ipv4", "show", "dnsservers", f"name={adapter}",
        ])
        ipv6_out = run_cmd([
            "netsh", "interface", "ipv6", "show", "dnsservers", f"name={adapter}",
        ])

        ips4 = []
        for token in re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", ipv4_out):
            try:
                ip_obj = ipaddress.ip_address(token)
                if ip_obj.version == 4 and str(ip_obj) not in ips4:
                    ips4.append(str(ip_obj))
            except ValueError:
                continue

        ips6 = []
        for token in re.findall(r"[0-9a-fA-F:]{3,39}", ipv6_out):
            try:
                ip_obj = ipaddress.ip_address(token)
                if ip_obj.version == 6 and str(ip_obj) not in ips6:
                    ips6.append(str(ip_obj))
            except ValueError:
                continue

        resultado = []
        if ips4:
            resultado.append("IPv4:\n" + "\n".join(ips4))
        if ips6:
            resultado.append("IPv6:\n" + "\n".join(ips6))

        return "\n\n".join(resultado) if resultado else "DHCP / Automático"

    except Exception:
        return "Não identificado"


def update_current_dns(*_args):
    current_dns_var.set(get_current_dns(get_selected_adapter()))


def _ping_single_provider(provider: str, ip: str) -> tuple[str, int | str]:
    try:
        output = run_cmd(["ping", "-n", "3", "-w", "1000", ip])
        numeros = re.findall(r"(\d+)\s*ms", output)
        if numeros:
            return provider, int(numeros[-1])
        return provider, "Timeout"
    except Exception:
        return provider, "Erro"


def _run_ping_worker():
    resultados_dict = {}
    with ThreadPoolExecutor(max_workers=len(DNS_PROVIDERS)) as executor:
        futures = {
            executor.submit(
                _ping_single_provider, provider, dns["ipv4"][0]
            ): provider
            for provider, dns in DNS_PROVIDERS.items()
        }
        for future in as_completed(futures):
            provider, media = future.result()
            resultados_dict[provider] = media

    resultados = [(p, resultados_dict[p]) for p in DNS_PROVIDERS]
    root.after(0, _render_ping_results, resultados)


def _render_ping_results(resultados: list[tuple[str, int | str]]):
    result_text.delete("1.0", tk.END)
    result_text.insert(tk.END, "Resultado dos testes:\n\n")

    validos = []
    for provider, media in resultados:
        if isinstance(media, int):
            result_text.insert(tk.END, f"{provider:<15} {media} ms\n")
            validos.append((provider, media))
        else:
            result_text.insert(tk.END, f"{provider:<15} {media}\n")

    if validos:
        melhor = min(validos, key=lambda x: x[1])
        result_text.insert(
            tk.END, f"\n🏆 Melhor DNS: {melhor[0]} ({melhor[1]} ms)"
        )

    btn_ping.config(state="normal", text="Testar Latência dos DNS")


def ping_dns():
    btn_ping.config(state="disabled", text="Testando...")
    result_text.delete("1.0", tk.END)
    result_text.insert(tk.END, "Testando latência em paralelo...\n\n")
    threading.Thread(target=_run_ping_worker, daemon=True).start()


# --- Interface Gráfica ---
root = tk.Tk()
root.title("DNS Switcher Pro")
root.geometry("600x700")
root.resizable(False, False)

try:
    icon_path = resource_path("dns.ico")
    if os.path.exists(icon_path):
        root.iconbitmap(icon_path)
except Exception:
    pass

PROVIDER_ICONS = {}
for name, info in DNS_PROVIDERS.items():
    img_path = resource_path(info["icon"])
    if os.path.exists(img_path):
        PROVIDER_ICONS[name] = tk.PhotoImage(file=img_path)

title = tk.Label(root, text="DNS Switcher Pro", font=("Segoe UI", 18, "bold"))
title.pack(pady=(15, 5))

adapter_frame = tk.Frame(root)
adapter_frame.pack(pady=5)

tk.Label(
    adapter_frame,
    text="Adaptador de Rede:",
    font=("Segoe UI", 9, "bold"),
).pack(side="left", padx=(0, 8))

adapters_list = get_active_adapters()
adapter_combo = ttk.Combobox(
    adapter_frame,
    state="readonly",
    values=adapters_list,
    width=28,
)
adapter_combo.pack(side="left")
adapter_combo.current(0)
adapter_combo.bind("<<ComboboxSelected>>", update_current_dns)

tk.Label(
    root,
    text="Provedor DNS:",
    font=("Segoe UI", 9, "bold"),
).pack(pady=(12, 2))

provider_frame = tk.Frame(root)
provider_frame.pack(pady=(0, 10))

combo = ttk.Combobox(
    provider_frame,
    state="readonly",
    values=list(DNS_PROVIDERS.keys()),
    width=24,
)
combo.pack(side="left", padx=(0, 10))
combo.current(0)

provider_badge = tk.Label(
    provider_frame,
    compound="left",
    font=("Segoe UI", 9, "bold"),
)
provider_badge.pack(side="left")


def update_provider_badge(*_args):
    selected = combo.get()
    info = DNS_PROVIDERS.get(selected, {})
    icon = PROVIDER_ICONS.get(selected)
    desc = info.get("desc", "")
    provider_badge.config(
        image=icon if icon else "",
        text=f" {desc}" if desc else "",
    )


combo.bind("<<ComboboxSelected>>", update_provider_badge)
update_provider_badge()

btn_apply = tk.Button(
    root,
    text="Aplicar DNS",
    command=apply_dns,
    width=35,
)
btn_apply.pack(pady=4)

btn_restore = tk.Button(
    root,
    text="Restaurar DNS Automático",
    command=restore_automatic,
    width=35,
)
btn_restore.pack(pady=4)

frame = tk.Frame(root)
frame.pack(pady=15)

tk.Label(
    frame,
    text="DNS Atual:",
    font=("Segoe UI", 10, "bold"),
).pack()

current_dns_var = tk.StringVar()
current_dns = tk.Label(
    frame,
    textvariable=current_dns_var,
    font=("Consolas", 10),
    justify="center",
)
current_dns.pack(pady=4)

update_current_dns()

btn_ping = tk.Button(
    root,
    text="Testar Latência dos DNS",
    command=ping_dns,
    width=35,
)
btn_ping.pack(pady=8)

result_text = tk.Text(
    root,
    height=12,
    width=55,
    font=("Consolas", 10),
)
result_text.pack(pady=8)

footer = tk.Label(
    root,
    text="© 2026 Jonhny Santos",
    font=("Segoe UI", 8),
)
footer.pack(side="bottom", pady=8)

root.mainloop()

import os
import platform
import re
import socket
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import messagebox, ttk

SISTEMA = platform.system()


def caminho_recurso(relativo):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, relativo)


PROVEDORES_DNS = {
    # --- AGNER DNS ---
    "Agner DNS (Proteção Ativa)": {
        "desc": "Proteção padrão (BR)",
        "icone": "agner.png",
        "ipv4": ["45.163.79.58", "45.163.79.59"],
        "ipv6": ["2804:52f0:810:2::58"],
    },
    "Agner DNS (Family)": {
        "desc": "Filtro familiar (BR)",
        "icone": "agner.png",
        "ipv4": ["45.163.79.60", "45.163.79.61"],
        "ipv6": [],
    },

    # --- PROVEDORES ORIGINAIS ---
    "Cloudflare": {
        "desc": "Mais privacidade",
        "icone": "cloudflare.png",
        "ipv4": ["1.1.1.1", "1.0.0.1"],
        "ipv6": ["2606:4700:4700::1111", "2606:4700:4700::1001"],
    },
    "Google": {
        "desc": "Alta velocidade",
        "icone": "google.png",
        "ipv4": ["8.8.8.8", "8.8.4.4"],
        "ipv6": ["2001:4860:4860::8888", "2001:4860:4860::8844"],
    },
    "AdGuard": {
        "desc": "Bloqueio de anúncios",
        "icone": "adguard.png",
        "ipv4": ["94.140.14.14", "94.140.15.15"],
        "ipv6": ["2a10:50c0::ad1:ff", "2a10:50c0::ad2:ff"],
    },
    "Quad9": {
        "desc": "Bloqueio de malware",
        "icone": "quad9.png",
        "ipv4": ["9.9.9.9", "149.112.112.112"],
        "ipv6": ["2620:fe::fe", "2620:fe::9"],
    },
    "CleanBrowsing": {
        "desc": "Filtro familiar",
        "icone": "cleanbrowsing.png",
        "ipv4": ["185.228.168.9", "185.228.169.9"],
        "ipv6": ["2a0d:2a00:1::2", "2a0d:2a00:2::2"],
    },
    "OpenDNS": {
        "desc": "Estabilidade corporativa",
        "icone": "opendns.png",
        "ipv4": ["208.67.222.222", "208.67.220.220"],
        "ipv6": ["2620:119:35::35", "2620:119:53::53"],
    },

    # --- OUTROS GRATUITOS ---
    "AdGuard Família": {
        "desc": "Anúncios + controle parental",
        "icone": "adguard.png",
        "ipv4": ["94.140.14.15", "94.140.15.16"],
        "ipv6": ["2a10:50c0::bad1:ff", "2a10:50c0::bad2:ff"],
    },
    "Cloudflare Malware": {
        "desc": "Bloqueio de malware (1.1.1.2)",
        "icone": "cloudflare.png",
        "ipv4": ["1.1.1.2", "1.0.0.2"],
        "ipv6": ["2606:4700:4700::1112", "2606:4700:4700::1002"],
    },
    "Cloudflare Família": {
        "desc": "Malware + filtro adulto (1.1.1.3)",
        "icone": "cloudflare.png",
        "ipv4": ["1.1.1.3", "1.0.0.3"],
        "ipv6": ["2606:4700:4700::1113", "2606:4700:4700::1003"],
    },
    "Control D (Ads & Malware)": {
        "desc": "Bloqueio de anúncios e ameaças",
        "icone": "controld.png",
        "ipv4": ["76.76.2.2", "76.76.10.2"],
        "ipv6": ["2606:1a40::2", "2606:1a40:1::2"],
    },
    "DNS.SB": {
        "desc": "Privacidade sem registros",
        "icone": "dnssb.png",
        "ipv4": ["185.222.222.222", "45.11.45.11"],
        "ipv6": ["2a09::", "2a11::"],
    },
    "Comodo Secure": {
        "desc": "Proteção antiphishing",
        "icone": "comodo.png",
        "ipv4": ["8.26.56.26", "8.20.247.20"],
        "ipv6": ["2620:0:ccc::2", "2620:0:ccd::2"],
    },
}


def executar_comando(cmd):
    kwargs = {"capture_output": True, "text": True, "encoding": "utf-8", "errors": "ignore"}
    if SISTEMA == "Windows":
        kwargs["creationflags"] = subprocess.CREATE_NO_WINDOW
    return subprocess.run(cmd, **kwargs)


def listar_adaptadores():
    adaptadores = []
    if SISTEMA == "Windows":
        res = executar_comando(["netsh", "interface", "show", "interface"])
        for linha in res.stdout.splitlines():
            partes = re.split(r"\s{2,}", linha.strip())
            if len(partes) >= 4 and partes[0] in ("Enabled", "Habilitado"):
                adaptadores.append(partes[-1])
    elif SISTEMA == "Linux":
        res = executar_comando(["nmcli", "-t", "-f", "NAME,STATE", "connection", "show", "--active"])
        for linha in res.stdout.splitlines():
            if ":" in linha:
                nome, estado = linha.rsplit(":", 1)
                if estado == "activated":
                    adaptadores.append(nome)
    return adaptadores if adaptadores else ["Ethernet"]


def obter_dns_atual(adaptador):
    ipv4_list, ipv6_list = [], []
    if SISTEMA == "Windows":
        ps_cmd = (
            f"Get-DnsClientServerAddress -InterfaceAlias '{adaptador}' | "
            "Select-Object AddressFamily,ServerAddresses | ConvertTo-Json"
        )
        res = executar_comando(["powershell", "-NoProfile", "-Command", ps_cmd])
        ips = re.findall(r'"([0-9a-fA-F:\.]+)"', res.stdout)
        for ip in ips:
            if ":" in ip:
                ipv6_list.append(ip)
            elif "." in ip:
                ipv4_list.append(ip)
    elif SISTEMA == "Linux":
        res = executar_comando(["nmcli", "-t", "-f", "IP4.DNS,IP6.DNS", "connection", "show", adaptador])
        for linha in res.stdout.splitlines():
            if linha.startswith("IP4.DNS"):
                ipv4_list.append(linha.split(":", 1)[1].strip())
            elif linha.startswith("IP6.DNS"):
                ipv6_list.append(linha.split(":", 1)[1].strip())

    return ipv4_list, ipv6_list


def aplicar_dns_sistema(adaptador, ipv4, ipv6):
    if SISTEMA == "Windows":
        cmds = []
        if ipv4:
            cmds.append(["netsh", "interface", "ipv4", "set", "dns", f"name={adaptador}", "static", ipv4[0]])
            if len(ipv4) > 1:
                cmds.append(["netsh", "interface", "ipv4", "add", "dns", f"name={adaptador}", ipv4[1], "index=2"])
        else:
            cmds.append(["netsh", "interface", "ipv4", "set", "dns", f"name={adaptador}", "dhcp"])

        if ipv6:
            cmds.append(["netsh", "interface", "ipv6", "set", "dns", f"name={adaptador}", "static", ipv6[0]])
            if len(ipv6) > 1:
                cmds.append(["netsh", "interface", "ipv6", "add", "dns", f"name={adaptador}", ipv6[1], "index=2"])
        else:
            cmds.append(["netsh", "interface", "ipv6", "set", "dns", f"name={adaptador}", "dhcp"])

        cmds.append(["ipconfig", "/flushdns"])
    elif SISTEMA == "Linux":
        cmds = [
            ["nmcli", "connection", "modify", adaptador, "ipv4.ignore-auto-dns", "yes" if ipv4 else "no"],
            ["nmcli", "connection", "modify", adaptador, "ipv4.dns", " ".join(ipv4)],
            ["nmcli", "connection", "modify", adaptador, "ipv6.ignore-auto-dns", "yes" if ipv6 else "no"],
            ["nmcli", "connection", "modify", adaptador, "ipv6.dns", " ".join(ipv6)],
            ["nmcli", "connection", "up", adaptador],
        ]
    else:
        raise RuntimeError(f"Sistema operacional não suportado: {SISTEMA}")

    for cmd in cmds:
        res = executar_comando(cmd)
        if res.returncode != 0 and "flushdns" not in cmd:
            raise RuntimeError(res.stderr.strip() or f"Falha ao executar: {' '.join(cmd)}")


def restaurar_dns_sistema(adaptador):
    if SISTEMA == "Windows":
        cmds = [
            ["netsh", "interface", "ipv4", "set", "dns", f"name={adaptador}", "dhcp"],
            ["netsh", "interface", "ipv6", "set", "dns", f"name={adaptador}", "dhcp"],
            ["ipconfig", "/flushdns"],
        ]
    elif SISTEMA == "Linux":
        cmds = [
            ["nmcli", "connection", "modify", adaptador, "ipv4.ignore-auto-dns", "no"],
            ["nmcli", "connection", "modify", adaptador, "ipv4.dns", ""],
            ["nmcli", "connection", "modify", adaptador, "ipv6.ignore-auto-dns", "no"],
            ["nmcli", "connection", "modify", adaptador, "ipv6.dns", ""],
            ["nmcli", "connection", "up", adaptador],
        ]
    else:
        raise RuntimeError(f"Sistema operacional não suportado: {SISTEMA}")

    for cmd in cmds:
        res = executar_comando(cmd)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.strip() or f"Falha ao executar: {' '.join(cmd)}")


def medir_latencia_tcp(ip, porta=53, timeout=1.5):
    try:
        inicio = time.perf_counter()
        with socket.create_connection((ip, porta), timeout=timeout):
            fim = time.perf_counter()
        return round((fim - inicio) * 1000, 1)
    except Exception:
        return None


class DNSSwitcherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("DNS Switcher Pro")
        self.root.geometry("540x680")
        self.root.resizable(False, False)

        ico_path = caminho_recurso("dns.ico")
        if SISTEMA == "Windows" and os.path.exists(ico_path):
            self.root.iconbitmap(ico_path)

        tk.Label(root, text="DNS Switcher Pro", font=("Segoe UI", 18, "bold")).pack(pady=(18, 12))

        frame_adapt = tk.Frame(root)
        frame_adapt.pack(pady=5)
        tk.Label(frame_adapt, text="Adaptador de Rede:", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT, padx=6)
        self.adaptadores = listar_adaptadores()
        self.combo_adaptador = ttk.Combobox(frame_adapt, values=self.adaptadores, state="readonly", width=28)
        self.combo_adaptador.set(self.adaptadores[0])
        self.combo_adaptador.pack(side=tk.LEFT)
        self.combo_adaptador.bind("<<ComboboxSelected>>", lambda e: self.atualizar_exibicao_dns())

        tk.Label(root, text="Provedor DNS:", font=("Segoe UI", 10, "bold")).pack(pady=(14, 4))
        frame_prov = tk.Frame(root)
        frame_prov.pack()
        self.combo_provedor = ttk.Combobox(frame_prov, values=list(PROVEDORES_DNS.keys()), state="readonly", width=25)
        self.combo_provedor.set("Agner DNS (Proteção Ativa)")
        self.combo_provedor.pack(side=tk.LEFT, padx=6)
        self.combo_provedor.bind("<<ComboboxSelected>>", self.atualizar_descricao_provedor)

        self.img_atual = None
        self.lbl_icone = tk.Label(frame_prov)
        self.lbl_icone.pack(side=tk.LEFT, padx=2)

        self.lbl_desc = tk.Label(frame_prov, text="", font=("Segoe UI", 10, "bold"))
        self.lbl_desc.pack(side=tk.LEFT, padx=4)
        self.atualizar_descricao_provedor()

        tk.Button(root, text="Aplicar DNS", width=38, height=1, command=self.aplicar_dns).pack(pady=(16, 6))
        tk.Button(root, text="Restaurar DNS Automático", width=38, height=1, command=self.restaurar_dns).pack(pady=4)

        tk.Label(root, text="DNS Atual:", font=("Segoe UI", 11, "bold")).pack(pady=(16, 6))
        self.lbl_dns_atual = tk.Label(root, text="Carregando...", font=("Consolas", 10), justify=tk.CENTER)
        self.lbl_dns_atual.pack()

        tk.Button(root, text="Testar Latência dos DNS", width=38, height=1, command=self.iniciar_teste_latencia).pack(
            pady=(18, 10)
        )
        self.txt_latencia = tk.Text(root, width=60, height=9, font=("Consolas", 9), state=tk.DISABLED)
        self.txt_latencia.pack(pady=4)

        tk.Label(root, text="© 2026 Jonhny Santos", font=("Segoe UI", 9)).pack(side=tk.BOTTOM, pady=10)

        self.atualizar_exibicao_dns()

    def atualizar_descricao_provedor(self, event=None):
        prov = self.combo_provedor.get()
        dados = PROVEDORES_DNS[prov]
        self.lbl_desc.config(text=dados["desc"])

        caminho_ico = caminho_recurso(os.path.join("icons", dados["icone"]))
        if os.path.exists(caminho_ico):
            try:
                self.img_atual = tk.PhotoImage(file=caminho_ico)
                self.lbl_icone.config(image=self.img_atual)
            except Exception:
                self.lbl_icone.config(image="")
        else:
            self.lbl_icone.config(image="")

    def atualizar_exibicao_dns(self):
        adaptador = self.combo_adaptador.get()
        ipv4, ipv6 = obter_dns_atual(adaptador)
        v4_str = "\n".join(ipv4) if ipv4 else "Automático (DHCP)"
        v6_str = "\n".join(ipv6) if ipv6 else "Automático (DHCP)"
        self.lbl_dns_atual.config(text=f"IPv4:\n{v4_str}\n\nIPv6:\n{v6_str}")

    def aplicar_dns(self):
        adaptador = self.combo_adaptador.get()
        dados = PROVEDORES_DNS[self.combo_provedor.get()]
        try:
            aplicar_dns_sistema(adaptador, dados["ipv4"], dados["ipv6"])
            self.atualizar_exibicao_dns()
            messagebox.showinfo("Sucesso", f"DNS {self.combo_provedor.get()} aplicado em '{adaptador}'!")
        except Exception as e:
            messagebox.showerror(
                "Erro de Permissão/Execução",
                f"Não foi possível alterar o DNS.\nExecute como Administrador (Windows) ou sudo -E (Linux).\n\nDetalhe: {e}",
            )

    def restaurar_dns(self):
        adaptador = self.combo_adaptador.get()
        try:
            restaurar_dns_sistema(adaptador)
            self.atualizar_exibicao_dns()
            messagebox.showinfo("Sucesso", f"DNS automático (DHCP) restaurado em '{adaptador}'!")
        except Exception as e:
            messagebox.showerror("Erro", f"Falha ao restaurar DNS:\n{e}")

    def iniciar_teste_latencia(self):
        self.txt_latencia.config(state=tk.NORMAL)
        self.txt_latencia.delete("1.0", tk.END)
        self.txt_latencia.insert(tk.END, "Testando latência TCP (porta 53) dos provedores...\n\n")
        self.txt_latencia.config(state=tk.DISABLED)
        threading.Thread(target=self.executar_teste_latencia, daemon=True).start()

    def executar_teste_latencia(self):
        resultados = []
        for nome, dados in PROVEDORES_DNS.items():
            ip = dados["ipv4"][0]
            ms = medir_latencia_tcp(ip)
            resultados.append((ms if ms is not None else 9999, nome, ip, ms))

        resultados.sort(key=lambda x: x[0])

        self.txt_latencia.config(state=tk.NORMAL)
        self.txt_latencia.delete("1.0", tk.END)
        for _, nome, ip, ms in resultados:
            status = f"{ms} ms" if ms is not None else "Timeout / Bloqueado"
            self.txt_latencia.insert(tk.END, f"{nome:<27} ({ip:<15}) -> {status}\n")
        self.txt_latencia.config(state=tk.DISABLED)


if __name__ == "__main__":
    root = tk.Tk()
    app = DNSSwitcherApp(root)
    root.mainloop()

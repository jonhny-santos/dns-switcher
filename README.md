<div align="center">

# 🌐 DNS Switcher Pro

**Utilitário Multiplataforma de Gerenciamento DNS Dual-Stack (IPv4/IPv6) & Benchmark de Latência**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux-0F172A?style=for-the-badge&logo=windows&logoColor=white)](#como-executar)
[![Dual-Stack](https://img.shields.io/badge/Network-IPv4%20%26%20IPv6-10B981?style=for-the-badge)](#provedores-dns-suportados)
[![License: MIT](https://img.shields.io/badge/License-MIT-F59E0B?style=for-the-badge)](LICENSE)

*Alterne instantaneamente entre provedores DNS focados em privacidade, segurança e velocidade, meça a latência TCP em tempo real e restaure o DHCP automático com um clique.*

[Funcionalidades](#-funcionalidades) • [Arquitetura](#️-arquitetura-multiplataforma) • [Provedores DNS](#-provedores-dns-suportados) • [Como Executar](#-como-executar) • [Autor](#-autor)

</div>

---

## 🎯 Visão Geral

O **DNS Switcher Pro** é um utilitário desktop multiplataforma (**Windows** e **Linux**) desenvolvido em Python (`Tkinter`) sem dependências externas obrigatórias. Ele automatiza a troca de servidores DNS primários e secundários em **IPv4 e IPv6**, limpa o cache local de resolução de nomes e executa benchmarks de latência TCP na porta `53` para identificar o servidor mais rápido para a sua conexão atual.

> [!NOTE]
> **Zero Dependências Externas:** Desenvolvido integralmente com a biblioteca padrão do Python (`socket`, `subprocess`, `threading`, `tkinter`), garantindo leveza, fácil auditoria e empacotamento em executável portátil.

---

## 🚀 Funcionalidades

| Recurso | Descrição Técnica |
| :--- | :--- |
| **🔄 Configuração Dual-Stack** | Aplica automaticamente endereços primários e secundários em **IPv4** e **IPv6** na interface selecionada. |
| **🔌 Detecção de Interfaces** | Identifica todos os adaptadores/conexões de rede ativos (**Ethernet**, **Wi-Fi**, **VPN**) e exibe os servidores DNS em uso em tempo real. |
| **⚡ Benchmark de Latência** | Mede o tempo de resposta TCP (porta `53`) de todos os provedores simultaneamente e ordena a lista do mais rápido para o mais lento. |
| **🧹 Flush de Cache Automático** | Limpa o cache DNS local imediatamente após cada alteração para evitar resoluções antigas ou envenenadas. |
| **↩️ Restauração DHCP** | Reverte a interface de rede para obtenção automática via DHCP com um único clique. |

---

## ⚙️ Arquitetura Multiplataforma

| Operação | Windows 11 / Server | Linux (Ubuntu / Debian / Fedora) |
| :--- | :--- | :--- |
| **Leitura de Interfaces & DNS** | PowerShell (`Get-DnsClientServerAddress`) | `nmcli` (`NetworkManager`) |
| **Aplicação Dual-Stack** | `netsh interface ip/ipv6 set dnsservers` | `nmcli connection modify` + `up` (persistente sem sobrescrever `/etc/resolv.conf`) |
| **Limpeza de Cache DNS** | `ipconfig /flushdns` | `resolvectl flush-caches` / `nmcli` |

---

## 🛡️ Provedores DNS Suportados

| Provedor | Foco / Filtragem | IPv4 (Primário / Secundário) | IPv6 (Primário / Secundário) |
| :--- | :--- | :--- | :--- |
| **Agner DNS (Proteção Ativa)** | Segurança / Anti-Malware | `45.163.79.58` / `45.163.79.59` | `2804:52f0:810:2::58` |
| **Agner DNS (Family)** | Controle Parental | `45.163.79.60` / `45.163.79.61` | — |
| **Cloudflare** | Velocidade & Privacidade | `1.1.1.1` / `1.0.0.1` | `2606:4700:4700::1111` / `2606:4700:4700::1001` |
| **Cloudflare Malware** | Bloqueio de Malware | `1.1.1.2` / `1.0.0.2` | `2606:4700:4700::1112` / `2606:4700:4700::1002` |
| **Cloudflare Família** | Malware + Conteúdo Adulto | `1.1.1.3` / `1.0.0.3` | `2606:4700:4700::1113` / `2606:4700:4700::1003` |
| **Google Public DNS** | Estabilidade Global | `8.8.8.8` / `8.8.4.4` | `2001:4860:4860::8888` / `2001:4860:4860::8844` |
| **AdGuard DNS** | Bloqueio de Ads & Trackers | `94.140.14.14` / `94.140.15.15` | `2a10:50c0::ad1:ff` / `2a10:50c0::ad2:ff` |
| **AdGuard Família** | Ads + Controle Parental | `94.140.14.15` / `94.140.15.16` | `2a10:50c0::bad1:ff` / `2a10:50c0::bad2:ff` |
| **Quad9** | Threat Intelligence & DNSSEC | `9.9.9.9` / `149.112.112.112` | `2620:fe::fe` / `2620:fe::9` |
| **Control D (Ads & Malware)** | Bloqueio de Ads & Malware | `76.76.2.2` / `76.76.10.2` | `2606:1a40::2` / `2606:1a40:1::2` |
| **DNS.SB** | Privacidade / No-Logs | `185.222.222.222` / `45.11.45.11` | `2a09::` / `2a11::` |
| **CleanBrowsing** | Filtro Familiar | `185.228.168.9` / `185.228.169.9` | `2a0d:2a00:1::2` / `2a0d:2a00:2::2` |
| **OpenDNS** | Segurança Cisco Umbrella | `208.67.222.222` / `208.67.220.220` | `2620:119:35::35` / `2620:119:53::53` |
| **Comodo Secure** | Proteção contra Phishing | `8.26.56.26` / `8.20.247.20` | `2620:0:ccc::2` / `2620:0:ccd::2` |

---

## 💻 Como Executar

> [!IMPORTANT]
> Como o aplicativo altera configurações de interfaces de rede e limpa o cache DNS do sistema operacional, execute-o com privilégios elevados (**Administrador** no Windows ou **`sudo`** no Linux).

### 🪟 Windows

1. Certifique-se de ter o **Python 3.10+** instalado no Windows 11 (ou baixe o executável na aba **[Releases](../../releases)**).
2. Abra o **PowerShell** ou **Terminal** como **Administrador** e execute:

```powershell
python dns_switcher.py
```

### 🐧 Linux

1. Certifique-se de ter o **Python 3.10+**, `python3-tk` e o `NetworkManager` instalados:

```bash
sudo apt update && sudo apt install -y python3-tk network-manager
```

2. Abra o Terminal e execute com `sudo -E`:

```bash
sudo -E python3 dns_switcher.py
```

---

## 👨‍💻 Autor

Desenvolvido por **Jonhny Dias dos Santos** — Especialista em Segurança da Informação.

[![GitHub](https://img.shields.io/badge/GitHub-jonhny--santos-181717?style=flat-square&logo=github)](https://github.com/jonhny-santos)
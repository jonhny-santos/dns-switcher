# DNS Switcher Pro

Utilitário desktop multiplataforma (**Windows** e **Linux**) desenvolvido em Python (`Tkinter`) para alternar rapidamente entre servidores DNS públicos (IPv4 e IPv6), restaurar para DHCP automático, limpar o cache local e medir a latência de resposta em tempo real.

## Funcionalidades

- **Suporte Multiplataforma (Windows e Linux):** Detecta automaticamente o sistema operacional e adapta os comandos de rede:
  - **Windows:** Configuração via `netsh`, leitura via PowerShell (`Get-DnsClientServerAddress`) e limpeza de cache automática com `ipconfig /flushdns`.
  - **Linux:** Integração nativa via `nmcli` (`NetworkManager`), garantindo persistência sem sobrescrita do `/etc/resolv.conf`.
- **Configuração Dual-Stack:** Aplica automaticamente endereços primários e secundários em IPv4 e IPv6.
- **Detecção de Interfaces:** Lista todos os adaptadores/conexões de rede ativos (Ethernet, Wi-Fi, VPN) e exibe o DNS configurado em tempo real.
- **Teste de Latência:** Mede o tempo de resposta TCP (porta `53`) de todos os provedores e ordena do servidor mais rápido para o mais lento.
- **Restauração Automática:** Reverte a interface selecionada para obtenção automática via DHCP com um clique.

## Provedores DNS Suportados

- **Agner DNS (Proteção Ativa)** (`45.163.79.58` / `45.163.79.59` | IPv6: `2804:52f0:810:2::58`)
- **Agner DNS (Family)** (`45.163.79.60` / `45.163.79.61`)
- **Cloudflare** (`1.1.1.1` / `1.0.0.1` | IPv6: `2606:4700:4700::1111` / `2606:4700:4700::1001`)
- **Cloudflare Malware** (`1.1.1.2` / `1.0.0.2` | IPv6: `2606:4700:4700::1112` / `2606:4700:4700::1002`)
- **Cloudflare Família** (`1.1.1.3` / `1.0.0.3` | IPv6: `2606:4700:4700::1113` / `2606:4700:4700::1003`)
- **Google** (`8.8.8.8` / `8.8.4.4` | IPv6: `2001:4860:4860::8888` / `2001:4860:4860::8844`)
- **AdGuard** (`94.140.14.14` / `94.140.15.15` | IPv6: `2a10:50c0::ad1:ff` / `2a10:50c0::ad2:ff`)
- **AdGuard Família** (`94.140.14.15` / `94.140.15.16` | IPv6: `2a10:50c0::bad1:ff` / `2a10:50c0::bad2:ff`)
- **Quad9** (`9.9.9.9` / `149.112.112.112` | IPv6: `2620:fe::fe` / `2620:fe::9`)
- **Control D (Ads & Malware)** (`76.76.2.2` / `76.76.10.2` | IPv6: `2606:1a40::2` / `2606:1a40:1::2`)
- **DNS.SB** (`185.222.222.222` / `45.11.45.11` | IPv6: `2a09::` / `2a11::`)
- **CleanBrowsing** (`185.228.168.9` / `185.228.169.9` | IPv6: `2a0d:2a00:1::2` / `2a0d:2a00:2::2`)
- **OpenDNS** (`208.67.222.222` / `208.67.220.220` | IPv6: `2620:119:35::35` / `2620:119:53::53`)
- **Comodo Secure** (`8.26.56.26` / `8.20.247.20` | IPv6: `2620:0:ccc::2` / `2620:0:ccd::2`)

## Como Executar

### Windows
1. Certifique-se de ter o **Python 3.10+** instalado no Windows 11.
2. Abra o PowerShell ou Terminal como **Administrador** e execute:
```powershell
python dns_switcher.py

### Linux
1. Instale as dependências do Tkinter e do NetworkManager:
sudo apt update && sudo apt install python3-tk network-manager -y
2 - Execute o script com privilégios elevados preservando o ambiente gráfico:
sudo -E python3 dns_switcher.py


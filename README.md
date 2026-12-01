# DNS Switcher Pro

Utilitário desktop para Windows desenvolvido em Python para alternar rapidamente entre servidores DNS públicos (IPv4 e IPv6), limpar o cache local e medir a latência de resposta em paralelo.

## Funcionalidades

- **Configuração Dual-Stack:** Aplica automaticamente endereços primários e secundários em **IPv4** e **IPv6**.
- **Detecção de Interfaces:** Lista todos os adaptadores de rede ativos (Ethernet, Wi-Fi, VPN) e exibe o DNS configurado em tempo real.
- **Teste de Latência Paralelo:** Mede o tempo de resposta (ping) de todos os provedores simultaneamente e destaca o servidor mais rápido.
- **Flush Automático:** Executa `ipconfig /flushdns` a cada alteração ou restauração para DHCP.
- **Elevação UAC:** Solicita automaticamente privilégios de administrador necessários para alterações via `netsh`.

## Provedores DNS Suportados

- Cloudflare (`1.1.1.1` / `1.0.0.1`)
- Google (`8.8.8.8` / `8.8.4.4`)
- Quad9 (`9.9.9.9` / `149.112.112.112`)
- OpenDNS (`208.67.222.222` / `208.67.220.220`)
- AdGuard (`94.140.14.14` / `94.140.15.15`)
- CleanBrowsing (`185.228.168.9` / `185.228.169.9`)
- Agner DNS (`45.163.79.58` / `45.163.79.59`)

## Como Executar

1. Certifique-se de ter o **Python 3.10+** instalado no Windows.
2. Execute o script (aceite o prompt de Administrador quando solicitado):

```bash
python dns_switcher.py

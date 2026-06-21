# NetMux 🔀

O **NetMux** é um balanceador de carga Multi-WAN dinâmico para Linux focado em SD-WAN. Ele monitora continuamente a latência de múltiplos links de internet e ajusta dinamicamente as rotas multipath (ECMP - *Equal-Cost Multi-Path*) baseando-se em métricas de qualidade de rede em tempo real.

---

## 📋 Sumário
1. [Características](#-características)
2. [Estrutura do Projeto](#-estrutura-do-projeto)
3. [Requisitos e Dependências](#-requisitos-e-dependências)
4. [Instalação](#-instalação)
5. [Como Usar](#-como-usar)
6. [Funcionamento Interno](#-funcionamento-interno)
   - [Monitoramento e Latência](#1-monitoramento-e-latência)
   - [Cálculo de Score e Peso](#2-cálculo-de-score-e-peso)
   - [Estabilização (Anti-Flapping)](#3-estabilização-anti-flapping)
7. [Scripts de Integração (NetworkManager)](#-scripts-de-integração-networkmanager)

---

## 🚀 Características
- **Balanceamento Dinâmico:** Distribui tráfego dinamicamente usando rotas multipath do Linux (`ip route replace default`).
- **Aferição por Ping Avançado:** Dispara pings vinculados especificamente a cada interface física para medir a real latência de cada provedor.
- **Prevenção de Flapping:** Algoritmo com tempo de recarga (*cooldown*) e limiar de sensibilidade para evitar mudanças frenéticas de rota devido a variações mínimas de latência.
- **Modos Flexíveis de Execução:** Suporta execução única, monitoramento interativo em console e modo daemon compatível com `systemd`.
- **Integração com NetworkManager:** Atualizações imediatas de rota por sinais (`SIGUSR1`) disparados em eventos de alteração de link.

---

## 📂 Estrutura do Projeto

O código está estruturado de forma modular e altamente legível:

```text
netmux/
├── contrib/                   # Arquivos de contribuições (Systemd service, etc.)
│   └── netmux.service         # Arquivo de unidade de serviço do systemd
├── netmux/
│   ├── core/                  # Subsistema básico de monitoramento
│   │   ├── health.py          # Consolidação de saúde das interfaces
│   │   ├── network.py         # Leitura do estado de rotas/interfaces via 'ip'
│   │   └── scoring.py         # Lógica de cálculo de pontuação
│   ├── sdwan/                 # Inteligência de decisão de tráfego (SD-WAN)
│   │   ├── controller.py      # Orquestrador de reconciliação e recarga
│   │   ├── policy.py          # Conversão de pontuação em pesos ECMP
│   │   ├── routing.py         # Aplicação das rotas multipath no kernel
│   │   └── stabilizer.py      # Proteção anti-flapping (estabilização)
│   ├── __main__.py            # Ponto de entrada de execução
│   ├── cli.py                 # Interface de linha de comando (CLI)
│   ├── main.py                # Loop principal legado/auxiliar
│   └── probe.py               # Módulo de disparo de ping em interfaces específicas
├── scripts/                   # Scripts auxiliares para implantação no Linux
│   ├── 90-dualwan             # Configuração inicial de rotas e tabelas policy routing
│   ├── 90-netmux              # Dispatcher para envio de sinais de recarga
│   └── install.sh             # Script de instalação automatizada (/opt/netmux)
└── pyproject.toml             # Metadados e configuração de empacotamento do projeto
```

### Links rápidos para os arquivos do código:
- [pyproject.toml](file:///home/modolo/playground/netmux/pyproject.toml)
- [netmux/cli.py](file:///home/modolo/playground/netmux/netmux/cli.py)
- [netmux/probe.py](file:///home/modolo/playground/netmux/netmux/probe.py)
- [netmux/core/health.py](file:///home/modolo/playground/netmux/netmux/core/health.py)
- [netmux/core/network.py](file:///home/modolo/playground/netmux/netmux/core/network.py)
- [netmux/core/scoring.py](file:///home/modolo/playground/netmux/netmux/core/scoring.py)
- [netmux/sdwan/controller.py](file:///home/modolo/playground/netmux/netmux/sdwan/controller.py)
- [netmux/sdwan/policy.py](file:///home/modolo/playground/netmux/netmux/sdwan/policy.py)
- [netmux/sdwan/routing.py](file:///home/modolo/playground/netmux/netmux/sdwan/routing.py)
- [netmux/sdwan/stabilizer.py](file:///home/modolo/playground/netmux/netmux/sdwan/stabilizer.py)
- [scripts/90-dualwan](file:///home/modolo/playground/netmux/scripts/90-dualwan)
- [scripts/90-netmux](file:///home/modolo/playground/netmux/scripts/90-netmux)
- [scripts/install.sh](file:///home/modolo/playground/netmux/scripts/install.sh)
- [contrib/netmux.service](file:///home/modolo/playground/netmux/contrib/netmux.service)

---

## 🛠️ Requisitos e Dependências
- **SO:** Linux (com suporte a comando `ip` e suporte a ECMP IPv4 no kernel).
- **Python:** Versão 3.10 ou superior.
- **Permissões:** O NetMux interage diretamente com as tabelas de rotas do kernel Linux, portanto, a execução do comando CLI (que altera rotas) requer privilégios de **superusuário (`sudo` ou `root`)**.

---

## 📥 Instalação

O NetMux pode ser instalado para **Produção** (em `/opt/netmux/` com ambiente isolado e serviço Systemd) ou para **Desenvolvimento**:

### A. Instalação de Produção (Recomendado)
Para instalar a versão definitiva de forma limpa em `/opt/netmux/`, utilize o script de instalação automatizada:
```bash
# Execute o script instalador como root
sudo ./scripts/install.sh
```
O script [scripts/install.sh](file:///home/modolo/playground/netmux/scripts/install.sh) executará os seguintes passos de forma automática:
1. Cria uma pasta temporária para compilar e instalar o projeto, garantindo que arquivos de código-fonte brutos, scripts e contribs **não sejam acumulados** na pasta `/opt/netmux/` final. Ao final da instalação, apenas o diretório do virtualenv (`venv/`) restará em `/opt/netmux/`.
2. Cria um virtualenv Python dedicado em `/opt/netmux/venv`.
3. Instala o NetMux de forma isolada dentro do virtualenv de produção.
4. Cria o link simbólico global `/usr/local/bin/netmux` para facilitar o uso manual no console.
5. Instala e configura o serviço Systemd (/etc/systemd/system/netmux.service) apontando para o executável do virtualenv em `/opt`.
6. Configura o script dispatcher do NetworkManager (`90-netmux`) com as permissões corretas.
7. Recarrega as tabelas de daemons do Systemd.

---

### B. Instalação de Desenvolvimento
Se você deseja modificar o código localmente:
```bash
# Acesse a pasta do projeto
cd netmux/

# Crie um ambiente virtual local
python3 -m venv .venv
source .venv/bin/activate

# Instale o pacote em modo editável (-e)
pip install -e .
```

---

## 💻 Como Usar

O NetMux possui um único executável `netmux` registrado nas ferramentas do projeto (veja em [pyproject.toml](file:///home/modolo/playground/netmux/pyproject.toml)).

```bash
# Uso geral
netmux [once|watch|daemon]
```

### Modos de Operação

1. **`once` (Padrão):**
   Mede a saúde de todas as interfaces e executa a reconciliação de rotas uma única vez.
   ```bash
   sudo netmux once
   ```

2. **`watch`:**
   Exibe dinamicamente em tela cheia a latência média e score associados a cada interface ativa. Atualizado a cada 2 segundos.
   ```bash
   netmux watch
   ```

3. **`daemon`:**
   Roda continuamente no sistema (ideal para serviços do `systemd`). Avalia e ajusta as rotas a cada 5 segundos.
   ```bash
   sudo netmux daemon
   ```
   *Nota: O daemon é sensível a sinais POSIX:*
   - `SIGUSR1`: Dispara uma reconciliação e recarga do estado imediatamente.
   - `SIGTERM` / `SIGINT`: Interrompe a execução limpando os recursos graciosamente.

---

## ⚙️ Funcionamento Interno

### 1. Monitoramento e Latência
Implementado no módulo [probe.py](file:///home/modolo/playground/netmux/netmux/probe.py), o sistema testa cada interface utilizando o utilitário nativo `ping` do Linux amarrado à interface específica (`ping -I <interface>`). O teste é realizado contra três servidores DNS públicos altamente estáveis: `1.1.1.1`, `8.8.8.8` e `9.9.9.9`.

### 2. Cálculo de Score e Peso
As medições coletadas em [health.py](file:///home/modolo/playground/netmux/netmux/core/health.py) são submetidas a uma lógica de faixas definida em [scoring.py](file:///home/modolo/playground/netmux/netmux/core/scoring.py):

| Latência Média (ms) | Score resultante | Peso no ECMP |
|---------------------|------------------|--------------|
| < 20 ms             | 100              | 4 (Muito Alto)|
| < 40 ms             | 90               | 4 (Alto)     |
| < 80 ms             | 70               | 2 (Médio)    |
| < 150 ms            | 50               | 2 (Baixo)    |
| >= 150 ms           | 20               | 1 (Muito Baixo)|
| Inacessível         | 0                | 1 (Emergência)|

Os pesos ECMP (`1`, `2`, `3` ou `4`) indicam a proporção de conexões que serão enviadas para cada interface física default. Quanto maior o peso, mais conexões serão encaminhadas àquele link.

### 3. Estabilização (Anti-Flapping)
No arquivo [stabilizer.py](file:///home/modolo/playground/netmux/netmux/sdwan/stabilizer.py), a classe `Stabilizer` protege o sistema contra mudanças constantes e desnecessárias de rotas (flapping). 
- **Limiar de Score (`threshold = 15`):** As rotas só serão alteradas se a pontuação de pelo menos uma interface oscilar em 15 pontos ou mais.
- **Período de Cooldown (`cooldown = 10` segundos):** Impede que novas rotas sejam injetadas antes que se passe um intervalo de 10 segundos da última atualização.

---

## 🔌 Integração com o Systemd e NetworkManager

Para rodar o NetMux como um serviço persistente em segundo plano no Linux e automatizar as reconfigurações, o projeto disponibiliza scripts de integração sob a pasta `scripts/`:

### 1. Serviço Systemd (`/etc/systemd/system/netmux.service`)
O arquivo [contrib/netmux.service](file:///home/modolo/playground/netmux/contrib/netmux.service) define como o daemon do NetMux é gerenciado pelo sistema operacional.
* **O que faz:**
  * Executa o NetMux no modo daemon (`netmux daemon`) com privilégios de `root`.
  * Garante que o balanceador seja iniciado apenas após o carregamento do `NetworkManager` e da pilha de rede (`network.target`).
  * Configura políticas de reinicialização automática (`Restart=always`) em intervalos de 5 segundos se ocorrer alguma falha.
* **Como Instalar:**
  ```bash
  # Copie o arquivo de serviço para a pasta do systemd
  sudo cp contrib/netmux.service /etc/systemd/system/

  # Recarregue os daemons do systemd e habilite o serviço
  sudo systemctl daemon-reload
  sudo systemctl enable netmux.service
  sudo systemctl start netmux.service
  ```

### 2. Script Dispatcher de Eventos (`/etc/NetworkManager/dispatcher.d/90-netmux`)
O script [scripts/90-netmux](file:///home/modolo/playground/netmux/scripts/90-netmux) detecta alterações no estado das interfaces.
* **O que faz:**
  * É executado automaticamente pelo NetworkManager em qualquer alteração de conectividade de rede (link subindo, caindo ou recebendo novo IP).
  * Envia o sinal `SIGUSR1` ao serviço do NetMux via `systemctl kill -s SIGUSR1 netmux`.
  * Isso faz com que o daemon reavalie e atualize as tabelas de rotas instantaneamente, sem precisar aguardar os 5 segundos normais de espera da iteração do daemon.
* **Como Instalar:**
  ```bash
  # Copie para a pasta do dispatcher do NetworkManager
  sudo cp scripts/90-netmux /etc/NetworkManager/dispatcher.d/

  # Conceda permissão de execução
  sudo chmod +x /etc/NetworkManager/dispatcher.d/90-netmux
  ```

### 3. ~~Configuração de Política de Rota (`90-dualwan`)~~ — Depreciado
O script `scripts/90-dualwan` foi um experimento inicial de *source routing* (tabelas separadas por interface) e **não é mais utilizado**. Está mantido no repositório apenas como referência histórica e não deve ser instalado.

# Manual de Execução  
## Sistema Pervasivo Distribuído – Monitoramento de Salas de Aula

---

## 1. Visão Geral

Este projeto implementa um **sistema distribuído pervasivo** para monitoramento da ocupação de salas de aula, composto por múltiplos nós distribuídos que se comunicam via rede.

O sistema é formado por:
- **Servidor de Contexto** (nó central de processamento);
- **Sensores Distribuídos** (um para cada sala monitorada);
- **Atuadores Distribuídos** (executam ações simuladas automaticamente).

A comunicação entre os nós é feita através de **sockets TCP**, permitindo monitoramento contínuo e tomada de decisão automática com base em contexto.

---

## 2. Requisitos para Execução

- Sistema Operacional: Windows, Linux ou macOS  
- Python **3.8 ou superior**  
- Nenhuma biblioteca externa é necessária (apenas bibliotecas padrão do Python)

---

## 3. Organização dos Arquivos
projeto/
│
├── servidor_contexto.py # Servidor de contexto central
├── sensor.py # Nó sensor distribuído
├── atuador.py # Nó atuador distribuído


## 4. Ordem de Inicialização dos Nós

> **Importante:** os componentes devem ser iniciados na seguinte ordem:

1. **Servidor de Contexto**  
2. **Atuador(es) Distribuídos**  
3. **Sensores Distribuídos**

Essa ordem garante que o servidor esteja disponível para conexões e que os atuadores já estejam registrados quando forem geradas decisões.

---

## 5. Inicialização do Servidor de Contexto

Abra um terminal na pasta do projeto e execute:

bash
python servidor_contexto.py

Saída esperada:
[Servidor] Iniciando servidor em 0.0.0.0:10000

# 6. Inicialização do Atuador Distribuído

Em um novo terminal, execute:
python atuador.py --id ATU1 --host 127.0.0.1 --porta 10000

### Parâmetros

- `--id` – Identificador único do atuador  
- `--host` – Endereço IP do servidor de contexto  
- `--porta` – Porta utilizada pelo servidor  

### Saída esperada
[Atuador ATU1] Registrado no servidor ('127.0.0.1', 10000)

É possível iniciar múltiplos atuadores utilizando identificadores diferentes.

---

## 7. Inicialização dos Sensores Distribuídos

Cada sensor deve ser executado em um terminal separado, representando uma sala distinta.

### Exemplo – Sensor da Sala A
python sensor.py --sala SalaA --capacidade 30 --intervalo 3

### Exemplo – Sensor da Sala B
python sensor.py --sala SalaB --capacidade 40 --intervalo 5


### Principais Parâmetros

- `--sala` – Identificador da sala monitorada  
- `--capacidade` – Capacidade máxima da sala  
- `--intervalo` – Intervalo entre envios de leitura (em segundos)  

Outros parâmetros permitem ajustar a simulação, como média de pessoas, temperatura e luminosidade.

### Saída esperada
[Sensor SalaA] Conectado ao servidor ('127.0.0.1', 10000)
[Sensor SalaA] Enviado: pessoas=8 temp=24.5 lum=320
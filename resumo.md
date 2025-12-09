# 📘 Resumo do Sistema Pervasivo — Monitoramento de Salas

Este projeto simula um ambiente inteligente (*smart environment*) utilizando conceitos tradicionais de sistemas distribuídos: sensores, servidor de contexto e atuadores.  
O objetivo é monitorar salas de aula em tempo real e reagir automaticamente a situações detectadas.

---

## 🏫 Visão Geral

O sistema possui três componentes principais:

1. **Sensores Distribuídos**  
2. **Servidor de Contexto**  
3. **Atuador Distribuído**

Eles se comunicam pela rede (via sockets TCP) para formar um sistema pervasivo capaz de coletar dados, interpretar situações e executar ações automaticamente.

---

## 🔍 1. Sensores

Cada sensor representa uma sala.  
Ele simula continuamente:

- Temperatura  
- Luminosidade  
- Presença de pessoas  
- Quantidade aproximada de pessoas  

E envia esses dados ao servidor de contexto em intervalos regulares.

Esses sensores funcionam como vigias automáticos — sempre observando o ambiente.

---

## 🧠 2. Servidor de Contexto

É o "cérebro" do sistema.

Ele recebe dados de todos os sensores e identifica situações como:

- **Sala vazia**
- **Sala cheia**
- **Temperatura elevada**
- **Luminosidade inadequada**

Após interpretar o contexto, o servidor decide **ações automáticas** e envia comandos ao atuador.

---

## ⚙️ 3. Atuador

O atuador é responsável por executar ações enviadas pelo servidor.  
Ele pode:

- Simular ligar o ar-condicionado  
- Simular apagar luzes  
- Registrar alertas  
- Gravar logs das ações  

Ele representa a resposta física do ambiente inteligente.

---

## 🔗 Funcionamento Geral (Resumo)

**Sensores →** enviam dados  
**Servidor de Contexto →** processa e detecta padrões  
**Atuador →** executa ações automáticas

Esse fluxo acontece continuamente, sem interação humana — seguindo a essência da computação pervasiva.

---

## 📝 Logs

O sistema mantém registros de:

- Leituras enviadas pelos sensores  
- Decisões do servidor  
- Ações realizadas pelo atuador  

Isso permite acompanhar o comportamento de todo o ambiente.

---

## 🎯 Em uma frase:

**Um sistema distribuído inteligente que monitora salas e toma decisões automaticamente com base no contexto recebido.**

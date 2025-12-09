#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Servidor de Contexto (TCP)

Este componente central do sistema distribuído é responsável por:
- Receber leituras enviadas pelos sensores distribuídos;
- Processar e detectar situações de contexto (sala vazia, lotação, etc.);
- Enviar comandos para atuadores distribuídos;
- Registrar logs de leituras, decisões e comandos.

Logs gerados no diretório logs/:
- leituras_sensores.log
- decisoes_servidor.log
- comandos_atuadores.log
"""

import socket #comunicação via sockets TCP/IP
import threading #execução concorrente (threads)
import json #manipulação de mensagens JSON
import os #manipulação do sistema de arquivos
from datetime import datetime #geração de timestamps


# CONFIGURAÇÃO DE REDE

# Endereço onde o servidor ficará disponível (0.0.0.0 = todas as interfaces)
HOST_SERVIDOR = '0.0.0.0'

# Porta usada pelo servidor de contexto
PORTA_SERVIDOR = 10000


# CONFIGURAÇÃO DE LOGS

# Diretório onde os arquivos de log serão armazenados
DIRETORIO_LOGS = 'logs'

# Cria o diretório de logs caso ele não exista
os.makedirs(DIRETORIO_LOGS, exist_ok=True)

# Caminho para os arquivos de log
ARQ_LEITURAS = os.path.join(DIRETORIO_LOGS, 'leituras_sensores.log')
ARQ_DECISOES = os.path.join(DIRETORIO_LOGS, 'decisoes_servidor.log')
ARQ_COMANDOS = os.path.join(DIRETORIO_LOGS, 'comandos_atuadores.log')
ARQ_ACOES_ATUADOR = os.path.join(DIRETORIO_LOGS, 'acoes_atuadores.log')


# PARÂMETROS DE DETECÇÃO DE CONTEXTO

# Temperatura máxima considerada aceitável
LIMITE_TEMPERATURA = 28.0

# Luminosidade mínima considerada adequada
LIMITE_LUMINOSIDADE = 100

# Percentual da capacidade máxima para considerar a sala lotada
TAXA_LOTACAO = 0.8


# CONTROLE DE ATUADORES CONECTADOS

# Lock para evitar problemas de concorrência no acesso à lista de atuadores
bloqueio_atuadores = threading.Lock()

# Dicionário que armazena os atuadores conectados
# formato: { id_atuador: socket }
lista_atuadores = {}


def tempo_iso():
    
    # Retorna o timestamp atual em formato ISO 8601 (UTC).
    
    return datetime.utcnow().isoformat() + "Z"


def gravar_log(caminho, texto):
    
    #Grava uma linha de texto em um arquivo de log.
    
    with open(caminho, 'a', encoding='utf-8') as arquivo:
        arquivo.write(texto + "\n")


def tratar_cliente(conexao, endereco):
    
    #Função executada em uma thread para tratar cada cliente conectado
    #(sensor ou atuador).

    # Garante fechamento automático do socket
    with conexao:
        # Cria um arquivo de leitura baseado no socket (linha a linha)
        arquivo = conexao.makefile('r', encoding='utf-8', newline='\n')

        # Lê continuamente mensagens vindas do cliente
        for linha in arquivo:
            linha = linha.strip()
            if not linha:
                continue

            # Tenta converter a mensagem recebida de JSON
            try:
                mensagem = json.loads(linha)
            except Exception:
                print(f"[Servidor] JSON inválido enviado por {endereco}")
                continue

            # Identifica o tipo da mensagem
            tipo_msg = mensagem.get('tipo')


            # REGISTRO DE ATUADOR
            if tipo_msg == 'registrar_atuador':
                # Obtém o ID do atuador ou usa o endereço como fallback
                id_atuador = mensagem.get('atuador_id', str(endereco))

                # Armazena o socket do atuador de forma segura
                with bloqueio_atuadores:
                    lista_atuadores[id_atuador] = conexao

                # Registra evento de cadastro do atuador
                gravar_log(
                    ARQ_COMANDOS,
                    json.dumps({
                        'quando': tempo_iso(),
                        'evento': 'ATUADOR_REGISTRADO',
                        'atuador': id_atuador
                    }, ensure_ascii=False)
                )

                print(f"[Servidor] Atuador registrado: {id_atuador}")


            # SENSOR ENVIOU LEITURA
            elif tipo_msg == 'sensor':

                # Extração dos dados enviados pelo sensor
                sala = mensagem.get('sala_id', 'DESCONHECIDA')
                capacidade_max = int(mensagem.get('capacidade_maxima', 30))
                temperatura = float(mensagem.get('temperatura', 0))
                luminosidade = float(mensagem.get('luminosidade', 0))
                ha_presenca = bool(mensagem.get('presenca', False))
                num_pessoas = int(mensagem.get('num_pessoas', 0))

                # Estrutura da leitura para armazenamento em log
                leitura = {
                    'timestamp': tempo_iso(),
                    'sala': sala,
                    'temperatura': temperatura,
                    'luminosidade': luminosidade,
                    'presenca': ha_presenca,
                    'num_pessoas': num_pessoas
                }

                # Grava leitura do sensor no log
                gravar_log(ARQ_LEITURAS, json.dumps(leitura, ensure_ascii=False))

                print(
                    f"[Servidor] Leitura {sala}: "
                    f"pessoas={num_pessoas} "
                    f"temp={temperatura} "
                    f"lum={luminosidade}"
                )

                # DETECÇÃO DE CONTEXTO

                # Lista de decisões tomadas a partir do contexto
                decisoes = []

                if num_pessoas == 0:
                    decisoes.append(("sala_vazia", f"Apagar luzes na {sala}"))

                if num_pessoas >= capacidade_max * TAXA_LOTACAO:
                    decisoes.append(("sala_lotada", f"Sala {sala} está lotada"))

                if temperatura > LIMITE_TEMPERATURA:
                    decisoes.append(("temperatura_elevada", f"Ligar ar-condicionado na {sala}"))

                if ha_presenca and luminosidade < LIMITE_LUMINOSIDADE:
                    decisoes.append(("luminosidade_baixa", f"Ligar iluminação na {sala}"))


                # ENVIO DE COMANDOS AOS ATUADORES
                for codigo, mensagem_texto in decisoes:

                    # Registra a decisão tomada pelo servidor
                    registro = {
                        'timestamp': tempo_iso(),
                        'sala': sala,
                        'codigo': codigo,
                        'mensagem': mensagem_texto
                    }
                    gravar_log(ARQ_DECISOES, json.dumps(registro, ensure_ascii=False))

                    # Estrutura de comando enviada ao atuador
                    comando = {
                        'tipo': 'comando',
                        'sala': sala,
                        'acao': codigo,
                        'mensagem': mensagem_texto,
                        'timestamp': tempo_iso()
                    }

                    # Envia comando para todos os atuadores conectados
                    with bloqueio_atuadores:
                        removidos = []
                        for id_a, sock_atuador in lista_atuadores.items():
                            try:
                                sock_atuador.sendall(
                                    (json.dumps(comando, ensure_ascii=False) + "\n").encode('utf-8')
                                )
                            except Exception:
                                # Marca atuadores desconectados para remoção
                                removidos.append(id_a)

                        # Remove atuadores que falharam
                        for r in removidos:
                            lista_atuadores.pop(r, None)

            else:
                # Caso o tipo da mensagem não seja reconhecido
                print(f"[Servidor] Tipo desconhecido vindo de {endereco}: {tipo_msg}")


def iniciar_servidor():
    
    # Inicializa o servidor TCP e aceita conexões continuamente.
    print(f"[Servidor] Iniciando servidor em {HOST_SERVIDOR}:{PORTA_SERVIDOR}")

    # Criação do socket TCP
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    # Associa IP e porta ao socket
    sock.bind((HOST_SERVIDOR, PORTA_SERVIDOR))

    # Define o número máximo de conexões pendentes
    sock.listen(50)

    # Loop principal de aceitação de conexões
    while True:
        conexao, endereco = sock.accept()
        print(f"[Servidor] Conexão recebida de {endereco}")

        # Cria uma thread para tratar cada cliente
        thread = threading.Thread(
            target=tratar_cliente,
            args=(conexao, endereco),
            daemon=True
        )
        thread.start()


# Ponto de entrada do programa
if __name__ == '__main__':
    iniciar_servidor()

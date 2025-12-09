#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Atuador simulado.

Este componente representa um atuador distribuído que:
- Conecta-se ao servidor de contexto;
- Registra-se informando seu identificador;
- Aguarda comandos enviados pelo servidor;
- Executa ações simuladas (ex: ligar ar-condicionado, apagar luzes);
- Registra todas as ações em arquivo de log.

Exemplo de execução:
 python3 atuador.py --id ATU1 --host 127.0.0.1 --porta 10000
"""

import socket #comunicação via sockets TCP/IP
import json #manipulação de mensagens JSON
import argparse #leitura de argumentos da linha de comando
import os #manipulação do sistema de arquivos

from datetime import datetime #geração de timestamps


# CONFIGURAÇÃO DE LOGS

# Diretório onde os logs das ações do atuador serão armazenados
DIRETORIO_LOGS = 'logs'

# Cria o diretório de logs, caso não exista
os.makedirs(DIRETORIO_LOGS, exist_ok=True)

# Arquivo onde as ações do atuador serão registradas
ARQ_ACOES = os.path.join(DIRETORIO_LOGS, 'acoes_atuadores.log')


def tempo_iso():
    
    # Retorna o timestamp atual no formato ISO 8601 (UTC).
    
    return datetime.utcnow().isoformat() + "Z"


def executar_atuador(args):
    
    # Função principal do atuador.
    # Realiza a conexão com o servidor, registra o atuador e
    # aguarda o recebimento de comandos.


    # Endereço do servidor de contexto
    endereco_servidor = (args.host, args.porta)

    # Estabelece conexão TCP com o servidor
    with socket.create_connection(endereco_servidor) as conexao:

        # Mensagem inicial para registrar o atuador no servidor
        registro = {
            'tipo': 'registrar_atuador',
            'atuador_id': args.id
        }

        # Envia o registro ao servidor
        conexao.sendall(
            (json.dumps(registro, ensure_ascii=False) + "\n").encode('utf-8')
        )

        print(f"[Atuador {args.id}] Registrado no servidor {endereco_servidor}")

        # Cria um arquivo de leitura vinculado ao socket
        arquivo = conexao.makefile('r', encoding='utf-8', newline='\n')

        # Loop contínuo aguardando comandos do servidor
        for linha in arquivo:
            linha = linha.strip()
            if not linha:
                continue

            # Tenta converter a mensagem recebida para JSON
            try:
                msg = json.loads(linha)
            except:
                # Ignora mensagens inválidas
                continue

            # Verifica se a mensagem é um comando válido
            if msg.get('tipo') == 'comando':

                # Extrai dados do comando
                acao = msg.get('acao')
                sala = msg.get('sala')
                texto = msg.get('mensagem')

                # Registro da ação executada pelo atuador
                registro_acao = {
                    'timestamp': tempo_iso(),
                    'atuador_id': args.id,
                    'acao': acao,
                    'sala': sala,
                    'mensagem': texto
                }

                # Grava a ação executada no arquivo de log
                with open(ARQ_ACOES, 'a', encoding='utf-8') as arq:
                    arq.write(json.dumps(registro_acao, ensure_ascii=False) + "\n")

                # Exibe a ação executada no terminal
                print(f"[Atuador {args.id}] Executando: {acao} → {texto}")


# Ponto de entrada do programa
if __name__ == '__main__':
    # Criação do parser de argumentos
    parser = argparse.ArgumentParser()

    # Identificador único do atuador
    parser.add_argument('--id', required=True, help='ID do atuador')

    # Endereço IP do servidor de contexto
    parser.add_argument('--host', default='127.0.0.1', help='IP do servidor')

    # Porta do servidor de contexto
    parser.add_argument('--porta', type=int, default=10000, help='Porta do servidor')

    # Processa os argumentos informados
    args = parser.parse_args()

    try:
        # Inicia o loop principal do atuador
        executar_atuador(args)
    except KeyboardInterrupt:
        # Finaliza execução de forma limpa com Ctrl+C
        print(f"[Atuador {args.id}] Encerrado pelo usuário.")

"""
Sensor simulado (cliente).

Este módulo representa um sensor distribuído que envia leituras periódicas
(temperatura, luminosidade, presença e número de pessoas) para o servidor
de contexto via TCP.

Exemplo de execução:
 python3 sensor.py --sala SalaA --capacidade 30 --host 127.0.0.1 --porta 10000 --intervalo 3 --media_pessoas 5
"""

import socket #comunicação via sockets (TCP/IP)
import json #codificação e decodificação de mensagens em JSON
import time #controle de tempo (sleep entre envios)
import argparse #leitura de argumentos da linha de comando
import random #geração de valores aleatórios (simulação)


def loop_envio(args):
    
    # Função principal do sensor.
    # Estabelece conexão com o servidor e envia leituras continuamente.

    # Endereço do servidor de contexto (IP e porta)
    endereco_servidor = (args.host, args.porta)

    # Cria conexão TCP com o servidor
    with socket.create_connection(endereco_servidor) as conexao:
        print(f"[Sensor {args.sala}] Conectado ao servidor {endereco_servidor}")

        # Loop infinito para envio periódico das leituras
        while True:
            # Gera quantidade de pessoas com distribuição normal
            # Garante que o valor nunca seja negativo
            quantidade_pessoas = max(
                0,
                int(random.gauss(args.media_pessoas, args.desvio_pessoas))
            )

            # Define se há presença humana
            # Pequena chance (2%) de falha / ausência falsa
            ha_presenca = quantidade_pessoas > 0 and random.random() > 0.02

            # Gera temperatura simulada (valor médio com pequena variação)
            temperatura = round(
                random.gauss(args.media_temperatura, 1.5),
                1
            )

            # Gera valor de luminosidade simulada
            luminosidade = max(
                0,
                int(random.gauss(args.media_luminosidade, 30))
            )

            # Monta a mensagem de leitura do sensor
            mensagem = {
                'tipo': 'sensor',                     # Identifica o tipo da mensagem
                'sala_id': args.sala,                  # Sala monitorada
                'capacidade_maxima': args.capacidade,  # Capacidade da sala
                'temperatura': temperatura,            # Temperatura atual
                'luminosidade': luminosidade,          # Luminosidade atual
                'presenca': ha_presenca,               # Indicador de presença
                'num_pessoas': quantidade_pessoas      # Número de pessoas detectadas
            }

            # Converte o dicionário para JSON e adiciona quebra de linha
            # A quebra de linha facilita leitura no servidor
            dado_enviar = json.dumps(
                mensagem,
                ensure_ascii=False
            ) + '\n'

            try:
                # Envia os dados pelo socket TCP
                conexao.sendall(dado_enviar.encode('utf-8'))

                # Exibe no terminal os dados enviados
                print(
                    f"[Sensor {args.sala}] Enviado: "
                    f"pessoas={quantidade_pessoas} "
                    f"temp={temperatura} "
                    f"lum={luminosidade}"
                )
            except Exception as erro:
                # Em caso de falha na comunicação, encerra o loop
                print(f"[Sensor {args.sala}] Erro ao enviar: {erro}")
                break

            # Aguarda o intervalo definido antes da próxima leitura
            time.sleep(args.intervalo)


# Ponto de entrada do programa
if __name__ == '__main__':
    # Criação do parser de argumentos da linha de comando
    parser = argparse.ArgumentParser()

    # Identificador da sala (obrigatório)
    parser.add_argument(
        '--sala',
        required=True,
        help='Identificador da sala (ex: SalaA)'
    )

    # Capacidade máxima da sala
    parser.add_argument(
        '--capacidade',
        type=int,
        default=30,
        help='Capacidade máxima da sala'
    )

    # Endereço IP do servidor de contexto
    parser.add_argument(
        '--host',
        default='127.0.0.1',
        help='IP do servidor de contexto'
    )

    # Porta do servidor de contexto
    parser.add_argument(
        '--porta',
        type=int,
        default=10000,
        help='Porta do servidor de contexto'
    )

    # Intervalo entre envios de leitura
    parser.add_argument(
        '--intervalo',
        type=float,
        default=5.0,
        help='Intervalo entre leituras (segundos)'
    )

    # Média de pessoas simuladas
    parser.add_argument(
        '--media_pessoas',
        type=float,
        default=5.0,
        help='Média simulada de pessoas'
    )

    # Desvio padrão do número de pessoas
    parser.add_argument(
        '--desvio_pessoas',
        type=float,
        default=3.0,
        help='Desvio padrão de pessoas'
    )

    # Temperatura média simulada
    parser.add_argument(
        '--media_temperatura',
        type=float,
        default=24.0,
        help='Temperatura média simulada'
    )

    # Luminosidade média simulada
    parser.add_argument(
        '--media_luminosidade',
        type=float,
        default=300.0,
        help='Luminosidade média simulada'
    )

    # Processa os argumentos informados
    args = parser.parse_args()

    try:
        # Inicia o loop principal do sensor
        loop_envio(args)
        
    except KeyboardInterrupt:

        # Permite encerrar o sensor com Ctrl+C de forma limpa
        print(f"[Sensor {args.sala}] Interrompido pelo usuário.")

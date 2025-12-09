## 3. Diagrama da Arquitetura

O sistema foi projetado seguindo uma arquitetura distribuída, composta por sensores,
um servidor de contexto central e atuadores distribuídos. A comunicação ocorre por rede,
permitindo a troca contínua de informações e comandos.

### 3.1 Diagrama da Arquitetura (Representação Textual)

+------------------+     (Dados)
| Sensor Sala A    | <----------------------+
| (Python/Bash)    |                        |
+------------------+                        |
       \                                    |  (Múltiplas conexões
        \ (Leitura contínua)                |   simultâneas)
+------------------+                        |
| Sensor Sala B    | <----------------------+
| (Python/Bash)    |                        |
+------------------+                        |
       \                                    |
        \                                   |
        +------------------+                |
        | Servidor de      |                |
        | Contexto         | <--------------+
        | (Python)         |
        | Concorrência     |
        | (Threads)        |
        +------------------+
                |
                | (Comando – Ex.: LIGAR_AR,
                |  DESLIGAR_LUZ)
                |
        +------------------+
        | Atuador          |
        | (Python/Bash)    |
        +------------------+
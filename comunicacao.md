## Explicação do Mecanismo de Comunicação Distribuída

O sistema implementado adota um **modelo de comunicação distribuída baseado em sockets TCP**, seguindo uma arquitetura **cliente-servidor**. Nesse modelo, os sensores e atuadores atuam como clientes distribuídos, enquanto o servidor de contexto funciona como o nó central responsável pelo processamento e tomada de decisões.

### 4.1 Modelo de Comunicação

A comunicação ocorre por meio de **conexões TCP persistentes**, garantindo confiabilidade na entrega das mensagens e ordem correta dos dados transmitidos. Todos os nós se comunicam utilizando mensagens no formato **JSON**, o que facilita a interoperabilidade, legibilidade e extensibilidade do sistema.

- **Sensores**: atuam como clientes produtores de dados, enviando leituras periódicas ao servidor.
- **Servidor de Contexto**: recebe, processa e analisa as informações de múltiplos sensores simultaneamente.
- **Atuadores**: conectam-se ao servidor para receber comandos e executar ações baseadas no contexto identificado.

### 4.2 Comunicação dos Sensores com o Servidor

Cada sensor estabelece uma conexão TCP com o servidor de contexto e envia mensagens contendo dados simulados da sala monitorada, como:

- temperatura;
- luminosidade;
- presença de pessoas;
- número de pessoas;
- capacidade máxima da sala.

Essas mensagens são enviadas em intervalos regulares e processadas de forma assíncrona pelo servidor, permitindo que vários sensores operem simultaneamente sem bloqueio.

### 4.3 Comunicação do Servidor com os Atuadores

Os atuadores também se conectam ao servidor via TCP e realizam um registro inicial, informando seu identificador. Após o registro, o servidor mantém uma lista de atuadores ativos.

Sempre que uma situação pervasiva é detectada (por exemplo, sala vazia, sala lotada ou temperatura elevada), o servidor envia comandos automaticamente aos atuadores conectados. Esses comandos descrevem a ação a ser executada, como:

- desligar iluminação;
- ligar ar-condicionado;
- emitir alerta de lotação.

### 4.4 Concorrência e Sincronização

Para permitir o atendimento simultâneo de múltiplos sensores e atuadores, o servidor utiliza **threads**, criando uma thread dedicada para cada conexão recebida. Dessa forma, o sistema consegue processar diversos fluxos de dados em paralelo.

A sincronização de recursos compartilhados, como a lista de atuadores conectados, é realizada através de **mecanismos de exclusão mútua (locks)**, garantindo consistência e evitando condições de corrida.

### 4.5 Comunicação Baseada em Eventos e Contexto

O sistema segue um modelo **reativo e orientado a eventos**, no qual cada nova leitura recebida pode gerar uma análise de contexto e, eventualmente, disparar ações automáticas. Esse comportamento caracteriza um ambiente pervasivo, onde decisões são tomadas de forma transparente ao usuário, sem necessidade de intervenção manual.

### 4.6 Considerações Finais

O mecanismo de comunicação distribuída adotado permite escalabilidade, confiabilidade e baixo acoplamento entre os componentes. A separação clara entre sensores, servidor de contexto e atuadores facilita a expansão do sistema, possibilitando a inclusão de novos nós distribuídos sem alterações significativas na arquitetura existente.
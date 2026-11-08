## Etapa 1: Configuração do Ambiente de Desenvolvimento e Versionamento

**Data de encerramento:** 05/11/2026

**Situação:** Concluída, conforme as verificações realizadas pela equipe.

### Objetivo

Preparar o ambiente computacional necessário ao desenvolvimento do software DE-NI, estabelecendo as ferramentas de programação e o fluxo de trabalho colaborativo entre os integrantes do projeto.

### Ferramentas adotadas

- **Python 3.13:** linguagem de programação escolhida para a implementação.
- **Visual Studio Code:** ambiente de edição e execução do código.
- **GitHub Desktop:** ferramenta utilizada para gerenciamento de versões.
- **GitHub:** plataforma utilizada para armazenamento remoto e colaboração no desenvolvimento.

Optou-se pela utilização da instalação local do Python, sem a criação de ambientes virtuais. Para preservar a reprodutibilidade dos experimentos, as versões das dependências utilizadas serão documentadas nas próximas etapas.

### Atividades realizadas

Foram realizadas a instalação e configuração das ferramentas, a criação de um repositório privado, a configuração do acesso colaborativo e a criação dos arquivos iniciais de documentação.

Também foi estabelecido um fluxo de desenvolvimento baseado em branches, commits e Pull Requests.

### Validação

A equipe informou a conclusão dos dez itens previstos no checklist de configuração.

Foram verificados o funcionamento do Python, a configuração do editor, o acesso ao repositório e a sincronização das alterações entre os computadores.

### Resultado

A etapa foi considerada concluída pela equipe, com o ambiente preparado para o início da implementação incremental do software.

### Próxima etapa

Definição da estrutura do projeto Python, organização dos módulos e preparação para implementação da leitura e validação das instâncias.

### Evidências de desenvolvimento

Repositório: `de-ni-mclp`

Pull Requests e commits: [inserir os links ou identificadores correspondentes]

## Etapa 2.1: Estrutura Inicial do Software

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Estabelecer a organização inicial dos arquivos do software DE-NI, preparando a separação entre código-fonte, dados, testes e documentação.

### Desenvolvimento

O projeto foi organizado em diretórios específicos para os módulos Python, os arquivos de dados e os testes automatizados.

Foi criado um ponto de entrada para a aplicação, acompanhado de um teste automatizado desenvolvido com a biblioteca unittest.

A organização proposta busca facilitar a manutenção do código e a implementação incremental dos algoritmos previstos na metodologia.

### Testes realizados

- Execução do módulo principal: [resultado]
- Teste automatizado da estrutura: [resultado]

### Resultado

[Descrever após a execução dos testes.]

### Controle de versão

**Branch:** chore/estrutura-inicial

**Commit:** [preencher]

**Pull Request:** [preencher]

## Etapa 2.3: Construção da Matriz Binária de Cobertura

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Implementar o procedimento de cálculo das distâncias geográficas e a construção da matriz binária de cobertura para o problema MCLP aplicado ao DE-NI.

### Desenvolvimento

Foi desenvolvido o módulo `cobertura.py`, utilizando Python 3.12 e a biblioteca matemática padrão da linguagem.

O cálculo das distâncias geográficas foi implementado por meio da fórmula de Haversine, considerando as coordenadas de latitude e longitude dos pontos cadastrados e um raio terrestre aproximado de 6.371.000 metros.

A matriz de cobertura foi construída a partir da comparação da distância entre cada ponto de demanda e cada local candidato com um raio máximo de atendimento. O elemento da matriz recebe valor 1 quando a distância é menor ou igual ao raio e 0 caso contrário.

Nesta implementação inicial, os 88 pontos cadastrados foram utilizados simultaneamente como pontos de demanda e locais candidatos.

### Execução

Foi utilizado um raio hipotético de 500 metros, exclusivamente para demonstrar o funcionamento da rotina.

**Dimensões da matriz:** [preencher]

**Resultado observado:** [preencher]

### Limitações

A cobertura representa uma relação de proximidade geográfica e não uma simulação hidráulica do sistema de drenagem.

O raio de cobertura definitivo ainda deverá ser fundamentado e definido para os experimentos. A consistência geográfica dos registros também será analisada antes da avaliação final dos métodos.

### Controle de versão

**Branch:** feat/matriz-cobertura

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado

[Registrar após a execução e a revisão do código.]
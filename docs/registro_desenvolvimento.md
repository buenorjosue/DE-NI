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

## Etapa 2.2: Implementação do Módulo de Leitura dos Dados

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Desenvolver o módulo responsável pela leitura e organização dos registros da instância de Nova Iguaçu, preparando os dados para utilização nos algoritmos de otimização do DE-NI.

### Desenvolvimento

Foi desenvolvido o módulo `dados.py`, utilizando Python 3.12 e bibliotecas padrão da linguagem.

A implementação permite interpretar os registros do arquivo CSV e organizar suas informações em objetos da classe `Ponto`.

Os atributos representam a identificação, a localização geográfica, o impacto, a criticidade e o custo de instalação de cada local cadastrado.

O módulo também inclui verificações básicas de integridade dos registros, como identificação de campos ausentes, identificadores duplicados e valores numéricos inválidos.

### Instância utilizada

Foi utilizado o arquivo `dataset_mclp_DENI_OFC - dataset.csv`, contendo 88 pontos cadastrados na instância do projeto.

### Execução

**Comando utilizado:** `py -3.12 -m de_ni.dados`

**Resultado observado:** [preencher após execução]

### Limitações

Nesta etapa, foi implementada apenas a leitura e a organização dos dados. Ainda não foram desenvolvidos os procedimentos de cálculo das distâncias geográficas, construção da matriz binária de cobertura ou otimização das soluções.

Os testes automatizados serão realizados em uma etapa posterior.

### Controle de versão

**Branch:** feat/leitura-dataset

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado da atividade

[Registrar o resultado após a execução e a integração do código.]

## Etapa 2.4: Implementação da Função Objetivo do MCLP

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Implementar o procedimento de avaliação de soluções do Problema de Máxima Cobertura, considerando a importância dos pontos de demanda e evitando a contabilização repetida de demandas atendidas por múltiplas instalações.

### Desenvolvimento

Foi desenvolvido o módulo `avaliacao.py`, utilizando Python 3.12 e os módulos de leitura de dados e cobertura implementados nas etapas anteriores.

A função de avaliação recebe os pontos de demanda, os locais candidatos, a matriz binária de cobertura e o conjunto de candidatos selecionados.

O benefício de uma solução é calculado pela soma dos pesos das demandas cobertas, sendo o peso de cada demanda definido como o produto entre seus indicadores de impacto e criticidade.

A implementação utiliza uma variável lógica para identificar se determinada demanda está coberta por pelo menos uma instalação selecionada. Ao encontrar a primeira instalação que cobre a demanda, a busca é interrompida, e seu peso é adicionado uma única vez ao benefício total.

### Execução

Foi utilizado o dataset `dataset_deni.csv`, com 88 registros, e o raio ilustrativo de 500 metros adotado na atividade anterior.

Foram consideradas diferentes combinações de instalações para observar o comportamento da função objetivo, especialmente em situações de sobreposição de cobertura.

**Resultados observados:** [preencher após a execução]

### Limitações

Nesta etapa, foi implementada somente a avaliação de soluções previamente definidas.

Ainda não foram implementados os procedimentos responsáveis por construir, modificar ou otimizar soluções.

A quantidade de instalações selecionadas e os parâmetros definitivos serão tratados nas próximas etapas da modelagem e dos experimentos.

### Controle de versão

**Branch:** feat/avaliacao-mclp

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado

[Registrar após a execução e revisão do módulo.]
## Etapa 2.5: Implementação da Construção Gulosa Randomizada e Adaptativa

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Implementar a fase construtiva da metaheurística GRASP para o Problema de Máxima Cobertura, selecionando exatamente p locais candidatos de acordo com o ganho marginal de cobertura ponderada.

### Desenvolvimento

Foi desenvolvido o módulo `construcao.py` em Python 3.12, reutilizando os módulos de leitura dos dados, matriz de cobertura e avaliação das soluções.

O procedimento inicia com um conjunto vazio de instalações selecionadas e todas as demandas marcadas como não cobertas.

A cada iteração, o algoritmo calcula o ganho marginal dos candidatos ainda disponíveis, considerando exclusivamente as demandas que permanecem descobertas.

A partir dos ganhos mínimo e máximo, é calculado o limiar da Lista Restrita de Candidatos (LRC), utilizando a expressão:

T = g_min + alpha × (g_max - g_min)

Um candidato é selecionado aleatoriamente, com distribuição uniforme, entre os integrantes da LRC.

Após cada seleção, as demandas cobertas são atualizadas e os ganhos dos candidatos restantes são recalculados, caracterizando o comportamento adaptativo da construção.

O procedimento é encerrado quando exatamente p candidatos distintos são selecionados.

### Convenção do parâmetro alpha

Foi adotada a interpretação matemática correspondente à fórmula do pseudocódigo.

Com alpha igual a zero, todos os candidatos disponíveis participam da LRC. Com alpha igual a um, somente os candidatos com ganho máximo participam, incluindo possíveis empates.

Essa definição foi documentada para resolver a divergência entre a fórmula e a explicação textual apresentada no material prático de referência.

### Reprodutibilidade

A implementação utiliza um gerador de números pseudoaleatórios que pode receber uma semente previamente definida.

O gerador é recebido como parâmetro pela função construtiva, permitindo sua reutilização em sucessivas construções sem reinicialização indevida.

### Execução inicial

Instância utilizada: `dataset_deni.csv`

Número de pontos: 88

Parâmetros demonstrativos:
- p = 10
- alpha = 0,5
- raio de cobertura = 500 metros
- semente = 42

**Solução obtida:** [preencher após a execução]

**Benefício ponderado:** [preencher após a execução]

### Limitações

A etapa contempla somente a construção de uma solução inicial, sem aplicação de busca local ou repetição multistart.

Os parâmetros apresentados foram utilizados para demonstração do funcionamento e não constituem valores definitivos calibrados.

As rotinas de testes automatizados e a avaliação experimental sistemática serão realizadas posteriormente.

### Controle de versão

**Branch:** feat/construcao-grasp

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado da atividade

[Preencher após a execução e revisão do código.]

## Etapa 2.6: Implementação da Busca Local First Improvement

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Implementar o procedimento de busca local First Improvement, utilizando a vizinhança 1-Swap para melhorar soluções iniciais do Problema de Máxima Cobertura.

### Desenvolvimento

Foi desenvolvido o módulo `busca_local.py`, utilizando Python 3.12 e os módulos previamente implementados no projeto DE-NI.

O procedimento recebe uma solução inicial composta por um conjunto de locais candidatos e calcula seu benefício ponderado por meio da função de avaliação do MCLP.

A busca local examina soluções vizinhas obtidas pela remoção de uma instalação selecionada e inserção de outra instalação ainda não selecionada, preservando a cardinalidade da solução.

Cada solução vizinha é avaliada utilizando a função objetivo previamente implementada.

Quando uma troca produz benefício estritamente superior ao da solução atual, a substituição é aceita e o procedimento reinicia a busca a partir da nova solução.

A execução termina quando nenhuma substituição individual da vizinhança 1-Swap consegue melhorar o benefício.

### Ordem de exploração

Foi adotada a ordem crescente dos identificadores dos candidatos, tanto para os locais removidos quanto para os locais inseridos.

Essa decisão estabelece uma ordem determinística de avaliação dos movimentos e facilita a reprodução das execuções.

### Execução inicial

**Dataset:** dataset_deni.csv

**Quantidade de pontos:** 88

**Parâmetros demonstrativos:**
- p = 10
- alpha = 0,5
- raio de cobertura = 500 metros
- semente da construção = 42

**Benefício inicial observado:** [preencher]

**Benefício final observado:** [preencher]

**Quantidade de trocas aceitas:** [preencher]

**Solução final:** [preencher]

### Limitações

A implementação considera exclusivamente a vizinhança 1-Swap e aceita a primeira troca que melhora estritamente a função objetivo.

O procedimento encontra um ótimo local em relação à vizinhança utilizada, não havendo garantia de obtenção do ótimo global.

Os parâmetros utilizados nesta execução possuem caráter demonstrativo e ainda não foram submetidos a calibração.

Os testes automatizados e a avaliação experimental sistemática serão realizados posteriormente.

### Controle de versão

**Branch:** feat/first-improvement

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado da atividade

[Registrar após a execução e revisão do código.]

## Etapa 2.7: Implementação da Busca Local Best Improvement

**Data:** 13/11/2026

**Responsáveis:** [preencher]

### Objetivo

Implementar a busca local Best Improvement utilizando a vizinhança 1-Swap, com o objetivo de melhorar soluções do Problema de Máxima Cobertura por meio da seleção da melhor substituição disponível em cada rodada.

### Desenvolvimento

Foi adicionada ao módulo `busca_local.py` a função `best_improvement()`, desenvolvida em Python 3.12 e integrada à função de avaliação do MCLP implementada anteriormente.

O procedimento recebe uma solução inicial contendo p instalações e examina todas as substituições possíveis entre candidatos selecionados e não selecionados.

Para cada substituição, é construída uma solução vizinha e calculado seu benefício ponderado de cobertura.

Durante a rodada, são armazenados a melhor solução vizinha encontrada e seu respectivo benefício. A solução atual permanece inalterada durante a exploração da vizinhança.

Ao término da rodada, a melhor substituição é aceita somente se apresentar benefício estritamente superior ao da solução atual.

O procedimento é repetido até que nenhuma troca 1-Swap consiga melhorar a função objetivo.

### Ordem de exploração e desempate

Os candidatos selecionados e não selecionados são percorridos em ordem crescente de seus identificadores.

Quando duas substituições apresentam o mesmo melhor benefício, é mantida a primeira encontrada, conforme o critério de comparação estrita utilizado no pseudocódigo.

### Comparação inicial com First Improvement

Foi prevista uma execução demonstrativa utilizando a mesma solução inicial para os dois métodos, permitindo observar as diferenças em suas estratégias de exploração da vizinhança.

**Dataset:** dataset_deni.csv

**Pontos:** 88

**Parâmetros demonstrativos:**
- p = 10
- alpha = 0,5
- raio de cobertura = 500 metros
- semente da construção = 42

**Benefício inicial:** [preencher após execução]

**Benefício final First Improvement:** [preencher]

**Benefício final Best Improvement:** [preencher]

**Quantidade de melhorias aceitas:** [preencher]

### Limitações

A implementação utiliza exclusivamente a vizinhança 1-Swap e não garante a obtenção do ótimo global.

A avaliação integral de cada solução vizinha poderá representar um custo computacional relevante, que será analisado na fase experimental.

Os parâmetros utilizados nesta execução possuem caráter demonstrativo e ainda serão submetidos à calibração.

Os testes automatizados permanecem reservados para uma etapa posterior.

### Controle de versão

**Branch:** feat/best-improvement

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado da atividade

[Preencher após execução, revisão e integração do código.]
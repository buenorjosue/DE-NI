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

## Etapa 2.8: Implementação da Busca Local 2-Swap

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Implementar o procedimento de busca local 2-Swap, utilizando a substituição simultânea de duas instalações selecionadas por dois candidatos não selecionados, com o objetivo de aumentar o benefício ponderado de cobertura do MCLP.

### Desenvolvimento

Foi adicionada ao módulo `busca_local.py` a função `dois_swap()`, desenvolvida em Python 3.12 e integrada aos módulos de construção de soluções e avaliação do MCLP.

O procedimento recebe uma solução inicial e examina combinações de dois candidatos selecionados e dois candidatos não selecionados.

Para cada combinação, uma solução vizinha é construída com a remoção simultânea das duas instalações selecionadas e a inserção dos dois novos candidatos.

A solução vizinha é avaliada por meio da função objetivo previamente implementada.

Quando a primeira troca dupla com melhoria estrita é identificada, a substituição é aceita e a busca reinicia a exploração da vizinhança.

O procedimento termina quando nenhuma troca dupla consegue aumentar o benefício da solução atual.

### Ordem de exploração

Foram utilizadas combinações de pares distintos, geradas pela função `combinations` da biblioteca padrão do Python.

Os candidatos são percorridos em ordem crescente de identificadores, estabelecendo uma ordem determinística de exploração.

### Custo computacional

Para uma instância com p instalações selecionadas entre n candidatos, a quantidade de vizinhos 2-Swap é dada por:

C(p, 2) × C(n-p, 2)

Na configuração demonstrativa com 88 candidatos e p igual a 10, uma rodada completa possui 135.135 soluções vizinhas possíveis.

A implementação utiliza a avaliação completa de cada solução vizinha, podendo apresentar custo computacional superior ao das buscas locais 1-Swap.

### Execução inicial

**Dataset:** dataset_deni.csv

**Número de pontos:** 88

**Parâmetros demonstrativos:**
- p = 10
- alpha = 0,5
- raio de cobertura = 500 metros
- semente da construção = 42

**Benefício inicial:** [preencher]

**Benefício final:** [preencher]

**Trocas aceitas:** [preencher]

**Solução final:** [preencher]

### Limitações

O procedimento encontra um ótimo local em relação à vizinhança 2-Swap, sem garantia de obtenção do ótimo global.

A implementação utiliza a estratégia de primeira melhoria estrita prevista no pseudocódigo de referência.

Os parâmetros adotados possuem caráter demonstrativo e ainda serão submetidos à calibração.

Os testes automatizados e a avaliação experimental sistemática serão realizados em etapas posteriores.

### Controle de versão

**Branch:** feat/2-swap

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado da atividade

[Registrar após a execução, revisão e integração do código.]

## Etapa 2.9: Implementação do GRASP Completo

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Implementar a metaheurística GRASP completa para o Problema de Máxima Cobertura, integrando a construção gulosa randomizada e adaptativa às estratégias de busca local desenvolvidas anteriormente.

### Desenvolvimento

Foi desenvolvido o módulo `grasp.py` em Python 3.12.

A implementação utiliza os módulos de leitura dos dados, construção da matriz de cobertura, avaliação das soluções, construção gulosa randomizada e adaptativa e busca local.

O GRASP executa um número predeterminado de iterações. Em cada iteração, uma nova solução é construída a partir de um conjunto inicialmente vazio de instalações selecionadas.

Após a construção, é aplicada uma das estratégias de busca local disponíveis: First Improvement, Best Improvement ou 2-Swap.

A solução melhorada é avaliada pela função objetivo do MCLP. Quando seu benefício é estritamente superior ao melhor benefício registrado, a solução global é atualizada.

Após a execução de todas as iterações, o procedimento retorna a melhor solução encontrada e seu benefício ponderado de cobertura.

### Controle da aleatoriedade

O gerador pseudoaleatório é inicializado uma única vez no início de cada execução do GRASP.

O mesmo gerador é reutilizado nas construções posteriores, sem reinicialização a cada iteração.

Esse procedimento permite explorar diferentes construções e reproduzir as execuções mediante a utilização dos mesmos dados, parâmetros e semente.

### Estratégias de busca local

O GRASP permite selecionar uma estratégia de busca local por execução.

As opções implementadas são First Improvement, Best Improvement e 2-Swap.

A comparação sistemática dessas estratégias será realizada na fase experimental.

### Execução inicial

**Dataset:** dataset_deni.csv

**Número de pontos:** 88

**Parâmetros demonstrativos:**
- p = 10
- alpha = 0,5
- raio de cobertura = 500 metros
- max_iteracoes = 5
- tipo_busca = First Improvement
- semente = 42

**Melhor solução obtida:** [preencher após execução]

**Melhor benefício:** [preencher após execução]

### Limitações

A implementação contempla o procedimento GRASP completo com número fixo de iterações e seleção de uma estratégia de busca local.

Os parâmetros utilizados são demonstrativos e ainda não foram submetidos à calibração.

A análise do tempo computacional, a execução com diferentes sementes, os testes automatizados e a comparação sistemática das estratégias serão realizados posteriormente.

A matriz de cobertura utilizada representa proximidade espacial e não simulação hidráulica.

### Controle de versão

**Branch:** feat/grasp-completo

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado da atividade

[Registrar após execução, revisão e integração do código.]

## Etapa 2.10: Implementação do ILS Completo

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Implementar a metaheurística Iterated Local Search (ILS) para o Problema de Máxima Cobertura, integrando construção inicial, busca local, perturbação aleatória e critério de aceitação estrita.

### Desenvolvimento

Foi desenvolvido o módulo `ils.py` em Python 3.12, reutilizando os módulos existentes do projeto DE-NI.

O procedimento inicia com a construção de uma solução gulosa randomizada e adaptativa, seguida pela aplicação de uma estratégia de busca local.

A solução melhorada é armazenada como solução corrente e melhor solução conhecida.

Em cada iteração, o algoritmo realiza uma perturbação da solução corrente, removendo aleatoriamente q instalações selecionadas e inserindo q candidatos ainda não selecionados.

Os sorteios são realizados sem reposição, preservando a quantidade total de instalações e evitando repetições dentro dos conjuntos de remoção e inserção.

Após a perturbação, é aplicada novamente a estratégia de busca local escolhida.

O benefício da solução candidata é calculado pela função objetivo do MCLP.

A solução candidata somente é aceita como nova solução corrente quando apresenta benefício estritamente superior ao da solução corrente anterior.

A melhor solução encontrada durante a execução é armazenada separadamente, conforme o pseudocódigo de referência.

### Controle da aleatoriedade

O gerador pseudoaleatório é inicializado uma única vez no início de cada execução.

O mesmo gerador é utilizado na construção inicial e nas perturbações subsequentes.

Os candidatos utilizados nos sorteios são organizados previamente por identificador, contribuindo para a reprodutibilidade das execuções.

### Estratégias de busca local

O ILS permite utilizar First Improvement, Best Improvement ou 2-Swap, selecionando uma estratégia por execução.

A comparação sistemática entre essas estratégias será realizada na etapa experimental.

### Execução inicial

**Dataset:** dataset_deni.csv

**Número de pontos:** 88

**Parâmetros demonstrativos:**
- p = 10
- alpha = 0,5
- q = 2
- max_iteracoes = 5
- tipo_busca = First Improvement
- semente = 42
- raio de cobertura = 500 metros

**Benefício após construção inicial:** [preencher]

**Benefício após busca local inicial:** [preencher]

**Melhor benefício final do ILS:** [preencher]

**Melhor solução:** [preencher]

**Número de soluções candidatas aceitas:** [preencher]

### Limitações

A implementação adota o critério de aceitação estrita apresentado no pseudocódigo do TCC.

Os parâmetros utilizados possuem caráter demonstrativo e ainda serão submetidos à calibração.

O procedimento não garante a obtenção do ótimo global do MCLP.

A avaliação sistemática do tempo computacional, os experimentos com diferentes sementes e os testes automatizados serão realizados posteriormente.

A matriz de cobertura representa proximidade espacial, não uma simulação hidráulica.

### Controle de versão

**Branch:** feat/ils-completo

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado da atividade

[Registrar após execução, revisão e integração do código.]


## Etapa 3.1: Seleção das Instâncias de Benchmark

### Objetivo

Ampliar a avaliação computacional do software DE-NI mediante a utilização de instâncias de referência disponíveis na literatura de Pesquisa Operacional.

### Justificativa

Considerando que a instância de Nova Iguaçu foi elaborada especificamente para este trabalho e apresenta dimensão reduzida, propõe-se a utilização de benchmarks externos para avaliar o comportamento das metaheurísticas GRASP e ILS em diferentes configurações do Problema de Máxima Cobertura.

### Fontes selecionadas

- OR-Library, de J. E. Beasley.
- Instâncias de Galvão e ReVelle.
- Repositório associado ao artigo Cross-Entropy Method for the Maximal Covering Location Problem, de Wang e Zhou.

As instâncias originalmente destinadas a outros problemas de localização serão adaptadas para o MCLP, com registro explícito das transformações realizadas e dos parâmetros adotados.

### Metodologia prevista

A preparação experimental compreenderá a integração das instâncias externas, a validação dos algoritmos, a calibração dos parâmetros e a execução de experimentos computacionais com múltiplas sementes pseudoaleatórias.

Serão avaliados a qualidade das soluções, o tempo computacional, a cobertura ponderada e, quando aplicável, o custo de implantação.

Os resultados heurísticos serão apresentados como melhores soluções encontradas nas respectivas execuções. A afirmação de otimalidade global dependerá de uma referência exata comprovada para a mesma instância.

## Etapa 3.2: Integração das Instâncias de Benchmark

### Objetivo

Ampliar a capacidade do software DE-NI para resolver instâncias do Problema de Máxima Cobertura provenientes da literatura, preservando as metaheurísticas anteriormente implementadas.

### Desenvolvimento

A representação dos pesos de demanda foi generalizada, permitindo que os algoritmos utilizem diferentes fontes de dados sem modificar a função objetivo do MCLP.

Para a instância de Nova Iguaçu, foi preservada a definição do peso como o produto entre impacto e criticidade.

Foram desenvolvidos os módulos `benchmarks.py` e `redes.py`, responsáveis pela leitura das instâncias externas e pelo processamento das distâncias em redes.

O algoritmo de Floyd-Warshall foi implementado para calcular os menores caminhos entre todos os pares de vértices.

A matriz binária de cobertura é construída considerando que uma demanda está coberta quando a menor distância até uma instalação não ultrapassa o raio estabelecido.

### Adaptação da OR-Library

Foram selecionadas as instâncias pmed1, pmed2 e pmed6.

Como os arquivos originais foram desenvolvidos para o problema da p-mediana e não fornecem pesos de demanda explícitos, foram adotados pesos unitários para a adaptação ao MCLP.

A rede foi considerada não direcionada. Para registros repetidos de uma mesma aresta, foi mantido o último comprimento informado, conforme a documentação da OR-Library.

### Instâncias de Galvão e ReVelle

Foram selecionadas as instâncias GR100 e GR150, disponibilizadas no repositório associado ao trabalho de Wang e Zhou.

Foi implementado um leitor provisório para o formato dos arquivos, considerando os comprimentos das arestas e os valores de demanda presentes nos registros.

A associação sequencial dos pesos aos identificadores dos vértices e o tratamento das arestas repetidas deverão ser confirmados antes da utilização definitiva dos resultados experimentais.

### Preservação dos algoritmos

A generalização dos dados não modificou os procedimentos de construção, busca local, perturbação ou aceitação das metaheurísticas GRASP e ILS.

### Limitações

Os parâmetros utilizados nas primeiras execuções possuem caráter demonstrativo.

As instâncias externas não possuem custos financeiros de implantação diretamente comparáveis aos custos dos bueiros inteligentes.

As verificações de otimalidade, a validação definitiva das instâncias e a comparação experimental serão realizadas posteriormente.

### Controle de versão

**Branch:** feat/integracao-benchmarks

**Commit:** [preencher]

**Pull Request:** [preencher]

## Etapa 3.3: Validação das Soluções do MCLP

### Objetivo

Implementar um procedimento de validação das soluções produzidas pelas metaheurísticas GRASP e ILS, verificando a viabilidade da seleção de instalações e a consistência dos benefícios calculados.

### Desenvolvimento

Foi desenvolvido o módulo `validacao.py`, responsável por verificar a cardinalidade das soluções, a existência dos candidatos selecionados, a unicidade dos identificadores e a estrutura da matriz binária de cobertura.

O procedimento realiza o recálculo do benefício ponderado por meio da união das demandas cobertas pelas instalações selecionadas, evitando a contabilização duplicada de demandas.

O benefício recalculado é comparado com o valor retornado pelo algoritmo de otimização.

A implementação foi estruturada para atender tanto às instâncias da literatura quanto ao dataset de Nova Iguaçu.

### Delimitação metodológica

O trabalho concentra-se na implementação, calibração e avaliação experimental de procedimentos heurísticos e metaheurísticos aplicados ao Problema de Máxima Cobertura.

Não está prevista a implementação de um método exato de resolução do MCLP.

Os resultados serão analisados considerando a qualidade das soluções encontradas, a cobertura das demandas, o custo de implantação quando aplicável e o tempo computacional.

Não serão atribuídas garantias de otimalidade global às soluções heurísticas sem comprovação independente.

### Limitações

O procedimento verifica a viabilidade e a consistência das soluções em relação aos dados fornecidos, não constituindo uma prova de otimalidade.

### Controle de versão

**Branch:** feat/validacao-solucoes

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado

[Registrar após as verificações manuais.]

## Etapa 3.4: Implementação das Métricas de Desempenho

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Implementar os indicadores de desempenho necessários à calibração dos parâmetros e à avaliação experimental das metaheurísticas GRASP e ILS aplicadas ao Problema de Máxima Cobertura.

### Desenvolvimento

Foi desenvolvido o módulo `metricas.py`, responsável pela mensuração do tempo computacional e pelo cálculo dos indicadores associados às soluções produzidas pelos algoritmos.

Foi criada a classe `ResultadoExecucao`, destinada ao armazenamento estruturado das informações de cada execução.

Os indicadores implementados compreendem:

- Benefício ponderado de cobertura.
- Quantidade de demandas cobertas.
- Percentual de cobertura simples.
- Percentual de cobertura ponderada.
- Custo financeiro de implantação, quando disponível.
- Tempo computacional.

### Medição do tempo computacional

A mensuração do tempo foi implementada utilizando a função `perf_counter()` da biblioteca padrão do Python.

O intervalo medido compreende a execução do algoritmo de resolução, desconsiderando a leitura dos arquivos, a preparação das matrizes de cobertura, a validação posterior e a apresentação dos resultados.

As mensagens de acompanhamento dos algoritmos são desativadas durante as medições.

### Indicadores de cobertura

A cobertura simples corresponde à proporção de demandas atendidas em relação à quantidade total de demandas da instância.

A cobertura ponderada corresponde à proporção do benefício obtido em relação à soma dos pesos de todas as demandas.

Ambos os indicadores são calculados com base nas informações verificadas pelo módulo de validação.

### Custo de implantação

O custo de implantação é calculado pela soma dos custos financeiros dos candidatos selecionados.

Nas instâncias externas que não possuem informações financeiras de instalação, o indicador é considerado não aplicável.

O custo constitui um indicador complementar de análise, não modificando a função objetivo do MCLP adotada no trabalho.

### Execução demonstrativa

Foi desenvolvido o módulo `demonstrar_metricas.py` para permitir a conferência manual dos indicadores.

Foram selecionadas a instância de Nova Iguaçu e a instância pmed6 da OR-Library para as execuções demonstrativas.

São utilizados os métodos de construção gulosa randomizada e adaptativa, GRASP First Improvement e ILS First Improvement.

### Limitações

As execuções desta atividade possuem caráter demonstrativo.

A calibração dos parâmetros, a repetição das execuções com diferentes sementes e a análise estatística dos resultados serão realizadas nas etapas posteriores.

Os procedimentos de mensuração não modificam a lógica das metaheurísticas implementadas anteriormente.

### Controle de versão

**Branch:** feat/metricas-desempenho

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado da atividade

[Registrar após a execução e conferência dos indicadores.]

## Etapa 3.5: Automatização das Execuções Experimentais

**Data:** [preencher]

**Responsáveis:** [preencher]

### Objetivo

Desenvolver uma infraestrutura para automatizar as execuções computacionais dos algoritmos implementados no DE-NI, permitindo configurar parâmetros, selecionar instâncias, utilizar múltiplas sementes pseudoaleatórias e armazenar os resultados experimentais.

### Desenvolvimento

Foi desenvolvido o módulo `experimentos.py`, utilizando Python 3.12 e os módulos previamente implementados no software.

Foram criadas as classes `Cenario` e `Configuracao`, responsáveis pela representação dos parâmetros das instâncias e dos algoritmos, respectivamente.

O módulo permite executar a heurística construtiva e as seis variantes das metaheurísticas GRASP e ILS, considerando as estratégias de busca local First Improvement, Best Improvement e 2-Swap.

As combinações de parâmetros são geradas automaticamente, considerando somente os parâmetros aplicáveis a cada método.

As instâncias são preparadas antes das execuções, evitando a repetição desnecessária do cálculo das matrizes de cobertura.

### Armazenamento dos resultados

Os indicadores produzidos pelo módulo de métricas são exportados para arquivos CSV.

Cada registro contém a identificação da instância, o algoritmo utilizado, os parâmetros de execução, a semente pseudoaleatória, o benefício, os indicadores de cobertura, o custo de implantação quando aplicável, o tempo computacional e os identificadores das instalações e demandas cobertas.

Os resultados são gravados individualmente após a conclusão e validação de cada execução.

### Reprodutibilidade

Cada execução utiliza uma semente pseudoaleatória explicitamente definida.

As configurações são armazenadas juntamente com os indicadores de desempenho, permitindo identificar as condições nas quais cada resultado foi obtido.

### Execuções demonstrativas

Foi planejado um lote inicial de 30 execuções utilizando as instâncias de Nova Iguaçu e pmed6, três sementes e cinco métodos.

Foi prevista uma execução complementar reduzida para verificar a integração das sete estratégias, incluindo as variantes com busca local 2-Swap.

**Quantidade de registros obtidos:** [preencher]

### Limitações

As configurações utilizadas nesta atividade possuem caráter demonstrativo e não representam parâmetros calibrados.

A implementação não modifica a lógica das metaheurísticas existentes e não inclui um método exato de resolução do MCLP.

A análise estatística, a calibração dos parâmetros e os experimentos definitivos serão realizados nas etapas posteriores.

A versão atual não contempla a retomada automática de lotes interrompidos.

### Controle de versão

**Branch:** feat/automatizacao-experimentos

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultado da atividade

[Registrar após a execução e conferência dos arquivos CSV.]

## Etapa 4.1: Calibração de Alpha

**Data de início:** 16/11/2026

**Objetivo:** Investigar experimentalmente a influência do parâmetro alpha sobre a qualidade e a diversidade das soluções produzidas pela heurística construtiva.

### Configuração experimental

- Instâncias: pmed2, pmed6 e GR100.
- Método: heurística construtiva isolada.
- Valores de alpha: 0,0 a 1,0, com incremento de 0,1.
- Sementes: 1001 a 1030.
- Total de execuções planejadas: 990.
- Linguagem: Python 3.12.

### Desenvolvimento

Foram desenvolvidos os módulos `calibrar_alpha.py` e `analisar_alpha.py`, destinados à automatização das execuções e à análise descritiva dos resultados experimentais.

### Critérios de análise

Serão considerados o benefício médio, o benefício mínimo e máximo observado, o desvio padrão amostral, a cobertura ponderada, o tempo computacional e a diversidade das soluções construídas.

### Resultados

**Execuções concluídas:** [preencher]

**Alpha de maior qualidade:** [preencher]

**Alpha de compromisso:** [preencher]

**Análise dos resultados:** [preencher após conferência]

### Ambiente computacional

**Processador:** [preencher]

**Memória RAM:** [preencher]

**Sistema operacional:** [preencher]

**Versão do Python:** [preencher]

### Controle de versão

**Branch:** feat/calibracao-alpha

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultados da Atividade 4.1

**Execuções planejadas:** 990.

**Execuções concluídas:** 990.

**Alpha de maior qualidade inicial:** 1,0.

**Alpha de compromisso:** 0,9.

**Valores candidatos à calibração das metaheurísticas:** 0,5, 0,8 e 0,9.

A análise dos resultados identificou uma redução expressiva da diversidade das soluções quando foi utilizada uma construção puramente gulosa.

Dessa forma, foi estabelecido que alpha igual a 1,0 será utilizado como referência de construção gulosa, preservando-se o caráter randomizado e adaptativo da fase construtiva nas metaheurísticas.

Os arquivos originais dos experimentos e os resumos estatísticos foram preservados para utilização na monografia.

Não foram necessárias alterações na lógica dos algoritmos implementados anteriormente.

### Encerramento da Atividade 4.1

**Data:** 16/11/2026

**Situação:** Concluída.

Foi concluída a calibração experimental do parâmetro alpha da heurística construtiva implementada no software DE-NI.

Foram realizadas 990 execuções computacionais, contemplando três instâncias de benchmark, onze valores de alpha e 30 sementes pseudoaleatórias por configuração.

Os resultados foram analisados considerando a qualidade das soluções, a estabilidade dos benefícios, a diversidade das construções e o tempo computacional.

Identificou-se que o aumento da intensidade gulosa proporciona uma tendência de melhoria da qualidade inicial das soluções, acompanhada de uma redução da diversidade para valores elevados de alpha.

Com o objetivo de preservar o caráter guloso, randomizado e adaptativo da fase construtiva, foram selecionados os valores 0,5, 0,8 e 0,9 para investigação complementar nas metaheurísticas GRASP e ILS.

Os valores extremos de alpha foram mantidos como referências experimentais, não constituindo configurações definitivas das metaheurísticas.

Os resultados individuais, os resumos estatísticos e os gráficos foram preservados para utilização na monografia.

A atividade foi documentada e versionada no GitHub por meio de commit e Pull Request.

Não foram realizadas alterações na lógica dos algoritmos de otimização.

## Etapa 4.2: Calibração dos Parâmetros do GRASP

### Atividade 4.2.1: Estudo Piloto

**Situação:** Em andamento.

**Objetivo:** Dimensionar o esforço computacional necessário à calibração dos parâmetros do GRASP.

### Configuração experimental

- Instâncias: pmed2, pmed6 e GR100.
- Alpha: 0,5; 0,8 e 0,9.
- Sementes: 901 e 902.
- Iterações por execução: 1.
- Buscas locais: First Improvement, Best Improvement e 2-Swap.
- Total de execuções planejadas: 54.

### Desenvolvimento

Foram desenvolvidos os módulos `piloto_grasp.py` e `analisar_piloto_grasp.py`, responsáveis pela execução dos experimentos piloto, análise descritiva dos resultados e projeção dos tempos computacionais.

Os procedimentos preservam integralmente a lógica dos algoritmos de otimização implementados anteriormente.

### Resultados do piloto

**Execuções concluídas:** [preencher]

**Tempo médio GRASP First:** [preencher]

**Tempo médio GRASP Best:** [preencher]

**Tempo médio GRASP 2-Swap:** [preencher]

**Projeção computacional:** [preencher]

**Grade definitiva de iterações:** [definir após análise]

### Controle de versão

**Branch:** feat/calibracao-grasp

### Atividade 4.2.2: Primeiro lote da calibração do GRASP

**Situação:** Primeiro lote concluído. Calibração em andamento.

Foi concluída a primeira parte da calibração experimental das estratégias GRASP First Improvement e GRASP Best Improvement.

Foram realizadas 180 execuções, contemplando as instâncias pmed2, pmed6 e GR100, os valores de alpha iguais a 0,5, 0,8 e 0,9, dez sementes pseudoaleatórias e três iterações por execução.

A conferência dos arquivos experimentais identificou a presença de todas as combinações planejadas, sem registros duplicados.

Os benefícios e os conjuntos de demandas cobertas foram recalculados independentemente a partir dos arquivos das instâncias, apresentando correspondência com os 180 registros.

A cobertura ponderada média geral foi de aproximadamente 76,96% para GRASP First e 76,99% para GRASP Best.

Os tempos computacionais médios observados foram de aproximadamente 0,357 segundo para First Improvement e 0,517 segundo para Best Improvement.

Nas 90 comparações pareadas realizadas, observou-se igualdade de benefício em 70 casos, superioridade do Best Improvement em 12 casos e superioridade do First Improvement em oito casos.

Os resultados são considerados parciais e não foram utilizados para selecionar os parâmetros definitivos.

A próxima execução complementará a amostra com as sementes de 1111 a 1130, totalizando 30 sementes por configuração para o limite de três iterações.

**Arquivo original:** calibracao_1swap_3_parte1_20261117_012114_980670.csv

**Branch:** feat/calibracao-grasp

**Commit:** [preencher após o registro]

**Pull Request:** [preencher após a conclusão da atividade]

### Atividade 4.2.2: Complementação das sementes e avaliação das iterações

**Situação:** Em andamento.

Foi concluída a coleta de 540 execuções do GRASP utilizando três iterações, abrangendo as variantes First Improvement e Best Improvement.

Foram utilizadas três instâncias de calibração, três valores de alpha e 30 sementes pseudoaleatórias por configuração.

A cobertura ponderada média geral registrada foi de 76,9896% para GRASP First e 77,0221% para GRASP Best.

Os tempos médios foram de 0,3571 segundo para First Improvement e 0,5330 segundo para Best Improvement.

Os resultados ainda não foram utilizados para selecionar parâmetros definitivos.

**Próxima execução:** avaliação de cinco iterações com as mesmas instâncias, alphas, buscas locais e sementes.

**Objetivo:** investigar a melhoria marginal do benefício e o aumento do esforço computacional ao ampliar o limite de três para cinco iterações.

**Arquivo da segunda parte:** calibracao_1swap_3_parte2_20261117_013736_939473.csv

**Branch:** feat/calibracao-grasp

**Pull Request final:** pendente até a conclusão da atividade.

## Atividade 4.3: Calibração da Intensidade de Perturbação do ILS

### Atividade 4.3.1: Estudo Piloto

**Data de início:** 18/11/2026

**Situação:** Em andamento.

### Objetivo

Investigar o efeito da intensidade de perturbação, representada pelo parâmetro q, sobre a qualidade das soluções e o tempo computacional da metaheurística ILS.

### Metodologia

Foram selecionadas as instâncias pmed2, pmed6 e GR100, mantendo o conjunto de calibração utilizado nas atividades anteriores.

O estudo piloto foi organizado em três lotes experimentais:

- ILS First Improvement e Best Improvement, com q de 1 a 5, três iterações e sementes 951 e 952.
- Execuções de referência para identificar o benefício das soluções iniciais melhoradas.
- ILS 2-Swap, com q igual a 1, 3 e 5, uma iteração e semente 951.

Foi fixado alpha igual a 0,8 para isolar preliminarmente o efeito do parâmetro q.

O protocolo contempla 69 execuções do ILS e 15 execuções de referência, totalizando 84 execuções.

### Indicadores

Serão analisados o benefício ponderado, a cobertura ponderada média, o tempo computacional e a frequência de execuções que superaram sua solução inicial melhorada.

A frequência de melhorias será calculada por execução completa, não correspondendo à quantidade de perturbações aceitas individualmente.

### Limitações

O estudo piloto possui caráter exploratório. As quantidades reduzidas de sementes e os diferentes limites de iterações impedem conclusões definitivas sobre a superioridade das estratégias de busca local.

A definição dos parâmetros será realizada em atividades posteriores, com maior quantidade de execuções e controle das condições experimentais.

### Preservação dos algoritmos

A implementação não modifica as funções existentes de construção, avaliação, busca local, perturbação ou aceitação do ILS.

### Controle de versão

**Branch:** feat/calibracao-q-ils

**Commit:** [preencher]

**Pull Request:** [preencher]

### Resultados

**Lote First/Best:** [preencher]

**Lote de referência:** [preencher]

**Lote 2-Swap:** [preencher]

**Conclusões do piloto:** [registrar após análise dos CSVs]

## Atividade 4.4: Calibração do Número de Iterações do ILS

**Data de início:** 21/11/2026

**Situação:** Em andamento.

### Objetivo

Investigar o efeito do número máximo de iterações da metaheurística ILS sobre a qualidade das soluções encontradas e o esforço computacional necessário.

### Fundamentação

A Atividade 4.3 identificou valores candidatos para a intensidade de perturbação q das variantes First Improvement, Best Improvement e 2-Swap.

Na presente atividade, esses valores serão mantidos fixos durante as comparações, juntamente com alpha igual a 0,8, de forma a investigar especificamente a influência do número de iterações.

### Aproveitamento dos resultados anteriores

Os resultados com três iterações obtidos na Atividade 4.3 serão reutilizados como referência.

As comparações utilizarão instâncias, sementes, alpha, valores de q e estratégias de busca local coincidentes.

Esse procedimento evita a repetição desnecessária de execuções e permite analisar os ganhos marginais de benefício.

### Protocolo inicial

Serão utilizadas as instâncias pmed2, pmed6 e GR100.

Os candidatos de q são:

- ILS First Improvement: q igual a 3 e 5.
- ILS Best Improvement: q igual a 4 e 5.
- ILS 2-Swap: q igual a 3 e 5, além de q igual a 1 como referência de menor custo computacional.

O primeiro lote utilizará cinco iterações, alpha igual a 0,8 e sementes de 1301 a 1310 para First e Best, totalizando 120 execuções.

O estudo complementar de 2-Swap será realizado separadamente, devido ao custo computacional observado anteriormente.

### Indicadores

Serão analisados o benefício ponderado, a cobertura ponderada percentual, o tempo computacional em segundos, a frequência de melhorias e os ganhos marginais associados ao aumento de iterações.

A comparação principal utilizará configurações pareadas pela mesma instância, método, alpha, q e semente.

### Preservação dos algoritmos

A lógica original do ILS, incluindo a construção inicial, a perturbação, a busca local e o critério de aceitação estrita, será preservada.

Não serão utilizados métodos exatos nem testes automatizados nesta atividade.

### Controle de versão

**Branch:** feat/calibracao-iteracoes-ils

**Arquivo adicionado:** de_ni/calibracao_iteracoes_ils.py

**Commit inicial:** [preencher]

**Pull Request:** [preencher]

### Resultados

**Primeiro lote de cinco iterações:** [preencher após execução]

**Comparação entre três e cinco iterações:** [preencher após análise]

**Conclusões preliminares:** [preencher após análise]

## Atividade 4.5: Consolidação e Seleção dos Parâmetros das Metaheurísticas

**Data de início:** 22/11/2026

**Situação:** Em andamento.

### Encerramento da Atividade 4.4

A calibração do número de iterações do ILS foi concluída, contemplando os limites de três, cinco, dez e 25 iterações para as variantes First Improvement e Best Improvement, e três, cinco e dez iterações para a variante 2-Swap, com orçamento computacional específico.

Os resultados experimentais foram conferidos e documentados. A decisão de não ampliar automaticamente o limite para 50 iterações foi fundamentada nos ganhos marginais de cobertura e no aumento do esforço computacional.

O desenvolvimento foi registrado em commits enviados ao repositório remoto. O Pull Request correspondente foi encaminhado para revisão.

### Objetivo da Atividade 4.5

Consolidar os resultados das calibrações anteriores, verificar a influência do parâmetro alpha no ILS e estabelecer critérios explícitos para a seleção das configurações das metaheurísticas GRASP e ILS que serão utilizadas na avaliação posterior.

### Resultados disponíveis

A calibração do GRASP investigou as variantes First Improvement, Best Improvement e 2-Swap, considerando intensidades de aleatoriedade alpha iguais a 0,5, 0,8 e 0,9.

A calibração do ILS investigou a intensidade de perturbação q e o número de iterações, mantendo alpha igual a 0,8.

Os resultados disponíveis indicam diferenças entre as configurações de maior cobertura ponderada média e aquelas de menor custo computacional.

A seleção final deve considerar essas duas dimensões, sem afirmar otimalidade global.

### Análise de sensibilidade de alpha

Antes de consolidar os parâmetros do ILS, será realizado um estudo complementar de sensibilidade do alpha.

Serão utilizadas as instâncias pmed2, pmed6 e GR100, dez iterações e as sementes de 1301 a 1310.

Para o ILS First Improvement, serão avaliados q igual a 3 e 5. Para o ILS Best Improvement, serão avaliados q igual a 4 e 5.

Os valores de alpha investigados serão 0,5, 0,8 e 0,9. Os resultados de alpha igual a 0,8 já disponíveis na Atividade 4.4 serão reutilizados.

Serão executadas 240 novas configurações, organizadas em dois lotes de 120 execuções.

As comparações considerarão a cobertura ponderada média, os benefícios, a variabilidade, as diferenças pareadas por semente, o comportamento individual das instâncias e o tempo computacional.

O ILS 2-Swap será avaliado separadamente quanto à necessidade e à viabilidade de um estudo adicional de alpha.

### Critério de seleção

Será utilizada como referência a regra de compromisso entre cobertura e tempo aplicada anteriormente na calibração do GRASP, considerando tolerância de 0,5 ponto percentual em relação à melhor cobertura média por variante.

Será apresentada também uma análise de sensibilidade a tolerâncias menores, para demonstrar como o critério influencia a configuração selecionada.

Os parâmetros de maior qualidade média e os parâmetros de compromisso entre qualidade e tempo serão documentados separadamente.

A escolha definitiva será realizada apenas após a análise de sensibilidade e a consolidação das evidências.

### Preservação dos experimentos finais

As instâncias pmed2, pmed6 e GR100 permanecem destinadas à calibração.

As demais instâncias previstas no planejamento experimental serão preservadas para a avaliação posterior. Seus resultados não serão utilizados para modificar os parâmetros selecionados.

### Preservação da implementação

Não serão realizadas alterações na construção gulosa randomizada, nas buscas locais, na perturbação, no critério de aceitação estrita do ILS ou nos procedimentos originais de avaliação.

A presente atividade utilizará apenas módulos de orquestração experimental e análise de resultados.

### Controle de versão

**Branch planejada:** feat/consolidacao-parametros

**Novo módulo:** de_ni/sensibilidade_alpha_ils_45.py

**Primeiro lote:** alpha05_1swap_piloto, com 120 execuções.

**Commit inicial:** [preencher]

**Pull Request:** [preencher]

**Próxima ação:** Verificar o encerramento do Pull Request da Atividade 4.4, preparar a nova branch e executar o primeiro lote de sensibilidade de alpha.

### Atividade 4.5: Análise inicial da sensibilidade do alpha no ILS

**Data:** 22/11/2026

**Situação:** Primeiro lote concluído e analisado. Segundo lote pendente.

Foi concluído o lote de sensibilidade do alpha igual a 0,5 para as variantes ILS First Improvement e Best Improvement, utilizando as instâncias pmed2, pmed6 e GR100.

O protocolo manteve dez iterações, sementes de 1301 a 1310, q igual a 3 e 5 para First e q igual a 4 e 5 para Best.

Foram executadas 120 novas configurações, comparadas de forma pareada aos 120 registros equivalentes de alpha igual a 0,8 obtidos na Atividade 4.4.

A conferência identificou todas as combinações esperadas, sem duplicações. Os benefícios, conjuntos de demandas cobertas e indicadores de cobertura dos 240 registros foram recalculados independentemente a partir dos benchmarks originais, sem divergências.

A cobertura ponderada média geral foi de aproximadamente 77,265% para alpha igual a 0,5 e 77,267% para alpha igual a 0,8, com diferença de aproximadamente 0,0025 ponto percentual em favor de alpha igual a 0,8.

Nas 120 comparações pareadas, alpha igual a 0,5 produziu benefício superior em 13 casos, houve 90 empates e alpha igual a 0,8 foi superior em 17 casos.

O comportamento variou conforme a estratégia de busca local e a intensidade de perturbação. No ILS Best com q igual a 5, alpha igual a 0,5 apresentou cobertura média superior à de alpha igual a 0,8.

O tempo computacional médio foi de aproximadamente 2,403 segundos com alpha igual a 0,5 e 2,094 segundos com alpha igual a 0,8. Como os resultados foram obtidos em lotes distintos, a interpretação da diferença temporal considera possíveis variações nas condições de execução.

Os resultados não justificam, isoladamente, a substituição de alpha igual a 0,8 por alpha igual a 0,5.

Foi decidido executar o lote de alpha igual a 0,9, mantendo as mesmas instâncias, sementes, intensidades de perturbação e número de iterações.

Os algoritmos GRASP e ILS permaneceram inalterados.

**Arquivo original analisado:** sensibilidade_alpha_ils_alpha05_1swap_piloto_20261122_020016_379387.csv

**Branch:** feat/consolidacao-parametros

**Próximo passo:** Executar o lote alpha09_1swap_piloto, com 120 configurações, e realizar a comparação conjunta dos três valores de alpha.

### Atividade 4.5: Seleção formal dos parâmetros GRASP e ILS

**Data:** 22/11/2026

**Situação:** Seleção técnica concluída. Formalização no GitHub pendente.

Foram consolidadas 72 configurações principais das seis variantes GRASP First Improvement, GRASP Best Improvement, GRASP 2-Swap, ILS First Improvement, ILS Best Improvement e ILS 2-Swap.

A análise utilizou exclusivamente as instâncias de calibração pmed2, pmed6 e GR100.

**Critério oficial:** para cada variante, identificar a maior cobertura ponderada percentual média e considerar elegíveis as configurações que apresentem cobertura até 0,5 ponto percentual abaixo desse valor. Entre as configurações elegíveis, selecionar aquela com menor tempo computacional médio observado.

As configurações selecionadas foram:

| Variante | Alpha | q | Iterações |
|---|---:|---:|---:|
| GRASP First | 0,9 | N/A | 5 |
| GRASP Best | 0,9 | N/A | 5 |
| GRASP 2-Swap | 0,9 | N/A | 1 |
| ILS First | 0,8 | 5 | 3 |
| ILS Best | 0,8 | 5 | 5 |
| ILS 2-Swap | 0,8 | 1 | 3 |

Foram preservadas separadamente as configurações de maior cobertura ponderada média observada, permitindo avaliar os métodos também sob um orçamento computacional maior.

Realizou-se análise de sensibilidade do critério de seleção para tolerâncias de 0,25 e 0,1 ponto percentual. Os resultados demonstraram que o limite de tolerância pode alterar os parâmetros selecionados.

A validação de alpha do ILS Best foi incorporada à seleção. O valor alpha 0,9, com q igual a 5 e 25 iterações, apresentou a maior cobertura média observada nessa variante, aproximadamente 77,645%. Entretanto, a comparação pareada com alpha 0,8 não demonstrou superioridade consistente.

A seleção foi realizada separadamente para cada variante e respeitou as diferenças de amostragem entre First, Best e 2-Swap.

Os tempos computacionais foram interpretados como medições das campanhas experimentais, sem atribuir diferenças entre lotes exclusivamente aos parâmetros.

A implementação original do GRASP e do ILS foi preservada. Não foram modificadas a construção gulosa randomizada adaptativa, a busca local, a perturbação, a avaliação de benefícios ou a aceitação estrita de melhorias.

A seleção não representa demonstração de otimalidade global e não garante desempenho equivalente nas instâncias reservadas.

As instâncias de avaliação final permanecerão separadas da calibração. Seus resultados não serão utilizados para ajustar posteriormente os parâmetros congelados.

**Branch:** feat/consolidacao-parametros

**Documento formal:** docs/decisao_formal_parametros_atividade_4_5.md

**Commit:** [preencher]

**Pull Request:** [preencher]

**Próxima etapa:** congelar as configurações após revisão e preparar os experimentos finais do TCC.

### Avaliação final: consolidação das primeiras 520 execuções

**Data:** 22/11/2026

Foram consolidados os resultados das primeiras 520 execuções da avaliação experimental final do DE-NI, nas instâncias pmed1, GR150 e Nova Iguaçu.

A análise compreendeu 30 arquivos CSV e 30 arquivos TXT, todos com execução concluída e hashes correspondentes.

As 520 configurações foram identificadas na matriz experimental pré-registrada de 840 execuções, sem duplicações ou divergências de parâmetros.

Os benefícios, percentuais, conjuntos de demandas cobertas e demais indicadores foram recalculados independentemente, sem divergências.

Nas 260 comparações pareadas entre os perfis de compromisso e maior qualidade, os benefícios foram equivalentes.

Permanecem 320 execuções, sendo 80 das variantes 2-Swap no GR150 e em Nova Iguaçu e 240 no pmed1.

A execução complementar do pmed1 permanece bloqueada até a formalização da política de tratamento de arestas repetidas.

Os parâmetros congelados e os algoritmos GRASP e ILS permanecem inalterados. Os resultados da avaliação final não serão utilizados para recalibração.

### Avaliação final: conclusão dos lotes 2-Swap em GR150 e Nova Iguaçu

**Data da coleta:** 22/11/2026

Foram concluídas mais 80 execuções, abrangendo os perfis de compromisso e de maior qualidade de GRASP 2-Swap e ILS 2-Swap nas instâncias GR150 e Nova Iguaçu (88 pontos), com sementes de 2101 a 2110. A coleta totaliza 600 das 840 configurações previstas.

Os oito sublotes contêm dez registros cada, têm marcador `EXECUCAO_CONCLUIDA`, hashes SHA-256 consistentes entre CSV e TXT e não apresentam duplicações de configurações. As soluções foram conferidas independentemente em relação aos pesos, instalações selecionadas, demandas cobertas, benefícios e percentuais; em Nova Iguaçu, também foram verificados os custos de implantação. Não foram identificadas divergências.

O GRASP 2-Swap no GR150 apresentou cobertura média de 64,930% no perfil de compromisso e 65,165% no de maior qualidade, com tempo médio de 25,024 s e 166,503 s, respectivamente. Nas dez comparações pareadas, ocorreram seis vitórias de qualidade, dois empates e duas vitórias de compromisso.

O ILS 2-Swap no GR150 apresentou 65,350% nos dois perfis, com tempos médios de 114,725 s e 406,430 s. Em Nova Iguaçu, as duas variantes 2-Swap alcançaram 52,528% em ambos os perfis, com diferenças apenas de tempo.

Na consolidação dos 600 resultados, GR150 e Nova Iguaçu completaram 280 execuções cada, enquanto pmed1 mantém 40 execuções concluídas e 240 pendentes. Todas as configurações e os parâmetros originalmente congelados foram preservados.

**Pendência metodológica:** a leitura de arestas repetidas no pmed1 utiliza a última ocorrência, o que difere da política de manter o menor comprimento. Antes de liberar as execuções pendentes, é necessário registrar a convenção adotada, as consequências para comparabilidade com a OR-Library e eventual decisão de revisão. Não alterar silenciosamente os arquivos brutos, os dados ou os algoritmos.

**Branch:** `feat/avaliacao-final`

**Commit de referência da execução:** `1e7a9eea89eadbda17671e98dc82c51df16a6ee7`

**Próxima ação:** formalizar a decisão de pré-processamento do pmed1, completar a coleta conforme o protocolo aprovado e realizar a auditoria final da matriz de 840 configurações.

### Avaliação final: decisão sobre arestas repetidas no pmed1

**Data:** 22/11/2026

**Decisão:** Manter a convenção de leitura de arestas repetidas originalmente implementada no DE-NI.

Durante a auditoria da avaliação final, foi identificado que o benchmark pmed1 contém arestas repetidas com comprimentos diferentes.

A implementação de `criar_matriz_distancias` registra o comprimento da última ocorrência de cada aresta, sobrescrevendo ocorrências anteriores.

Foi constatado que essa convenção pode produzir resultados de cobertura diferentes daqueles obtidos ao preservar o menor comprimento entre arestas repetidas.

Após a análise dessa diferença, decidiu-se preservar a implementação original, mantendo a consistência do processamento empregado nas etapas de calibração e avaliação do DE-NI.

Não serão modificados os leitores, as funções de construção, as buscas locais, o GRASP, o ILS ou os parâmetros previamente congelados.

Os resultados do pmed1 serão apresentados como resultados da rede interpretada pela implementação atual do DE-NI.

**Limitação metodológica:** Esses resultados não devem ser tratados automaticamente como equivalentes aos resultados da interpretação canônica do benchmark OR-Library, nem comparados diretamente com valores publicados que utilizem outra política para arestas paralelas.

Os CSVs originais já produzidos serão preservados, sem alterações.

Com essa decisão documentada, ficam autorizadas as execuções restantes do pmed1 previstas na matriz experimental de 840 configurações.

### Avaliação final: encerramento da coleta e auditoria integral

**Data:** 22/11/2026 (registros experimentais).

Foram concluídas as 840 execuções da matriz pré-registrada: 360 na Fase A, com seis variantes e dez sementes comuns por instância e perfil, e 480 na Fase B, com vinte sementes adicionais para as quatro variantes First e Best. Foram contabilizados 280 resultados para cada instância: pmed1, GR150 e Nova Iguaçu com 88 pontos.

O pacote `brutos.rar` incluiu 54 pares de CSV/TXT. Todos apresentaram marcador de conclusão, contagem e hash SHA-256 corretos. A conferência da matriz identificou as 840 chaves previstas, sem duplicações ou ausências. Recalcularam-se as coberturas, os benefícios, a quantidade de instalações e o custo de Nova Iguaçu, sem divergências.

Nas 420 comparações pareadas entre os perfis de compromisso e maior qualidade, ocorreram 412 empates, seis vitórias do perfil de maior qualidade e duas do compromisso. As diferenças ocorreram apenas no GR150 com GRASP 2-Swap. Os resultados são descritivos e não estabelecem otimalidade global.

No pmed1, manteve-se a política de sobrescrever a aresta paralela pela última ocorrência, conforme decisão registrada antes das execuções restantes. A interpretação não é automaticamente comparável à que preserva a menor distância direta.

A implementação e os parâmetros congelados foram preservados. As instâncias de avaliação final não foram utilizadas para recalibração.

**Branch:** `feat/avaliacao-final`  
**Relatório:** `docs/relatorio_consolidado_avaliacao_final_840.md`  
**Commit:** [preencher]  
**PR:** [preencher]

**Situação:** coleta e auditoria numérica concluídas. Pendentes a conferência funcional manual do software, a revisão documental do repositório e a definição do escopo de construção e buscas locais isoladas previsto no TCC.

# Registro de Aceitação Funcional do DE-NI

**Data:** 23/11/2026

**Situação:** Verificação funcional concluída, aguardando integração à branch principal.

## Funcionalidades verificadas

- Inicialização da interface gráfica em Python 3.12 com Tkinter.
- Exibição das seis instâncias disponíveis.
- Seleção de algoritmo, perfil congelado e semente aleatória.
- Validação dos dados de entrada.
- Execução do GRASP First Improvement no cenário oficial de Nova Iguaçu, com 88 pontos.
- Exibição de benefício ponderado, coberturas, tempo computacional, custo de implantação, instalações selecionadas e demandas cobertas.
- Geração automática dos resultados em CSV e TXT.
- Exportação de CSV pela interface gráfica.
- Correção da acentuação dos textos em português.
- Funcionamento alternativo pelo terminal.

## Avaliação experimental

A grade experimental congelada foi integralmente executada, totalizando 840 registros nas instâncias pmed1, GR150 e Nova Iguaçu.

Os arquivos brutos e os resultados consolidados foram conferidos. Os algoritmos e os parâmetros permaneceram preservados.

## Limitações documentadas

A interpretação de arestas repetidas do pmed1 mantém a última ocorrência, conforme decisão metodológica registrada.

As soluções encontradas são heurísticas e não representam comprovação de otimalidade global.

A interface gráfica é um recurso de interação com os algoritmos existentes e não substitui a avaliação experimental.

## Encerramento

Considerando as funcionalidades verificadas, a calibração, a avaliação experimental e a documentação produzida, o DE-NI encontra-se apto à revisão final e à integração na branch principal.

**Branch:** feat/avaliacao-final

**Pull Request:** [preencher após abertura]

**Resultado da revisão:** [preencher após aprovação]
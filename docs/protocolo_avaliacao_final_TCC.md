# DE-NI | Protocolo pré-registrado de avaliação experimental final

**Data de elaboração:** 22/11/2026  
**Estado:** Protocolo preparado para revisão técnica, **sem execução de instâncias reservadas**.  
**Pré-requisito confirmado pelo responsável:** Atividade 4.5, checklist 11/11, Pull Request integrado à `main`; perfis de GRASP e ILS congelados.  
**Fonte normativa dos parâmetros:** `perfis_parametros_45_congelados.json` (cópia idêntica do arquivo formal da Atividade 4.5).  
**Escopo:** avaliação dos métodos heurísticos e metaheurísticos para o MCLP no DE-NI, sem alteração da construção, GRASP, ILS, buscas locais ou métricas.

## 1. Objetivo e separação entre calibração e avaliação

A finalidade é comparar cobertura, benefício, custo de implantação e tempo computacional dos algoritmos nas instâncias reservadas, verificando também robustez em múltiplas sementes. Os dados de `pmed2`, `pmed6` e `GR100` foram usados para calibrar parâmetros e **não** integram a avaliação final independente. As instâncias reservadas são `pmed1`, `GR150` e Nova Iguaçu. Não se permite selecionar, descartar ou ajustar parâmetros com base na cobertura observada nessas instâncias.

A interpretação de cobertura em Nova Iguaçu é **espacial**, baseada em distância geográfica e raio de atendimento. Não interpretar resultados como uma simulação hidráulica ou como garantia de redução quantitativa de enchentes. A métrica primária é a cobertura ponderada; custos e tempos são dimensões secundárias descritivas, sem transformar o objetivo do MCLP em uma otimização de custo.

## 2. Instâncias e pré-requisitos de congelamento do cenário

| Instância | Fonte esperada | n | p preliminar | Raio preliminar | Unidade | Verificação obrigatória |
|---|---|---:|---:|---:|---|---|
| pmed1 | OR-Library, `pmed1.txt` | 100 | 5 | 50 | distância da rede | Confirmar a configuração atual do módulo experimental e hash do arquivo |
| GR150 | Galvão-ReVelle, `GR150.txt` | 150 | 8 | 80 | distância da rede | Confirmar leitura correta do benchmark, convenção de pesos e parâmetros |
| Nova Iguaçu | dataset oficial em `dados/dataset_deni.csv` | 88 ou 91 | 10 | 500 | metros | **Escolher a fonte canônica de dados**, registrar hash, pesos, p e raio antes das execuções |

**Atenção:** os valores de p e de raio acima foram encontrados como **configurações exemplificativas** no módulo `experimentos.py` disponível nesta conversa, não como decisão explícita da Atividade 4.5. A versão atual do repositório ainda precisa ser confrontada com esses números. O cabeçalho de `pmed1.txt` suporta p igual a cinco; em `GR150`, p e raio são opções de cenário que exigem confirmação.

Existem **dois arquivos distintos** fornecidos para Nova Iguaçu: `dataset_mclp_nova_iguacu_2024_final_91_pontos - dataset.csv`, com 91 IDs, e `dataset_mclp_DENI_OFC - dataset.csv`, com 88 IDs. Além da quantidade de linhas, seus valores de `impacto` diferem. Não misturar dados, pesos ou resultados desses arquivos, nem substituir o arquivo existente na pasta `dados` sem aprovação e rastreabilidade. A escolha do dataset é uma definição da **instância**, não um ajuste de parâmetros GRASP/ILS.

Os identificadores de entrada, pontos candidatos, demandas, função de peso, distância, matriz binária e interpretação de custo devem permanecer idênticos aos procedimentos já implementados. Para benchmarks, preservar o procedimento de menores caminhos da rede e o formato de leitura original.

## 3. Perfis congelados da Atividade 4.5

| Método | Perfil | alpha | q | Iterações |
|---|---|---:|---:|---:|
| GRASP First | Compromisso | 0,9 | N/A | 5 |
| GRASP First | Maior qualidade | 0,5 | N/A | 50 |
| GRASP Best | Compromisso | 0,9 | N/A | 5 |
| GRASP Best | Maior qualidade | 0,8 | N/A | 50 |
| GRASP 2-Swap | Compromisso | 0,9 | N/A | 1 |
| GRASP 2-Swap | Maior qualidade | 0,8 | N/A | 5 |
| ILS First | Compromisso | 0,8 | 5 | 3 |
| ILS First | Maior qualidade | 0,8 | 5 | 25 |
| ILS Best | Compromisso | 0,8 | 5 | 5 |
| ILS Best | Maior qualidade | 0,9 | 5 | 25 |
| ILS 2-Swap | Compromisso | 0,8 | 1 | 3 |
| ILS 2-Swap | Maior qualidade | 0,8 | 5 | 10 |

`q` não se aplica ao GRASP. Para o ILS, `q` representa a quantidade de instalações perturbadas. O número de iterações do ILS conta ciclos adicionais de perturbação e busca local após a construção inicial, não múltiplos reinícios independentes. Não alterar a aceitação estrita de melhorias. O número de iterações do GRASP representa repetições da construção seguida de busca local.

## 4. Grade experimental previamente definida

Adotar sementes **2101 a 2130**, sem sobreposição com as sementes das campanhas de calibração. As mesmas etiquetas de semente são usadas em todos os métodos para organização e reprodutibilidade, mas elas não tornam idênticos os fluxos pseudoaleatórios de algoritmos diferentes. Não fazer inferências causais baseadas apenas nesse emparelhamento nominal.

**Fase A, amostra comum:** executar seis variantes, dois perfis e dez sementes (`2101..2110`) para cada uma das três instâncias. Total: **360 execuções**. Esse bloco constitui a comparação principal com esforço de amostragem igual, incluindo as variantes 2-Swap.

**Fase B, precisão adicional:** executar as quatro variantes First e Best, nos mesmos dois perfis, com 20 sementes adicionais (`2111..2130`) nas três instâncias. Total: **480 execuções adicionais**. First e Best terão, portanto, 30 sementes por instância e perfil; 2-Swap permanecerá com dez.

**Total pré-registrado:** 840 execuções, das quais 360 da amostra comum e 480 da ampliação. As fases diferem na **quantidade de amostras**, não nos parâmetros. A Fase B foi definida antes da avaliação e não depende de qual método obtiver melhor cobertura na Fase A. Caso haja limitação prática comprovada, relatar explicitamente quais fases ou instâncias não puderam ser concluídas; não selecionar amostras apenas em função do desempenho já observado.

A planilha de grade `matriz_execucoes_planejadas_840.csv` contém todas as chaves `(instancia, metodo, perfil, semente)`, sem duplicatas e marcadas como **PLANEJADO_NAO_EXECUTADO**. O arquivo é um manifesto de planejamento, não contém resultados nem executa código.

### Construção e buscas locais isoladas

A estrutura do capítulo 5 do TCC também prevê comparação com **Construção Inicial, First Improvement, Best Improvement e 2-Swap isolados**. Como esses métodos não figuram entre os seis perfis congelados da Atividade 4.5, sua avaliação deve ser descrita separadamente e não agregada automaticamente às 840 execuções. O documento da Atividade 4.1 registra alpha 0,9 como candidato de compromisso e 1,0 como maior qualidade da construção, mas isso não representa, por si, o congelamento de um protocolo de construção e busca local isolada. Antes de acrescentar essas linhas, formalizar em documento próprio a construção inicial, as sementes e a chamada dos procedimentos existentes, sem implementar nova heurística nem alterar as anteriores.

## 5. Sequência de execução e comparabilidade

1. **Pré-execução sem usar resultados:** conferir a versão da `main`, criar a branch de documentação, decidir o dataset de Nova Iguaçu, fixar p e raio das três instâncias e conferir o leitor de GR150. Verificar que cada p torna admissíveis os q congelados. Registrar hash SHA-256 de dados e arquivos Python, Python 3.12, CPU, RAM, SO e commit Git.
2. **Executar a Fase A completa** de maneira controlada, com o mesmo computador e condições de carga, mantendo registro de ordem de execução. Os métodos 2-Swap podem ser divididos em lotes independentes para viabilidade, desde que nenhum registro seja omitido sem justificativa.
3. **Executar a Fase B** integralmente para First/Best, sem observar resultados intermediários para alterar alpha, q, iterações, sementes ou o plano.
4. **Auditoria de integridade:** verificar contagens, unicidade das chaves, valores de alpha/q/iterações, cardinalidade de p, validade dos IDs, total de pesos e consistência entre `ids_cobertos`, `beneficio` e `cobertura_ponderada`.
5. **Analisar apenas após a validação dos dados:** não reexecutar seletivamente sementes com resultados ruins; qualquer falha de execução deve ser descrita e corrigida segundo uma regra técnica, sem escolha por benefício.

Não executar o comando demonstrativo `python -m de_ni.experimentos` como se ele já fosse o plano final; o bloco `__main__` do arquivo de contexto contém cenários e métodos ilustrativos, não a grade de 840 execuções. Uma futura camada de orquestração pode chamar as funções existentes de `de_ni.experimentos` sem tocar em `grasp.py`, `ils.py`, construção ou busca local.

## 6. Indicadores e definição do que será reportado

**Indicador primário:** cobertura ponderada percentual, computada por execução e sumarizada por `instancia × metodo × perfil`. Reportar média, desvio-padrão, mediana, mínimo e máximo. Não calcular a média geral dividindo a soma de benefícios de benchmarks diferentes pela soma dos pesos, porque os problemas têm escalas distintas.

**Indicadores secundários:** benefício absoluto (dentro da mesma instância), quantidade e porcentagem de demandas cobertas, tempo do algoritmo em segundos, custo de implantação quando disponível, IDs selecionados e cobertos. O custo de implantação é reportado, não minimizado pela função objetivo congelada. Reportar também frequência de empates em benefícios e diferenças pareadas entre perfis do mesmo método nas mesmas sementes.

**Comparações válidas:** (a) compromisso versus maior qualidade para a mesma variante e instância, preservando as sementes; (b) GRASP versus ILS por tipo de vizinhança, com a ressalva de que a semente numérica não implica mesmas trajetórias aleatórias; (c) efeito da vizinhança First, Best e 2-Swap; (d) custo em tempo versus cobertura; (e) comparação dos cenários sem confundir benefício absoluto de escalas distintas. As comparações comuns a todas as variantes devem usar somente `2101..2110`. Apresentar também as estimativas com `2101..2130` para First/Best, claramente identificadas como amostra ampliada.

**Incerteza:** priorizar medidas descritivas e intervalos de confiança exploratórios das médias por instância, deixando explícito o tamanho da amostra. Para diferenças pareadas entre perfis, reportar empates e diferenças por semente; testes dos sinais podem ser exploratórios quando apropriados. Evitar declarar superioridade estatística com base apenas na média de cobertura ou em testes inadequados quando existem muitos empates. Não interpretar tempos de lotes executados em contextos distintos como efeitos causais de parâmetros.

**Sem limites de otimalidade:** usar expressões como `melhor solução encontrada` e `maior cobertura observada`; não declarar ótimos globais sem prova.

## 7. Estrutura de resultados e tabelas do TCC

Separar a apresentação conforme o capítulo 5 já estruturado no PDF do TCC:

- **5.1 Instâncias da literatura:** pmed1 e GR150. Cobertura da demanda, custo de soluções quando definido e tempo computacional, apresentando as instâncias individualmente.
- **5.2 Nova Iguaçu:** cobertura espacial ponderada, custo de implantação, tempo, locais selecionados, interpretação e limitações da aplicação geográfica.
- **5.3 Análise comparativa dos métodos:** efeitos das vizinhanças e das famílias GRASP/ILS, perfis de compromisso e qualidade, dispersão e relação entre benefício e tempo.

Tabelas mínimas: uma por instância e perfil com os seis métodos; uma de compromisso versus qualidade com deltas de cobertura e razão de tempo; uma tabela de custo de implantação de Nova Iguaçu; outra com variabilidade/empates. Gráficos sugeridos: cobertura e tempo por variante, perfil e instância, sem agregar benefícios absolutos entre redes. O mapa de Nova Iguaçu poderá representar apenas os pontos realmente selecionados, após a execução, sem presumir uma redução hidráulica de alagamentos.

## 8. Evidências e reprodutibilidade

Manter CSVs brutos e TXT de ambiente imutáveis, com nome contendo fase/lote/timestamp, UTF-8 e delimitador ponto e vírgula; nunca sobrepor arquivo bruto. Registrar `git rev-parse HEAD`, `git status --short`, hash de cada entrada, hashes do código e versão do Python. Os arquivos de análise são derivados e devem conter as fontes e decisões de inclusão/exclusão de linhas.

Estrutura sugerida: `docs/protocolo_avaliacao_final_TCC.md`, `resultados/avaliacao_final/planejamento/`, `resultados/avaliacao_final/brutos/`, `resultados/avaliacao_final/analises/`. O padrão atual de módulos experimentais do repositório pode ser preservado. Qualquer controlador adicional deve se limitar à orquestração, medição e persistência, sem modificar algoritmos.

## 9. Critérios de encerramento

A avaliação será considerada concluída quando os arquivos de dados e parâmetros estiverem fixados e auditados; todas as linhas previstas e viáveis tiverem registro de execução ou justificativa; resultados por instância forem conferidos; limitações estiverem documentadas; capítulos 4 e 5 do TCC forem atualizados; e o Pull Request pertinente tiver sido revisado/integrado. **Os resultados finais não podem gerar nova calibração nas instâncias reservadas.**

## 10. Pendências reais antes de começar

- Identificar a versão **oficial** do dataset de Nova Iguaçu e registrar sua procedência e hash, sem mesclar os arquivos de 88 e 91 pontos.
- Confirmar p e raio das três instâncias em relação ao repositório atual; especialmente p=8/raio=80 para GR150 e p=10/raio=500m para Nova Iguaçu.
- Verificar a leitura de GR150, os pesos de demanda e as condições de reprodução da rede.
- Confirmar se o escopo experimental de 840 execuções é viável dentro do cronograma, sem transformar custo computacional observado em nova regra seletiva baseada em qualidade.
- Registrar a base para possíveis ensaios **adicionais** de construção e buscas locais isoladas, por serem parte do capítulo comparativo planejado no TCC, mas não integrantes dos perfis 4.5.

**Estado final deste documento:** protocolo montado, parâmetros preservados, nenhuma execução final realizada.

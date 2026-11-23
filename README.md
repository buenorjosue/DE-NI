# DE-NI

**Sistema de otimização da localização de instalações para apoio à seleção de locais de bueiros inteligentes em Nova Iguaçu (RJ).**

Este repositório reúne a implementação e a avaliação de métodos heurísticos e metaheurísticos para o **Problema de Localização de Máxima Cobertura (MCLP)**, considerando a cobertura ponderada das demandas. O desenvolvimento integra um Trabalho de Conclusão de Curso em Ciência da Computação.

## Situação do projeto

- Núcleo de otimização implementado com construção gulosa randomizada, GRASP e ILS, utilizando buscas locais First Improvement, Best Improvement e 2-Swap.
- Parâmetros experimentais calibrados e congelados na Atividade 4.5.
- Avaliação final com **840 execuções**, distribuídas entre `pmed1`, `GR150` e o dataset oficial de **88 pontos** de Nova Iguaçu, com auditoria independente dos registros.
- Interface gráfica em **Tkinter** e interface alternativa por terminal.
- Documentação de avaliação, limitações e resultados disponível na pasta `docs/` e nas pastas de resultados do projeto.

A conclusão da coleta experimental não demonstra otimalidade global nem valida, por si só, efeitos hidráulicos de redução de enchentes.

## Requisitos

- **Python 3.12**, utilizado no desenvolvimento e na avaliação.
- **Windows** para reproduzir os comandos deste guia, com o comando `py -3.12` disponível.
- **Tkinter/ttk**, incluído normalmente na instalação padrão do Python para Windows.
- Arquivos de entrada em `dados/` e o JSON de parâmetros congelados mantidos nas posições indicadas.

Para verificar a instalação do Python e a disponibilidade do Tkinter:

```powershell
py -3.12 --version
py -3.12 -m tkinter
```

O segundo comando abre uma janela de demonstração do Tkinter, que pode ser fechada em seguida.

## Como iniciar a interface gráfica

Abra o terminal do VS Code **na pasta principal do repositório DE-NI** e execute:

```powershell
py -3.12 -m de_ni.interface_grafica
```

Na janela:

1. Selecione uma **instância**, um **algoritmo** e um dos **perfis congelados**.
2. Informe uma **semente aleatória inteira não negativa**, por exemplo, `42`.
3. Clique em **Validar entrada** para verificar os dados e os parâmetros sem executar a otimização.
4. Clique em **Executar otimização**. O processamento pode ser mais demorado para as variantes 2-Swap; a janela mostra o andamento e permanece responsiva.
5. Consulte os indicadores, as instalações selecionadas e os IDs das demandas cobertas.
6. Se desejar, utilize **Exportar CSV** para salvar uma cópia do resultado em outro local. O botão **Fechar** encerra a janela quando não há execução em andamento.

**Resultados apresentados:** benefício ponderado, cobertura ponderada (%), cobertura simples (%), quantidade coberta, tempo computacional, custo de implantação quando disponível, instalações selecionadas e demandas cobertas.

Cada execução individual gera automaticamente um arquivo **CSV** e um arquivo **TXT de rastreabilidade** em `resultados/execucoes_usuario/`. Esses arquivos **não substituem** os resultados dos 840 experimentos finais.

## Como utilizar pelo terminal

A interface por linha de comando continua disponível:

```powershell
# Listar instâncias, métodos e parâmetros
py -3.12 -m de_ni.principal --listar

# Validar uma instância, sem executar a otimização
py -3.12 -m de_ni.principal --validar --instancia nova_iguacu

# Executar uma configuração individual
py -3.12 -m de_ni.principal --executar --instancia nova_iguacu --metodo grasp_first --perfil compromisso_0_5pp --semente 42
```

Opções disponíveis de método: `grasp_first`, `grasp_best`, `grasp_2swap`, `ils_first`, `ils_best` e `ils_2swap`.

Perfis disponíveis: `compromisso_0_5pp` e `maior_qualidade_observada`. A interface carrega os parâmetros do arquivo congelado, sem oferecer edição manual de `alpha`, `q` ou número de iterações.

## Instâncias disponíveis

| Instância | Finalidade na pesquisa | Instalações (`p`) | Raio |
|---|---|---:|---:|
| `nova_iguacu` | Avaliação final, dataset oficial de 88 pontos | 10 | 500 metros |
| `pmed1` | Avaliação final | 5 | 50 unidades de rede |
| `GR150` | Avaliação final | 8 | 80 unidades de rede |
| `pmed2` | Calibração | 10 | 50 unidades de rede |
| `pmed6` | Calibração | 5 | 50 unidades de rede |
| `GR100` | Calibração | 8 | 65 unidades de rede |

O dataset oficial utilizado em Nova Iguaçu é `dados/dataset_deni.csv`, com 88 pontos. A versão preliminar de 91 pontos **não** integra a avaliação final.

## Parâmetros congelados

O arquivo de referência é:

```text
resultados/avaliacao_final/planejamento/perfis_parametros_45_congelados.json
```

Cada variante possui dois perfis. O **perfil de compromisso** prioriza menor tempo dentro da tolerância de 0,5 ponto percentual de cobertura média definida na calibração. O **perfil de maior qualidade observada** preserva a configuração que alcançou a maior média na calibração, sem representar prova de otimalidade.

| Variante | Compromisso: alpha, q, iterações | Maior qualidade observada: alpha, q, iterações |
|---|---|---|
| GRASP First | 0,9; não aplicável; 5 | 0,5; não aplicável; 50 |
| GRASP Best | 0,9; não aplicável; 5 | 0,8; não aplicável; 50 |
| GRASP 2-Swap | 0,9; não aplicável; 1 | 0,8; não aplicável; 5 |
| ILS First | 0,8; 5; 3 | 0,8; 5; 25 |
| ILS Best | 0,8; 5; 5 | 0,9; 5; 25 |
| ILS 2-Swap | 0,8; 1; 3 | 0,8; 5; 10 |

Não altere o JSON nem use resultados das instâncias reservadas para recalibrar os algoritmos.

## Estrutura principal

```text
DE-NI/
├── de_ni/
│   ├── interface_grafica.py     # Janela Tkinter
│   ├── principal.py             # Ponto de entrada do terminal
│   ├── experimentos.py         # Preparação e orquestração
│   ├── grasp.py                 # Metaheurística GRASP
│   ├── ils.py                   # Metaheurística ILS
│   ├── busca_local.py           # Estratégias de busca local
│   └── ...
├── dados/
│   ├── dataset_deni.csv         # Dataset oficial de Nova Iguaçu
│   └── benchmarks/
├── resultados/
│   ├── avaliacao_final/
│   │   └── planejamento/
│   └── execucoes_usuario/      # Saídas de utilização individual
├── docs/
└── README.md
```

Os módulos de calibração e os arquivos experimentais permanecem preservados em suas pastas existentes.

## Avaliação experimental

A avaliação final utilizou **840 execuções** nas três instâncias reservadas, comparando seis variantes e dois perfis. First Improvement e Best Improvement tiveram 30 sementes por instância e perfil; 2-Swap teve dez. A coleta foi concluída e os registros foram auditados, sem combinações ausentes ou duplicadas.

Consulte `docs/relatorio_consolidado_avaliacao_final_840.md`, quando incorporado ao repositório, e os arquivos derivados de análise da avaliação final. Os CSVs e TXTs originais devem ser preservados para rastreabilidade.

## Limitações e interpretação dos resultados

- **Arestas repetidas em `pmed1`:** a implementação mantém o comprimento da **última ocorrência** da aresta, conforme decisão metodológica registrada. Esses resultados não devem ser equiparados automaticamente aos de outra convenção, como preservar o menor comprimento entre arestas paralelas.
- **Cobertura, não otimalidade:** os valores são os melhores ou os médios observados nos experimentos, sem garantia de ótimo global.
- **Nova Iguaçu:** a cobertura ponderada é uma métrica espacial definida pelo modelo. Ela não demonstra, isoladamente, redução real de alagamentos.
- **Custo de implantação:** no dataset oficial, o custo unitário é constante entre candidatos. O objetivo principal do modelo é a cobertura ponderada, não a minimização do custo.
- **Comparabilidade:** as variantes 2-Swap tiveram menos sementes que as variantes First/Best; os tempos são medições do ambiente experimental e dependem do hardware e da carga do sistema.
- **Interface:** a janela executa uma configuração por vez e exporta resultados; não é um sistema de monitoramento operacional de bueiros em tempo real.

## Verificação manual e desenvolvimento

Antes de encerrar uma alteração, verifique a abertura da interface, a validação das fontes, uma execução curta, os indicadores e a exportação CSV. Confira ainda a integridade dos parâmetros congelados e dos resultados experimentais, sem modificar o núcleo para adequar resultados.

Histórico de decisões e checkpoints: `docs/registro_desenvolvimento.md`.

**Tecnologias:** Python 3.12, Tkinter/ttk, Visual Studio Code e Git/GitHub Desktop.
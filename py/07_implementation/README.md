# Checklist

- [x] Etapa 1
- [x] Etapa 2
- [x] Etapa 3
- [x] Etapa 4
- [ ] Etapa 5
- [ ] Etapa 6
- [ ] Etapa 7
- [ ] Etapa 8
- [ ] Etapa 9
- [ ] Etapa 10
- [ ] Etapa 11
- [ ] Etapa 12

# Sobre

Nesta atividade, você deverá desenvolver um projeto completo de análise de dados utilizando a base de acidentes da Polícia Rodoviária Federal (PRF) de 2025.

O objetivo é aplicar técnicas de aprendizado de máquina supervisionado para investigar quais características dos acidentes estão associadas a uma maior proporção de ocorrências fatais.

Para isso, será construída uma variável-alvo denominada acidente_fatal, definida da seguinte maneira: quando o número de mortos (mortos) for maior ou igual a 1, o acidente será classificado como fatal (1). Caso contrário, será classificado como não fatal (0).

A partir dessa classificação, você deverá desenvolver uma Árvore de Decisão, interpretar suas regras e avaliar os indicadores de Cobertura, Confiança e Lift.

A pergunta central do projeto é: quais combinações de características dos acidentes estão associadas a uma maior proporção de ocorrências fatais?

# Objetivos da atividade

O projeto deverá demonstrar sua capacidade de transformar uma base de dados em conhecimento analítico, utilizando técnicas de preparação, modelagem, avaliação e interpretação.

Espera-se que você consiga construir a variável-alvo, identificar possíveis problemas de qualidade dos dados, avaliar riscos de Data Leakage, selecionar variáveis preditoras, preparar os dados para modelagem, treinar uma Árvore de Decisão, interpretar seus resultados e extrair regras de decisão.

Também será necessário calcular e interpretar os indicadores de Cobertura, Confiança e Lift, relacionando os resultados encontrados com as análises exploratórias desenvolvidas anteriormente.

# Desenvolvimento do projeto

## Etapa 1 — Apresentação e exploração da base

Inicie o notebook apresentando o problema de análise e carregando a base de acidentes da PRF de 2025.

Apresente as dimensões da base, as primeiras observações, os tipos de dados das colunas, a quantidade de valores ausentes e uma breve descrição das principais variáveis disponíveis.

Explique quais informações podem ser relevantes para compreender as características dos acidentes.

## Etapa 2 — Construção da variável-alvo

Crie a variável acidente_fatal utilizando a coluna mortos.

A classificação deverá seguir a seguinte regra: acidentes com pelo menos uma morte serão classificados como fatais (1), enquanto acidentes sem mortes serão classificados como não fatais (0).

Apresente a distribuição das classes por meio de uma tabela e de uma visualização gráfica.

Explique se existe desbalanceamento entre as classes e quais consequências isso pode trazer para o treinamento e a avaliação do modelo.

## Etapa 3 — Auditoria das variáveis e Data Leakage

Antes de treinar o modelo, realize uma análise das variáveis disponíveis para identificar quais podem ser utilizadas como preditoras.

Avalie especialmente a possibilidade de Data Leakage, ou seja, a utilização de informações que revelam direta ou indiretamente o resultado que o modelo deveria aprender a identificar.

Variáveis como mortos, feridos, feridos_leves, feridos_graves, total_vitimas e indice_gravidade precisam ser avaliadas cuidadosamente. Caso alguma variável seja calculada a partir das consequências do acidente, sua utilização poderá comprometer a validade do modelo.

Considere como possíveis preditoras informações como estado, rodovia, município, causa do acidente, tipo de acidente, fase do dia, condição meteorológica, tipo de pista, traçado da via, uso do solo, mês, dia da semana e horário.

Apresente uma análise justificando quais variáveis foram mantidas e quais foram removidas, explicando os motivos de cada decisão.

## Etapa 4 — Preparação dos dados

Realize o tratamento necessário para preparar a base para o treinamento do modelo.

Avalie valores ausentes, inconsistências, tipos de dados e variáveis categóricas. Quando necessário, aplique técnicas de codificação, como One-Hot Encoding.

Separe as variáveis preditoras da variável-alvo e organize os dados para a etapa de modelagem.

As transformações devem ser ajustadas utilizando os dados de treinamento, evitando que informações do conjunto de teste influenciem o processo de preparação.

Explique as decisões tomadas durante essa etapa.

## Etapa 5 — Divisão dos dados e treinamento da Árvore de Decisão

Realize a divisão da base em conjuntos de treinamento e teste, procurando preservar a proporção das classes quando aplicável.

Treine um modelo de Árvore de Decisão utilizando a biblioteca Scikit-learn.

Inicialmente, recomenda-se trabalhar com uma profundidade máxima de 3 ou 4 níveis, buscando construir uma árvore que permita interpretação visual e analítica.

Avalie parâmetros como max_depth, min_samples_leaf e min_samples_split. Caso utilize pesos para as classes, justifique a escolha.

Apresente a configuração utilizada e explique por que ela foi escolhida.

## Etapa 6 — Visualização e interpretação da árvore

Apresente a visualização gráfica da Árvore de Decisão treinada.

Interprete os principais nós da árvore, explicando quais variáveis aparecem nas primeiras divisões e quais condições são estabelecidas ao longo dos caminhos.

Identifique padrões relevantes e explique como as combinações de características podem contribuir para distinguir acidentes fatais e não fatais.

Avalie também se a árvore apresenta excesso de ramificações ou regras muito específicas, discutindo a relação entre complexidade e interpretabilidade.

## Etapa 7 — Avaliação do modelo

Avalie o desempenho do modelo utilizando os dados de teste.

Apresente a matriz de confusão e interprete os resultados de verdadeiros positivos, falsos positivos, verdadeiros negativos e falsos negativos.

Calcule as métricas de Acurácia, Precisão, Recall e F1-Score.

Explique o significado de cada métrica no contexto do problema, dando atenção especial à identificação dos acidentes fatais.

Discuta quais erros seriam mais preocupantes para a análise e por quê.

## Etapa 8 — Extração das regras de decisão

Utilize os caminhos da Árvore de Decisão para extrair regras no formato SE–ENTÃO.

Cada regra deverá representar uma combinação de condições que conduz a uma classificação específica.

Apresente pelo menos cinco regras relevantes identificadas na árvore, explicando o significado de cada uma.

Dê preferência às regras que permitam compreender padrões associados à ocorrência de acidentes fatais.

## Etapa 9 — Cálculo de Cobertura, Confiança e Lift

Nesta etapa, você deverá analisar a relevância estatística das regras extraídas.

Calcule inicialmente a taxa global de acidentes fatais na base utilizada para a análise.

Em seguida, para cada regra selecionada, calcule os seguintes indicadores:

Cobertura (Coverage): representa a proporção de registros que atendem às condições de determinada regra em relação ao total de registros analisados.

Confiança (Confidence): representa a proporção de acidentes fatais entre os registros que atendem à regra.

Lift: representa a relação entre a confiança da regra e a taxa global de acidentes fatais.

A fórmula do Lift é:

Lift = Confiança da regra / Taxa global de acidentes fatais

Interprete os resultados considerando que um Lift maior que 1 indica uma proporção de acidentes fatais superior à taxa global; um Lift igual a 1 indica uma proporção equivalente à taxa global; e um Lift menor que 1 indica uma proporção inferior à taxa global.

Organize os resultados em uma tabela contendo a descrição da regra, a quantidade de registros contemplados, a quantidade de acidentes fatais, a Cobertura, a Confiança e o Lift.

Compare as cinco regras e identifique quais apresentam maior relevância analítica.

Não considere apenas o maior valor de Lift. Avalie também a Cobertura e a quantidade de registros envolvidos, pois uma regra com Lift elevado pode representar um grupo muito pequeno de ocorrências.

## Etapa 10 — Comparação com a análise exploratória

Retome os resultados da análise exploratória de dados realizada anteriormente.

Compare os padrões identificados na EDA com as regras extraídas pela Árvore de Decisão.

Identifique quais características aparecem em ambas as análises, quais resultados apresentam divergências e quais combinações de variáveis foram identificadas somente pelo modelo.

Explique como a modelagem contribuiu para ampliar a compreensão dos dados.

## Etapa 11 — Limitações e considerações analíticas

Apresente uma discussão sobre as limitações do projeto.

Considere aspectos como ausência de variáveis relevantes, qualidade dos registros, possíveis vieses de preenchimento, quantidade reduzida de observações em determinados grupos e limitações inerentes à Árvore de Decisão.

É fundamental destacar que associações identificadas pelo modelo não representam necessariamente relações de causa e efeito.

Explique por que os resultados devem ser interpretados como padrões estatísticos observados na base analisada, e não como comprovação de que determinada característica provoca acidentes fatais.

## Etapa 12 — Conclusão executiva

Finalize o notebook com uma conclusão entre 10 e 15 linhas.

A conclusão deverá responder à pergunta central do projeto, destacando os principais padrões encontrados, as regras mais relevantes, os resultados dos indicadores de Cobertura, Confiança e Lift e as contribuições da Árvore de Decisão para a compreensão dos acidentes fatais.

A resposta deverá ser objetiva, fundamentada nos resultados e sem afirmações causais não demonstradas pela análise.

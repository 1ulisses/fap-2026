1. Metodologia

A análise foi conduzida utilizando a linguagem Python (pandas, numpy e matplotlib) sobre a base de dados de acidentes de trânsito rodoviário de 2025 (acidentes2025.csv), contendo 72.529 registros e 31 colunas. O pipeline metodológico consistiu em:
- Limpeza e Tratamento: Conversão dos horários para extração das horas e categorização temporal em faixas horárias (Manhã, Tarde, Noite, Madrugada).
- Engenharia de Atributos: Criação da variável binária acidente_fatal (1 para ocorrências com 1 ou mais óbitos, 0 para os demais casos).
- Análise Descritiva e Estatística: Cálculo de medidas de tendência central (média, mediana, moda), dispersão (desvio padrão, amplitude) e quartis para variáveis de gravidade e envolvidos (mortos, feridos, pessoas).
- Agrupamentos Geográficos e Temporais: Identificação de padrões por UF, tipo de acidente, dia da semana e período do dia.
2. Principais Resultados
- Volume e Concentração Temporal: 
- Os acidentes concentram-se fortemente no período da tarde (12h-18h) com 22.302 ocorrências, seguido de perto pela manhã (20.859). A madrugada registra o menor volume (8.907).
- Em relação aos dias da semana, os fins de semana destacam-se com os maiores volumes absolutos (Sábado com 11.554 e Domingo com 11.470).
- Tipos de Acidente e Geografia:
- A colisão traseira lidera os registros (14.360), seguida por saída de leito carroçável (10.209) e colisão transversal (9.306).
- Os estados de Minas Gerais (9.570), Santa Catarina (8.186) e Paraná (7.630) concentram o maior volume absoluto de ocorrências rodoviárias.
- Dispersão e Outliers Severos:
- Embora a mediana do número de pessoas envolvidas seja 2 e a de feridos seja 1 (com a grande maioria dos acidentes afetando poucos indivíduos), os valores máximos revelam anomalias severas: até 76 pessoas envolvidas, 49 feridos e 16 mortos em um único evento (indicando desastres de grande porte, como engavetamentos ou acidentes com transporte coletivo).
- Taxa de Fatalidade: A esmagadora maioria dos eventos registrados não resulta em óbitos, ficando os acidentes com fatalidades (acidente_fatal = 1) restritos a uma fração menor do total de ocorrências.

3. Gráficos

Abaixo estão as visualizações geradas para apoiar a interpretação dos dados:
1. Contagem de Acidentes por Faixa Horária:
![Faixa horária](./outputs/output.png)
2. Distribuição do Número de Pessoas Envolvidas (Histograma):
![Pessoas](./outputs/output1.png)
3. Contagem de Acidentes Fatais (0 = Não, 1 = Sim):
![Fatais](./outputs/output2.png)

4. Conclusões

1. Exposição vs. Risco Real: O maior volume de ocorrências à tarde e nos finais de semana reflete predominantemente o aumento do fluxo rodoviário e rotinas de viagens, sendo necessário normalizar os dados por métricas de tráfego real para mensurar o risco per capita ou por quilômetro rodado.
2. Heterogeneidade dos Eventos: A análise evidencia a necessidade de segmentar a base entre incidentes cotidianos de menor porte (alta frequência, baixa dispersão) e desastres de grande porte de cauda longa, cujas causas e respostas operacionais diferem profundamente.
3. Direcionamento de Políticas Públicas: A alta concentração de colisões traseiras e saídas de pista em estados específicos (MG, SC, PR) sinaliza prioridades claras para fiscalização ostensiva, engenharia de tráfego e campanhas de conscientização voltadas a esses trechos e dinâmicas de circulação.
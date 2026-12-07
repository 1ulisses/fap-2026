Taxa global de acidentes fatais no teste: 7.18%

| regra                                                                                                                                  | n    | fatais | cobertura_% | confianca_% | lift |
| -------------------------------------------------------------------------------------------------------------------------------------- | ---- | ------ | ----------- | ----------- | ---- |
| tipo_acidente == "Colisão frontal" E uso_solo != "Sim" E causa_acidente == "Transitar na contramão" E tipo_pista == "Simples"          | 206  | 99     | 1.42        | 48.06       | 6.69 |
| tipo_acidente != "Colisão frontal" E tipo_acidente == "Atropelamento de Pedestre" E fase_dia != "Pleno dia" E uso_solo == "Não"        | 162  | 77     | 1.12        | 47.53       | 6.62 |
| tipo_acidente == "Colisão frontal" E uso_solo != "Sim" E causa_acidente != "Transitar na contramão" E tipo_pista == "Simples"          | 424  | 121    | 2.92        | 28.54       | 3.97 |
| tipo_acidente != "Colisão frontal" E tipo_acidente == "Atropelamento de Pedestre" E fase_dia != "Pleno dia" E uso_solo != "Não"        | 247  | 71     | 1.70        | 28.74       | 4.00 |
| tipo_acidente != "Colisão frontal" E tipo_acidente != "Atropelamento de Pedestre" E veiculos > 2.50 E tipo_acidente != "Engavetamento" | 2122 | 211    | 14.63       | 9.94        | 1.38 |

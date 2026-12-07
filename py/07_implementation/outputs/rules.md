| classe | regra                                                                                                                                  | n     | fatais | taxa_fatal_% |
| ------ | -------------------------------------------------------------------------------------------------------------------------------------- | ----- | ------ | ------------ |
| 1      | tipo_acidente == "Colisão frontal" E uso_solo != "Sim" E causa_acidente == "Transitar na contramão" E tipo_pista == "Simples"          | 805   | 392    | 48.695652    |
| 1      | tipo_acidente != "Colisão frontal" E tipo_acidente == "Atropelamento de Pedestre" E fase_dia != "Pleno dia" E uso_solo == "Não"        | 723   | 332    | 45.919779    |
| 1      | tipo_acidente == "Colisão frontal" E uso_solo == "Sim" E veiculos > 2.50 E km > 60.00                                                  | 190   | 63     | 33.157895    |
| 1      | tipo_acidente == "Colisão frontal" E uso_solo != "Sim" E causa_acidente != "Transitar na contramão" E tipo_pista == "Simples"          | 1698  | 525    | 30.918728    |
| 1      | tipo_acidente != "Colisão frontal" E tipo_acidente == "Atropelamento de Pedestre" E fase_dia != "Pleno dia" E uso_solo != "Não"        | 886   | 250    | 28.216704    |
| 1      | tipo_acidente == "Colisão frontal" E uso_solo != "Sim" E causa_acidente == "Transitar na contramão" E tipo_pista != "Simples"          | 87    | 24     | 27.586207    |
| 1      | tipo_acidente != "Colisão frontal" E tipo_acidente == "Atropelamento de Pedestre" E fase_dia == "Pleno dia" E uso_solo == "Não"        | 290   | 74     | 25.517241    |
| 1      | tipo_acidente == "Colisão frontal" E uso_solo == "Sim" E veiculos <= 2.50 E km > 42.40                                                 | 681   | 95     | 13.950073    |
| 1      | tipo_acidente != "Colisão frontal" E tipo_acidente == "Atropelamento de Pedestre" E fase_dia == "Pleno dia" E uso_solo != "Não"        | 564   | 70     | 12.411348    |
| 1      | tipo_acidente == "Colisão frontal" E uso_solo != "Sim" E causa_acidente != "Transitar na contramão" E tipo_pista != "Simples"          | 101   | 10     | 9.900990     |
| 1      | tipo_acidente == "Colisão frontal" E uso_solo == "Sim" E veiculos > 2.50 E km <= 60.00                                                 | 53    | 5      | 9.433962     |
| 1      | tipo_acidente != "Colisão frontal" E tipo_acidente != "Atropelamento de Pedestre" E veiculos > 2.50 E tipo_acidente != "Engavetamento" | 8538  | 789    | 9.241040     |
| 0      | tipo_acidente == "Colisão frontal" E uso_solo == "Sim" E veiculos <= 2.50 E km <= 42.40                                                | 160   | 8      | 5.000000     |
| 0      | tipo_acidente != "Colisão frontal" E tipo_acidente != "Atropelamento de Pedestre" E veiculos <= 2.50 E fase_dia != "Pleno dia"         | 18415 | 919    | 4.990497     |
| 0      | tipo_acidente != "Colisão frontal" E tipo_acidente != "Atropelamento de Pedestre" E veiculos <= 2.50 E fase_dia == "Pleno dia"         | 23869 | 594    | 2.488584     |
| 0      | tipo_acidente != "Colisão frontal" E tipo_acidente != "Atropelamento de Pedestre" E veiculos > 2.50 E tipo_acidente == "Engavetamento" | 963   | 18     | 1.869159     |

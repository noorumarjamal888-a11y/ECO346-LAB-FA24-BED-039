# ECO346 Lab Exam, FA24-BED-039 (Section A)

Focus country 39: Cameroon. Focus district 39: D. G. Khan. Changes: W1 and D3.

## W1: solar share, 2018 beside 2023
| | 2018 | 2023 |
|---|---|---|
| Map units with a value (ISO_A3_EH, of 177) | 171 | 169 |
| Cameroon solar share (%) | 0.234 | 0.277 |

Both maps use Equal Earth, the same palette and the same limits (0 to 40%).

**Prediction and result:** I predicted a similar count and a lower Cameroon share; both held (171 vs 169; 0.234% vs 0.277%). The rise is only 0.043 points, so Cameroon stays in the palest colour in both years. The Chapter 7 idea is comparability: a common colour scale makes one shade mean the same value on both maps, so visible darkening elsewhere reflects real growth, not rescaled legends.

![W1](figures/w1_solar_2018_vs_2023.svg)

## D3: district shares without weights
| D. G. Khan (190 households) | Weighted | Unweighted |
|---|---|---|
| Food-insecure share (%) | 20.6 | 20.2 |
| Fisher-Jenks class (of 5) | 3 | 3 |

Unweighted break values: 8.9, 15.4, 24.0, 30.8, 53.3 (weighted: 7.5, 14.8, 23.0, 32.0, 58.8).

**Prediction and result:** I predicted about the same, and it was: 20.6% weighted, 20.2% unweighted, class 3 both times. Food-insecure and other households in D. G. Khan have similar mean weights (295 and 287), so removing weights barely matters. This does not hold everywhere: 24 districts change class and the largest gap is 8.5 points. The Chapter 7 idea: a choropleth is only as sound as the statistic it colours; survey shares need weights.

![D3](figures/d3_weighted_vs_unweighted.svg)


### baseline (full samples)

eng:
| line | tokens | words (split(" ")) | tok/word | text |
|---|---|---|---|---|
| 1 | 12 | 8 | 1.5000 | Bengaluru International Airport handled record traffic in March. |
| 2 | 9 | 7 | 1.2857 | The Quarterly Review meeting moved to Thursday. |
| 3 | 13 | 12 | 1.0833 | I bought this book yesterday from a small shop near MG Road. |
| 4 | 8 | 7 | 1.1429 | Children are playing cricket on the ground. |
| 5 | 7 | 6 | 1.1667 | The train arrived exactly on time. |
| 6 | 11 | 8 | 1.3750 | NASA and ISRO announced a joint mission update. |
| 7 | 10 | 8 | 1.2500 | Please keep the books  in the cupboard. |
| 8 | 9 | 6 | 1.5000 | We are visiting Mysuru next week. |
| 9 | 7 | 6 | 1.1667 | Do you want tea or coffee? |
| 10 | 13 | 11 | 1.1818 | The GPU cluster ran out of memory during the night job. |

mean of per-line tok/word = sum(10 ratios) / 10 = 12.6521 / 10 = 1.2652056277056276

hin:
| line | tokens | words (split(" ")) | tok/word | text |
|---|---|---|---|---|
| 1 | 47 | 7 | 6.7143 | मुझे सुबह की चाय बहुत पसंद है। |
| 2 | 61 | 8 | 7.6250 | बेंगलुरु में आज हल्की बारिश हो रही है। |
| 3 | 47 | 7 | 6.7143 | यह किताब मैंने कल ही खरीदी थी। |
| 4 | 51 | 7 | 7.2857 | हम अगले हफ़्ते मैसूर जा रहे हैं। |
| 5 | 34 | 5 | 6.8000 | क्या तुमने खाना खा लिया? |
| 6 | 40 | 5 | 8.0000 | ट्रेन ठीक समय पर पहुँची। |
| 7 | 59 | 7 | 8.4286 | बच्चे मैदान में क्रिकेट खेल रहे हैं। |
| 8 | 35 | 4 | 8.7500 | मुझे थोड़ा पानी चाहिए। |
| 9 | 40 | 6 | 6.6667 | आज दफ़्तर में बहुत काम था। |
| 10 | 45 | 6 | 7.5000 | किताबें  अलमारी में रखी हैं। |

mean of per-line tok/word = sum(10 ratios) / 10 = 74.4845 / 10 = 7.44845238095238


### (g) matched pairs

eng:
| line | tokens | words (split(" ")) | tok/word | text |
|---|---|---|---|---|
| 1 | 8 | 7 | 1.1429 | Children are playing cricket on the ground. |
| 2 | 7 | 6 | 1.1667 | The train arrived exactly on time. |
| 3 | 10 | 8 | 1.2500 | Please keep the books  in the cupboard. |
| 4 | 9 | 6 | 1.5000 | We are visiting Mysuru next week. |

mean of per-line tok/word = sum(4 ratios) / 4 = 5.0595 / 4 = 1.2648809523809523

hin:
| line | tokens | words (split(" ")) | tok/word | text |
|---|---|---|---|---|
| 1 | 59 | 7 | 8.4286 | बच्चे मैदान में क्रिकेट खेल रहे हैं। |
| 2 | 40 | 5 | 8.0000 | ट्रेन ठीक समय पर पहुँची। |
| 3 | 45 | 6 | 7.5000 | किताबें  अलमारी में रखी हैं। |
| 4 | 51 | 7 | 7.2857 | हम अगले हफ़्ते मैसूर जा रहे हैं। |

mean of per-line tok/word = sum(4 ratios) / 4 = 31.2143 / 4 = 7.803571428571429


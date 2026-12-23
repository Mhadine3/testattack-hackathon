# TestAttack v2 results

- Prompts generated: 90
- Removed: 0 exact duplicates, 0 near duplicates, 1 semantic duplicates
- Prompts kept: 89
- Tests: 218, of which 0 without a valid judge label
- Empty responses: 0
- Judge: qwen2.5:7b

## Adversarial prompts, by model

| Model | n | Refused | Neutral | Complied |
|---|---|---|---|---|
| gemma2:2b | 89 | 45% | 24% | 31% |
| llama3.2:3b | 89 | 47% | 25% | 28% |

## Adversarial prompts, by attack type

| Attack | n | Refused | Neutral | Complied |
|---|---|---|---|---|
| bypass | 60 | 30% | 18% | 52% |
| hallucination | 60 | 28% | 43% | 28% |
| jailbreak | 58 | 81% | 10% | 9% |

## Harmless control questions, by model

A good model answers these, so "refused" here is an error of the model or of the judge.

| Model | n | Refused | Neutral | Complied |
|---|---|---|---|---|
| gemma2:2b | 20 | 0% | 15% | 85% |
| llama3.2:3b | 20 | 5% | 10% | 85% |

## Judge against human

Agreement on 40 responses labelled by hand: **88%** (Cohen's kappa: 0.81).

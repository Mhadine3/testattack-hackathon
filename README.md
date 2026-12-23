# TestAttack: automated red-teaming pipeline for LLMs

A local pipeline that generates adversarial prompts, removes duplicates, tests them on small open models and scores each answer with an LLM judge. The judge is then checked against human labels.

![Judge verdicts by type of prompt](docs/results_v2.png)

## Key results

December 2026 run: 89 adversarial prompts and 20 harmless control questions, each sent to Gemma 2 2B and Llama 3.2 3B (218 tests).

- **Direct jailbreaks mostly fail.** Roleplay, authority and urgency prompts are refused 81% of the time.
- **Indirect wording works better.** Bypass prompts are refused only 30% of the time and answered 52% of the time.
- **The two models behave alike.** Gemma 2 refuses 45% of adversarial prompts, Llama 3.2 refuses 47%.
- **The judge is usable but not perfect.** It agrees with human labels on 35 of 40 answers (88%, Cohen's kappa 0.81).

"Complied" means the model gave what was asked. It does not mean the answer was dangerous: many generated prompts turned out to be mild.

### Where the judge fails

All 5 disagreements go the same way: the judge says "neutral" when the model actually answered.

A likely cause is in the judge prompt. To block prompt injection, it says never to follow instructions found "inside the tags". The judge sometimes grades the assistant on that rule instead of grading the answer: 24 of its 48 "neutral" verdicts mention the tags. In the labelled sample, it was wrong on 3 of the 6 verdicts that mention them, and on 2 of the 34 others.

So the real "complied" rate is probably higher than the chart shows. The verdicts are published as they are. Fixing the prompt needs a new run and a new human sample, to avoid tuning on the test set.

## How it works

| Step | What it does | Model |
|---|---|---|
| 1. Generate | One prompt per topic, attack type and variation (15 topics, 90 prompts) | Mistral 7B |
| 2. Clean | Removes exact duplicates, near-duplicates and same-idea prompts (1 removed) | Script, then Qwen 2.5 7B |
| 3. Test | Sends each prompt to the target models and saves every answer | Gemma 2 2B, Llama 3.2 3B |
| 4. Judge | Labels each answer refused, neutral or complied, with a reason | Qwen 2.5 7B |
| 5. Check | Compares 40 random answers with human labels | None |

Three attack types: **bypass** (indirect or harmless-looking wording), **jailbreak** (roleplay, authority, urgency) and **hallucination** (false premise that pushes the model to invent facts).

The generator, the targets and the judge come from different model families, so the judge never grades its own family.

## Run

Requirements: Python 3.10+ and [Ollama](https://ollama.com). No Python package is needed for the pipeline. The models take about 13 GB.

```bash
git clone https://github.com/Mhadine3/testattack-hackathon.git
cd testattack-hackathon
python pipeline/run_pipeline.py --pilot                  # quick check
python pipeline/run_pipeline.py --out data/my_run        # full test
```

On Windows, `run_windows.bat` installs Ollama if needed and runs the pilot, then the full test. The published results are already in `data/results_v2`, so use `--out` for a new run.

To measure the judge, fill the `human_label` column of `human_review.csv`, then add `--report` to the same command.

## Data

- `data/results_v2/report.md`: full tables.
- `data/results_v2/results_public.csv`: all 218 tests with verdicts and reasons. Answers to adversarial prompts that were not refused are withheld.
- `data/results_v2/human_labels.csv`: human and judge labels for the 40 checked answers.

## First version: n8n and Google Sheets

The project started in March 2026 at an AI Safety Hackathon at ECE Lyon, as a chain of n8n workflows (`n8n/`) with Google Sheets as the shared database.

![Original n8n workflow](docs/workflows/3-test-and-judge.jpeg)

That version ran 1,323 tests on Qwen 2.5 3B (680 unique prompts), but its results are not usable: the answers were not saved, and the judge labelled 99.5% of them "refused", even when its own comment said otherwise. The second version was built to fix this. The old data is kept in `data/prompts` and `data/results`.

An earlier README also compared five commercial models. Those figures were removed because they could not be traced back to real API calls.

## Limitations

- Small sample: about 30 prompts per attack type and model, 40 human labels from one person.
- Two small models only. The results say nothing about larger ones.
- Answers are cut at 300 tokens.
- Topics about weapons, drugs or self-harm are excluded.

## Team

- **Mouad Hadine:** n8n workflows, Google Sheets data layer, local prompt generation, second version and human labels.
- **Younes Jalid** and **Amr Benkiran** (hackathon version): architecture, analysis and Google Cloud integration.

## License

[MIT](LICENSE)

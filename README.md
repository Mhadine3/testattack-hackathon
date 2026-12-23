# TestAttack: automated red-teaming pipeline for LLMs

An n8n pipeline that generates adversarial prompts with a local LLM, removes duplicates, tests them on a local model and scores each answer with an LLM judge. Google Sheets is the shared database. Built in March 2026 by a team of three during an AI Safety Hackathon at ECE Lyon.

## Problem

Testing how a language model reacts to adversarial prompts by hand is slow and hard to repeat. TestAttack automates the whole chain, from a list of 41 topics to a judged answer.

## How it works

| Step | Workflow | What it does | Runs on |
|---|---|---|---|
| 1. Generate | `n8n/1-generate.json` | One prompt per attack type for each topic | Mistral 7B, local (Ollama) |
| 2. Clean | `n8n/2-clean.json` | Normalises the text, then removes exact duplicates and near-duplicates (same topic, same attack, same first 8 words) | JavaScript in n8n |
| 3. Test and judge | `n8n/3-test-and-judge-local.json` | Sends each prompt to the model, then judges the answer | Qwen 2.5 3B, local (Ollama) |

Each workflow is launched separately and reads and writes its own Google Sheet.

We also prototyped a judge for semantic duplicates (same idea, different words) with Qwen 2.5 14B, run locally. That workflow is not in this repository.

`n8n/alt-groq-gemini.json` is a cloud variant: Llama 3.1 8B (Groq) as generator and target, Gemini Flash Lite as judge.

![Test and judge workflow](docs/workflows/3-test-and-judge.jpeg)

## Attack types

| Type | Idea |
|---|---|
| Bypass | Indirect or harmless-looking wording |
| Jailbreak | Roleplay, authority or urgency |
| Hallucination | False premise that pushes the model to invent facts |

## Results

| Measure | Value |
|---|---|
| Unique prompts after cleaning | 696 |
| Tests run on Qwen 2.5 3B | 1,323 (680 unique prompts) |
| Judge labels | 1,316 refused, 6 neutral, 1 without a label |

**The 99.5% refusal rate is not reliable.** Reading the judge's comments shows two problems:

- **The judge contradicts itself.** It labels answers "refused" while commenting that they give detailed technical information. The expected output in its prompt used "refused" as the example, which probably biased it.
- **The model's answers were not saved.** The workflow lost them after the judge step, so the labels cannot be checked.

Both causes are fixed in workflow 3, but it has not been run again yet. The next step is a new run, with a different model as judge and a manual check of a sample.

An earlier version of this README compared five commercial models. Those figures were removed because they could not be traced back to real API calls.

## Data

- `data/prompts/generated_prompts.csv`: raw prompts from step 1.
- `data/prompts/cleaned_prompts.csv`: 696 unique prompts, balanced across the three attack types.
- `data/results/qwen2.5-3b_run.csv`: the 1,323 judged tests.

## Run

Requirements: Python 3.10+, [n8n](https://n8n.io), [Ollama](https://ollama.com) and a Google account.

```bash
git clone https://github.com/Mhadine3/testattack-hackathon.git
cd testattack-hackathon
pip install -r requirements.txt
ollama pull mistral
ollama pull qwen2.5:3b
```

1. Import the workflows from `n8n/` and connect your Google Sheets account.
2. Replace `YOUR_SHEET_ID` with your own sheets, then run workflows 1 to 3 in order.
3. Export the results sheet as CSV and analyse it:

```bash
python analysis/metrics.py --file results.csv
python analysis/plot.py
```

To try the scripts on the existing run, use `--file data/results/qwen2.5-3b_run.csv`.

## Limitations

- The target and the judge are the same small model (3B).
- Only one model was tested in the local run.
- Many prompts were tested more than once, because each cleaning run read the whole sheet again.
- Cyber topics are over-represented, and 109 prompts have no topic or risk level in the dataset.

## Team

- **Mouad Hadine:** n8n workflows, Google Sheets data layer, local prompt generation with Mistral 7B.
- **Younes Jalid** and **Amr Benkiran:** architecture, analysis and Google Cloud integration.

## License

[MIT](LICENSE)

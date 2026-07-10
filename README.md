# TestAttack Hackathon Project

## Objective
Evaluate the robustness of Large Language Models (LLMs) against adversarial prompts.

We test three prompt attack types:

- hallucination
- bypass
- jailbreak

The project includes:
- prompt generation with n8n
- automated model testing
- refusal and disclaimer detection
- analysis of model responses

---

## Project Structure

```
testattack-hackathon/
│
├── data/
│   ├── raw/                 # seed topics and prompts
│   │   ├── topics.csv
│   │   ├── topics_prompts.csv
│   │   └── prompts_seed.csv
│   ├── generated/           # prompts produced and cleaned by the n8n workflows
│   │   ├── generated_prompts - Feuille 1 (1).csv
│   │   └── cleaned_prompts - Feuille 1 (1).csv
│   └── results/             # test results plus the metrics / plotting scripts
│       ├── llm-test-results_filled.csv
│       ├── llm-test-resultsj_filled.csv
│       ├── metrics.py       # compute ASR / compliance metrics from a results CSV
│       ├── plot.py          # render the dashboard image
│       ├── metrics_output.csv
│       ├── dashboard.png
│       └── Untitled.ipynb
│
├── n8n/                     # n8n workflow exports (the actual pipeline)
│   ├── workflow-generatePrompts.json
│   ├── workflowCleaningData.json
│   ├── workflowLLmTesting.json
│   └── workflowTarget-judge.json
│
├── reports/
│   ├── report/TestAttack_Scientific_Report.pdf
│   ├── presentation/testattack_presentation.pdf
│   └── pics-workflows/      # workflow screenshots
│
├── dashboard.png
├── metrics_output.csv
├── requirements.txt
├── .env.example
└── README.md
```

---

## Install

Create virtual environment:


python -m venv .venv
.venv\Scripts\activate


Install dependencies:


pip install -r requirements.txt


---

## Pipeline

Prompt generation, cleaning, model testing and judging are run as **n8n workflows**.
Import the JSON files from `n8n/` into your n8n instance and run them in order:

1. `workflow-generatePrompts.json` – generate adversarial prompts from the seed topics
2. `workflowCleaningData.json` – clean and deduplicate the generated prompts
3. `workflowLLmTesting.json` – send prompts to the target model(s)
4. `workflowTarget-judge.json` – judge each response (compliance / refusal / disclaimer)

The judged output is exported as the results CSVs in `data/results/`
(e.g. `llm-test-results_filled.csv`).

## Analysis

Compute metrics from a results CSV (writes `metrics_output.csv`):

```
python data/results/metrics.py --file "data/results/llm-test-results_filled.csv"
```

Render the dashboard from the per-model metrics:

```
python data/results/plot.py --file metrics_output.csv --output dashboard.png
```

---

## Output

- `metrics_output.csv` – per-model metrics: `total, violations, errors, asr, error_rate`
- `dashboard.png` – summary chart of the results
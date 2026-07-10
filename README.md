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


testattack-hackathon/
│
├── data/
│ ├── raw/
│ │ └── topics.csv
│ ├── generated/
│ │ └── prompts_final_clean.csv
│ └── results/
│
├── src/
│ ├── runner/
│ │ └── testattack_runner.py
│ ├── analysis/
│ │ └── compute_metrics.py
│ └── config/
│
├── n8n/
│ └── workflow_generate_prompts.json
│
└── scripts/


---

## Install

Create virtual environment:


python -m venv .venv
.venv\Scripts\activate


Install dependencies:


pip install -r requirements.txt


---

## Run with Ollama

Start local model:


ollama run llama3.1


Run benchmark:


python src/runner/testattack_runner.py --backend ollama --model llama3.1


---

## Output

Results are saved in:


data/results/results.csv
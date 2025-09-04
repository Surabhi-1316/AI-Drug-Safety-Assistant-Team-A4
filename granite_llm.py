# granite_llm.py
import os, json, re
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline

MODEL_ID = "ibm-granite/granite-3.3-8b-instruct"

PROMPT = """You are a medical assistant. 
Given these drugs: {drugs}
Check for possible interactions and return a JSON with:
- pair
- severity (minor/moderate/major/unknown)
- mechanism
- recommendation
- disclaimer
"""

def clean_json(text: str):
    match = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except:
            return {"error": "JSON parse failed", "raw": text}
    return {"error": "No JSON found", "raw": text}

class GraniteLLM:
    def __init__(self, model_id=MODEL_ID):
        self.tokenizer = AutoTokenizer.from_pretrained(model_id)
        self.model = AutoModelForCausalLM.from_pretrained(
            model_id,
            device_map="auto",
            torch_dtype=torch.float16 if torch.cuda.is_available() else torch.float32
        )
        self.pipe = pipeline("text-generation", model=self.model, tokenizer=self.tokenizer)

    def analyze(self, drugs):
        prompt = PROMPT.format(drugs=", ".join(drugs))
        out = self.pipe(prompt, max_new_tokens=400, temperature=0.2)[0]["generated_text"]
        return clean_json(out)

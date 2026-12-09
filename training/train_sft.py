import json

INPUT_FILE = "../Data_NER/alpaca_dataset1.json"
OUTPUT_FILE = "sft_dataset.jsonl"

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    alpaca_data = json.load(file)

sft_data = []

for example in alpaca_data:

    instruction = example["instruction"].strip()
    input_text = example.get("input", "").strip()
    output = example["output"].strip()

    if not instruction or not output:
        continue

    prompt = f"""### Instruction:
{instruction}

### Input:
{input_text}

### Response:
"""

    sft_data.append({
        "prompt": prompt,
        "completion": output
    })


with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

    for example in sft_data:

        file.write(
            json.dumps(example, ensure_ascii=False) + "\n"
        )

print("Conversion completed!")
print("Total examples:", len(sft_data))
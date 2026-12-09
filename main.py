print("!!!!!!!!!!! Docker Running !!!!!!!!!!!! ")

import os
import json
import re
import torch
import fitz

from PIL import Image
from transformers import (
    Qwen2_5_VLForConditionalGeneration,
    AutoProcessor,
    BitsAndBytesConfig
)
from qwen_vl_utils import process_vision_info


# =====================================================
# 1. CONFIGURATION
# =====================================================

MODEL_NAME = "Qwen/Qwen2.5-VL-7B-Instruct"

PDF_PATH = "sample1.pdf"

OUTPUT_PATH = "document_extraction.json"

BATCH_SIZE = 2
PDF_DPI = 130
MAX_NEW_TOKENS = 5000

# Limit image resolution to help manage GPU memory.
MIN_PIXELS = 256 * 28 * 28
MAX_PIXELS = 768 * 28 * 28


# =====================================================
# 2. LOAD MODEL IN 4-BIT
# =====================================================

if not torch.cuda.is_available():
    raise RuntimeError(
        "CUDA GPU not detected. This script expects an NVIDIA GPU."
    )

print("Loading Qwen2.5-VL model...")

quantization_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16,
    bnb_4bit_use_double_quant=True
)

model = Qwen2_5_VLForConditionalGeneration.from_pretrained(
    MODEL_NAME,
    quantization_config=quantization_config,
    device_map="auto",
    torch_dtype=torch.float16
)

processor = AutoProcessor.from_pretrained(
    MODEL_NAME,
    min_pixels=MIN_PIXELS,
    max_pixels=MAX_PIXELS
)

model.eval()

print("Model loaded successfully!")


# =====================================================
# 3. CONVERT MULTI-PAGE PDF INTO IMAGES
# =====================================================

def pdf_to_images(pdf_path, dpi=130):

    if not os.path.exists(pdf_path):
        raise FileNotFoundError(pdf_path)

    pdf = fitz.open(pdf_path)

    pages = []

    for page_index, page in enumerate(pdf):

        pix = page.get_pixmap(
            dpi=dpi,
            alpha=False
        )

        image = Image.frombytes(
            "RGB",
            [pix.width, pix.height],
            pix.samples
        )

        pages.append({
            "page_number": page_index + 1,
            "image": image
        })

    pdf.close()

    return pages


# =====================================================
# 4. JSON EXTRACTION FROM MODEL RESPONSE
# =====================================================

def parse_json_response(response):

    # Remove optional Markdown code fences.
    response = re.sub(
        r"```(?:json)?",
        "",
        response
    ).replace("```", "").strip()

    start = response.find("{")
    end = response.rfind("}")

    if start == -1 or end == -1:
        raise ValueError(
            "No JSON object found in model response."
        )

    json_text = response[start:end + 1]

    try:
        return json.loads(json_text)

    except json.JSONDecodeError as e:
        print("\n========== JSON PARSING ERROR ==========")
        print("Error:", e)
        print("Line:", e.lineno)
        print("Column:", e.colno)

        lines = json_text.splitlines()

        start = max(0, e.lineno - 5)
        end = min(len(lines), e.lineno + 4)

        print("\nProblematic JSON:")
        for i in range(start, end):
            print(f"{i+1}: {lines[i]}")

        with open("consolidation_raw_response.txt", "w") as f:
            f.write(json_text)

        raise


# =====================================================
# 5. DEFINE EXTRACTION INSTRUCTIONS
# =====================================================

EXTRACTION_PROMPT = """
You are an advanced Generative Information Extraction system.

Your task is to understand the supplied document pages
and extract meaningful structured information from them.

The document can belong to ANY domain, including:

- Business
- Government
- Legal
- Healthcare
- Education
- Research
- Finance
- Technology
- Engineering
- Science
- General communication
- Any other domain

Do not assume the document belongs to a particular domain.

--------------------------------------------------
A. ENTITY EXTRACTION
--------------------------------------------------

Identify all meaningful entities mentioned in the document.

Entity categories may include, but are not limited to:

- PERSON
- ORGANIZATION
- COMPANY
- DEPARTMENT
- LOCATION
- ADDRESS
- DATE
- TIME
- EVENT
- PRODUCT
- SERVICE
- TECHNOLOGY
- SOFTWARE
- HARDWARE
- DOCUMENT
- LAW
- POLICY
- CONTRACT
- PROJECT
- MONEY
- QUANTITY
- PERCENTAGE
- IDENTIFIER
- CONCEPT
- OTHER

IMPORTANT:

1. These categories are suggestions, not restrictions.
2. If an entity does not fit an existing category,
   create an appropriate domain-specific entity type.
3. Identify entities based on their actual context.
4. Preserve original entity names as written.
5. Extract important entities, not every ordinary word.
6. Avoid duplicate entities.

--------------------------------------------------
B. ENTITY PROPERTIES
--------------------------------------------------

For every identified entity, extract its relevant
properties and attributes.

Examples:

Person:
- name
- designation
- age
- role
- organization

Organization:
- name
- organization_type
- location
- industry

Product:
- name
- category
- manufacturer
- version
- price

Project:
- name
- start_date
- end_date
- status
- owner

Document:
- title
- document_type
- author
- creation_date

IMPORTANT:

These are only examples.

Generate properties dynamically according to the
entity type and information available in the document.

Only include information explicitly supported
by the document.

Do not create empty or speculative properties.

--------------------------------------------------
C. RELATIONSHIP EXTRACTION
--------------------------------------------------

Identify meaningful relationships between entities.

Examples include:

- WORKS_FOR
- LOCATED_IN
- PART_OF
- OWNS
- MANAGES
- CREATED_BY
- DEVELOPED_BY
- PARTICIPATED_IN
- ASSOCIATED_WITH
- REPORTS_TO
- APPOINTED_AS
- SIGNED_BY
- REFERENCES
- DEPENDS_ON
- PRODUCED_BY
- OCCURRED_ON
- HAS_ROLE
- BELONGS_TO

IMPORTANT:

1. Relationships are not restricted to this list.
2. Generate appropriate relationship types dynamically.
3. Preserve the actual meaning of the relationship.
4. Identify subject and object correctly.
5. Extract relationships only when supported by evidence.
6. Avoid duplicate relationships.

--------------------------------------------------
D. CONTEXT AND REFERENCE RESOLUTION
--------------------------------------------------

1. Understand the context of the document.
2. Resolve references such as "he", "she", "they",
   "it", "the company", or "the organization"
   when the referenced entity is clear.
3. Connect information appearing across different pages.
4. Do not merge entities simply because their names
   are similar.
5. Distinguish explicit facts from uncertain inferences.
6. Do not use external knowledge.
7. Do not invent missing information.

--------------------------------------------------
E. DOCUMENT UNDERSTANDING
--------------------------------------------------

Extract information from:

- Ordinary paragraphs
- Tables
- Headers and footers
- Lists
- Forms
- Charts
- Diagrams
- Scanned text
- Captions

Pay attention to information distributed across
multiple pages.

--------------------------------------------------
F. EVIDENCE AND TRACEABILITY
--------------------------------------------------

For every entity and relationship:

1. Include the source page number.
2. Include a short supporting evidence passage.
3. Preserve the original wording wherever possible.
4. Only extract information supported by the document.

--------------------------------------------------
G. OUTPUT FORMAT
--------------------------------------------------

Return VALID JSON ONLY.

Use exactly this structure:

{
    "entities": [
        {
            "id": "E1",
            "text": "Example entity",
            "type": "ORGANIZATION",
            "properties": {
                "organization_type": "Company"
            },
            "source_pages": [1],
            "evidence": [
                "Supporting text from the document."
            ]
        }
    ],

    "relations": [
        {
            "subject_id": "E1",
            "subject": "Example entity",
            "relation": "LOCATED_IN",
            "object_id": "E2",
            "object": "Example location",
            "source_pages": [1],
            "evidence": "Supporting relationship evidence."
        }
    ]
}

If no entities or relationships are found,
return empty arrays.

Do not include explanations outside the JSON.
"""


# =====================================================
# 6. PROCESS A BATCH OF PDF PAGES
# =====================================================

def extract_from_pages(page_batch):

    content = []

    # 1. Prepare document pages (text + images)
    for page in page_batch:

        content.append({
            "type": "text",
            "text": f"DOCUMENT PAGE NUMBER: {page['page_number']}"
        })

        content.append({
            "type": "image",
            "image": page["image"]
        })

    # 2. Add extraction instructions
    content.append({
        "type": "text",
        "text": EXTRACTION_PROMPT
    })

    messages = [
        {
            "role": "user",
            "content": content
        }
    ]

    # 3. Prepare multimodal input
    text = processor.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    image_inputs, video_inputs = process_vision_info(messages)

    inputs = processor(
        text=[text],
        images=image_inputs,
        videos=video_inputs,
        padding=True,
        return_tensors="pt"
    ).to(model.device)

    # 4. Run model inference
    with torch.inference_mode():

        generated_ids = model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False
        )

    # 5. Calculate generation statistics
    input_tokens = inputs.input_ids.shape[-1]

    generated_tokens = (
        generated_ids.shape[-1] - input_tokens
    )

    print("\n========== PAGE EXTRACTION DIAGNOSTICS ==========")
    print("Input tokens:", input_tokens)
    print("Generated tokens:", generated_tokens)
    print("Maximum output tokens:", MAX_NEW_TOKENS)

    if generated_tokens >= MAX_NEW_TOKENS:
        print("WARNING: Possible output truncation!")
    else:
        print("Generation finished before reaching token limit.")

    # 6. Remove original input tokens
    generated_ids_trimmed = [
        output_ids[len(input_ids):]
        for input_ids, output_ids in zip(
            inputs.input_ids,
            generated_ids
        )
    ]

    # 7. Decode generated response
    response = processor.batch_decode(
        generated_ids_trimmed,
        skip_special_tokens=True,
        clean_up_tokenization_spaces=False
    )[0]

    # 8. Return extracted information
    return response



# =====================================================
# 7. CONSOLIDATE RESULTS ACROSS PDF PAGES
# =====================================================

def consolidate_results(batch_results):

    prompt = f"""
You are an advanced document information consolidation system.

You are given structured information extracted from
multiple page batches of the SAME document.

Your task is to create one unified representation
of the entire document.

IMPORTANT TASKS:

1. Merge duplicate entities across page batches.

2. Assign unique entity IDs.

3. Preserve original entity names.

4. Merge entity properties when supported by evidence.

5. Preserve all source page numbers.

6. Combine evidence from multiple pages.

7. Identify relationships across different pages.

8. Merge duplicate relationships.

9. Resolve references across pages when unambiguous.

10. Preserve dynamically generated entity types.

11. Preserve dynamically generated relationship types.

12. Do not force entities into predefined categories.

13. Do not merge entities simply because their names
    are similar.

14. Do not invent missing information.

15. Do not use external knowledge.

16. Remove unsupported or uncertain relationships.

17. Ensure every relationship references the correct
    subject and object entity IDs.

Return VALID JSON ONLY.

Use exactly this structure:

{{
    "entities": [
        {{
            "id": "E1",
            "text": "Entity name",
            "type": "ENTITY_TYPE",
            "properties": {{}},
            "source_pages": [1, 2],
            "evidence": [
                "Supporting evidence."
            ]
        }}
    ],

    "relations": [
        {{
            "subject_id": "E1",
            "subject": "Entity name",
            "relation": "RELATION_TYPE",
            "object_id": "E2",
            "object": "Related entity",
            "source_pages": [1, 2],
            "evidence": "Supporting evidence."
        }}
    ]
}}

EXTRACTION RESULTS:

{json.dumps(batch_results, ensure_ascii=False)}
"""

    messages = [
        {
            "role": "user",
            "content": prompt
        }
    ]

    text = processor.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = processor(
        text=[text],
        padding=True,
        return_tensors="pt"
    ).to(model.device)

    MAX_CONSOLIDATION_TOKENS = 8000

    with torch.inference_mode():

        generated_ids = model.generate(
            **inputs,
            max_new_tokens=MAX_CONSOLIDATION_TOKENS,
            do_sample=False
        )

    # Calculate generated tokens
    generated_tokens = (
        generated_ids.shape[-1] - inputs.input_ids.shape[-1]
    )

    print("Generated tokens:", generated_tokens)
    print("Maximum allowed:", MAX_CONSOLIDATION_TOKENS)

    if generated_tokens >= MAX_CONSOLIDATION_TOKENS:
        print("WARNING: Possible output truncation!")

    # Remove original prompt tokens
    generated_ids_trimmed = [
        output_ids[len(input_ids):]
        for input_ids, output_ids in zip(
            inputs.input_ids,
            generated_ids
        )
    ]

    # Decode only generated response
    response = processor.batch_decode(
        generated_ids_trimmed,
        skip_special_tokens=True
    )[0]

    return response


# =====================================================
# 8. MAIN PIPELINE
# =====================================================

def main():

    print("\nReading PDF...")

    pages = pdf_to_images(
        PDF_PATH,
        dpi=PDF_DPI
    )

    print("Total pages:", len(pages))

    batch_results = []

    # Process pages in batches.
    for i in range(0, len(pages), BATCH_SIZE):

        page_batch = pages[i:i + BATCH_SIZE]

        page_numbers = [
            page["page_number"]
            for page in page_batch
        ]

        print(
            f"\nProcessing pages: {page_numbers}"
        )

        try:

            raw_response = extract_from_pages(
                page_batch
            )

            parsed_result = parse_json_response(
                raw_response
            )

            batch_results.append({
                "pages": page_numbers,
                "result": parsed_result
            })

            print(
                "Entities extracted:",
                len(parsed_result.get("entities", []))
            )

            print(
                "Relations extracted:",
                len(parsed_result.get("relations", []))
            )

        except Exception as error:

            print(
                f"Error processing pages {page_numbers}:",
                error
            )

            # Preserve failed batch information.
            batch_results.append({
                "pages": page_numbers,
                "error": str(error)
            })

    # Save intermediate results.
    intermediate_path = "document_intermediate_results.json"

    with open(
        intermediate_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            batch_results,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nIntermediate results saved.")

    # Consolidate successful batches.
    successful_results = [
        item["result"]
        for item in batch_results
        if "result" in item
    ]

    if not successful_results:
        raise RuntimeError(
            "No batches were successfully processed."
        )

    print("\nConsolidating document information...")

    final_response = consolidate_results(
        successful_results
    )

    final_result = parse_json_response(
        final_response
    )

    # Save final JSON.
    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            final_result,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\n========== FINAL RESULTS ==========")

    print(
        "Total entities:",
        len(final_result.get("entities", []))
    )

    print(
        "Total relations:",
        len(final_result.get("relations", []))
    )

    print("\nSaved to:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
# # https://www.orfonline.org/expert-speak/artificial-intelligence-and-india-s-national-security
# # https://timesofindia.indiatimes.com/world/us/the-ai-talent-war-china-is-the-factory-america-the-magnet-india-an-also-ran/articleshow/136078837.cms
# # https://automatedresearch.org/news/a-summary-of-recent-developments-and-investments-by-the-indian-government-in-artificial-intelligence-for-defence/
# import json
# import ollama
# import trafilatura

# from pydantic import BaseModel
# from typing import List

# class VerificationResult(BaseModel):
#     verdict: str
#     evidence: str
#     reason: str

# # --------------------------------
# # 1. Configuration
# # --------------------------------

# MODEL_NAME = "llama3.2"

# ARTICLE_URL = input("Enter article URL: ")

# OUTPUT_FILE = "alpaca_dataset.json2"


# # --------------------------------
# # 2. Define output schema
# # --------------------------------

# class AlpacaExample(BaseModel):
#     instruction: str
#     input: str
#     output: str
#     text: str


# class Dataset(BaseModel):
#     examples: List[AlpacaExample]

# def verify_example(example, article_text):

#     prompt = f"""
# You are a strict dataset quality evaluator.

# Your task is to verify whether the generated answer
# is supported by the original article.

# ORIGINAL ARTICLE:
# {article_text}

# GENERATED EXAMPLE:

# Instruction:
# {example.instruction}

# Input:
# {example.input}

# Output:
# {example.output}

# Verification rules:

# 1. Check whether the output correctly answers the instruction.
# 2. Check whether the answer is supported by the original article.
# 3. Do not use your pretrained knowledge.
# 4. Do not assume facts that are not explicitly supported.
# 5. If the answer is only partially supported,
#    classify it as PARTIALLY_SUPPORTED.
# 6. If the answer is incorrect or unsupported,
#    classify it as UNSUPPORTED.
# 7. Provide exact supporting text copied from the article.
# 8. If no supporting evidence exists, return an empty evidence field.

# Return one of these verdicts:

# SUPPORTED
# PARTIALLY_SUPPORTED
# UNSUPPORTED
# """

#     response = ollama.chat(
#         model=MODEL_NAME,
#         messages=[
#             {
#                 "role": "user",
#                 "content": prompt
#             }
#         ],
#         format=VerificationResult.model_json_schema(),
#         options={
#             "temperature": 0
#         }
#     )

#     result = VerificationResult.model_validate_json(
#         response["message"]["content"]
#     )

#     return result

# # --------------------------------
# # 3. Scrape article
# # --------------------------------

# def scrape_article(url):

#     print("\nScraping article...")

#     downloaded = trafilatura.fetch_url(url)

#     if downloaded is None:
#         raise ValueError("Unable to download the article.")

#     article_text = trafilatura.extract(downloaded)

#     if not article_text:
#         raise ValueError("Unable to extract article text.")

#     print("Article extracted successfully.")

#     return article_text


# # --------------------------------
# # 4. Divide article into chunks
# # --------------------------------

# def chunk_text(text, max_chars=3000):

#     paragraphs = text.split("\n")

#     chunks = []
#     current_chunk = ""

#     for paragraph in paragraphs:

#         paragraph = paragraph.strip()

#         if not paragraph:
#             continue

#         if len(current_chunk) + len(paragraph) > max_chars:

#             if current_chunk:
#                 chunks.append(current_chunk)

#             current_chunk = paragraph

#         else:

#             current_chunk += "\n" + paragraph

#     if current_chunk:
#         chunks.append(current_chunk)

#     return chunks


# # --------------------------------
# # 5. Generate Alpaca examples
# # --------------------------------

# def generate_examples(article_chunk):

#     prompt = f"""
# You are an expert dataset creator.

# Your task is to convert the following article text
# into high-quality instruction-following training examples.

# Generate 5 to 10 diverse examples.

# Each example must contain:

# 1. instruction: A question or task.
# 2. input: Additional context required to answer.
# 3. output: The correct answer.
# 4. text: The exact supporting passage copied from the article.

# Requirements:

# - Generate factual questions and answers.
# - Include definitions, explanations and factual questions.
# - Include entity identification questions where relevant.
# - Generate different types of instructions.
# - Do not introduce information absent from the article.
# - Do not invent facts.
# - Keep the text field grounded in the original article.
# - Use an empty string for input if additional context is unnecessary.
# - Return valid JSON matching the provided schema.

# ARTICLE TEXT:

# {article_chunk}
# """

#     response = ollama.chat(
#         model=MODEL_NAME,
#         messages=[
#             {
#                 "role": "user",
#                 "content": prompt
#             }
#         ],
#         format=Dataset.model_json_schema()
#     )

#     result = response["message"]["content"]

#     dataset = Dataset.model_validate_json(result)

#     return dataset.examples


# # --------------------------------
# # 6. Complete pipeline
# # --------------------------------

# def main():

#     accepted = []
#     needs_review = []
#     rejected = []

#     article_text = scrape_article(ARTICLE_URL)

#     chunks = chunk_text(article_text)

#     print(f"\nTotal chunks: {len(chunks)}")

#     all_examples = []

#     for index, chunk in enumerate(chunks):

#         print(f"\nProcessing chunk {index + 1}/{len(chunks)}")

#         try:

#             examples = generate_examples(chunk)

#             for example in examples:
            
#                 verification = verify_example(example, chunk)

#                 print(
#                     f"Verification: {verification.verdict}"
#                 )

#                 if verification.verdict == "SUPPORTED":
                
#                     # Check that evidence is actually present in the original article.
#                     if verification.evidence in chunk:
                    
#                         all_examples.append(example)

#                         print("Accepted:", example.instruction)

#                     else:
                    
#                         print("Rejected: Evidence not found in article.")

#                 elif verification.verdict == "PARTIALLY_SUPPORTED":
                
#                     print("Needs manual review:", example.instruction)

#                 else:
                
#                     print("Rejected:", example.instruction)

#             print(f"Generated {len(examples)} examples.")

#         except Exception as error:

#             print(f"Error processing chunk {index + 1}: {error}")

#     # Save final dataset

#     final_dataset = [
#         example.model_dump()
#         for example in all_examples
#     ]

#     with open(OUTPUT_FILE, "w", encoding="utf-8") as file:

#         json.dump(
#             final_dataset,
#             file,
#             indent=4,
#             ensure_ascii=False
#         )

#     print("\nDataset generation completed!")

#     print(f"Total examples: {len(final_dataset)}")

#     print(f"Saved to: {OUTPUT_FILE}")

#     for filename, data in [
#     ("accepted.json", accepted),
#     ("needs_review.json", needs_review),
#     ("rejected.json", rejected)
#         ]:

#         with open(filename, "w", encoding="utf-8") as file:

#             json.dump(data, file, indent=4, ensure_ascii=False)


# if __name__ == "__main__":
#     main()

import json
import ollama
import trafilatura

from pydantic import BaseModel
from typing import List


# --------------------------------
# 1. Configuration
# --------------------------------

MODEL_NAME = "llama3.2"

INPUT_FILE = "article_urls.json"

OUTPUT_FILE = "combined_alpaca_dataset.json"

ACCEPTED_FILE = "accepted.json"
REVIEW_FILE = "needs_review.json"
REJECTED_FILE = "rejected.json"


# --------------------------------
# 2. Define output schemas
# --------------------------------

class AlpacaExample(BaseModel):
    instruction: str
    input: str
    output: str
    text: str


class Dataset(BaseModel):
    examples: List[AlpacaExample]


class VerificationResult(BaseModel):
    verdict: str
    evidence: str
    reason: str


# --------------------------------
# 3. Load article URLs
# --------------------------------

def load_article_urls():

    with open(INPUT_FILE, "r", encoding="utf-8") as file:
        articles = json.load(file)

    if not isinstance(articles, list):
        raise ValueError("article_url.json must contain a JSON list.")

    urls = []

    for article in articles:

        url = article.get("url")

        if url and url not in urls:
            urls.append(url)

    print("Total unique article URLs:", len(urls))

    return urls


# --------------------------------
# 4. Scrape article
# --------------------------------

def scrape_article(url):

    print("\nScraping:", url)

    downloaded = trafilatura.fetch_url(url)

    if downloaded is None:
        raise ValueError("Unable to download article.")

    article_text = trafilatura.extract(downloaded)

    if not article_text:
        raise ValueError("Unable to extract article text.")

    print("Article extracted successfully.")

    return article_text


# --------------------------------
# 5. Divide article into chunks
# --------------------------------

def chunk_text(text, max_chars=3000):

    paragraphs = text.split("\n")

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        paragraph = paragraph.strip()

        if not paragraph:
            continue

        if len(current_chunk) + len(paragraph) > max_chars:

            if current_chunk:
                chunks.append(current_chunk)

            current_chunk = paragraph

        else:

            if current_chunk:
                current_chunk += "\n" + paragraph
            else:
                current_chunk = paragraph

    if current_chunk:
        chunks.append(current_chunk)

    return chunks


# --------------------------------
# 6. Generate Alpaca examples
# --------------------------------

def generate_examples(article_chunk):

    prompt = f"""
You are an expert dataset creator.

Convert the following article text into 5 to 10
high-quality instruction-following training examples.

Each example must contain:

1. instruction: A question or task.
2. input: Additional context required to answer.
3. output: The correct answer.
4. text: An exact supporting passage copied from the article.

Requirements:

- Generate factual questions and answers.
- Include definitions, explanations and factual questions.
- Include entity identification questions where relevant.
- Generate diverse instructions.
- Do not introduce information absent from the article.
- Do not invent facts.
- The text field must contain exact supporting text.
- Use an empty string for input if additional context is unnecessary.

ARTICLE TEXT:

{article_chunk}
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        format=Dataset.model_json_schema(),
        options={
            "temperature": 0
        }
    )

    result = response["message"]["content"]

    dataset = Dataset.model_validate_json(result)

    return dataset.examples


# --------------------------------
# 7. Verify generated examples
# --------------------------------

def verify_example(example, article_chunk):

    prompt = f"""
You are a strict dataset quality evaluator.

Verify whether the generated answer is supported
by the original article passage.

ORIGINAL ARTICLE PASSAGE:

{article_chunk}

GENERATED EXAMPLE:

Instruction:
{example.instruction}

Input:
{example.input}

Output:
{example.output}

Verification rules:

1. Check whether the output correctly answers the instruction.
2. Check whether the answer is supported by the passage.
3. Do not use pretrained knowledge.
4. Do not assume facts that are not explicitly supported.
5. If partially supported, return PARTIALLY_SUPPORTED.
6. If incorrect or unsupported, return UNSUPPORTED.
7. Provide exact supporting text copied from the passage.
8. If no supporting evidence exists, return empty evidence.

Return one verdict:

SUPPORTED
PARTIALLY_SUPPORTED
UNSUPPORTED
"""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        format=VerificationResult.model_json_schema(),
        options={
            "temperature": 0
        }
    )

    result = VerificationResult.model_validate_json(
        response["message"]["content"]
    )

    return result


# --------------------------------
# 8. Save JSON files
# --------------------------------

def save_json(filename, data):

    with open(filename, "w", encoding="utf-8") as file:

        json.dump(
            data,
            file,
            indent=4,
            ensure_ascii=False
        )


# --------------------------------
# 9. Complete pipeline
# --------------------------------

def main():

    accepted = []
    needs_review = []
    rejected = []

    article_urls = load_article_urls()

    total_articles = len(article_urls)

    for article_index, url in enumerate(article_urls, start=1):

        print("\n" + "=" * 60)

        print(f"ARTICLE {article_index}/{total_articles}")

        print(url)

        print("=" * 60)

        try:

            # Scrape article
            article_text = scrape_article(url)

            # Divide article into chunks
            chunks = chunk_text(article_text)

            print("Total chunks:", len(chunks))

            for chunk_index, chunk in enumerate(chunks, start=1):

                print(
                    f"\nProcessing chunk {chunk_index}/{len(chunks)}"
                )

                try:

                    # Generate examples
                    examples = generate_examples(chunk)

                    print("Generated examples:", len(examples))

                    for example in examples:

                        # Verify each example
                        verification = verify_example(example, chunk)

                        verdict = verification.verdict.upper().strip()

                        print("Verification:", verdict)

                        record = {
                            **example.model_dump(),
                            "source_url": url,
                            "verification_reason": verification.reason
                        }

                        if verdict == "SUPPORTED":

                            evidence = verification.evidence.strip()

                            # Evidence must be non-empty
                            # and must exist in the original passage.

                            if evidence and evidence in chunk:

                                accepted.append(
                                    example.model_dump()
                                )

                                print(
                                    "Accepted:",
                                    example.instruction
                                )

                            else:

                                rejected.append(record)

                                print(
                                    "Rejected: Evidence missing or not found."
                                )

                        elif verdict == "PARTIALLY_SUPPORTED":

                            needs_review.append(record)

                            print(
                                "Needs review:",
                                example.instruction
                            )

                        else:

                            rejected.append(record)

                            print(
                                "Rejected:",
                                example.instruction
                            )

                except Exception as error:

                    print(
                        f"Error processing chunk {chunk_index}: {error}"
                    )

        except Exception as error:

            print("Article processing failed:", error)

        # Save progress after every article
        save_json(OUTPUT_FILE, accepted)

        save_json(ACCEPTED_FILE, accepted)

        save_json(REVIEW_FILE, needs_review)

        save_json(REJECTED_FILE, rejected)

        print("\nCurrent progress:")

        print("Accepted:", len(accepted))

        print("Needs review:", len(needs_review))

        print("Rejected:", len(rejected))


    # --------------------------------
    # 10. Final results
    # --------------------------------

    print("\n" + "=" * 60)

    print("DATASET GENERATION COMPLETED")

    print("=" * 60)

    print("Total articles:", total_articles)

    print("Accepted examples:", len(accepted))

    print("Needs review:", len(needs_review))

    print("Rejected examples:", len(rejected))

    print("\nFinal dataset saved to:", OUTPUT_FILE)


# --------------------------------
# 11. Run program
# --------------------------------

if __name__ == "__main__":

    main()

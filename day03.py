"""Compare the same three prompts on two Groq models and local Llama."""
import argparse
import json
from pathlib import Path
from statistics import mean
from time import perf_counter

from studybuddy.llm import LOCAL_MODEL, MODEL, get_llm

MODELS = [("groq", "openai/gpt-oss-120b"), ("groq", MODEL), ("ollama", LOCAL_MODEL)]
PROMPTS = [
    "Explain Generative AI in three simple lines.",
    "Explain the difference between Machine Learning and Deep Learning with real-world examples.",
    "Explain Retrieval-Augmented Generation (RAG) using a cricket analogy.",
]
SYSTEM = "Teach a beginner. Be accurate and concise. Use at most 100 words."
TEMP = 0.3
ROOT = Path(__file__).resolve().parent
CACHE = ROOT / "day03-results.json"


def save(rows):
    temp = CACHE.with_suffix(".json.tmp")
    temp.write_text(json.dumps(rows, indent=2, ensure_ascii=False), encoding="utf-8")
    temp.replace(CACHE)


def collect():
    """Keep successful calls if a network interruption stops the experiment."""
    rows = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else []
    for provider, name in MODELS:
        llm = None
        for number, prompt in enumerate(PROMPTS, 1):
            settings = dict(provider=provider, model=name, question=prompt,
                            system=SYSTEM, temperature=TEMP)
            if any(settings.items() <= row.items() for row in rows):
                continue
            print(f"{name} | Q{number} ... ", end="", flush=True)
            try:
                if llm is None:
                    llm = get_llm(TEMP, provider=provider, model=name)
                start = perf_counter()
                reply = llm.invoke([("system", SYSTEM), ("human", prompt)])
                elapsed = perf_counter() - start
                answer = reply.content.strip()
                if not answer or reply.response_metadata.get("finish_reason") == "length":
                    print("Empty or truncated answer. Check the token limit.")
                    continue
            except Exception as error:
                # Provider errors can include credentials. Show only the type and status.
                status = getattr(error, "status_code", "")
                print(f"{type(error).__name__} {status}")
                print("Check Ollama and run ollama list." if provider == "ollama"
                      else "Check your Groq connection, API key and usage limits.")
                break
            rows.append(dict(**settings, seconds=elapsed, answer=answer, score=None))
            save(rows)
            print(f"{elapsed:.2f} s")
    return rows


def current(rows):
    return [r for provider, name in MODELS for question in PROMPTS for r in rows
            if (r["provider"], r["model"], r["question"], r["system"], r["temperature"])
            == (provider, name, question, SYSTEM, TEMP)]


def rate(rows, review=False):
    print("\nScore each reply from 1 to 5 for accuracy, clarity and following the prompt.")
    print("1 = misleading | 3 = useful with gaps | 5 = accurate and easy to understand")
    for row in current(rows):
        if row["score"] is not None and not review:
            continue
        print(f"\n{row['model']} | {row['seconds']:.2f} s\n{row['question']}\n{row['answer']}")
        while True:
            value = input("Quality (1-5): ").strip()
            if value in {"1", "2", "3", "4", "5"}:
                row["score"] = int(value)
                save(rows)
                break


def table(rows):
    lines = ["| Model | Q1 | Q2 | Q3 | Avg. time | Avg. score |",
             "| :--- | ---: | ---: | ---: | ---: | ---: |"]
    for provider, name in MODELS:
        group = [r for r in current(rows) if r["model"] == name]
        if len(group) != len(PROMPTS) or any(r["score"] is None for r in group):
            raise ValueError("Complete the responses and ratings before exporting.")
        cells = [f"{r['seconds']:.2f}s · {r['score']}/5" for r in group]
        avg_time = mean(r["seconds"] for r in group)
        avg_rating = mean(r["score"] for r in group)
        lines.append(f"| {name.split('/')[-1]} ({provider}) | " + " | ".join(cells)
                     + f" | {avg_time:.2f}s | {avg_rating:.2f}/5 |")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--collect", action="store_true", help="Save answers without scoring.")
    parser.add_argument("--review", action="store_true", help="Revisit all nine ratings.")
    args = parser.parse_args()
    rows = collect()
    completed = len(current(rows))
    print(f"{completed}/{len(MODELS) * len(PROMPTS)} answers saved locally.")
    if completed != len(MODELS) * len(PROMPTS):
        raise SystemExit("Re-run after resolving the error. Saved answers will be reused.")
    if args.collect:
        return
    rate(rows, args.review)
    result = table(rows)
    print("\n" + result)
    notes = ROOT / "daily" / "day03.md"
    before, start, rest = notes.read_text(encoding="utf-8").partition("<!-- results -->")
    _, end, after = rest.partition("<!-- /results -->")
    if start and end:
        notes.write_text(before + start + "\n\n" + result + "\n\n" + end + after, encoding="utf-8")
        print("Table saved in daily/day03.md. Review your model choice after scoring.")
    else:
        print("Paste this table into daily/day03.md.")


if __name__ == "__main__":
    main()

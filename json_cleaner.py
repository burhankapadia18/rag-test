import json


def extract_text_from_solution(solution):

    if not solution or "text_value" not in solution:
        return ""

    try:
        blocks = json.loads(solution["text_value"])
    except Exception:
        return ""

    texts = []

    def recurse(node):
        if isinstance(node, dict):
            if "text" in node and isinstance(node["text"], str):
                texts.append(node["text"])

            for v in node.values():
                recurse(v)

        elif isinstance(node, list):
            for item in node:
                recurse(item)

    recurse(blocks)

    return " ".join(texts).strip()


def transform_entry(entry):
    if isinstance(entry.get("_id"), dict) and "$oid" in entry["_id"]:
        mcq_id = entry["_id"]["$oid"]
    else:
        mcq_id = entry.get("id")

    options = []
    for i in range(1, 5):
        key = f"option_#{i}".replace("#", "")
        key = f"option_{i}"
        if key in entry:
            options.append(entry[key])

    solution_dict = (
        entry.get("solution") or
        entry.get("solution_admin") or
        entry.get("solution_client_v1") or
        entry.get("solution_client_v2")
    )

    clean_solution = extract_text_from_solution(solution_dict)

    return {
        "id": mcq_id,
        "question": entry.get("question", ""),
        "options": options,
        "correct_option": entry.get("correct_option", ""),
        "solution": clean_solution
    }


def transform_file():

    with open("./data/mcq-data-raw.json", "r", encoding="utf-8") as f:
        raw_data = json.load(f)

    print(f"Processing {len(raw_data)} mcqs...")

    transformed = [transform_entry(x) for x in raw_data]

    print("Saving cleaned mcqs...")

    with open("./data/mcq-data-clean-v2.json", "w", encoding="utf-8") as f:
        json.dump(transformed, f, indent=2, ensure_ascii=False)

    print("json generated successfully!")


if __name__ == "__main__":
    transform_file()

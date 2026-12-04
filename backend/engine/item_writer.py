"""LLM item writer: turns a selector spec into a concrete, validated test item (math or English)."""

from backend.llm import LLMProvider

from . import subjects

DIFFICULTY_SCALE = """\
Difficulty scale (relative to the student's grade level):
 1-2  : below grade level warm-up; single step, friendly numbers
 3-4  : on grade level, routine; 1-2 steps
 5-6  : on grade level, non-routine; 2-3 steps or a small twist
 7-8  : above grade level; multi-step reasoning, careful setup required
 9-10 : challenge / competition style; deep insight or several concepts chained"""

ENGLISH_DIFFICULTY_SCALE = """\
Difficulty scale (relative to the student's grade level):
 1-2  : below grade level warm-up; common words, one clear rule, short simple sentences
 3-4  : on grade level, routine; familiar vocabulary and a single skill
 5-6  : on grade level, non-routine; a less common word or rule, or a short passage needing care
 7-8  : above grade level; nuance, longer or denser text, fine distinctions between choices
 9-10 : challenge level; sophisticated vocabulary or syntax, subtle inference, several skills at once"""

# Wording in the field rules that differs by subject.
FIELD_NOTES = {
    "math": {
        "passage_rule": "",
        "answer_kind": "a number, expression, or short word/phrase",
        "accepted_examples": '"0.5", "1/2", "50%"',
        "area_word": "math area",
        "time_hint": "multi-step word problems",
    },
    "english": {
        "passage_rule": "- passage: text the question refers to (see Passages above), else an empty string.\n",
        "answer_kind": "a word, short phrase, or one sentence in standard form",
        "accepted_examples": 'other correct wordings, spellings of the same answer, or contractions '
                             'versus full forms',
        "area_word": "English-skill area",
        "time_hint": "items with a passage to read",
    },
}

SYSTEM = """\
You are an expert {author} writing items for a diagnostic adaptive test.
{rules}

Field rules:
- question_text: the full problem statement shown to the student.
{passage_rule}- choices: for multiple_choice, exactly 4 options WITHOUT letter prefixes; every wrong option
  must be the result of a specific, common misconception. For short_answer, an empty list.
- choice_diagnostics: for multiple_choice, one entry per choice in the same order: the
  misconception that leads to that choice and the concept_id it reveals a gap in (use
  "" for both on the correct choice). Describe only the mistaken reasoning, never the correct
  answer (it may be shown as a hint before a re-attempt). For short_answer, an empty list.
- correct_answer: for multiple_choice, the single letter A, B, C or D; for short_answer, the
  simplest canonical answer ({answer_kind}).
- accepted_answers: other equivalent forms a student might type (e.g. {accepted_examples});
  empty list for multiple_choice.
- answer_hint: what form to answer in (e.g. "Enter a whole number"). Never reveal the answer.
- solution_steps: a concise worked solution, one step per entry.
- concepts: EVERY fundamental concept the student needs, each with its {area_word} and its
  role in solving this problem.
- time_limit_seconds: a fair time limit for a student at this grade to read and solve this
  item (typically 45-300 seconds; longer for {time_hint})."""


def item_schema(concept_ids: list[str], with_passage: bool = False) -> dict:
    schema = {
        "type": "object",
        "properties": {
            "question_text": {"type": "string"},
            "choices": {"type": "array", "items": {"type": "string"}},
            "choice_diagnostics": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "misconception": {"type": "string"},
                        "concept_id": {"type": "string", "enum": [*concept_ids, ""]},
                    },
                    "required": ["misconception", "concept_id"],
                    "additionalProperties": False,
                },
            },
            "correct_answer": {"type": "string"},
            "accepted_answers": {"type": "array", "items": {"type": "string"}},
            "answer_hint": {"type": "string"},
            "solution_steps": {"type": "array", "items": {"type": "string"}},
            "concepts": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string"},
                        "area": {"type": "string"},
                        "role": {"type": "string"},
                    },
                    "required": ["name", "area", "role"],
                    "additionalProperties": False,
                },
            },
            "time_limit_seconds": {"type": "integer"},
        },
        "required": ["question_text", "choices", "choice_diagnostics", "correct_answer",
                     "accepted_answers", "answer_hint", "solution_steps", "concepts",
                     "time_limit_seconds"],
        "additionalProperties": False,
    }
    if with_passage:  # English items can come with a reading passage
        schema["properties"]["passage"] = {"type": "string"}
        schema["required"].append("passage")
    return schema


async def write_item(llm: LLMProvider, topic: str, grade: str, spec: dict, items: list[dict],
                     known_misconceptions: list[str], seed: dict | None = None,
                     subject: str = "math", purpose: str = "assess") -> dict:
    sub = subjects.get(subject)
    p, secondary = spec["primary"], spec["secondary"]
    if spec["dimension"] == "direct_concept":
        dim_text = (f"DIRECT CONCEPT: test '{p['name']}' on its own, in isolation, so a wrong "
                    "answer clearly points to this concept.")
    else:
        others = "; ".join(f"'{s['name']}' ({s['area']}): {s['description']}" for s in secondary)
        dim_text = (f"MULTI-CONCEPT: the problem must genuinely require BOTH '{p['name']}' and {others}. "
                    "The student should have to connect the ideas, not solve two separate mini-problems.")
    type_text = sub.word_text if spec["question_type"] == "word" else sub.direct_text
    concept_lines = "\n".join(f"- {c['id']}: {c['name']} ({c['area']}): {c['description']}"
                              for c in [p, *secondary])
    prior = "\n".join(
        f"- Q{i + 1} [{it['spec']['primary']['name']}, difficulty {it['spec']['difficulty']}]: "
        f"{it['item']['question_text'][:140]}"
        for i, it in enumerate(items)
    ) or "(none yet)"
    misc = "\n".join(f"- {m}" for m in known_misconceptions[:6]) or "(none recorded)"

    kind = "practice set" if purpose == "practice" else "diagnostic adaptive test"
    prompt = f"""Write question {len(items) + 1} of a {kind} in {sub.label}.

Topic: {topic}
Student grade: {grade}
Target difficulty: {spec['difficulty']} / 10

{ENGLISH_DIFFICULTY_SCALE if sub.text_answers else DIFFICULTY_SCALE}

Concepts for this item (use these ids in choice_diagnostics):
{concept_lines}

Item design (required):
- {type_text}
- {dim_text}
- Perspective: {spec['perspective'].upper()}: {sub.perspectives[spec['perspective']]}
- Answer format: {spec['answer_format']}
- Purpose: {spec['rationale']}

Misconceptions this student has shown on '{p['name']}' (design the item, and any distractors,
so it reveals whether these are still present):
{misc}

Questions already asked in this test (do not repeat them or their numbers/contexts):
{prior}"""
    if purpose == "practice":
        prompt += """

This is a REINFORCEMENT item: the student is practicing to improve, not being measured. Make
it a clear, fair problem on the focus concept at the stated difficulty. Make solution_steps a
short lesson: state the rule or idea in plain words, then show how it applies here, so a wrong
answer teaches something."""
    if seed:
        st = seed["structure"]
        prompt += f"""

MODEL QUESTION (the user's own question; this whole session is built around it):
{seed['question_text']}

Mirror its STRUCTURE while following the item design above: {st['problem_type']} problem,
{st['answer_format'].replace('_', ' ')}, about {st['steps']} solution step(s), representation:
{st['representation']}; context style: {st['context']}; pattern: {st['pattern']}.
Use new numbers and a new specific context so it is a fresh problem, never a copy."""
        if spec["mode"] == "mirror":
            prompt += """
This is the opening item: write a close parallel of the model question that tests the same
concepts at the same difficulty, changing only the numbers and the specific context."""

    ids = [p["id"], *[s["id"] for s in secondary]]
    system = SYSTEM.format(author=sub.item_author, rules=sub.item_rules, **FIELD_NOTES[sub.key])
    item = await llm.generate_json(system, prompt,
                                   item_schema(ids, with_passage=sub.text_answers),
                                   effort="medium", max_tokens=16000)

    if spec["answer_format"] == "multiple_choice":
        if len(item["choices"]) < 2:
            raise ValueError("multiple-choice item had no choices")
        item["correct_answer"] = item["correct_answer"].strip().upper()[:1]
        if item["correct_answer"] not in "ABCDEF"[:len(item["choices"])]:
            raise ValueError("multiple-choice answer key is not a valid letter")
        diags = item["choice_diagnostics"][:len(item["choices"])]
        diags += [{"misconception": "", "concept_id": ""}] * (len(item["choices"]) - len(diags))
        item["choice_diagnostics"] = diags
    else:
        item["choices"], item["choice_diagnostics"] = [], []
    item["time_limit_seconds"] = max(30, min(600, int(item["time_limit_seconds"])))
    item["answer_format"] = spec["answer_format"]
    if sub.text_answers:
        item["passage"] = (item.get("passage") or "").strip()
    return item

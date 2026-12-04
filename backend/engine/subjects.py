"""Subjects the app can assess and coach: math and English.

The engine (concept maps, proficiency model, adaptive selection, grading, reports) is the same
for every subject. A subject supplies what differs: its topic list, the wording of the LLM
prompts, the "perspectives" an item can take, and a few behaviors (answer matching, whether
the picture explanations make sense).
"""

from dataclasses import dataclass, field

DEFAULT_SUBJECT = "math"


@dataclass(frozen=True)
class Subject:
    key: str
    label: str
    # Wording for the LLM prompts
    curriculum_expert: str          # concept-map persona
    areas_examples: str             # example strand names for the concept map
    connected_examples: str         # example cross-strand combinations
    item_author: str                # item-writer persona
    item_rules: str                 # formatting and correctness rules for items
    word_text: str                  # what a "word" (in-context) item means here
    direct_text: str                # what a "direct" item means here
    grader: str                     # grading persona
    equivalence: str                # what "correct" means when grading free text
    teacher: str                    # report-writer persona
    coach: str                      # progress-summary persona
    analyst: str                    # question-analyzer persona
    # Behavior
    id_prefix: str = ""             # concept ids are namespaced, so subjects never share memory
    visual_explanations: bool = True
    text_answers: bool = False      # answers are words/sentences (case and punctuation matter)
    perspectives: dict = field(default_factory=dict)
    diagnostic_perspectives: tuple = ()
    word_leaning: frozenset = frozenset()
    type_labels: dict = field(default_factory=dict)   # {"word": ..., "direct": ...} for the UI (plural)
    type_names: dict = field(default_factory=dict)    # the same, singular
    topic_hint: str = ""            # placeholder text for a new topic
    seed_hint: str = ""             # placeholder text for "my own question"


MATH = Subject(
    key="math",
    label="Math",
    curriculum_expert="K-12 mathematics curriculum expert",
    areas_examples='"Number & Operations", "Algebra", "Geometry", "Measurement", '
                   '"Statistics & Probability", "Ratios & Proportions"',
    connected_examples="fractions + area of rectangles",
    item_author="K-12 math assessment author",
    item_rules="""\
Every item must be mathematically correct, unambiguous, age-appropriate for the stated
grade, and have exactly one correct answer. Solve the problem yourself before finalizing
the answer key, and double-check it.

Formatting: plain text only, no LaTeX or Markdown. Use Unicode math where helpful
(×, ÷, −, ², ³, √, π, ≤, ≥, ≠, °) and write fractions as a/b. If a figure is needed,
describe it fully in words.""",
    word_text="WORD PROBLEM: set the math inside a short, concrete real-world scenario.",
    direct_text="DIRECT PROBLEM: state the math directly with no story context.",
    grader="You are a precise, fair math grader and diagnostician.",
    equivalence="mathematically equivalent to the answer key",
    teacher="supportive, insightful math teacher",
    coach="experienced math coach",
    analyst="K-12 mathematics assessment designer",
    perspectives={
        "procedural": "Carry out a computation or procedure fluently.",
        "conceptual": "Explain or identify WHY something is true; understanding over computation.",
        "application": "Apply the concept to a realistic situation.",
        "reverse": "Work backwards: the result is given, find the missing input or condition.",
        "error_analysis": "A fictional student made a mistake; identify or correct it.",
        "estimation": "Estimate or judge reasonableness without exact computation.",
        "representation": "Translate between representations (words, numbers, tables, number lines, described diagrams, equations).",
        "pattern": "Spot, extend, or generalize a pattern or relationship.",
    },
    diagnostic_perspectives=("error_analysis", "conceptual", "representation"),
    word_leaning=frozenset({"application", "estimation"}),
    type_labels={"word": "Word problems", "direct": "Direct problems"},
    type_names={"word": "Word problem", "direct": "Direct problem"},
    topic_hint="e.g. Tessellations, Number bases, Tips and taxes",
    seed_hint="Type or paste a math question, e.g. from homework",
)

ENGLISH = Subject(
    key="english",
    label="English",
    curriculum_expert="K-12 English language arts and English-language development curriculum expert",
    areas_examples='"Grammar & Usage", "Vocabulary", "Reading Comprehension", "Writing & Mechanics", '
                   '"Phonics & Spelling"',
    connected_examples="verb tenses + reading a narrative passage, or prefixes and roots + context clues",
    item_author="K-12 English language arts assessment author",
    item_rules="""\
Every item must be linguistically correct, unambiguous, age-appropriate for the stated grade
(as a reading/language level), and have one clearly best answer under standard written English
(American spelling). Work out the answer yourself before finalizing the key, and double-check
that no wrong choice is also defensible.

Formatting: plain text only, no Markdown. Mark a blank as _____. Put quoted text, words and
sentences being examined in single or double quotes. The test is text-only with no audio, so
never ask the student to listen or speak: for phonics use rhyme, spelling and letter-pattern
items. Do not ask for free writing; short answers must be a word, a short phrase, or one
corrected or rewritten sentence, and accepted_answers must list the other valid wordings.

Passages: reading, inference, author's purpose, tone and context-clue items need a short
original passage (about 2-4 sentences for grades K-2, 4-8 for grades 3-5, 6-12 for grades 6+)
in "passage"; the question must be answerable from it alone. Leave "passage" empty when the
item doesn't need one. Never copy a copyrighted text.""",
    word_text=("IN-CONTEXT ITEM: set the language skill inside a short passage, dialogue, email, "
               "message or realistic situation, so the student must use it in context."),
    direct_text="STAND-ALONE ITEM: test the skill on its own with a single word, phrase or sentence, "
                "with no surrounding story.",
    grader="You are a precise, fair English language teacher, grader and diagnostician.",
    equivalence="an acceptable answer to the question (equivalent to the key, or another wording that "
                "fully does what the question asks)",
    teacher="supportive, insightful English teacher",
    coach="experienced English language coach",
    analyst="K-12 English language arts assessment designer",
    id_prefix="en-",
    visual_explanations=False,
    text_answers=True,
    perspectives={
        "recognize": "Identify the correct word, form, meaning or rule among alternatives.",
        "produce": "Produce the correct form: complete a sentence, fill a blank, or supply the word.",
        "conceptual": "Explain or identify WHY a usage, rule or meaning is right; understanding over recall.",
        "application": "Use the skill in a realistic situation or a short passage.",
        "error_analysis": "A sentence or a fictional student's writing has a mistake; find or fix it.",
        "transform": "Rewrite, combine or convert (tense, voice, formality, sentence structure).",
        "contrast": "Tell apart look-alike or confusable items (their/there, affect/effect, simile/metaphor).",
        "inference": "Infer meaning, tone, purpose or an unstated idea from the text.",
    },
    diagnostic_perspectives=("error_analysis", "conceptual", "contrast"),
    word_leaning=frozenset({"application", "inference"}),
    type_labels={"word": "In-context items", "direct": "Stand-alone items"},
    type_names={"word": "In context", "direct": "Stand-alone"},
    topic_hint="e.g. Poetry terms, Business emails, Words from Latin",
    seed_hint="Type or paste an English exercise, e.g. a grammar question, a vocabulary item or a "
              "reading question with its passage",
)

SUBJECTS: dict[str, Subject] = {s.key: s for s in (MATH, ENGLISH)}


def get(key: str | None) -> Subject:
    """The subject for `key` (sessions saved before subjects existed have none: math)."""
    try:
        return SUBJECTS[key or DEFAULT_SUBJECT]
    except KeyError:
        raise ValueError(f"unknown subject {key!r}") from None


def public_list() -> list[dict]:
    return [{"key": s.key, "label": s.label, "visual_explanations": s.visual_explanations,
             "seed_hint": s.seed_hint, "topic_hint": s.topic_hint, "type_labels": s.type_labels,
             "type_names": s.type_names, "perspectives": s.perspectives}
            for s in SUBJECTS.values()]

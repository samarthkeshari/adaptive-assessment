"""Predefined K-12 topics for each subject, grouped by strand, each with the grade range it suits.

Students can also type any new topic; those are saved to data/custom_topics.jsonl (with their
subject) and offered alongside the predefined list from then on.
"""

# (topic, first grade, last grade); grade 0 = Kindergarten
MATH: dict[str, list[tuple[str, int, int]]] = {
    "Number & Operations": [
        ("Counting and cardinality", 0, 1),
        ("Addition and subtraction", 0, 3),
        ("Place value", 1, 4),
        ("Multiplication and division", 3, 5),
        ("Factors, multiples and primes", 4, 6),
        ("Fractions", 3, 6),
        ("Decimals", 4, 6),
        ("Percentages", 6, 8),
        ("Ratios and rates", 6, 7),
        ("Proportional relationships", 7, 8),
        ("Integers and negative numbers", 6, 7),
        ("Operations with rational numbers", 7, 8),
        ("Exponents and scientific notation", 8, 9),
        ("Square roots and irrational numbers", 8, 9),
    ],
    "Algebra": [
        ("Patterns and sequences", 2, 5),
        ("Numerical expressions and order of operations", 5, 6),
        ("Algebraic expressions", 6, 8),
        ("One-variable equations", 6, 8),
        ("Inequalities", 6, 9),
        ("Linear equations", 7, 9),
        ("Linear functions and slope", 8, 10),
        ("Systems of linear equations", 8, 10),
        ("Functions", 8, 11),
        ("Polynomials", 9, 11),
        ("Factoring", 9, 11),
        ("Quadratic equations", 9, 11),
        ("Exponential functions", 9, 12),
        ("Sequences and series", 10, 12),
        ("Logarithms", 11, 12),
    ],
    "Geometry": [
        ("Shapes and their attributes", 0, 3),
        ("Area and perimeter", 3, 6),
        ("Angles", 4, 7),
        ("Coordinate plane", 5, 8),
        ("Volume and surface area", 5, 8),
        ("Circles", 7, 10),
        ("Transformations", 8, 10),
        ("Similarity and congruence", 8, 10),
        ("Triangles and the Pythagorean theorem", 8, 10),
        ("Trigonometry", 9, 12),
    ],
    "Measurement & Data": [
        ("Time and money", 1, 3),
        ("Measurement and unit conversion", 2, 5),
        ("Data and graphs", 2, 6),
        ("Mean, median, mode and range", 6, 8),
        ("Probability", 7, 12),
        ("Statistics and data analysis", 9, 12),
    ],
    "Calculus": [
        ("Limits", 11, 12),
        ("Derivatives", 11, 12),
        ("Integrals", 12, 12),
    ],
}


ENGLISH: dict[str, list[tuple[str, int, int]]] = {
    "Phonics & Early Reading": [
        ("Letter sounds and phonics", 0, 2),
        ("Rhyming and word families", 0, 2),
        ("Sight words", 0, 2),
        ("Syllables and blending", 0, 3),
    ],
    "Grammar & Usage": [
        ("Nouns and pronouns", 1, 5),
        ("Verbs and verb tenses", 1, 7),
        ("Adjectives and adverbs", 2, 6),
        ("Subject-verb agreement", 2, 8),
        ("Prepositions and conjunctions", 2, 6),
        ("Sentence types and structure", 2, 8),
        ("Clauses and complex sentences", 5, 10),
        ("Active and passive voice", 6, 10),
        ("Modifiers, parallelism and style", 8, 12),
    ],
    "Vocabulary": [
        ("Synonyms and antonyms", 1, 5),
        ("Homophones and commonly confused words", 2, 8),
        ("Multiple-meaning words", 2, 6),
        ("Prefixes, suffixes and word roots", 3, 9),
        ("Context clues", 3, 10),
        ("Idioms and figurative language", 3, 9),
        ("Academic and advanced vocabulary", 6, 12),
    ],
    "Reading Comprehension": [
        ("Main idea and details", 1, 8),
        ("Sequencing and cause and effect", 1, 6),
        ("Characters, setting and plot", 2, 8),
        ("Making inferences", 3, 12),
        ("Summarizing", 3, 9),
        ("Text structure and features", 3, 9),
        ("Author's purpose and point of view", 4, 12),
        ("Theme and tone", 6, 12),
        ("Argument and evidence", 8, 12),
    ],
    "Writing & Mechanics": [
        ("Capitalization and end punctuation", 1, 5),
        ("Spelling patterns and rules", 1, 7),
        ("Commas, apostrophes and quotation marks", 3, 9),
        ("Paragraph organization", 3, 9),
        ("Sentence combining and editing", 4, 10),
        ("Formal and informal language", 5, 10),
        ("Transitions and cohesion", 6, 11),
    ],
}

# subject -> strand -> [(topic, first grade, last grade)]
PREDEFINED: dict[str, dict[str, list[tuple[str, int, int]]]] = {"math": MATH, "english": ENGLISH}


def grade_number(grade: str) -> int | None:
    g = grade.strip().lower()
    if g in ("k", "kindergarten"):
        return 0
    return int(g) if g.isdigit() else None


def predefined_for(grade: str | None, subject: str = "math") -> list[dict]:
    """Strands with the topics that suit `grade` (all topics when grade is None)."""
    g = grade_number(grade) if grade else None
    out = []
    for strand, topics in PREDEFINED[subject].items():
        names = [name for name, lo, hi in topics if g is None or lo <= g <= hi]
        if names:
            out.append({"strand": strand, "topics": names})
    return out


def is_predefined(topic: str, subject: str = "math") -> bool:
    t = topic.strip().lower()
    return any(t == name.lower() for topics in PREDEFINED[subject].values() for name, _, _ in topics)

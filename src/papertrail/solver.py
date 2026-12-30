#Picks what to read and in what order (No API calls, no database)

WORDS_PER_MINUTE = 150  # careful reading of a paper
STOPWORDS = {"a", "an", "and", "are", "do", "does", "for", "how", "i", "in", "is",
             "of", "on", "the", "to", "what", "why", "with", "work", "works"}
SHORTHAND = {"rag": "retrieval augmented generation", "llm": "large language model"}


def minutes_for(section: dict) -> float:
    return section["words"] / WORDS_PER_MINUTE

#Concepts that share a meaningful word with the question
def match(question: str, concepts: set[str]) -> set[str]:
    words = set(question.lower().replace("-", " ").replace("?", " ").split()) - STOPWORDS
    for short, long in SHORTHAND.items():
        if short in words:
            words |= set(long.split())
    return {c for c in concepts if words & set(c.split())}

#Adds prerequisites (and theirs), skipping anything already known.
def expand(targets: set[str], requires: dict[str, set[str]], known: set[str]) -> set[str]:
    needed, todo = set(), list(targets)
    while todo:
        concept = todo.pop()
        if concept in known or concept in needed:
            continue
        needed.add(concept)
        todo.extend(requires.get(concept, ()))
    return needed

#Greedy: take the section with the most new concepts per minute that still fits
#The choose function chooses sections that best cover the topics a user wants within the required time limit
def choose(sections: list[dict], targets: set[str], minutes: float) -> list[dict]:
    path, uncovered, left = [], set(targets), minutes
    while True:
        useful = [s for s in sections
                  if s["concepts"] & uncovered and minutes_for(s) <= left]
        if not useful:
            return path
        best = max(useful, key=lambda s: len(s["concepts"] & uncovered) / minutes_for(s))
        path.append(best)
        uncovered -= best["concepts"]
        left -= minutes_for(best)

#Putting sections that teach prerequisites first
# Copes with circular ones
def order(path: list[dict], requires: dict[str, set[str]]) -> list[dict]:
    remaining, result = list(path), []
    while remaining:
        def blockers(section):
            needs = set().union(*(requires.get(c, set()) for c in section["concepts"]))
            needs -= section["concepts"]
            return sum(1 for other in remaining
                       if other is not section and other["concepts"] & needs)

        first = min(remaining, key=blockers)
        result.append(first)
        remaining.remove(first)
    return result
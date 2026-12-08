from dataclasses import dataclass, replace


# Check longer phrases first when they share an opening word.
SEARCH_PREFIXES = ("find me", "show me", "search for", "look for", "find", "show", "search")
FOLLOW_UP_PREFIXES = ("what about in", "only in", "what about", "only", "in")
SKILL_PREFIXES = (
    "with skills in", "with experience in", "that require", "that requires",
    "that need", "that needs", "requiring", "require", "requires", "need", "needs", "with",
)
EXPERIENCE_LEVELS = {
    "entry level", "junior level", "mid level", "mid senior level", "senior level",
    "associate level", "director level", "executive level",
}


@dataclass(frozen=True)
class SearchQuery:
    title: str = ""
    location: str = ""
    experience_level: str = ""
    skills: str = ""


def _prefix_length(words: list[str], phrases: tuple[str, ...], start: int = 0) -> int:
    for phrase in phrases:
        prefix = phrase.split()
        end = start + len(prefix)
        if end < len(words) and words[start:end] == prefix:
            return len(prefix)
    return 0


def _split_location(words: list[str]) -> tuple[list[str], list[str]]:
    for index in range(1, len(words) - 1):
        if words[index].lower() == "in":
            return words[:index], words[index + 1:]
    return words, []


def parse_query(message: str, previous: SearchQuery) -> SearchQuery:
    words = " ".join(message.split()).strip(" .!?").split()
    lowercase_words = [word.lower() for word in words]

    skills = ""
    for start in range(len(words)):
        prefix_length = _prefix_length(lowercase_words, SKILL_PREFIXES, start)
        if not prefix_length:
            continue
        skill_words, trailing_location = _split_location(words[start + prefix_length:])
        skills = " ".join(skill_words)
        words = words[:start]
        if trailing_location:
            words += ["in", *trailing_location]
        lowercase_words = [word.lower() for word in words]
        break

    experience_level = ""
    for length in (3, 2, 1):
        if len(words) <= length or lowercase_words[-length - 1] != "at":
            continue
        label = " ".join(lowercase_words[-length:]).replace("-", " ")
        if label in EXPERIENCE_LEVELS:
            experience_level = label
            words = words[:-length - 1]
            lowercase_words = lowercase_words[:-length - 1]
            break

    follow_up = _prefix_length(lowercase_words, FOLLOW_UP_PREFIXES)
    if follow_up:
        return replace(
            previous,
            location=" ".join(words[follow_up:]),
            experience_level=experience_level or previous.experience_level,
            skills=skills or previous.skills,
        )

    search_prefix = _prefix_length(lowercase_words, SEARCH_PREFIXES)
    title, location = _split_location(words[search_prefix:])
    if title and title[-1].lower() in {"job", "jobs"}:
        title = title[:-1]

    for length in (3, 2, 1):
        label = " ".join(title[:length]).lower().replace("-", " ")
        if label in EXPERIENCE_LEVELS:
            experience_level = experience_level or label
            title = title[length:]
            break

    return SearchQuery(" ".join(title), " ".join(location), experience_level, skills)

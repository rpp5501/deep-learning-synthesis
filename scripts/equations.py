"""Number the displayed equations and link written references to them.

Numbers restart with each lesson and continue across its extra pages, so a new
equation never renumbers another lesson. Write "Eq. (2)" for an equation of the same
lesson and "Attention 03, Eq. (2)" for another. Source notes cite books as "Eq. 12.14",
without parentheses.
"""
import re

EQUATION = re.compile(r'<math [^>]*display="block".*?</math>', re.S)
CITED = re.compile(r"\bEq\. \((\d+)\)")


def lesson(tag):
    return tag.partition("-")[0]


def numbers(pages):
    """Map each page tag to the numbers of its displayed equations."""
    count, result = {}, {}
    for page in pages:
        tag = re.sub(r"\s*/\s*", "/", re.match(r"\\lesson\{(.+?)\}", page[0])[1])
        first = count.get(lesson(tag), 0) + 1
        found = sum(block.lstrip().startswith(r"\[") for block in page)
        count[lesson(tag)] = first + found - 1
        result[tag] = range(first, first + found)
    return result


def anchor(tag, number):
    return f'eq-{lesson(tag).lower().replace("/", "-")}-{number}'


def find(index, tag, number, writer):
    """Return the page tag that holds an equation of the lesson."""
    for page, found in index.items():
        if lesson(page) == lesson(tag) and number in found:
            return page
    raise ValueError(f"{writer} cites a missing equation, {tag} Eq. ({number})")


def mark(body, tag, index):
    """Set each number beside its formula. The number links to itself for sharing."""
    left = iter(index[tag])

    def numbered(match):
        number = next(left)
        name = anchor(tag, number)
        return (f'<span class="equation" id="{name}">{match[0]}'
                f'<a class="eq-number" href="#{name}" aria-label="Equation {number}">({number})</a></span>')

    body = EQUATION.sub(numbered, body)
    if next(left, None):
        raise ValueError(f"{tag} lost a displayed equation")
    return body

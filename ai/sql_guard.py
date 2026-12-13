"""First line of defence for generated SQL.
The real boundary is the ZOMATO_READER role.
"""

import re


BLOCKED = (
    "insert",
    "update",
    "delete",
    "merge",
    "drop",
    "create",
    "alter",
    "truncate",
    "grant",
    "revoke",
    "copy",
    "call",
    "execute",
    "put",
    "remove",
    "undrop",
    "use",
    "get",
    "list",
    "describe",
    "show",
    "explain"
)


# String literals, quoted identifiers,
# $$ blocks and comments.

_NOISE = re.compile(
    r"'(?:\\.|''|[^'\\])*'|\"(?:\"\"|[^\"])*\"|\$\$.*?\$\$|--[^\n]*|//[^\n]*|/\*.*?\*/",
    re.S
)


def is_safe(sql):

    """True for a single read-only query."""

    code = (
        _NOISE.sub(" ", sql)
        .strip()
        .rstrip(";")
        .strip()
        .lower()
    )

    if ";" in code or "'" in code or '"' in code:
        return False

    if not re.match(r"\(*\s*(select|with)\b", code):
        return False

    # INSERT also exists as a string function.
    # Allow it when followed by "(".

    code = re.sub(
        r"\binsert\s*\(",
        "fn(",
        code
    )

    return not any(
        re.search(rf"\b{word}\b", code)
        for word in BLOCKED
    )
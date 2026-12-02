"""Dependency-free SQL preflight heuristics, not a complete T-SQL parser."""

from __future__ import annotations

import re


_WORD = re.compile(r"[\w@#$]+")
_LINE_END = re.compile(r"[\r\n]")


def tokenize_sql(source: str) -> list[tuple[str, int, int]]:
    tokens = []
    position = 0
    depth = 0
    while position < len(source):
        character = source[position]
        if character.isspace() or character == "\ufeff":
            position += 1
        elif source.startswith("--", position):
            match = _LINE_END.search(source, position)
            position = match.start() if match else len(source)
        elif source.startswith("/*", position):
            nesting = 1
            position += 2
            while position < len(source) and nesting:
                if source.startswith("/*", position):
                    nesting += 1
                    position += 2
                elif source.startswith("*/", position):
                    nesting -= 1
                    position += 2
                else:
                    position += 1
            if nesting:
                raise ValueError("Unterminated block comment.")
        elif character in "'\"[":
            start = position
            closing = "]" if character == "[" else character
            position += 1
            while position < len(source):
                if source[position] == closing:
                    position += 1
                    if position < len(source) and source[position] == closing:
                        position += 1
                        continue
                    break
                position += 1
            else:
                raise ValueError("Unterminated string literal or quoted identifier.")
            tokens.append(("<quoted>", start, depth))
        else:
            match = _WORD.match(source, position)
            word = match.group() if match else character
            if word == ")":
                depth -= 1
            tokens.append((word.upper(), position, depth))
            if word == "(":
                depth += 1
            position += len(word)
    return tokens


def dangerous_operations(tokens: list[tuple[str, int, int]]) -> list[tuple[str, int]]:
    operations = []
    boundaries = {";", "GO", "BEGIN", "END", "ELSE", "SELECT", "INSERT", "UPDATE", "DELETE", "MERGE", "DROP", "TRUNCATE"}
    for index, (word, position, depth) in enumerate(tokens):
        previous = tokens[index - 1][0] if index else None
        following = tokens[index + 1][0] if index + 1 < len(tokens) else None
        if previous in {".", "@"} or following == ".":
            continue
        if word in {"DROP", "TRUNCATE"}:
            operations.append((word, position))
        elif word in {"DELETE", "UPDATE"}:
            if previous in {"FOR", "ON", "AFTER", "THEN", "GRANT", "DENY", "REVOKE"} or following in {"STATISTICS", "(", "ON", "OFF", "AS", ",", "TO"}:
                continue
            has_where = False
            case_depth = 0
            for next_word, _, next_depth in tokens[index + 1:]:
                if next_depth == depth and next_word == "CASE":
                    case_depth += 1
                elif next_depth == depth and next_word == "END" and case_depth:
                    case_depth -= 1
                    continue
                if case_depth:
                    continue
                if next_depth < depth or (next_depth == depth and next_word in boundaries):
                    break
                if next_depth == depth and next_word == "WHERE":
                    has_where = True
                    break
            if not has_where:
                operations.append((word + " without WHERE", position))
    return operations


def check_syntax(source: str) -> list[tuple[int, int, str]]:
    tokens = tokenize_sql(source)
    openings = []
    errors = []
    for index, (word, position, _) in enumerate(tokens):
        if word == "(":
            openings.append(position)
        elif word == ")":
            if openings:
                openings.pop()
            else:
                errors.append((position, "Closing parenthesis has no matching opening parenthesis."))
        following = tokens[index + 1][0] if index + 1 < len(tokens) else None
        previous = tokens[index - 1][0] if index else None
        if word in {"SELECT", "WHERE"} and previous not in {"GRANT", "DENY", "REVOKE", ","} and (
            following is None or following in {";", ")", "GO", "END"}
            or (word == "SELECT" and following == "FROM")
        ):
            errors.append((position, f"{word} is missing an expression."))
    errors.extend((position, "Opening parenthesis is not closed.") for position in openings)
    return [
        (source.count("\n", 0, position) + 1, position - source.rfind("\n", 0, position), message)
        for position, message in sorted(errors)
    ]
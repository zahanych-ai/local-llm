import re

DOLLAR_QUOTE = re.compile(r"\$(?:[^\W\d]\w*)?\$")
COMMENT_EDGE = re.compile(r"/\*|\*/")


def split_sql(script):
    statements = []
    start = position = 0
    has_code = False
    while position < len(script):
        if script[position] == ";":
            if has_code:
                statements.append(script[start:position].strip())
            position += 1
            start, has_code = position, False
        elif script.startswith("--", position):
            position = end_of_line(script, position)
        elif script.startswith("/*", position):
            position = end_of_block_comment(script, position)
        else:
            has_code = has_code or not script[position].isspace()
            position = end_of_token(script, position)
    if has_code:
        statements.append(script[start:].strip())
    return statements


def end_of_token(script, position):
    """Return where a quoted part ends, or the next position if none starts here."""
    if script[position] in "'\"":
        return end_of_quote(script, position)
    if in_identifier(script, position):
        return position + 1
    if script[position] in "eE" and script.startswith("'", position + 1):
        return end_of_quote(script, position + 1, backslash_escapes=True)
    if tag := DOLLAR_QUOTE.match(script, position):
        return find(script, tag[0], tag.end()) + len(tag[0])
    return position + 1


def in_identifier(script, position):
    before = script[position - 1 : position]
    return before.isalnum() or before in ("_", "$")


def end_of_quote(script, position, backslash_escapes=False):
    quote = script[position]
    position += 1
    while position < len(script):
        if backslash_escapes and script[position] == "\\" or script.startswith(quote * 2, position):
            position += 2
        elif script[position] == quote:
            return position + 1
        else:
            position += 1
    raise ValueError(f"unterminated {quote}")


def end_of_line(script, position):
    end = script.find("\n", position)
    return len(script) if end < 0 else end


def end_of_block_comment(script, position):
    depth = 0
    for edge in COMMENT_EDGE.finditer(script, position):
        depth += 1 if edge[0] == "/*" else -1
        if depth == 0:
            return edge.end()
    raise ValueError("unterminated comment")


def find(script, text, start):
    position = script.find(text, start)
    if position < 0:
        raise ValueError(f"unterminated {text}")
    return position

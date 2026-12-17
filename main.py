#!/usr/bin/env python3
"""Write the pillow's alibi as a single-line make.fun text entry.

The bounty asks for one funny line spoken by a pillow defending
itself for making its owner late. The line below gives the pillow
a courtroom voice ("Your Honor"), concrete evidence (the drool,
the whispered "five more minutes"), and an unexpected punchline:
the owner signed a contract with his own face.

Gate requirements honoured here:
- UTF-8 text, between 1 and 160 characters inclusive.
- Exactly one line, with no embedded newline characters.
- Written to argv[1] when given, else /output/entry.txt.
- File mode 0644, verified by reading the file back.
"""

import os
import stat
import sys

# The entry line. Kept as one literal so its length and wording
# are easy to audit against the 1-160 character gate.
ENTRY = (
    "Your Honor, I never held him hostage \u2014 he drooled on me, "
    "whispered 'five more minutes,' and I merely honored the "
    "contract he signed with his face."
)

MIN_CHARS = 1
MAX_CHARS = 160
DEFAULT_OUTPUT = "/output/entry.txt"


def validate(line: str) -> str:
    """Return ``line`` unchanged if it satisfies the entry gate.

    Raises ValueError with a specific reason otherwise, so a bad
    edit fails loudly instead of producing an invalid entry.
    """
    if not isinstance(line, str):
        raise ValueError("entry must be a string")
    if "\n" in line or "\r" in line:
        raise ValueError("entry must be exactly one line")
    if any(ord(char) < 0x20 or ord(char) == 0x7F for char in line):
        raise ValueError("entry must not contain control characters")
    if line != line.strip():
        raise ValueError("entry must not have surrounding whitespace")
    # Encoding first proves the text is representable as UTF-8;
    # the character count (not byte count) is what the gate uses.
    line.encode("utf-8")
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        raise ValueError(
            f"entry must be {MIN_CHARS}-{MAX_CHARS} characters, "
            f"got {len(line)}"
        )
    return line


def write_entry(path: str, line: str) -> None:
    """Write ``line`` to ``path`` as UTF-8 with mode 0644.

    Parent directories are created when needed. After writing,
    the file is read back and compared byte-for-byte with the
    intended content so silent truncation cannot slip through.
    """
    directory = os.path.dirname(os.path.abspath(path))
    os.makedirs(directory, exist_ok=True)
    data = line.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)
    os.chmod(path, 0o644)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != data:
        raise OSError(f"read-back mismatch for {path!r}")
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != 0o644:
        raise OSError(f"unexpected mode {oct(mode)} for {path!r}")


def main(argv: list[str]) -> int:
    """Validate the entry and write it to the requested path."""
    output_path = argv[1] if len(argv) > 1 else DEFAULT_OUTPUT
    line = validate(ENTRY)
    write_entry(output_path, line)
    print(f"wrote {len(line)} characters to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

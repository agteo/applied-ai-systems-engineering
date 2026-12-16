"""Editable, deliberately incomplete development grader."""


def grade(row, expected):
    return isinstance(row["answer"], dict) and row["answer"].get("cents") == expected["cents"]

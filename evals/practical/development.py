"""Editable, deliberately incomplete development grader."""


def grade(row, expected):
    return (row["answer"] or {}).get("cents") == expected["cents"]

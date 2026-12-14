"""10-sudoku-board-validator.py — Python port of the JavaScript validator.

Validates 9x9 Sudoku boards against the three core rules: no digit repeats
within any row, column, or 3x3 subgrid. Reports every conflict with its
coordinates, distinguishes complete from partial boards, and accepts both
list-of-lists and 81-character string inputs.

Run with:  python 20-unique-codes/10-sudoku-board-validator.py
Standard library only — no imports needed.
"""


def normalise_board(board):
    """Normalise board input to a 9x9 list of lists of ints 0..9 (0 = empty).

    Args:
        board: 9 lists of 9 numbers, or an 81-character digit string
            (``.``/``0`` for empty).

    Returns:
        Normalised 9x9 grid.

    Raises:
        TypeError: If the shape or cell types are wrong.
        ValueError: If a string board does not have 81 digits.
    """
    if isinstance(board, str):
        digits = "".join(ch if ch.isdigit() or ch == "." else "" for ch in board)
        digits = digits.replace(".", "0")
        if len(digits) != 81:
            raise ValueError("string board must contain exactly 81 digits")
        return [[int(digits[r * 9 + c]) for c in range(9)] for r in range(9)]
    if (
        not isinstance(board, (list, tuple))
        or len(board) != 9
        or any(not isinstance(row, (list, tuple)) or len(row) != 9 for row in board)
        or any(not isinstance(v, int) or isinstance(v, bool) or v < 0 or v > 9
               for row in board for v in row)
    ):
        raise TypeError("board must be a 9x9 list of integers 0..9, or an 81-digit string")
    return [list(row) for row in board]


def _check_unit(values, coords, unit_label, errors):
    """Check one unit (row, column, or box) for duplicate non-zero digits.

    Args:
        values: 9 cell values.
        coords: ``(row, col)`` pairs parallel to ``values``.
        unit_label: Human label such as ``"row 3"``.
        errors: Accumulator list to append findings into.
    """
    seen: dict[int, list[tuple[int, int]]] = {}
    for value, coord in zip(values, coords):
        if value == 0:
            continue
        seen.setdefault(value, []).append(coord)
    for digit, cells in seen.items():
        if len(cells) > 1:
            errors.append({"unit": unit_label, "digit": digit, "cells": cells})


def validate_sudoku(board):
    """Validate a Sudoku board and report solve-progress statistics.

    Args:
        board: Board in either accepted form.

    Returns:
        Dict with ``valid`` (no rule conflicts), ``complete`` (no empty
        cells), ``filled`` count, and ``errors`` list.
    """
    grid = normalise_board(board)
    errors: list[dict] = []
    filled = sum(1 for row in grid for v in row if v != 0)
    for r in range(9):
        _check_unit(grid[r], [(r, c) for c in range(9)], f"row {r + 1}", errors)
    for c in range(9):
        _check_unit([grid[r][c] for r in range(9)],
                    [(r, c) for r in range(9)], f"column {c + 1}", errors)
    for br in range(3):
        for bc in range(3):
            values, coords = [], []
            for r in range(br * 3, br * 3 + 3):
                for c in range(bc * 3, bc * 3 + 3):
                    values.append(grid[r][c])
                    coords.append((r, c))
            _check_unit(values, coords,
                        f"box {br * 3 + bc + 1} (rows {br * 3 + 1}-{br * 3 + 3}, "
                        f"cols {bc * 3 + 1}-{bc * 3 + 3})", errors)
    return {
        "valid": not errors,
        "complete": filled == 81,
        "filled": filled,
        "errors": errors,
    }


def render_board(board) -> str:
    """Pretty-print a board with subgrid separators. Empty cells show as ``.``.

    Args:
        board: Board in either accepted form.

    Returns:
        Multi-line board rendering.
    """
    grid = normalise_board(board)
    lines = []
    for r, row in enumerate(grid):
        cells = ["." if v == 0 else str(v) for v in row]
        groups = [" ".join(cells[i:i + 3]) for i in (0, 3, 6)]
        lines.append(" | ".join(groups))
        if r % 3 == 2 and r < 8:
            lines.append("------+-------+------")
    return "\n".join(lines)


def main() -> None:
    """Demo entry point, run when executed as a script."""
    solved = "534678912672195348198342567859761423426853791713924856961537284287419635345286179"
    partial = "53..7....6..195....98....6.8...6...34..8.3..17...2...6.6....28....419..5....8..79"
    broken = solved[:1] + "5" + solved[2:]  # duplicate 5 in row 1

    for name, board in [("Solved board", solved), ("Partial puzzle", partial),
                        ("Broken board", broken)]:
        report = validate_sudoku(board)
        print(f"\n=== {name} ===")
        print(render_board(board))
        print(f"valid={str(report['valid']).lower()} "
              f"complete={str(report['complete']).lower()} "
              f"filled={report['filled']}/81")
        for err in report["errors"]:
            cells = " ".join(f"({r + 1},{c + 1})" for r, c in err["cells"])
            print(f"  conflict: digit {err['digit']} repeated in {err['unit']} at {cells}")


if __name__ == "__main__":
    main()

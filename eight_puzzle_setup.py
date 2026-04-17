try:
    import google.colab
    IN_COLAB = True
except ImportError:
    IN_COLAB = False

if IN_COLAB:
    print("Google Colab")
else:
    print("Execução local")

GOAL: tuple[tuple[int, ...], ...] = (
    (1, 2, 3),
    (4, 5, 6),
    (7, 8, 0),
)


def board_to_tuple(rows: list[list[int]]) -> tuple[tuple[int, ...], ...]:
    return tuple(tuple(row) for row in rows)


def flat_to_rc(i: int) -> tuple[int, int]:
    return i // 3, i % 3


def rc_to_flat(r: int, c: int) -> int:
    return r * 3 + c


def find_zero(board: tuple[tuple[int, ...], ...]) -> tuple[int, int]:
    for r in range(3):
        for c in range(3):
            if board[r][c] == 0:
                return r, c
    raise ValueError("sem espaço vazio")


def neighbors_rc(r: int, c: int) -> list[tuple[int, int]]:
    out: list[tuple[int, int]] = []
    if r > 0:
        out.append((r - 1, c))
    if r < 2:
        out.append((r + 1, c))
    if c > 0:
        out.append((r, c - 1))
    if c < 2:
        out.append((r, c + 1))
    return out


def swap(board: tuple[tuple[int, ...], ...], r1: int, c1: int, r2: int, c2: int) -> tuple[tuple[int, ...], ...]:
    rows = [list(row) for row in board]
    rows[r1][c1], rows[r2][c2] = rows[r2][c2], rows[r1][c1]
    return tuple(tuple(row) for row in rows)


def print_board(board: tuple[tuple[int, ...], ...]) -> None:
    for row in board:
        print(" ".join(str(x) if x != 0 else "_" for x in row))
    print()


if __name__ == "__main__":
    print_board(GOAL)
    zr, zc = find_zero(GOAL)
    print(find_zero(GOAL), neighbors_rc(zr, zc))

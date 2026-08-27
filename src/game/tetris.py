import random

WIDTH = 10
HEIGHT = 20

SHAPES = {
    "I": (
        ((1, 0), (1, 1), (1, 2), (1, 3)),
        ((0, 2), (1, 2), (2, 2), (3, 2)),
        ((2, 0), (2, 1), (2, 2), (2, 3)),
        ((0, 1), (1, 1), (2, 1), (3, 1)),
    ),
    "O": (
        ((0, 0), (0, 1), (1, 0), (1, 1)),
    ),
    "T": (
        ((0, 1), (1, 0), (1, 1), (1, 2)),
        ((0, 1), (1, 1), (1, 2), (2, 1)),
        ((1, 0), (1, 1), (1, 2), (2, 1)),
        ((0, 1), (1, 0), (1, 1), (2, 1)),
    ),
    "S": (
        ((0, 1), (0, 2), (1, 0), (1, 1)),
        ((0, 1), (1, 1), (1, 2), (2, 2)),
        ((1, 1), (1, 2), (2, 0), (2, 1)),
        ((0, 0), (1, 0), (1, 1), (2, 1)),
    ),
    "Z": (
        ((0, 0), (0, 1), (1, 1), (1, 2)),
        ((0, 2), (1, 1), (1, 2), (2, 1)),
        ((1, 0), (1, 1), (2, 1), (2, 2)),
        ((0, 1), (1, 0), (1, 1), (2, 0)),
    ),
    "J": (
        ((0, 0), (1, 0), (1, 1), (1, 2)),
        ((0, 1), (0, 2), (1, 1), (2, 1)),
        ((1, 0), (1, 1), (1, 2), (2, 2)),
        ((0, 1), (1, 1), (2, 0), (2, 1)),
    ),
    "L": (
        ((0, 2), (1, 0), (1, 1), (1, 2)),
        ((0, 1), (1, 1), (2, 1), (2, 2)),
        ((1, 0), (1, 1), (1, 2), (2, 0)),
        ((0, 0), (0, 1), (1, 1), (2, 1)),
    ),
}

PIECE_INDEX = {name: i + 1 for i, name in enumerate(SHAPES)}

COLORS = {
    "I": (0, 240, 240),
    "O": (240, 240, 0),
    "T": (160, 0, 240),
    "S": (0, 240, 0),
    "Z": (240, 0, 0),
    "J": (0, 0, 240),
    "L": (240, 160, 0),
}

KICKS = (0, -1, 1, -2, 2)


class Tetris:
    def __init__(self, rng=None, pieces=None):
        self.rng = rng if rng is not None else random.Random()
        self._pieces = pieces
        self.reset()

    def reset(self):
        self.board = [[0] * WIDTH for _ in range(HEIGHT)]
        self.score = 0
        self.lines = 0
        self.pieces_placed = 0
        self.game_over = False
        self.bag = []
        self._piece_iter = iter(self._pieces) if self._pieces is not None else None
        self.shape = self._next_from_bag()
        self.rotation = 0
        self.x = 0
        self.y = 0
        self._spawn()

    def _next_from_bag(self):
        if self._piece_iter is not None:
            try:
                return next(self._piece_iter)
            except StopIteration:
                self.game_over = True
        if not self.bag:
            self.bag = list(SHAPES)
            self.rng.shuffle(self.bag)
        return self.bag.pop()

    def _spawn(self):
        self.shape = self._next_from_bag()
        self.rotation = 0
        width = self._shape_width()
        self.x = (WIDTH - width) // 2
        self.y = 0
        if self._collides(self.shape, self.rotation, self.x, self.y):
            self.game_over = True

    def _shape_width(self, rotation=None):
        rot = self.rotation if rotation is None else rotation
        return max(c for _r, c in SHAPES[self.shape][rot]) + 1

    def cells(self, rotation=None, x=None, y=None):
        rot = self.rotation if rotation is None else rotation
        px = self.x if x is None else x
        py = self.y if y is None else y
        return [(py + r, px + c) for (r, c) in SHAPES[self.shape][rot]]

    def _collides(self, shape, rotation, x, y):
        for (r, c) in SHAPES[shape][rotation]:
            row, col = y + r, x + c
            if col < 0 or col >= WIDTH or row >= HEIGHT:
                return True
            if row >= 0 and self.board[row][col]:
                return True
        return False

    def move(self, dx):
        if not self._collides(self.shape, self.rotation, self.x + dx, self.y):
            self.x += dx

    def rotate(self):
        n = len(SHAPES[self.shape])
        new_rot = (self.rotation + 1) % n
        for kick in KICKS:
            if not self._collides(self.shape, new_rot, self.x + kick, self.y):
                self.rotation = new_rot
                self.x += kick
                return

    def soft_drop(self):
        if not self._collides(self.shape, self.rotation, self.x, self.y + 1):
            self.y += 1
            return True
        self.lock()
        return False

    def hard_drop(self):
        self.y = self._drop_y(self.shape, self.rotation, self.x)
        self.lock()

    def _drop_y(self, shape, rotation, x):
        y = 0
        while not self._collides(shape, rotation, x, y + 1):
            y += 1
        return y

    def lock(self):
        index = PIECE_INDEX[self.shape]
        for (r, c) in self.cells():
            if r < 0:
                self.game_over = True
                return
            self.board[r][c] = index
        cleared = self._clear_lines()
        self.lines += cleared
        self.score += [0, 40, 100, 300, 1200][cleared]
        self.pieces_placed += 1
        self._spawn()

    def _clear_lines(self):
        kept = [row for row in self.board if not all(row)]
        cleared = HEIGHT - len(kept)
        for _ in range(cleared):
            kept.insert(0, [0] * WIDTH)
        self.board = kept
        return cleared

    def placements(self):
        results = []
        shape = self.shape
        for rot in range(len(SHAPES[shape])):
            width = max(c for _r, c in SHAPES[shape][rot]) + 1
            for x in range(-1, WIDTH - width + 1):
                if self._collides(shape, rot, x, 0):
                    continue
                y = self._drop_y(shape, rot, x)
                board = [row[:] for row in self.board]
                valid = True
                for (r, c) in SHAPES[shape][rot]:
                    row, col = y + r, x + c
                    if row < 0:
                        valid = False
                        break
                    board[row][col] = PIECE_INDEX[shape]
                if not valid:
                    continue
                lines = clear_lines(board)
                results.append((board, lines, rot, x))
        return results


def clear_lines(board):
    kept = [row for row in board if not all(row)]
    return HEIGHT - len(kept)

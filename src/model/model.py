import os
import random
import sys

import numpy as np

from game.tetris import HEIGHT, SHAPES, WIDTH, Tetris

N_FEATURES = 4

POPULATION = 40
GENERATIONS = 20
ELITE = 5
MUTATION_RATE = 0.2
MUTATION_SIGMA = 0.4
TOURNAMENT = 3
EVAL_PIECES = 500

SEED_WEIGHTS = np.array([-0.51, 0.76, -0.36, -0.18])

PIECE_NAMES = list(SHAPES)


def column_heights(board):
    heights = np.zeros(WIDTH, dtype=int)
    for c in range(WIDTH):
        for r in range(HEIGHT):
            if board[r][c]:
                heights[c] = HEIGHT - r
                break
    return heights


def holes(board, heights):
    count = 0
    for c in range(WIDTH):
        top = HEIGHT - int(heights[c])
        for r in range(top, HEIGHT):
            if board[r][c] == 0:
                count += 1
    return count


def bumpiness(heights):
    return int(np.sum(np.abs(np.diff(heights))))


def features(board, lines):
    hs = column_heights(board)
    return np.array(
        [int(np.sum(hs)), lines, holes(board, hs), bumpiness(hs)],
        dtype=float,
    )


def play_game(weights, rng, pieces=None):
    t = Tetris(rng, pieces=pieces)
    while not t.game_over:
        placements = t.placements()
        if not placements:
            break
        _board, _lines, rot, x = max(
            placements, key=lambda p: float(weights @ features(p[0], p[1]))
        )
        t.rotation = rot
        t.x = x
        t.hard_drop()
    return t.lines, t.score, t.pieces_placed


def evaluate(weights, pieces):
    return play_game(weights, random.Random(), pieces=pieces)[0]


def train(progress=None):
    rng = np.random.default_rng(42)
    pieces = [PIECE_NAMES[i] for i in rng.integers(0, len(PIECE_NAMES), EVAL_PIECES)]
    population = rng.uniform(-1, 1, (POPULATION, N_FEATURES))
    population[0] = SEED_WEIGHTS

    best_weights = population[0].copy()
    best_fitness = -1

    for gen in range(GENERATIONS):
        fitness = np.array([evaluate(w, pieces) for w in population])
        order = np.argsort(fitness)[::-1]
        population = population[order]
        fitness = fitness[order]

        if fitness[0] > best_fitness:
            best_fitness = int(fitness[0])
            best_weights = population[0].copy()

        if progress:
            progress(gen, int(fitness[0]), float(fitness.mean()), best_weights)

        next_pop = [population[i].copy() for i in range(ELITE)]
        while len(next_pop) < POPULATION:
            parent_a = population[tournament(rng, fitness)]
            parent_b = population[tournament(rng, fitness)]
            child = crossover(rng, parent_a, parent_b)
            child = mutate(rng, child)
            next_pop.append(child)
        population = np.array(next_pop)

    return best_weights, best_fitness


def tournament(rng, fitness):
    idx = rng.integers(0, len(fitness), TOURNAMENT)
    return idx[np.argmax(fitness[idx])]


def crossover(rng, a, b):
    mask = rng.random(N_FEATURES) < 0.5
    return np.where(mask, a, b)


def mutate(rng, w):
    if rng.random() < MUTATION_RATE:
        return w + rng.normal(0, MUTATION_SIGMA, N_FEATURES)
    return w


def play_visual(weights):
    import pygame

    from game.rendering import Renderer

    pygame.init()
    pygame.display.set_caption("Tetris — learned model")
    renderer = Renderer(30)
    clock = pygame.time.Clock()
    t = Tetris()

    while not t.game_over:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                return
        placements = t.placements()
        if not placements:
            break
        _board, _lines, rot, x = max(
            placements, key=lambda p: float(weights @ features(p[0], p[1]))
        )
        t.rotation = rot
        t.x = x
        t.hard_drop()
        renderer.draw(t)
        clock.tick(20)

    pygame.time.wait(1500)
    pygame.quit()


def main():
    force_train = "--train" in sys.argv
    if not force_train and os.path.exists("best_weights.npy"):
        weights = np.load("best_weights.npy")
        print(f"Loaded weights from best_weights.npy: {np.round(weights, 3)}")
    else:
        print("Training genetic algorithm...")

        def progress(gen, best, mean, weights):
            print(
                f"gen {gen:2d}  best lines={best:4d}  avg={mean:6.1f}  "
                f"weights={np.round(weights, 2)}"
            )

        weights, best_fitness = train(progress)
        print(f"\nBest fitness (lines): {best_fitness}")
        print(f"Best weights: {np.round(weights, 3)}")
        np.save("best_weights.npy", weights)
        print("Saved weights to best_weights.npy")

    print("Playing a game with the learned model...")
    play_visual(weights)


if __name__ == "__main__":
    main()

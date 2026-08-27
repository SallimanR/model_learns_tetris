# Model learns to play Tetris

### Genetic algorithms is used for training

### Features used in model:
1. Aggregate height — sum of all 10 column heights
2. Lines cleared
3. Holes — count of empty cells with a filled cell above them in the same column (from the top filled cell down).
4. Bumpiness — sum of absolute height differences between adjacent columns (|h[i] - h[i+1]|)

Install:
```sh
uv sync
```

Run tetris itself:
```sh
uv run game
```

Run training and model that plays tetris
```sh
uv run model
```
re-run skips training since best_weights.npy exists. force retraining
```sh
uv run model --train
```

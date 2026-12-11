import csv
import numpy as np

classes = 4
neurons = 1000
channels = 40
window_ms = 20
windows = 10
alphas = [0.01, 0.1, 1, 10, 100, 1000, 10000, 100000]

def trial_labels(trials_path):
    rows = list(csv.DictReader(open(trials_path)))
    trials = max(int(row["trial"]) for row in rows) + 1
    labels = np.zeros(trials, dtype=int)
    for row in rows:
        labels[int(row["trial"])] = int(row["class"])
    return labels

def count_spikes(path, trials, units, time_key, unit_key):
    counts = np.zeros((trials, windows, units))
    header = open(path).readline().strip().split(",")
    trial_col, time_col, unit_col = header.index("trial"), header.index(time_key), header.index(unit_key)
    data = np.loadtxt(path, delimiter=",", skiprows=1, usecols=(trial_col, time_col, unit_col), dtype=int, ndmin=2)
    window = data[:, 1] // window_ms
    keep = window < windows
    np.add.at(counts, (data[keep, 0], window[keep], data[keep, 2]), 1)
    return counts

def fit_ridge(X, Y, alpha):
    kernel = X @ X.T
    return X.T @ np.linalg.solve(kernel + alpha * np.eye(len(X)), Y)

def accuracy(X_train, y_train, X_test, y_test, alpha):
    mean = X_train.mean(axis=0)
    Y = np.eye(classes)[y_train]
    W = fit_ridge(X_train - mean, Y - Y.mean(axis=0), alpha)
    guesses = ((X_test - mean) @ W).argmax(axis=1)
    return (guesses == y_test).mean()

def pick_alpha(X, y):
    folds = np.array_split(np.arange(len(X)), 5)
    best_alpha, best_score = alphas[0], -1
    for alpha in alphas:
        scores = []
        for fold in folds:
            keep = np.setdiff1d(np.arange(len(X)), fold)
            scores.append(accuracy(X[keep], y[keep], X[fold], y[fold], alpha))
        if np.mean(scores) > best_score:
            best_alpha, best_score = alpha, np.mean(scores)
    return best_alpha

def score(counts, labels, train, first_window, last_window):
    X = counts[:, first_window:last_window, :].reshape(len(labels), -1)
    alpha = pick_alpha(X[:train], labels[:train])
    return accuracy(X[:train], labels[:train], X[train:], labels[train:], alpha), alpha

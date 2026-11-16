import csv
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt


def load_dataset(path: str | Path) -> list[User]:
    """Loads dataset from csv file"""
    users: dict[str, list[tuple[str, int]]] = {}

    with open(path, "r", encoding="utf-16", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            username = row["user_name"].strip()
            title = row["title"].strip()
            score = int(row["score"])

            users.setdefault(username, []).append((title, score))

    return [
        User(
            name=username,
            scores=np.array(ratings, dtype=film_dtype)
        )
        for username, ratings in users.items()
    ]


film_dtype = np.dtype([("title", "U100"), ("score", "i2")])
Scores = npt.NDArray[np.void]


@dataclass(frozen=True)
class User:
    name: str
    scores: Scores

    @property
    def score_values(self) -> npt.NDArray[np.int16]:
        return np.asarray(self.scores["score"], dtype=np.int16)

    def __str__(self) -> str:
        filmy_txt = "\n  ".join(
            f"- {row['name']}: {row['score']}" for row in self.scores
        )
        return (
            f"Użytkownik: {self.name} (ocenione filmy:"
            f" {len(self.scores)})\n  {filmy_txt}"
        )


def euclidean_distance(v0: npt.NDArray[np.int16], v1: npt.NDArray[np.int16]) -> float:
    """Distance between n-dimensional vectors"""
    return float(np.sqrt(np.sum((v0 - v1) ** 2)))


def compare_users(user0: User, user1: User) -> float:
    """Calculates how close two users are to each other"""
    _, idx0, idx1 = np.intersect1d(user0.scores["title"], user1.scores["title"], return_indices=True)

    if len(idx0) == 0:
        return float("inf")

    v0 = user0.score_values[idx0]
    v1 = user1.score_values[idx1]

    if user1.name == "Piotr Treder":
        print(v0, v1, euclidean_distance(v0, v1))

    return euclidean_distance(v0, v1)


def find_user(users: list[User], name: str) -> User | None:
    """Looks for user with provided name in dataset"""
    return next((u for u in users if u.name == name), None)


def sort_matches(
        dataset: list[User], user_to_check: User
) -> list[tuple[User, float]]:
    """Descending sort of user matches"""
    similarities: list[tuple[User, float]] = []
    for user in dataset:
        if user.name == user_to_check.name:
            continue

        distance = compare_users(user_to_check, user)
        similarities.append((user, distance))

    sorted_users = sorted(similarities, key=lambda item: (item[1], item[0].name))

    return sorted_users


def find_best_and_worst(
        dataset: list[User], rec_for_user_name: str, count: int = 5
) -> tuple[list[str], list[str]]:
    """Returns the best and the worst films the user has not rated, taken from the most similar users."""
    user_to_check = find_user(dataset, rec_for_user_name)
    assert user_to_check is not None, "User with this name doesn't exist"

    seen = set(user_to_check.scores["title"])
    candidates: dict[str, int] = {}
    for user, distance in sort_matches(dataset, user_to_check):
        if distance == float("inf"):
            break
        for title, score in user.scores:
            if title not in seen and title not in candidates:
                candidates[str(title)] = int(score)
        if len(candidates) >= 2 * count:
            break

    ranked = sorted(candidates.items(), key=lambda item: (-item[1], item[0]))
    b = ranked[:count]
    w = [film for film in ranked[::-1] if film not in b][:count]

    return [title for title, _ in b], [title for title, _ in w]


if __name__ == '__main__':
    name = input("Podaj imię użytkownika: ")
    if not isinstance(name, str):
        raise TypeError(f"user name must be a string, got {type(name).__name__}")

    d = load_dataset("./dataset.csv")
    print(compare_users(find_user(d, "Kacper Krasowski"), find_user(d, "Nikodem Cyrzan")))

    best, worst = find_best_and_worst(load_dataset("./dataset.csv"), name)
    print("Polecane:", best)
    print("Do unikania:", worst)

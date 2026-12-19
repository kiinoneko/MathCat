"""Small dense partitions on full weighted coordinates, independent of PCA truncation."""
import numpy as np
from scipy.cluster.hierarchy import cut_tree, linkage
from scipy.spatial.distance import squareform

from ..numeric import checked
from ..terrain.distances import distance_table
from .reduction import weighted

STARTS, UPDATES = 8, 100


def _labels(values):
    order = list(dict.fromkeys(values))
    return [order.index(x) for x in values]


def _partition(ids, labels, distances):
    labels = _labels(labels)
    groups = [[i for i, c in enumerate(labels) if c == j] for j in range(max(labels)+1)]
    scores = None
    if 1 < len(groups) < len(ids):
        scores = []
        for i, label in enumerate(labels):
            own = groups[label]
            if len(own) == 1:
                scores.append(0.0)
                continue
            a = sum(distances[i][j] for j in own)/(len(own)-1)
            b = min(sum(distances[i][j] for j in group)/len(group)
                    for j, group in enumerate(groups) if j != label)
            scores.append((b-a)/max(a, b) if max(a, b) else 0.0)
    return dict(labels=labels, members=[[ids[i] for i in group] for group in groups],
                silhouette=scores, mean_silhouette=None if scores is None else sum(scores)/len(scores))


def _lloyd(x, centers):
    previous = None
    for step in range(1, UPDATES+1):
        d2 = ((x[:, None, :]-centers[None, :, :])**2).sum(axis=2)
        labels = d2.argmin(axis=1)
        if len(set(labels)) < len(centers):
            return None
        if np.array_equal(previous, labels):
            labels = _labels(labels)
            ordered = np.array([x[np.array(labels) == j].mean(axis=0) for j in range(len(centers))])
            inertia = float(((x-ordered[labels])**2).sum())
            return inertia, labels, step, ordered.tolist()
        previous = labels
        centers = np.array([x[labels == j].mean(axis=0) for j in range(len(centers))])
    return None


def _kmeans(x, k, seed):
    rng = np.random.Generator(np.random.PCG64(seed))
    unique = np.unique(x, axis=0)
    attempts = []
    for _ in range(STARTS):
        fit = _lloyd(x, unique[rng.choice(len(unique), size=k, replace=False)])
        if fit is not None:
            attempts.append(fit)
    if not attempts:
        return None
    loss, labels, steps, centers = min(attempts, key=lambda fit: fit[:3])
    return dict(labels=labels, centers=centers, inertia=loss, iterations=steps,
                converged_starts=len(attempts), global_guaranteed=False)


def _cosine(x):
    norm = np.linalg.norm(x, axis=1)
    return [[None if not norm[i] or not norm[j] else
             float(np.clip((u/norm[i])@(v/norm[j]), -1, 1))
             for j, v in enumerate(x)] for i, u in enumerate(x)]


@checked
def groups(matrix, k, seed):
    if type(k) != int or not 2 <= k <= 16 or type(seed) != int or not 0 <= seed < 2**32:
        raise ValueError("integer k and seed required")
    ids = matrix["ids"]
    result = dict(ids=ids, k=k, seed=seed, starts=STARTS, update_limit=UPDATES,
                  kmeans=None, hierarchy=None, geometry=None, cosine=None)
    if not matrix["active"]:
        return dict(result, status="no_variation")
    x = weighted(matrix)
    table = distance_table(matrix["z"], matrix["weights"], 2)
    distances = table["distances"]
    result.update(geometry=table, cosine=_cosine(x))
    if len(np.unique(x, axis=0)) < k:
        return dict(result, status="insufficient_distinct_points")
    merges = linkage(squareform(np.array(distances)), method="average")
    labels = cut_tree(merges, n_clusters=[k]).ravel().tolist()
    result["hierarchy"] = dict(method="average", linkage=merges.tolist(),
                               **_partition(ids, labels, distances))
    fit = _kmeans(x, k, seed)
    if fit is None:
        return dict(result, status="no_converged_start")
    fit.update(_partition(ids, fit["labels"], distances))
    return dict(result, status="ok", kmeans=fit)

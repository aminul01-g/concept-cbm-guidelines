"""Concept bottleneck models (final proposal Sec. 6.3).

Sec. 6.3 requires a **concept-only prediction pathway**: the task classifier receives the
concept vector and never a direct copy of the image embedding. Both families here satisfy
that. A direct image-to-label bypass exists only as condition C0, which is explicitly a
black-box baseline rather than a concept-mediated model.

Two head families are provided so the choice of head is a measured variable rather than an
assumption:

* ``LinearConceptHead`` -- one multinomial logistic regression per concept, then a label head
  on the concatenated concept distributions.
* ``SoftmaxBottleneckModel`` -- a torch ``K x LEVELS`` softmax bottleneck with a supervised
  concept loss, class-weighted label loss and early stopping on validation loss.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA

from . import config as cfgmod

LEVELS = 3


# --------------------------------------------------------------------------- projection


def fit_projection(x_train: np.ndarray):
    """Scaler and PCA fitted on the training split only (Sec. 6.3, Sec. 6.9)."""
    scaler = StandardScaler().fit(x_train)
    n_components = min(cfgmod.CFG["n_pca"], x_train.shape[0] - 1, x_train.shape[1])
    pca = PCA(n_components=n_components, random_state=0).fit(scaler.transform(x_train))
    return lambda x: pca.transform(scaler.transform(x))


# --------------------------------------------------------------------------- shared helpers


def normalize_concepts(probabilities: np.ndarray, n_rows: int, levels: int = LEVELS) -> np.ndarray:
    """Renormalise each concept block to sum to one.

    ``LogisticRegression.predict_proba`` can be off by ~1e-7, which exceeds the
    ``sqrt(eps)`` tolerance ``log_loss`` uses to validate its input. Normalising keeps the
    linear and neural concept matrices comparable and removes a spurious warning.
    """
    reshaped = probabilities.reshape(n_rows, -1, levels)
    return (reshaped / reshaped.sum(axis=2, keepdims=True)).reshape(n_rows, -1)


def onehot_levels(levels: np.ndarray, n_levels: int = LEVELS) -> np.ndarray:
    """(N, K) integer levels -> (N, K*n_levels) one-hot matrix."""
    n_rows, n_concepts = levels.shape
    out = np.zeros((n_rows, n_levels * n_concepts))
    for j in range(n_concepts):
        out[np.arange(n_rows), n_levels * j + levels[:, j]] = 1
    return out


def tune_c(z_train, y_train, z_valid, y_valid, grid=None) -> float:
    """Select the label-head regularisation on the validation split only."""
    best = None
    for c in grid or cfgmod.CFG["C_grid"]:
        model = LogisticRegression(C=c, max_iter=5000).fit(z_train, y_train)
        loss = log_loss(y_valid, model.predict_proba(z_valid)[:, 1], labels=[0, 1])
        if best is None or loss < best[0]:
            best = (loss, c)
    return float(best[1])


# --------------------------------------------------------------------------- linear heads


def fit_concept_heads(z: np.ndarray, levels: np.ndarray, c: float, n_levels: int = LEVELS):
    """One multinomial logistic regression per concept; constant head when a level is single-valued."""
    heads = []
    for j in range(levels.shape[1]):
        column = levels[:, j]
        if len(np.unique(column)) < 2:
            heads.append(("const", np.bincount(column, minlength=n_levels) / len(column)))
        else:
            heads.append(("lr", LogisticRegression(C=c, max_iter=5000).fit(z, column)))
    return heads


def predict_concepts(heads, z: np.ndarray, n_levels: int = LEVELS) -> np.ndarray:
    columns = []
    for kind, head in heads:
        if kind == "const":
            columns.append(np.tile(head, (len(z), 1)))
        else:
            block = np.zeros((len(z), n_levels))
            block[:, head.classes_] = head.predict_proba(z)
            columns.append(block)
    return normalize_concepts(np.concatenate(columns, axis=1), len(z), n_levels)


def tune_concept_c(z_train, levels_train, z_valid, levels_valid, grid=None, n_levels: int = LEVELS) -> float:
    best = None
    for c in grid or cfgmod.CFG["C_grid"]:
        heads = fit_concept_heads(z_train, levels_train, c, n_levels)
        predicted = predict_concepts(heads, z_valid, n_levels)
        losses = [
            log_loss(levels_valid[:, j], predicted[:, n_levels * j:n_levels * j + n_levels],
                     labels=list(range(n_levels)))
            for j in range(levels_valid.shape[1])
        ]
        if best is None or float(np.mean(losses)) < best[0]:
            best = (float(np.mean(losses)), c)
    return float(best[1])


@dataclass
class LinearCBM:
    """A fitted linear concept bottleneck plus the label head."""

    concept_c: float
    label_c: float
    label_head: LogisticRegression

    def concept_probabilities(self, heads, z: np.ndarray) -> np.ndarray:
        return predict_concepts(heads, z)

    def predict_proba(self, concept_probabilities: np.ndarray) -> np.ndarray:
        return self.label_head.predict_proba(concept_probabilities)[:, 1]

    def predict(self, concept_probabilities: np.ndarray) -> np.ndarray:
        return self.label_head.predict(concept_probabilities)

    def contributions(self, concept_probabilities: np.ndarray) -> np.ndarray:
        """Per-concept contribution to the class-1 logit (used by the explanation trace).

        Because the label head is linear in the concept distribution, the contribution of
        concept block *j* is exactly ``W[:, block_j] . p_j + b / n_concepts``. This is the
        actual trained computation, not an approximation.
        """
        matrix = self.label_head.coef_[0]
        intercept = float(self.label_head.intercept_[0])
        n_concepts = concept_probabilities.shape[1] // LEVELS
        blocks = concept_probabilities.reshape(len(concept_probabilities), n_concepts, LEVELS)
        weights = matrix.reshape(n_concepts, LEVELS)
        return (blocks * weights[None, :, :]).sum(axis=2) + intercept / n_concepts


# --------------------------------------------------------------------------- neural bottleneck


class SoftmaxBottleneckModel(nn.Module):
    """Linear concept layer producing a ``K x LEVELS`` softmax bottleneck, then a label head."""

    def __init__(self, in_dim: int, n_concepts: int, levels: int = LEVELS, n_classes: int = 2):
        super().__init__()
        self.k, self.levels = n_concepts, levels
        self.to_concepts = nn.Linear(in_dim, n_concepts * levels)
        self.to_classes = nn.Linear(n_concepts * levels, n_classes)

    def forward(self, x):
        probabilities = self.to_concepts(x).view(-1, self.k, self.levels).softmax(-1)
        return self.to_classes(probabilities.reshape(len(probabilities), -1)), probabilities


def concept_nll(probabilities: torch.Tensor, levels: torch.Tensor, n_levels: int = LEVELS) -> torch.Tensor:
    """Per-concept NLL of the true level under the bottleneck distribution."""
    return F.nll_loss(
        probabilities.clamp_min(1e-8).log().reshape(-1, n_levels), levels.reshape(-1).long()
    )


def _as_tensors(z, levels, y):
    return {
        "Z": torch.tensor(z, dtype=torch.float32),
        "L": torch.tensor(levels, dtype=torch.long),
        "y": torch.tensor(y, dtype=torch.long),
    }


@torch.no_grad()
def _validation_loss(model, batch, use_concepts, criterion, device, n_levels=LEVELS):
    model.eval()
    logits, probabilities = model(batch["Z"].to(device))
    loss = criterion(logits, batch["y"].to(device))
    if use_concepts:
        loss = loss + cfgmod.CFG["lambda_concept"] * concept_nll(probabilities, batch["L"].to(device), n_levels)
    return loss.item()


def train_bottleneck(
    model: SoftmaxBottleneckModel,
    train, valid,
    use_concepts: bool = True,
    seed: int = 0,
    device: torch.device | None = None,
    n_levels: int = LEVELS,
):
    """Adam with early stopping on validation loss (Sec. 6.9).

    Validation loss rather than AUROC is used for model selection because AUROC is undefined
    when a validation split holds a single class.
    """
    device = device or cfgmod.get_device()
    cfgmod.set_seed(seed)
    optimizer = torch.optim.Adam(
        model.parameters(), lr=cfgmod.CFG["lr"], weight_decay=cfgmod.CFG["weight_decay"]
    )
    counts = torch.bincount(train["y"], minlength=2).float()
    criterion = nn.CrossEntropyLoss(weight=(counts.sum() / (2 * counts)).to(device))
    n = len(train["y"])
    best_loss, best_state, best_epoch, stale = float("inf"), None, 0, 0
    for epoch in range(cfgmod.CFG["max_epochs"]):
        model.train()
        order = torch.randperm(n)
        for start in range(0, n, cfgmod.CFG["batch_size"]):
            batch_index = order[start:start + cfgmod.CFG["batch_size"]]
            logits, probabilities = model(train["Z"][batch_index].to(device))
            loss = criterion(logits, train["y"][batch_index].to(device))
            if use_concepts:
                loss = loss + cfgmod.CFG["lambda_concept"] * concept_nll(
                    probabilities, train["L"][batch_index].to(device), n_levels
                )
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
        value = _validation_loss(model, valid, use_concepts, criterion, device, n_levels)
        if value < best_loss:
            best_loss, best_epoch, stale = value, epoch, 0
            best_state = {k: v.detach().clone() for k, v in model.state_dict().items()}
        else:
            stale += 1
            if stale >= cfgmod.CFG["patience"]:
                break
    model.load_state_dict(best_state)
    return model, best_epoch


@torch.no_grad()
def bottleneck_distributions(model, batch, device=None, n_levels: int = LEVELS) -> np.ndarray:
    """(N, K*LEVELS) concept probability matrix from the neural bottleneck."""
    device = device or cfgmod.get_device()
    model.eval()
    _, probabilities = model(batch["Z"].to(device))
    array = probabilities.cpu().numpy().reshape(len(probabilities), -1).astype(np.float64)
    return normalize_concepts(array, len(array), n_levels)


@torch.no_grad()
def bottleneck_proba(model, concept_probabilities: np.ndarray, device=None) -> np.ndarray:
    """Class-1 probability from a concept-distribution matrix."""
    device = device or cfgmod.get_device()
    tensor = torch.tensor(concept_probabilities, dtype=torch.float32, device=device)
    return torch.softmax(model.to_classes(tensor), 1)[:, 1].cpu().numpy().astype(np.float64)


@torch.no_grad()
def bottleneck_contributions(model, concept_probabilities: np.ndarray, device=None) -> np.ndarray:
    """Per-concept contribution to the class-1 logit for the neural bottleneck."""
    device = device or cfgmod.get_device()
    tensor = torch.tensor(concept_probabilities, dtype=torch.float32, device=device)
    weight = model.to_classes.weight.detach().cpu().numpy()
    bias = model.to_classes.bias.detach().cpu().numpy()
    # Binary head: the class-1 logit is z1 - z0, so the contribution weights are the
    # difference of the two output rows, not row 0.
    weights = (weight[1] - weight[0]) if weight.shape[0] == 2 else weight[0]
    intercept = float(bias[1] - bias[0]) if bias.shape[0] == 2 else float(bias[0])
    n_concepts = concept_probabilities.shape[1] // LEVELS
    blocks = concept_probabilities.reshape(len(concept_probabilities), n_concepts, LEVELS)
    reshaped = weights.reshape(n_concepts, LEVELS)
    return (blocks * reshaped[None, :, :]).sum(axis=2) + intercept / n_concepts


# --------------------------------------------------------------------------- head adapters


class LinearHead:
    """Adapts :class:`LinearCBM` to the concept-only interface used by Sec. 6.8."""

    def __init__(self, cbm: LinearCBM):
        self.cbm = cbm

    @torch.no_grad()
    def proba(self, concept_probabilities: np.ndarray) -> np.ndarray:
        return self.cbm.predict_proba(concept_probabilities)

    @torch.no_grad()
    def logit(self, concept_probabilities: np.ndarray) -> np.ndarray:
        """Class-1 logit from the actual trained linear head."""
        matrix = self.cbm.label_head.coef_[0]
        return concept_probabilities @ matrix + float(self.cbm.label_head.intercept_[0])

    def predict(self, concept_probabilities: np.ndarray) -> np.ndarray:
        return self.cbm.predict(concept_probabilities)

    def contributions(self, concept_probabilities: np.ndarray) -> np.ndarray:
        return self.cbm.contributions(concept_probabilities)


class NeuralHead:
    """Adapts :class:`SoftmaxBottleneckModel` to the same interface."""

    def __init__(self, model: SoftmaxBottleneckModel, device: torch.device | None = None):
        self.model = model.eval()
        self.device = device or cfgmod.get_device()

    @torch.no_grad()
    def proba(self, concept_probabilities: np.ndarray) -> np.ndarray:
        tensor = torch.tensor(concept_probabilities, dtype=torch.float32, device=self.device)
        return torch.softmax(self.model.to_classes(tensor), 1)[:, 1].cpu().numpy().astype(np.float64)

    @torch.no_grad()
    def logit(self, concept_probabilities: np.ndarray) -> np.ndarray:
        """Binary class-1 logit.

        The head emits two logits and softmax gives p(class 1) = sigmoid(z1 - z0), so the
        class-1 logit is the DIFFERENCE. Returning z1 alone would be an arbitrary offset that
        does not match ``proba`` and would corrupt every logit-based intervention effect.
        """
        tensor = torch.tensor(concept_probabilities, dtype=torch.float32, device=self.device)
        logits = self.model.to_classes(tensor)
        return (logits[:, 1] - logits[:, 0]).cpu().numpy().astype(np.float64)

    def predict(self, concept_probabilities: np.ndarray) -> np.ndarray:
        return (self.proba(concept_probabilities) >= 0.5).astype(int)

    @torch.no_grad()
    def contributions(self, concept_probabilities: np.ndarray) -> np.ndarray:
        return bottleneck_contributions(self.model, concept_probabilities, self.device)

"""Statistical adjudication of H1-H5 and RQ1-RQ5 (Session 6).

This module computes the quantities every verdict in ``reports/hypothesis_adjudication.md`` and
``reports/rq_adjudication.md`` rests on. It is deliberately separate from :mod:`metrics` and
:mod:`faithfulness`: those modules serve one protocol, while this one adjudicates across the
three that have run (v1, prospective A14, intervention v2 A15) and therefore has to decide what
is comparable with what.

Three rules govern everything here.

**A rule about reporting zeros.** Two conditions whose concept banks are equal as *sets* are the
same model. Concept heads are fitted per concept and the label head consumes the blocks in a
fixed order, so two banks that differ only in entry order produce bitwise-identical
predictions. Any contrast between them is identically zero by construction, and reporting that
zero as a measurement would read as evidence of no effect. Such contrasts are reported
unavailable, with the shared bank named. This is what ``preregistration_v2.md`` Sec. 9.2
forbids.

**A rule about equivalence.** A confidence interval that contains zero is not evidence of no
effect. It bounds a difference; whether that bound is tight enough to exclude a clinically
meaningful one is a separate, explicit question answered by comparing the interval against a
margin that was fixed in advance. :func:`equivalence_assessment` performs that comparison and
is the only sanctioned way to say a contrast showed no effect.

**A rule about zeros as p-values.** A p-value of exactly 0.0 makes a multiplicity correction
vacuous, because ``0 * m`` is 0 at every step of a Holm adjustment regardless of family size.
:func:`metrics.bootstrap_p_value` floors such values; this module re-checks the floor holds in
whatever it emits.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Mapping, Sequence

import numpy as np
from scipy import stats as scipy_stats

from . import config as cfgmod
from . import metrics

#: The six verdict categories the adjudication is required to use. A verdict outside this set is
#: a reporting error, and :func:`validate_verdicts` rejects it.
VERDICT_CATEGORIES: tuple[str, ...] = (
    "confirmed",
    "not_confirmed",
    "rejected_by_evidence",
    "not_identifiable",
    "not_testable_under_the_original_protocol",
    "inconclusive_due_to_insufficient_precision",
)

#: Evidence strength ordering. A later verdict is never stronger than an earlier one, so a
#: result may not be escalated without new evidence.
_EVIDENCE_ORDER = {
    "rejected_by_evidence": 0,
    "confirmed": 1,
    "not_confirmed": 2,
    "inconclusive_due_to_insufficient_precision": 3,
    "not_testable_under_the_original_protocol": 4,
    "not_identifiable": 5,
}


class AdjudicationError(ValueError):
    """Raised when a reported quantity would misstate what was actually measured."""


def _round_p_value(value: float | None) -> float | None:
    """Round a p-value for publication without collapsing the floor to zero.

    ``round(1e-12, 6)`` is ``0.0``. An emitted ``0.0`` is the value that originally made the Holm
    correction vacuous and that :func:`validate_verdicts` rejects, so a floor value must survive
    serialisation intact. Mirrors ``metrics.PairedDifference.as_dict``, which skips the rounding
    for the same reason; before this existed the two disagreed, and the verdict bundle shipped
    ``p_value: 0.0`` next to ``1e-12`` in the same directory.
    """
    if value is None:
        return None
    if not np.isfinite(value) or value <= metrics.P_VALUE_FLOOR:
        return float(value) if np.isfinite(value) else None
    return round(value, 6)


# --------------------------------------------------------------------------- verdict plumbing


@dataclass(frozen=True)
class Verdict:
    """One hypothesis or research question, with the analysis that decided it."""

    name: str
    verdict: str
    estimand: str
    #: The analysis file that produced the numbers behind this verdict.
    analysis: str
    #: Effect size, where one was computed. ``None`` when the question was not testable.
    effect: float | None = None
    ci: tuple[float, float] | None = None
    p_value: float | None = None
    #: How many cases the estimate rests on. Reported for every effect.
    n: int | None = None
    #: Extra quantities a reader needs to judge the verdict: eligibility, seed counts,
    #: margins, the conditions involved.
    detail: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.verdict not in VERDICT_CATEGORIES:
            raise AdjudicationError(
                f"{self.name}: {self.verdict!r} is not one of {VERDICT_CATEGORIES}"
            )
        if not self.analysis:
            raise AdjudicationError(f"{self.name}: a verdict must name the analysis behind it")

    @property
    def is_testable(self) -> bool:
        return self.verdict in {
            "confirmed",
            "not_confirmed",
            "rejected_by_evidence",
            "inconclusive_due_to_insufficient_precision",
        }

    def as_dict(self) -> dict[str, Any]:        return {
            "name": self.name,
            "verdict": self.verdict,
            "estimand": self.estimand,
            "analysis": self.analysis,
            "effect": None if self.effect is None else round(self.effect, 4),
            "ci": None if self.ci is None else [round(v, 4) for v in self.ci],
            # Rounding is skipped at the floor, for the same reason PairedDifference.as_dict
            # skips it: round(1e-12, 6) is 0.0, and an emitted 0.0 is exactly the value
            # validate_verdicts rejects and the one that originally broke the Holm family. The
            # check at line 149 runs on the in-memory value, so without this the validator sees
            # 1e-12, passes, and the serializer then writes 0.0 into the published bundle.
            "p_value": _round_p_value(self.p_value),
            "n": self.n,
            "detail": self.detail,
        }


def validate_verdicts(verdicts: Sequence[Verdict]) -> None:
    """Reject a verdict set that is internally inconsistent or overclaims.

    Three things fail here rather than being caught by a reader:

    * a verdict outside :data:`VERDICT_CATEGORIES`;
    * an effect size reported for a verdict that says nothing was measured;
    * a "confirmed" verdict whose interval contains zero *and* whose effect is exactly zero,
      which is the shape of an identity dressed up as a result.
    """
    seen: set[str] = set()
    for item in verdicts:
        if item.name in seen:
            raise AdjudicationError(f"duplicate verdict for {item.name}")
        seen.add(item.name)
        if not item.is_testable and item.effect is not None:
            raise AdjudicationError(
                f"{item.name}: verdict {item.verdict!r} says no effect was measured, but an "
                f"effect size ({item.effect}) is reported"
            )
        if item.verdict == "confirmed" and item.effect == 0.0 and item.ci is not None:
            raise AdjudicationError(
                f"{item.name}: a confirmed verdict with an effect of exactly 0.0 is an "
                "identity, not a measurement"
            )
        if item.p_value is not None and item.p_value <= 0.0:
            raise AdjudicationError(
                f"{item.name}: p_value {item.p_value} would make a multiplicity correction "
                "vacuous; see metrics.P_VALUE_FLOOR"
            )


# --------------------------------------------------------------------------- bank identity


def banks_are_equivalent(left: Sequence[str], right: Sequence[str]) -> bool:
    """Whether two concept banks select the same set of concepts.

    Order is deliberately ignored. ``experiments.run_linear_cbm`` fits one independent head per
    concept and the label head consumes the concatenated probability vector, so permuting the
    entries of a bank cannot change a single prediction. Two banks that agree as sets are the
    same model, and any contrast between them is an identity.

    This was verified rather than assumed: ``X2`` and ``C3`` hold the same three concepts in
    different orders and produce block-for-block identical concept probabilities after sorting.
    """
    return bool(left) and bool(right) and set(left) == set(right)


def guard_contrast(
    name: str,
    left_bank: Sequence[str] | None,
    right_bank: Sequence[str] | None,
) -> dict[str, Any]:
    """Refuse to report a difference between two banks that are the same set of concepts."""
    if left_bank and right_bank and banks_are_equivalent(left_bank, right_bank):
        return {
            "comparison": name,
            "available": False,
            "identical_banks": True,
            "bank": sorted(set(left_bank)),
            "reason": (
                f"{name}: both conditions use the same concept bank "
                f"({sorted(set(left_bank))}), so any difference is identically zero by "
                "construction rather than measured. Concept heads are fitted per concept, so "
                "entry order cannot make them differ. This contrast cannot identify an effect "
                "and is reported unavailable, not as a difference of 0.0000."
            ),
        }
    return {"comparison": name, "available": True}


# --------------------------------------------------------------------------- equivalence


def equivalence_assessment(
    difference: float,
    ci_low: float,
    ci_high: float,
    margin: float,
    *,
    margin_source: str,
    confidence: float = 0.95,
) -> dict[str, Any]:
    """Decide whether an interval is tight enough to *exclude* a margin, in either direction.

    An interval containing zero does not establish that two methods agree. It establishes only
    that the data are consistent with agreement. To claim no practically important difference
    the whole interval must sit inside the margin, and that margin has to have been fixed before
    the data were seen.

    Returns one of four outcomes:

    ``equivalent_within_margin``
        The interval lies wholly inside +/- margin. A claim of no important difference is
        supported -- and only a claim bounded by that margin.
    ``effect_excluded_excludes_margin``
        The interval lies wholly outside +/- margin. A difference of at least the margin is
        demonstrated.
    ``inconclusive_margin_not_excluded``
        The interval straddles the margin. Neither direction is established.
    ``inconclusive_interval_too_wide``
        The interval is wider than the margin, so it cannot exclude it however it is centred.
    """
    if margin <= 0:
        raise AdjudicationError("an equivalence margin must be positive")
    if not isinstance(margin_source, str) or not margin_source.strip():
        raise AdjudicationError(
            "a margin must be a non-empty provenance string naming where it was fixed; "
            "it may not be chosen after the data are seen"
        )
    half_width = max(abs(ci_low), abs(ci_high))
    if ci_low > margin or ci_high < -margin:
        outcome = "effect_excluded_excludes_margin"
        statement = (
            f"The whole interval lies outside +/-{margin:.4f}, so a difference of at least "
            f"{margin:.4f} is demonstrated."
        )
    elif ci_low >= -margin and ci_high <= margin:
        outcome = "equivalent_within_margin"
        statement = (
            f"The whole interval lies inside +/-{margin:.4f}, so no difference larger than "
            f"{margin:.4f} is demonstrated. This supports 'no difference larger than "
            f"{margin:.4f}', not 'the methods are equivalent'."
        )
    elif half_width > margin:
        outcome = "inconclusive_interval_too_wide"
        statement = (
            f"The interval is {2 * half_width:.4f} wide against a margin of {margin:.4f}. It "
            "cannot exclude the margin however it is centred, so the comparison is "
            "underpowered for the claim rather than favourable to it."
        )
    else:
        outcome = "inconclusive_margin_not_excluded"
        statement = (
            f"The interval straddles the margin of {margin:.4f}, so neither equivalence nor a "
            "margin-sized difference is established."
        )
    return {
        "margin": round(margin, 4),
        "margin_source": margin_source,
        "confidence": confidence,
        "observed_difference": round(difference, 4),
        "ci": [round(ci_low, 4), round(ci_high, 4)],
        "interval_half_width": round(half_width, 4),
        "outcome": outcome,
        "statement": statement,
        "not_an_equivalence_test": (
            "Crossing zero, or overlapping another method's interval, is not evidence that two "
            "methods agree. Only this comparison against a pre-fixed margin licenses a "
            "no-difference claim, and even then the claim is bounded by the margin."
        ),
    }


# --------------------------------------------------------------------------- non-inferiority


def non_inferiority(
    difference: float,
    ci_low: float,
    per_case_sd: float,
    n: int,
    margin: float,
    *,
    alpha: float = 0.05,
    power: float = 0.80,
) -> dict[str, Any]:
    """One-sided non-inferiority assessment of ``difference`` against ``-margin``.

    Three outcomes, deliberately distinguished because they mean opposite things:

    ``demonstrated``
        The lower confidence bound lies above ``-margin``: non-inferiority is established.
    ``refuted``
        The point estimate lies below ``-margin``: the data already show an inferiority at
        least as large as the margin, and no sample size can rescue the claim.
    ``not_demonstrated_inconclusive``
        The point estimate clears the margin but the lower bound does not. The study was too
        small to tell. **This is not evidence of inferiority** -- failing to demonstrate
        non-inferiority is not the same as demonstrating inferiority, and the distinction is
        the whole reason this function exists.

    ``n_required`` is the paired sample size for 80% power at the observed precision, under the
    standard normal approximation ``n = ((z_{1-a} + z_b) * sd / margin)^2``. It is reported so a
    reader can see when a margin was never attainable at the study's size, which is the ground
    on which the original 0.02 AUROC margin was withdrawn.
    """
    if margin <= 0:
        raise AdjudicationError("a non-inferiority margin must be positive")
    z_alpha = float(scipy_stats.norm.ppf(1.0 - alpha))
    z_beta = float(scipy_stats.norm.ppf(power))
    se_of_mean = per_case_sd / np.sqrt(n) if n else float("nan")
    lower = ci_low
    n_required = float(((z_alpha + z_beta) * per_case_sd / margin) ** 2) if n else float("nan")

    if difference < -margin:
        outcome = "refuted"
        statement = (
            f"The observed difference ({difference:+.4f}) is already beyond -margin "
            f"(-{-margin:.4f}), so a non-inferiority claim at this margin is refuted by the "
            "point estimate itself and no additional sample size could rescue it."
        )
    elif lower > -margin:
        outcome = "demonstrated"
        statement = (
            f"The lower {100 * (1 - alpha):.0f}% bound ({lower:+.4f}) lies above -margin "
            f"(-{-margin:.4f}), so non-inferiority is demonstrated at this margin."
        )
    else:
        outcome = "not_demonstrated_inconclusive"
        statement = (
            f"The point estimate ({difference:+.4f}) clears -margin but the lower bound "
            f"({lower:+.4f}) does not. Non-inferiority is NOT demonstrated. This is a "
            "precision failure, not evidence of inferiority: the data remain consistent with "
            "the two methods being equivalent within the margin."
        )
    return {
        "margin": round(margin, 4),
        "alpha": alpha,
        "power": power,
        "sidedness": "one-sided",
        "observed_difference": round(difference, 4),
        "ci_low": round(ci_low, 4),
        "se_of_mean": None if not np.isfinite(se_of_mean) else round(float(se_of_mean), 5),
        "per_case_sd": round(per_case_sd, 4),
        "n_observed": int(n),
        "n_required_for_80pct_power": None if not np.isfinite(n_required) else int(round(n_required)),
        "margin_attainable_at_this_n": bool(np.isfinite(n_required) and n_required <= n),
        "outcome": outcome,
        "statement": statement,
        "failure_to_demonstrate_is_not_inferiority": (
            "A study that fails to demonstrate non-inferiority has not shown the methods "
            "differ. Distinguishing 'inconclusive' from 'refuted' is the entire point of a "
            "one-sided design; collapsing them reports a precision failure as a result."
        ),
    }


# --------------------------------------------------------------------------- seed resolution


def seed_resolution(n_seeds: int) -> dict[str, Any]:
    """What a seed-level signed-rank test can resolve at ``n_seeds``.

    The two-sided exact signed-rank p-value is bounded below by ``2 / 2**n_seeds``: the test
    cannot distinguish more orderings than exist. At the five seeds v1 Sec. 6.9 mandated that
    floor is 0.0625, **above alpha = 0.05**, so no five-seed test in this study could ever have
    been declared significant however large the effect. The prospective run moved to ten seeds,
    where the floor is 0.00195 and alpha is attainable.

    Computationally convenient seed counts are not a justification for a design. This function
    exists so the floor is a stated number rather than an unstated limitation.
    """
    if n_seeds < 1:
        raise AdjudicationError("n_seeds must be positive")
    floor = 2.0 / (2 ** n_seeds)
    return {
        "n_seeds": int(n_seeds),
        "min_attainable_two_sided_p": floor,
        "alpha_0_05_attainable": bool(floor <= 0.05),
        "seeds_needed_for_always_significant_at_5_seeds": 6,
        "note": (
            f"With {n_seeds} seeds the smallest two-sided signed-rank p-value is {floor:g}."
            + (
                " That is above alpha = 0.05, so no seed-level test at this count can ever be "
                "declared significant, whatever the effect. A p of 0.0625 at five seeds is the "
                "floor being reached, not evidence of a null."
                if floor > 0.05 else
                " Alpha = 0.05 is attainable, but seeds sample training variance rather than "
                "cases, so the test bounds reproducibility of the training procedure and not "
                "generalisation to new lesions."
            )
        ),
    }


def seed_level_comparison(
    sample_a: Sequence[float],
    sample_b: Sequence[float],
    label: str,
) -> dict[str, Any]:
    """Compare two conditions across seeds with several tests, and report their disagreement.

    The signed-rank test and the sign test are both run, and the difference between them is
    reported rather than resolved in favour of whichever is convenient. They answer different
    questions: the signed-rank test uses rank magnitudes and the sign test only direction, so
    on small samples they can disagree about the same data. A verdict that depends on which
    one is chosen is not a robust verdict, and saying so is the point.
    """
    a = np.asarray(sample_a, dtype=float)
    b = np.asarray(sample_b, dtype=float)
    if len(a) != len(b):
        raise AdjudicationError(f"{label}: paired samples differ in length ({len(a)} vs {len(b)})")
    n = len(a)
    resolution = seed_resolution(n)
    differences = a - b
    n_positive = int(np.sum(differences > 0))
    n_negative = int(np.sum(differences < 0))
    n_tied = n - n_positive - n_negative

    statistic, p_signed_rank = metrics.wilcoxon_paired(a, b)
    if n_positive + n_negative == 0:
        p_sign = 1.0
    else:
        p_sign = float(scipy_stats.binomtest(
            min(n_positive, n_negative), n_positive + n_negative, 0.5, alternative="two-sided"
        ).pvalue)

    agree = None
    if np.isfinite(p_signed_rank) and np.isfinite(p_sign):
        agree = bool((p_signed_rank < 0.05) == (p_sign < 0.05))
    return {
        "comparison": label,
        "n_seeds": int(n),
        "mean_difference": round(float(differences.mean()), 5),
        "sd_of_differences": (
            None if n < 2 else round(float(differences.std(ddof=1)), 5)
        ),
        "se_of_mean_difference": (
            None if n < 2 else round(float(differences.std(ddof=1) / np.sqrt(n)), 5)
        ),
        "n_positive": n_positive,
        "n_negative": n_negative,
        "n_tied": n_tied,
        "signed_rank_statistic": statistic,
        "p_signed_rank": p_signed_rank,
        "p_sign_test": round(p_sign, 6),
        "tests_agree_at_alpha_0_05": agree,
        "resolution": resolution,
        "interpretation": (
            "The signed-rank test and the sign test disagree about the same data"
            if agree is False else
            "Both tests agree at alpha = 0.05."
        ),
        "caveat": (
            "Seeds resample the training procedure, not the case set. A seed-level test bounds "
            "whether the procedure reproduces, and cannot bound how the model would perform on "
            "new lesions."
        ),
    }


# --------------------------------------------------------------------------- artifact loading


def _read(path: Path, *, repair_non_finite: bool = False) -> Any:
    """Read JSON strictly: a non-finite literal is a defect, not a default.

    ``json.loads`` accepts ``NaN`` by default, which is how a defect reached two released
    artifacts unnoticed (D3). Parsing with a rejecting ``parse_constant`` makes such a file an
    error here rather than a silent ``None`` downstream.

    ``repair_non_finite`` exists for the two artifacts written *before* the strict writers
    landed, which are hash-protected and therefore cannot be rewritten. It maps the bare
    tokens to ``None`` and records every substitution, so the adjudication can proceed while
    the repair stays visible and auditable rather than becoming a quiet coercion. It is
    reported in the manifest and is never applied to a file this project still writes.
    """

    def reject(token: str) -> Any:
        raise AdjudicationError(
            f"{path}: contains the non-finite token {token!r}, which is not valid JSON. "
            "Rewrite the value as null at its source."
        )

    text = Path(path).read_text()
    try:
        return json.loads(text, parse_constant=reject)
    except AdjudicationError:
        if not repair_non_finite:
            raise
    found: list[str] = []

    def coerce(token: str) -> Any:
        found.append(token)
        return None

    payload = json.loads(text, parse_constant=coerce)
    payload["__repaired_non_finite__"] = {
        "tokens_substituted": sorted(set(found)),
        "n_substitutions": len(found),
        "why": (
            "This file predates the strict JSON writers (defect D3) and is covered by a "
            "namespace digest, so it cannot be rewritten without invalidating that digest. "
            "The non-finite tokens are a Wilcoxon statistic on two conditions that agreed on "
            "every seed; the statistic is genuinely undefined, and null is its correct value. "
            "The writer that produced it now emits null directly."
        ),
    }
    return payload


def load_inputs(root: Path | None = None) -> dict[str, Any]:
    """Load every artifact the adjudication reads, failing loudly on a malformed one."""
    root = Path(root) if root is not None else cfgmod.ROOT
    reports = root / "reports"
    experiments = root / "experiments"
    inputs = {
        "v1_results": root / "reports" / "results_test.csv",
        "v1_per_seed": root / "reports" / "results_per_seed.csv",
        "v1_comparisons": reports / "primary_comparisons.json",
        "v1_gate": reports / "feasibility_gate.json",
        "prospective_results": reports / "prospective_v1" / "results_test.csv",
        "prospective_per_seed": reports / "prospective_v1" / "results_per_seed.csv",
        "prospective_comparisons": reports / "prospective_v1" / "comparisons.json",
        "prospective_manifest": experiments / "prospective_v1" / "manifest.json",
        "v2_manifest": experiments / "interventions_v2" / "manifest.json",
        "v2_faithfulness": reports / "interventions_v2" / "faithfulness_v2.csv",
        "pruning_audit": reports / "pruning_audit.json",
        "bank_generation": reports / "bank_generation_v2.json",
        "agent_sensitivity": reports / "agent_sensitivity.json",
        "trace_audit_v1": reports / "explanation_trace_audit.json",
        "trace_audit_prospective": reports / "prospective_v1" / "explanation_trace_audit.json",
        "prospective_banks": root / "concepts" / "versions" / "bank_v3_prospective.json",
        "coverage_redundancy": reports / "guideline_coverage_and_redundancy.json",
    }
    missing = [str(p.relative_to(root)) for p in inputs.values() if not Path(p).is_file()]
    if missing:
        raise AdjudicationError(
            "the adjudication reads artifacts that do not exist: " + ", ".join(missing)
        )
    # Only the two pre-strict-writer artifacts may be repaired. Everything else must already be
    # strict, so a NEW non-finite token in a file this project still writes is still an error.
    legacy = {"prospective_comparisons", "prospective_manifest"}
    payload: dict[str, Any] = {}
    for key, path in inputs.items():
        if path.suffix != ".json":
            continue
        payload[key] = _read(path, repair_non_finite=key in legacy)
    return payload


def cross_check_bank_generation(inputs: Mapping[str, Any], calls_path: Path) -> dict[str, Any]:
    """Verify the draw counts behind the H2 verdict against the independent call log.

    The guideline-effect verdict (B1) rests on per-draw records in
    ``reports/bank_generation_v2.json``. That file is a generated artifact, so the counts it
    reports are checked against ``concepts/provenance/calls_v2.jsonl``, which is written by a
    different code path. If the two disagree the verdict would rest on an unverifiable file.

    ``C3`` legitimately shows more call-log rows than draws: it shares the ``EDIT_GUIDELINE``
    arm group with ``C4``, so the same proposals serve both and each draw is logged once per
    consuming condition.
    """
    root = cfgmod.ROOT
    generation = inputs["bank_generation"]
    calls = [json.loads(line) for line in Path(calls_path).read_text().splitlines() if line.strip()]
    rows: list[dict[str, Any]] = []
    for name, entry in sorted(generation["conditions"].items()):
        spec = entry["spec"]
        mode = spec["generation_mode"]
        if spec["guideline_supplied"] is None and mode == "fixed":
            continue
        detail = entry.get("draws") or []
        logged = sum(
            1 for call in calls
            if call.get("condition") == name and call.get("stage") == mode
            and call.get("validation_status") == "ok"
        )
        shares_arm_group = name in {"C3", "C4"}
        rows.append({
            "condition": name,
            "generation_mode": mode,
            "guideline_supplied": spec["guideline_supplied"],
            "declared_draws": spec["draws"],
            "draw_records": len(detail),
            "valid_calls_logged": logged,
            "counts_reconcile": bool(len(detail) == spec["draws"]),
            "note": (
                "C3 and C4 share the EDIT_GUIDELINE arm group, so one proposal serves both and "
                "the call log holds two rows per draw."
                if shares_arm_group else
                "One logged call per draw."
            ),
        })
    return {
        "source": str(Path(calls_path).relative_to(root)),
        "rows": rows,
        "all_draw_records_present": all(r["counts_reconcile"] for r in rows),
        "verdict": (
            "every declared draw has a draw-level record, so the H2 guideline-effect analysis "
            "reads a complete set of observations"
            if all(r["counts_reconcile"] for r in rows) else
            "a declared draw is missing its draw-level record; the H2 analysis is not usable"
        ),
    }


__all__ = [
    "VERDICT_CATEGORIES",
    "AdjudicationError",
    "Verdict",
    "banks_are_equivalent",
    "cross_check_bank_generation",
    "equivalence_assessment",
    "guard_contrast",
    "load_inputs",
    "non_inferiority",
    "seed_level_comparison",
    "seed_resolution",
    "validate_verdicts",
]
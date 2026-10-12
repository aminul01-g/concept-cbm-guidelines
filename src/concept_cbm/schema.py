"""Guideline-referenced concept schema (final proposal Sec. 6.2).

Every concept is a structured record with the ten fields the proposal requires:
``concept_id``, ``name``, ``definition``, ``allowed_values``, ``guideline_source``,
``visual_evidence``, ``annotation_source``, ``evaluation_method``, ``status`` and
``decision_record``.

A concept is never treated as empirically validated merely because an LLM mapped it to a
guideline (Sec. 6.2). Concepts without ground-truth labels may take part in coverage
audits but never in supervised concept-accuracy calculations, which is enforced here by
``ConceptRecord.validate``.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any, Literal, Mapping, Sequence

Status = Literal["proposed", "accepted", "revised", "rejected", "pruned"]

#: Ordered levels used by every Derm7pt checklist concept.
LEVEL_NAMES: tuple[str, str, str] = ("absent", "typical_or_regular", "atypical_or_irregular")

#: Concepts the agent is permitted to operate on. The agent may only touch concepts that
#: have a usable annotation, because Sec. 6.2 forbids supervised evaluation of the rest.
ANNOTATED_CONCEPT_IDS: tuple[str, ...] = (
    "pigment_network",
    "streaks",
    "pigmentation",
    "regression_structures",
    "dots_and_globules",
    "blue_whitish_veil",
    "vascular_structures",
)

#: Score weight of each criterion in the seven-point checklist. Argenziano et al. (1998)
#: assign 2 points to each major criterion and 1 to each minor criterion.
#:
#: CITATION VERIFIED 2026-10-11 -- DOI 10.1001/archderm.134.12.1563, PMID 9875194,
#: Arch Dermatol 1998;134(12):1563-1570. Resolved by exact-identifier lookup and recorded in
#: ``reports/citation_verification.json`` (key "Argenziano", VERIFIED). The weighting is
#: independently confirmed twice over: by the dataset's own ``seven_point_score`` field, whose
#: residual after the six non-vascular contributions is exactly +2 for ``dotted`` and
#: ``linear irregular`` and exactly 0 for every other vascular subtype; and by the upstream
#: ``derm7pt/dataset.py`` per-level scoring tables.
#:
#: NOTE: the 1998 paper is the *dermoscopic* (epiluminescence microscopy) checklist. A distinct
#: naked-eye seven-point checklist originating with MacKie/Glasgow uses different features. Always
#: name the edition; see ``reports/guideline_provenance_audit.md``.
#: IMPLEMENTATION_PLAN.md Sec. 7 carried the same pointer before it was deleted in 3b6c87c;
#: see reports/artifact_recovery_log.md.
MAJOR_CRITERIA: frozenset[str] = frozenset(
    {"atypical_pigment_network", "blue_whitish_veil", "atypical_vascular_pattern"}
)


def criterion_weight(criterion_id: str) -> int:
    """Points contributed by a seven-point criterion."""
    return 2 if criterion_id in MAJOR_CRITERIA else 1


#: Surface forms an *authored* concept name may take for the same underlying concept.
#:
#: This exists for exactly one procedure: projecting a freely-authored concept bank onto the
#: set of concepts the dataset actually annotates, so that an unconstrained arm can be scored
#: at all. It is never shown to a model. Its purpose and its constraints are:
#:
#: * it is FIXED BEFORE any generation and is not tuned afterwards, because tuning an alias
#:   list until a particular bank's concepts match is the same as inserting concepts by hand;
#: * it is identical for every condition, so it cannot favour one arm;
#: * a concept with no alias hit is reported as unmatched rather than force-matched, and is
#:   recorded as such in the audit log.
#:
#: The aliases restate published criterion vocabulary. That is acceptable precisely because the
#: matcher is a fixed post-hoc projection and not part of any model's input: the unconstrained
#: arm never sees a guideline term, a candidate list, or an alias.
CONCEPT_MATCH_ALIASES: dict[str, tuple[str, ...]] = {
    "pigment_network": ("pigment network", "network of pigment", "pigmentary network", "network"),
    "streaks": ("streaks", "radial streaming", "radial streaks", "streaking", "pseudopods"),
    "pigmentation": ("pigmentation", "pigment distribution", "colour distribution",
                     "color distribution", "pigment pattern"),
    "regression_structures": ("regression", "regression structures", "regression areas",
                              "regression structures present", "white structures", "blue areas"),
    "dots_and_globules": ("dots and globules", "dots", "globules", "dots & globules",
                          "round to oval structures", "globular structures"),
    "blue_whitish_veil": ("blue white veil", "blue whitish veil", "blue-white veil",
                          "veil", "structureless blue white area", "blue white area"),
    "vascular_structures": ("vascular structures", "vascular pattern", "blood vessels",
                            "vessels", "atypical vascular pattern", "vascular morphology"),
}


def match_aliases(concept_id: str) -> tuple[str, ...]:
    """Every surface form ``concept_id`` may be recognised by, longest first.

    Longest-first ordering makes the exact-name pass deterministic: a bank containing both
    "blue white veil" and "veil" resolves to the more specific form rather than to whichever
    entry happens to be tested first.
    """
    record_aliases = CONCEPT_MATCH_ALIASES.get(concept_id, ())
    return tuple(sorted({concept_id.replace("_", " "), *record_aliases}, key=lambda s: (-len(s), s)))


@dataclass(frozen=True)
class GuidelineSource:
    """Verified provenance for a guideline criterion (Sec. 6.2 ``guideline_source``)."""

    guideline: str
    edition: str
    criterion_id: str
    criterion_name: str
    source_section: str
    verified: bool = False
    #: How ``verified`` was established, or why it could not be. Set when the citation is
    #: resolved by exact identifier; absent means the provenance was never independently checked.
    verification_route: str | None = None

    def as_text(self) -> str:
        return f"{self.guideline} ({self.edition}), {self.criterion_name} [{self.source_section}]"


@dataclass
class ConceptRecord:
    """One concept, with every field the proposal's schema requires."""

    concept_id: str
    name: str
    definition: str
    allowed_values: list[str]
    guideline_source: GuidelineSource
    visual_evidence: str
    annotation_source: str | None
    evaluation_method: str
    status: Status = "proposed"
    decision_record: str = ""
    metadata: dict[str, Any] = field(default_factory=dict)

    @property
    def is_annotated(self) -> bool:
        """True when a dataset field can supervise this concept.

        Sec. 6.2: concepts without ground-truth labels must not enter supervised
        concept-accuracy calculations.
        """
        return self.annotation_source is not None

    @property
    def score_weight(self) -> int:
        return criterion_weight(self.guideline_source.criterion_id)

    def validate(self) -> None:
        """Raise ``ValueError`` if the record violates the schema.

        Enforces Sec. 6.2: an unannotated concept may not declare a supervised
        concept-accuracy evaluation method.
        """
        required = {
            "concept_id": self.concept_id,
            "name": self.name,
            "definition": self.definition,
            "visual_evidence": self.visual_evidence,
            "evaluation_method": self.evaluation_method,
        }
        missing = [field_name for field_name, value in required.items() if not value]
        if missing:
            raise ValueError(f"{self.concept_id or '<unnamed>'}: empty required field(s) {missing}")
        if not self.allowed_values:
            raise ValueError(f"{self.concept_id}: allowed_values must not be empty")
        if not self.guideline_source.criterion_id:
            raise ValueError(f"{self.concept_id}: guideline_source.criterion_id is required")
        if not self.is_annotated and "accuracy" in self.evaluation_method.lower():
            raise ValueError(
                f"{self.concept_id}: unannotated concepts may not use a supervised accuracy "
                "metric (Sec. 6.2); use a coverage or qualitative audit instead"
            )
        if self.status not in ("proposed", "accepted", "revised", "rejected", "pruned"):
            raise ValueError(f"{self.concept_id}: invalid status {self.status!r}")

    def to_dict(self) -> dict[str, Any]:
        record = asdict(self)
        record["guideline_source"] = asdict(self.guideline_source)
        record["score_weight"] = self.score_weight
        return record


def _source(criterion_id: str, name: str, section: str) -> GuidelineSource:
    """Provenance for one checklist criterion.

    ``verified`` became true on 2026-10-11 when the checklist citation resolved by exact
    identifier to DOI 10.1001/archderm.134.12.1563 (PMID 9875194). Until then this field was
    ``False`` on every concept, which is why it is set from one place: flipping it per record
    would let the seven drift apart, and a concept claiming verified provenance that its
    guideline does not support is worse than one claiming none.

    ``edition`` names the *dermoscopic* (ELM) checklist explicitly. A distinct naked-eye
    seven-point checklist exists with different features; conflating the two is a substantive
    error, not a naming preference. See ``reports/guideline_provenance_audit.md``.
    """
    return GuidelineSource(
        guideline="dermoscopic (ELM) seven-point checklist for melanoma",
        edition=(
            "Argenziano et al. 1998, Arch Dermatol 134(12):1563-1570 "
            "(DOI 10.1001/archderm.134.12.1563; PMID 9875194); "
            "conditioning text is the summary in configs/guidelines/derm7pt_seven_point.md"
        ),
        criterion_id=criterion_id,
        criterion_name=name,
        source_section=section,
        verified=True,
        verification_route=(
            "CrossRef exact-identifier lookup 2026-10-11 (title, first author and year all "
            "agree); corroborated by PubMed 9875194 and the upstream derm7pt README"
        ),
    )


#: The Derm7pt concept schema. Definitions are operational: they state what a human must be
#: able to see for a level to be assigned, so that the encoding rule can be audited against
#: the dataset vocabulary printed by ``list_concept_vocabulary``.
_DERM7PT_SCHEMA: tuple[ConceptRecord, ...] = (
    ConceptRecord(
        concept_id="pigment_network",
        name="Pigment network",
        definition="Presence and atypia of the pigment network: 0 absent, 1 typical, 2 atypical.",
        allowed_values=list(LEVEL_NAMES),
        guideline_source=_source("atypical_pigment_network", "Atypical pigment network", "major criteria"),
        visual_evidence="Network of pigmented lines and holes visible across the lesion.",
        annotation_source="Derm7pt meta.csv column 'pigment_network'",
        evaluation_method="per-concept accuracy and macro F1 against the annotated level",
        status="accepted",
        decision_record="Seeded from the seven-point checklist; every checklist item is annotated.",
    ),
    ConceptRecord(
        concept_id="streaks",
        name="Streaks",
        definition="Presence and regularity of radial streaming: 0 absent, 1 regular, 2 irregular.",
        allowed_values=list(LEVEL_NAMES),
        guideline_source=_source("irregular_streaks", "Irregular streaks", "minor criteria"),
        visual_evidence="Radial linear structures at the lesion edge.",
        annotation_source="Derm7pt meta.csv column 'streaks'",
        evaluation_method="per-concept accuracy and macro F1 against the annotated level",
        status="accepted",
        decision_record="Seeded from the seven-point checklist; every checklist item is annotated.",
    ),
    ConceptRecord(
        concept_id="pigmentation",
        name="Pigmentation",
        definition="Distribution and regularity of pigmentation: 0 absent, 1 diffuse/localized regular, "
                   "2 diffuse/localized irregular.",
        allowed_values=list(LEVEL_NAMES),
        guideline_source=_source("irregular_pigmentation", "Irregular pigmentation", "minor criteria"),
        visual_evidence="Relative concentration of pigment across the lesion and its border.",
        annotation_source="Derm7pt meta.csv column 'pigmentation'",
        evaluation_method="per-concept accuracy and macro F1 against the annotated level",
        status="accepted",
        decision_record="Seeded from the seven-point checklist; every checklist item is annotated.",
    ),
    ConceptRecord(
        concept_id="regression_structures",
        name="Regression structures",
        definition="Regression areas present: 0 absent, 1 present. White areas, blue areas and "
                   "combinations all map to 1 because the checklist scores presence, not type.",
        allowed_values=["absent", "present"],
        guideline_source=_source("regression_structures", "Regression structures", "minor criteria"),
        visual_evidence="Whitish or bluish areas of structure loss within the lesion.",
        annotation_source="Derm7pt meta.csv column 'regression_structures'",
        evaluation_method="per-concept accuracy and macro F1 against the annotated level",
        status="accepted",
        decision_record="Seeded from the seven-point checklist; every checklist item is annotated.",
    ),
    ConceptRecord(
        concept_id="dots_and_globules",
        name="Dots and globules",
        definition="Presence and regularity of dots and globules: 0 absent, 1 regular, 2 irregular.",
        allowed_values=list(LEVEL_NAMES),
        guideline_source=_source("irregular_dots_and_globules", "Irregular dots and globules", "minor criteria"),
        visual_evidence="Round-to-oval pigmented structures, roughly uniform or irregular in size.",
        annotation_source="Derm7pt meta.csv column 'dots_and_globules'",
        evaluation_method="per-concept accuracy and macro F1 against the annotated level",
        status="accepted",
        decision_record="Seeded from the seven-point checklist; every checklist item is annotated.",
    ),
    ConceptRecord(
        concept_id="blue_whitish_veil",
        name="Blue-whitish veil",
        definition="Presence of a blue-whitish veil: 0 absent, 1 present.",
        allowed_values=["absent", "present"],
        guideline_source=_source("blue_whitish_veil", "Blue-whitish veil", "major criteria"),
        visual_evidence="Structureless blue-white pigmentation obscuring the lesion.",
        annotation_source="Derm7pt meta.csv column 'blue_whitish_veil'",
        evaluation_method="per-concept accuracy and macro F1 against the annotated level",
        status="accepted",
        decision_record="Seeded from the seven-point checklist; every checklist item is annotated.",
    ),
    ConceptRecord(
        concept_id="vascular_structures",
        name="Vascular structures",
        definition="Presence and atypia of vascular structures: 0 absent, 1 present, 2 atypical "
                   "(dotted or linear irregular). Note that arborizing, comma, hairpin and wreath "
                   "vessels are present but are NOT atypical under this checklist: the published "
                   "score credits them 0 points. See data.ENCODING_TABLE.",
        allowed_values=list(LEVEL_NAMES),
        guideline_source=_source("atypical_vascular_pattern", "Atypical vascular pattern", "major criteria"),
        visual_evidence="Arborizing, dotted, comma, hairpin, linear-irregular or wreath vessels.",
        annotation_source="Derm7pt meta.csv column 'vascular_structures'",
        evaluation_method="per-concept accuracy and macro F1 against the annotated level",
        status="accepted",
        decision_record="Seeded from the seven-point checklist; every checklist item is annotated. "
                       "Atypical set narrowed to the subtypes the published score actually credits, "
                       "established by residual analysis against seven_point_score (audit F1).",
    ),
)

SCHEMA_VERSION = "1.0.0"

#: Canonical declaration order of the schema.
_DERM7PT_SCHEMA_ORDER: tuple[str, ...] = tuple(r.concept_id for r in _DERM7PT_SCHEMA)


def load_schema() -> dict[str, ConceptRecord]:
    """The active concept schema keyed by ``concept_id``."""
    return {record.concept_id: record for record in _DERM7PT_SCHEMA}


def concept_ids(records: Sequence[ConceptRecord] | Mapping[str, ConceptRecord] | None = None) -> list[str]:
    """Concept ids in schema order.

    Accepts either a sequence of records or a ``{concept_id: record}`` mapping, so callers
    can pass ``load_schema()`` directly without unpacking it first.
    """
    if records is None:
        pool: Sequence[ConceptRecord] = list(_DERM7PT_SCHEMA)
    elif isinstance(records, Mapping):
        pool = [records[cid] for cid in _DERM7PT_SCHEMA_ORDER if cid in records]
    else:
        pool = list(records)
    return [record.concept_id for record in pool]


def annotated_concept_ids() -> list[str]:
    """Concept ids the agent is permitted to propose, revise or prune."""
    return [cid for cid in ANNOTATED_CONCEPT_IDS]


def validate_schema(records: dict[str, ConceptRecord]) -> None:
    """Validate every record and the schema as a whole."""
    if not records:
        raise ValueError("concept schema is empty")
    seen_criteria: dict[str, str] = {}
    for concept_id, record in records.items():
        if record.concept_id != concept_id:
            raise ValueError(f"schema key {concept_id!r} does not match record id {record.concept_id!r}")
        record.validate()
        criterion = record.guideline_source.criterion_id
        if criterion in seen_criteria:
            raise ValueError(
                f"criterion {criterion!r} is claimed by both {seen_criteria[criterion]!r} and {concept_id!r}; "
                "each criterion must map to at most one concept"
            )
        seen_criteria[criterion] = concept_id


def guideline_coverage(
    records: dict[str, ConceptRecord],
    criteria: Sequence[str],
) -> dict[str, Any]:
    """Fraction of predefined applicable criteria represented by accepted concepts (Sec. 7).

    Measures vocabulary coverage only. It is not evidence of clinical validity, and it is
    reported as such.
    """
    accepted = {r.guideline_source.criterion_id for r in records.values() if r.status == "accepted"}
    covered = [c for c in criteria if c in accepted]
    missing = [c for c in criteria if c not in accepted]
    return {
        "criteria_total": len(criteria),
        "criteria_covered": len(covered),
        "coverage": len(covered) / len(criteria) if criteria else 0.0,
        "covered": covered,
        "missing": missing,
    }


def write_schema(records: dict[str, ConceptRecord], directory: Path) -> Path:
    """Persist the schema to ``concepts/schema/`` as JSON."""
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / f"concept_schema_v{SCHEMA_VERSION}.json"
    payload = {
        "schema_version": SCHEMA_VERSION,
        "levels": list(LEVEL_NAMES),
        "concepts": [records[cid].to_dict() for cid in concept_ids(records)],
    }
    path.write_text(json.dumps(payload, indent=2))
    return path


def load_schema_file(path: Path) -> dict[str, ConceptRecord]:
    """Read a persisted schema back into records."""
    payload = json.loads(Path(path).read_text())
    records: dict[str, ConceptRecord] = {}
    for item in payload["concepts"]:
        source = GuidelineSource(**item["guideline_source"])
        item = {k: v for k, v in item.items() if k not in ("guideline_source", "score_weight")}
        records[item["concept_id"]] = ConceptRecord(guideline_source=source, **item)
    return records

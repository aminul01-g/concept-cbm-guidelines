"""Session 8: the evidence package, the frozen namespace, and the report generators.

Every test here guards something that failed at least once during Session 8, or something whose
absence would let a wrong claim pass unnoticed.

1. The ``prospective_v1`` namespaces are byte-identical. The rerun writes beside them, never
   into them, and the ledger asserts it; this asserts it independently of the ledger.
2. The checkpoint round-trip reproduces the fitted model. This caught a sigmoid/softmax
   confusion that made concept blocks silently wrong (PD-35).
3. The run ledger records every stage, including failures, and its classification follows from
   what actually ran.
4. The generated report contains no hand-typed number: every AUROC it prints is present in the
   artifact it claims to read.
5. The status table reports ``complete`` only where the artifact exists.
6. The documentation guard scans this file without tripping over its own description.
"""

from __future__ import annotations

import importlib.util
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from concept_cbm import confirmatory as confmod          # noqa: E402
from concept_cbm import data as datamod                   # noqa: E402
from concept_cbm import provenance as provenancemod       # noqa: E402

CONFIG = ROOT / "configs/prospective_v2.json"
LEDGER = ROOT / "reports/experiment_run_manifest.json"
REPORT = ROOT / "reports/prospective_experiment_report.md"
STATUS = ROOT / "reports/experiment_status_table.md"

pytestmark = pytest.mark.skipif(
    not LEDGER.is_file(),
    reason="the Session 8 evidence package has not been built; run scripts/run_evidence_package.py",
)


@pytest.fixture(scope="module")
def config() -> dict:
    return json.loads(CONFIG.read_text())


@pytest.fixture(scope="module")
def ledger() -> dict:
    return json.loads(LEDGER.read_text())


@pytest.fixture(scope="module")
def bundle():
    """The corrected bundle, built once: the feature cache makes this cheap but not free."""
    primary, _, _ = datamod.load_datasets()
    return confmod.build_bundle(primary), primary


# --------------------------------------------------------------------------- 1. isolation


class TestFrozenNamespacesAreUntouched:
    """The rerun writes beside the Sessions 4-7 results, never into them."""

    def test_prospective_v1_digests_match_the_ledger(self, ledger: dict) -> None:
        after = ledger["protected_namespaces"]["after"]
        for name, digest in after.items():
            assert provenancemod.digest_tree(ROOT / name) == digest, (
                f"{name} has changed since the run recorded its digest. The Sessions 4-7 "
                "prospective result is a historical result and must not be rewritten."
            )

    def test_the_two_prospective_namespaces_coexist(self, config: dict) -> None:
        for namespace in ("reports/prospective_v1", "reports/prospective_v2"):
            assert (ROOT / namespace).is_dir(), f"{namespace} is missing"
        assert config["outputs"]["report_dir"] == "reports/prospective_v2"

    def test_the_v1_config_is_untouched_by_the_v2_run(self) -> None:
        v1 = json.loads((ROOT / "configs/prospective_v1.json").read_text())
        assert v1["outputs"]["namespace"] == "prospective_v1"
        assert v1["training"]["seeds"] == json.loads(CONFIG.read_text())["training"]["seeds"], (
            "v2 claims to carry v1's values unchanged. If the seeds differ, the two runs are "
            "not the same protocol executed twice and must not be compared as such."
        )


# --------------------------------------------------------------------------- 2. checkpoints


class TestCheckpointsRoundTrip:
    """A checkpoint that cannot reproduce the fitted model is worse than none: it is trusted."""


    def test_every_exported_checkpoint_reproduces_its_condition(self, bundle, config) -> None:
        bundle, _ = bundle
        directory = ROOT / config["training"]["checkpoints"]["directory"]
        index = json.loads((directory / "index.json").read_text())
        ids = datamod.concept_ids()
        banks = json.loads((ROOT / config["banks"]["source"]).read_text())["banks"]

        checked = 0
        for name, record in index["conditions"].items():
            if not record.get("exported"):
                continue
            arrays = confmod.load_checkpoint(directory, name)
            space = record["input_space"]
            if space == "projected_features":
                reference, _hp, model = confmod.run_black_box(bundle)
                expected = model.predict_proba(bundle.z["test"])[:, 1]
                levels = None
            elif space == "onehot_true_concepts":
                _reference, _hp, model = confmod.run_oracle(bundle)
                levels = bundle.levels["test"]
                expected = model.predict_proba(confmod.models.onehot_levels(levels))[:, 1]
            else:
                result = confmod.run_linear_condition(name, banks[name], ids, bundle)
                expected = result.test_proba
                levels = None
            got = confmod.apply_checkpoint(arrays, bundle.z["test"], space, levels=levels)
            assert np.max(np.abs(got - expected)) < 1e-5, (
                f"{name}: the stored parameters reproduce the fitted model's predictions only "
                f"to {np.max(np.abs(got - expected)):.2e}. A two-class sklearn head is fitted "
                "with a single coefficient row and a sigmoid, not a one-row softmax, and a "
                "concept block is n_levels wide regardless of how many levels were observed "
                "(PD-35)."
            )
            checked += 1
        assert checked >= 5, f"only {checked} checkpoints were checked"

    def test_conditions_with_nothing_to_export_say_so(self, config) -> None:
        directory = ROOT / config["training"]["checkpoints"]["directory"]
        index = json.loads((directory / "index.json").read_text())
        for name, record in index["conditions"].items():
            if record.get("exported"):
                continue
            assert record.get("reason"), (
                f"{name} has no checkpoint and no reason. A silently absent checkpoint reads "
                "as 'checked and identical'."
            )

    def test_the_ledger_records_a_digest_match_for_every_exported_checkpoint(self, ledger) -> None:
        checkpoints = ledger["checkpoints"]
        assert checkpoints["available"], "the ledger has no checkpoint verification"
        assert checkpoints["n_exported"] > 0
        assert checkpoints["all_match"], (
            f"only {checkpoints['n_matching']} of {checkpoints['n_exported']} exported "
            "checkpoints re-digest to their recorded value"
        )


# --------------------------------------------------------------------------- 3. the ledger


class TestRunLedger:
    def test_every_declared_stage_is_recorded(self, ledger) -> None:
        sys.path.insert(0, str(ROOT / "scripts"))
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "run_evidence_package", ROOT / "scripts/run_evidence_package.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        declared = [stage["name"] for stage in module.STAGES]
        recorded = [row["stage"] for row in ledger["stages"]]
        if ledger.get("partial"):
            # A partial ledger is written *before* the report stage so the report can read it;
            # it therefore covers a prefix, and only a prefix, of the declared list.
            assert declared[: len(recorded)] == recorded, (
                f"the partial ledger is not a prefix of the declared stage list: {recorded}"
            )
            assert "report" not in recorded and "tests" not in recorded, (
                "a partial ledger written before the report stage must not already claim it"
            )
        else:
            assert recorded == declared, (
                "the final ledger does not cover the declared stage list in order; a stage that "
                "was never run must still appear, with its status"
            )

    def test_the_agent_stage_is_absent_and_said_to_be_absent(self, ledger) -> None:
        commands = " ".join(row["command"] for row in ledger["stages"])
        assert "generate_banks" not in commands, (
            "the agent stage must not run: the pinned backend is not deterministic at "
            "temperature 0 (A12), so it would redraw the banks the audited artifacts describe"
        )
        assert ledger["agent_calls_made"] == 0
        assert "not deterministic" in ledger["agent_calls_note"]

    def test_a_failing_stage_would_be_recorded_not_skipped(self, tmp_path) -> None:
        """The orchestrator must record a failure, not abort on it."""
        import importlib.util

        spec = importlib.util.spec_from_file_location(
            "run_evidence_package_fail", ROOT / "scripts/run_evidence_package.py")
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        row = module.run_stage(
            dict(name="deliberate_failure",
                 command=[sys.executable, "-c", "import sys; sys.exit(3)"],
                 produces=["does/not/exist.json"], reads=[], why="a deliberate failure"),
            tmp_path)
        assert row["status"] == "failed"
        assert row["returncode"] == 3
        assert row["missing_outputs"] == ["does/not/exist.json"]
        assert row["log"].endswith("deliberate_failure.log")
        assert (tmp_path / "deliberate_failure.log").is_file()

    def test_the_classification_follows_from_the_stage_outcomes(self, ledger) -> None:
        counts = ledger["stage_status_counts"]
        failed = [row["stage"] for row in ledger["stages"] if row["status"] != "success"]
        verdict = ledger["classification"]
        if failed:
            assert verdict["verdict"] == "partial"
            assert set(verdict["failed_stages"]) == set(failed)
        else:
            assert verdict["verdict"] != "partial"
        assert sum(counts.values()) == len(ledger["stages"])

    def test_the_research_is_classified_partial_regardless_of_run_outcome(self, ledger) -> None:
        """A green run does not make the central question answerable."""
        assert "PARTIAL" in ledger["classification"]["research_classification"]
        assert "H2" in ledger["classification"]["research_classification"] or \
            "pipeline" in ledger["classification"]["research_classification"]

    def test_the_environment_is_measured_not_asserted(self, ledger) -> None:
        environment = ledger["environment"]
        assert environment["python"] == sys.version.split()[0], (
            "the ledger's Python does not match the interpreter that is running the tests"
        )
        assert environment["packages"]["torch"] is not None
        weights = environment["backbone_weights"]
        assert weights and len(weights["sha256"]) == 64, (
            "the ResNet-50 weight digest must be computed locally, not copied from a declared "
            "value; the pre-existing record carried an unverified host-declared oid"
        )
        assert environment["agent_backend_required"] is False

    def test_every_frozen_input_is_hashed(self, ledger) -> None:
        missing = [k for k, v in ledger["frozen_inputs"].items() if v is None]
        assert not missing, f"frozen protocol inputs not hashed: {missing}"
        assert len(ledger["frozen_inputs"]) >= 20


# --------------------------------------------------------------------------- 4. the report


class TestGeneratedReport:
    def test_the_report_exists_and_names_its_generator(self) -> None:
        text = REPORT.read_text()
        assert "render_experiment_report.py" in text, (
            "the report must say how to regenerate it; a generated document that does not "
            "declare its generator reads as hand-written"
        )

    def test_every_auroc_in_the_report_appears_in_the_results_artifact(self) -> None:
        import pandas as pd

        results = pd.read_csv(ROOT / "reports/prospective_v2/results_test.csv")
        known = {f"{value:.4f}" for value in results["auroc"].dropna()}
        known |= {f"{value:.3f}" for value in results["auroc"].dropna()}
        text = REPORT.read_text()
        # The classification table prints one AUROC per evaluable condition, formatted to 4 dp.
        printed = re.findall(r"^\| `[A-Za-z0-9_]+` \| \d+ \| (\d\.\d{4}) \|", text, flags=re.M)
        assert printed, "the classification table is empty"
        unknown = [value for value in printed if value not in known]
        assert not unknown, (
            f"the report prints AUROCs that are not in results_test.csv: {unknown}. Numbers are "
            "read from artifacts; a mismatch means the generator or the artifact is wrong"
        )

    def test_the_report_carries_the_standing_labels(self) -> None:
        text = REPORT.read_text()
        assert "H2 NOT IDENTIFIABLE" in text
        assert "PARTIAL" in text
        assert "UNEVALUABLE" in text, "the unevaluable conditions must be shown, not dropped"

    def test_the_report_does_not_describe_the_agent_as_reproduced(self) -> None:
        text = REPORT.read_text()
        assert "agent stage" in text and "not deterministic" in text.lower()


class TestStatusTable:
    def test_status_is_complete_only_where_the_artifact_exists(self) -> None:
        text = STATUS.read_text()
        for line in text.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) < 4 or cells[0] not in {"S-a", "S-b", "S-c", "S-d", "S-e", "S-f",
                                                  "S-g", "S-h"}:
                continue
            path = cells[3].strip("`")
            claimed = cells[2] == "complete"
            assert claimed == (ROOT / path).exists(), (
                f"{cells[0]}: status says {cells[2]!r} for {path}, which "
                f"{'does not exist' if claimed else 'does exist'}"
            )

    def test_the_declared_unavailable_items_are_verified_absent(self) -> None:
        text = STATUS.read_text()
        assert "inconsistent:" not in text, (
            "the status table found an artifact for an item declared unavailable; either the "
            "declaration or the artifact is wrong"
        )

    def test_every_ledger_stage_appears_in_the_status_table(self, ledger) -> None:
        text = STATUS.read_text()
        for row in ledger["stages"]:
            assert row["stage"] in text, f"stage {row['stage']} is missing from the status table"


# --------------------------------------------------------------------------- 5. the sensitivity analyses


class TestSensitivityAnalyses:
    def test_the_grouped_split_leaks_no_prefix(self) -> None:
        payload = json.loads(
            (ROOT / "reports/prospective_v2/sensitivity_grouped.json").read_text())
        for fold in payload["folds"]:
            assert fold["prefixes_leaking_into_train"] == 0

    def test_the_grouping_seed_is_the_one_the_config_fixed(self, config) -> None:
        payload = json.loads(
            (ROOT / "reports/prospective_v2/sensitivity_grouped.json").read_text())
        assert payload["grouping_seed"] == config["sensitivity"]["S-f"]["grouping_seed"]

    def test_the_unfiltered_rereport_records_what_it_cannot_compute(self) -> None:
        payload = json.loads((ROOT / "reports/prospective_v2/unfiltered.json").read_text())
        computable = payload["what_is_and_is_not_computable"]
        assert "UNDEFINED" in computable["auroc_on_recovered"]
        assert "REJECTED" in computable["auroc_on_whole_unfiltered_pool"]
        assert computable["recovered_cases_are_out_of_sample"] is True
        assert payload["rejected_variants"], (
            "the rejected in-sample variant must be published with its reason; a silently "
            "dropped wrong number is the same as a wrong number"
        )

    def test_the_recovered_cases_cannot_carry_an_auroc(self) -> None:
        payload = json.loads((ROOT / "reports/prospective_v2/unfiltered.json").read_text())
        assert payload["pool"]["recovered_melanoma"] == 0, (
            "if the recovered cases contained melanoma, the S-g AUROC would be computable and "
            "the report's claim that it is not would be wrong"
        )


class TestResultSetComparison:
    """The comparison must be able to disagree with the historical result, so it must not
    overwrite it."""

    COMPARISON = ROOT / "reports/result_set_comparison.md"

    def test_all_three_result_sets_still_exist(self) -> None:
        for rel in ("reports/results_test.csv",
                    "reports/prospective_v1/results_test.csv",
                    "reports/prospective_v2/results_test.csv"):
            assert (ROOT / rel).is_file(), f"{rel} was removed by the comparison"

    def test_the_comparison_reports_the_v1_change_separately_from_reproduction(self) -> None:
        text = self.COMPARISON.read_text()
        assert "superseded" in text
        assert "Not a correctness claim" in text, (
            "agreement between two runs is a determinism statement; presenting it as evidence "
            "of correctness would be the same category of error as the withdrawn non-inferiority "
            "margin"
        )

    def test_the_comparison_states_which_conditions_differ(self) -> None:
        import csv

        text = self.COMPARISON.read_text()
        def auroc(path, condition):
            rows = list(csv.DictReader((ROOT / path).open()))
            row = next((r for r in rows if r["condition"] == condition), None)
            return None if row is None or row.get("status") == "unevaluable" else row["auroc"]

        for condition in ("C1", "C3", "C4", "C0"):
            previous = auroc("reports/prospective_v1/results_test.csv", condition)
            current = auroc("reports/prospective_v2/results_test.csv", condition)
            assert previous == current, (
                f"{condition} differs between prospective_v1 ({previous}) and prospective_v2 "
                f"({current}); the report must say so rather than claim exact reproduction"
            )
            assert f"| `{condition}` |" in text


class TestDocumentedSupersedence:
    def test_the_v1_figures_are_marked_superseded_not_deleted(self) -> None:
        index = json.loads(
            (ROOT / "reports/prospective_v2/figures/index.json").read_text())
        assert index["superseded"], "the v1-era figures are not recorded as superseded"
        for entry in index["superseded"]:
            assert entry["exists"], f"{entry['path']} was deleted rather than marked superseded"

    def test_the_generated_figures_all_declare_their_source(self) -> None:
        index = json.loads(
            (ROOT / "reports/prospective_v2/figures/index.json").read_text())
        for figure in index["figures"]:
            assert figure["derived_from"], (
                f"{figure['path']} declares no source artifact; a figure that cannot be "
                "regenerated from data is not a reproducible figure"
            )


class TestGitStateIsRecordedFaithfully:
    """``_git_state`` describes *a tree*; a mis-sliced path misdescribes it.

    The ledger recorded ``xperiments/adjudication_v2/manifest.json`` -- a dropped leading ``e``.
    Cause: the porcelain output was ``.strip()``-ed as a whole before being split, which removed
    the status prefix from the first line only, and the path is sliced at index 3. The truncation
    was structural, not a typo, and it landed in the field that records what was uncommitted at
    run time. It also risks corrupting ``source_dirty_paths`` -- the field separating "outputs
    uncommitted" from "source uncommitted", which is the difference between a normal mid-run tree
    and one whose source cannot be reproduced from its commit.

    These tests call the production ``git_info`` rather than re-implementing its parse; a copy of
    the logic here would pass while the real one is broken.
    """

    @staticmethod
    def _git_info() -> dict:
        spec = importlib.util.spec_from_file_location(
            "_evidence_package", ROOT / "scripts/run_evidence_package.py"
        )
        assert spec and spec.loader
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module._git_state()

    @staticmethod
    def _porcelain() -> list[str]:
        result = subprocess.run(
            ["git", "-C", str(ROOT), "status", "--porcelain"],
            capture_output=True, text=True, timeout=30,
        )
        assert result.returncode == 0, "git status failed"
        return [line for line in result.stdout.splitlines() if line.strip()]

    def test_recorded_paths_are_exactly_gits_paths(self) -> None:
        lines = self._porcelain()
        if not lines:
            pytest.skip("working tree is clean; nothing to compare against")
        expected = [line[3:] for line in lines]
        info = self._git_info()
        assert info["dirty"], "a dirty tree was reported clean"
        assert info["dirty_paths"] == expected, (
            "git_info mis-slices the porcelain output.\n"
            f"  first recorded: {info['dirty_paths'][0]!r}\n"
            f"  first actual  : {expected[0]!r}\n"
            "A blanket .strip() on git's stdout eats the status prefix of the first line; "
            "only the trailing newline may be removed."
        )

    def test_source_dirty_is_not_masked_by_a_truncated_first_path(self) -> None:
        """A corrupted leading entry must not flip the source-dirty verdict."""
        lines = self._porcelain()
        if not lines:
            pytest.skip("working tree is clean")
        info = self._git_info()
        expected_source = [p for p in (l[3:] for l in lines)
                           if p.startswith(("src/", "scripts/", "configs/", "tests/",
                                            "environment.lock"))]
        assert info["source_dirty_paths"] == expected_source, (
            "source_dirty_paths disagrees with git's own output; a truncated first entry can "
            f"hide that the source was uncommitted\n  recorded: {info['source_dirty_paths']}\n"
            f"  actual  : {expected_source}"
        )
        assert info["source_dirty"] == bool(expected_source)

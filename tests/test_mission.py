"""Real-data tests for the SNIPER'S NEST mission adapter (frozen BOND-API)."""

from __future__ import annotations

import pytest
from bond_api.protocol import MissionPlan, ReconRequest, Step, run_mission
from bond_api.protocol import MissionProvider as Protocol
from bond_api.registry import GadgetRegistry

from the_living_daylights import ballistics, settings
from the_living_daylights.compute_mission import mission_solution
from the_living_daylights.mission import GADGETS, MissionProvider, register_gadgets
from the_living_daylights.optics import ScopeSpec


def test_isinstance_runtime_checkable_protocol() -> None:
    assert isinstance(MissionProvider(), Protocol)


def test_brief_identity_and_content() -> None:
    brief = MissionProvider().brief()
    assert brief.film == "the_living_daylights"
    assert brief.codename == "SNIPER'S NEST"
    assert len(brief.objectives) >= 3
    assert brief.assets and brief.constraints


def test_recon_findings() -> None:
    report = MissionProvider().recon(ReconRequest(goal="recon the extraction site"))
    assert len(report.findings) > 0
    assert any(f.label == "goal" for f in report.findings)


def test_recon_reflects_configured_scope_and_projectile() -> None:
    provider = MissionProvider()
    original_scope = settings.SCOPE
    original_projectile = settings.PROJECTILE
    try:
        settings.SCOPE = ScopeSpec(
            magnification=24.0,
            objective_diameter_mm=72.0,
            click_unit="moa",
            click_size=0.25,
            reticle="mil-hash",
        )
        settings.PROJECTILE = ballistics.Projectile(
            mass_kg=original_projectile.mass_kg,
            caliber_m=0.0086,
            drag_coefficient=original_projectile.drag_coefficient,
            rho_air=original_projectile.rho_air,
        )
        report = provider.recon(ReconRequest(goal="recon the extraction site"))
        findings = {finding.label: finding.detail for finding in report.findings}
        assert "24x mil-hash riflescope" in findings["optics"]
        assert "0.25 moa clicks" in findings["optics"]
        assert "72 mm objective" in findings["optics"]
        assert "8.6mm service round" in findings["ballistics"]
    finally:
        settings.SCOPE = original_scope
        settings.PROJECTILE = original_projectile


def test_plan_steps() -> None:
    provider = MissionProvider()
    plan = provider.plan(provider.brief())
    assert len(plan.steps) >= 4
    assert plan.steps[0].action == "solve_rifle_zero"
    names = [step.name for step in plan.steps]
    assert {"optics", "countersniper", "verification"} <= set(names)


def test_plan_params_agree_with_executed_solution() -> None:
    """The declared plan must describe the work the outcome actually reports."""
    provider = MissionProvider()
    plan = provider.plan(provider.brief())
    solution = mission_solution()
    steps = {step.name: step for step in plan.steps}
    assert steps["defection"].params["stages"] == solution["defection"]["num_stages"]
    assert steps["conceal"].params["parts"] == tuple(
        part.name for part in ballistics.disassemble_takedown_rifle()
    )
    assert len(steps["conceal"].params["parts"]) == solution["cello_case"]["num_parts"]


def test_execute_rejects_empty_reordered_and_renamed_plans() -> None:
    """execute() must not report success for a plan it did not run."""
    provider = MissionProvider()
    canonical = provider.plan(provider.brief())

    with pytest.raises(ValueError, match="at least one step"):
        provider.execute(MissionPlan(steps=()))

    reordered = tuple(reversed(canonical.steps))
    with pytest.raises(ValueError, match="canonical plan"):
        provider.execute(MissionPlan(steps=reordered))

    renamed = canonical.steps[:-1] + (
        Step(name="conceal", action="pack_wrong_case", params=canonical.steps[-1].params),
    )
    with pytest.raises(ValueError, match="canonical plan"):
        provider.execute(MissionPlan(steps=renamed))


def test_provenance_and_brief_track_the_terrain_seed() -> None:
    """The provenance seed and the determinism constraint share one source."""
    provider = MissionProvider()
    brief = provider.brief()
    determinism = next(c for c in brief.constraints if c.kind == "determinism")
    assert f"seed {settings.TERRAIN_SEED}" in determinism.detail
    outcome = provider.execute(provider.plan(brief))
    assert outcome.provenance.seed == settings.TERRAIN_SEED


def test_execute_deterministic_and_provenance() -> None:
    provider = MissionProvider()
    o1 = provider.execute(provider.plan(provider.brief()))
    o2 = provider.execute(provider.plan(provider.brief()))
    assert o1.results == o2.results
    assert o1.provenance.input_hash == o2.provenance.input_hash
    assert o1.success is True
    assert o1.provenance.wall_time_s == 0.0


def test_full_mission_flow() -> None:
    debrief = run_mission(MissionProvider(), ReconRequest(goal="cover the defection"))
    assert debrief.outcome.success is True
    assert len(debrief.lessons) > 0
    assert debrief.outcome.results["defection"]["gate_stage"] == "verify"
    assert "optics" in debrief.outcome.results
    assert "countersniper" in debrief.outcome.results
    assert "overwatch" in debrief.outcome.results
    assert "verification" in debrief.outcome.results


def test_gadget_registration_module_and_explicit() -> None:
    assert GADGETS.contains("the_living_daylights", "rifle_profile")
    registry = GadgetRegistry()
    register_gadgets(registry)
    assert registry.lookup("the_living_daylights", "cello_case_rig") is not None
    assert set(registry.gadgets_for("the_living_daylights")) >= {
        "rifle_profile",
        "terrain_generator",
        "scope_spec",
        "glint_detector",
        "viewshed",
        "verification_checks",
    }

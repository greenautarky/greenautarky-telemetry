# Changelog

All notable changes to `greenautarky_telemetry` are documented here.
The version is the single source of truth in `pyproject.toml` and
`src/greenautarky_telemetry/manifest.json` (kept in lockstep; CI asserts it).

## v0.2.6 — 2026-12-01

### fix: a call that names one tier records a decision for that tier only

Before: `async_set_preferences(hass, tier2=True)` on a device where nobody had
decided also stored tier 1, at its starting value (on), with `accepted_at` and
the policy version, so tier 1 data was sent although tier 1 was never chosen.
After: a tier that is not named keeps its earlier decision (value and time); one
nobody has decided is stored as not given (off, no `accepted_at`). Calls that
name both tiers (the setup wizard) are unchanged. Tests: 6 new (4 red before);
the old test that pinned tier 1 "on" in this case is corrected.

## v0.2.5 — 2026-11-26

### feat: `async_clear_preferences(hass)` — forget a recorded decision

For an onboarding reset (a new resident). `async_set_preferences` records a
decision (it stamps `accepted_at` and the policy version); used to restore the
starting values it left a record of a choice nobody made. The new entry point
removes the stored record and puts the in-memory state back to "nobody has
decided", the same state as a freshly installed device. Tests: 7 new;
recording the defaults instead of removing fails them.

## v0.2.4 — 2026-09-17

### feat: `async_set_preferences(hass, …)` — one entry point for a consent decision

The onboarding wizard's telemetry step wrote `error_logs` / `metrics` as flat
keys straight into this component's preferences dict and saved that. A v2
record keeps the truth in `tiers.<tier>.value`, which the flat write never
touched, and the OS gate reads the tiers — so a resident who said yes to
Tier 2 was stored as `tier2: false` (bench device, 2026-09-16; Tier 1 looked
right only because its default is `True`).

`async_set_preferences(hass, tier1=…, tier2=…, error_logs=…, metrics=…)` builds
the record in the one place that knows the schema, keeps it in `hass.data` and
saves it. The WebSocket `set` command now goes through it. Tests: the flat-write
trap is pinned as a must-not-be-a-consent, plus four for the entry point.

## v0.2.3 — 2026-07-07

First standalone release as a **Tier-2 OCI component** (ADR-0007), extracted
from `greenautarky/ha-greenautarky-onboarding` where it previously shipped as
`custom_components/greenautarky_telemetry/`. No code changes vs. the extracted
`v0.2.3` — this release only repackages it for the standalone delivery chain:

- Adds the src-layout, `pyproject.toml`, and the `release.yml` OCI-publish
  workflow (mirrors `greenautarky-onboarding` / `ga-frontend-bundle`).
- `manifest.json` `documentation` now points at this repository.
- Storage schema v2 (consent Tiers 1/2 with `accepted_at` + `policy_version`),
  WebSocket API for reading/writing consent, `config_flow` single-entry setup.

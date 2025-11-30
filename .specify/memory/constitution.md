# [PROJECT_NAME] Constitution
<!-- Example: Spec Constitution, TaskFlow Constitution, etc. -->

## Core Principles

### [PRINCIPLE_1_NAME]
<!-- Example: I. Library-First -->
[PRINCIPLE_1_DESCRIPTION]
<!-- Example: Every feature starts as a standalone library; Libraries must be self-contained, independently testable, documented; Clear purpose required - no organizational-only libraries -->

### [PRINCIPLE_2_NAME]
<!-- Example: II. CLI Interface -->
[PRINCIPLE_2_DESCRIPTION]
<!-- Example: Every library exposes functionality via CLI; Text in/out protocol: stdin/args → stdout, errors → stderr; Support JSON + human-readable formats -->

### [PRINCIPLE_3_NAME]
<!-- Example: III. Test-First (NON-NEGOTIABLE) -->
[PRINCIPLE_3_DESCRIPTION]
<!-- Example: TDD mandatory: Tests written → User approved → Tests fail → Then implement; Red-Green-Refactor cycle strictly enforced -->

### [PRINCIPLE_4_NAME]
<!-- Example: IV. Integration Testing -->
[PRINCIPLE_4_DESCRIPTION]
<!-- Example: Focus areas requiring integration tests: New library contract tests, Contract changes, Inter-service communication, Shared schemas -->

### [PRINCIPLE_5_NAME]
<!-- Example: V. Observability, VI. Versioning & Breaking Changes, VII. Simplicity -->
[PRINCIPLE_5_DESCRIPTION]
<!-- Example: Text I/O ensures debuggability; Structured logging required; Or: MAJOR.MINOR.BUILD format; Or: Start simple, YAGNI principles -->

## [SECTION_2_NAME]
<!-- Example: Additional Constraints, Security Requirements, Performance Standards, etc. -->

[SECTION_2_CONTENT]
<!-- Example: Technology stack requirements, compliance standards, deployment policies, etc. -->

## [SECTION_3_NAME]
<!-- Example: Development Workflow, Review Process, Quality Gates, etc. -->

[SECTION_3_CONTENT]
<!-- Example: Code review requirements, testing gates, deployment approval process, etc. -->

## Governance
<!-- Example: Constitution supersedes all other practices; Amendments require documentation, approval, migration plan -->

[GOVERNANCE_RULES]
<!-- Example: All PRs/reviews must verify compliance; Complexity must be justified; Use [GUIDANCE_FILE] for runtime development guidance -->

**Version**: [CONSTITUTION_VERSION] | **Ratified**: [RATIFICATION_DATE] | **Last Amended**: [LAST_AMENDED_DATE]
<!-- Example: Version: 2.1.1 | Ratified: 2025-06-13 | Last Amended: 2025-07-16 -->
<!--
Sync Impact Report
- Version: unversioned → 1.0.0
- Modified Principles: none (initial adoption)
- Added Sections: Core Principles, Quality Gates & Documentation, Delivery Workflow, Governance
- Removed Sections: none
- Templates: ✅ .specify/templates/plan-template.md | ✅ .specify/templates/spec-template.md | ✅ .specify/templates/tasks-template.md
- Follow-ups: none
-->

# cub-blockreduce Constitution

## Core Principles

### I. Code Quality & Maintainability (NON-NEGOTIABLE)
Code changes MUST remain small, readable, and reversible; shared code paths MUST include docstrings or
inline docs for public interfaces; static analysis and formatting MUST pass before review; dead code
and speculative abstractions are disallowed.

### II. Testing Discipline
Every change MUST ship with automated tests that fail before implementation and pass after; unit tests
cover logic branches, integration tests cover cross-component interactions, and regression tests are
required for every bug fix; tests MUST be deterministic and runnable in CI.

### III. User Experience Consistency
Interfaces (CLI, APIs, configs, output formats) MUST preserve backwards-compatible behavior unless a
breaking change is explicitly approved; inputs, outputs, and error messages MUST follow consistent
naming, formatting, and ordering; user-facing changes MUST update usage examples and docs in the same
change.

### IV. Performance & Efficiency
Each feature MUST declare target performance budgets (latency/throughput/memory) before implementation;
changes affecting hot paths MUST include profiling evidence and guardrails (no >5% regression to p95 or
memory without approval); optimizations MUST keep readability unless a measurable win is demonstrated.

## Quality Gates & Documentation
All merges MUST pass Constitution-aligned gates: lint/format, required tests (unit, integration,
regression, and perf where applicable), and documentation updates for user-visible behavior; any waivers
MUST be documented with a rollback plan and an owner.

## Delivery Workflow
Work items start with an explicit test plan and performance budget; implementation follows a
test-first loop; reviews MUST verify adherence to principles, UX consistency, and performance evidence;
releases require green CI and recorded benchmark results for perf-impacting work.

## Governance
This constitution supersedes conflicting team practices; amendments require a reviewed change proposal
describing rationale, impact, and version bump; semantic versioning applies (MAJOR for breaking
governance/principle changes, MINOR for new or materially expanded guidance, PATCH for clarifications);
compliance is reviewed at each PR and at release readiness checkpoints.

**Version**: 1.0.0 | **Ratified**: 2025-11-29 | **Last Amended**: 2025-11-29

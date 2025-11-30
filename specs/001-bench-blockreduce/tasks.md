# Tasks: BlockReduce Benchmark Comparison

**Input**: Design documents from `/specs/001-bench-blockreduce/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Automated tests are REQUIRED for new behavior (unit + integration), with regression tests for fixes and
performance benchmarks where budgets apply.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.
Include UX consistency checks and documentation updates with each user-facing change.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [X] T001 Validate CUDA toolchain availability and nvcc build in `./` with a no-op kernel
- [X] T002 Configure build system for benchmarks (CMake or existing build) in `./CMakeLists.txt`
- [X] T003 [P] Set up formatting/linting hooks for CUDA/C++ sources in `.clang-format` and `.clang-tidy`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T004 Draft CSV schema constants and helper writer in `src/io/csv_writer.hpp`
- [X] T005 [P] Implement timing utilities using CUDA events in `src/utils/timing.hpp`
- [X] T006 [P] Create shared benchmark config loader/parsing in `src/config/benchmark_config.hpp`
- [X] T007 Establish test harness baseline for CLI and CSV schema in `tests/benchmark_cli_tests.cpp`
- [X] T008 Document default warmup/iteration settings in `docs/blockreduce_benchmark.md`

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Run configurable BlockReduce benchmarks (Priority: P1) 🎯 MVP

**Goal**: Benchmark suite runs three BlockReduce algorithm options across configurable sizes and records metrics.

**Independent Test**: Invoke CLI with size matrix and algorithms; verify CSV rows for each size/algorithm with variance <=5% typical and consistent output schema.

### Tests for User Story 1 ⚠️

- [X] T009 [P] [US1] Add integration test for CLI arguments and CSV output in `tests/integration/test_blockreduce_cli.cpp`
- [X] T010 [P] [US1] Add variance flag unit test using synthetic timing data in `tests/unit/test_variance_flag.cpp`

### Implementation for User Story 1

- [X] T011 [P] [US1] Implement three BlockReduce kernel variants in `src/kernels/blockreduce_kernels.cuh`
- [X] T012 [P] [US1] Implement benchmark runner core (warm-up, measured iterations, metadata capture) in `src/bench/benchmark_runner.cu`
- [X] T013 [US1] Wire CLI entrypoint and options per contract in `src/bench/main_blockreduce_bench.cu`
- [X] T014 [US1] Emit CSV rows with metadata and variance flag in `src/bench/benchmark_runner.cu`
- [X] T015 [US1] Update docs with run instructions and example CSV snippet in `docs/blockreduce_benchmark.md`

**Checkpoint**: User Story 1 fully functional and testable independently

---

## Phase 4: User Story 2 - Visualize performance comparisons (Priority: P2)

**Goal**: Generate chart comparing algorithms across input sizes, highlighting best performer per range.

**Independent Test**: Render chart from existing CSV without rerunning benchmarks; verify axes, legend, best-performer markers, and gap annotations for missing ranges.

### Tests for User Story 2 ⚠️

- [X] T016 [P] [US2] Add visualization regression test using sample CSV in `tests/visualization/test_blockreduce_plot.py`

### Implementation for User Story 2

- [X] T017 [P] [US2] Implement CSV loader and validation for plotting in `tools/plot_blockreduce.py`
- [X] T018 [US2] Generate line chart (mean_ms/throughput vs input_size) with best-performer highlights in `tools/plot_blockreduce.py`
- [X] T019 [US2] Support log-scale option and annotate missing ranges in `tools/plot_blockreduce.py`
- [X] T020 [US2] Add usage guide and embed sample chart in `docs/blockreduce_benchmark.md`

**Checkpoint**: User Stories 1 AND 2 should both work independently

---

## Phase 5: User Story 3 - Document algorithm recommendations (Priority: P3)

**Goal**: Produce report summarizing methodology and recommending algorithms by size range with variance notes.

**Independent Test**: Generate report from CSV+chart; verify recommended algorithms per size band, variance flags, environment metadata, and stated assumptions.

### Tests for User Story 3 ⚠️

- [X] T021 [P] [US3] Add report content unit test using sample CSV/chart in `tests/report/test_blockreduce_report.py`

### Implementation for User Story 3

- [X] T022 [P] [US3] Implement report generator (reads CSV + chart) in `tools/report_blockreduce.py`
- [X] T023 [US3] Encode recommendation logic by size ranges and variance handling in `tools/report_blockreduce.py`
- [X] T024 [US3] Include environment and methodology sections; write output to `docs/blockreduce_report.md`
- [X] T025 [US3] Update quickstart with report generation steps in `specs/001-bench-blockreduce/quickstart.md`

**Checkpoint**: All user stories should now be independently functional

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T026 [P] Add additional benchmark presets and config examples in `docs/blockreduce_benchmark.md`
- [X] T027 [P] Performance tuning pass on kernels and runner; record results in `docs/blockreduce_benchmark.md`
- [X] T028 Harden error handling and logging for CLI and tools in `src/bench/main_blockreduce_bench.cu` and `tools/`
- [X] T029 [P] Add extra unit/integration tests for edge sizes and GPU-unavailable cases in `tests/`
- [X] T030 Validate quickstart end-to-end with default matrix and update any discrepancies in `specs/001-bench-blockreduce/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion; then proceed in priority order (P1 → P2 → P3) or parallel if staffed
- **Polish (Final Phase)**: Depends on desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Starts after Foundational; no dependency on other stories
- **User Story 2 (P2)**: Starts after Foundational; reads CSV from US1 but can use sample data for development
- **User Story 3 (P3)**: Starts after Foundational; consumes outputs from US1 (CSV) and US2 (chart)

### Within Each User Story

- Tests (if included) MUST be written and FAIL before implementation
- Models/config helpers before services/runners
- Services/runners before CLI/tools that consume them
- Story complete before moving to next priority

### Parallel Opportunities

- Setup tasks marked [P] can run in parallel
- Foundational tasks marked [P] can run in parallel (Phase 2)
- After Phase 2, US1/US2/US3 can proceed in parallel by different owners using sample data while respecting dependencies
- Within stories, tasks marked [P] target different files and can be parallelized

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational (CRITICAL - blocks all stories)
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently
5. Deploy/demo if ready

### Incremental Delivery

1. Complete Setup + Foundational → Foundation ready
2. Add User Story 1 → Test independently → Deploy/Demo (MVP!)
3. Add User Story 2 → Test independently → Deploy/Demo
4. Add User Story 3 → Test independently → Deploy/Demo
5. Each story adds value without breaking previous stories

### Parallel Team Strategy

With multiple developers:

1. Team completes Setup + Foundational together
2. Once Foundational is done:
   - Developer A: User Story 1
   - Developer B: User Story 2
   - Developer C: User Story 3
3. Stories complete and integrate independently

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Verify tests fail before implementing
- Commit after each task or logical group
- Stop at any checkpoint to validate story independently
- Avoid: vague tasks, same file conflicts, cross-story dependencies that break independence

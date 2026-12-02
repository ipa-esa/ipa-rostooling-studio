# Changelog

All notable changes to the **ipa-rostooling-studio** toolchain and skills will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.4.0] - 2026-12-02

Released with RosTooling 3.6.0 and the RosTooling extension 2.6.0, which bundles these skills and scripts.

### Added
- **`ros-model` skill**: `launchArguments:` on `fromFile:` systems, and the composer-executable pattern for parameter values that need more than `xacro`. `rosmodel_lint.py` knows the order of the new block.

- **`rosmodel_lint.py --server {auto,require,off}`** (default `auto`): asks the real RosTooling language server once per run and reports its diagnostics as `RM100`; a run that did not ask it says so with `RM101` (INFO, WARNING or ERROR by mode). The Java/jar discovery and LSP client moved from `tests/oracle/ask_oracle.py` to `scripts/ros_server.py`, which the oracle CLI now wraps. The hook and the extractors pass `--server off`.
- `tests/fixtures/server_coverage/`: one case per retired check, with the language server's finding for each.
- `tests/fixtures/plugins_phase4/`: 27 plugin-syntax cases with the language server's verdicts; a test holds the linter to the same verdicts.

- **`ros-bt` skill**: authoring behaviour trees end to end with the BT plugin, including the underlay from `bt_dependencies.repos` and `rosdep`.
- **`ros-docker` skill**: running systems in containers with the Docker plugin.
- **`extract_docker.py`**: a deterministic scanner for compose files and Dockerfiles.
- **`catalogue_query.py`, `add_provenance.py`, `ros_catalog_sources.py`**: lookups the skills used to do by hand.
- **Skills** mention `ros_add_interface` and `ros_batch`.
- **Fixed-size and bounded arrays**: the extractors write `T[N]` and `T[<=N]` fields instead of dropping them; bounded strings are reported.

### Changed
- **`rosmodel_lint.py` no longer copies the grammar or the validator.** 34 rules that did were retired (`RETIRED_RULES`; table in `scripts/README.md`): the RosTooling language server reports every case of them (`tests/fixtures/server_coverage`), and `--server` asks it (`RM100`). What stays is what the server does not check: provenance, catalogue and subsystem reuse, style, and values that parse but change meaning. `RM033` keeps only its negative-QoS-depth warning and `RM039` only its order warnings. The linter reads the Phase 4 plugin syntax (`pluginbases:`, `implements: <package>.<Base>`, `slots:`) without errors; judging it is the server's.
- **`ros_plot.py`** reads `slots:` and shows each node's plugins per slot.
- **Agent skills** (`ros-model`, `ros-modeler`, `ros-system-builder`, `ros-node-developer`) describe the new plugin syntax and the `ros2_add_plugin_base` and `ros_attach_plugins` MCP tools.

- **Skills follow the current tooling**: they never widen sized arrays, drop workarounds for fixed validator crashes, and use the MCP and plugin tools (BT, Docker, `export_system_diagram`, `list_ros2_distros`, `build_ros2_package`). The syntax rules moved to `offline-authoring.md`.
- **Extractors and the PostToolUse hook** run without the language server; the hook reminds the agent to validate.

### Fixed
- **Models with `@` blocks**: `build_node_index.py` reads them, so `add_provenance.py` and the linter see local nodes in files with `@docker` or `@bt` blocks.
- **`collect_deps.py`** leaves a package out of a staged `.ros` copy when another staged file defines it and nothing needs this copy's definition.
- **Vendored `sensor_msgs`**: 28 single nested fields are no longer arrays, and `Range.variance` is added.
- **`add_provenance.py`** also comments `.ros` field types and one-line `{ type: ... }` blocks.
- **`extract_docker.py`** reads a Dockerfile above the scanned folder when a compose file's build names it.
- **`collect_deps.py`** warns when more than one `.ros` file in the target folder defines the same package.
- **`ros-model` skill**: write `durability:` in every custom `qos:` block.

## [0.3.0] - 2026-11-18

### Added
- **Generic `@` Extension Block Support**:
  - Supported parsing and linting generic `@<name>:` extension blocks in `rosmodel_lint.py` and `ros_plot.py`.
  - Updated agent skill guides (`ros-model`, `ros-modeler`) to document generic `@` extension blocks and typed plugin MCP tools.

## [0.2.2] - 2026-11-13

### Changed
- **Semantic MCP-First Agent Skills**:
  - Updated `ros-model`, `ros-modeler`, `ros-system-builder`, `ros-node-developer`, and `ros-plot` under `.agents/skills/` (plus `skills/ros-model/SKILL.md`) to author and modify `.ros`, `.ros2`, and `.rossystem` models via `rostooling-mcp` (`ros_add_spec`, `ros2_*`, `ros_*`) rather than synthesizing DSL text and validating afterward.
  - Designated `validate_ros_model` (backed by the Java Xtext language server) as the authoritative model validator and `rosmodel_lint.py` as secondary/offline provenance checking.
  - Replaced machine-specific `file://` cross-skill links in `ros-system-builder` and `ros-node-developer` with portable relative paths.

## [0.2.1] - 2026-11-06

### Added
- **ROS 2 Launch Substitution Validation (Rule RM098)**:
  - Added rule `RM098` in `rosmodel_lint.py` to validate syntax and balanced parentheses for launch substitution expressions (`$(find-pkg-share ...)`, `$(var ...)`, `$(command ...)`) within parameter string values.
  - Documented rule `RM098` in `scripts/README.md` and added substitution syntax guidelines in `skills/ros-model/`.
- **Flexible Connection Delimiters**:
  - Supported semicolon separators in rossystem connection definitions (`- [from; to]`, `- from; to`, and trailing semicolons).
- **Subsystem Connection Endpoint Resolution**:
  - Handled subsystem prefix resolution for connection endpoints in composite systems.
  - Silenced `RM053` (`fromFile:` missing) for systems targeted for launch file generation.

## [0.2.0] - 2026-10-31

### Added
- Initial packaging via `pyproject.toml` with hatchling build backend.
- CLI entry points for `rosmodel-lint`, `ros-studio`, `ros-plot`, `extract-ros2-interfaces`, and `coresense-studio`.

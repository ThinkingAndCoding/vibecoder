# vibecoder Project Conventions

## Package & CLI
- Python package: `vibecoder` (underscore)
- CLI command: `vibecoder` (hyphen)
- Source layout: `src/vibecoder/`

## Template Placeholders
- All scaffold/template files use `__PLACEHOLDER__` convention (double-underscore delimited)
- Placeholder names are UPPER_SNAKE_CASE (e.g., `__PROJECT_NAME__`, `__PACKAGE_PATH__`)

## Rule Engine
- Rules are defined in `rules/**/*.yaml` and consumed dynamically by `rule_engine.py`
- Never hardcode rule logic in engine code
- Each rule has: id, category, severity, description, handler, params
- New rules require: YAML definition + handler function registered via `@register_rule_handler`

## Configuration
- Three-tier config: platform > team > project (deep merge)
- Red-line rules (defined in `redLineRules` in platform config) cannot be disabled at project level
- Config priority: platform is baseline, team can override within bounds, project cannot bypass red lines

## Scaffolds & Templates
- Scaffolds and templates are data, not code; they live outside `src/`
- Each scaffold has a `scaffold.yaml` metadata file (version, dependencies, layers)
- Each template has a `template.yaml` metadata file (version, compatible scaffolds)
- Scaffold versions are recorded in generated project config and manifest

## Code Style
- Test naming: `test_<module>_<scenario>_<expected_result>`
- Use `from __future__ import annotations` in all Python files
- Type hints required for all function signatures

## Architecture Modes
- `lightweight-layered`: interfaces.rest / application.service
- `full-ddd`: interfaces.rest / application.service / domain.model / infrastructure.repository

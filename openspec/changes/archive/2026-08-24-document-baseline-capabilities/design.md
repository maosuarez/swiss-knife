## Context

See proposal.md for motivation. Currently, system behavior is documented in Spanish-language context files (context.md, MCP.md, CLAUDE.md) and tool docstrings. No code changes are needed.

## Goals / Non-Goals

**Goals:**
- Establish OpenSpec as the single source of truth for all system behavior
- Provide formal, executable specifications that can be tested and validated
- Create a migration path away from informal context documentation
- Document all existing tools and core subsystems without behavior changes

**Non-Goals:**
- Modify any code in swiss_knife/ (read-only documentation)
- Change external behavior or CLI interfaces
- Add tests, CI, or logging
- Implement new features or fix bugs

## Decisions

### Decision: One spec file per capability (flat structure)
Each capability is a spec file at `openspec/specs/<capability-name>/spec.md` (e.g., `openspec/specs/qr/spec.md`, not nested by tool type).

**Rationale:** Mirrors the tool registry structure in cli.py; easy to discover and maintain. Flat layout matches project's philosophy of minimal nesting.

**Alternatives considered:** Nested structure like `openspec/specs/tools/cli/core.md` - rejected because project uses flat tool layout.

### Decision: Project conventions in a single spec file (project-conventions)
All cross-cutting conventions (Spanish code, Rich colors, _require() pattern, Windows/conda, tool registration, no shared state) are codified in one `project-conventions` spec.

**Rationale:** These are orthogonal to individual tool specs and shared across all development. Single file avoids duplication and keeps conventions visible.

**Alternatives considered:** Distribute conventions into each tool spec - rejected because they apply globally, not per-tool.

### Decision: Preserve context.md as a historical pointer or delete it
After archive completes, either:
1. Replace context.md with a 1-line pointer: "See openspec/specs/ for authoritative system specifications."
2. Delete context.md entirely.

**Rationale:** Eliminates dual source of truth and synchronization burden. OpenSpec becomes the sole reference.

**Alternatives considered:** Keep context.md in sync - rejected because it duplicates OpenSpec and creates maintenance burden.

### Decision: CLAUDE.md becomes a stub
Replace CLAUDE.md with a redirect to AGENTS.md (new, English) and openspec/specs/.

**Rationale:** Agent instructions should be in English for open-source readability; OpenSpec is the system spec source.

### Decision: No design.md changes to tool implementations
Each tool spec documents current behavior exactly as implemented. No refactoring or behavior changes.

**Rationale:** This change documents existing behavior to establish OpenSpec as source of truth. Behavior changes are separate changes through the same OpenSpec workflow.

## Risks / Trade-offs

| Risk | Mitigation |
|------|-----------|
| **Spec staleness** — specs could drift from implementation over time | Establish the practice of updating specs during code reviews; include spec validation in contribution guidelines |
| **Incomplete specs** — some tool behavior might not be fully captured | Archive creates readable specs; review each one for completeness before finalizing |
| **Context.md removal** — deleting/reducing context.md might break references | Search repo for references to context.md before deletion; update any that exist |

## Open Questions

None. The migration strategy and spec structure are clear.

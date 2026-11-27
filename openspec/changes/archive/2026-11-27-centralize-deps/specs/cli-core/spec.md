## MODIFIED Requirements

### Requirement: No shared state between tools
Tools MUST NOT import or depend on each other. Each tool is independently executable and does not share mutable global state. Shared stateless core infrastructure (such as `swiss_knife.core.deps`) MAY be imported by tools for cross-cutting dependency checks.

#### Scenario: Tool isolation
- **WHEN** two different tools are invoked in sequence
- **THEN** each tool runs with no persistent global state from the previous invocation

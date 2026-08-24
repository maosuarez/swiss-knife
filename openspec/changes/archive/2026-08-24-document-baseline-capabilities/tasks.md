## 1. Validate and Archive OpenSpec Change

- [ ] 1.1 Run `openspec validate --change document-baseline-capabilities` and verify no structural errors in specs (all 16 capability specs present, each has at least one scenario per requirement)
- [ ] 1.2 Run `openspec archive --change document-baseline-capabilities` to merge all deltas into `openspec/specs/` and verify archive completes successfully
- [ ] 1.3 Verify `openspec/specs/` now contains 16 directories (cli-core, mcp-server, transcribe, rembg, crypto, transform, clip, compress, merge-pdf, fetch, find-dup, img-info, qr, hash, password, project-conventions), each with spec.md

## 2. Add Project Context to OpenSpec Configuration

- [ ] 2.1 Update `openspec/config.yaml` `context:` field to document project stack (Windows 11, Python 3.11, conda env tools-env, Rich for output, Spanish code conventions) so future OpenSpec changes have this context available
- [ ] 2.2 Verify `openspec schema` or `openspec context` commands reflect the updated configuration

## 3. Create AGENTS.md (English Agent Instructions)

- [ ] 3.1 Create `/home/maosuarez/Programas/swiss-knife/AGENTS.md` in English with:
  - Explicit mention of OpenSpec framework and reference to `openspec/specs/` as source of truth
  - Operational rules from current CLAUDE.md (Windows/conda specifics, _require() pattern, Rich color conventions, mandatory tool-registration sequence, scope-control rules, no shared state, no nested subcommands, no utility modules)
  - Guidance on submitting behavior changes through OpenSpec workflow (reference `.agent/skills/openspec-propose`)
  - Keep style concise and directive (like current CLAUDE.md, not prose)
- [ ] 3.2 Review AGENTS.md for completeness and verify all operational rules from CLAUDE.md are covered

## 4. Update CLAUDE.md to Redirect Stub

- [ ] 4.1 Replace entire content of `/home/maosuarez/Programas/swiss-knife/CLAUDE.md` with 3-5 line redirect: "See AGENTS.md for full agent instructions and openspec/specs/ for system behavior specifications."
- [ ] 4.2 Verify CLAUDE.md has only redirect text and no other content

## 5. Create Open-Source Hygiene Files

- [ ] 5.1 Create `CODE_OF_CONDUCT.md` using Contributor Covenant v2.1 template with contact: maintainer's GitHub (@maosuarezbarrer)
- [ ] 5.2 Create `.github/ISSUE_TEMPLATE/config.yml` pointing to GitHub Discussions
- [ ] 5.3 Create `.github/ISSUE_TEMPLATE/bug_report.md` with template for bug reports (title, reproduction steps, expected/actual behavior)
- [ ] 5.4 Create `.github/ISSUE_TEMPLATE/feature_request.md` with template for feature requests (description, use case, alternatives considered)
- [ ] 5.5 Create `.github/PULL_REQUEST_TEMPLATE.md` with checklist matching CONTRIBUTING.md PR process (code works, no unrelated changes, docstrings updated, follows conventions)
- [ ] 5.6 Create `.github/workflows/ci.yml` GitHub Actions workflow:
  - Matrix: ubuntu-latest, windows-latest
  - Python 3.11
  - Install: `pip install -e .`
  - Sanity checks: `knife --list`, `python -m py_compile` across swiss_knife/
  - No pytest or linters (don't add new dependencies)
- [ ] 5.7 Verify all files created in correct locations and are valid YAML/Markdown

## 6. Fix Placeholder URLs

- [ ] 6.1 In `README.md`, replace all `github.com/yourusername/swiss-knife` with `github.com/maosuarez/swiss-knife` (2-3 occurrences)
- [ ] 6.2 In `CONTRIBUTING.md`, replace all `github.com/yourusername/swiss-knife` with `github.com/maosuarez/swiss-knife` (2-3 occurrences)
- [ ] 6.3 Add link to CODE_OF_CONDUCT.md from CONTRIBUTING.md (1-2 sentences in intro or final section)
- [ ] 6.4 Verify no other `.md` files contain placeholder URLs

## 7. Migrate Away from context.md

- [ ] 7.1 Search codebase for any references to `context.md` (grep -r "context.md" .) and update them to point to openspec/specs/ or AGENTS.md as appropriate
- [ ] 7.2 After verifying no internal references exist, either:
  - **Option A (Preferred)**: Delete `context.md`
  - **Option B (Conservative)**: Replace `context.md` with single-line pointer: "See openspec/specs/ for authoritative specifications. See AGENTS.md for agent instructions."
  - Choose and execute one option
- [ ] 7.3 Verify project documentation is complete without context.md (no broken links or references)

## 8. Final Verification

- [ ] 8.1 Run `knife --list` and verify all tools are listed correctly (no errors)
- [ ] 8.2 Run `knife --version` and verify version displays correctly
- [ ] 8.3 Review all new/modified files for typos, broken links, and consistency
- [ ] 8.4 Verify git status shows expected files and no unexpected changes
- [ ] 8.5 Create a commit message summarizing the change (do NOT commit; leave for user review)

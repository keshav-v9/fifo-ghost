---
name: review-code
description: Read-only code review of a pull request, diff, or supplied code. Use when asked to review code. Leads with the highest-impact findings and ends with one copy-ready Codex prompt covering every fix.
---

# Review code

Read the supplied code or inspect the relevant tab through the connected Browser plugin when the user points to code on screen. Use the current tab when no other tab is specified. Follow the browser's access controls. Keep the review read-only unless the user explicitly requests changes.

Establish the intended behavior from the PR description, requirements, and relevant callers, tests, or project conventions when available. Ground findings in the code and qualify any conclusion that depends on missing context.

Check for:
1. Redundant guards or speculative edge-case handling. Verify the input contract before suggesting removal and preserve necessary validation and recovery paths.
2. Comments that repeat the code or are stale. Keep comments that explain important intent, invariants, or non-obvious constraints.
3. Hard-to-read control flow, names, indirection, or duplication with a concrete maintenance cost.
4. Logic that breaks intended product behavior, caller contracts, or integration with the rest of the project.
5. Syntax, type, build, and API usage errors.
6. Other material defects, including regressions, avoidable work in a relevant path, or missing verification of important behavior.

Lead with the highest-impact findings. For each, give the file and line or closest available identifier, explain the concrete consequence, and propose the smallest practical fix. Skip speculative polish and personal style preferences. State when there are no actionable findings and mention material limits on what you could verify.

End with a single copy-ready Codex prompt covering every recommended fix. Include the relevant file or symbol, current behavior, desired behavior, and any focused verification needed. Ask for scoped changes that preserve existing behavior outside the findings. If no fixes are warranted, say so and omit the implementation prompt.

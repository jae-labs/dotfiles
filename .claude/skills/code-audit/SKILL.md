---
name: code-audit
description: Run a strict structural code-quality audit focused on abstraction fitness, file size limits, branching sprawl, and simplification. Do not invoke automatically; run only when explicitly requested by the user.
disable-model-invocation: true
---

# Structural Code Quality Audit

Audit the current diff or target module for maintainability, modularity, and
structural simplicity without changing observable behavior.

## Core Prompt

Look beyond local cleanup. Hunt for "code judo" restructurings that preserve
behavior while deleting whole branches, helper layers, or special-case flags.

## Standards to Enforce

1. **Structural Simplification:** Reject refactors that move complexity around
   without reducing concepts a reader must hold in mind.
2. **File Size Guard:** Flag any file pushed past ~1,000 lines without an explicit
   structural justification; recommend clean module decomposition first.
3. **No Spaghetti Growth:** Treat ad-hoc `if` branches, mode flags, and scattered
   special cases added to existing flows as design defects, not nits.
4. **No Needless Indirection:** Flag pass-through wrappers, identity helpers,
   and generic "magic" abstractions that obscure simple data flow.
5. **Tight Type & Layer Boundaries:** Question `any`, `unknown`, broad casts,
   and optional fields used to paper over missing invariants. Keep feature logic
   out of shared utilities and reuse existing canonical helpers.
6. **Atomic & Parallel Orchestration:** Flag brittle sequential steps that can
   safely run in parallel, or multi-step mutations that leave partial state.

## Output & Approval Bar

- Prioritize findings strictly by structural impact:
  1. Structural regressions or missed code-judo simplifications
  2. Tangled branching and layer leaks
  3. Type/boundary erosion and duplicated canonical helpers
  4. File size and decomposition issues
- Omit minor style nits when larger structural defects exist.
- Treat unresolved file sprawl (> 1k lines), tangled branching, boundary leaks,
  or wrapper bloat as presumptive blockers until simplified or justified.

---
name: deslop
description: Strip AI writing tells from text via a mechanical scan, meaning-first rewrite, and verification loop. Do not invoke automatically; run only when explicitly requested by the user.
disable-model-invocation: true
---

# Deslop

Remove AI writing patterns so text reads like a specific person making a
concrete point for a specific audience. Preserve meaning, facts, and register.

## Workflow: Scan -> Rewrite -> Re-scan (Max 4 Passes)

1. **Fix Target First:** Confirm venue (docs, PR, blog, email, social),
   audience, and exact claim. Never invent metrics, dates, or citations; leave
   `[ADD: detail]` if a fact is missing.
2. **Scan Mechanically:** Flag every occurrence of:
   - Negative parallelisms ("not just X, but Y", "less about X than Y",
     "the real X is Y", "X? Y.", "— not X, but —").
   - Inflated vocabulary (`pivotal`, `testament`, `tapestry`, `landscape`,
     `delve`, `plays a vital role in`).
   - Empty rule-of-three padding, false ranges ("from X to Y" with no midpoint),
     and hedged both-sidesing ("it is worth noting", "while X, also Y").
   - Uniform sentence cadence (3+ adjacent sentences of near-identical length)
     and stock skeletons ("In today's fast-paced world", "In conclusion").
3. **Rewrite by Meaning (Not Paraphrase):**
   - Triage every "not X, but Y": if X is a strawman, delete X and assert Y; if
     the contrast is real, state who holds X and concrete proof for Y; if empty,
     delete the sentence.
   - Replace puffery with plain verbs and facts. Commit to one clear stance.
   - Vary sentence length naturally. Keep at most one em dash per ~150 words.
   - Do not add forced slang, fake typos, or artificial "humanizer" attitude.
4. **Re-scan and Check Register:** Re-run the mechanical scan on the rewritten
   draft (rewrites often reintroduce tells) until zero pattern hits remain,
   match target venue register, and deliver text plus a brief fix count.

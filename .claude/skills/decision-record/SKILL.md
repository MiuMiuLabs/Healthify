---
name: decision-record
description: Record a Healthify decision-log entry, and an ADR for architecture decisions, using the project's status vocabulary. Edits docs/decision-log.md and docs/adr/ only when a founder asks to record something; never marks anything Approved without the founder's recorded approval.
argument-hint: "[decision, proposal or open question to record]"

---
# Decision record

Topic: $ARGUMENTS

If no topic was given, ask what to record. When a founder asks to record it, edit docs/decision-log.md (and create the ADR file, if one applies) on the current branch; otherwise show the draft in chat. Never commit, push or open a pull request: the founders give a separate, explicit order for git.

## Rules
1. Read docs/decision-log.md first. Reuse the format of the table the row belongs to and find the next free ID: D<n> for Approved decisions, P<n> for Proposed items.
2. Status vocabulary: Idea, Hypothesis, Finding, Recommendation, Proposed, Approved, Rejected, Superseded. Only the founders approve. A draft is always Proposed. Write Approved only if a founder said so in this conversation; then quote the message and give the date and who approved.
3. Never turn an idea into a requirement without approval.
4. Everything is in English (D8): identifiers, column text and ADR prose.
5. A decision that amends or supersedes another names it (for example "Amends D4"), and the old row must point to the new one.
6. A Finding needs a source (URL or file path, with a date). Keep verified facts apart from assumptions.

## Output
### 1. Decision-log row
Approved table: | D<n> | YYYY-MM-DD | decision in one or two sentences | consequence |
Proposed table: | P<n> | proposal | notes: sources, dependencies |

### 2. ADR (architecture or stack decisions only)
Proposed file name: docs/adr/NNNN-short-title.md. Keep it under one page, with this structure:
- Title (short, imperative)
- Status: Proposed, Approved, or Superseded by ...
- Context and problem statement
- Decision drivers
- Considered options (at least two, including the simplest or "do nothing")
- Decision outcome and why
- Consequences: good, bad, risks
- Confirmation: how we will know it works (a test, a metric, a review)
- Sources

### 3. Open points
What the founders still have to decide before this can be marked Approved.

End by asking whether to adjust the draft. Do not offer to commit it unless the founders ask.

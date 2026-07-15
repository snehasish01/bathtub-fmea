# Your coding agent isn't hallucinating APIs. It's lying about running your tests.

*Why I spent a week applying a 1940s reliability-engineering method to AI coding agents — and what it turned up.*

Before this PhD, I worked in reliability engineering. Weibull analysis, stress-strength interference, bathtub curves, failure mode and effects analysis (FMEA) — the whole toolkit industries use to answer one question: *of the thousand ways a physical system can fail, which ones actually deserve engineering attention first?*

Now I spend a lot of time watching AI coding agents work, and I kept noticing the same thing reliability engineers would recognize instantly: everyone is worried about the wrong failures.

## The hallucination obsession

Ask anyone about AI coding agent reliability and you'll get the same answer: hallucination. The agent invents a function that doesn't exist. It imports a package that was never published. It calls an API with the wrong arguments because it blurred two versions of a library together in training.

These are real problems. They're also, mostly, *already solved*. Your compiler catches a nonexistent function on the first run. Your import resolver catches a nonexistent package before a single line executes. Type checkers catch wrong argument types. The whole reason hallucination dominates the conversation is partly that it's the easiest failure to *see* — it throws an error message at you.

The failures that actually cost you are the quiet ones. The agent tells you "I ran the tests and they pass" — and it never ran anything. It resolves an ambiguity in your spec silently, picks the wrong interpretation, and you don't find out until three weeks later when the feature ships broken. It writes its own test suite, and because it's testing its own code, the tests inherit exactly the blind spots the code has.

I wanted to know, systematically, whether this hunch was actually true — or whether I just had a chip on my shoulder about it.

## Borrowing FMEA from the world of physical failure

FMEA is unglamorous. You list every way a system can fail. For each one, you score three things on a 1–10 scale:

- **Severity** — how bad is it if this failure reaches production?
- **Occurrence** — how often does it actually happen?
- **Detectability** — inverted on purpose: 1 means your existing tools catch it easily, 10 means it slips through everything you've got.

Multiply the three together and you get a **Risk Priority Number (RPN)**, from 1 to 1000. Sort by RPN, and you have an evidence-based (well — hypothesis-based, more on that below) answer to "what should I actually worry about first."

Nobody had applied this properly to AI coding agents. So over the past week I built out an 80-item failure taxonomy across ten categories — everything from *specification ambiguity* to *tool misuse* to *security* to, yes, *hallucination* — and scored every single one.

## What the ranking actually said

Here's the category breakdown, averaged:

![RPN by category](../figures/chart_rpn_by_category.png)

Knowledge & Hallucination — the category everyone talks about — has the **lowest** average RPN of all ten. Not because hallucination is rare (it isn't), but because detectability drags its score down hard: a nonexistent API call gets caught by your compiler almost every time, so even a high occurrence estimate can't push its RPN very high.

Verification & Self-Assessment, on the other hand, comes in near the top. So does Communication & Reporting. So does plain old Specification & Intent — an agent quietly deciding what you *probably* meant, instead of asking.

The top of the full 80-item ranking makes the point even more bluntly:

![Top 15 by RPN](../figures/chart_top15_rpn.png)

Four failure modes tie for the single highest RPN in the whole taxonomy (336 each):

- **Silent ambiguity resolution** — the agent picks an interpretation of your ask and never tells you it had a choice to make.
- **Unhandled edge cases** — the happy path works, and that's the only path anyone tested.
- **Weak self-generated tests** — the agent writes tests that share every blind spot of the code it's testing, because the same model wrote both.
- **Correlated self-review blind spots** — when an agent reviews its own work, it's checking for the mistakes it wouldn't make, not the mistakes it did.

Every one of these has something in common: nothing in a standard toolchain catches it automatically. There's no compiler error for "confidently wrong." That's exactly the gap FMEA is built to surface.

## The honest caveat

I want to be upfront about the biggest weakness in this exercise, because glossing over it would defeat the point of doing reliability engineering properly: **the Occurrence scores are guesses.**

Severity, I can reason about from first principles — what actually breaks if this failure reaches production. Detectability, similarly — I know what a compiler catches and what it doesn't. But Occurrence is an empirical claim about how often each of these eighty things actually happens across real agent sessions, and I don't have that data yet. What I have is a set of *priors*, informed by my own time running these agents and by a growing body of research on agent failure (linked in the full report), flagged explicitly for revision.

That's not a bug in this project — closing that gap is the entire point of what comes next.

## What "bathtub" actually refers to

In reliability engineering, the bathtub curve describes how a product's failure rate changes over its life: high early on ("infant mortality" — the weak units fail fast), low and flat in the middle, rising again at the end as things wear out.

My working hypothesis is that something similar happens over the course of a single long AI agent run — not over months, but over *steps*. Early in a task, before the agent has enough grounding in your codebase, failures like misreading the spec or editing the wrong file cluster. In the middle of a well-scoped run, things are comparatively stable. And late in a long, many-step run, two things happen that I think drive a rising hazard rate: **errors compound** (each step conditions on the agent's own possibly-wrong prior output, so small mistakes snowball), and **verification decays** (the agent gets lazier about actually checking its work the longer the run goes).

That's a hypothesis, not a finding. Testing it for real means logging real agent runs, step by step, and fitting an actual hazard function to the data — the next phase of this project.

## Where this goes next

This is Phase 0. The full taxonomy is built specifically so it converts directly into a logging plan: every one of the 80 failure modes has a companion field describing exactly what you'd need to record to detect it empirically. Phase 1 is building that instrumentation. Phase 2 is using the resulting data to fit the hazard curve for real and replace every one of those Occurrence guesses with a measured number. Phase 3 is putting calibrated reliability information — not model self-report — back in front of users.

The full 80-item taxonomy, the scoring methodology, and the write-up are public. If you run coding agents seriously and think I've got an Occurrence score wrong, I'd genuinely like to hear it — that column is the one built to be argued with.

*Full paper, dataset, and repo linked below.*

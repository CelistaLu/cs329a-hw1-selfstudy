# HW4 | From Search to Trustworthy Self-Improving Agents

My answers to the study group's conceptual exercises for lectures 7–9.

## Lecture 7 · Self-improvement and deep research

### 1. Why can an agent generate a correct program and still submit a wrong one?

I would improve candidate selection first. Correct programs already appear in the pool, but the public examples let incorrect ones through as well. I would add edge cases and compare candidates against a simple reference implementation on small inputs.

### 2. When is it worth searching in stages?

To find the former teams of last year's championship coach, I would first establish who won and who coached the team at the time. That gives me the name and date I need for the next search, even if the team has since changed coaches.

### 3. Does correcting a report show that the model learned?

Checking the source helped the agent correct one date. Its weights stayed fixed, and a single correction tells me little about future reports. I would compare date errors on fresh tasks with and without source checking to measure what the workflow contributes.

## Lecture 8 · Evaluating agents on long-horizon tasks

### 4. What does a one-hour 50% time horizon mean?

On this benchmark, the agent's estimated chance of success is about 50% for tasks that take a skilled human about an hour. The hour refers to human task duration. Predicting delivery time for a customer would also require measuring agent runtime and success on representative customer tasks.

### 5. Did the agent miss a dependency because it failed to find the files?

I would give the same handover task to the same agent under two conditions. In one it locates its own files, and in the other it receives a checked set containing the dependency. If omissions drop in the second condition, retrieval deserves attention. If they persist, I would check how the agent interprets and uses the files.

### 6. Does a link to the project website support a claim about rework?

The website reports processing speed, so the claim that rework fell still needs evidence. I would look for before-and-after rework rates measured on the same basis. Without those figures I would limit the report to the speed finding the source actually supports.

## Lecture 9 · Future research directions

### 7. Does agreement among three models make a claim more reliable?

I would spend the budget on an independent fact-check. All three models relied on the same faulty summary, so another vote could repeat the same error. I would trace the claim back to the original record or check an independent first-hand source.

### 8. How would I check a verifier that rejects unusual but valid proofs?

I would have a second verifier use a different method to review the rejected proofs. When the two disagree, I would retain the proof for human review. I would test the procedure on known valid proofs with unusual arguments and measure how often they are still wrongly discarded.

### 9. How should an agent set better practice problems for itself?

I would adjust difficulty and prioritize problems the solver sometimes gets right across several attempts. When nearly every first attempt succeeds, there is little evidence of what still needs practice. Mixed outcomes give me examples of both successful reasoning and points where it breaks down.

### 10. Which requests should go to the larger model?

I would use the smaller model for routine meeting minutes and route cross-document checks, conflicts, and exceptions to the larger model. If only one statement in a set of minutes is disputed, I would send just that claim and its supporting passages for review. This concentrates the extra energy cost on the work where the larger model performs better.

---
name: debugging
description: Debugging and error-handling prompt. Describe what happened, ask for the cause, the fix, and proof.
---

# Debugging prompt

Describe what you saw, make the agent do the work, and ask for proof.

```text
Something is broken.
What I did: <steps>
What I expected: <expected result>
What happened instead: <what you saw, error text if any>

Find the cause before changing anything. Tell me the cause in one plain sentence.
Then fix it, and don't change anything else.
Run it again the same way I did and show me it works now.
If you can't reproduce it, say so and tell me what you checked.
```

## Example in action (illustrative)
```text
Something is broken.
What I did: clicked "Add book" with the title filled in.
What I expected: the book appears in the list.
What happened instead: nothing, and the page went blank.

Find the cause before changing anything. Tell me the cause in one plain sentence.
Then fix it, and don't change anything else.
Run it again the same way I did and show me it works now.
If you can't reproduce it, say so and tell me what you checked.
```

Agent reply (made up): "Cause: the list tried to read a saved date that didn't exist yet. Fixed in `app.js`. Proof: added a book, it appears, page reloads and the book is still there."

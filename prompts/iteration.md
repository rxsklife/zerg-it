---
name: iteration
description: Iteration prompt for the next round after you look at a result.
---

# Iteration prompt

Use this after you look at what the AI made and want it improved.

```text
I looked at <what you made>. Here's what I see as the person using it:
- <what's wrong or missing, from the user's point of view>
- <what feels off>

Keep: <what already works, don't touch it>
Change: <the specific fixes>
Don't add: <extras I didn't ask for>

Think about it like I'm the <user>: <how I'll use it>.
You can do better. Lock it in.
When it's done, show me the before and after.
```

## Example in action (illustrative)
```text
I looked at the book tracker. Here's what I see as the person using it:
- The add button is tiny on my phone.
- New books show up at the bottom, I want the newest on top.

Keep: the colors and the list layout.
Change: bigger add button, newest first.
Don't add: search or filters yet.

Think about it like I'm the user: I add a book one-handed on my phone.
You can do better. Lock it in.
When it's done, show me the before and after.
```

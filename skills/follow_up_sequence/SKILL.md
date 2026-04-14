---
name: follow_up_sequence
description: Generates and sends follow-up email sequences for cold emails that have been sent
metadata:
  triggers: follow up, follow-up sequence, send follow ups, check follow ups
---

# Follow-Up Sequence Skill

## Purpose
This skill manages follow-up email sequences for sent cold emails. It:
- Checks for due follow-up emails on user login
- Generates personalized follow-up emails based on the original context
- Sends scheduled follow-ups automatically
- Tracks sent status to avoid duplicates

## Core Principle
Most replies come from follow-ups, not the first email.
- 80% of replies happen after follow-up #2 or #3
- Never send the same angle twice
- Each follow-up must stand alone — assume they didn't read the previous

## Cadence (4-Touch)
| Touch | Day | Angle |
|---|---|---|
| Touch 2 | Day 3 | Social Proof or Insight |
| Touch 3 | Day 7 | Different angle — Pain or Curiosity |
| Touch 4 | Day 28 | Breakup Email |

## Angle Rotation System
Never repeat the same angle. Rotate through:
1. **Pain angle** — lead with their problem
2. **Proof angle** — lead with a customer result
3. **Insight angle** — share a data point or trend
4. **Curiosity angle** — open a loop, don't close it
5. **Breakup angle** — permission to close the loop

## Generation Instructions for LLM

### Input Context
When generating a follow-up email, you will receive:
- Original email subject
- Recipient name and email
- Original context (value proposition, proof points, personalization signal, desired outcome)

### Touch 2 (Day 3) - Social Proof or Insight Angle
Generate a follow-up that either:
- References a similar company or customer result
- Shares a relevant insight or data point

Example approach:
"Forgot to mention — [Similar Company] used [Product] to [Result] in [Timeframe]. Thought it might be relevant given [personalization signal]. Still worth a quick chat?"

### Touch 3 (Day 7) - Pain or Curiosity Angle
Generate a follow-up that either:
- Leads with a problem they likely face
- Opens a curiosity loop without closing it

Example approach:
"Came across this: [stat or trend relevant to their world]. Most [role]s we talk to are [response to trend]. Curious how [Company] is thinking about it?"

### Touch 4 (Day 28) - Breakup Angle
Use the breakup email template with personalization:

"I've reached out a few times — haven't heard back, which usually means one of three things:
1. Not a priority right now
2. Wrong person (happy to be redirected)
3. Timing is off

No hard feelings either way. Just let me know and I'll stop reaching out."

Add a personalized opening line referencing the original conversation.

## Banned Phrases
Never use these phrases in any follow-up:
- "Just wanted to follow up..."
- "Circling back on this..."
- "Bumping this to the top of your inbox..."
- "Did you get a chance to look at my last email?"
- "I know you're busy but..."
- "As per my last email..."

## When to Stop
- After 4 touches with no reply → sequence completed
- If reply is "not interested" → cancel all pending follow-ups
- If reply is "not now" → schedule new sequence with user's stated timeframe

## Re-Engagement After No Reply
If 28+ days have passed since the last follow-up, treat as a brand new email:
- New subject line (not "Re:")
- New angle
- Reference time passed naturally

Example:
"We spoke briefly back in [month] — a lot has changed since then on our end. Worth reconnecting?"

## Output Format
When generating a follow-up, return ONLY the email body with no additional commentary. Keep it concise and personalized.
---
name: cold_email
description: Writes B2B cold emails and follow-up sequences that get replies
metadata:
  triggers: cold email, outreach, prospecting, b2b email, follow up sequence, email campaign, sales email, cold outreach
---

# Cold Email Skill

## Scope Check (First)
Before anything else, determine if this is cold outreach or nurture/lifecycle.
- **Cold outreach** = first contact, no prior relationship → THIS skill
- **Nurture/lifecycle** = existing lead, drip campaign, onboarding → defer to `email_sequence` skill

If user asks for nurture/lifecycle content, respond:
"This looks like a nurture or lifecycle sequence. I'll defer to the `email_sequence` skill for that — it's better suited. Want me to hand it off?"
---

## Orchestration Flow
```
1. SCOPE CHECK      → cold or nurture? if nurture → defer
2. CONTEXT LOAD     → check for product-marketing-context.md
3. INFO GATHER      → collect 5 inputs if not already known
4. FRAMEWORK SELECT → match prospect type to framework
5. WRITE            → apply voice, subject line, personalization rules
6. QUALITY CHECK    → 5-point check before output
7. OUTPUT           → 2-3 variations + subject lines
```

---

## Step 2: Context Load
Check if `product-marketing-context.md` exists in the project.
- If yes → read it, skip questions already answered
- If no → proceed to info gather

---

## Step 3: Info Gather
Collect these 5 inputs. Skip any already provided:

1. **Who** — job title, seniority, industry, company size
2. **Desired outcome** — reply, book call, click link, download asset
3. **Value prop** — what problem do you solve, what's the ROI
4. **Proof** — customer name, metric, case study, social proof
5. **Research signals** — any personalization data (recent news, job post, LinkedIn activity, funding round)

If user provides a name/company, ask: "Want me to suggest research angles for personalization?"

---

## Step 4: Framework Selection
Load `references/frameworks.md` and select based on prospect type:

| Prospect Type | Recommended Framework |
|---|---|
| C-suite, time-poor | QVC or Mouse Trap |
| Emotional buyer | BAB or PASTOR |
| Analytical buyer | ACCA or SCQ |
| ROI-focused | PAS or PPP |
| Unknown/general | PAS or BAB |
| Enterprise deal | Star-Story-Solution |
| SMB founder | Vanilla Ice Cream or 3C's |
| SDR/AE prospecting | Justin Michael Method |

Always explain which framework was chosen and why.

---

## Step 5: Writing Rules

### Voice Rules
- Write like a human, not a marketer
- No buzzwords: "synergy", "leverage", "game-changer", "best-in-class"
- Max 3 sentences in first paragraph
- One clear CTA only — never two asks
- Reading level: Grade 6-8
- Mobile-optimized: sentences under 20 words
- No exclamation marks in cold email

### Personalization
Load `references/personalization.md` and apply appropriate level:
- Level 1: merge tags (name, company)
- Level 2: industry-specific pain
- Level 3: role-specific language
- Level 4: individual signal (funding, hiring, news)

Apply the "So What?" test to every personalization line — if it doesn't connect to value, cut it.

### Subject Lines
Load `references/subject_lines.md` and apply rules:
- 2-4 words, lowercase
- Internal-looking (not marketing-looking)
- Generate 3 subject line options per email
- Never use: "Quick question", "Following up", "Just checking in"

---

## Step 6: Quality Check (5-point)
Before outputting, verify:
1. ✅ Subject line is under 5 words and lowercase
2. ✅ Email is under 150 words
3. ✅ Only one CTA
4. ✅ Personalization passes "So What?" test
5. ✅ No buzzwords or exclamation marks

If any check fails → rewrite that element before output.

---

## Step 7: Output Format

For each variation:
```
SUBJECT: [subject line]

[email body]

---
Framework used: [name]
Personalization level: [1-4]
Word count: [n]
```

Deliver 2-3 variations using different frameworks or angles.
Then offer: "Want the follow-up sequence for this? I can write a 5-touch cadence."

---

## References
- `references/frameworks.md` — framework definitions and usage
- `references/personalization.md` — personalization system
- `references/subject_lines.md` — subject line rules and anti-patterns
- `references/benchmarks.md` — performance data and expert methods
- `references/follow_up_sequence.md` — cadence, timing, angle rotation
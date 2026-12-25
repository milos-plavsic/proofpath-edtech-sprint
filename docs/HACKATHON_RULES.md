# Agora EdTech Sprint (HCM): official rules and event facts

**Research snapshot:** 25 December 2026. The facts below were retrieved from the hackathon-specific Devpost data endpoints and cross-checked against the event rules page where applicable. Re-check the live event page before submitting because organisers can update event settings.

- Event: [Agora EdTech Sprint (HCM)](https://agora-edtech-sprint-hcm.devpost.com/)
- Rules: https://agora-edtech-sprint-hcm.devpost.com/rules
- Host: VisionTech
- Event metadata location: Ho Chi Minh City, Vietnam
- Metadata reports `online: false`; physical attendance/remote eligibility is not fully resolved by the written rules.
- Status on the research date: submissions open.

## Official schedule

Devpost returned the following schedule with timezone metadata `Eastern Time (US & Canada)`:

| Milestone | Returned UTC timestamp | Interpreted event time |
|---|---:|---|
| Submissions open | 2026-12-22 05:00 UTC | 2026-12-22 00:00 EST |
| Submission deadline | 2026-12-28 22:00 UTC | 2026-12-28 17:00 EST |
| Judging starts | 2026-12-30 14:00 UTC | 2026-12-30 09:00 EST |
| Judging ends | 2026-12-31 22:00 UTC | 2026-12-31 17:00 EST |
| Winners announced | 2027-01-01 14:00 UTC | 2027-01-01 09:00 EST |

**Serbia time:** In December Serbia observes CET (UTC+1), so the submission deadline is **28 December 2026 at 23:00 CET**. Target an earlier internal freeze; do not work up to the platform deadline.

## Eligibility data

The structured eligibility response reported:

- Age: above the legal age of majority in the participant's country of residence.
- Geographic eligibility: all countries/territories, excluding Brazil, Crimea, Cuba, Iran, North Korea, Quebec and Russia.
- Occupation: all occupations.
- Company: no company required.
- Team: no team required; individual participation is allowed. The formal rules say individuals or teams may compete.
- No minimum or maximum team size was returned.

Serbia was not included in the returned exclusion list. This does **not** by itself resolve whether in-person attendance is required or whether remote participation is permitted.

## Formal rules: project and submission requirements

The formal rules state:

- Projects must address a real-world problem and demonstrate commercial potential.
- Participants must develop a functional prototype or Minimum Viable Product (MVP).
- Projects must include a clear business model and monetisation strategy.
- Participants must submit a project description, source code or repository link, demo video, and pitch deck.
- All third-party tools, resources and libraries must be properly acknowledged.

The formal rules also say participants retain ownership of their original projects and intellectual property, subject to applicable third-party licences. Professional and respectful conduct is required; plagiarism, harassment, discrimination and fraudulent activities are prohibited.

## Structured submission configuration

The submission-requirements endpoint returned:

- Submission object: `submission`.
- Demo video: **required**.
- Website: not required.
- ZIP file: not required.
- Custom submission questions: none returned.
- Description field: no separate structured description returned.

Interpretation: the formal rules still require a project description, repository/source link, demo video and pitch deck. The absence of custom upload fields does not cancel requirements stated in the formal rules. Confirm how the pitch deck should be included on Devpost if the submission UI does not expose a dedicated field.

## Prizes

The structured prize endpoint returned a total advertised pool of **$8,000**:

| Prize | Amount | Winners | Returned description |
|---|---:|---:|---|
| Internship | $2,000 | 3 | Internship opportunities and startup development opportunities, mentorship, possible investor/co-founder connections and MVP support. |
| Claude Ultra | $100 | 20 | Claude Ultra. |

The structured data labels the first prize type as cash while the description also describes internship and startup-development opportunities. Clarify the exact award composition with the organiser. Funding, mentorship and internship opportunities are subject to further evaluation and are not guaranteed.

## Judging: material inconsistency

The formal rules list five qualitative dimensions:

1. Innovation and originality.
2. Technical implementation.
3. Market potential and scalability.
4. Business model and revenue potential.
5. Product demonstration and pitch quality.

No numerical weights are included in the formal rules text retrieved.

However, the structured judging-criteria endpoint returned exactly one criterion: **Entertainment**, with a scoring scale of 1–5, no description and no tracks. This does not match the five formal dimensions. It may be an incomplete or misconfigured event setting. Do not optimise solely for Entertainment until VisionTech confirms the actual rubric in writing.

## Announcements

The announcements endpoint returned zero announcements at the time of retrieval (25 December 2026). Re-check for late deadline changes, clarifications or rule updates.

## Strategic implications

- Build a real, functional MVP and demonstrate a complete user journey.
- Make the commercial model explicit, including buyer, user, pricing logic and a plausible route to market.
- Provide a public repository and clear source/third-party attribution.
- Record a public demo video before the deadline.
- Include the pitch deck even if the Devpost custom-field configuration does not expose a dedicated pitch-deck upload field.
- Obtain written clarification of remote participation, in-person requirements, judging rubric and pre-existing code reuse.

## Accuracy note

This document is a research snapshot, not legal advice or a replacement for the live event page. If this document conflicts with the current Devpost website or organiser instructions, the current official website and organiser instructions prevail.

# Requirement Verification Questions - Module 2

## Question 1: Handling malformed handbook sections
If a section in the handbook doesn't match the expected pattern (missing rule ID, or text between rules that doesn't have a heading), how should `split_into_rules()` handle it?

**Options:**
- A. Skip it silently and only return well-formed rules
- B. Include it as an unnamed passage with a generated ID
- C. Raise an error and stop processing
- D. Other (please describe)

**Recommended:** A - The handbook is controlled content. The tests expect exactly 12 rules from the saved handbook, so skipping malformed sections matches that expectation.

[Answer]:A. Skip it silently and only return well-formed rules

---

## Question 2: Score boundary enforcement
When converting Chroma's cosine distance to a score (1 - distance), should we clamp the result to [0, 1] in case floating-point errors cause values slightly outside this range?

**Options:**
- A. Yes, use `max(0.0, min(1.0, score))` to ensure scores stay in [0, 1]
- B. No, trust that Chroma always returns valid distances
- C. Raise an error if the score falls outside [0, 1]
- D. Other (please describe)

**Recommended:** A - Defensive coding. The module's rules say "kept between 0 and 1", and floating-point arithmetic can produce tiny errors like 1.0000001 or -0.0000001.

[Answer]:A. Yes, use `max(0.0, min(1.0, score))` to ensure scores stay in [0, 1]

---

## Question 3: Rule ID matching strategy
When `found_rule_ids()` looks for rule IDs in Gemini's reply, should it match case-sensitively?

**Options:**
- A. Case-sensitive only: "FIN-001" matches, "fin-001" doesn't
- B. Case-insensitive: both "FIN-001" and "fin-001" match
- C. Normalize to uppercase before matching
- D. Other (please describe)

**Recommended:** A - The handbook uses uppercase rule IDs (FIN-001, AUTO-001), and the given `RULE_ID` regex pattern matches uppercase letters only. Gemini typically preserves case when citing rule IDs.

[Answer]:A. Case-sensitive only: "FIN-001" matches, "fin-001" doesn't

---

## Question 4: Duplicate rule ID citations
If Gemini mentions the same rule ID multiple times in its reply (e.g., "According to FIN-001... and also FIN-001..."), should `found_rule_ids()` include it once or multiple times?

**Options:**
- A. Include each rule ID only once (deduplicate)
- B. Include it multiple times in order of appearance
- C. Include it once at its first appearance position
- D. Other (please describe)

**Recommended:** C - The function's docstring says "in the order the reply first names them", which implies first appearance and no duplicates. The desk shows each rule as a source once.

[Answer]:A. Include each rule ID only once (deduplicate)

---

## Question 5: Empty search results handling
If Chroma returns fewer than TOP_K results (e.g., handbook has only 12 rules but TOP_K is 5), should `search()` pad the results or return what it finds?

**Options:**
- A. Return only the actual results (could be fewer than TOP_K)
- B. Pad with empty passages to always return TOP_K items
- C. Raise an error
- D. Other (please describe)

**Recommended:** A - Return what Chroma finds. The handbook has 12 rules, so we'll get 5 results. But if the index had only 3 rules, we should return 3, not pad to 5.

[Answer]:A. Return only the actual results (could be fewer than TOP_K)

---

## Assumptions

Based on the given code and tests, I'm assuming:

1. **The handbook format is stable**: Each rule starts with `### **RULE-ID Title**` as the pattern shows. The saved handbook has exactly 12 rules.

2. **Chroma is configured correctly**: The collection uses cosine distance (as `build_index.py` sets), so distance values are in [0, 2] and we convert to similarity scores in [0, 1].

3. **Rule IDs are unique**: No two rules share the same ID, so we can use rule_id as the Chroma document ID.

4. **The search never fails**: If Chroma is working, it always returns results (possibly with low scores). We don't need error handling for "no results found".

5. **Handler validates passages**: The `handler.py` already checks `if passages:` before using search results, so our functions can assume they're called with valid inputs.

---

Please fill in your answers above and let me know if you'd like to change any assumptions.

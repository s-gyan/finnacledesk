# Requirements - Module 2: RAG over the Handbook

## Goal

Enable FinnacleDesk to answer Finance policy questions from the company handbook instead of from Gemini's training data. The desk must cite only rules that actually exist in the handbook, never made-up rule IDs.

## Functional Requirements

### FR1: Parse handbook into searchable rules
**What:** `split_into_rules()` extracts individual rules from the handbook text.
- Input: cleaned handbook markdown text
- Output: list of 12 rule dicts, each with `rule_id`, `title`, `text`, and `full_content`
- Each rule starts with a heading matching `RULE_ID_PATTERN`: `### **FIN-001 Meals**`
- A rule's text runs from after its heading to the start of the next heading (or end of file)
- Sections without valid rule IDs are skipped silently
- **Test:** `test_the_handbook_splits_into_its_12_rules()` - exactly 12 rules returned
- **Test:** `test_each_rule_has_its_id_title_and_text()` - FIN-001 has title "Meals", text contains "2,500", text excludes "FIN-003"

### FR2: Find semantically similar rules
**What:** `search()` finds the TOP_K (5) handbook rules closest in meaning to the user's question.
- Input: question text (string)
- Output: list of up to TOP_K passage dicts, best match first
- Each passage has: `rule_id`, `title`, `text`, `source`, and `score` (0 to 1)
- Uses `embed_question()` to convert the question to a vector
- Uses `open_collection()` to access the Chroma index
- Queries Chroma with the question vector
- Score is `1 - cosine_distance`, clamped to [0, 1] to handle floating-point errors
- Returns actual results found (may be fewer than TOP_K if index is small)
- **Test:** `test_the_closest_rule_comes_first()` - FIN-003 is first result with score > 0.99
- **Test:** `test_passages_are_best_first_with_all_their_fields()` - scores descending, all in [0, 1], all required fields present

### FR3: Filter citations to real rule IDs only
**What:** `found_rule_ids()` returns only the rule IDs Gemini cites that the search actually found.
- Input: Gemini's reply text, list of passage dicts from search
- Output: list of rule IDs in the order the reply first mentions them, deduplicated
- Scans the reply for rule IDs using the `RULE_ID` regex pattern (uppercase letters, hyphen, 3 digits)
- Keeps only IDs that appear in the passages list
- Preserves first-mention order, no duplicates
- Pure Python function, no AI calls
- **Test:** `test_only_rule_ids_the_search_found_are_kept()` - FIN-099 excluded, FIN-001 kept
- **Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` - end-to-end: FIN-099 not in citations, FIN-001 is

## Guardrails

### G1: No invented sources
**Risk:** Gemini invents plausible-sounding rule IDs (like FIN-099) that don't exist. Showing these as sources would mislead employees.
**Enforcement:** `found_rule_ids()` acts as a filter: it checks every rule ID against the passages list. Only IDs that appear in `passages[i]["rule_id"]` are returned. Handler then builds citations from this filtered list.
**Test:** `test_a_made_up_rule_is_never_shown_as_a_source()` - FIN-099 appears in reply but not in citations

### G2: Accurate text extraction
**Risk:** A rule's text accidentally includes the next rule's content, causing the desk to cite wrong information.
**Enforcement:** `split_into_rules()` stops each rule's text at the next heading that matches `RULE_ID_PATTERN`. Regex matching ensures clean boundaries.
**Test:** `test_each_rule_has_its_id_title_and_text()` - FIN-001's text does not contain "FIN-003"

### G3: Score validity
**Risk:** Floating-point arithmetic errors cause scores outside [0, 1], breaking UI display or logic that checks confidence levels.
**Enforcement:** `search()` clamps each score: `max(0.0, min(1.0, 1 - distance))`
**Test:** `test_passages_are_best_first_with_all_their_fields()` - all scores satisfy `0.0 <= s <= 1.0`

## How Requirements Are Tested

| Requirement | Test | Method |
|-------------|------|--------|
| FR1 - Parse rules | `test_the_handbook_splits_into_its_12_rules()` | Counts rules, validates IDs |
| FR1 - Text boundaries | `test_each_rule_has_its_id_title_and_text()` | Checks FIN-001 content |
| FR2 - Semantic search | `test_the_closest_rule_comes_first()` | Fake embedder points to FIN-003 |
| FR2 - Score and fields | `test_passages_are_best_first_with_all_their_fields()` | Validates structure |
| FR3 - Filter IDs | `test_only_rule_ids_the_search_found_are_kept()` | Direct function test |
| G1 - No fake sources | `test_a_made_up_rule_is_never_shown_as_a_source()` | End-to-end handler test |
| G2 - Boundaries | `test_each_rule_has_its_id_title_and_text()` | Checks FIN-003 not in FIN-001 |
| G3 - Score bounds | `test_passages_are_best_first_with_all_their_fields()` | Range check on scores |

All tests use the saved handbook, a fake embedder, and a throwaway Chroma collection, so no API key is needed. The optional live test (`test_live_the_meal_question_finds_fin_001()`) runs only when `RUN_LIVE=1` and verifies the real index finds FIN-001 for a meal question.

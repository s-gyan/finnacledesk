# Execution Plan - Module 2

## Scope

Fill three functions in two existing files. No new files except optional test files. No changes to the given helpers, handler, main, UI, or locked tests.

## Files to Change

### 1. `build_index.py` - Add rule parsing logic
**Function:** `split_into_rules(text: str) -> list[dict]`
**What changes:**
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings in the text
- For each match, extract rule_id (group 1) and title (group 2)
- Extract text from after the heading to the start of the next heading
- Build `full_content = f"{rule_id} {title}\n\n{text}"`
- Return list of dicts with `rule_id`, `title`, `text`, `full_content`

**What stays:** Everything else - download, clean, embed, store logic is given and working

### 2. `handbook_search.py` - Add search and filtering logic
**Function 1:** `search(question: str) -> List[dict]`
**What changes:**
- Call `embed_question(question)` to get the question vector
- Call `open_collection()` to get the Chroma collection
- Query the collection with the vector, requesting TOP_K results
- For each result, extract metadata and distance
- Calculate score: `max(0.0, min(1.0, 1 - distance))`
- Build passage dict with rule_id, title, text, source, score
- Return list of passages, best first

**Function 2:** `found_rule_ids(reply: str, passages: List[dict]) -> List[str]`
**What changes:**
- Use `RULE_ID.findall(reply)` to find all rule IDs in the reply
- Extract the set of rule IDs from passages
- Filter found IDs to keep only those in passages
- Deduplicate while preserving first-mention order
- Return filtered list

**What stays:** `open_collection()`, `embed_question()`, constants, imports

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module2.py`
   - All 6 tests must pass (live test skipped without RUN_LIVE=1)
   
2. **Index building:** `uv run build_index.py`
   - Must complete successfully
   - Final line: "Rules indexed: 12"
   
3. **Integration test 1:** `uv run ask.py "What is my meal limit?" --as E012`
   - Reply should cite FIN-001
   - Citations list should contain only rules mentioned in the reply
   
4. **Integration test 2:** `uv run ask.py "What does rule FIN-099 say?" --as E012`
   - Should show no citation for FIN-099 (made-up rule)
   
5. **Validation:** `uv run check.py`
   - All 8 checks must pass

## What We Will NOT Do

- Change `handler.py`, `main.py`, or any UI files
- Modify the download or embedding logic in `build_index.py`
- Change `open_collection()` or `embed_question()` in `handbook_search.py`
- Alter the locked test file `tests/test_module2.py`
- Add new dependencies (chromadb 1.5.9 is pinned and working)
- Modify the handbook file itself
- Change how Chroma is configured (cosine distance is already set)

## Work Units

This is one unit of work:
1. Implement `split_into_rules()` in `build_index.py`
2. Implement `search()` in `handbook_search.py`
3. Implement `found_rule_ids()` in `handbook_search.py`
4. Run all tests and verify success criteria

The three functions are interdependent (search needs parsed rules, handler needs search and filtering), so they're implemented together as one deliverable.

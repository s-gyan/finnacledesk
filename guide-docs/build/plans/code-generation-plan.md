# Code Generation Plan - Module 2

## Implementation Steps

### Step 1: Implement `split_into_rules()` in `build_index.py`
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all rule headings (returns match objects with position info)
- [x] Loop through matches, for each one:
  - [x] Extract `rule_id` from match.group(1) and `title` from match.group(2)
  - [x] Find text start position: `match.end()` (after the heading)
  - [x] Find text end position: start of next match, or `len(text)` if last rule
  - [x] Extract text slice, strip whitespace
  - [x] Build `full_content = f"{rule_id} {title}\n\n{text}"`
  - [x] Append dict with all four fields to results list
- [x] Return the list of rule dicts

**Why this approach:** `finditer()` gives us both the matched text and positions, so we can slice between matches to get each rule's text without it bleeding into the next rule.

### Step 2: Implement `search()` in `handbook_search.py`
- [x] Call `question_vector = embed_question(question)` to get the question as a vector
- [x] Call `collection = open_collection()` to get the Chroma collection
- [x] Call `collection.query(query_embeddings=[question_vector], n_results=TOP_K)` to search
- [x] Extract results from the query response:
  - [x] `ids` - list of rule IDs
  - [x] `distances` - list of cosine distances
  - [x] `metadatas` - list of metadata dicts
- [x] Loop through results (use `zip()` to iterate parallel lists):
  - [x] Calculate `score = max(0.0, min(1.0, 1 - distance))` to clamp to [0, 1]
  - [x] Build passage dict: `rule_id`, `title`, `text`, `source` from metadata, plus `score`
  - [x] Append to results list
- [x] Return the list of passage dicts (already best-first from Chroma)

**Why this approach:** Chroma's `query()` returns parallel lists (ids, distances, metadatas). We zip them together and convert cosine distance to similarity score. Clamping handles floating-point edge cases.

### Step 3: Implement `found_rule_ids()` in `handbook_search.py`
- [x] Use `RULE_ID.findall(reply)` to find all rule IDs mentioned in Gemini's reply (returns list of strings)
- [x] Build a set of rule IDs from passages: `{p["rule_id"] for p in passages}`
- [x] Filter the found IDs to keep only those in the passages set
- [x] Deduplicate while preserving order (use dict.fromkeys() trick or manual loop with seen set)
- [x] Return the filtered, deduplicated list

**Why this approach:** `findall()` extracts all matches. We filter against the passages set (O(1) lookup), then deduplicate with order preservation using `dict.fromkeys()` which keeps first occurrence.

### Step 4: Run tests and verify
- [x] Run `uv run pytest tests/test_module2.py` - all tests pass
- [x] Run `uv run build_index.py` - completes with "Rules indexed: 12"
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012` - no citation for FIN-099
- [x] Run `uv run check.py` - all checks pass

## Technical Notes

**Vector embeddings and cosine distance:**
- Chroma stores embeddings as vectors (lists of numbers)
- Cosine distance measures angle between vectors: 0 = same direction (identical meaning), 2 = opposite
- We convert to similarity: score of 1 = very similar, 0 = not similar
- The question uses task_type "RETRIEVAL_QUERY", passages used "RETRIEVAL_DOCUMENT" (already done in given code)

**Why deduplicate rule IDs:**
- Gemini might say "FIN-001 covers meals (see FIN-001)" - same ID twice
- The desk UI shows each rule once in the sources list
- We keep first mention to preserve relevance order

**Edge cases handled:**
- Malformed sections without rule IDs: skipped by only processing regex matches
- Fewer results than TOP_K: Chroma returns what it finds, we return that
- Floating-point errors in scores: clamped to [0, 1]
- Made-up rule IDs: filtered out by checking against passages

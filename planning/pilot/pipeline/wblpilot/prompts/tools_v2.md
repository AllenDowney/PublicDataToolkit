# Your tools

You work through one command, run with Bash. Substitute nothing in it except the arguments:

    {cmd} <command> [arguments]

| Command | What it does |
|---|---|
| `fetch_document URL` | fetch and archive a page or PDF; prints its doc_id and the start of the text |
| `read_document DOC_ID OFFSET LENGTH` | read part of a fetched document (up to 12000 characters) |
| `find_in_document DOC_ID TERM [TERM ...]` | find words or phrases in a fetched document |
| `record_claim` | record one claim; JSON on stdin (below) |
| `submit_history` | submit the finished history; JSON on stdin (below) |
| `log_search QUERY` | record each web search you run, with its exact query |
| `claims` | list your claims so far |

Fetch documents only with `fetch_document`: it is the only way a document can be cited. Use the WebSearch tool to find sources, always with blocked_domains set to {blocked}, and log each query with `log_search`.

Pass JSON with a quoted heredoc, so the shell leaves the text alone:

    {cmd} record_claim <<'JSON'
    {{"doc_id": "D1234567890", "quote": "...", "translation": "...", "claim_type": "provision_in_force",
     "law": "Family Code, Art. 12", "effect": "restricts", "rule_clause": "husband_veto",
     "passage_date": null, "promulgation_date": null, "in_force_date": "1901-01-01", "date_note": null,
     "source_type": "statute_text", "supports": "One sentence on what the quote establishes."}}
    JSON

Every field is required (use null where the schema allows it):
- claim_type: provision_in_force, enactment, amendment_or_repeal, comprehensive_statement, dating_evidence, context
- effect: restricts, does_not_restrict, removes_restriction, creates_restriction, none
- rule_clause: husband_veto, condition_on_wife_only, disobedience_consequence, general_bar, same_for_both_spouses, obedience_clause_no_effect, occupation_specific, other, not_applicable
- source_type: statute_text, official_gazette, court_decision, government_publication, scholarly, international_or_ngo_report, news, other
- dates: "YYYY", "YYYY-MM" or "YYYY-MM-DD", or null; only dates the quote shows (otherwise null, and name the claim that shows them in date_note)

The history:

    {cmd} submit_history <<'JSON'
    {{"status_on_1970_01_01": {{"status": "restricted", "claim_ids": ["C001"], "explanation": "..."}},
     "changes": [{{"in_force_date": "1983-06-15", "passage_date": "1983-06-01", "to_status": "not_restricted",
                  "law": "...", "claim_ids": ["C004", "C005"], "explanation": "...", "confidence": "high"}}],
     "status_on_2024_12_31": "not_restricted", "notes": "...", "open_questions": []}}
    JSON

Statuses: restricted, not_restricted, unknown, disputed. If a command prints an error, fix what it says and try again. When submit_history is accepted, reply with a short summary: the history, the main sources, and anything doubtful.

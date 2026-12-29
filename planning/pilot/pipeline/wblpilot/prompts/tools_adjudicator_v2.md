# Your tools

You work through one command, run with Bash. Substitute nothing in it except the arguments:

    {cmd} <command> [arguments]

| Command | What it does |
|---|---|
| `fetch_document URL` | fetch and archive a page or PDF; prints its doc_id and the start of the text |
| `read_document DOC_ID OFFSET LENGTH` | read part of a fetched document (up to 12000 characters) |
| `find_in_document DOC_ID TERM [TERM ...]` | find words or phrases in a fetched document |
| `record_claim` | record one claim; JSON on stdin (below) |
| `record_verdict` | record your verdict on the case; JSON on stdin (below) |
| `log_search QUERY` | record each web search you run, with its exact query |
| `correct_claim` | correct a recorded claim; JSON on stdin with `claim_id` and the fields to change |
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
- dates: "YYYY", "YYYY-MM" or "YYYY-MM-DD", or null. Record only dates the quote shows. A date shown by another claim's quote may be recorded if date_note names that claim, for example "in force date: see C005". A date whose year appears in neither is refused. You may name a claim you haven't recorded yet; the dates are then checked again when you record the verdict.
- effect and rule_clause must agree: "restricts" and "creates_restriction" need one of the four restricting clauses (husband_veto, condition_on_wife_only, disobedience_consequence, general_bar); "does_not_restrict" can't use one of them.

To correct a claim, send only what changes; the claim is checked again as a whole:

    {cmd} correct_claim <<'JSON'
    {{"claim_id": "C003", "in_force_date": null, "date_note": "in force date: see C007"}}
    JSON

The verdict covers every report year of the case, in order, in one or more spans:

    {cmd} record_verdict <<'JSON'
    {{"spans": [{{"from_report_year": 1980, "to_report_year": 1984, "status": "restricted",
                "claim_ids": ["C001", "C003"], "reason_type": "missing_text",
                "reason": "Two or three sentences: what the texts show for these years, and why the other status is wrong for these years."}}],
     "notes": "Anything doubtful, and anything a reader should check."}}
    JSON

- status: restricted, not_restricted, no_written_law (only after the three questions in the rule: referral, received law, then no written law), or disputed (the evidence doesn't settle it).
- claim_ids: the claims the span rests on (may be empty only if the status is disputed).
- reason_type: what the disagreement comes down to, as far as you can tell: date (which date counts), reading (the same text read differently), missing_text (a text that decides it was left out by some), unsupported (a cited text doesn't say what it would need to), or unsettled.

If a command prints an error, fix what it says and try again. When record_verdict is accepted, reply with a short summary: the verdict, the main sources, and anything doubtful.

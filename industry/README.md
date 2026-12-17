# Industry and education tracker

[Source records](tracker.json) pair each observation with a primary link,
verification date and curriculum levels. The 16 December 2026 seed covers
eight selected openings across Singapore, other APAC (Tokyo only) and the US,
plus four educational offerings. This small purposive sample cannot establish
market growth, relative regional demand, typical compensation or hiring odds.
All eight original posting dates were unknown. First discovery was on the same
day for every role. None can be confirmed as newly posted that week.

## Read the evidence

From the repository root, run the offline report and its checks.

```bash
python3 industry/tracker.py
python3 -m pytest -q industry
```

For each date and market, divide each skill count by the number of open
listings. Skills overlap. Compare only complete samples with the same market,
panel, query and protocol. Global counts deduplicate requisitions across
markets sampled that day. Check coverage before comparing dates. A role
can close without the underlying competency disappearing.

- **Jobs.** Open means a matching role page offered an application at the
  check. High confidence describes the source and role match. It does not
  establish permanence or continued availability. Treat null employment type,
  pay and dates as unknown. Keep contract status distinct from role category.
- **Education.** Prices describe a dated offer. Free access to a syllabus
  says nothing about tuition. Audience, skills and level mappings are editorial
  judgments. A provider's enrollment claim has no bearing on learning outcomes.
  Assessment and dependency fields are null where unclear.

## Add a weekly UTC snapshot

1. Save the previous file outside the checkout. Revisit each sample's exact
   panel IDs using the source URLs. Check title, location, eligibility and the
   application link. Search snippets alone are insufficient. For hiring boards
   prefer the employer's canonical requisition and remove tracking parameters.
2. Append a job row per ID and eligible market. Use the existing employer and
   requisition key or a stable fallback matched manually on employer, title,
   location and URL. Use the same key for one multi-market requisition. Keep
   first_seen stable per market. Only fill posted from an explicit original
   date. Preserve compensation currency, period and regional qualifications.
3. For an explicit closure record closed. For an error, redirect or ambiguous
   removal record unknown and add its URL and reason to sample failures. Keep
   closed rows in the panel. Append a dated sample for every checked market,
   preserving panel, IDs and query. Start a new protocol when expanding the
   panel or changing the query. Review newly discovered roles separately.
4. Revisit provider pages before relying on education records. Append updates
   by offering ID and verification date. Use a new ID for a distinct edition.
   Preserve the published assessment format and distinguish self-reported
   outcomes. Never silently replace earlier data.
5. Run `python3 industry/tracker.py --previous /tmp/previous-tracker.json`
   against the saved copy. Review the report and source changes before
   publishing. This checker enforces structure and history, not source validity.

For example, compare the benchmark design skills on the HP listing with the
[L2 paired study](../levels/02-evaluate/labs/lab-06-paired-process-evaluation.md).
Identify practical evidence the lab provides and one missing qualification,
such as experience interpreting device telemetry.

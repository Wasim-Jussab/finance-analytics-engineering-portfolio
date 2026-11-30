# From the weekly delivery report to shipments to investigate

**Business question:** How many deliveries missed their promise last week,
and which are still open? This walkthrough uses made-up shipments for
21–27 September 2026, across all regions.

1. In the local [API explorer](http://127.0.0.1:8000/docs), try POST
   `/api/questions` with the first request below. Of 218 non-cancelled
   shipments due, 153 were on time, 44 arrived late and 21 were still
   open past their promise. Six cancellations were excluded. The on-time
   rate is 153 ÷ 218, or 70.18%.
2. Run the second request to see five of those 21 overdue shipments.
   Five is a page size, not the size of the problem. The other 16 are
   outside this page; there is no claim about why they were late.

```json
{"question":"Give me delivery totals for this period","start":"2026-09-21","end":"2026-09-28"}
```

```json
{"question":"List the five worst delivery exceptions","start":"2026-09-21","end":"2026-09-28","outcome":"overdue_open","limit":5}
```

Start the server using [the project setup](../README.md#run-locally).
The end date is exclusive, so 28 September is not part of the week.
The local classifier picks the report; fixed rules calculate the numbers.
Each answer carries an evidence ID for its specific report, not a claim
that the two reports are identical. The requests do not change the data.

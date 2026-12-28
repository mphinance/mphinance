# Round 4 brief: closing (400-550 words plus the JSON block)

Read rules.md, data-pack.md, every rounds/r3-*.md, rounds/moderator-rulings-r2.md and moderator-rulings-r3.md, plus your own r1 and r2. Rulings are binding. One narrow new lookup is fine if you must close a gap, but this round is for judgment.

Required sections:

1. **Verdict.** One sentence: which ticker you would rather own for the next 12 months at Friday's close, or neither, and how much conviction. Your desk's side does not bind you: if the evidence moved you off your side, say so.
2. **The one argument that moved you most** from the other desk.
3. **The category calls.** Stock/tape, Product, Future, Valuation. HOOD or BULL wins each, one sentence each with a number.
4. **What decides this.** The next two observable facts and dates, and what each result would mean.
5. **Unknowns.** What nobody in this debate knows. No more than three.

End the file, before `## Sources`, with this exact JSON block in a ```json fence. Scores are 1-10 for the company in that category, where 5 is a coin flip against a typical listed broker. Prices are your final 12-month scenario values, probabilities sum to 100 per ticker.

{"seat":"<slug>","pick":"HOOD|BULL|NEITHER","conviction":1-10,
 "scores":{"HOOD":{"stock":0,"product":0,"future":0,"valuation":0},"BULL":{"stock":0,"product":0,"future":0,"valuation":0}},
 "scenarios":{"HOOD":{"bear":[price,prob],"base":[price,prob],"bull":[price,prob]},"BULL":{"bear":[price,prob],"base":[price,prob],"bull":[price,prob]}},
 "print_call_bull_q3_revenue_musd":0}

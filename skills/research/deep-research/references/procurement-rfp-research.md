# Government procurement / RFP research

For "who will win this RFP / what's the scoring / who's the incumbent" questions on
government solicitations. Procedure and pitfalls distilled from live RFP digs —
read the rubric and the paper trail, never predict from headlines.

## Procedure

1. **Identify the solicitation exactly**: RFP number, issuing agency, due date,
   coordinator. Extract the full RFP PDF with `web_extract` (it saves a cache file);
   for a 100+ page document, `search_files` the cache for the predictive sections
   rather than paging: `scoring weights`, `contract term`, `eligibility`,
   `liquidated damages`, `evaluation`.
2. **Read the scoring table first (usually Part V).** The point weights are the
   best predictor available: note the split (e.g. Proposed Services 550 / Cost 250 /
   Qualifications 200 of 1000), whether scoring is consensus or individual, whether
   live demos can adjust scores, and whether there's a BAFO (best-and-final) round.
   A services-heavy, no-BAFO rubric structurally favors the incumbent whose system
   already runs; a cost-heavy rubric is the challenger's opening. Read the rubric
   before forming any prediction.
3. **Find the incumbent and any bridge paperwork.** Agencies file procurement-
   justification / notice-of-intent forms (e.g. Maine `.../noi-docs/`) for contract
   amendments and extensions. A bridge extension (single-source amendment keeping the
   incumbent running until the new contract's go-live) is strong incumbent evidence —
   but it is NOT an award. Read the whole form (type checkboxes, dates, amount,
   justification) before characterizing it; snippets mislead.
4. **Track amendments via aggregators** (sledatlas, govtribe, publicgaming) for
   amendment numbers and dates when the source documents sit behind a vendor portal.
   If you cannot read the amendment text, say so plainly and report the dates —
   never invent what an unread amendment changed.
5. **Name the eligibility gates.** Hard gates (e.g. "must have a current client with a
   complete central + terminal + instant-and-draw system") shrink the realistic bidder
   field to the majors. State the gate and who it lets through.
6. **Deliver**: scoring table replica, contract term/scale (term years, renewals,
   unit counts), incumbent + bridge evidence, amendment status, then the prediction
   grounded in the rubric — labeled as a read from the public record, not insider
   knowledge — plus what would change the call and any documents you could not read.

## Pitfalls

- Never present a prediction as fact or as leaked knowledge; ground it in the rubric,
  incumbency, and term, and say what evidence would flip it.
- A bridge/extension filing is continuity paperwork, not a competition result —
  don't report it as "X won."
- Long terms (10 years + renewals) make agencies conservative; weigh switching cost
  (terminals, retailer retraining, supply chain) in the prediction.
- Portal-gated amendment/Q&A documents: report existence and dates from trackers,
  flag the unread text as a blocker, and move on — do not reconstruct contents.
- Vendor press releases ("X wins contract in state Y") are context for momentum,
  not evidence about *this* RFP unless they name it.

# Golden-set label review

Proposals only; `golden/golden.jsonl` is unchanged. The proposed rows are in `golden/golden.proposed.jsonl`.

**Scope:** 25 answerable questions. 24 had no gold thread in the hybrid top 5 (profile `bge_small_comment_notitle`, rerun against the current golden set, hash `b51808288d`), plus q006, the only judge disagreement in the last generation eval (`logs/eval/20261123-000017.jsonl`, which judged 5 questions only).

**Method:** each candidate was judged on thread text only, not on model answers or judge scores. Quotes below were checked word-for-word against `data/threads.jsonl` by script (whitespace and curly quotes normalised), and the comment id was looked up from the quote's position.

## Summary

| Change | Count |
|---|---|
| add thread id | 33 |
| widen reference answer | 16 |
| needs human review (possible add) | 6 |
| question is ambiguous (flag) | 6 |
| keep as is | 5 |
| candidate rejected | 4 |
| needs human review (possible remove) | 3 |
| remove thread id | 1 |

## Review table

| Question | Change | Thread | Quote | Comment | Confidence | Note |
|---|---|---|---|---|---|---|
| q006 | widen reference answer | 1onzzos | "Day of Coordinator: $600" | post | high | Already gold. Post is a Melbourne cost list; the reference only gives the $350 Vic example. |
| q006 | candidate rejected | 1v1gbt3 | "I've been quoted 2.5k - hoping to find someone a bit cheaper" | post | high | A quote, not what someone paid. |
| q010 | add thread id | 1vpsy0y | "check out Ben Ean in the hunter valley and Riverwood downs monkerai all offer budget friendly packages" | p4004c1 | high | Explicitly budget-friendly venues in the Hunter Valley. |
| q010 | needs human review (possible add) | 1cva4c3 | "Checkout surf clubs! Beautiful location and they are affordable" | l4pe2i4 | low | Affordable, and the poster was open to the Central Coast/Hunter, but the suggestion is not tied to a region. |
| q010 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q012 | add thread id | 1qy8xd9 | "Some ways to save money would be: - renting your outfits or buying secondhand - Skipping bridal parties - make your own cake." | o425lq8 | high | Direct list of savings. |
| q012 | add thread id | 8440bc | "What we did to save money includes having the ceremony in a park (free, most councils have lists of parks" | dvnz3gy | high | Direct savings advice. |
| q012 | add thread id | 1dnjy1y | "look at off peak times (like winter) and days (like mid week) where vendors might offer discount packages" | la3qhqk | high | Direct savings advice. |
| q012 | question is ambiguous (flag) | - | - | - | medium | Very broad question: many threads answer it, so recall on it mostly measures labelling coverage. |
| q012 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q013 | add thread id | 1qy8xd9 | "It cost us 15k in Perth for 50 people 2 years ago and honestly, that was a pretty DIY wedding" | o424y0x | high | A $15k wedding and how it was done. |
| q013 | add thread id | 1qo9d15 | "have a registry ceremony or a small religious ceremony and have an after party at a non traditional venue" | o1ztq5g | medium | Advice given to a couple with a $15k budget. (The thread's 100-guest budget breakdown adds up to $18.5k, so it was not used.) |
| q013 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q015 | add thread id | 1f4l65v | "Food/drinks and photography were the biggest spends." | lkmkr3v | high | Thread asks what was worth spending on; same comment says total decor spend was about $200. |
| q015 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q016 | add thread id | 1wplxw2 | "Reception 60pax $130pp base drinks/cocktail/dessert" | pbwpfw1 | high | Same comment: wedding in Adelaide's northern suburbs. |
| q016 | add thread id | 1nqvibw | "Wedding I'm involved with this year is $250pp for the reception which is a somewhat standard rate" | ng9s9pv | medium | Same comment says 'I'm in Adelaide'; commenter may be a vendor. |
| q016 | candidate rejected | 1wiobwd | "In Adelaide I've been quoted $120pp for 5 tapas, shared main and sides" | paqy7g7 | high | A catering quote, not a venue cost paid. |
| q016 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q017 | add thread id | 1wqn650 | "Looked at a few wedding venues, Greystone Estate was a pretty close runner up as was Circa." | pc5vsd4 | high | Same comment: wedding is at Enzo Weddings in Hunter Valley. |
| q017 | add thread id | 1vpsy0y | "check out Ben Ean in the hunter valley" | p4004c1 | high | Hunter Valley venue. |
| q017 | candidate rejected | 1qigusq | "GETTING MARRIED IN THE HUNTER VALLEY" | post | high | Celebrant advertisement; names no venues. |
| q017 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q019 | add thread id | 1s22xyi | "What you're looking for is probably a "dry hire" venue." | oc5a26e | high | Directly answers how to find one. |
| q019 | add thread id | 1qzyz3p | "Reverse it - choose the caterer and ask which venues they've worked at." | o4jikmu | high | Directly answers how to find one; also names Chapel 1885. |
| q019 | add thread id | 1qkehno | "You do need to get your own catering in" | o204gza | high | Said of Lauriston Hills Estate. |
| q019 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q023 | question is ambiguous (flag) | - | - | - | medium | 'Four services' is undefined without the source thread (2 people x hair+makeup?). Retrieved threads quote different service mixes (e.g. 1i86akr: hair only, 5 people, $1280), so none were added. |
| q023 | keep as is | 1pb98ga | "that seems pretty standard/comparable to quotes I received" | nroxdei | high | Gold is correct. |
| q025 | add thread id | 1pn42ae | "A lot of people are fine with a day-of coordinator and handling the rest themselves." | nu75bv6 | high | Direct alternative. |
| q025 | add thread id | 1lw6kwx | "Lots of reception venues come with a wedding/reception planner as part of the engagement - you often don't pay anything extra" | n2orxey | high | Direct alternative. |
| q025 | keep as is | 1netfs4 | "We can look at doing partial planning" | o0rjtpv | low | Weak support: a vendor's self-promotion. Kept, but worth a look. |
| q026 | add thread id | bks4ap | "in Australia you are looking at $750-2500" | emjghnp | high | Price range. |
| q026 | add thread id | 1nsiv6i | "Some will do it for as low as $600 a day but I would say go for around $1000 or more" | ngm98l7 | high | Price range. |
| q026 | add thread id | 1lw6kwx | "I had a day of coordinator for my 2022 wedding that cost about $1600" | n2gbczf | high | Price paid. |
| q026 | add thread id | 1onzzos | "Day of Coordinator: $600" | post | high | Price paid. |
| q026 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q027 | question is ambiguous (flag) | - | - | - | high | The question says 'affordable' but the gold thread never discusses price. Suggest a human decide whether to drop 'affordable' from the question (not changed here). |
| q027 | widen reference answer | x1f12g | "I had mine at Mountain Goat Brewery" | imdk7fx | high | Same gold thread also suggests Panama Dining Room and Melbourne Museum. |
| q027 | needs human review (possible add) | 1rs7muk | "Look at bowling clubs, RSLs etc. You'll probably be able to get some better prices there" | oacuokv | low | Affordable Melbourne options, but for receptions rather than ceremonies. |
| q028 | add thread id | 1qguudn | "surprisingly actually doesn't save as much as you'd think and is more expensive if you include labour/time" | o0xziai | high | Directly answers how much DIY saves. |
| q028 | needs human review (possible remove) | 1netfs4 | "You can get estimate quotes from TagVenue" | ndtbpr6 | medium | Gold comment ndtbpr6 is a venue-search tip; the thread has no DIY cost figures. |
| q028 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q029 | add thread id | 1tbzamd | "Look into la petite tart I got my wedding cake from there and their prices are super affordable" | oln42f3 | high | Same thread: Cheesecake Shop mudcakes; Chaos & Couture two-tier for $600. |
| q029 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q032 | add thread id | 1s3tbrs | "I spent so much time looking at photographers I liked on instagram, going through their pricing to see what was standard" | ocjxb6l | high | The existing reference (Facebook groups, too-good-to-be-true warning) already comes from this thread. |
| q032 | add thread id | 1l2zfzk | "find someone who is looking to build their portfolio and would do it for cheaper" | mwivqk5 | high | Direct advice. |
| q032 | needs human review (possible remove) | 1netfs4 | "You can get estimate quotes from TagVenue" | ndtbpr6 | medium | Gold comment ndtbpr6 is about venue quotes, not photographers. |
| q033 | add thread id | 1rs7muk | "Look at bowling clubs, RSLs etc. You'll probably be able to get some better prices there" | oacuokv | high | Direct alternatives. |
| q033 | add thread id | 1qo9d15 | "Think restaurants, pubs, clubs, community halls etc." | o1ztq5g | high | Direct alternatives. |
| q033 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q035 | add thread id | 1t9qqq2 | "first think through what specifically you would want a planner to do for you" | olhwe8h | high | Direct criterion. |
| q035 | add thread id | 1pn42ae | "Full planners are great if the wedding is complex or you want zero stress" | nu75bv6 | high | Direct criterion. |
| q035 | keep as is | 1netfs4 | "We can look at doing partial planning" | o0rjtpv | low | Weak support: a vendor's self-promotion. Kept, but worth a look. |
| q039 | add thread id | 1s1vvn4 | "I'd happily take a Monday off to attend a Sunday wedding" | oc3ubwn | high | Gold comments oc3u9h8 and oc3ubwn are in this thread, not in 1qoa94p. Ranked 1st by retrieval. |
| q039 | needs human review (possible remove) | 1qoa94p | "Give me a Friday wedding over a Sunday one every time!" | o2220x3 | medium | Thread is about Friday weddings; Sunday appears only in passing. Gold comments are not in it. |
| q040 | add thread id | 1s1vvn4 | "definitely expect some people to leave around 10:00-10:30 (more than a Friday or Saturday)" | oc40rev | high | The reference's 10:00-10:30 figure comes from this thread; gold comment oc3u9h8 is here. |
| q040 | remove thread id | 1qoa94p | "Give me a Friday wedding over a Sunday one every time!" | o2220x3 | high | Friday-wedding thread with no leaving times; gold comment oc3u9h8 is not in it. |
| q040 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q043 | question is ambiguous (flag) | - | - | - | medium | 'One Australian bride' admits several valid answers; retrieved threads contain other brides' near-identical splits. Gold kept; a human should decide whether to make the question specific or accept these. |
| q043 | needs human review (possible add) | 1qlf0tw | "I paid for my bridesmaids dress, hair, makeup and anything else they needed besides shoes." | o1rztdj | medium | Another bride, near-identical answer. |
| q043 | needs human review (possible add) | 1omjdsv | "I paid for their dress, jewellery , hair and make up." | nmtsiuu | medium | Another bride's answer. |
| q050 | keep as is | 1s6p9de | "It was a hotel and I wanted to use them for both the ceremony and accommodation for guests" | orrc9pu | high | Specific question; no other thread matches. |
| q052 | keep as is | 1s6p9de | "Some florist not wanting to engage unless your budget is above 5k" | od3mptb | high | Specific question; 1ujdxrk (florists ghosting) covers florists only. |
| q056 | add thread id | 1dnjy1y | "Some vendors like photographers do offer reduced packages for reduced coverage too- like three hours etc." | la3qhqk | high | Direct cost-reduction advice. |
| q056 | add thread id | 1l2zfzk | "find someone who is looking to build their portfolio and would do it for cheaper" | mwivqk5 | high | Direct cost-reduction advice. |
| q056 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q057 | add thread id | 1sxtpfc | "Meet photographers in person - they'll be with you more than anyone else on the day" | oipfkyw | high | Same comment: ask to see at least 3 full galleries; see print samples. |
| q057 | needs human review (possible add) | 1pg9thx | "If you're not sure about the worth of videography you're better off spending that money elsewhere." | nspu3j4 | low | Relevant to the videographer half of the question. |
| q057 | question is ambiguous (flag) | - | - | - | medium | Gold thread 1k9u7m7 is mostly vendor self-promotion and recommendations; it supports little 'what to consider' guidance. |
| q057 | candidate rejected | 1dlmn87 | "what is your process in picking a wedding photographer?" | post | high | Question only; the thread has no replies. |
| q057 | widen reference answer | - | - | - | high | Reference updated to cover the added threads. |
| q064 | question is ambiguous (flag) | - | - | - | high | The gold comment only asks for clarification ('Can you explain bad?'); the gold thread contains no fix. Consider relabelling as unanswerable, or accepting 1rbcjds. |
| q064 | needs human review (possible add) | 1rbcjds | "if there's no dry patches the tan wont attach more to those bits and go extra dark" | o6rg6ms | medium | Advice on getting an even result (exfoliate and moisturise beforehand); prevention rather than a fix. |

## Notes outside the requested scope

- **q007 and q008 list a thread id twice** (`1s4niyd`, `1s3tbrs`). Not in scope, so not proposed; worth de-duplicating.
- **The last generation eval used an older golden file** (hash `441cb2d566`). Its `retrieved=false` for q006 is stale: `1onzzos` is a gold id now.
- **Retrieval recall** rerun per question is 0.600 (36/60) against the logged 0.617 for the same golden hash. One question differs; likely a difference in how hits are counted, not investigated.
- **The q039/q040 thread mismatch** was found by checking that every gold comment id sits inside a gold thread. Running that check over the whole golden set found no other mismatches.
- **Retrieval recall will rise when these are applied** for reasons that are not retrieval improvements (for example q039/q040: `1s1vvn4` was already ranked 1st). Compare runs before and after under the new golden hash only.

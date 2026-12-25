---
topic: newsletter-craft
type: guide
status: draft
last-validated: 2026-12-24
tier: DEEP
related-docs:
  - docs/craft-research.md
  - docs/voice-guide.md
original-query: "so lets deep research how to make our writing better"
trigger: "Day 358 honoree feedback, Dec 24 2026: the facts were fine, but the writing style was hard to follow; read it out loud before sending."
---

# Making the newsletter easier to follow

Research for zaoonparagraph, Dec 24, 2026. DEEP tier: our own five recent editions measured, plus 43 outside sources (38 read in full).

The ZAOOS research library lives on the Mac, which was offline. This doc sits next to `docs/craft-research.md`, the newsletter's existing craft research, and can be filed into ZAOOS later.

## Key decisions

| # | Decision | Why |
|---|---|---|
| 1 | **USE a hard limit: no sentence over 25 words.** Aim for an edition average of 15 words or fewer. | GOV.UK uses 25 as its limit [1, 3]. Our two hardest-to-follow editions had 7 and 8 sentences over 25 words, and our two easiest had 3 and 1 (table below). |
| 2 | **USE a density limit: one new name per sentence, and never stack a credit, a quote and a link in one sentence.** | The old Day 358 averaged 2.4 names of people, projects or products per sentence, with 6 quotes. That is the clearest difference from the editions that read well. No outside source tests this, so it is a house rule [30, 39]. |
| 3 | **USE one idea per sentence.** An "and", "which" or "so" that starts a second idea becomes a new sentence. | Three plain-language guides agree [5, 30, 31]. The processing cost of nested clauses has experimental support [33]. |
| 4 | **USE 1 to 3 details per person, never the credit list.** Extra credits go to the long version or the research file. | Profile craft [34, 36, 39]. The award template already caps links at about eight. Nothing caps credits. |
| 5 | **USE a read-aloud gate before any preview link goes out:** Zaal reads it aloud, then a text-to-speech pass. | The research supports reading aloud [13, 17, 26]. A reader's own voice can still smooth over errors, and text-to-speech does not [15, 16]. |
| 6 | **SKIP chopping everything short.** Vary the length and keep "because", "so" and "but". | Strings of clipped sentences read as a machine gun and lose the links between ideas [34, 41, 43]. The new Day 358 sits at an 11.2 average, close to this floor. |
| 7 | **USE readability scores only as a warning,** never as the target. | The Flesch formula counts only sentence length and syllables [10]. The Hemingway app marked down Hemingway himself [12]. |
| 8 | **USE a mechanical warning in `automation/check-voice.sh`** for sentences over 25 words and averages over 17. | Nothing checks sentence length today. The 25-word rule in `docs/craft-research.md` (rule 10) has existed since August with no enforcement. |

## What we measured in our own editions

Body text only: from after "New here?" through the closing thanks. Sentences were split on end punctuation. "Names" counts capitalized words that do not start a sentence: people, projects, products and places.

| Edition | Words | Avg words per sentence | Longest | Over 25 words | Names per sentence | Quotes | Flesch-Kincaid grade |
|---|---|---|---|---|---|---|---|
| Day 353, Ohnahji (131 views) | 476 | 13.6 | 28 | 3 | 1.2 | 0 | 5.7 |
| Day 355, IMan (99 views) | 405 | 19.3 | 39 | 8 | 1.9 | 0 | 7.8 |
| Day 356, EAT (103 views) | 411 | 13.3 | 34 | 1 | 1.1 | 2 | 5.6 |
| Day 358, Candy, old text (the text she read) | 471 | 16.2 | 40 | 7 | 2.4 | 6 | 7.5 |
| Day 358, Candy, new text (draft) | 270 | 11.2 | 20 | 0 | 1.1 | 1 | 4.9 |

View counts were read from Paragraph on Dec 24. Three editions are too few to link views to readability, so they are shown only as context.

What the numbers say:

- **The hard edition loads every sentence.** The old Day 358's average (16.2) is not extreme. What sets it apart is 2.4 names per sentence and 6 quotes, so a reader meets a new thing every few words.
- **Day 355 is the same problem, written longer.** It averages 19.3 words a sentence and has 8 sentences over 25 words. Its longest (39 words) explains what SONGCHAINN is and where IMan said it, all in one sentence.
- **The editions that read easily come from Zaal talking.** Day 353 opens with "Our story goes back to 2023." It averages 13.6 words a sentence, with about one name per sentence.
- **The worst sentences are credit sentences.** For example: "In 2024 she made the backdrop, merch, signs and flyers for ZAO-PALOOZA in New York, then all the branding for ZAO-CHELLA at Art Basel in Miami, where the first live WaveWarZ battle happened." That is 34 words, with five names and two events.

Measurement script and inputs are kept outside the repo for this pass. The method above is enough to redo it.

## Findings from outside sources

| # | Finding | Number | Src |
|---|---|---|---|
| 1 | GOV.UK splits sentences over 25 words. | 25 | 1, 3 |
| 2 | Bands GOV.UK cites from readability studies. | 11 words easy, 21 fairly difficult, 25 difficult, 29+ very difficult | 1 |
| 3 | Practitioner averages collected by Wylie Communications. | about 15 (NYT), 16 (AP), rarely over 17 | 2 |
| 4 | Comprehension falls as sentences get longer. The figures are secondhand: they are attributed to the American Press Institute, but no original study was found. GOV.UK corrected its own post, because 90% is the share of information taken in, not the share of readers. | 100% at 8 words, about 90% at 14, under 10% at 43 | 1, 2 |
| 5 | Processing cost rises with the distance between dependent words, and nested clauses quickly become unreadable. This is psycholinguistic theory, not a newsletter study. | none | 33 |
| 6 | Lead with subject and verb, and let extra material trail to the right. | none | 30, 34 |
| 7 | Readers scan. In a 1997 web study, 79% scanned and 16% read word by word, and concise copy tested 58% more usable. That was web pages, not email. | 79 / 16 / 58 | 8 |
| 8 | On unformatted text, eyes follow an F pattern, so the point belongs in the first two paragraphs. | 2 paragraphs | 9 |
| 9 | Reading aloud caught more wrong-word errors than silent proofreading (Cushing and Bodner, 2022). This is known only through two secondary write-ups, with no sample size. | 2 experiments | 13, 14 |
| 10 | Your own voice fills in missing words, and text-to-speech does not. | none | 15, 16 |
| 11 | Graham's test: would you say this sentence to a friend? Read it aloud before publishing. | none | 17, 18 |
| 12 | Zinsser: strip each sentence down to the parts that do work. Most first drafts can lose half. | up to 50% | 26 |
| 13 | A profile hangs on one idea of who the person is and why they matter now: the nut graf, usually paragraphs 3 to 5. | 1 paragraph | 19, 20, 21 |
| 14 | An anecdotal opening must lead into that idea, and the person in it must come back. | 3 tests | 22 |
| 15 | Tie accomplishments to one central idea. Go deeper than the resume, and do not survey the whole career. | none | 36, 37, 38 |
| 16 | Use lists of three; four is too many. Keep the strongest quotes and cut the rest. | 3 | 34, 39 |
| 17 | Flesch-Kincaid uses only words per sentence and syllables per word. It was built for school texts. | formula only | 10 |
| 18 | The Hemingway app scored Hemingway and Woolf poorly, and its adverb detection misfired on 49 of 61 words. | 49 of 61 | 12 |
| 19 | Community: Hacker News writers read drafts aloud or run text-to-speech to catch halting passages. | none | 40, 42 |
| 20 | Community pushback: strings of short sentences read as disconnected and lose nuance. | none | 41, 43 |
| 21 | Sivers drafts one sentence per line to judge each sentence alone, then publishes normal paragraphs. | none | 32 |

## Where sources disagree

- **Sentence caps:** 25 words (GOV.UK) [1, 3], against an average of 15 to 17 [2]. We use both: 25 as the ceiling, about 15 as the average.
- **Short against flowing:** the plain-language guides push splitting [5, 31], while Clark and the HN critics warn against clipped prose [34, 41, 43]. Decision 6 settles this: vary the length.
- **Reading aloud:** the study and practitioners favour it [13, 17, 26], but UNC warns that your own voice hides errors [15]. Use both voice and text-to-speech.
- **Lists:** Google and NN/g recommend bullets [9, 31]. The house rule is prose. Settle it by naming fewer things, not by listing them.
- **Contractions:** GOV.UK avoids negative ones [3]. Keep them here, because a first-person newsletter should sound like Zaal talking [17].
- **The nut graf:** Scanlan treats it as needed [21], while other editors find it formulaic when the story carries the point [19, 20]. For award pieces, keep it: it is the "why today" line the template already asks for.

## The checklist (every edition, before the preview link goes out)

1. **One sentence first.** Before drafting, write who or what this is and why it matters today. It goes in the first three paragraphs.
2. **Open with Zaal's own line,** not a tour of things. "Our story goes back to 2023" beats "Open the design kit and look at the signs."
3. **Pick 1 to 3 details.** Choose the ones that prove the one sentence. Everything else goes to the long version.
4. **One idea per sentence.** Split at any "and", "which" or "so" that starts a new idea.
5. **One new name per sentence.** Introduce a project, place or person in a sentence of its own before you say what they did there.
6. **No stacking.** A sentence carries a credit, a quote or a link, never all three.
7. **One quote per section,** and only the strongest.
8. **No sentence over 25 words.** Aim for an average around 15, and vary the length.
9. **Explain each concept once,** in its own short sentence (for example DAO, Respect or WaveWarZ), the first time it appears.
10. **Read it aloud.** Every stumble, or breath lost in the middle of a sentence, means a rewrite.
11. **Text-to-speech pass** for dropped and doubled words.
12. **Check approved text is in before sharing.** A preview link shows whatever is in the draft at that moment.

## Next actions

| # | Action | Owner | Where |
|---|---|---|---|
| 1 | Add a warning to `automation/check-voice.sh` for any sentence over 25 words or an average over 17, with tests in `automation/test-check-voice.sh`. Warn only, never fail. | a lane, on Zaal's yes | PR on zaoonparagraph |
| 2 | Add checklist items 3, 5 and 6 to the creator-award template's rules block. That template is on branch desktop/paragraph-1104, not yet on main. | lane | same branch as the template |
| 3 | Rework Day 355's longest sentences as a practice set, and log the before and after in `docs/voice-guide.md` corrections. | lane | voice-guide |
| 4 | Zaal reads the Day 358 draft aloud, as he told Candy he would. | Zaal | Paragraph editor |
| 5 | Re-measure the next three editions with the same method, and add them to the table. | lane | this doc |

## Sources

Marks: [FULL] means the page was read through WebFetch, which returns a condensed extraction. Check any quote against the live page. [PARTIAL] and [FAILED] say what is missing. Liveness was spot-checked with curl on Dec 24: sources 1, 15, 18, 19, 30, 31 and 41 returned 200, and source 2 returned 403 to curl but loaded for the fetch tool.

1. [FULL] https://insidegovuk.blog.gov.uk/2014/08/04/sentence-length-why-25-words-is-our-limit/ - GDS, Sara Vincent, 2014-08-04
2. [FULL] https://www.wyliecomm.com/how-long-should-a-sentence-be/ - Wylie Communications, no date
3. [FULL] https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-language/ - GOV.UK
4. [FULL] https://guidance.publishing.service.gov.uk/writing-to-gov-uk-standards/writing-guidelines/clear-structure/ - GOV.UK
5. [FULL] https://digital.gov/guides/plain-language/writing/clear-short - digital.gov
6. [PARTIAL - redirects to the guide home; only checklist wording seen] https://www.plainlanguage.gov/guidelines/concise/keep-the-subject-verb-and-object-close-together/
7. [FULL] https://digital.gov/guides/plain-language/writing - digital.gov
8. [FULL] https://www.nngroup.com/articles/how-users-read-on-the-web/ - Jakob Nielsen, 1997
9. [FULL] https://www.nngroup.com/articles/f-shaped-pattern-reading-web-content/ - Kara Pernice, 2017
10. [FULL] https://en.wikipedia.org/wiki/Flesch%E2%80%93Kincaid_readability_tests
11. [FULL] https://hemingwayapp.com/help/docs/readability - Hemingway Editor help
12. [FULL] https://languagelog.ldc.upenn.edu/nll/?p=10416 - Mark Liberman, 2014, with comments
13. [FULL, secondary; paper doi 10.1037/mac0000011 not read] https://www.psychologytoday.com/us/blog/your-future-self/202204/a-simple-and-effective-cognitive-method-to-catch-typos-and-other
14. [FULL, secondary; Experiment 2 only] https://learningscientists.org/blog/2022/10/20-1
15. [FULL] https://writingcenter.unc.edu/tips-and-tools/reading-aloud - UNC Writing Center
16. [FULL] https://zapier.com/blog/proofread-text-to-speech/ - Justin Pot, 2020
17. [FULL] https://www.paulgraham.com/talk.html - Paul Graham, 2015
18. [FULL] https://www.paulgraham.com/simply.html - Paul Graham, 2021
19. [FULL] https://www.theopennotebook.com/2014/04/29/nailing-the-nut-graf/ - Tina Casagrand, 2014
20. [FULL] https://niemanstoryboard.org/2019/02/01/a-nutcracker-suite/ - Jacqui Banaszynski, 2019
21. [FULL] https://www.poynter.org/archive/2003/the-nut-graf-part-i/ - Chip Scanlan, 2003
22. [FULL] https://www.poynter.org/reporting-editing/2003/talking-points-and-assignment-desk-3/ - Chip Scanlan, 2003
23. [FULL, little bearing] https://www.paulgraham.com/speak.html - Paul Graham, 2012
24. [FAILED - empty body; not used] https://www.ahrq.gov/talkingquality/resources/writing/tip6.html
25. [FULL] https://www.orwellfoundation.com/the-orwell-foundation/orwell/essays-and-other-works/politics-and-the-english-language/ - Orwell, 1946
26. [FULL, course excerpt] https://bpb-us-e1.wpmucdn.com/sites.gatech.edu/dist/c/359/files/2014/08/Zinsser.pdf?bid=359 - Zinsser, On Writing Well, ch. 2 to 4
27. [FULL] https://www.publicationcoach.com/?p=5874 - on Zinsser, 2013
28. [FULL, secondary; book not read] https://businessesgrow.com/2022/11/07/everybody-writes/ - on Ann Handley
29. [FULL] http://www.grammarly.com/blog/user-stories/ann-handley-interview/ - Ann Handley interview, 2019
30. [FULL] https://www.vanderbilt.edu/writing/resources/handouts/clarifying-long-sentences/ - Vanderbilt Writing Studio
31. [FULL] https://developers.google.com/tech-writing/one/short-sentences - Google Technical Writing One
32. [FULL] https://sive.rs/1s - Derek Sivers, 2022
33. [PARTIAL - introduction and examples only] https://tedlab.mit.edu/tedlab_website/researchpapers/Gibson_2000_DLT.pdf - Edward Gibson, 2000
34. [FULL] https://poynter.org/?p=1812 - Roy Peter Clark, 2002
35. [FULL] http://poynter.org/reporting-editing/2008/branching-out-can-leave-verbs-out-on-a-limb-2/ - Roy Peter Clark, 2008
36. [FULL] https://www.theopennotebook.com/2015/12/15/the-human-element-bringing-science-to-life-with-profiles/ - Esther Landhuis, 2015
37. [FULL] https://niemanstoryboard.org/2005/06/01/14-tips-for-building-character/ - Rick Meyer, 2005
38. [FULL] https://www.nasw.org/article/make-your-characters-memorable - Hannah Hoag
39. [FULL] https://poynter.org/?p=27919 - Roy Peter Clark, 2004

Community:

40. [PARTIAL - first 100,000 of 181,079 characters] https://news.ycombinator.com/item?id=10448445 - HN on "Write Like You Talk", 2015
41. [FULL] https://news.ycombinator.com/item?id=30441773 - HN "What makes writing more readable?", 2022
42. [FULL] https://news.ycombinator.com/item?id=42485647 - Ask HN "How do you improve your writing?", 2024
43. [PARTIAL - first 100,000 of 202,516 characters] https://news.ycombinator.com/item?id=44081586 - HN on Graham's plain style, 2025

Not obtained:

- **Reddit** (r/writing, r/copywriting, r/Newsletters): [FAILED] the fetch tool refuses reddit.com, and no workaround was tried. Community evidence is HN only, and none of it comes from newsletter writers.
- **American Press Institute original study:** not found.
- **Other dead ends:** lobste.rs (bot check), writing.codidact.com (403), an archive.org Zinsser PDF (404) and a Salesforce Handley post (404).

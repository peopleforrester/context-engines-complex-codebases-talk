---
created: 2026-12-19
topic: talks
status: fresh
---

<!-- ABOUTME: Industry evidence for the context engine talk opening: search and retrieval failures people know, agents failing at retrieval, and modernization. -->
<!-- ABOUTME: Research for `design-outline.md`; every source read 2026-12-19 and labeled. -->

# Zeitgeist check: "context engines for AI agents" opening

Read date for every source below: 2026-12-19, unless a line says otherwise.
Labels: peer-reviewed, preprint, survey (sponsor named), vendor claim, official
docs, press, community report, reasoning.

## Verdict

The opening holds. The shared experience of search failing is well documented,
and the step from human search pain to agent failure has good 2025 and 2026
evidence. Three changes make it safer in front of a technical room:

1. Drop "9.3 hours a week" and "2.5 hours a day" if they are in any draft. The
   McKinsey figure is "nearly 20 percent" of the workweek (2012, built on IDC
   estimates). Vendor surveys from 2022 to 2025 give larger numbers and must
   be labeled as vendor surveys.
2. Do not say Atlassian admits Confluence search is bad. Atlassian's own line
   is that workplace search "felt like a scavenger hunt" a year before Rovo.
   The complaints about Confluence specifically come from its community forum.
3. The most useful line for the talk is Microsoft's own COBOL migration
   write-up: on call chains, "We managed to reach level 3, but not beyond."
   It matches the "three levels of linkage" framing almost exactly, and it
   comes from a vendor describing its own agents.


## Claim by claim

### 1. Enterprise wiki search, Confluence in particular, fails to find things

**Holds with a caveat.** There is no Atlassian admission aimed at Confluence
search, and no analyst figure specific to Confluence was found.

- Best line to use: Atlassian's product manager for Rovo Search wrote that a
  year earlier "workplace search still felt like a scavenger hunt", naming
  Slack, Confluence and email as places users dug through. Vendor claim,
  Atlassian blog, Alok Jain, 2026-08-04.
  https://www.atlassian.com/blog/rovo/rovo-search-improvements
  Same post: Rovo Search "approximately 60% faster than six months ago" and
  users "74% more successful at finding the Jira work items they need". Those
  improvements imply the earlier baseline was weaker; say "implies", not
  "admits".
- Atlassian's engineering post on Rovo search (2025-08-12) describes the
  ranking metrics (Query Success Rate as north-star, Recall@k, NDCG, MRR) but
  makes no admission about the old search. Vendor claim.
  https://www.atlassian.com/blog/atlassian-engineering/unraveling-rovo-search
- Community reports, Atlassian Community forum. Only the thread titles could
  be read (the pages render client-side; WebFetch returned titles only and the
  Chrome broker timed out twice). Titles: "Search bar doesn't show the result
  that exists" (thread 2892554), "Search doesn't find pages unless recently
  edited" (2504305), "Content indexing and search issues are affecting users
  but not administrators" (3058333), "Unable to find a page within Confluence
  that I know exists" (734074). Use as "the forum is full of threads titled",
  not for any detail inside them.
  https://community.atlassian.com/forums/Confluence-questions/Search-bar-doesn-t-show-the-result-that-exists/qaq-p/2892554
  https://community.atlassian.com/forums/Confluence-questions/Search-doesn-t-find-pages-unless-recently-edited/qaq-p/2504305
  https://community.atlassian.com/forums/Confluence-questions/Content-indexing-and-search-issues-are-affecting-users-but-not/qaa-p/3058333
- Searched without a hit: Atlassian statements admitting Confluence search
  quality problems; Gartner or Forrester data on Confluence search.

### 2. Knowledge workers lose large amounts of time searching

**Holds, but most of the famous figures are old or vendor-sponsored.**

| Figure | Original source and year | Label | Status |
|---|---|---|---|
| "nearly 20 percent" of the workweek looking for internal information or tracking down colleagues; 28 percent on email | McKinsey Global Institute, *The social economy*, Chui, Manyika et al., July 2012 | analyst report (built on IDC estimates and MGI analysis) | Verified on McKinsey's page. 14 years old. |
| "9.3 hours a week" / "1.8 hours a day" attributed to McKinsey | Not in the McKinsey page read. An enterprise-search vendor's blog (AInora, 2026-09-06) traces it to an uncited 2013 guest post and says the report's appendix Exhibit A7 gives 8.8 hours, an IDC figure | vendor blog | Do not use. The appendix claim was not checked against the PDF (McKinsey's PDF would not download). |
| "15% to 35% of their time searching for information" | Susan Feldman, KMWorld, 2004-03-01, attributing it to studies by IDC, the Working Council of CIOs, AIIM, Ford and Reuters | press, older classic | Verified. Label as 2004. |
| "2.5 hours per day" (IDC) | IDC white paper, 2001, which AInora says was "Sponsored by Inktomi", a search vendor | vendor-sponsored analyst paper | Not opened directly. Avoid. |
| 47% of digital workers "struggle to find information or data needed to effectively perform their jobs" | Gartner Digital Worker Experience survey, 4,861 employees, Sept to Nov 2022, released May 2023 | survey (Gartner, independent analyst) | Verified in press coverage (CFOtech, 2023-05-11). Gartner's own release for this figure was not located. |
| 3.6 hours a day searching for information | Coveo Workplace Relevance Report, 4,000 adults UK and US, Arlington Research, 2022-03-29 | survey (sponsor: Coveo, a search vendor) | Verified on Coveo's release. |
| Teams "waste 25% of their time just searching for answers"; 2.4 billion hours a year in the Fortune 500 | Atlassian State of Teams 2025, 12,000 knowledge workers and 200 executives | survey (sponsor: Atlassian) | 25% verified on Atlassian's page; the 2.4 billion hours is an Atlassian extrapolation, verified in UNLEASH coverage (2025-04-28). |

Best line to use: "Gartner surveyed nearly 5,000 digital workers in late 2022:
47% said they struggle to find the information they need to do their jobs."
It is the only recent figure not sponsored by a search or collaboration vendor.

### 3. Search before Google was poor at relevance; Google improved it, and now gets things wrong itself

**Holds.**

- Pre-Google: Brin and Page, *Computer Networks* 30 (1998): "'Junk results'
  often wash out any results that a user is interested in. In fact, as of
  November 1997, only one of the top four commercial search engines finds
  itself (returns its own search page in response to its name in the top ten
  results)." Peer-reviewed, 1998, older classic. Read from the PDF copy.
  https://www.iasi.cnr.it/~vbonifaci/semcn/Brin1998.pdf
  https://research.google/pubs/the-anatomy-of-a-large-scale-hypertextual-web-search-engine/
- Google admitting AI Overviews errors: Liz Reid, VP Search, 2024-05-30:
  "some odd, inaccurate or unhelpful AI Overviews certainly did show up", and
  blamed a "data void" where "there's a limited amount of high quality content
  about a topic." Official (vendor) statement.
  https://blog.google/products/search/ai-overviews-update-may-2024/
- 2026 measurement: an analysis by Oumi for The New York Times ran 4,326
  searches on the SimpleQA benchmark: about 85% accurate with Gemini 2
  (October) and 91% with Gemini 3 (February); correct answers whose links did
  not fully support them rose from 37% to 56%. Google called it a study with
  "serious holes". Press (NYT, republished by The Star, 2026-04-08).
  https://www.thestar.com.my/tech/tech-news/2026/04/08/how-accurate-are-googles-ai-overviews
- Academic audit: Washington University in St. Louis, 98,020 verifiable claims
  from overviews collected March to April 2026: about 89% supported, 7%
  unsupported by the cited text, 4% contradicting it; only 41.9% of overviews
  fully grounded. To be presented at ACM IMC, October 2026. Preprint plus
  university press release (2026-09-29).
  https://source.washu.edu/2026/09/washu-research-finds-gaps-in-google-ai-overview-citations-claims/

Best line to use: the 1997 "only one of the top four engines finds itself"
line, then the 2026 grounding figure (56% of correct answers not fully backed
by their own links). It makes the point that retrieval and citation, not only
the answer, are where things break.

### 4. Google Drive and Microsoft SharePoint/OneDrive search failures

**Holds with a caveat.** The fuzzy-matching limits are documented. A documented
indexing delay was found for SharePoint's crawl model but not as a stated time;
none was found for Google Drive.

- SharePoint: "content is automatically crawled based on a defined crawl
  schedule. The crawler picks up content that has changed since the last crawl
  and updates the index." Official docs, Microsoft Learn, updated 2026-07-01.
  No latency figure is given.
  https://learn.microsoft.com/en-us/sharepoint/make-sure-content-can-be-found
- SharePoint query language: free-text matches are "exact matches of your
  words with the terms stored in the full-text index"; the wildcard works only
  as a suffix, and "KeyQL queries don't support prefix matching with the
  wildcard * as prefix." No fuzzy operator is listed. Official docs, updated
  2025-10-01.
  https://learn.microsoft.com/en-us/sharepoint/dev/general-development/keyword-query-language-kql-syntax-reference
- Microsoft Graph search does offer spelling correction, but only as an option
  the caller enables, and "Spelling correction is only supported for" a listed
  set of resources. Official docs, updated 2025-08-06. Caveat for the talk:
  Microsoft does correct some typos, so say "only on request", not "never".
  https://learn.microsoft.com/en-us/graph/search-concept-speller
- Google Drive API: `contains` "only performs prefix matching for a name
  term" (a file named HelloWorld matches 'Hello' but not 'World') and "only
  performs matching on entire string tokens for the fullText term." Official
  docs.
  https://developers.google.com/workspace/drive/api/guides/ref-search-terms
- Counter-evidence: the Drive web app has offered "a new autocorrect feature
  that suggests corrections to misspelled search terms" since 2016-09-20.
  Vendor blog. So the misspelling claim holds for the API and for exact
  matching, not for the Drive search box as a blanket statement.
  https://blog.google/products/drive/what-you-love-about-google-search-now/
- Indexing delay: an MVP on Microsoft Tech Community gave 15 minutes to an
  hour for SharePoint Online, explicitly "not official" (seen in search results
  only, not opened). Not cited.
- Searched without a hit: Google documentation stating how long new Drive files
  take to become searchable; official documentation that "Untitled document"
  files are hard to find (that point is reasoning from the default file name,
  label it so).

### 5. AI agents failing at retrieval

**Holds.** The evidence is recent and measured.

- Web browsing: OpenAI's BrowseComp (1,266 hard-to-find questions,
  2025-04-10): GPT-4o 0.6%, GPT-4o with browsing 1.9%, o1 9.9%, Deep Research
  51.5%. Vendor benchmark.
  https://openai.com/index/browsecomp/
- Pages agents cannot read: Cloudflare changed its default "to block AI
  crawlers unless they pay creators for their content" on 2025-07-01. Vendor
  announcement. Useful for "the fetch returns a block page, not the page".
  https://blog.cloudflare.com/content-independence-day-no-ai-crawl-without-compensation/
- More context does not fix it: Chroma tested 18 LLMs and found "model
  performance consistently degrades with increasing input length"
  (2025-07-14). Vendor research (Chroma sells retrieval).
  https://www.trychroma.com/research/context-rot
  Older classic: Liu et al., "Lost in the Middle", TACL, arXiv 2023: accuracy
  drops when the relevant information sits in the middle of a long input.
  Peer-reviewed. https://arxiv.org/abs/2307.03172
- Inventing what does not exist: Spracklen et al., USENIX Security 2025: at
  least 5.2% of packages suggested by commercial models and 21.7% by open
  models were hallucinated; 205,474 unique fake package names. Peer-reviewed
  (arXiv 2406.10279).
  https://arxiv.org/abs/2406.10279
- Cross-file code: CrossCodeEval (NeurIPS 2023 Datasets and Benchmarks,
  Amazon): the benchmark is "extremely challenging when the relevant cross-file
  context is absent", and adding that context improves results.
  https://arxiv.org/abs/2310.11248
  RepoBench (Liu, Xu, McAuley, 2023) scores retrieval of cross-file snippets
  separately from completion. Preprint (later ICLR 2024; venue not re-checked).
  https://arxiv.org/abs/2306.03091
- Multi-file agent tasks: SWE-Bench Pro (Scale AI, arXiv 2509.16941, v2
  2025-11-14): 1,865 problems, reference fixes average 107.4 lines across 4.1
  files. "Models maintain relatively stable performance for single-file
  problems but exhibit sharp declines as file count increases." Best resolve
  rate in v2 was 43.6% (Claude Sonnet 4.5); v1 reported at most 23.3%. Preprint
  from a benchmark vendor. Scores move fast; check the leaderboard before
  quoting a number on stage.
  https://arxiv.org/abs/2509.16941
- Graph navigation: CodeCompass (Paipuru, arXiv 2602.20048, 2026-02-23): an
  MCP server exposing a Neo4j dependency graph to Claude Code reached 99.4% on
  hidden-dependency tasks against 76.2% for the plain agent and 78.2% for BM25,
  across 258 trials on 30 tasks; but 58% of trials with graph access made zero
  tool calls. Preprint, single independent author, one FastAPI repo. The
  58% finding cuts both ways: the agent did not reach for the graph unprompted.
  https://arxiv.org/abs/2602.20048
- "Agents conclude something does not exist": no benchmark measuring that
  exact failure was opened. Agent failure taxonomies name "premature
  termination" (Cemri et al. 2025, WebArena-Pro arXiv 2611.17955; seen in
  search results, not opened). Treat the absence claim as reasoning plus the
  BrowseComp numbers, or open those papers first.

Best line to use: SWE-Bench Pro's single-file versus multi-file decline, with
CodeCompass as the graph result and its 58% zero-call caveat stated.

### 6. Legacy modernization failing, and dependency discovery as a main reason

**Holds with a caveat.** That modernization is hard and dependency mapping is
the first step is well sourced from every major vendor. A clean failure-rate
statistic is not: the common "70% fail" line has no primary source found.

- Microsoft, on its own COBOL agents for Bankdata (over 70 million lines on the
  mainframe): "One of the hardest challenges was managing the call-chain
  structure ... We managed to reach level 3, but not beyond." Early attempts
  gave "a good mix of educated guesses (from us and the model) and
  hallucinational gibberish." A DependencyMapperAgent builds "a map of
  dependencies and reverse dependencies." Vendor engineering blog, Kordick and
  Kaleta, 2025-07-09. "Level" is not defined in the post; the context reads as
  call-chain depth.
  https://devblogs.microsoft.com/all-things-azure/how-we-use-ai-agents-for-cobol-migration-and-mainframe-modernization/
- AWS Transform for mainframe: "Mainframe modernization journeys typically
  start with evaluating the codebase to identify contents and understand
  relationships and dependencies"; decomposition, documentation and business
  logic extraction each require "code dependency analysis"; missing files
  should be added and analysis re-run, and resolving duplicates helps "Enhance
  the accuracy of dependency mapping." Official docs.
  https://docs.aws.amazon.com/transform/latest/userguide/transform-app-mainframe-workflow.html
  Marketing claim on the product page: "compressing multi-year modernization
  timelines into months". Vendor claim.
  https://aws.amazon.com/transform/mainframe/
- Google Mainframe Assessment Tool: "automatically groups mainframe assets
  into sequenced migratable units based on call and data dependencies," with
  Gemini generating summaries and specifications. Official docs.
  https://docs.cloud.google.com/mainframe-assessment-tool/docs/overview
- IBM: ADDI "scans application source code to discover and understand
  relationships between programs" and can "visualize and report on these
  dependencies"; watsonx Code Assistant for Z builds on it. Vendor
  architecture page.
  https://www.ibm.com/think/architectures/patterns/genai-code-generation-z
- Morgan Stanley DevGen.AI: nine million lines processed in five months,
  roughly 280,000 developer hours saved; it turns old code into plain-English
  specifications that developers rewrite, because it does not write the new
  code as well as a human. Press (Entrepreneur, 2025-06-03, from WSJ).
  https://www.entrepreneur.com/business-news/morgan-stanley-builds-ai-tool-that-fixes-major-coding-issue/492697
- Failure rate: Advanced (a modernization vendor) found 74% of organizations
  had started a legacy modernization project and failed to complete it. Survey
  (sponsor: Advanced), BetaNews, 2020-05-28.
  https://betanews.com/article/legacy-system-modernization-failures/
- Counter-evidence: Kyndryl's 2025 survey of 500 leaders reports 288% to 362%
  ROI on mainframe modernization, with 70% struggling to find skilled people.
  Survey (sponsor: Kyndryl, a modernization vendor), 2025-09-09.
  https://www.kyndryl.com/ie/en/about-us/news/2025/09/mainframe-modernization-delivers-big-roi
- Searched without a hit: a Standish, Gartner or McKinsey study giving a
  modernization failure rate, or ranking dependency discovery as the main cause.
  A Gartner Peer Community poll on modernization failure rates exists but
  returned 403 and was not read.

Best line to use: Microsoft's "level 3, but not beyond", followed by the fact
that AWS, Google and IBM all put dependency analysis first in their own
modernization tools.

## What he is missing

1. **"Context engineering" became a named discipline in mid-2025.** Tobi
   Lütke: "the art of providing all the context for the task to be plausibly
   solvable by the LLM"; Karpathy: "+1 for 'context engineering' over 'prompt
   engineering'" (Simon Willison, 2025-06-27, community report quoting both).
   Anthropic then published "Effective context engineering for AI agents"
   (2025-09-29), defining it as "the set of strategies for curating and
   maintaining the optimal set of tokens (information) during LLM inference"
   and describing an "attention budget". Vendor docs. The "delicate art and
   science of filling the context window" line is widely attributed to
   Karpathy but its source tweet was not opened; do not quote it.
   https://simonwillison.net/2025/Jun/27/context-engineering/
   https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
2. **Enterprise AI fails on data and context, per analysts.** Gartner predicts
   "through 2026, organizations will abandon 60% of AI projects unsupported by
   AI-ready data"; 63% of 1,203 data management leaders (July 2024) lack or are
   unsure of the right data practices. Gartner press release, 2025-02-26.
   https://www.gartner.com/en/newsroom/press-releases/2025-02-26-lack-of-ai-ready-data-puts-ai-projects-at-risk
3. **Developers distrust AI accuracy.** Stack Overflow 2025: 46% do not trust
   the accuracy of AI output, up from 31%; over 49,000 responses (official
   press release, 2025-07-29). 66% name "AI solutions that are almost right,
   but not quite" as a top frustration (press, InfoWorld). Stack Overflow 2026:
   48% trust AI when they can easily validate its answers (official survey
   site); 6.6% would trust it for important decisions (press, IT Brief,
   2026-10-07). Survey (Stack Overflow).
   https://stackoverflow.co/company/press/archive/stack-overflow-2025-developer-survey/
   https://www.infoworld.com/article/4031673/
   https://survey.stackoverflow.co/2026/ai
4. **AI helps least on complex work in existing codebases, which is his demo.**
   Stanford's Yegor Denisov-Blanch, data from 100,000+ engineers at 600+
   companies: indicative gains of 30 to 40% on low-complexity greenfield work
   and 0 to 10% on high-complexity brownfield work, with some complex work
   slowed down; COBOL named among languages where complex tasks could lose.
   Conference talk, AI Engineer World's Fair, page dated 2025-07-23; figures are
   from 136 teams at 27 companies and called approximate. Not peer-reviewed.
   https://ai.engineer/talks/ai-developer-productivity
5. **Bigger context windows are not the answer.** Chroma's context rot (18
   models) and Lost in the Middle, both cited under claim 5. This pre-empts the
   audience question "why not paste the whole codebase in?", and CodeCompass
   argues the same thing for code.
6. **Practitioners name hallucination as the main agent failure.** Amplify
   Partners' 2026 AI Engineering Report (more than 1,000 engineers, with Notion
   and Vercel): 61% say hallucinations are where agents fail or frustrate them
   most. Survey (sponsors: Amplify, Notion, Vercel), dated 2026-07-02.
   https://www.amplifypartners.com/blog-posts/the-2026-ai-engineering-report


## Sources

All read 2026-12-19.

- Atlassian, Rovo Search improvements (2026-08-04): https://www.atlassian.com/blog/rovo/rovo-search-improvements
- Atlassian Engineering, Unraveling Rovo search (2025-08-12): https://www.atlassian.com/blog/atlassian-engineering/unraveling-rovo-search
- Atlassian Community threads (titles only): https://community.atlassian.com/forums/Confluence-questions/Search-bar-doesn-t-show-the-result-that-exists/qaq-p/2892554 ; https://community.atlassian.com/forums/Confluence-questions/Search-doesn-t-find-pages-unless-recently-edited/qaq-p/2504305 ; https://community.atlassian.com/forums/Confluence-questions/Content-indexing-and-search-issues-are-affecting-users-but-not/qaa-p/3058333
- McKinsey Global Institute, The social economy (2012-07-01), read in Chrome: https://www.mckinsey.com/industries/technology-media-and-telecommunications/our-insights/the-social-economy
- AInora, hours wasted searching studies (vendor blog, 2026-09-06): https://ainora.lt/blog/hours-wasted-searching-for-information-studies
- KMWorld, Feldman, The high cost of not finding information (2004-03-01): https://www.kmworld.com/articles/editorial/features/the-high-cost-of-not-findinginformation-9534.aspx
- CFOtech on Gartner digital worker survey (2023-05-11): https://cfotech.com.au/story/47-digital-workers-struggle-for-information-to-be-effective-gartner
- CIO Dive on the same survey (2023-05-10): https://www.ciodive.com/news/gartner-digital-worker-tools-IT/649844/
- Coveo 2022 release: https://ir.coveo.com/en/news-events/press-releases/detail/236/fruitless-searching-irrelevant-information-inefficient
- Atlassian State of Teams 2025: https://www.atlassian.com/blog/state-of-teams-2025
- UNLEASH on State of Teams (2025-04-28): https://www.unleash.ai/artificial-intelligence/atlassian-ai-could-help-workers-stop-wasting-2-4-billion-hours-searching-for-information-every-year/
- Brin and Page 1998 (PDF copy): https://www.iasi.cnr.it/~vbonifaci/semcn/Brin1998.pdf ; record: https://research.google/pubs/the-anatomy-of-a-large-scale-hypertextual-web-search-engine/
- Google, AI Overviews: About last week (2024-05-30): https://blog.google/products/search/ai-overviews-update-may-2024/
- NYT via The Star, Oumi analysis (2026-04-08): https://www.thestar.com.my/tech/tech-news/2026/04/08/how-accurate-are-googles-ai-overviews
- WashU AI Overviews audit (2026-09-29): https://source.washu.edu/2026/09/washu-research-finds-gaps-in-google-ai-overview-citations-claims/
- Microsoft Learn, Make sure content can be found: https://learn.microsoft.com/en-us/sharepoint/make-sure-content-can-be-found
- Microsoft Learn, KeyQL syntax reference: https://learn.microsoft.com/en-us/sharepoint/dev/general-development/keyword-query-language-kql-syntax-reference
- Microsoft Graph speller: https://learn.microsoft.com/en-us/graph/search-concept-speller
- Google Drive API search terms: https://developers.google.com/workspace/drive/api/guides/ref-search-terms
- Google, Drive search autocorrect (2016-09-20): https://blog.google/products/drive/what-you-love-about-google-search-now/
- OpenAI BrowseComp (2025-04-10): https://openai.com/index/browsecomp/
- Cloudflare (2025-07-01): https://blog.cloudflare.com/content-independence-day-no-ai-crawl-without-compensation/
- Chroma, Context Rot (2025-07-14): https://www.trychroma.com/research/context-rot
- Liu et al., Lost in the Middle: https://arxiv.org/abs/2307.03172
- Spracklen et al., package hallucinations: https://arxiv.org/abs/2406.10279
- CrossCodeEval: https://arxiv.org/abs/2310.11248
- RepoBench: https://arxiv.org/abs/2306.03091
- SWE-Bench Pro (PDF v2 read): https://arxiv.org/abs/2509.16941
- CodeCompass: https://arxiv.org/abs/2602.20048
- Microsoft COBOL agents (2025-07-09): https://devblogs.microsoft.com/all-things-azure/how-we-use-ai-agents-for-cobol-migration-and-mainframe-modernization/
- AWS Transform mainframe workflow docs: https://docs.aws.amazon.com/transform/latest/userguide/transform-app-mainframe-workflow.html
- AWS Transform for mainframe product page: https://aws.amazon.com/transform/mainframe/
- Google Mainframe Assessment Tool: https://docs.cloud.google.com/mainframe-assessment-tool/docs/overview
- IBM GenAI code generation for Z: https://www.ibm.com/think/architectures/patterns/genai-code-generation-z
- Entrepreneur on Morgan Stanley DevGen.AI (2025-06-03): https://www.entrepreneur.com/business-news/morgan-stanley-builds-ai-tool-that-fixes-major-coding-issue/492697
- BetaNews on Advanced survey (2020-05-28), read in Chrome: https://betanews.com/article/legacy-system-modernization-failures/
- Kyndryl 2025 survey: https://www.kyndryl.com/ie/en/about-us/news/2025/09/mainframe-modernization-delivers-big-roi
- Simon Willison, context engineering (2025-06-27): https://simonwillison.net/2025/Jun/27/context-engineering/
- Anthropic, Effective context engineering (2025-09-29): https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents
- Gartner, AI-ready data (2025-02-26), read in Chrome: https://www.gartner.com/en/newsroom/press-releases/2025-02-26-lack-of-ai-ready-data-puts-ai-projects-at-risk
- Stack Overflow 2025 press release: https://stackoverflow.co/company/press/archive/stack-overflow-2025-developer-survey/
- InfoWorld on Stack Overflow 2025: https://www.infoworld.com/article/4031673/
- Stack Overflow 2026 AI results: https://survey.stackoverflow.co/2026/ai
- IT Brief on Stack Overflow 2026 (2026-10-07): https://itbrief.com.au/story/stack-overflow-survey-shows-developers-trust-ai-with-caveats
- Stanford talk page: https://ai.engineer/talks/ai-developer-productivity
- Amplify 2026 AI Engineering Report: https://www.amplifypartners.com/blog-posts/the-2026-ai-engineering-report

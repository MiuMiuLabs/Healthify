# Round 2 discussion notes: mobile, on-device AI backend, and extended MVP vision

Status: **notes, mostly decided since** · Date: 2026-12-09 · Updated: 2026-12-17

> **Note 2026-12-17:** most items here have since been decided in the decision log: Flutter mobile app over WireGuard (D12), Google Places for venues (D10), the founders' own Claude Code sign-in for local use only (D11), the full product vision as scope (D13), microservices (D15, superseding P6) and the build order (D19). The text below is kept as the record of the session, with corrections marked inline.

Builds on [`mvp-candidates.md`](mvp-candidates.md) and its [Round 2 questions](mvp-candidates.md#8-decisions-requested-round-2). This document is a record of a same-day conversation between one founder and Claude Code, not a decision. Items here need the second founder's review, then move to the decision log only once both founders agree.

## 1. Context

One founder worked through Round 2 questions 3 and 4 (mobile platform, stack) plus follow-up questions about how the AI backend would run, and then described an extended product vision beyond the four MVP candidates in `mvp-candidates.md`. This document captures the ideas, findings and open questions from that session, labelled per the project's convention (Idea / Hypothesis / Finding / Recommendation / Proposed).

## 2. Mobile platform direction (extends Round 2 Q3–Q4)

- **Idea:** build a cross-platform mobile app (iOS and Android) with Flutter/Dart, instead of or in addition to the web/PWA recommendation in `mvp-candidates.md` §6.
- **Finding:** `mvp-candidates.md` recommends web/PWA specifically because neither founder's machine runs macOS, and because a step counter with real accuracy needs native device sensor access (accelerometer/GPS), which a browser cannot provide reliably. A mobile app is only strictly required once step counting is in scope. *Correction 2026-12-12: the founders do have a Mac for iOS builds (D12).*
- **Recommendation (if mobile is chosen):** Flutter/Dart for a single codebase across iOS and Android; `geolocator` package for location permission handling; `flutter_client_sse` or equivalent for streaming AI responses; budget time for Apple's Beta App Review (first external TestFlight build) and Google Play's mandatory closed test (12 opted-in testers, 14 consecutive days, for accounts created after 2023-11-13) into any timeline that targets app store distribution.
- **Open question:** does the MVP need app-store distribution at all in its first slice, or can early testing happen via TestFlight internal / Android APK sideloading between the two founders only, deferring store review timelines?

## 3. How the AI backend would run for a mobile app

- **Finding:** an MCP (Model Context Protocol) server cannot itself act as, or call, an LLM. It is a tool that an LLM session calls — never the reverse. The correct architecture is: a headless Claude Agent SDK session (the "brain") calls MCP tools, which may call a RAG retrieval step; a separate small API plus a tunnel is what actually bridges that session to a phone.
- **Idea:** power this backend's LLM calls through the founders' existing Claude subscription (Agent SDK authenticated via subscription login) rather than a metered API key, mirroring the pattern used in one founder's other project (ErgoHub).
- **Finding, risk flagged and accepted:** Anthropic's Commercial Terms of Service distinguish a personal/consumer subscription ("direct use by the subscriber") from the Developer Platform API/org billing ("applications, services, and multi-user deployments"). Using a personal subscription to power a backend that serves a mobile app — even for two founders only, with no paying users — sits in a gray zone that is not explicitly permitted nor explicitly prohibited. **The founder who raised this explicitly accepted this risk for the current local, two-person, non-production stage** (in translation: "Our subscription, as with ErgoHub; we accept the risk"), on the understanding that production/public release would require switching to metered API billing.
- **Open question (not yet researched):** can two founders each run an independent Claude Code / Agent SDK session, on two separate machines, while both are authenticated under one shared Claude account at the same time? What are the practical and ToS implications, and does this change the architecture (e.g. two unsynchronized local setups vs. one shared backend reachable by both)? **This question was raised and not yet answered in this session — flagged here so it isn't lost.** *Still open as of 2026-12-17; listed in the decision log. D11 speaks of each founder's "own" sign-in.*
- **Open question (not yet researched):** Cloudflare Tunnel vs. WireGuard for exposing a founder's machine to the internet so a phone (or the other founder) can reach it. Raised and not yet answered in this session. *Resolved by D12: WireGuard. Access from outside the local network is still an open point in [`../architecture/README.md`](../architecture/README.md).*

## 4. Nearby food / "what to eat" discovery: API research

- **Finding:** the Wolt developer API (`developer.wolt.com`) was checked directly. It offers an Order API (for merchants already live on Wolt, to sync orders into their POS) and a Venue API (status/hours for a partner's own venue), plus Wolt Drive (delivery-quote logistics for merchants). None of these let an unaffiliated third party search venues by coordinates, and all require a Wolt account-manager relationship to get credentials — there is no self-service sign-up. **Wolt's API does not fit a "find nearby restaurants" feature.**
- **Finding:** no API — Wolt, Google Places, or OpenStreetMap/Overpass — provides dish-level menus with nutrition data for ordinary (non-chain) restaurants. This matches `research.md` §3.3: official dish-level nutrition exists mainly for large US chains; the EU has no general menu-nutrition requirement.
- ~~**Finding:** Overpass API (OpenStreetMap) coverage is genuinely free with no commercial-use restriction, but data completeness varies by region — strong in Greek cities (Athens, Thessaloniki), weaker outside Europe.~~ *Correction 2026-12-17:* the main public Overpass instance is not free to use as an app backend. Its wiki entry says "Usage in commercial apps and websites is against the usage policy in pretty much all cases" and that the server "is for use by the OSM community only"; its documentation lists "setting up an app for more than just OSM mappers and relying on the public instances as backend" as problematic, with a guideline of about 10,000 requests and 1 GB per day ([OSM wiki, Overpass API](https://wiki.openstreetmap.org/wiki/Overpass_API); [Overpass API documentation, "Commons"](https://dev.overpass-api.de/overpass-doc/en/preface/commons.html); both accessed 2026-12-17). This matches [`research.md`](research.md) §3.2. OSM data itself stays usable under ODbL through a self-hosted instance or an extract. The claim about coverage in Greek cities was never checked with a source.
- **Finding:** Google Places API (New) gives a free monthly cap (5,000 Pro-tier calls) that likely covers two founders' internal testing at zero cost, but requires a Google Cloud billing account (card on file) even to use the free tier, and restaurant content cannot be stored or indexed long-term per its terms (`research.md` §3.2).
- **Idea discussed, not pursued further:** scraping restaurant/menu data from delivery platforms. Rejected outright — violates platform terms of service, is technically fragile, and would undermine the portfolio-quality goal (D1).
- **Open question:** if venue search is in scope, which of Overpass (free, Greece-focused, no card) or Google Places (free tier, needs billing setup, better global accuracy) fits better — needs a real test query against Athens/Thessaloniki data before deciding. *Resolved by D10: Google Places.*

## 5. Extended product vision beyond the four MVP candidates

One founder described a fuller product vision, reproduced here close to how it was described, labelled as **Idea** throughout — none of it is scoped or estimated yet, and it is substantially larger than any of the four candidates in `mvp-candidates.md` §2:

1. Onboarding collects height, weight, age, activity level, sex; the app computes BMI and a calorie target from a stated goal (lose weight / gain mass).
2. The app generates a full weekly meal plan, viewable by week or by the current day, and adapts it based on the user's stated food preferences.
3. If a user lacks an ingredient for a planned meal (e.g. no beef for a Tuesday recipe), they tell the AI assistant, which asks what they do have, searches a RAG-backed food database for a suitable alternative meal, and — if nothing at home fits — suggests nearby shops via a places API.
4. A step counter, with real accuracy (implying native mobile sensor access).
5. A running counter of calories consumed so far in the day, feeding back into what the assistant knows about the user's remaining budget.
6. All of the above as one integrated assistant experience, using RAG and MCP tools, reachable in a live chat.

- **Finding:** this combined vision is substantially larger than the ~90–135 committed hours of candidate C (the current recommendation) and clearly exceeds the full D2 time budget (80–180 person-hours for both founders, 4–6 weeks part-time) if attempted as a single MVP.
- **Recommendation:** treat this as the long-term product direction (would map to the brief's "Roadmap B"), and decompose it into separate features, each shipped as its own branch with its own tests, one at a time — which matches the founders' own stated working preference in this session (in translation: "we will do it in phases, piece by piece, one feature at a time... with the right tests... and QA").
- **Idea, three alternative sequencing approaches discussed, none chosen yet:**
  - **"Narrow and safe":** ship profile/BMI/target calculation, then grounded food logging (candidate A), then a static weekly plan, before attempting the ingredient-substitution dialogue, GPS/places integration, or step counting.
  - **"Chat-first":** build the conversational assistant interface first, with profile capture, logging and plan-adaptation all happening inside one chat flow from the start, accepting a higher upfront cost for stricter faithfulness-checking (verifying every number the assistant states against a computed value).
  - **"Parallel by founder":** split the first slice into two independently developed modules (e.g. profile/targets/plan vs. AI logging/RAG/substitution dialogue) worked on in parallel by the two founders, built against an interface agreed before work starts — consistent with the modular-monolith direction proposed at the time (P6, since superseded by microservices, D15).
- **Finding:** step counting with real accuracy requires native mobile sensor access and cannot be done in a plain web app or PWA — this means the step-counter feature specifically, whenever it is built, requires the mobile app track (§2 above), regardless of what platform the rest of the MVP uses.

**Update 2026-12-12 (from the pull request #5 review and founder discussion):** substitution falls back to nearby **shops and restaurants**, with restaurant picks filtered by the user's remaining calorie budget; every flow (ingredient lookup, nearby browsing) also exists as a **manual, non-chat flow**; the weekly plan states grams per meal. This scope is now Approved as D13 in the decision log, and the sequencing alternatives above are settled as "one feature at a time". The build order is D19 (2026-12-15).

## 6. Suggested next steps

*Status 2026-12-17:* Phase 2 is closed (D26), so step 1 is settled by the founders' joint decisions D21–D26; step 2 is answered by D13 and D19; in step 3 the tunnel is decided (D12) and the shared-account question is still open; step 4 is no longer needed (D10); step 5 is done for the decided items.

1. Second founder reviews this document and the existing Round 2 questions together.
2. Decide which sequencing approach (or variant) to use for the extended vision, and which slice is the actual first MVP commitment — this still needs an answer to `mvp-candidates.md` §8 Q1 and Q2.
3. Resolve the two open architecture questions in §3 (shared-account concurrent sessions; tunnel technology) before Phase 3 architecture work locks in.
4. Run a real Overpass API query against Athens/Thessaloniki data to check actual venue coverage before choosing between Overpass and Google Places (§4).
5. Once agreed, promote the relevant items from this document into `decision-log.md` as Proposed, through the normal branch and pull request process (D6).

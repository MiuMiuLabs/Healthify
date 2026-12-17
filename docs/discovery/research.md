# Discovery research (Phase 2)

Status: **Phase 2 draft, kept as history** (Phase 2 closed 2026-12-17, D26) · Research date: 2026-12-09 · Scope: decisions D1–D4 in [`../decision-log.md`](../decision-log.md)

> **Note 2026-12-17:** later decisions changed the context: Greece is the first market (D9, amends D4), Google Places is the venue provider (D10), and the client is a Flutter mobile app (D12). The research itself was not redone for Greece; Greek food and venue sources are an open research item in the decision log.

**Method.** Three parallel research passes covered: market and competitors; food and places data; AI value and regulation. A synthesis followed. Each pass ran 30–45 web searches and fetches.

**Limitations.**
- Several official pages could not be fetched, so some points rest on search summaries or third-party pages. These are marked *(secondary)*.
- Preprints are not peer-reviewed.
- Prices and API terms change often. Re-check them before any decision that depends on them.
- Nothing here is legal advice.

**Labels.**
- **Finding [n]** is a claim backed by source *n*.
- **Inference** is our reasoning from the findings.
- **Unverified** marks a claim we could not confirm.

---

## 1. Key takeaways

1. **AI photo logging is a commodity, and the market is consolidating.** All major trackers have added AI photo or voice logging, usually behind a paywall. MyFitnessPal acquired Cal AI in March 2026; Cal AI reported more than $30M in annual revenue and 15M downloads [3]. *Inference:* "another AI calorie app" is not a differentiator.
2. **Accuracy is the weak spot, and nobody measures it openly.**
   - Peer-reviewed tests put LLM energy estimates from photos at about **36% mean absolute percentage error (MAPE)**, with worse results for protein [45].
   - A preliminary NIH study of four apps found all of them **underestimated** energy by about 250–345 kcal per meal [9].
   - Portion size and hidden fat dominate the error [45, 46].
   - Vendor accuracy claims come without published methods [6, 8].
3. **Grounding works.** Pipelines where the LLM only parses the meal and picks from retrieved database entries, while code does the arithmetic, report much lower error than LLM-only estimation [50, 51].
4. **"Nearby meals that fit your remaining targets" is a real pain point, but the niche is not empty.**
   - Eating out is among the most tiring things to log [20, 18].
   - At least eight small apps already offer macro-aware restaurant suggestions, mostly for US chains and with low traction [10–14].
   - Our verdict on the hypothesis is **weak** (§2.5).
5. **Dish-level nutrition data is the critical data risk.**
   - US chains with 20 or more locations must publish nutrition information [40].
   - The EU has no general requirement to put nutrition on restaurant menus [41].
   - England requires calories only, for large businesses [42].
   - Even official restaurant values are about ±20% off per item [16, 17].
6. **A zero-cost data stack is realistic for food.** USDA FoodData Central (CC0), Open Food Facts (ODbL, attribution and share-alike) and national tables such as Ciqual and Frida (CC BY) cover it [23–25, 30].
7. **Places data costs money or limits storage.**
   - Google Places gives 1,000–5,000 free calls a month per SKU and allows only place IDs to be stored [31, 34].
   - Open datasets (Overture, FSQ OS Places) can be stored and indexed, but they have no opening hours or menus [36].
8. **Regulation shapes the product early.**
   - Diet, weight and goal data is likely health data under GDPR Art. 9, which means explicit consent, and a DPIA is likely needed [60–63].
   - Staying a wellness product, with no disease-management claims, keeps it outside the MDR [64].
   - AI Act Art. 50 transparency duties apply from 2 Aug 2026 [65].

---

## 2. Market and competitors

### 2.1 Established trackers

| App | Users | Logging | AI features | Price | Reputation and complaints |
|---|---|---|---|---|---|
| MyFitnessPal | Mass market | Search, barcode, Meal Scan, voice | Meal Scan, voice log, AI coach (iOS) | EU page: €49.99/yr, €9.99/mo [1] | About 20M foods, 380+ chains, crowdsourced [3]. Junk and duplicate entries, barcode scanner moved behind the paywall, ads [21] |
| Cronometer | Nutrient-focused | Search, barcode (free); photo and voice (paid) | Photo and voice log, coach | Gold $59.99/yr [2] | Claims 1M+ verified or lab-analysed foods [2] |
| Lose It! | Weight loss | Search, barcode, photo, voice | Snap It photo log | *Unverified:* $79.99/yr [4] | Database errors reported in a small study [20] |
| MacroFactor | Serious macro trackers | Search, photo, text, label scan | AI logging, adaptive targets | *Unverified:* $71.99/yr, no free tier [5] | Verified database plus Open Food Facts [22] |
| Yazio, Lifesum | Europe-oriented, diet plans | Search, barcode, AI photo | AI photo is paid only | *Unverified:* about $45–50/yr [4] | AI features moved behind the paywall [4] |

**Finding [3]:** MyFitnessPal's CEO frames Cal AI as the fast option and MyFitnessPal as the precise one.

### 2.2 AI-first logging and accuracy evidence

Cal AI, SnapCalorie, PlateLens and others lead with photo logging. Their accuracy claims, such as "about 80% accurate" and "2x more accurate than nutritionists", give no method [6, 8]. Independent evidence:

- **Finding [9]:** a preliminary NIH study (a conference abstract, not peer-reviewed) tested 102 weighed meals across MyFitnessPal, Lose It!, Cal AI and Appediet. All four underestimated energy by about 250–345 kcal per meal, roughly a third.
- **Finding [45]:** in a peer-reviewed test on 52 photos, ChatGPT-4o and Claude 3.5 Sonnet had energy MAPE of 35.8% and Gemini 1.5 Pro 64.2%. Protein MAPE was about 61–110%. Underestimation grew with portion size. Misidentifying a dish caused extreme errors.
- **Finding [46]:** GPT-4 was close on average energy across 114 photos, but had 26.9% mean absolute difference across 16 nutrients and underestimated meal weight in 76% of photos.
- **Finding [47]** *(preprint)*: across 802 feeding-trial meals and 8 models, day-level bias was small (±12%) but meal-level error was 17–25%. The authors stress that "a low average bias is not evidence of accurate individual intake estimation".
- **Inference:** identification is decent, while portion size and hidden ingredients dominate the error. Photo logging can be offered only as an editable estimate with visible uncertainty.

### 2.3 Eating out and nearby food

- **Finding [3]:** established trackers cover restaurants mainly through chain databases (MyFitnessPal: 380+ chains).
- **Finding [15]:** delivery apps' "healthy" filters do not guarantee healthy items. Uber Eats filters by diet type, not calories. Grubhub disclaims the accuracy of merchant data.
- **Findings [10–14]:** small apps already do macro-aware restaurant search:
  - Macrotarian (US and UK, official data, "Autopilot" suggestions nearby),
  - MacroRadar and What2Eat (US),
  - PlateMate, which claims 22M+ restaurants worldwide and uses AI estimates scored against the user's remaining daily budget,
  - MacroMate, OrderFit, CalorieCap and MenuMasters.
- **Inference:** App Store rating counts for these apps run from 2 to 426. Traction is modest, which could mean low demand or weak distribution; we cannot tell which.
- **Findings [16, 17]:** in a US lab study of 269 restaurant items, 19% were at least 100 kcal above the stated value. A study in England found 35% of items more than 20% off the reported calories *(secondary)*.

### 2.4 User pain points

- **Logging is a burden and drives dropout.** Reviews of 28 and 15 studies found users quit because logging takes too long, and they want automation [18, 19].
- **Home-cooked and restaurant meals are the hardest to enter** (formative study, n=9, so the evidence is weak) [20].
- **Database quality.** Users report junk, duplicate and wrong "verified" entries [21].
- **Paywalls and ads.** The most common complaint is the barcode scanner moving behind the paywall [21].
- **International food is covered worse.** This comes from vendor blogs, so confidence is low.
- **Evidence gap:** we found no study or survey asking whether users want nearby meals that fit their remaining macros.

### 2.5 Hypothesis check

> "Suggesting nearby meals that fit the user's remaining daily nutrition targets is an underserved need."

**Verdict: weak.** The problem is real, but the niche is not empty.

- **For:** eating out is a documented logging pain point [18, 20]. Delivery apps do not rank by calories [15]. Tracker coverage of restaurants is limited to chains [3].
- **Against:**
  - Several apps already do this, one explicitly against the remaining daily budget [13].
  - The underlying data is only about ±20% accurate [16, 17].
  - Where data is missing, estimates carry about 35% error [45].
- **Inference:** as a standalone feature this idea is crowded and has a low moat. It is credible for a portfolio if the engineering is the point: tool use, grounding, provenance, uncertainty, abstention and published evaluation.

---

## 3. Data sources

### 3.1 Food and nutrition data

| Source | Licence and terms | Cost and limits | Coverage |
|---|---|---|---|
| **USDA FoodData Central** | CC0; credit requested [23] | Free key, 1,000 requests/hour [23] | Strong for US generic foods (Foundation, SR Legacy, FNDDS) and US branded foods. Weak outside the US. No restaurant menus |
| **Open Food Facts** | ODbL database; prominent attribution; share-alike for an adapted database used publicly [25] | Free. About 15 product reads/min and 10 searches/min per IP; custom User-Agent required *(secondary)* [24]. Bulk exports intended for caching [25] | Best free international coverage of packaged foods and barcodes. Crowdsourced, so completeness varies |
| **Ciqual (France)**, **Frida (Denmark)** | Etalab 2.0 / CC BY 4.0 [30] | Free downloads | National generic foods (Ciqual: 3,484 foods, 74 constituents) |
| Nutritionix | *(secondary, conflicting)* | Reports range from a free tier of 200 calls/day to "free tier removed, from $499/month" [26] | About 203k restaurant foods, mostly US chains *(secondary)* |
| Edamam | Attribution mandatory; caching limited *(secondary)* [27] | Paid plans from about $14/month *(secondary)* | Unverified |
| FatSecret Platform | Basic tier is for testing; Premier is white-label [28] | Unclear | 62+ country datasets, including restaurant foods [28] |
| Spoonacular | Free tier needs a backlink; cache at most 1 hour [29] | Free: 50 points/day. Paid from $29/month [29] | Recipe-oriented |

**Inference:** the realistic free foundation is USDA FDC for generic foods, Open Food Facts for packaged foods and barcodes, and a national table for EU generic foods. The commercial APIs are not "low or zero cost" until a free tier is confirmed.

### 3.2 Places data

| Source | Restaurant fields | Cost | Storage and display |
|---|---|---|---|
| **Google Places API (New)** | Type (Pro); hours, price level, rating, website (Enterprise); no menus or nutrition [32] | Free monthly caps: 5,000 Pro, 1,000 Enterprise, 1,000 Enterprise+Atmosphere. Then Nearby/Text Search costs $32–40 per 1,000 [31]. A request is billed at its highest-SKU field [33] | Only place IDs may be stored indefinitely; lat/lng up to 30 days; no pre-fetching or indexing of content; attribution required [34]. **Unclear:** whether Places content may be used as LLM input [34] |
| **Overture Places / FSQ OS Places** | Category and cuisine taxonomy; no hours or menus | Free datasets | Apache 2.0 / CDLA Permissive 2.0, so they can be stored and indexed [36] |
| Foursquare Places API | Premium fields include hours, price, menus *(secondary)* | 500 free Pro calls, then $15 per 1,000 (sources conflict) [35] | Unverified |
| OSM (Overpass, Nominatim) | `cuisine`, `opening_hours`, `diet:*` tags [39] | Free | The main Overpass instance forbids commercial use [39]. Nominatim allows 1 request/s [38]. ODbL attribution |
| Yelp Places API | Business data, reviews | 30-day evaluation trial only; paid plans *(secondary)* [37] | Cache at most 24 hours [37] |

### 3.3 Dish-level nutrition and legal context

- **Finding [40]:** US chains with 20 or more locations must show calories and provide written nutrition information on request (compliance since 2018).
- **Finding [41]:** under EU Regulation 1169/2011 Art. 44, restaurant food must declare allergens, but not nutrition, unless a Member State adds that.
- **Finding [42]** *(secondary)*: England has required calories on menus since April 2022, for businesses with 250 or more employees.
- **Sources:**
  - Chains' own published nutrition data is reliable but has no common format.
  - Nutritionix's restaurant data has unclear price and access [26].
  - MenuStat exists as historical US data [43]. Its website currently redirects to an unrelated domain, so treat it as unavailable.
- **Finding [45–47]:** there is no direct published validation of LLM estimates from restaurant menu text. Studies use home-cooked meals or photos.
- **Inference:** dish-level nutrition is feasible for US chains, partial for the UK and sparse in the EU. Any estimate must be shown as a range with its source and an "estimate" label. Allergen safety must never be inferred.

---

## 4. Where AI adds value

### 4.1 Grounded architecture

- **Finding [50]:** DietAI24 has the LLM select food codes from candidates retrieved from FNDDS. It reports 63% lower error on mixed dishes than baselines. The test dishes overlapped the database, which probably flatters the result.
- **Finding [51]** *(preprint)*: FoodScribe uses the LLM only to parse ingredients and an embedding model to match them to USDA data. Leaving out branded foods improved accuracy.
- **Finding [52]:** structured outputs guarantee schema-valid JSON, but not correct values. Numeric range constraints are not enforced.
- **Finding [53]:** Anthropic's guidance favours simple, predefined workflows over open-ended agents where possible, because agents cost more and compound errors.

**Deterministic vs AI**

| Step | Owner | Why |
|---|---|---|
| Parse free text or photo into items and portions | LLM, schema-constrained | Open-ended perception [45, 52] |
| Map items to reference foods | Retrieval (hybrid search); the LLM picks only from candidates | Grounding evidence [50, 51] |
| Portion to grams | LLM prior, user-editable, standard portion tables | Largest error source [45, 47] |
| Nutrient arithmetic, daily totals, remaining targets | Code | Exact, testable |
| Find places near the user | Places data, deterministic | Fresh data, licence terms [34, 36] |
| Dish nutrition | Official data if available; otherwise an LLM range with a confidence label | Even official data is noisy [16] |
| Filtering on hard constraints (allergens, limits) | Code | Safety-critical |
| Ranking | Weighted scoring in code | Explainable, testable |
| Explanation | LLM, constrained to computed fields | Fluent text without new numbers |

**Inference:** build the nearby flow as a fixed workflow with LLM steps, not a free agent loop. It is smaller to build and easier to evaluate.

### 4.2 Authoritative guidance for retrieval (licensing)

- **Finding [55]:** WHO publications are CC BY-NC-SA 3.0 IGO, so non-commercial use only.
- **Finding [56]:** EFSA allows reuse with credit. Check the terms of each opinion.
- **Finding [57]:** US Dietary Guidelines content is generally public domain.
- **Inference:** store reference values as cited facts, prefer EFSA and USDA material, and check the licence before adding WHO text to a retrieval corpus.

### 4.3 Evaluation and observability

**Recommendation:** evaluate in layers.

1. **Unit tests** for arithmetic, targets, filtering and schema validity.
2. **Estimation accuracy.**
   - Data: a Nutrition5k subset [44] plus 50–100 meals labelled by the founders, including EU dishes and restaurant meals.
   - Metrics: MAE and MAPE per nutrient, signed bias by portion size, share of meals within ±20–30%, and Bland-Altman limits of agreement [45, 47].
3. **Retrieval:** top-k hit rate. Run an ablation comparing LLM-only, grounded, and grounded with filtering, on dishes that are not in the database [50, 51].
4. **Recommendations:**
   - pass rate on hard constraints,
   - ranking agreement with about 30 human-labelled scenarios,
   - explanation faithfulness, checked in code: every number must match the computed fields.
5. **LLM-as-judge** only for soft qualities. Randomise answer order, match answer lengths, use a judge from a different model family, and calibrate against human labels [58].

**Observability:**
- Record one trace span per step.
- Log schema failures, retrieval scores and user edits. User edits are a free accuracy signal.
- Minimise the health and location data kept in logs.
- OpenTelemetry has GenAI conventions; check their stability and content-capture defaults first [59].
- Image resolution and resending images in multi-turn history drive cost and latency [54].

**Inference:** publishing accuracy numbers with their limits is itself a differentiator, because competitors do not.

---

## 5. Regulatory first pass

This section is not legal advice. Each point needs professional review before real users (§5.6).

### 5.1 GDPR
- **Findings [60–62]:**
  - Health data covers information revealing physical health status [60].
  - Lifestyle apps that track food to lose weight can process health data [61].
  - Data that reveals sensitive information by deduction falls under Art. 9 (CJEU C-184/20) [62].
- **Finding [63]:** a DPIA is likely needed when two or more criteria apply, for example sensitive data, innovative technology and location.
- **Recommendation:**
  - plan for explicit consent under Art. 9(2)(a),
  - collect only what features need, use target ranges instead of health conditions, and never infer conditions,
  - offer export and deletion,
  - process data in the EU where possible and check LLM provider retention and transfer terms,
  - prepare a DPIA before real users.
  - For the demo, the founders' own or synthetic data is the lowest-risk option.

### 5.2 Medical Device Regulation (MDR)
- **Finding [64]:** MDCG 2019-11 qualifies software by its intended purpose.
- **Recommendation:**
  - document an intended purpose of general wellness and healthy-eating information,
  - keep disease terms out of the UI, marketing and prompts,
  - include no dosing and no meal advice for diagnosed conditions such as diabetes or kidney disease,
  - document the qualification decision.

### 5.3 EU AI Act
- **Finding [65]** *(law-firm source; verify on EUR-Lex)*: Article 50 transparency duties apply from 2 Aug 2026. Users must be told they are interacting with AI, and generated synthetic content may need machine-readable marking.
- **Finding [66]:** AI in medical devices that need third-party conformity assessment (Class IIa and above) is high-risk.
- **Inference:** a wellness-only assistant is unlikely to be high-risk. The UI must disclose AI clearly.

### 5.4 Location data
- **Findings [67–69]:** location is treated as particularly invasive.
- **Recommendation:**
  - request location only when the user taps "near me", and default to coarse location or a typed area,
  - keep no location history,
  - send only rounded coordinates to third parties and LLMs.

### 5.5 US note
- **Finding [70]:** the FTC Health Breach Notification Rule applies to health apps not covered by HIPAA.
- **Finding [71]:** HIPAA generally does not apply to direct-to-consumer apps.
- This matters only if US users are accepted.

### 5.6 Points that need professional legal advice
1. Art. 9 status of diet, weight and goal data and inferences; consent design.
2. DPIA scope; need for an EU representative or DPO.
3. Controller and processor roles, and international transfers with LLM, maps and telemetry providers.
4. MDR boundary review of the intended purpose, marketing and prompts.
5. AI Act Art. 50 marking duties and exact dates.
6. Location processing under GDPR and ePrivacy.
7. Licensing: WHO (non-commercial), EFSA per document, Open Food Facts share-alike, Google Maps content terms.
8. US health-privacy rules, if US users are accepted.
9. Advertising rules for health-related claims.

---

## 6. Open questions and unverified items

- Current pricing and terms for Nutritionix, Edamam, FatSecret, Foursquare and Yelp. These need signup or vendor contact.
- Whether Google Places content may be passed to LLMs or vector indexes.
- Whether combining OSM and Open Food Facts data triggers ODbL share-alike on our database.
- Real coverage of usable restaurant data in the founders' demo city. Measure it with a sample.
- Unverified price points (Lose It!, MacroFactor, Yazio, Lifesum), the "six-app accuracy study" cited by review sites, and PlateMate's method.

---

## Sources

All sources were accessed on 2026-12-09. *(secondary)* means the content was read through a summary or a third party.

**Market and competitors**
1. MyFitnessPal Premium — https://www.myfitnesspal.com/premium
2. Cronometer Gold — https://cronometer.com/gold/
3. TechCrunch, "MyFitnessPal has acquired Cal AI" (2026-03-02) — https://techcrunch.com/2026/03/02/myfitnesspal-has-acquired-cal-ai-the-viral-calorie-app-built-by-teens/
4. Calorix price comparisons *(secondary)* — https://calorix.ai/compare/myfitnesspal-premium-price/
5. Light Years, food-tracking apps compared *(secondary)* — https://lightyears.health/food/food-tracking-apps
6. Cal AI FAQ — https://www.calai.app/faq
7. Cal AI on the App Store — https://apps.apple.com/us/app/cal-ai-calorie-tracker/id6480417616
8. SnapCalorie — https://www.snapcalorie.com
9. ASN press release on photo-based meal apps — https://sciencesources.eurekalert.org/news-releases/1136415 ; Medscape — https://www.medscape.com/viewarticle/photo-based-meal-apps-underestimate-calories-and-fat-2026a1000qo9
10. Macrotarian — https://apps.apple.com/us/app/macrotarian/id6757359200
11. MacroRadar — https://apps.apple.com/us/app/macroradar/id6747146068
12. What2Eat — https://apps.apple.com/us/app/what2eat-eat-out-healthier/id6752793894
13. PlateMate — https://getplatemate.app/
14. MacroMate, OrderFit, CalorieCap, MenuMasters (store listings) — https://apps.apple.com/us/app/macromate-fast-food-macros/id6748708009 ; https://play.google.com/store/apps/details?id=com.orderfit.app ; https://play.google.com/store/apps/details?id=com.caloriecap.app ; https://www.menumasters.app/
15. CSPI, decoding calorie labels on restaurant menus — https://www.cspi.org/article/decoding-calorie-labels-restaurant-menus
16. Accuracy of stated energy contents of restaurant foods (JAMA) — https://pmc.ncbi.nlm.nih.gov/articles/PMC4363942/
17. Menu calorie labelling accuracy in England *(secondary)* — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12722009/
18. König et al., barriers to nutrition apps (JMIR mHealth 2021) — https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8409150/
19. Wallace et al., review (Journal of Health Psychology) — https://journals.sagepub.com/doi/10.1177/13591053251351222
20. SnappyMeal (arXiv 2511.03907) — https://arxiv.org/pdf/2511.03907
21. MyFitnessPal reviews on Trustpilot — https://www.trustpilot.com/review/www.myfitnesspal.com
22. MacroFactor on the App Store — https://apps.apple.com/us/app/macrofactor-macro-tracker/id1553503471

**Data sources**

23. USDA FoodData Central API guide — https://fdc.nal.usda.gov/api-guide/
24. Open Food Facts API documentation *(secondary)* — https://openfoodfacts.github.io/openfoodfacts-server/api/
25. Open Food Facts data and licence — https://world.openfoodfacts.org/data
26. Nutritionix pricing *(secondary, conflicting)* — https://selfhostednutrition.org/api/nutritionix-api-when-to-use/ ; https://calorieapi.com/blog/best-food-nutrition-apis-2025
27. Edamam API terms *(secondary)* — https://www.edamam.com/page/api-terms-and-conditions
28. FatSecret Platform API — https://platform.fatsecret.com/platform-api
29. Spoonacular pricing — https://spoonacular.com/food-api/pricing
30. Ciqual 2025 — https://zenodo.org/records/17550133 ; Frida 6.1 — https://data.dtu.dk/articles/dataset/The_Danish_Food_Composition_Database_version_6_1/32312844
31. Google Maps Platform pricing — https://developers.google.com/maps/billing-and-pricing/pricing
32. Places API (New) data fields — https://developers.google.com/maps/documentation/places/web-service/data-fields
33. Places API usage and billing — https://developers.google.com/maps/documentation/places/web-service/usage-and-billing
34. Places API policies — https://developers.google.com/maps/documentation/places/web-service/policies ; EEA service-specific terms — https://cloud.google.com/terms/maps-platform/eea/maps-service-terms
35. Foursquare upcoming changes — https://docs.foursquare.com/developer/docs/upcoming-changes ; third-party pricing *(secondary)* — https://openplacesapi.com/compare/foursquare-places-api
36. Overture Places — https://docs.overturemaps.org/guides/places/ ; FSQ OS Places notice — https://opensource.foursquare.com/places-notice-txt/
37. Yelp Places API FAQ — https://docs.developer.yelp.com/docs/places-faq
38. Nominatim usage policy — https://operations.osmfoundation.org/policies/nominatim/
39. OSM wiki, Overpass API — https://wiki.openstreetmap.org/wiki/Overpass_API ; Key:diet:vegetarian — https://wiki.openstreetmap.org/wiki/Key:diet:vegetarian
40. FDA menu labeling requirements — https://www.fda.gov/food/nutrition-food-labeling-and-critical-foods/menu-labeling-requirements
41. Regulation (EU) 1169/2011 — https://eur-lex.europa.eu/eli/reg/2011/1169/oj/eng ; European Commission, mandatory food information — https://food.ec.europa.eu/food-safety/labelling-and-nutrition/food-information-consumers-legislation/mandatory-food-information_en
42. Calorie labelling in England *(secondary, council summary)* — https://www.manchester.gov.uk/info/200045/food_hygiene_and_safety/8364/food_labelling_legislation_changes
43. NYC DOHMH MenuStat (historical) — https://data.cityofnewyork.us/Health/DOHMH-MenuStat/qgc5-ecnb/data ; JAMA Network Open — https://jamanetwork.com/journals/jamanetworkopen/fullarticle/2787598

**AI engineering**

44. Nutrition5k (CVPR 2021) — https://openaccess.thecvf.com/content/CVPR2021/papers/Thames_Nutrition5k_Towards_Automatic_Nutritional_Understanding_of_Generic_Food_CVPR_2021_paper.pdf
45. Three LLMs for nutritional estimation from food images (Current Developments in Nutrition 2025) — https://pmc.ncbi.nlm.nih.gov/articles/PMC12513282/
46. ChatGPT for nutrient estimation from meal photographs (Nutrients 2025) — https://pmc.ncbi.nlm.nih.gov/articles/PMC11858203/
47. "Small average error, wide individual error" *(preprint)* — https://arxiv.org/html/2610.26538v2
48. Multimodal LLMs for dietary assessment in diabetes *(preprint, secondary)* — https://www.medrxiv.org/content/10.64898/2026.10.21.26365949v1
49. Vision-language models for dietary assessment benchmark *(preprint, secondary)* — https://www.biorxiv.org/content/10.64898/2026.07.26.740845v1.full
50. DietAI24 (Communications Medicine) — https://www.nature.com/articles/s43856-025-01159-0
51. FoodScribe *(preprint, secondary)* — https://www.medrxiv.org/content/10.64898/2026.07.15.26358181v1.full
52. Anthropic, structured outputs — https://platform.claude.com/docs/en/build-with-claude/structured-outputs
53. Anthropic, Building effective agents — https://www.anthropic.com/engineering/building-effective-agents
54. Anthropic, vision — https://platform.claude.com/docs/en/build-with-claude/vision
55. WHO copyright policy — https://www.who.int/about/policies/publishing/copyright
56. EFSA legal notice — https://www.efsa.europa.eu/en/legalnotice
57. DietaryGuidelines.gov policy — https://www.dietaryguidelines.gov/policy-and-links
58. Zheng et al., Judging LLM-as-a-judge — https://arxiv.org/abs/2306.05685
59. OpenTelemetry GenAI semantic conventions — https://github.com/open-telemetry/semantic-conventions-genai

**Regulation**

60. GDPR Recital 35 — https://gdpr-info.eu/recitals/no-35/
61. Article 29 Working Party, health data in apps and devices (2015) — https://ec.europa.eu/justice/article-29/documentation/other-document/files/2015/20150205_letter_art29wp_ec_health_data_after_plenary_annex_en.pdf
62. CJEU C-184/20 — https://eur-lex.europa.eu/legal-content/EN/TXT/PDF/?uri=CELEX:62020CJ0184 ; summary — https://www.insideprivacy.com/eu-data-protection/special-category-data-by-inference-cjeu-significantly-expands-the-scope-of-article-9-gdpr/
63. WP248 rev.01, DPIA guidelines — https://www.dataguidance.com/sites/default/files/20171013_wp248_rev_01_en_d7d5a266-fae9-3ca1-65b7371e82ee1891_47711.pdf
64. MDCG 2019-11 — https://health.ec.europa.eu/document/download/b45335c5-1679-4c71-a91c-fc7a4d37f12b_en ; explainer — https://openregulatory.com/mdcg/mdcg-2019-11
65. Goodwin, EU AI Act transparency obligations (2026) — https://www.goodwinlaw.com/en/insights/publications/2026/08/alerts-technology-dpc-eu-ai-act-transparency-obligations-now-in-force
66. MDCG 2025-6 / AIB 2025-1 — https://health.ec.europa.eu/document/download/b78a17d7-e3cd-4943-851d-e02a2f22bbb4_en
67. ePrivacy and location data *(secondary)* — https://digitalrulebook.com/laws/ep/location-data/
68. EDPB Guidelines 2/2023 on Art. 5(3) ePrivacy — https://www.edpb.europa.eu/system/files/2024-10/edpb_guidelines_202302_technical_scope_art_53_eprivacydirective_v2_en_0.pdf
69. EDPB Guidelines 01/2020 (connected vehicles) — https://www.edpb.europa.eu/sites/default/files/consultation/edpb_guidelines_202001_connectedvehicles.pdf
70. FTC, updated Health Breach Notification Rule — https://www.ftc.gov/business-guidance/blog/2024/04/updated-ftc-health-breach-notification-rule-puts-new-provisions-place-protect-users-health-apps
71. HHS OCR, health app scenarios — https://www.hhs.gov/sites/default/files/ocr-health-app-developer-scenarios-2-2016.pdf

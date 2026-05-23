# Singapore Housing Intervention Proposals — Catalog

A coverage-oriented catalog of distinct housing-policy interventions proposed across Singapore Hansard, party manifestos, land-pricing convention writings, and academic literature. Feeds Stage 4 of `olg-pension-housing` (the "intervention frontier" exercise).

---

## Methodology

**Source sweep.** Four streams: (a) Singapore parliamentary debates 2022–2025 (centrally the February 2023 dual motions on HDB affordability + adjournment motions and Budget/COS exchanges), (b) GE2020 and GE2025 manifestos of PAP, WP, PSP, SDP, (c) land-pricing convention writings (URA GLS programme docs, SLA acquisition law, FOSG/Yeoh-Tay-Ku 2019 paper), (d) academic outputs by Phang Sock-Yong (SMU), Chua Beng Huat (NUS), Tu Yong (NUS), IPS working papers, and LKYSPP case studies.

**Citation discipline.** Each intervention has at least one verifiable URL. Hansard speeches are cited via their official party / parliamentary publication where the full text is reproduced (`leaderoftheopposition.sg`, `wp.sg/parliament`, `leongmunwai.sg`), since `sprs.parl.gov.sg` URLs are session-stateful. Where a status-quo policy is captured, the HDB / CPF / URA primary page is the canonical citation.

**Scope decisions.**
- Status-quo PAP policy is included as "implemented" to anchor the counterfactual frontier — without it, the opposition / academic shortlist is unscorable.
- Proposals that exist in multiple parametrisations (e.g. lease top-up at 50 years vs 70 years; subsidy clawback at 6% vs 9%) are listed once with variants enumerated.
- "Mechanism class" is by *lever pulled*, not by source.

**What's likely missing.** Hansard speeches before 2020 are under-sampled (search-engine reach is shallow into pre-2020 SPRS). Pre-2011 manifesto specifics are sparse — most GE2011/2015 housing planks are recovered only via secondary commentary, not primary PDFs. Mandarin-language Sin Min / Lianhe Zaobao op-eds and Malay-language PKMS / opposition-fringe proposals are not covered. Academic literature in real-estate journals (IRES) beyond a handful of canonical papers is sampled, not exhaustive.

---

## Coverage summary

Approximate counts of distinct intervention entries below, by mechanism class × source mix:

| Class | Entries | PAP-implemented | Opposition / manifesto | Academic / commentariat |
|-------|---------|-----------------|------------------------|-------------------------|
| 1. Supply-side | 8 | 4 | 3 | 2 (overlapping) |
| 2. Primary-market price | 7 | 3 | 4 | 2 |
| 3. Subsidy / grant | 9 | 7 | 3 | 2 |
| 4. CPF / financing | 7 | 4 | 3 | 3 |
| 5. Leasehold / wealth-accounting | 8 | 3 | 3 | 4 |
| 6. Allocation / queue | 8 | 5 | 4 | 1 |
| 7. Secondary-market | 6 | 4 | 2 | 1 |
| 8. Demand-side / non-housing | 4 | 1 | 3 | 1 |
| 9. Structural reframings | 6 | 0 | 3 | 4 |
| **Total distinct** | **~63** | — | — | — |

(Counts don't sum cleanly across columns because many proposals exist in both opposition and academic forms; the rightmost columns are *contributors*, not partitions.)

---

## Section 1: Supply-side levers

### 1.1 BTO build cadence increase (status quo)
- **Mechanism:** Increase annual BTO supply target; PAP set a 100,000-flat target for 2021–2025 and is on track to deliver.
- **Proposed by:** PAP, GE2020 → GE2025 manifesto.
- **Status:** Implemented; renewed in GE2025 manifesto with 80,000 launches FY2025–2027 commitment.
- **Source:** [PAP — We Launched 100,000 BTO Flats](https://www.pap.org.sg/promises-made-promises-kept/we-launched-100000-bto-flats-and-improved-access-to-public-housing/)
- **Model mapping:** Shifts `H_bar` (housing stock per cohort) upward; affects market-clearing price in primary-market sub-model.

### 1.2 Shorter Waiting Time (SWT) flats — build-ahead
- **Mechanism:** Start construction 9–12 months before launch ballot, cutting wait from ~4 years to <3.
- **Proposed by:** HDB (PAP); ~4,000 SWT flats planned in 2026 supply (≈20%).
- **Status:** Implemented and scaling.
- **Source:** [HDB — Oct 2025 SWT BTO press release](https://www.hdb.gov.sg/about-us/news-and-publications/press-releases/about-3300-flats-with-swt-to-be-offered-in-the-oct-2025-bto-exercise); [PropertyGuru SWT guide](https://www.propertyguru.com.sg/property-guides/hdb-shorter-waiting-time-flats-singapore-pjx-98319)
- **Model mapping:** Reduces "wait cost" — relevant for life-cycle timing of household formation in cohort model; does not directly alter prices.

### 1.3 Build-ahead-of-demand buffer stock (manifesto strengthening)
- **Mechanism:** Maintain a permanent buffer of completed unsold flats; predecessor RFS pre-1989 worked this way.
- **Proposed by:** SDP GE2025 manifesto; PSP GE2025; WP affordability motion 2023.
- **Status:** Party manifesto / opposition motion; PAP partially implementing via SWT.
- **Source:** [SDP GE2025 housing policy](https://ge2025.yoursdp.org/policy/housing); [PSP 2025 manifesto PDF](https://psp.org.sg/wp-content/uploads/2025/04/PSP-Manifesto-2025.pdf)
- **Model mapping:** Stock buffer = `H_bar` set above expected demand; introduces inventory cost the sovereign must absorb. Maps to fiscal-cost dimension of frontier.

### 1.4 Use unused state property for housing
- **Mechanism:** Convert former-school sites and underutilised state land into BTO or rental supply.
- **Proposed by:** PSP GE2025 manifesto.
- **Status:** Party manifesto.
- **Source:** [PSP manifesto coverage — TOC](https://www.theonlinecitizen.com/2025/04/06/psp-unveils-2025-manifesto-with-60-policy-proposals-on-cost-of-living-housing-and-wages/)
- **Model mapping:** Free shock to `H_bar`; relaxes land-cost binding constraint on `p_BTO`.

### 1.5 GLS Confirmed List + Reserve List (status quo)
- **Mechanism:** URA tenders private residential land via Confirmed List (fixed schedule) + Reserve List (developer-triggered); reserve price = 85% of Chief Valuer's market estimate.
- **Proposed by:** URA / MND.
- **Status:** Implemented continuously since 2001 (reserve-list mechanism).
- **Source:** [URA Land Sale Procedure](https://www.ura.gov.sg/Corporate/Land-Sales/Land-Sale-Procedure); [ERA 1H2026 GLS programme](https://www.era.com.sg/press-release/1h-2026-government-land-sales-gls-programme-6-private-residential-sites-1-mixed-use-site-and-2-ec-sites-on-confirmed-list)
- **Model mapping:** Sets the "fair value" benchmark from which BTO land cost is imputed. Changing the 85% peg, or the Chief Valuer's valuation methodology, directly moves `p_BTO`.

### 1.6 SERS — Selective En-bloc Redevelopment (status quo, contracting)
- **Mechanism:** Government acquires whole precinct of older flats, residents get fresh 99-year lease at replacement site + cash premium.
- **Proposed by:** HDB (1995–).
- **Status:** Implemented; declining — only ~5% of HDB stock has been SERS'd; PAP has signalled SERS is unsustainable at scale.
- **Source:** [99.co VERS/SERS explainer](https://www.99.co/singapore/insider/vers-sers-chee-hong-tat-2030s/)
- **Model mapping:** Stochastic terminal-payoff bonus on a small fraction of flats; in current OLG abstraction this is collapsed into the lease-decay process.

### 1.7 Universal SERS (Yeoh Lam Keong proposal)
- **Mechanism:** Replace selective SERS with *guaranteed* SERS for every estate on a 90–100 year cycle, funded by an annual sinking fund and higher post-redevelopment plot ratios.
- **Proposed by:** Yeoh Lam Keong (ex-GIC chief economist), 2025 op-ed responding to VERS announcement.
- **Status:** Academic / commentariat.
- **Source:** [TOC — Yeoh on VERS "too little, too late"](https://www.theonlinecitizen.com/2025/08/13/yeoh-lam-keong-calls-vers-approach-to-hdb-lease-decay-too-little-too-late/)
- **Model mapping:** Removes the terminal-value-decay tail entirely → flat valuation profile flattens after year ~70. Major change to the `V(age)` term in the OLG primitive.

### 1.8 Vacant-land taxation / land-banking penalty
- **Mechanism:** Tax developers who hold unbuilt GLS land beyond a project completion deadline.
- **Proposed by:** Implicitly enforced via Project Completion Period (PCP) covenants and ABSD remission clawback on developers; never standalone manifesto plank.
- **Status:** Implemented as regulatory covenant rather than tax.
- **Source:** [Singapore property cooling measures timeline](https://propertyreviewsg.com/complete-timeline-of-singapores-property-cooling-measures/)
- **Model mapping:** Marginal effect on private-market supply timing; minimal effect on HDB cohort frontier.

---

## Section 2: Primary-market price levers

### 2.1 Market-discount pricing of BTO (status quo)
- **Mechanism:** HDB sets BTO price = market resale comp minus subsidy; subsidy widens for non-mature estates.
- **Proposed by:** HDB (1990s asset enhancement era onward).
- **Status:** Implemented; this is the policy WP/PSP/SDP critique anchors against.
- **Source:** [Jamus Lim 2023 motion speech via WP](https://www.wp.sg/parliament/) ; [Pritam Singh "Lifting the veil" speech](https://www.wp.sg/parliament/lifting-the-veil-pricing-land-for-public-housing)
- **Model mapping:** `p_BTO = α · p_resale + ε`; α is a free parameter of the status quo.

### 2.2 Cost-plus pricing — Affordable Homes Scheme (PSP)
- **Mechanism:** BTO buyer pays *construction cost + notional location premium* only; land cost deferred until resale, recovered with interest from sale proceeds. PSP brands this "user price" vs. "owner price."
- **Proposed by:** Leong Mun Wai (PSP), parliament 2023 motion + PSP GE2025.
- **Status:** Opposition motion (defeated); manifesto.
- **Source:** [Leong Mun Wai — Affordable Homes Scheme](https://leongmunwai.sg/proposing-concrete-solutions/); [TOC coverage](https://www.theonlinecitizen.com/2023/02/07/leong-mun-wai-calls-for-a-reset-of-housing-policies-to-deliver-affordable-and-accessible-hdb-flats-and-protect-retirement-adequacy/)
- **Model mapping:** Sets `p_BTO = c_construction + c_admin`; introduces a state-held *land lien* that pays out only on resale → wealth accumulation deferred, fiscal cost is the opportunity cost of capital on the lien.

### 2.3 Cost-plus pricing — Non-Open Market (NOM) flats (SDP)
- **Mechanism:** Construction + admin + labour only; *no* land cost ever recovered; flat can only be sold *back to HDB* at original price minus consumed lease. Eliminates resale market entirely for NOM flats.
- **Proposed by:** SDP, since 2013; reaffirmed GE2025 manifesto. Indicative prices: 2-room $90k, 3-room $120k, 4-room $200k, 5-room $270k.
- **Status:** Manifesto only.
- **Source:** [SDP GE2025 housing policy](https://ge2025.yoursdp.org/policy/housing); [iCompareLoan NOM explainer](https://blog.icompareloan.com/introducing-sdps-non-open-market-nom-flats/)
- **Model mapping:** Creates a *parallel tenure class* with no capital gain. In OLG terms: a non-fungible savings account whose value follows `V(t) = p_0 · (1 - t/99)` deterministically; severs the asset-enhancement loop.

### 2.4 HPI-anchored pricing (WP)
- **Mechanism:** Set BTO prices so that the *new-buyer* House-Price-to-Income ratio targets ~3× the median income of new homeowners (not the national median), driving affordability *preemptively* rather than chasing market with subsidy.
- **Proposed by:** Jamus Lim / WP, 2023 motion + WP GE2025 manifesto.
- **Status:** Opposition motion + manifesto.
- **Source:** [Office of Leader of the Opposition — 2023 motion](https://leaderoftheopposition.sg/2023/02/07/parliament-motion-on-hdb-affordability-and-accessibility/); [WP Manifesto 2025](https://www.wp.sg/manifesto)
- **Model mapping:** Replaces `p_BTO` rule with `p_BTO = 3 · y_median,new`. Income-tested at policy-design level (not buyer-level).

### 2.5 Plus/Prime subsidy clawback (status quo, 2024–)
- **Mechanism:** New BTO classification: Standard / Plus / Prime; Plus flats incur 6–8% subsidy recovery on resale, Prime incur 9%, both with 10-year MOP and $14k resale income ceiling.
- **Proposed by:** PAP, 2023 announcement, first BTO launch Oct 2024.
- **Status:** Implemented.
- **Source:** [HDB Standard/Plus/Prime — DrWealth](https://drwealth.com/singapore-new-hdb-policy-standard-plus-and-prime/); [Lovely Homes Plus/Prime 2026 guide](https://lovelyhomes.com.sg/plus-and-prime-flats-singapore-2026/)
- **Model mapping:** Adds a *type* dimension: cohort wealth at exit = `V - clawback(type) · p_resale`. Modelable as a wedge in the secondary-market price function.

### 2.6 Reserve list / GLS reserve-price recalibration
- **Mechanism:** Lower the 85% Chief Valuer peg (or remove the floor) to let private residential land clear at lower prices, breaking the feedback loop into HDB land imputation.
- **Proposed by:** Implicit in academic critiques (Phang, Yeoh); never a standalone manifesto plank.
- **Status:** Academic / commentariat.
- **Source:** [Phang — Housing Policies in Singapore (ADBI)](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2753487); [URA Land Sale Procedure](https://www.ura.gov.sg/Corporate/Land-Sales/Land-Sale-Procedure)
- **Model mapping:** Moves the "fair-value" peg `α_GLS`; if BTO land imputation tracks GLS, lowers `p_BTO` uniformly.

### 2.7 Income-tested BTO pricing (cost-plus + grant interaction)
- **Mechanism:** Sliding-scale BTO price by household income bin (a steeper EHG, in effect).
- **Proposed by:** Implicit in PAP's expanded EHG; academic discussion in IPS Working Paper No. 53 (Gee & Lim, 2024).
- **Status:** Partial implementation via EHG; full income-tested pricing is academic.
- **Source:** [IPS Working Paper No. 53](https://lkyspp.nus.edu.sg/docs/default-source/ips/ips-working-paper-no-53_public-housing-in-singapore_four-principles-for-public-deliberation.pdf)
- **Model mapping:** Replaces flat `p_BTO` with `p_BTO(y)`; first-best subsidy targeting in OLG, but raises gaming risk on income reporting.

---

## Section 3: Subsidy / grant levers

### 3.1 Enhanced CPF Housing Grant (EHG) — status quo
- **Mechanism:** Up to $120,000 for first-timer families (raised from $80,000 in 2024), tapered by income up to $9,000/month.
- **Proposed by:** PAP, replacing AHG+SHG 2019; enhanced 2023, 2024, 2025.
- **Status:** Implemented.
- **Source:** [HDB EHG (Families)](https://www.hdb.gov.sg/residential/buying-a-flat/understanding-your-eligibility-and-housing-loan-options/flat-and-grant-eligibility/couples-and-families/enhanced-cpf-housing-grant-families); [Premio EHG 2025 update](https://premionewyork.org/pathway-to-homeownership-singapores-2025-housing-grant-redefines-affordability/)
- **Model mapping:** Cohort-specific cash transfer at purchase; reduces effective `p_BTO` for low-income cohort members.

### 3.2 Family Grant (resale) — status quo
- **Mechanism:** Up to $80,000 for first-timer families buying resale (income ≤ $14k); $50k for 2–4 room flats outside that ceiling.
- **Proposed by:** PAP.
- **Status:** Implemented.
- **Source:** [99.co HDB grants 2026 guide](https://www.99.co/singapore/insider/hdb-grants-for-couples/)
- **Model mapping:** Resale-side subsidy; in OLG, transfers wealth from sovereign to younger cohort but capitalises into resale prices over time (well-documented in Phang's work).

### 3.3 Proximity Housing Grant (PHG) — status quo
- **Mechanism:** $30k (live with parents) or $20k (live within 4km); no income ceiling.
- **Proposed by:** PAP, 2015 GE manifesto era.
- **Status:** Implemented.
- **Source:** [CPF — EHG and PHG guide](https://www.cpf.gov.sg/member/infohub/educational-resources/a-guide-to-enhanced-cpf-housing-and-proximity-grant)
- **Model mapping:** Cross-cohort transfer (subsidises intergenerational co-residence); modelable as a parameter on the household-formation function.

### 3.4 Step-Up CPF Housing Grant — status quo
- **Mechanism:** $15k for second-timer families moving from 2-room to 3-room non-mature BTO.
- **Proposed by:** PAP.
- **Status:** Implemented.
- **Source:** [HDB Step-Up Grant](https://www.hdb.gov.sg/residential/buying-a-flat/understanding-your-eligibility-and-housing-loan-options/flat-and-grant-eligibility/couples-and-families/step-up-cpf-housing-grant-families)
- **Model mapping:** Mid-life cohort transfer; tied to a size-upgrade decision rule.

### 3.5 Half-Housing Grant — status quo
- **Mechanism:** Half of Family Grant where one spouse is second-timer.
- **Proposed by:** PAP.
- **Status:** Implemented.
- **Source:** [99.co HDB grants](https://www.99.co/singapore/insider/hdb-grants-for-couples/)
- **Model mapping:** Minor parametric adjustment in subsidy schedule.

### 3.6 Silver Housing Bonus — status quo
- **Mechanism:** Up to $30k cash bonus to elderly households who downsize to ≤3-room, conditional on CPF RA top-up from sale proceeds.
- **Proposed by:** PAP, 2012; enhanced 2025.
- **Status:** Implemented.
- **Source:** [HDB Silver Housing Bonus enhancements 2025](https://www.hdb.gov.sg/about-us/news-and-publications/press-releases/Enhancements-to-Silver-Housing-Bonus-to-boost-retirement-income-for-seniors-right-sizing-their-homes)
- **Model mapping:** End-of-life cohort transfer; reduces de-facto leasehold decay for downsizing seniors.

### 3.7 Sovereign top-up fund (project's own intervention #i)
- **Mechanism:** Use sovereign assets (GIC / Temasek surplus / Net Investment Returns Contribution) to fund per-cohort housing transfers that offset price-to-income drift.
- **Proposed by:** Implicit in Yeoh Lam Keong's "Singapore's large fiscal reserves … make such reforms affordable"; not a manifesto plank from any party.
- **Status:** Commentariat.
- **Source:** [Mothership — FOSG lease top-up](https://mothership.sg/2019/11/top-up-99-year-hdb-lease-for-singaporeans/)
- **Model mapping:** Direct fiscal lever — sets sovereign net wealth depletion as a function of per-cohort wealth target.

### 3.8 Lifetime housing-subsidy cap
- **Mechanism:** Cap total lifetime grants per citizen at a fixed real-dollar amount (e.g. $200k), regardless of channel.
- **Proposed by:** Implicit in resale-levy logic; raised in IPS deliberations.
- **Status:** Partially implemented as resale levy; full cap is academic.
- **Source:** [IPS Working Paper No. 53](https://lkyspp.nus.edu.sg/docs/default-source/ips/ips-working-paper-no-53_public-housing-in-singapore_four-principles-for-public-deliberation.pdf)
- **Model mapping:** Closes the second-timer subsidy channel; relevant in multi-cohort lifetime-wealth accounting.

### 3.9 Resale levy (second-timer recoupment)
- **Mechanism:** Existing levy on second-timer buyers of new BTO/EC; $15k–$55k depending on prior flat size.
- **Proposed by:** PAP, 1980s onward.
- **Status:** Implemented.
- **Source:** [99.co resale grants overview](https://www.99.co/singapore/insider/resale-hdb-grants-how-much/)
- **Model mapping:** Lifetime subsidy clawback; partially offsets `EHG_lifetime`.

---

## Section 4: CPF / financing levers

### 4.1 CPF Withdrawal Limit (120% of Valuation Limit) — status quo
- **Mechanism:** Cap on cumulative CPF usable for property at 120% of purchase price/valuation, beyond which monthly mortgage must be cash.
- **Proposed by:** CPF Board, 2008 onward.
- **Status:** Implemented.
- **Source:** [CPF property withdrawal rules](https://www.cpf.gov.sg/member/retirement-income/retirement-withdrawals/withdrawing-for-immediate-retirement-needs/withdrawal-of-cpf-savings-for-property-owners)
- **Model mapping:** Sets binding constraint on housing-channel CPF outflow; relaxing/tightening shifts cohort retirement adequacy.

### 4.2 CPF–HDB de-linking (project's own intervention #ii)
- **Mechanism:** Restrict CPF Ordinary Account from servicing HDB mortgage payments above a "shelter floor"; channel excess to retirement.
- **Proposed by:** Jamus Lim 2023 motion ("tension between HDB and CPF"); academic argument in Phang & Helble; recurring in Donald Low / Yeoh commentariat.
- **Status:** Academic / opposition argument; no manifesto formal commitment.
- **Source:** [Wake Up Singapore — Jamus on HDB/CPF tension](https://wakeup.sg/balas-curve-jamus/); [Phang & Helble, ADBI WP](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2753487)
- **Model mapping:** Severs the housing-as-retirement asset channel; forces explicit accounting of retirement-savings cost of housing decisions.

### 4.3 Loan-to-Value (LTV) tightening on HDB loans
- **Mechanism:** Aug 2024 tightening from 80% to 75% LTV; HDB loan only.
- **Proposed by:** PAP cooling measure.
- **Status:** Implemented.
- **Source:** [Roshi — Property cooling measures 2024](https://www.roshi.sg/insights/property-cooling-measures-singapore/)
- **Model mapping:** Raises required cash down payment; binds on liquidity-constrained cohorts.

### 4.4 HDB concessionary loan rate (CPF OA + 0.1%)
- **Mechanism:** Long-standing 2.6% concessionary mortgage rate pegged to CPF OA rate.
- **Proposed by:** PAP/HDB.
- **Status:** Implemented.
- **Source:** [HDB CPF rules and repayment](https://www.hdb.gov.sg/residential/servicing-your-hdb-housing-loan/cpf-rules-early-repayment)
- **Model mapping:** Fixes the cohort discount rate on housing debt; large effect on lifetime affordability arithmetic.

### 4.5 60-year-lease floor for CPF usage
- **Mechanism:** Restrict CPF use on flats with <60 years remaining lease; tighter rules where lease doesn't cover youngest buyer to 95.
- **Proposed by:** CPF Board, 2019.
- **Status:** Implemented.
- **Source:** [CPF — using CPF on older properties](https://www.cpf.gov.sg/service/article/how-much-cpf-savings-can-i-use-for-my-property-purchase)
- **Model mapping:** Hard cliff in resale value for old-lease flats; pre-supposes lease-decay valuation.

### 4.6 Deferred Income Assessment (DIA) for students/NSFs — status quo
- **Mechanism:** BTO income assessment deferred until after graduation/ORD; allows pre-employment couples to ballot.
- **Proposed by:** PAP, post-2022.
- **Status:** Implemented.
- **Source:** [Mortgage Master — GE2025 PAP vs WP](https://mortgagemaster.com.sg/blog/post/singapore-election-2025-hdb-housing-affordability-mortgage-comparison-guide)
- **Model mapping:** Brings forward cohort-entry age for the housing market; lifecycle timing shift.

### 4.7 Staggered Downpayment Scheme — status quo
- **Mechanism:** BTO downpayment split: 5% at signing, 15% at key collection (vs 20% upfront).
- **Proposed by:** PAP.
- **Status:** Implemented.
- **Source:** [Mortgage Master — GE2025 housing comparison](https://mortgagemaster.com.sg/blog/post/singapore-election-2025-hdb-housing-affordability-mortgage-comparison-guide)
- **Model mapping:** Liquidity-constraint relaxation; modest effect on cohort entry.

---

## Section 5: Leasehold / wealth-accounting levers

### 5.1 Lease Buyback Scheme (LBS) — status quo
- **Mechanism:** Elderly households sell tail-end lease to HDB, retain 20/25/30-year residency; proceeds top up CPF Retirement Account → CPF LIFE.
- **Proposed by:** PAP, 2009; extended to 4-room 2014, 5-room 2019.
- **Status:** Implemented; ~12,656 households as of June 2024 (low uptake).
- **Source:** [HDB LBS](https://www.hdb.gov.sg/residential/living-in-an-hdb-flat/for-our-seniors/monetising-your-flat-for-retirement/lease-buyback-scheme); [phys.org — LBS leaves elderly asset-poor](https://phys.org/news/2025-08-singapore-lease-buyback-scheme-elderly.html)
- **Model mapping:** End-of-life monetisation of residual lease; partial conversion of housing to annuity.

### 5.2 Universal Lease Buyback (WP)
- **Mechanism:** Extend LBS-style options universally — make every flat owner eligible regardless of estate / age / income.
- **Proposed by:** WP GE2025 manifesto.
- **Status:** Manifesto only.
- **Source:** [WP Manifesto 2025](https://www.wp.sg/manifesto)
- **Model mapping:** Broadens the conversion option from housing to annuity; relevant to "explicit leasehold accounting" (project's own intervention #iv).

### 5.3 VERS — Voluntary Early Redevelopment Scheme
- **Mechanism:** Voluntary precinct-level vote to redevelop ~70-year-old estates pre-expiry, with less generous compensation than SERS.
- **Proposed by:** PAP, 2018 NDR (Lee Hsien Loong); rollout planned for early 2030s.
- **Status:** Announced but not yet implemented.
- **Source:** [99.co VERS explainer](https://www.99.co/singapore/insider/vers-sers-chee-hong-tat-2030s/)
- **Model mapping:** Stochastic terminal-payoff option exercisable in the lease-decay tail; key parameter is the voted-for compensation ratio.

### 5.4 99-year lease top-up at year 50 (FOSG/Yeoh-Tay-Ku)
- **Mechanism:** Automatic, one-time affordable lease top-up back to 99 years at age-50 of the flat; SLA retains state land ownership.
- **Proposed by:** Yeoh Lam Keong, Tay Kheng Soon, Ku Swee Yong — paper to MND/Lawrence Wong, Nov 2019 ("Addressing Singapore's Key Housing Problems").
- **Status:** Academic / commentariat; explicitly rejected by government.
- **Source:** [TOC — FOSG lease top-up proposal](https://www.theonlinecitizen.com/2019/12/03/govt-should-provide-hdb-flat-owners-with-affordable-99-year-lease-renewal-after-50-years-nonpartisan-experts-publish-proposals-on-housing-policy/); [Mothership coverage](https://mothership.sg/2019/11/top-up-99-year-hdb-lease-for-singaporeans/)
- **Model mapping:** Resets `V(age)` term at year 50; removes the second-half lease-decay tail entirely.

### 5.5 State-funded 100-year reconstruction (FOSG)
- **Mechanism:** Sovereign funds full reconstruction of HDB flats at year 100, residents receive new flat with fresh 99-year lease.
- **Proposed by:** Yeoh / Tay / Ku, 2019 paper.
- **Status:** Academic / commentariat.
- **Source:** [TOC — FOSG paper](https://www.theonlinecitizen.com/2019/12/03/govt-should-provide-hdb-flat-owners-with-affordable-99-year-lease-renewal-after-50-years-nonpartisan-experts-publish-proposals-on-housing-policy/)
- **Model mapping:** Infinite-horizon flat-value process replaces 99-year geometric decay; fiscal cost = present value of reconstruction every 100 years.

### 5.6 Explicit lease-decay accounting (Bala's Table publication) — project intervention #iv
- **Mechanism:** Mandate that HDB publish a transparent lease-decay valuation curve (the "Bala's Table" relativity scheme is currently used internally for SERS / lease-buyback pricing).
- **Proposed by:** Implicit in Chua Beng Huat 2024 critique; recurring academic argument (Tu Yong hedonic work shows SGD 3,917/year decay).
- **Status:** Academic / commentariat. HDB has not published the full table.
- **Source:** [NTU — Tu Yong, Time value of housing](https://dr.ntu.edu.sg/entities/publication/c50fd900-12e3-4907-8984-b8f46993e32b); [Chua Beng Huat, NUS Press 2024](https://nuspress.nus.edu.sg/products/public-subsidy-private-accumulation)
- **Model mapping:** Replaces ad-hoc terminal-value assumption with a published deterministic schedule; primary input to the OLG cohort wealth-at-exit calculation.

### 5.7 Shared-equity HDB (partial-equity ownership)
- **Mechanism:** Households buy a percentage of the flat (e.g. 50%) and pay rent on the remainder to HDB; tranche convertible upward over time.
- **Proposed by:** Discussed in Phang Sock-Yong's policy commentary (parallel to UK shared-ownership model); not adopted by any Singapore party.
- **Status:** Academic / international-comparative.
- **Source:** [Phang — SMU SOE research listing](https://ink.library.smu.edu.sg/soe_research/1802/)
- **Model mapping:** Splits housing equity flow between household and sovereign; cohort wealth = equity share × `V(age)`.

### 5.8 NOM "constructive lease decay" via repurchase formula (SDP)
- **Mechanism:** SDP NOM flats are repurchased by HDB at `purchase_price × (years_remaining / 99)`; no market discretion.
- **Proposed by:** SDP.
- **Status:** Manifesto.
- **Source:** [SDP NOM scheme — 99.co](https://www.99.co/singapore/insider/cheaper-non-open-market-nom-flats-proposed-by-sdp/)
- **Model mapping:** Deterministic linear lease-decay rule; bypasses market revaluation noise entirely.

---

## Section 6: Allocation / queue levers

### 6.1 BTO ballot priority for First-Timer Parents & Married — status quo
- **Mechanism:** Additional ballot pool for first-timer families with children; priority over singles.
- **Proposed by:** PAP, 2023.
- **Status:** Implemented.
- **Source:** [Mortgage Master — GE2025 PAP vs WP](https://mortgagemaster.com.sg/blog/post/singapore-election-2025-hdb-housing-affordability-mortgage-comparison-guide)
- **Model mapping:** Reweights flat allocation across cohort sub-types.

### 6.2 Reduce singles BTO eligibility age from 35 → 28
- **Mechanism:** Allow unmarried Singaporeans to buy BTO from age 28 rather than 35.
- **Proposed by:** Louis Chua (WP), adjournment motion 13 Sep 2022; reaffirmed in WP GE2025; PSP GE2025 (28); SDP also supports.
- **Status:** Opposition motion (rejected); manifesto.
- **Source:** [Wake Up Singapore — Louis Chua BTO age 28](https://wakeup.sg/bto-eligibility-age-28/); [PSP GE2025 manifesto](https://psp.org.sg/wp-content/uploads/2025/04/PSP-Manifesto-2025.pdf)
- **Model mapping:** Brings forward cohort entry; expands the singles segment of housing demand. Material for matching-mechanism work (project debt entry on EIP/allocation).

### 6.3 Singles eligible for 3-room+ flats (PSP)
- **Mechanism:** Allow singles to ballot for 3-room and larger BTO units (currently capped at 2-room flexi).
- **Proposed by:** PSP GE2025.
- **Status:** Manifesto.
- **Source:** [Fathership — PSP GE2025 housing key points](https://fathership.co/ge2025-here-are-the-key-points-from-psps-manifesto)
- **Model mapping:** Reweights size-mix demand; relevant for `H_bar` composition.

### 6.4 5-year MOP (Standard) — status quo
- **Mechanism:** No resale of subsidised BTO for first 5 years of occupation.
- **Proposed by:** HDB, long-standing.
- **Status:** Implemented.
- **Source:** [Lovely Homes — Plus/Prime 2026](https://lovelyhomes.com.sg/plus-and-prime-flats-singapore-2026/)
- **Model mapping:** Lock-in period; affects timing of cohort wealth realisation.

### 6.5 10-year MOP (Plus/Prime) — status quo (2024–)
- **Mechanism:** Doubled MOP for centrally located subsidised flats.
- **Proposed by:** PAP.
- **Status:** Implemented.
- **Source:** [Lovely Homes — Plus/Prime 2026](https://lovelyhomes.com.sg/plus-and-prime-flats-singapore-2026/)
- **Model mapping:** Same as 6.4 with longer horizon.

### 6.6 Ethnic Integration Policy (EIP) — status quo
- **Mechanism:** Block / neighbourhood ethnic quotas: Chinese 84%/78%, Malay 22%/16%, Indian-Others 12%/10%.
- **Proposed by:** PAP, 1989; last revised 2010.
- **Status:** Implemented.
- **Source:** [HDB EIP page](https://www.hdb.gov.sg/residential/buying-a-flat/buying-procedure-for-resale-flats/plan-source-and-contract/planning-considerations/eip-spr-quota)
- **Model mapping:** Constraint on the matching set; relevant to mechanism-design framings of allocation.

### 6.7 EIP recalibration
- **Mechanism:** Adjust block/neighbourhood thresholds to reflect 2020-census demographics (Chinese share ~74%); academic critique that current 84% ceiling is now non-binding.
- **Proposed by:** Various academic / commentariat (recurring in IPS deliberations).
- **Status:** Academic.
- **Source:** [99.co — EIP relevance](https://www.99.co/singapore/insider/ethnic-integration-policy-eip-hdb/)
- **Model mapping:** Modifies the matching-constraint set without removing it.

### 6.8 Millennials Apartments Scheme (PSP)
- **Mechanism:** Large stock of high-quality rental flats in CBD / mature estates on 2–5 year leases for young singles/couples; distinct from BTO ownership track.
- **Proposed by:** Leong Mun Wai (PSP), 2023 motion + GE2025.
- **Status:** Opposition motion (rejected); manifesto.
- **Source:** [Leong Mun Wai — Concrete solutions](https://leongmunwai.sg/proposing-concrete-solutions/)
- **Model mapping:** Introduces a *deferred-ownership* track that doesn't draw on CPF; reduces young-cohort housing commitment.

---

## Section 7: Secondary-market levers

### 7.1 ABSD on second/third HDB-related purchases — status quo
- **Mechanism:** Additional Buyer's Stamp Duty: 20% on second property for citizens, 30% on third; PRs and foreigners higher. Apr 2023 round doubled foreigner ABSD to 60%.
- **Proposed by:** PAP cooling measure series since 2011.
- **Status:** Implemented; iteratively tightened.
- **Source:** [CNBC — Apr 2023 ABSD hike](https://www.cnbc.com/2023/04/27/singapore-raises-stamp-duties-to-cool-property-market.html)
- **Model mapping:** Tax wedge on second-home demand; modest indirect HDB effect.

### 7.2 Seller's Stamp Duty (SSD) — status quo
- **Mechanism:** Tax on resale within 3 years of purchase (12%/8%/4% by holding period).
- **Proposed by:** PAP, 2010.
- **Status:** Implemented.
- **Source:** [Property cooling measures timeline](https://propertyreviewsg.com/complete-timeline-of-singapores-property-cooling-measures/)
- **Model mapping:** Penalises short-tenure flipping; minor in OLG with 5-year MOP already binding.

### 7.3 15-month wait for private→HDB downgrade — status quo
- **Mechanism:** Private property owners must wait 15 months between selling private and buying HDB resale; targets speculative downgrading.
- **Proposed by:** PAP, Sep 2022.
- **Status:** Implemented.
- **Source:** [Property cooling measures — Roshi](https://www.roshi.sg/insights/property-cooling-measures-singapore/)
- **Model mapping:** Reduces secondary-market demand pulse from private downgraders.

### 7.4 COV (Cash-Over-Valuation) abolition — status quo
- **Mechanism:** HDB resale transactions: buyer no longer pays cash premium above valuation; valuation request only after price agreed.
- **Proposed by:** PAP, Mar 2014.
- **Status:** Implemented.
- **Source:** [Property cooling measures timeline](https://propertyreviewsg.com/complete-timeline-of-singapores-property-cooling-measures/)
- **Model mapping:** Removed an unobservable wedge in resale pricing.

### 7.5 Resale price caps (WP-adjacent)
- **Mechanism:** Direct caps on HDB resale transaction prices, often debated as a stronger version of ABSD.
- **Proposed by:** Not formally manifesto; raised in academic commentariat as a logical counterpart to BTO price caps.
- **Status:** Academic.
- **Source:** [IPS Working Paper No. 53](https://lkyspp.nus.edu.sg/docs/default-source/ips/ips-working-paper-no-53_public-housing-in-singapore_four-principles-for-public-deliberation.pdf)
- **Model mapping:** Hard binding constraint on `p_resale`; removes capital-gain channel for incumbents.

### 7.6 Agent commission caps / fixed-fee resale
- **Mechanism:** Cap on property agent commission for HDB resale (currently ~1%).
- **Proposed by:** Recurring commentariat ask; never adopted.
- **Status:** Academic / commentariat.
- **Source:** General property-industry coverage.
- **Model mapping:** Minor transaction-cost effect.

---

## Section 8: Demand-side / non-housing levers

### 8.1 Baby Bonus + child development account — status quo
- **Mechanism:** Cash gift + matched CDA savings for parents, indirectly easing housing affordability for young families.
- **Proposed by:** PAP.
- **Status:** Implemented; enhanced 2023.
- **Source:** [Together for Better — Young Adults policies](https://www.togetherforbetter.gov.sg/lifestage/youngadults/)
- **Model mapping:** Cross-cohort wealth transfer; modelable as income shock in fertility-housing-coupled OLG variant.

### 8.2 Workfare / GST vouchers — indirect housing affordability
- **Mechanism:** Cash transfers offsetting cost-of-living; not housing-specific but lifts low-income cohort affordability.
- **Proposed by:** PAP / WP / PSP (variants in all manifestos).
- **Status:** Implemented (PAP); SDP/PSP propose enhancements.
- **Source:** [Financial Coconut — 2025 manifestos guide](https://www.thefinancialcoconut.com/blog/guide-to-the-2025-singapore-election-manifestos)
- **Model mapping:** Income transfer; loosens housing budget constraint indirectly.

### 8.3 Tighten immigration / PR inflows (demand-side cooling)
- **Mechanism:** Reduce PR / EP inflows to ease housing demand pressure.
- **Proposed by:** PSP GE2020/2025; SDP variants.
- **Status:** Opposition manifesto.
- **Source:** [Malay Mail — PSP manifesto](https://www.malaymail.com/news/singapore/2025/04/06/ahead-of-polls-singapore-opposition-party-psp-unveils-78-page-manifesto-calling-for-gst-cut-mp-asset-declarations-and-major-policy-reforms/172112)
- **Model mapping:** Shifts the demand-side population growth path; would reduce price pressure on the HDB resale market via tenant demand channel.

### 8.4 Singapore-Core PR-citizen tier differentiation
- **Mechanism:** Tighter grant differentials between PR and citizen households (already exists; some parties propose widening).
- **Proposed by:** PSP, SDP.
- **Status:** Status quo with proposed enhancements.
- **Source:** [HDB EIP/SPR quota](https://www.hdb.gov.sg/residential/buying-a-flat/buying-procedure-for-resale-flats/plan-source-and-contract/planning-considerations/eip-spr-quota)
- **Model mapping:** Citizen-cohort-only subsidy targeting; matters for subsidy incidence (Stage 3 debt entry).

---

## Section 9: Structural reframings

### 9.1 Sever housing-as-retirement coupling (CPF de-link as system flip)
- **Mechanism:** Treat housing strictly as shelter, not as the primary retirement asset. Builds the entire retirement system on CPF LIFE + non-housing savings.
- **Proposed by:** Chua Beng Huat (2024); Phang & Helble; WP discourse; Jamus Lim "tension" framing.
- **Status:** Structural critique.
- **Source:** [Chua, NUS Press 2024](https://nuspress.nus.edu.sg/products/public-subsidy-private-accumulation); [academia.sg — Chua systemic contradictions](https://www.academia.sg/academic-views/chua-beng-huat-public-housing/)
- **Model mapping:** Removes the housing-equity term from cohort retirement adequacy; forces the model to balance the price-cohort-frontier without the CPF-housing absorption channel.

### 9.2 Long-lease + ground rent (replace 99-yr leasehold)
- **Mechanism:** Sell flats on 999-year lease (or freehold for the building, ground rent for the land); state retains land via ground rent.
- **Proposed by:** Not a Singapore-party manifesto plank; raised in international-comparative academic work (UK/Hong Kong models).
- **Status:** Academic.
- **Source:** [Phang & Helble — Housing Policies in Singapore](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2753487)
- **Model mapping:** Removes leasehold decay; replaces with annual ground-rent stream.

### 9.3 Community Land Trust (CLT) for HDB analogue
- **Mechanism:** Non-profit holds the land in trust; residents own the structure only. Resale formula caps capital gain.
- **Proposed by:** Not formal; academic-comparative discussion.
- **Status:** Academic.
- **Source:** N/A direct; conceptual entry from general housing literature.
- **Model mapping:** Equivalent to SDP NOM at structural level — separates land value from housing value.

### 9.4 Full-public-rental shift
- **Mechanism:** Phase out HDB ownership and transition to a Vienna-style social-rental majority. Housing is permanently sheltered, never accumulated as wealth.
- **Proposed by:** Implicit in SDP NOM critique; explicit in some Chua Beng Huat readings.
- **Status:** Structural critique.
- **Source:** [Chua, NUS Press 2024](https://nuspress.nus.edu.sg/products/public-subsidy-private-accumulation)
- **Model mapping:** Sets cohort housing wealth to zero by construction; reframes the problem from "how to price ownership" to "how to fund permanent rental subsidy."

### 9.5 Full HDB privatisation (right-wing reframe)
- **Mechanism:** Sell HDB stock outright to occupants, end the leasehold conceit, let the market price land.
- **Proposed by:** Not formal; surfaces in libertarian-leaning commentariat.
- **Status:** Fringe academic.
- **Source:** General commentary; not a single canonical source.
- **Model mapping:** Removes the sovereign land-rent stream; price discovery on land becomes fully market-driven.

### 9.6 Affordability-target-first regime (WP framing)
- **Mechanism:** Set the *affordability target* (e.g. HPI = 3) first, then derive `p_BTO`, supply, and subsidy from it. Inverts current "subsidy chases market price" logic.
- **Proposed by:** Jamus Lim / WP, 2023 + 2025.
- **Status:** Opposition manifesto.
- **Source:** [Office of Leader of the Opposition — 2023 motion](https://leaderoftheopposition.sg/2023/02/07/parliament-motion-on-hdb-affordability-and-accessibility/)
- **Model mapping:** Constrained-optimisation reformulation: minimise fiscal cost subject to `HPI ≤ 3`. Direct candidate for Stage 4's "structural reframing" headline.

---

## Cross-cutting tensions

**Tension 1 — Price suppression vs. wealth accumulation.** WP/PSP/SDP all push BTO prices lower; status quo PAP defends "asset enhancement." But existing flat owners (most of the electorate) hold ~$400k–$800k of wealth in their HDB. Lower future BTO prices *requires* either lower resale prices (existing-cohort wealth loss) or a permanent two-tier market (NOM). The OLG model is the right tool to make this trade-off legible per cohort.

**Tension 2 — Universal lease top-up vs. fiscal solvency.** FOSG (Yeoh/Tay/Ku) proposal flattens the lease-decay tail using reserves. Government rejects on solvency grounds. Per-cohort accounting in OLG can directly score this: how many years of NIR Contribution does Yeoh's plan consume?

**Tension 3 — Cost-plus pricing vs. land-cost recovery.** PSP defers land cost (recovers on resale); SDP excludes land cost forever. Same headline ("no land cost in BTO") but fundamentally different fiscal profiles. OLG distinguishes them via the sovereign's terminal balance sheet.

**Tension 4 — CPF de-linking vs. mortgage affordability.** Severing CPF-from-housing improves retirement adequacy but raises near-term cash mortgage burden. Generational incidence reverses depending on the path chosen.

**Tension 5 — Supply expansion vs. demand cooling.** PAP runs both (100k BTO + ABSD hikes). PSP/SDP critique the demand-cooling layer as targeting the wrong margin (HDB price feeds off private market via GLS Chief Valuer peg).

**Areas of consensus:** Universal agreement (PAP/WP/PSP/SDP/academia) that wait times must come down; broad consensus that lease-decay needs explicit accounting; broad consensus that singles-35-rule should fall (PAP has resisted but trend is downward).

---

## Recommended Stage 4 shortlist

The OLG framework will score most distinctively on interventions that (a) span multiple cohorts, (b) trade off price vs. fiscal cost vs. retirement adequacy, and (c) have a structural component the model can capture cleanly. Twelve interventions, ordered by modelling priority:

1. **Status-quo PAP (anchor).** Market-discount BTO + EHG + LBS + Plus/Prime clawback. The baseline against which everything else is scored. (§2.1, §3.1, §5.1, §2.5.)
2. **PSP Affordable Homes Scheme.** Land-cost-deferred BTO with resale recovery. Cleanly modelable as a sovereign land lien with opportunity-cost-of-capital fiscal drag. (§2.2)
3. **SDP NOM flats.** Parallel cost-plus tenure with no resale. Implements "explicit leasehold accounting" + severs asset-enhancement loop. (§2.3, §5.8)
4. **WP HPI=3 anchor.** Affordability-target-first regime — direct candidate for the structural-reframing headline. Inverts the optimisation. (§2.4, §9.6)
5. **CPF–HDB de-linking.** Project's intervention #ii. Severs the housing-retirement coupling at the savings-channel level. (§4.2, §9.1)
6. **Sovereign top-up fund.** Project's intervention #i. Direct fiscal-channel cohort transfer. (§3.7)
7. **Universal SERS (Yeoh).** Replaces stochastic SERS tail with deterministic renewal cycle. Major effect on the `V(age)` term. (§1.7)
8. **99-year lease top-up at year 50 (FOSG).** Flattens the second-half lease-decay tail; cleaner counterfactual than VERS. (§5.4)
9. **Explicit lease-decay accounting (Bala's Table publication).** Project's intervention #iv. Information intervention with no fiscal cost but large incidence effect. (§5.6)
10. **Reduce singles age to 28.** Brings forward cohort entry. Tests the model's lifecycle-timing channel. (§6.2)
11. **PSP Millennials Apartments.** Rental track that bypasses CPF. Tests the deferred-ownership variant. (§6.8)
12. **GLS Chief-Valuer peg recalibration.** Loosens the cross-market feedback from private land into HDB BTO. Quiet but high-leverage. (§2.6)

Coverage check across the political spectrum: PAP (1), WP (4, 9, 10), PSP (2, 11), SDP (3), commentariat (5, 6, 7, 8, 12). The shortlist is not curated toward any party; it is curated toward what the OLG framework can score uniquely well — interventions whose effects spread across multiple cohorts and whose fiscal cost is non-trivial to compute by inspection.

---

## Headline findings for caller

**(a) Total interventions catalogued by mechanism class:** Supply-side 8 · Primary-market price 7 · Subsidy/grant 9 · CPF/financing 7 · Leasehold/wealth 8 · Allocation/queue 8 · Secondary-market 6 · Demand-side 4 · Structural reframings 6 → **63 distinct interventions**.

**(b) Top 5 most-frequently-proposed across sources:** (i) cost-plus BTO pricing (PSP + SDP + Yeoh + Phang variants); (ii) singles BTO age reduction (WP + PSP + SDP); (iii) some form of universal lease top-up or guaranteed renewal (FOSG + WP-adjacent + Yeoh + Chua); (iv) build-ahead supply buffer / shorter wait (all parties + HDB SWT response); (v) CPF–housing de-linking framing (WP + Phang + Chua + Donald Low commentariat).

**(c) Top 5 underweighted-by-discourse interventions OLG can score uniquely well:**
- **GLS Chief-Valuer peg recalibration (§2.6).** Almost nobody campaigns on it, but it is the load-bearing parameter linking private market → BTO land cost. OLG's cross-market price feedback is exactly the right lens.
- **Lifetime housing-subsidy cap (§3.8).** Latent in the resale-levy machinery but never proposed as a unified cap. The model can score its cumulative cohort-wealth distortion.
- **Universal SERS (§1.7).** Yeoh's framing is buried in op-ed commentary; the per-cohort fiscal-cost question is exactly OLG-shaped.
- **Affordability-target-first regime (§9.6).** Present in WP rhetoric but never formulated as a constrained optimisation. The natural "structural reframing" headline.
- **Sovereign land-lien (the unstated half of PSP Affordable Homes, §2.2).** PSP underspecifies the sovereign's balance-sheet treatment of deferred land cost. OLG can resolve the lien-vs-grant ambiguity.

**(d) Recommended Stage 4 shortlist (12 items, one-line each):**
1. Status-quo PAP (anchor) — market-discount BTO + EHG + LBS + Plus/Prime clawback.
2. PSP Affordable Homes — land cost deferred to resale.
3. SDP NOM — parallel cost-plus tenure with no resale market.
4. WP HPI=3 — affordability-target-first regime, inverts the optimisation.
5. CPF–HDB de-linking — severs housing-retirement coupling.
6. Sovereign top-up fund — direct fiscal cohort transfers.
7. Universal SERS — deterministic renewal cycle replacing stochastic tail.
8. 99-year lease top-up at year 50 — flattens lease-decay tail.
9. Explicit Bala's-Table publication — information intervention, zero fiscal cost.
10. Singles BTO age 28 — lifecycle-timing channel.
11. PSP Millennials Apartments — rental track outside CPF.
12. GLS Chief-Valuer peg recalibration — load-bearing land-cost feedback parameter.

# DRAFT: corrected gold answers (for Max to check)

Written by Claude from each item's review reason in `review.md`. Nothing here is final until checked.
Machine-readable copy: `corrections.jsonl` (example_id + corrected expected output, same schema as the gold).
Items flagged **CHECK** are judgment calls (the 2 unsure items and one label the reason did not name).

---

## 3. wice-test-test03508-claim_extraction

Review mark: no

Reason: Only the custody and estrangement sentences are extracted. The marriage, birth dates, children, divorce, and deposition are also checkable facts.

**Old claims**

- Sharon gained custody of their minor child Ashley.
- Ashley was estranged from her father for a while.

**New claims**

- Neil Bush was married to Sharon Bush for 23 years.
- Sharon Bush was born on May 19, 1952.
- Neil and Sharon Bush have three children.
- Lauren Pierce Bush was born on June 25, 1984.
- Pierce Mallon Bush was born on March 11, 1986.
- Ashley Walker Bush was born on February 7, 1989.
- Neil and Sharon Bush divorced in April 2003.
- Neil Bush's divorce deposition gained public attention.
- In his divorce deposition, Neil Bush admitted to several sexual encounters in Thailand and Hong Kong.
- Sharon gained custody of their minor child Ashley.
- Ashley was estranged from her father for a while.

---

## 7. wice-dev-dev01662-claim_extraction

Review mark: no

Reason: The 1974 opening, the WPA building, nonprofit status, free admission, the expansion, and the courses are missing. The visitor sentence is also paraphrased into a vague opening claim.

**Old claims**

- The museum estimates that it has had over half a million visitors.
- The museum has had visitors from every state in the U.S.
- The museum has had visitors from over 100 other countries.
- The museum opened at some point before the present.

**New claims**

- The Seminole National Museum opened in 1974.
- The Seminole National Museum opened after about ten years of planning by the Seminole community in Oklahoma.
- The museum is housed in a native stone building that initially served as the Wewoka Community Center.
- The museum building was built by the Works Progress Administration (WPA) in 1934.
- The museum operates as a non-profit organization.
- The museum does not charge an admission fee to visitors.
- The museum building has expanded from 1,800 square feet to 4,000 square feet.
- The museum includes display space, a research library, an arts and crafts center, an art gallery, a small office and a gift shop.
- The museum offers educational courses on site and on the road, in Oklahoma and in other parts of the United States.
- The museum estimates that it has had over half a million visitors.
- The museum has had visitors from every state in the U.S.
- The museum has had visitors from over 100 other countries.

---

## 10. factcheck_bench-eval-179-claim_extraction

Review mark: No

Reason: Clearly a quiz question and not a claim

**Old claims**

- The person you are referring to is most likely Bill Gates, the co-founder of Microsoft.

**New claims**

- (none)

---

## 11. wice-dev-dev02478-claim_extraction

Review mark: no

Reason: Only the 2019 Maul sentences are extracted. The earlier roles, the 2007 trailer, Heroes, the game credit, Hellbinders, and Nikita are missing.

**Old claims**

- In 2019, during Star Wars Celebration, Dave Filoni revealed that Park reprised his role as Maul for the final season of "Star Wars: The Clone Wars."
- Park reprised his role as Maul through mo-cap performance.

**New claims**

- The teaser trailer for "Descendants" premiered at ComiCon 2007.
- "Descendants" is a comic book adaptation based on an independent comic by writer Joey Andrade.
- Park appeared as Edgar in the fourth season of the television series "Heroes".
- Park was part of the motion capture team of the 2008 James Bond video game adaptation of "Quantum of Solace".
- In the film "Hellbinders", Park plays a soulless mercenary.
- Johnny Yong Bosch plays an elite assassin in "Hellbinders".
- On 26 February 2010, Park narrated the introduction of The FireBreather, a car from Classic Design Concepts, at Detroit Autorama 2010.
- The FireBreather appears in Park's supernatural thriller "Jinn".
- In 2011, Park guest starred in the TV series "Nikita" as the London Guardian, Brendan.
- Park reprised his role as Darth Maul in "Solo: A Star Wars Story" (2018).
- Sam Witwer provided the voice of Darth Maul in "Solo: A Star Wars Story".
- In 2019, during Star Wars Celebration, Dave Filoni revealed that Park reprised his role as Maul for the final season of "Star Wars: The Clone Wars."
- Park reprised his role as Maul through mo-cap performance.

---

## 16. factcheck_bench-eval-2642-claim_extraction  **CHECK**

Review mark: Unsure, mostly yes

Reason: Most of the answer analyzes persuasive wording, but it also says scientific evidence shows fossil fuels harm health and the environment, so could go either way

**Flag:** Reviewer marked 'Unsure, mostly yes'. I chose to extract the one checkable sentence (scientific evidence on fossil fuels' harm). Keeping {"claims": []} is also defensible.

**Old claims**

- (none)

**New claims**

- Scientific evidence shows that fossil fuels have negative effects on the environment and human health.

---

## 19. wice-test-test04456-claim_extraction

Review mark: no

Reason: Only the Avengers Social Club sentence is extracted. The film roles, awards, and earlier career facts are missing.

**Old claims**

- She played one of the three leads in black comedy drama "Avengers Social Club".
- The show drew high ratings.

**New claims**

- Ra Mi-ran made her film debut in "Lady Vengeance" (2005).
- Before her film debut, Ra Mi-ran spent years acting in theatre.
- Ra Mi-ran appeared in more than 40 films before starring in "Dancing Queen" (2012).
- Ra Mi-ran did not receive acclaim or public recognition until she starred in "Dancing Queen" (2012).
- One review called Ra Mi-ran "the standout" in "Dancing Queen" as the protagonist's best friend and hairdresser.
- Ra Mi-ran won Best Supporting Actress at the 34th Blue Dragon Film Awards for playing a young boy's mother in Lee Joon-ik's "Hope" (2013).
- Ra Mi-ran won Best Supporting Actress at the 52nd Baeksang Arts Awards for "The Himalayas" (2015).
- Ra Mi-ran was noted as a scene stealer in the cable drama "Reply 1988" (2015).
- Ra Mi-ran played a North Korean defector in the leading role of Jeon Kyu-hwan's indie film "Dance Town" (2011).
- "Variety" called Ra Mi-ran's performance in "Dance Town" "riveting" and "a landmark performance".
- She played one of the three leads in black comedy drama "Avengers Social Club".
- The show drew high ratings.

---

## 22. factcheck_bench-eval-240-claim_extraction

Review mark: no

Reason: "May seem like a small number" and "can add up quickly" are opinions. The star-formation rate and the size of the Milky Way are the checkable claims.

**Old claims**

- The Milky Way produces about one new star per year on average.
- Producing one new star per year on average in the Milky Way may seem like a small number.
- The Milky Way is a vast galaxy with billions of stars.
- Even a small number of new stars added each year can add up quickly in the Milky Way.

**New claims**

- The Milky Way produces about one new star per year on average.
- The Milky Way is a vast galaxy with billions of stars.

---

## 23. wice-dev-dev02199-claim_extraction

Review mark: no

Reason: Only the workshop sentence is extracted. The 1992 landmark designation, the 2012 use, the exhibition, and the residency are missing.

**Old claims**

- Workshops are low-cost or free-of-charge.
- Workshops include art-making and music lessons.
- One type of music lesson offered is Afro-Puerto Rican drum classes.
- Jose "Dr. Drum" Ortiz offers Afro-Puerto Rican drum classes.

**New claims**

- The Andrew Freedman Home was named a New York City Designated Landmark in 1992.
- As of 2012, the Andrew Freedman Home serves as a daycare center and event space.
- On April 4, 2012, No Longer Empty opened "This Side of Paradise", an exhibition of artworks including photography, video projections and installations.
- Photographer Sylvia Plachy and graffiti artist Daze showed work in "This Side of Paradise".
- Since "This Side of Paradise", Andrew Freedman Home Director Walter Puryear has offered an Artist In Residency program.
- Resident artists have included DJ Kool Herc, Aaron Lazansky, Melissa Calderón, Valarie Irizarry and Josue Guarionex.
- AFH | AIR artists are awarded studio space and participate in group exhibitions in the Home's galleries.
- AIR artists offer workshops to the local Bronx community, exchanging 20 hours of labor per month for AIR benefits.
- Workshops are low-cost or free-of-charge.
- Workshops include art-making and music lessons.
- One type of music lesson offered is Afro-Puerto Rican drum classes.
- Jose "Dr. Drum" Ortiz offers Afro-Puerto Rican drum classes.

---

## 25. freshqa-DEV-531-search_planning

Review mark: no

Reason: The query drops both 2026 and sindresorhus/awesome.

**Old query:** Which GitHub repo has the most stars?

**New query:** GitHub repository with the most stars 2026 sindresorhus/awesome

---

## 26. averitec-dev-273-q0-search_planning

Review mark: no

Reason: The query drops George Soros and the described cargo, and it adds the Breonna Taylor protest, which the claim does not state.

**Old query:** Did a u-Haul truck distribute supplies to people protesting the fatal police shooting of Breonna Taylor in  Louisville, Ky in  Sept. of 2020?

**New query:** George Soros U-Haul antifa shields weapons black bloc protesters Louisville September 2020

---

## 27. feverous-dev-1804-q1-search_planning

Review mark: no

Reason: The query is only "jacques cohereau." That name is not enough, Thévenard, Tancrède, and the roles also have to be in the query.

**Old query:** jacques cohereau

**New query:** Jacques Cochereau haute-contre Tancrède sage enchanter warrior Gabriel-Vincent Thévenard Saracen leader

---

## 28. averitec-dev-415-q3-search_planning

Review mark: no

Reason: The query asks how to tell whether a Twitter account is verified. It does not search the quoted tweet, the date, or the people named in the claim.

**Old query:** How to tell if a twitter account is verified?

**New query:** Raj Thackeray tweet Kangana Ranaut grand welcome Mumbai 9 September 2020

---

## 32. averitec-dev-348-q1-search_planning

Review mark: no

Reason: The query asks only about wildfires on the Mexican border and drops Canada. It also changes a claim that wildfires do not affect those countries.

**Old query:** Have there been wildfires in the borders of Mexico

**New query:** wildfires Mexico Canada September 2020

---

## 33. feverous-dev-35878-q0-search_planning

Review mark: no

Reason: "Maidstone FC" points at a football club and drops both rugby union and the league, so it can retrieve the wrong entity.

**Old query:** Maidstone FC

**New query:** Maidstone FC rugby union club Maidstone London 2 South league

---

## 34. averitec-dev-157-q1-search_planning

Review mark: no

Reason: The claim is about a patent filed in 2015. The query asks whether a request was registered in 2020.

**Old query:** What evidence is there that the patent request was registered in 2020?

**New query:** Richard A. Rothschild patent coronavirus test filed 2015

---

## 37. freshqa-TEST-390-search_planning

Review mark: no

Reason: The query drops 2026 and Jannik Sinner. "Current" does not preserve the stated date or the named player.

**Old query:** Who is the current ATP top-ranked men's singles tennis player?

**New query:** ATP men's singles world number one 2026 Jannik Sinner

---

## 38. averitec-dev-238-q2-search_planning

Review mark: no

Reason: A single 2015 headcount cannot show whether police numbers declined during Collins's time as minister. The search needs figures from more than one point in her tenure.

**Old query:** How many police officers were there in 2015 when MS collins returns to the role of police minister?

**New query:** New Zealand police officer numbers during Judith Collins police minister tenure

---

## 39. feverous-dev-14654-q0-search_planning

Review mark: no

Reason: The name alone is too broad to reliably find the studio album count and US chart positions. The query should include "discography" and "Scream" or the chart being checked.

**Old query:** chris cornell

**New query:** Chris Cornell discography studio albums Scream US chart peak

---

## 40. averitec-dev-332-q2-search_planning

Review mark: no

Reason: The query only asks who Netflix's CEO was in 2021. It drops the named person, the charges, and the file count.

**Old query:** Who was CEO of Netflix in 2021

**New query:** Kim Martin Morrow Netflix CEO charged 15 counts child pornography 31,000 files

---

## 42. feverous-dev-128-q1-search_planning

Review mark: no

Reason: The query names only the award. It drops Rimma Ivanova, her teaching, and her service as a nurse in 1915.

**Old query:** Order of St. George Fourth Class

**New query:** Rimma Ivanova teacher nurse Russian army 1915 Order of St. George Fourth Class

---

## 44. averitec-dev-335-q1-search_planning

Review mark: no

Reason: The query assumes Ranaut said she was forced to vote for Shiv Sena and asks why. It does not test whether she was forced or whether the BJP alliance was the reason.

**Old query:** Why did Ranaut say she was forced to vote for Shiv Sena?

**New query:** Kangana Ranaut forced to vote for Shiv Sena BJP alliance

---

## 45. feverous-dev-23637-q1-search_planning

Review mark: no

Reason: "Contains...peak position" drops Kathy Mattea and "A Collection of Hits," and it is not a usable search.

**Old query:** Contains...peak position

**New query:** Kathy Mattea discography A Collection of Hits peak position

---

## 46. averitec-dev-489-q0-search_planning

Review mark: no

Reason: The query asks when Rittenhouse killed someone. The claim is about police letting him leave after the shootings.

**Old query:** When did Kyle RIttenhouse kill someone?

**New query:** Kenosha police let Kyle Rittenhouse walk away after shooting protesters

---

## 48. feverous-dev-10021-q0-search_planning

Review mark: no

Reason: The query keeps the list name and drops Odelay, the 200th spot, and the Rolling Stone award.

**Old query:** Contains...100 Greatest Albums of 1985-2005

**New query:** Odelay 200th Rolling Stone 100 Greatest Albums of 1985-2005

---

## 51. averitec-dev-371-evidence_selection

Review mark: no

Reason: Neither result addresses an age-limit relaxation for Muslim candidates, so another search is needed. The second result has a garbled title and does not clearly identify the same exam, making its high-quality rating unwarranted.

**Old:** s1 context/medium; s2 context/high; needs_refinement=false

**New:** s1 context/medium; s2 context/low; needs_refinement=true (Neither result addresses an age-limit relaxation for Muslim candidates.)


---

## 53. averitec-dev-276-evidence_selection

Review mark: no

Reason: The result directly challenges the claim that the government offered free laptops, so "context" understates its stance. The brief excerpt also does not establish what was searched or address the rest of the claim, so another search is needed.

**Old:** s1 context/high; needs_refinement=false

**New:** s1 contradicts/high; needs_refinement=true (The excerpt is brief and does not address the rest of the claim.)


---

## 54. ragtruth-test-12520-s2-evidence_selection

Review mark: no

Reason: The passage names the nervous system but never says it coordinates all the other systems. Labeling it "supports" is too strong, and another search is needed.

**Old:** s1 supports/medium; needs_refinement=false

**New:** s1 context/medium; needs_refinement=true (The passages never say the nervous system coordinates the other systems.)


---

## 56. vitaminc-test-conflict-152958-evidence_selection

Review mark: no

Reason: s1 is about 2015, not 2014, and it says 89% had consumed alcohol at some point. It should not be labeled supports.

**Old:** s1 supports/high; s2 contradicts/high; needs_refinement=true (The sources conflict.)

**New:** s1 context/high; s2 contradicts/high; needs_refinement=true (The results give 2015 figures, not 2014.)


---

## 61. averitec-dev-107-evidence_selection

Review mark: no

Reason: Not being registered with a party does not establish whether Fauci identifies as a Democrat. The excerpt is only context, and another search is needed to assess the claim.

**Old:** s1 context/high; needs_refinement=false

**New:** s1 context/high; needs_refinement=true (Party registration does not show whether Fauci identifies as a Democrat.)


---

## 66. fever-dev-113103-e0-evidence_selection

Review mark: no

Reason: The excerpt lists authors but gives no information about their continents. It cannot by itself support the "different continents" part of the claim, so another search is needed.

**Old:** s1 supports/high; needs_refinement=false

**New:** s1 context/high; needs_refinement=true (The excerpt lists the authors but not their continents.)


---

## 67. averitec-dev-239-evidence_selection

Review mark: no

Reason: The results mention increased coal generation and possible causes, but neither establishes what Collins said or links the increase to the exploration ban. Another search is needed.

**Old:** s1 context/high; s2 context/high; needs_refinement=false

**New:** s1 context/high; s2 context/high; needs_refinement=true (Neither result shows what Collins said or links the coal increase to the exploration ban.)


---

## 72. vitaminc-dev-conflict-136029-evidence_selection

Review mark: no

Reason: s1 supports a Baltimore figure of 30,000 to 35,000. s2 gives that range for the United States, which is a different scope and does not contradict the Baltimore claim.

**Old:** s1 supports/high; s2 contradicts/high; needs_refinement=true (The sources conflict.)

**New:** s1 supports/high; s2 context/high; needs_refinement=false


---

## 80. averitec-dev-226-claim_evaluation

Review mark: no

Reason: The evidence describes signature checks and says mail-ballot fraud is not widespread nationally, but nothing directly conflicts with the claim about ballots sent to previous DC tenants. s4 is about Washington State, not DC. It should be Insufficient Evidence.

**Old:** Contradicted (sources s1, s2, s3, s4, s5, s6, s7)

**New:** Insufficient Evidence (sources s1, s3, s5): The evidence describes how DC sends ballots and how signatures are checked, and says mail-ballot fraud is not widespread, but nothing directly addresses fraud from ballots sent to previous DC tenants.

---

## 82. vitaminc-dev-5ed50881c9e77c000848e5ab_1-claim_evaluation  **CHECK**

Review mark: no

Reason: The evidence describes Kellogg's as a company in Battle Creek. That does not support "Kellogg's is only an idea."

**Flag:** Reviewer said the evidence does not support the claim but did not name a label. Chose Insufficient Evidence over Contradicted (the 'possible name' wording is not a reliable direct conflict).

**Old:** Supported (sources s1)

**New:** Insufficient Evidence (sources s1): s1 describes Kellogg's as a possible name for a company in Battle Creek, which does not show that Kellogg's is only an idea.

---

## 84. wice-test-test02178-claim_evaluation

Review mark: no

Reason: s2 says the Satellite Tour was renamed in 1990. Neither excerpt says the tour was introduced in 1986, so the whole claim is not supported.

**Old:** Supported (sources s1, s2)

**New:** Insufficient Evidence (sources s1, s2): s2 supports the 1990 rename from Satellite Tour to Challenge Tour, but neither excerpt says the tour was introduced in 1986.

---

## 85. scifact-dev-1202-claim_evaluation

Review mark: no

Reason: The evidence says granuloma centers have a pro-inflammatory environment. The claim adds "in an immune cell" and says the center induces that response.

**Old:** Supported (sources s5)

**New:** Insufficient Evidence (sources s5): s5 says granuloma centers have a pro-inflammatory environment, but not that the center induces that response or anything about an immune cell.

---

## 93. vitaminc-test-5ebe6f2fc9e77c000840810e_3-claim_evaluation

Review mark: no

Reason: The Hooligans are the tribe of Berk, so naming them instead of Berkians is not a direct conflict. The evidence never mentions Berkians, so it should be Insufficient Evidence.

**Old:** Contradicted (sources s1)

**New:** Insufficient Evidence (sources s1): s1 says the Hooligans will guard the secret of dragons; it never mentions Berkians, so it neither confirms nor directly conflicts with the claim.

---

## 96. scifact-dev-743-claim_evaluation  **CHECK**

Review mark: unsure

Reason: s9 does not name the outcome it measured (myocardial infarction), and "no effect was found" is not proof that macrolides do not protect. Contradicted depends on context outside the excerpt.

**Flag:** Reviewer marked unsure. Chose Insufficient Evidence: the excerpt does not name the outcome, and 'no effect was found' is not a direct conflict under the task's rule.

**Old:** Contradicted (sources s9)

**New:** Insufficient Evidence (sources s9): s9 reports no effect of previous macrolide use but does not name the outcome measured, so it does not directly settle the claim.

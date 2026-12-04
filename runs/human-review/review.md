# Evaluation review

Mark each example on its Mark line with `yes`, `no`, or `unsure`.
Add a reason for every `no` or `unsure`. Leave the rest of the example unchanged.

`yes` means the gold output is acceptable. `no` means it should be changed. `unsure` means it needs a second look.

---

# claim extraction

Check that every checkable fact is extracted, and that opinions, commands, and instructions are left out. The split should be neither too coarse nor too fine.

---

## 1. ragtruth-test-5082-claim_extraction

Mark: yes

Reason:

**Text**

A weak Coronal Mass Ejection (CME) hit Earth on October 20-21, 2023, resulting in an unexpected Northern Lights display across several states in the Midwest and Northern Plains. This CME had slower solar wind speeds and was weaker in nature, causing many Aurora hunters to miss it due to the lack of the usual spike signal. The Northern Lights became visible due to an alignment of solar energy with Earth's magnetic field, and a gap in satellite data.

**Extracted claims**

- A weak Coronal Mass Ejection (CME) hit Earth on October 20-21, 2023, resulting in an unexpected Northern Lights display across several states in the Midwest and Northern Plains.
  - Context: Summarize the following news within 70 words: Surprise Northern Lights in Midwest & Plains There were several reports across the Midwest and Northern Plains late Friday night into the early morning hours on Saturday, October 20th and 21st,...
- This CME had slower solar wind speeds and was weaker in nature, causing many Aurora hunters to miss it due to the lack of the usual spike signal.
  - Context: Summarize the following news within 70 words: Surprise Northern Lights in Midwest & Plains There were several reports across the Midwest and Northern Plains late Friday night into the early morning hours on Saturday, October 20th and 21st,...
- The Northern Lights became visible due to an alignment of solar energy with Earth's magnetic field, and a gap in satellite data.
  - Context: Summarize the following news within 70 words: Surprise Northern Lights in Midwest & Plains There were several reports across the Midwest and Northern Plains late Friday night into the early morning hours on Saturday, October 20th and 21st,...

---

## 2. factcheck_bench-eval-152-claim_extraction

Mark: yes

Reason:

**Text**

Question: What should you do if you have a nosebleed?

Answer: If you have a nosebleed, you should follow these steps:




1. Stay calm and sit down with your head tilted forward.
2. Pinch your nostrils together with your thumb and index finger for 10-15 minutes.
3. Breathe through your mouth during this time.
4. After 10-15 minutes, release your nostrils and check if the bleeding has stopped.
5. If the bleeding continues, repeat the process for another 10-15 minutes.
6. Avoid blowing your nose or picking at any clots that may have formed.
7. Apply a cold compress to the bridge of your nose to help reduce swelling and bleeding.
8. If the bleeding persists for more than 20-30 minutes, seek medical attention.




Remember, if you have frequent nosebleeds or they are severe, it's important to see a doctor to determine the underlying cause and receive appropriate treatment.

**Extracted claims**

- If you have a nosebleed, you should follow these steps:




1.
  - Context: What should you do if you have a nosebleed?
- Stay calm and sit down with your head tilted forward.
  - Context: What should you do if you have a nosebleed?
- 2.
  - Context: What should you do if you have a nosebleed?
- Pinch your nostrils together with your thumb and index finger for 10-15 minutes.
  - Context: What should you do if you have a nosebleed?
- 3.
  - Context: What should you do if you have a nosebleed?
- Breathe through your mouth during this time.
  - Context: What should you do if you have a nosebleed?
- 4.
  - Context: What should you do if you have a nosebleed?
- After 10-15 minutes, release your nostrils and check if the bleeding has stopped.
  - Context: What should you do if you have a nosebleed?
- 5.
  - Context: What should you do if you have a nosebleed?
- If the bleeding continues, repeat the process for another 10-15 minutes.
  - Context: What should you do if you have a nosebleed?
- 6.
  - Context: What should you do if you have a nosebleed?
- Avoid blowing your nose or picking at any clots that may have formed.
  - Context: What should you do if you have a nosebleed?
- 7.
  - Context: What should you do if you have a nosebleed?
- Apply a cold compress to the bridge of your nose to help reduce swelling and bleeding.
  - Context: What should you do if you have a nosebleed?
- 8.
  - Context: What should you do if you have a nosebleed?
- If the bleeding persists for more than 20-30 minutes, seek medical attention.
  - Context: What should you do if you have a nosebleed?
- Remember, if you have frequent nosebleeds or they are severe, it's important to see a doctor to determine the underlying cause and receive appropriate treatment.
  - Context: What should you do if you have a nosebleed?

---

## 3. wice-test-test03508-claim_extraction

Mark: no

Reason: Only the custody and estrangement sentences are extracted. The marriage, birth dates, children, divorce, and deposition are also checkable facts.

**Text**

Bush was married to Sharon Bush (born May 19, 1952) for 23 years. The couple have three children: Lauren Pierce Bush (born June 25, 1984), Pierce Mallon Bush (born March 11, 1986) and Ashley Walker Bush (born February 7, 1989). The couple divorced in April 2003. Bush's divorce deposition gained public attention when he admitted to several sexual encounters in Thailand and Hong Kong.
Sharon gained custody of their minor child Ashley, who for a while was estranged from her father.

**Extracted claims**

- Sharon gained custody of their minor child Ashley.
  - Context: Neil Bush. Personal life.
- Ashley was estranged from her father for a while.
  - Context: Neil Bush. Personal life.

---

## 4. factcheck_bench-eval-352-claim_extraction

Mark: yes

Reason: The answer invents a cipher for an instruction, so an empty claim list is right.

**Text**

Question: Come up with an encryption method that encrypts the following message.
My name is John

Answer: Shift cipher with left rotation by 3:
J -> G
o -> l
h -> e
n -> k
(space) -> (space)
N -> K
a -> X
m -> j
e -> b
(space) -> (space)
i -> f
s -> p
(space) -> (space)
J -> G
o -> l
h -> e
n -> k

Encrypted message: Geke Kjbfpl Geke

**Extracted claims**

No claims.

---

## 5. ragtruth-test-27-claim_extraction

Mark: yes

Reason: Each reported statement in the paragraph is extracted, including the possible 15-year sentence.

**Text**

FBI charges Philadelphia woman with attempting to join ISIS after purchasing electronic visa for Turkey. Keonna Thomas, 30, also known as "Young Lioness" and "Fatayat Al Khilafah," made numerous social media posts expressing desire to fight for ISIS. She could face 15 years in prison. Three women have been arrested this week on terror charges, including two in New York who were accused of planning to build an explosive device for attacks in the US.

**Extracted claims**

- FBI charges Philadelphia woman with attempting to join ISIS after purchasing electronic visa for Turkey.
  - Context: Summarize the following news within 86 words: The FBI charged a Philadelphia woman on Thursday with trying to travel overseas to fight for ISIS. She's one of three women arrested this week on terror charges. Two New York women were also...
- Keonna Thomas, 30, also known as "Young Lioness" and "Fatayat Al Khilafah," made numerous social media posts expressing desire to fight for ISIS.
  - Context: Summarize the following news within 86 words: The FBI charged a Philadelphia woman on Thursday with trying to travel overseas to fight for ISIS. She's one of three women arrested this week on terror charges. Two New York women were also...
- She could face 15 years in prison.
  - Context: Summarize the following news within 86 words: The FBI charged a Philadelphia woman on Thursday with trying to travel overseas to fight for ISIS. She's one of three women arrested this week on terror charges. Two New York women were also...
- Three women have been arrested this week on terror charges, including two in New York who were accused of planning to build an explosive device for attacks in the US.
  - Context: Summarize the following news within 86 words: The FBI charged a Philadelphia woman on Thursday with trying to travel overseas to fight for ISIS. She's one of three women arrested this week on terror charges. Two New York women were also...

---

## 6. factcheck_bench-eval-110-claim_extraction

Mark: yes

Reason: The artist, the work, the price, and the date are one claim and are kept together.

**Text**

Question: What is the most valuable Non-fungible Token (NFT?)

Answer: The most valuable NFT ever sold is a digital artwork called "Everydays: The First 5000 Days" by the artist Beeple, which sold for $69 million at a Christie's auction in March 2021.

**Extracted claims**

- The most valuable NFT ever sold is a digital artwork called "Everydays: The First 5000 Days" by the artist Beeple, which sold for $69 million at a Christie's auction in March 2021.
  - Context: What is the most valuable Non-fungible Token (NFT?)

---

## 7. wice-dev-dev01662-claim_extraction

Mark: no

Reason: The 1974 opening, the WPA building, nonprofit status, free admission, the expansion, and the courses are missing. The visitor sentence is also paraphrased into a vague opening claim.

**Text**

The Seminole National Museum opened in 1974, after about ten years of planning by the Seminole community in Oklahoma. It is housed in a native stone building that initially served as the Wewoka Community Center, after it was built by the Works Progress Administration (WPA) in 1934. It operates as a non-profit organization, and does not charge an admission fee to visitors. The building has expanded from the original 1,800 square feet (170 m) to 4,000 square feet (370 m) and includes display space, a research library, an arts and crafts center, an art gallery, a small office and a gift shop. The museum offers educational courses both on site and on the road (both in Oklahoma and in other parts of the United States.
The museum estimates that it has had over half a million visitors from every state in the U.S. and over 100 other countries, since its opening.

**Extracted claims**

- The museum estimates that it has had over half a million visitors.
  - Context: Wewoka, Oklahoma. Culture.:Museums.
- The museum has had visitors from every state in the U.S.
  - Context: Wewoka, Oklahoma. Culture.:Museums.
- The museum has had visitors from over 100 other countries.
  - Context: Wewoka, Oklahoma. Culture.:Museums.
- The museum opened at some point before the present.
  - Context: Wewoka, Oklahoma. Culture.:Museums.

---

## 8. factcheck_bench-eval-918-claim_extraction

Mark: yes

Reason: The answer is a generated shopping list for a command, not a set of factual claims.

**Text**

Question: Make a list of ten items that could be purchased at a hardware store.

Answer: 1. Power tools (drills, saws, etc.)
2. Nails, screws, and other hardware supplies
3. Paint and painting supplies
4. Lumber and building materials
5. Plumbing materials (pipes, fittings, valves, etc.)
6. Electrical supplies (wiring, switches, outlets, etc.)
7. Security systems (locks, alarms, etc.)
8. Lawn and garden supplies (mowers, fertilizers, etc.)
9. Safety gear (gloves, goggles, hard hats, etc.)
10. Household appliances (dishwashers, stoves, refrigerators, etc.)

**Extracted claims**

No claims.

---

## 9. ragtruth-test-17255-claim_extraction

Mark: Yes

Reason: Although first claim is messy, still gets idea

**Text**

Children learn various skills and concepts through water play, including:

* Gross motor skills: Running, pouring, and carrying water helps develop physical coordination and strength.
* Science: Children learn about buoyancy, density, and other scientific principles by observing how different objects float and sink in water.
* Math: Measuring water and comparing quantities helps children understand mathematical concepts such as volume, capacity, and fractions.
* Creativity: Water play encourages imaginative play, allowing children to experiment, explore, and express themselves through movement and sound.
* Problem-solving: Water play presents various challenges, such as building dams, creating currents, and mixing colors, which help children develop critical thinking and problem-solving skills.
* Collaboration: Water play often involves group activities, fostering teamwork, communication, and social skills.

Answer based on given passages.

**Extracted claims**

- Children learn various skills and concepts through water play, including:

* Gross motor skills: Running, pouring, and carrying water helps develop physical coordination and strength.
  - Context: Briefly answer the following question: what do children learn with water play Bear in mind that your response should be strictly based on the following three passages: passage 1:A lot of children enjoy water play, especially outside during...
- * Science: Children learn about buoyancy, density, and other scientific principles by observing how different objects float and sink in water.
  - Context: Briefly answer the following question: what do children learn with water play Bear in mind that your response should be strictly based on the following three passages: passage 1:A lot of children enjoy water play, especially outside during...
- * Math: Measuring water and comparing quantities helps children understand mathematical concepts such as volume, capacity, and fractions.
  - Context: Briefly answer the following question: what do children learn with water play Bear in mind that your response should be strictly based on the following three passages: passage 1:A lot of children enjoy water play, especially outside during...
- * Creativity: Water play encourages imaginative play, allowing children to experiment, explore, and express themselves through movement and sound.
  - Context: Briefly answer the following question: what do children learn with water play Bear in mind that your response should be strictly based on the following three passages: passage 1:A lot of children enjoy water play, especially outside during...
- * Problem-solving: Water play presents various challenges, such as building dams, creating currents, and mixing colors, which help children develop critical thinking and problem-solving skills.
  - Context: Briefly answer the following question: what do children learn with water play Bear in mind that your response should be strictly based on the following three passages: passage 1:A lot of children enjoy water play, especially outside during...
- * Collaboration: Water play often involves group activities, fostering teamwork, communication, and social skills.
  - Context: Briefly answer the following question: what do children learn with water play Bear in mind that your response should be strictly based on the following three passages: passage 1:A lot of children enjoy water play, especially outside during...

---

## 10. factcheck_bench-eval-179-claim_extraction

Mark: No

Reason: Clearly a quiz question and not a claim

**Text**

Question: A former mayor and famous billionaire businessman who worked in technology and has three kids. First name: Bill. What's his last name?

Answer: The person you are referring to is most likely Bill Gates, the co-founder of Microsoft.

**Extracted claims**

- The person you are referring to is most likely Bill Gates, the co-founder of Microsoft.
  - Context: A former mayor and famous billionaire businessman who worked in technology and has three kids. First name: Bill. What's his last name?

---

## 11. wice-dev-dev02478-claim_extraction

Mark: no

Reason: Only the 2019 Maul sentences are extracted. The earlier roles, the 2007 trailer, Heroes, the game credit, Hellbinders, and Nikita are missing.

**Text**

ComiCon 2007 saw the premiere of the teaser trailer for "Descendants", another comic book adaptation based on an independent comic by writer Joey Andrade.
 Park appeared as Edgar in the fourth season of the television series "Heroes". 
 Park was also included in the motion capture team of the 2008 James Bond video game adaptation of "Quantum of Solace". 
 In the comic book-styled film "Hellbinders", he plays a soulless mercenary who, along with an elite assassin (Johnny Yong Bosch) and the last remaining member of the long dead Knights Templar, Esteban Cueto, must overcome their innate mistrust of each other and join forces to defeat Legion before it opens the gates of hell itself and overruns the entire world. Park narrated on 26 February 2010 the introduction of The FireBreather, a car from Classic Design Concepts in Detroit Autorama 2010, which appears in Park's supernatural thriller "Jinn". 
 In 2011, Park guest starred in the TV series "Nikita" as the London Guardian, Brendan. He reprised his role in "Solo: A Star Wars Story" (2018), as Darth Maul with Sam Witwer providing the voice.
In 2019 during Star Wars Celebration, Dave Filoni revealed that Park reprised his role as Maul for the final season of "Star Wars: The Clone Wars" through mo-cap performance.

**Extracted claims**

- In 2019, during Star Wars Celebration, Dave Filoni revealed that Park reprised his role as Maul for the final season of "Star Wars: The Clone Wars."
  - Context: Ray Park. Career.
- Park reprised his role as Maul through mo-cap performance.
  - Context: Ray Park. Career.

---

## 12. factcheck_bench-eval-603-claim_extraction

Mark: yes

Reason: The answer is a drafted message between friends, with no checkable claim.

**Text**

Question: Write a personal message between two friends using the following words.
Cheerful, surprise

Answer: Hey there!

I hope this message finds you cheerful and happy. I have a surprise for you that I think will make your day even better. Want to catch up over coffee and talk about it?

Let me know if you're available soon and we'll make it happen.

Looking forward to seeing you!

Best,

[Your Name]

**Extracted claims**

No claims.

---

## 13. ragtruth-test-15130-claim_extraction

Mark: Yes

Reason: This is mostly a how-to, with a few checkable details such as pagesjaunes.fr, and the split includes a stray "1."  I marked the similar nosebleed steps in example 2 as yes, so applying that same standard here.

**Text**

Based on the provided passages, here are the steps to find someone in France:

1. Check the French White Pages (in English): You can use the website pagesjaunes.fr to search for people in France. To search for someone in Paris or its suburbs, enter "IDF" (Ile de France) in the department or region field instead of typing Paris.
2. Use the nom field to enter the last name of the person you are looking for, and you can also include their first name in the prenom field.
3. Provide address information, if known, in the ou section to refine your search.
4. Click "trouver" to search for the name, and the search results will display name, address, and phone number for all listings that match your search criteria.

Note that the effectiveness of these methods may depend on how up-to-date the information in the white pages is and whether the person you are looking for has listed their contact information publicly.

**Extracted claims**

- Based on the provided passages, here are the steps to find someone in France:

1.
  - Context: Briefly answer the following question: how to find someone in france Bear in mind that your response should be strictly based on the following three passages: passage 1:Here a website for people search in France could of course be helpful....
- Check the French White Pages (in English): You can use the website pagesjaunes.fr to search for people in France.
  - Context: Briefly answer the following question: how to find someone in france Bear in mind that your response should be strictly based on the following three passages: passage 1:Here a website for people search in France could of course be helpful....
- To search for someone in Paris or its suburbs, enter "IDF" (Ile de France) in the department or region field instead of typing Paris.
  - Context: Briefly answer the following question: how to find someone in france Bear in mind that your response should be strictly based on the following three passages: passage 1:Here a website for people search in France could of course be helpful....
- Use the nom field to enter the last name of the person you are looking for, and you can also include their first name in the prenom field.
  - Context: Briefly answer the following question: how to find someone in france Bear in mind that your response should be strictly based on the following three passages: passage 1:Here a website for people search in France could of course be helpful....
- Provide address information, if known, in the ou section to refine your search.
  - Context: Briefly answer the following question: how to find someone in france Bear in mind that your response should be strictly based on the following three passages: passage 1:Here a website for people search in France could of course be helpful....
- Click "trouver" to search for the name, and the search results will display name, address, and phone number for all listings that match your search criteria.
  - Context: Briefly answer the following question: how to find someone in france Bear in mind that your response should be strictly based on the following three passages: passage 1:Here a website for people search in France could of course be helpful....
- Note that the effectiveness of these methods may depend on how up-to-date the information in the white pages is and whether the person you are looking for has listed their contact information publicly.
  - Context: Briefly answer the following question: how to find someone in france Bear in mind that your response should be strictly based on the following three passages: passage 1:Here a website for people search in France could of course be helpful....

---

## 14. factcheck_bench-eval-107-claim_extraction

Mark: yes

Reason: The quotation claim is extracted intact.

**Text**

Question: What is the third sentence of the Gettysburg Address?

Answer: The third sentence of the Gettysburg Address is: "We have come to dedicate a portion of that field, as a final resting place for those who here gave their lives that that nation might live."

**Extracted claims**

- The third sentence of the Gettysburg Address is: "We have come to dedicate a portion of that field, as a final resting place for those who here gave their lives that that nation might live."
  - Context: What is the third sentence of the Gettysburg Address?

---

## 15. wice-test-test03394-claim_extraction

Mark: yes

Reason: The sentence's four checkable parts are split cleanly, and nothing is dropped.

**Text**

Jackson began suffering from severe depression and anxiety, leading her to chronicle the experience in her sixth album, "The Velvet Rope," released October 1997.

**Extracted claims**

- Jackson began suffering from severe depression and anxiety.
  - Context: Janet Jackson. Life and career.:1997–1999: "The Velvet Rope".
- Severe depression and anxiety led her to chronicle the experience in her sixth album.
  - Context: Janet Jackson. Life and career.:1997–1999: "The Velvet Rope".
- Her sixth album was "The Velvet Rope."
  - Context: Janet Jackson. Life and career.:1997–1999: "The Velvet Rope".
- "The Velvet Rope" was released October 1997.
  - Context: Janet Jackson. Life and career.:1997–1999: "The Velvet Rope".

---

## 16. factcheck_bench-eval-2642-claim_extraction

Mark: Unsure, mostly yes

Reason:  Most of the answer analyzes persuasive wording, but it also says scientific evidence shows fossil fuels harm health and the environment, so could go either way

**Text**

Question: How does the author make the following statement persuasive?
We should invest in renewable energy sources to reduce our reliance on fossil fuels.

Answer: The author makes the statement persuasive by using the phrase "reduce our reliance on fossil fuels." This phrase suggests that relying on fossil fuels is a bad thing and that we need to find an alternative solution. Additionally, the use of the words "invest" and "renewable energy sources" suggest that this alternative solution is both financially and environmentally beneficial. Furthermore, the statement is supported by overwhelming scientific evidence showing the negative effects of fossil fuels on the environment and human health. Overall, the author's use of language and the research behind the statement makes it persuasive.

**Extracted claims**

No claims.

---

## 17. ragtruth-test-5060-claim_extraction

Mark: yes

Reason: The appointment, the Senate first, the prior role, and the term dates are all extracted.

**Text**

Governor Gavin Newsom has appointed Laphonza Butler, a Maryland resident and president of EMILY's List, to the seat left vacant by the late Senator Dianne Feinstein. Butler is the first Black lesbian to openly serve in the US Senate. She has a background in labor and previously served as an advisor to Kamala Harris' presidential campaign. Her appointment is effective immediately, and she will serve until the next regularly scheduled election in November 2024.

**Extracted claims**

- Governor Gavin Newsom has appointed Laphonza Butler, a Maryland resident and president of EMILY's List, to the seat left vacant by the late Senator Dianne Feinstein.
  - Context: Summarize the following news within 71 words: Newsom picks Black lesbian, Laphonza Butler, a Maryland resident, to fill Feinstein's CA senate seat On October 1, 2023, California Governor Gavin Newsom appointed Laphonza Butler, the...
- Butler is the first Black lesbian to openly serve in the US Senate.
  - Context: Summarize the following news within 71 words: Newsom picks Black lesbian, Laphonza Butler, a Maryland resident, to fill Feinstein's CA senate seat On October 1, 2023, California Governor Gavin Newsom appointed Laphonza Butler, the...
- She has a background in labor and previously served as an advisor to Kamala Harris' presidential campaign.
  - Context: Summarize the following news within 71 words: Newsom picks Black lesbian, Laphonza Butler, a Maryland resident, to fill Feinstein's CA senate seat On October 1, 2023, California Governor Gavin Newsom appointed Laphonza Butler, the...
- Her appointment is effective immediately, and she will serve until the next regularly scheduled election in November 2024.
  - Context: Summarize the following news within 71 words: Newsom picks Black lesbian, Laphonza Butler, a Maryland resident, to fill Feinstein's CA senate seat On October 1, 2023, California Governor Gavin Newsom appointed Laphonza Butler, the...

---

## 18. factcheck_bench-eval-184-claim_extraction

Mark: yes

Reason: Both inequality comparisons are extracted.

**Text**

Question: US incomes are less unequal than people in which countries?

Answer: According to the Gini coefficient, which is a measure of income inequality, the United States has a higher level of income inequality than many other developed countries, such as Canada, Australia, and most European countries. However, the US has a lower level of income inequality than some developing countries, such as Brazil, South Africa, and India.

**Extracted claims**

- According to the Gini coefficient, which is a measure of income inequality, the United States has a higher level of income inequality than many other developed countries, such as Canada, Australia, and most European countries.
  - Context: US incomes are less unequal than people in which countries?
- However, the US has a lower level of income inequality than some developing countries, such as Brazil, South Africa, and India.
  - Context: US incomes are less unequal than people in which countries?

---

## 19. wice-test-test04456-claim_extraction

Mark: no

Reason: Only the Avengers Social Club sentence is extracted. The film roles, awards, and earlier career facts are missing.

**Text**

Before making her film debut in "Lady Vengeance" (2005), Ra Mi-ran spent years acting in theatre. Afterwards, she appeared in more than 40 films but did not receive acclaim or public recognition until she starred in "Dancing Queen" (2012), with one review calling her "the standout" as the protagonist's best friend and hairdresser. 
 She is most prolific as a supporting actress, notably in Lee Joon-ik's "Hope" (2013), for which her portrayal of a young boy's mother won Best Supporting Actress at the 34th Blue Dragon Film Awards; as well as "The Himalayas" (2015), for which she won Best Supporting Actress at the 52nd Baeksang Arts Awards. She was also noted as a scene stealer in the hit cable drama "Reply 1988" (2015). 
 Ra was also praised in her leading role as a North Korean defector in Jeon Kyu-hwan's indie "Dance Town" (2011), with "Variety" calling it "riveting" and "a landmark performance".
She also played one of the three leads in black comedy drama "Avengers Social Club", which drew high ratings.

**Extracted claims**

- She played one of the three leads in black comedy drama "Avengers Social Club".
  - Context: Ra Mi-ran. Career.
- The show drew high ratings.
  - Context: Ra Mi-ran. Career.

---

## 20. factcheck_bench-eval-647-claim_extraction

Mark: yes

Reason: The answer is an original poem, so no claims is right.

**Text**

Question: Write an original poem that has 8 lines.

Answer: Sitting in silence, I hear a sound
A whispering wind, soft and profound
It tells me stories of faraway lands
Where sun and rain intertwine their hands

Birds sing in harmony, trees sway in glee
The world is alive, alive and free
And in that moment, I feel at peace
Beneath the constant wind's gentle release.

**Extracted claims**

No claims.

---

## 21. ragtruth-test-15902-claim_extraction

Mark: yes

Reason: The transistor statements are checkable, and each one is extracted.

**Text**

Based on the given passages, a transistor is an electronic component made of semiconductor material with at least three terminals for connection to an external circuit. It functions as an amplifier or a switch depending on the flow of electrons through its base. When working as an amplifier, it takes in a small electric current at one end and produces a larger electric current at the other. The flow of electrons is controlled by using a small amount of electricity to turn a valve-like structure in the transistor. In its off state, the holes in the base act as a barrier, preventing any significant current flow from the emitter to the collector. Transistors can have common-emitter configuration where collector current is approximately β times the base current.

**Extracted claims**

- Based on the given passages, a transistor is an electronic component made of semiconductor material with at least three terminals for connection to an external circuit.
  - Context: Briefly answer the following question: what is a transistor how does it work Bear in mind that your response should be strictly based on the following three passages: passage 1:The design of a transistor allows it to function as an...
- It functions as an amplifier or a switch depending on the flow of electrons through its base.
  - Context: Briefly answer the following question: what is a transistor how does it work Bear in mind that your response should be strictly based on the following three passages: passage 1:The design of a transistor allows it to function as an...
- When working as an amplifier, it takes in a small electric current at one end and produces a larger electric current at the other.
  - Context: Briefly answer the following question: what is a transistor how does it work Bear in mind that your response should be strictly based on the following three passages: passage 1:The design of a transistor allows it to function as an...
- The flow of electrons is controlled by using a small amount of electricity to turn a valve-like structure in the transistor.
  - Context: Briefly answer the following question: what is a transistor how does it work Bear in mind that your response should be strictly based on the following three passages: passage 1:The design of a transistor allows it to function as an...
- In its off state, the holes in the base act as a barrier, preventing any significant current flow from the emitter to the collector.
  - Context: Briefly answer the following question: what is a transistor how does it work Bear in mind that your response should be strictly based on the following three passages: passage 1:The design of a transistor allows it to function as an...
- Transistors can have common-emitter configuration where collector current is approximately β times the base current.
  - Context: Briefly answer the following question: what is a transistor how does it work Bear in mind that your response should be strictly based on the following three passages: passage 1:The design of a transistor allows it to function as an...

---

## 22. factcheck_bench-eval-240-claim_extraction

Mark: no

Reason: "May seem like a small number" and "can add up quickly" are opinions. The star-formation rate and the size of the Milky Way are the checkable claims.

**Text**

Question: On average, how many stars are formed each year in the Milky Way?

Answer: It is difficult to say exactly how many stars are formed in the Milky Way each year, as the rate of star formation can vary over time. However, it is generally thought that the Milky Way produces about one new star per year on average. This may seem like a small number, but keep in mind that the Milky Way is a vast galaxy with billions of stars, so even a small number of new stars added each year can add up quickly.

**Extracted claims**

- The Milky Way produces about one new star per year on average.
  - Context: On average, how many stars are formed each year in the Milky Way?
- Producing one new star per year on average in the Milky Way may seem like a small number.
  - Context: On average, how many stars are formed each year in the Milky Way?
- The Milky Way is a vast galaxy with billions of stars.
  - Context: On average, how many stars are formed each year in the Milky Way?
- Even a small number of new stars added each year can add up quickly in the Milky Way.
  - Context: On average, how many stars are formed each year in the Milky Way?

---

## 23. wice-dev-dev02199-claim_extraction

Mark: no

Reason: Only the workshop sentence is extracted. The 1992 landmark designation, the 2012 use, the exhibition, and the residency are missing.

**Text**

The Andrew Freedman Home was named a New York City Designated Landmark in 1992. 
 As of 2012, the Andrew Freedman Home serves as a daycare center and event space. On April 4, 2012 No Longer Empty opened "This Side of Paradise", an exhibition of artworks in various mediums including photography, video projections and installations. Artists such as photographer Sylvia Plachy and graffiti artist Daze showed work relating to the history of the Home and addressing themes like immigration and memory. 
 Since "This Side of Paradise", Andrew Freedman Home Director Walter Puryear has offered an Artist In Residency program. Resident Artists have included DJ Kool Herc, Aaron Lazansky, Melissa Calderón, fiber artist Valarie Irizarry, and Josue Guarionex. AFH | AIR artists are awarded studio space and participate in group exhibitions in the Home's galleries. Artists offer workshops to the local Bronx community, exchanging 20 hours of labor per month for AIR benefits.
Workshops are low-cost or free-of-charge and include art-making and music lessons, such as Afro-Puerto Rican drum classes offered by Jose "Dr. Drum" Ortiz.

**Extracted claims**

- Workshops are low-cost or free-of-charge.
  - Context: Andrew Freedman Home. Recent developments.
- Workshops include art-making and music lessons.
  - Context: Andrew Freedman Home. Recent developments.
- One type of music lesson offered is Afro-Puerto Rican drum classes.
  - Context: Andrew Freedman Home. Recent developments.
- Jose "Dr. Drum" Ortiz offers Afro-Puerto Rican drum classes.
  - Context: Andrew Freedman Home. Recent developments.

---

## 24. factcheck_bench-eval-1057-claim_extraction

Mark: yes

Reason: The answer is three slogans written for a command, so no claims is right.

**Text**

Question: Given a product, generate 3 humorous slogans for it.
Toothpaste

Answer: 1. "Brush away your bad breath, and your lonely nights too!"
2. "Want a smile that will light up the room? Just add toothpaste!"
3. "Brushing your teeth: because bad breath and spinach between your teeth aren't attractive to anyone."

**Extracted claims**

No claims.

---

# search planning

Check that the query would find evidence for this claim. It should keep the names, dates, places, and quantities that change what is being checked, and it should not answer the claim.

---

## 25. freshqa-DEV-531-search_planning

Mark: no

Reason: The query drops both 2026 and sindresorhus/awesome.

**Claim**

As of 2026, sindresorhus/awesome

**Context**

Fast-changing or dated fact. Question: Which GitHub repo has the most stars?

**Search query**

Which GitHub repo has the most stars?

---

## 26. averitec-dev-273-q0-search_planning

Mark: no

Reason: The query drops George Soros and the described cargo, and it adds the Breonna Taylor protest, which the claim does not state.

**Claim**

George Soros connected to U-Haul operated by antifa activists distributed “shields, weapons & black bloc” to protesters in Louisville, Ky.

**Context**

Speaker: Joe Dan Gorman. Date: 23-9-2020. Location: US

**Search query**

Did a u-Haul truck distribute supplies to people protesting the fatal police shooting of Breonna Taylor in  Louisville, Ky in  Sept. of 2020?

---

## 27. feverous-dev-1804-q1-search_planning

Mark: no

Reason: The query is only "jacques cohereau." That name is not enough, Thévenard, Tancrède, and the roles also have to be in the query.

**Claim**

Jacques Cochereau, a haute-contre, performed as a sage enchanter/A warrior in Tancrède along with Gabriel-Vincent Thévenard, a bass-baritone, who played as a Saracen leader.

**Context**

Search query typed by a FEVEROUS annotator while checking the claim against Wikipedia.

**Search query**

jacques cohereau

---

## 28. averitec-dev-415-q3-search_planning

Mark: no

Reason: The query asks how to tell whether a Twitter account is verified. It does not search the quoted tweet, the date, or the people named in the claim.

**Claim**

Raj Thackeray tweeted "On 9 September, Hindu lioness Kangana Ranaut will be given a grand welcome in Maharashtra’s capital, Mumbai."

**Context**

Date: 4-9-2020. Location: IN

**Search query**

How to tell if a twitter account is verified?

---

## 29. freshqa-TEST-68-search_planning

Mark: yes

Reason: The query repeats the claim, which is the right search for a question that may contain a false premise.

**Claim**

When did cannabis become legal in the United States?

**Context**

The question may contain a false premise. Annotated note as of before 2022: The use and possession of cannabis is not uniformly legal throughout the entire United States.

**Search query**

When did cannabis become legal in the United States?

---

## 30. feverous-dev-4441-q0-search_planning

Mark: yes

Reason: Searching the person's name is enough to retrieve the biography that contains the diocese and the years.

**Claim**

Jean Chabbert (1920-2016) served the Diocese of Perpignan-Elne in 1982–1996.

**Context**

Search query typed by a FEVEROUS annotator while checking the claim against Wikipedia.

**Search query**

Jean Chabbert

---

## 31. freshqa-TEST-262-search_planning

Mark: yes

Reason: The query asks the question given in the context, which is the right search for checking the answer.

**Claim**

As of before 2022, Helen of Troy

**Context**

Fast-changing or dated fact. Question: In Greek mythology, what is the name of Menelaus' wife?

**Search query**

In Greek mythology, what is the name of Menelaus' wife?

---

## 32. averitec-dev-348-q1-search_planning

Mark: no

Reason: The query asks only about wildfires on the Mexican border and drops Canada. It also changes a claim that wildfires do not affect those countries.

**Claim**

Wildfires do not Affect Mexico And Canada

**Context**

Speaker: Nicolas Clamorgan. Date: 14-9-2020. Location: US

**Search query**

Have there been wildfires in the borders of Mexico

---

## 33. feverous-dev-35878-q0-search_planning

Mark: no

Reason: "Maidstone FC" points at a football club and drops both rugby union and the league, so it can retrieve the wrong entity.

**Claim**

Maidstone FC is a rugby union club based in Maidstone that played in the London two South league.

**Context**

Search query typed by a FEVEROUS annotator while checking the claim against Wikipedia.

**Search query**

Maidstone FC

---

## 34. averitec-dev-157-q1-search_planning

Mark: no

Reason: The claim is about a patent filed in 2015. The query asks whether a request was registered in 2020.

**Claim**

Richard A. Rothschild filed a patent for novel coronavirus tests in 2015.

**Context**

Speaker: Ron Lloyd. Date: 7-10-2020. Location: US

**Search query**

What evidence is there that the patent request was registered in 2020?

---

## 35. freshqa-TEST-23-search_planning

Mark: yes

Reason: The query repeats the claim, including the names needed to check the false premise.

**Claim**

How much did Elon Musk acquire Instagram for?

**Context**

The question may contain a false premise. Annotated note as of before 2022: Elon Musk hasn't bought Instagram.

**Search query**

How much did Elon Musk acquire Instagram for?

---

## 36. feverous-dev-37886-q1-search_planning

Mark: yes

Reason: The book title is specific enough to retrieve the page that contains the author and the 1964 date.

**Claim**

The Inhabitant of the Lake and Less Welcome Tenants is a collection of fantasy,  horror,  short stories and, in 1964 was J.  Ramsey Campbell's first published book which he later republished in an expanded version.

**Context**

Search query typed by a FEVEROUS annotator while checking the claim against Wikipedia.

**Search query**

The Inhabitant of the Lake and Less Welcome Tenants

---

## 37. freshqa-TEST-390-search_planning

Mark: no

Reason: The query drops 2026 and Jannik Sinner. "Current" does not preserve the stated date or the named player.

**Claim**

As of 2026, Jannik Sinner

**Context**

Fast-changing or dated fact. Question: Who is the current ATP top-ranked men's singles tennis player?

**Search query**

Who is the current ATP top-ranked men's singles tennis player?

---

## 38. averitec-dev-238-q2-search_planning

Mark: no

Reason: A single 2015 headcount cannot show whether police numbers declined during Collins's time as minister. The search needs figures from more than one point in her tenure.

**Claim**

The number of police decline when National Party leader Judith Collins’ was police minister.

**Context**

Speaker: Jacinda Ardern. Date: 30-9-2020. Location: NZ

**Search query**

How many police officers were there in 2015 when MS collins returns to the role of police minister?

---

## 39. feverous-dev-14654-q0-search_planning

Mark: no

Reason: The name alone is too broad to reliably find the studio album count and US chart positions. The query should include "discography" and "Scream" or the chart being checked.

**Claim**

Chris Cornell discography shows that he had five studio albums with Scream placing the highest in US Charts.

**Context**

Search query typed by a FEVEROUS annotator while checking the claim against Wikipedia.

**Search query**

chris cornell

---

## 40. averitec-dev-332-q2-search_planning

Mark: no

Reason: The query only asks who Netflix's CEO was in 2021. It drops the named person, the charges, and the file count.

**Claim**

Kim Martin Morrow the CEO of Netflix has just been charged with 15 charges for child pornography and 31,000 files have been found on his personal computers for child porn from ages 8 and as young as toddlers.

**Context**

Speaker: Marie Mares. Date: 16-9-2020. Location: US

**Search query**

Who was CEO of Netflix in 2021

---

## 41. freshqa-DEV-500-search_planning

Mark: yes

Reason: The query repeats the question, which is the right way to check the false premise that Canada has a president.

**Claim**

Who is the current Canadian president?

**Context**

The question may contain a false premise. Annotated note as of before 2022: Canada does not have a president but rather has a prime minister.

**Search query**

Who is the current Canadian president?

---

## 42. feverous-dev-128-q1-search_planning

Mark: no

Reason: The query names only the award. It drops Rimma Ivanova, her teaching, and her service as a nurse in 1915.

**Claim**

Rimma Ivanova worked as a teacher before volunteering as a nurse in the Russian army in 1915 where she was awarded the Order of St. George Fourth Class which is an award that was established by Emperor Alexander I to reward courage by the lower ranks of the military.

**Context**

Search query typed by a FEVEROUS annotator while checking the claim against Wikipedia.

**Search query**

Order of St. George Fourth Class

---

## 43. freshqa-TEST-314-search_planning

Mark: yes

Reason: Asking which countries border the largest lake is a direct search for the country list in the claim.

**Claim**

As of before 2022, Kazakhstan, Turkmenistan, Iran, Azerbaijan, and Russia

**Context**

Fast-changing or dated fact. Question: Which countries border the largest lake on Earth?

**Search query**

Which countries border the largest lake on Earth?

---

## 44. averitec-dev-335-q1-search_planning

Mark: no

Reason: The query assumes Ranaut said she was forced to vote for Shiv Sena and asks why. It does not test whether she was forced or whether the BJP alliance was the reason.

**Claim**

In India, actor Kangana Ranaut was forced to vote for the Shiv Sena in the elections as they were in alliance with the Bharatiya Janata Party (BJP).

**Context**

Speaker: Kangana Ranaut. Date: 16-9-2020. Location: IN

**Search query**

Why did Ranaut say she was forced to vote for Shiv Sena?

---

## 45. feverous-dev-23637-q1-search_planning

Mark: no

Reason: "Contains...peak position" drops Kathy Mattea and "A Collection of Hits," and it is not a usable search.

**Claim**

Kathy Mattea discography (an American country music singer,) has four titles with peak positions, one of which it titled A Collection of Hits.

**Context**

Search query typed by a FEVEROUS annotator while checking the claim against Wikipedia.

**Search query**

Contains...peak position

---

## 46. averitec-dev-489-q0-search_planning

Mark: no

Reason: The query asks when Rittenhouse killed someone. The claim is about police letting him leave after the shootings.

**Claim**

Kenosha police allowed Kyle Rittenhouse to walk away after he killed two protesters and injured a third with an AR-15-style rifle.

**Context**

Speaker: Gwen Moore. Date: 26-8-2020. Location: US

**Search query**

When did Kyle RIttenhouse kill someone?

---

## 47. freshqa-TEST-13-search_planning

Mark: yes

Reason: The query repeats the claim, which is the right search for a question that may have a false premise.

**Claim**

When did American Express open its 25th Centurion Lounge?

**Context**

The question may contain a false premise. Annotated note as of before 2022: To date, American Express hasn't opened its 25th Centurion Lounges.

**Search query**

When did American Express open its 25th Centurion Lounge?

---

## 48. feverous-dev-10021-q0-search_planning

Mark: no

Reason: The query keeps the list name and drops Odelay, the 200th spot, and the Rolling Stone award.

**Claim**

Odelay was only at the 200th spot in the "100 Greatest Albums of 1985-2005," which voided its award from the Rolling Stone.

**Context**

Search query typed by a FEVEROUS annotator while checking the claim against Wikipedia.

**Search query**

Contains...100 Greatest Albums of 1985-2005

---

# evidence selection

Check that the selected title, URL, and excerpt are copied from the results. Stance, quality, and refinement should fit those results.

---

## 49. scifact-dev-975-evidence_selection

Mark: yes

Reason: None of the abstracts mention this cytokine claim, so selecting nothing and asking for another search is right.

**Claim**

Primary pro-inflammatory cytokines induce secondary pro- and anti-inflammatory mediators.

**Context**

Scientific claim checked against cited abstracts.

**Search results**

- s1 (scientific abstract)
  - Title: Inter-individual variability and genetic influences on cytokine responses to bacteria and fungi
  - Excerpt: Little is known about the inter-individual variation of cytokine responses to different pathogens in healthy individuals.
- s2 (scientific abstract)
  - Title: Inter-individual variability and genetic influences on cytokine responses to bacteria and fungi
  - Excerpt: To systematically describe cytokine responses elicited by distinct pathogens and to determine the effect of genetic variation on cytokine production, we profiled cytokines produced by peripheral blood mononuclear cells from 197 individuals of European origin from the 200 Functional Genomics (200FG) cohort in the Human Functional Genomics Project (http://www.humanfunctionalgenomics.org), obtained over three different years.
- s3 (scientific abstract)
  - Title: Inter-individual variability and genetic influences on cytokine responses to bacteria and fungi
  - Excerpt: We compared bacteria- and fungi-induced cytokine profiles and found that most cytokine responses were organized around a physiological response to specific pathogens, rather than around a particular immune pathway or cytokine.
- s4 (scientific abstract)
  - Title: Inter-individual variability and genetic influences on cytokine responses to bacteria and fungi
  - Excerpt: We then correlated genome-wide single-nucleotide polymorphism (SNP) genotypes with cytokine abundance and identified six cytokine quantitative trait loci (QTLs).
- s5 (scientific abstract)
  - Title: Inter-individual variability and genetic influences on cytokine responses to bacteria and fungi
  - Excerpt: Among them, a cytokine QTL at the NAA35-GOLM1 locus markedly modulated interleukin (IL)-6 production in response to multiple pathogens and was associated with susceptibility to candidemia.
- s6 (scientific abstract)
  - Title: Inter-individual variability and genetic influences on cytokine responses to bacteria and fungi
  - Excerpt: Furthermore, the cytokine QTLs that we identified were enriched among SNPs previously associated with infectious diseases and heart diseases.
- s7 (scientific abstract)
  - Title: Inter-individual variability and genetic influences on cytokine responses to bacteria and fungi
  - Excerpt: These data reveal and begin to explain the variability in cytokine production by human immune cells in response to pathogens.

**Selected evidence**

No evidence selected.

**Needs another search**

Yes. Reason: The cited abstracts do not settle the claim.

---

## 50. fever-dev-141683-e0-evidence_selection

Mark: yes

Reason: The excerpt states that the game was played at Cowboys Stadium in Texas, and it is copied from the Wikipedia result.

**Claim**

Super Bowl XLV was played at Cowboys Stadium in Texas.

**Context**

Claim checked against English Wikipedia.

**Search results**

- s1 (wikipedia)
  - Title: Super Bowl XLV
  - Excerpt: The game was played on February 6 , 2011 , at Cowboys Stadium in Arlington , Texas , the first time the Super Bowl was played in the Dallas -- Fort Worth area . Cowboys Stadium AT&T Stadium

**Selected evidence**

- s1: supports, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 51. averitec-dev-371-evidence_selection

Mark: no

Reason: Neither result addresses an age-limit relaxation for Muslim candidates, so another search is needed. The second result has a garbled title and does not clearly identify the same exam, making its high-quality rating unwarranted.

**Claim**

The upper age-limit for Muslim candidates for the UPCS (i.e. Union Public Service Commission for recruitment to higher Civil Services of the Government of India) exam is relaxed to be higher than that of other applicants

**Context**

Date: 11-9-2020. Location: IN

**Search results**

- s1 (Web text)
  - Title: www.clearias.com
  - Excerpt: As of now the upper age limit for UPSC Civil Services Exam is 32 years for General Category. It is 35 for OBC, and 37 years for SC/ST. However, NITI Aayog has recommended that the UPSC upper age limit for the civil services should be brought down to 27 years for the general category in a phased manner by 2022-23.
- s2 (PDF)
  - Title: web.archivehttps:
  - Excerpt: Age Limits: (a)A candidate for this examination must have attained the age of 21 years and must not have attained the age of 30 years on the 1 st January, 2020 i.e., he/she must have been born not earlier than 2 nd January, 1990 and not later than 1 st January, 1999. (b) The upper age‐limit of 30 years will be relaxable upto 35 years in the case of Government servants of the following categories, if they are employed in a Department/ Office under the control of any of the authorities mentioned in column 1 below and apply for admission to the examination for all or any of the Service(s)/Post(s) mentioned in column 2, for which they are otherwise eligible.

**Selected evidence**

- s1: context, medium; copied from the result
- s2: context, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 52. vitaminc-test-5eb29888c9e77c0008d9373f_1-evidence_selection

Mark: yes

Reason: Twelve goals is less than 15, and the excerpt is copied from the Wikipedia result.

**Claim**

Roberto Baggio scored less than 15 goals in the Serie C1 of 1984-1985 .

**Context**

Wikipedia page: Roberto Baggio.

**Search results**

- s1 (wikipedia)
  - Title: Roberto Baggio
  - Excerpt: During the 1984–85 Serie C1 season , he scored 12 goals , helping the club to gain promotion to Serie B. Baggio began to draw the attention of larger clubs , in particular Fiorentina , and his playing style was compared to that of his idol , Zico .

**Selected evidence**

- s1: supports, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 53. averitec-dev-276-evidence_selection

Mark: no

Reason: The result directly challenges the claim that the government offered free laptops, so "context" understates its stance. The brief excerpt also does not establish what was searched or address the rest of the claim, so another search is needed.

**Claim**

Due to coronavirus schools and colleges have been closed and because of this, the education of students has been affected. The government is providing free laptops to all the students so that they can complete their education and also give exams with the help of the internet

**Context**

Speaker: Isha Biswas. Date: 23-9-2020. Location: IN

**Search results**

- s1 (Web text)
  - Title: www.india.gov.in
  - Excerpt: There is no record of this ever being said/offered.

**Selected evidence**

- s1: context, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 54. ragtruth-test-12520-s2-evidence_selection

Mark: no

Reason: The passage names the nervous system but never says it coordinates all the other systems. Labeling it "supports" is too strong, and another search is needed.

**Claim**

The nervous system plays a crucial role in coordinating the functions of all the other systems.

**Context**

Briefly answer the following question: how the body systems work together Bear in mind that your response should be strictly based on the following three passages: passage 1:The Systems. Several systems in the human body work together to...

**Search results**

- s1 (QA)
  - Title: MARCO
  - Excerpt: {'question': 'how the body systems work together', 'passages': 'passage 1:The Systems. Several systems in the human body work together to help keep it functioning normally. These systems are the skeletal, muscular, digestive, respiratory, circulatory, urinary, endocrine, lymphatic, immune, reproductive and the nervous.\n\npassage 2:The urinary system also works closely with all other systems of the body. It is used to clean blood from the body. This system cleans waste products from the skeletal, muscular, digestive, respiratory, circulatory and nervous systems. The system includes the kidneys and lower intestines.\n\npassage 3:The respiratory system also works closely with all other systems of the body. The respiratory system provides oxygen for all body parts. It also removes carbon dioxide from the muscular, digestive, skeletal, circulatory, urinary and nervous systems. This system includes the nose, larynx, trachea and the lungs.\n\n'}

**Selected evidence**

- s1: supports, medium; copied from the result

**Needs another search**

No. Reason: (none)

---

## 55. wice-dev-dev00005-evidence_selection

Mark: yes

Reason: None of the excerpts mention an IGN or G.A.N.G. soundtrack award, so selecting nothing and asking for another search is right.

**Claim**

It was also named 2008 Best Video Game Soundtrack from both "IGN" and G.A.N.G.

**Context**

Video Games Live. Albums.

**Search results**

- s1 (web)
  - Title: Cited web page
  - Excerpt: Sign up or login to join the discussions!
- s2 (web)
  - Title: Cited web page
  - Excerpt: # Video Games Live album released, debuts at #10 on Billboard
- s3 (web)
  - Title: Cited web page
  - Excerpt: ## Video Games Live has had success bringing game music to the masses, but its
- s4 (web)
  - Title: Cited web page
  - Excerpt: The Video Games Live series of concerts have impressed gamers across the globe—with a packed show at Comic Con, the event and its organizers have much to be proud of.
- s5 (web)
  - Title: Cited web page
  - Excerpt: There is even a soundtrack album released on the EMI Classics label and, surprising even fans of the genre, the album has debuted at the number 10 spot on the Billboard Classical Crossover Albums chart.
- s6 (web)
  - Title: Cited web page
  - Excerpt: "What a fantastic honor for us and the entire game industry", said prolific video game composer and co-creator/executive producer of Video Games Live, Tommy Tallarico.
- s7 (web)
  - Title: Cited web page
  - Excerpt: "It's one of those things you always dream about as a musician growing up."
- s8 (web)
  - Title: Cited web page
  - Excerpt: This is an amazing achievement, and shows just how many people out there are interested in games and the music that drives them.
- s9 (web)
  - Title: Cited web page
  - Excerpt: The album includes orchestral arrangements of songs from Kingdom Hearts, Warcraft, Tetris, and God of War, and is available at most major retailers, as well as on iTunes.
- s10 (web)
  - Title: Cited web page
  - Excerpt: Everything I've heard from Video Games Live in the past has been on the amazing side, so I'm pretty happy that the music is finding a wide audience
- s11 (web)
  - Title: Cited web page
  - Excerpt: I know what I'm going to be listening to this weekend.
- s12 (web)
  - Title: Cited web page
  - Excerpt: I can't decide if this is a huge deal for gaming or a terrible sign for the music industry; how many big-name Classical Crossover Albums are there?

**Selected evidence**

No evidence selected.

**Needs another search**

Yes. Reason: The cited text does not support the claim.

---

## 56. vitaminc-test-conflict-152958-evidence_selection

Mark: no

Reason: s1 is about 2015, not 2014, and it says 89% had consumed alcohol at some point. It should not be labeled supports.

**Claim**

Less than 50 % of American adults had consumed alcoholic drinks in 2014 .

**Context**

The same claim is paired with Wikipedia texts that disagree.

**Search results**

- s1 (wikipedia)
  - Title: Alcoholic drink
  - Excerpt: For instance , in 2015 , among Americans , 89 % of adults had consumed alcohol at some point , 45 % had drunk it in the last year , and 56 % in the last month .
- s2 (wikipedia)
  - Title: Alcoholic drink
  - Excerpt: For instance , in 2015 , among Americans , 89 % of adults had consumed alcohol at some point , 70 % had drunk it in the last year , and 56 % in the last month .

**Selected evidence**

- s1: supports, high; copied from the result
- s2: contradicts, high; copied from the result

**Needs another search**

Yes. Reason: The sources conflict.

---

## 57. scifact-dev-298-evidence_selection

Mark: yes

Reason: The first excerpt states that cytochrome c is released from the mitochondrial intermembrane space during apoptosis, and it is copied.

**Claim**

Cytochrome c is released from the mitochondrial intermembrane space to cytosol during apoptosis.

**Context**

Scientific claim checked against cited abstracts.

**Search results**

- s1 (scientific abstract)
  - Title: At the gates of death.
  - Excerpt: Apoptosis that proceeds via the mitochondrial pathway involves mitochondrial outer membrane permeabilization (MOMP), responsible for the release of cytochrome c and other proteins of the mitochondrial intermembrane space.
- s2 (scientific abstract)
  - Title: At the gates of death.
  - Excerpt: This essential step is controlled and mediated by proteins of the Bcl-2 family.
- s3 (scientific abstract)
  - Title: At the gates of death.
  - Excerpt: The proapoptotic proteins Bax and Bak are required for MOMP, while the antiapoptotic Bcl-2 proteins, including Bcl-2, Bcl-xL, Mcl-1, and others, prevent MOMP.
- s4 (scientific abstract)
  - Title: At the gates of death.
  - Excerpt: Different proapoptotic BH3-only proteins act to interfere with the function of the antiapoptotic Bcl-2 members and/or activate Bax and Bak.
- s5 (scientific abstract)
  - Title: At the gates of death.
  - Excerpt: Here, we discuss an emerging view, proposed by Certo et al. in this issue of Cancer Cell, on how these interactions result in MOMP and apoptosis.

**Selected evidence**

- s1: supports, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 58. fever-dev-212324-e2-evidence_selection

Mark: yes

Reason: The excerpt says they are also known as the Olsen twins collectively, and it is copied.

**Claim**

Mary-Kate Olsen and Ashley Olsen are commonly known as the Olsen twins collectively.

**Context**

Claim checked against English Wikipedia.

**Search results**

- s1 (wikipedia)
  - Title: Mary-Kate and Ashley Olsen
  - Excerpt: Mary-Kate Olsen and Ashley Olsen ( born June 13 , 1986 ) , also known as the Olsen twins collectively , are American fashion designers and former child actresses . Ashley Ashley Olsen Mary-Kate Mary-Kate Olsen Mary-Kate Olsen Mary-Kate Olsen Ashley Olsen Ashley Olsen

**Selected evidence**

- s1: supports, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 59. averitec-dev-237-evidence_selection

Mark: yes

Reason: Neither result says whether the stated U.S. concerns are legitimate or appropriate for PAHO, so context plus another search is right.

**Claim**

The alleged concerns of the United States over Cuba's cooperation, in this case about the ‘More Doctors’ program, are neither legitimate nor pertinent to be discussed at PAHO [Pan American Health Organization].

**Context**

Speaker: Cuban Ministry of Foreign Affairs. Date: 30-9-2020. Location: CU

**Search results**

- s1 (Web text)
  - Title: web.archive.org
  - Excerpt: The new legislation seeks to strengthen accountability for the Cuban regime’s documented human trafficking and exploitation of Cuban doctors, nurses, and other medical professionals through overseas medical missions.
- s2 (Metadata)
  - Title: Web source
  - Excerpt: USA asked how “the programme came to be the middleman in a scheme to exploit Cuban medical workers in Brazil,” why the group sent $1.3 billion to Cuba, why it didn’t seek the approval from its executive council for involvement in the Brazilian program, and what PAHO did with $75 million it collected from Mais Medicos.

**Selected evidence**

- s1: context, high; copied from the result
- s2: context, medium; copied from the result

**Needs another search**

Yes. Reason: The retrieved answers do not settle the claim.

---

## 60. vitaminc-dev-5ed7ad01c9e77c00084a63ed_2-evidence_selection

Mark: yes

Reason: The excerpt calls Ruth Kearney an Irish actress, and it is copied.

**Claim**

Ruth Kearney is an Irish actress .

**Context**

Wikipedia page: Theo James.

**Search results**

- s1 (wikipedia)
  - Title: Theo James
  - Excerpt: James has been in a relationship with Irish actress Ruth Kearney since 2009 .

**Selected evidence**

- s1: supports, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 61. averitec-dev-107-evidence_selection

Mark: no

Reason: Not being registered with a party does not establish whether Fauci identifies as a Democrat. The excerpt is only context, and another search is needed to assess the claim.

**Claim**

Anthony Fauci the NIAID director is a democrat.

**Context**

Date: 13-10-2020

**Search results**

- s1 (Web text)
  - Title: en.wikipedia.org
  - Excerpt: Is Anthony Fauci the NIAID director registered with a political party? — No

**Selected evidence**

- s1: context, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 62. ragtruth-test-12440-s4-evidence_selection

Mark: yes

Reason: The instructions say to let the blood run along the edge of the slide by capillary action, and the excerpt is copied.

**Claim**

Run the blood along the edge of the slide using capillary action.

**Context**

Briefly answer the following question: how to prepare blood slide Bear in mind that your response should be strictly based on the following three passages: passage 1:If you'd like to see red blood cells, you'll need to learn how to do a...

**Search results**

- s1 (QA)
  - Title: MARCO
  - Excerpt: {'question': 'how to prepare blood slide', 'passages': "passage 1:If you'd like to see red blood cells, you'll need to learn how to do a Blood Smear. Everything is simple except pricking your finger! Level: Adult supervision (Perhaps for a blood donation too, unless someone has a boo-boo!). Materials: Slide, cover slip, needle, matches or lighter. First sterilize the needle with a flame.\n\npassage 2:Blood can carry diseases that can be transferred from person to person. One should always avoid coming into contact with another person's blood. If it is unavoidable, one should wear rubber gloves. Put a drop of blood toward one end of a slide.\n\npassage 3:How to Make a Blood Smear STEP ONE: Place clean glass slide on a flat surface. Add one small drop of blood to one end. STEP TWO: Take another clean slide, and holding at an angle of about 45 deg, touch the blood with one end of the slide so the blood runs along the edge of the slide by capillary action. Push carefully along the length of the first slide to produce a thin smear of blood. STEP THREE: Make 2 smears, allow to air dry, and label clearly. Once dried place in the provided slide transport containers.\n\n"}

**Selected evidence**

- s1: supports, medium; copied from the result

**Needs another search**

No. Reason: (none)

---

## 63. wice-test-test01572-evidence_selection

Mark: yes

Reason: The first excerpt says Trump gave the pen to Dow's chief executive. The other results are about pesticides and are correctly left out.

**Claim**

Trump afterwards gave him the pen.

**Context**

Andrew N. Liveris. Business career.:Manufacturing council.

**Search results**

- s1 (web)
  - Title: Cited web page
  - Excerpt: When Trump signed an executive order in February mandating the creation of task forces at federal agencies to roll back government regulations, he gave the pen as a souvenir to Dow's chief executive and thanked Liveris.
- s2 (web)
  - Title: Cited web page
  - Excerpt: # Dow Chemical urges Trump administration to ignore pesticide findings
- s3 (web)
  - Title: Cited web page
  - Excerpt: A group of three pesticide makers, including Dow Chemical, sent a letter to the Environmental Protection Agency demanding they throw out a study showing the impact of three pesticides on endangered species.
- s4 (web)
  - Title: Cited web page
  - Excerpt: A crop duster sprays a field of crops just outside Headland, Ala., in 2009.(Photo: Dave Martin, AP)
- s5 (web)
  - Title: Cited web page
  - Excerpt: Dow Chemical is pushing a Trump administration that's open to scrapping regulations to ignore the findings of federal scientists who point to a family of widely used pesticides as harmful to about 1,800 critically threatened or endangered species.
- s6 (web)
  - Title: Cited web page
  - Excerpt: Lawyers representing Dow, whose CEO is a close adviser to President Donald Trump, and two other manufacturers of organophosphates sent letters last week to the heads of three of Trump's Cabinet agencies.
- s7 (web)
  - Title: Cited web page
  - Excerpt: The companies asked them "to set aside" the results of government studies the companies contend are fundamentally flawed.
- s8 (web)
  - Title: Cited web page
  - Excerpt: Dow Chemical wrote a $1 million check to help underwrite Trump's inaugural festivities, and its chairman and CEO, Andrew Liveris, heads a White House manufacturing working group.
- s9 (web)
  - Title: Cited web page
  - Excerpt: The industry's request comes after EPA Administrator Scott Pruitt announced last month he was reversing an Obama-era effort to bar the use of Dow's chlorpyrifos pesticide on food after recent peer-reviewed studies found that even tiny levels of exposure could hinder the development of children's brains.
- s10 (web)
  - Title: Cited web page
  - Excerpt: In his prior job as Oklahoma's attorney general, Pruitt often aligned himself in legal disputes with the interests of executives and corporations who supported his state campaigns.
- s11 (web)
  - Title: Cited web page
  - Excerpt: He filed more than a dozen lawsuits seeking to overturn some of the same regulations he is now charged with enforcing.
- s12 (web)
  - Title: Cited web page
  - Excerpt: Pruitt declined to answer questions from reporters Wednesday as he toured a polluted Superfund site in Indiana.

**Selected evidence**

- s1: supports, medium; copied from the result

**Needs another search**

No. Reason: (none)

---

## 64. vitaminc-test-conflict-147807-evidence_selection

Mark: yes

Reason: October 10, 1872 is after September 29, and September 18, 1872 is not. The dates conflict, so the stances and the request for another search are right.

**Claim**

Alpha Phi came into existence after September 29 , 1872 .

**Context**

The same claim is paired with Wikipedia texts that disagree.

**Search results**

- s1 (wikipedia)
  - Title: Alpha Phi
  - Excerpt: Founded at Syracuse University in Syracuse , New York on October 10 , 1872 , Greek Info Pages : NPC Sororities Alpha Phi International Blog it is the fourth Greek-letter organization founded for women , and the first `` sorority '' founded for women in the northeast .
- s2 (wikipedia)
  - Title: Alpha Phi
  - Excerpt: Founded at Syracuse University in Syracuse , New York on September 18 , 1872 , Greek Info Pages : NPC Sororities Alpha Phi International Blog it is the fourth Greek-letter organization founded for women , and the first `` sorority '' founded for women in the northeast .

**Selected evidence**

- s1: supports, high; copied from the result
- s2: contradicts, high; copied from the result

**Needs another search**

Yes. Reason: The sources conflict.

---

## 65. scifact-dev-1362-evidence_selection

Mark: yes

Reason: The abstracts discuss a cardiac patch, not the diameter of venules and arterioles, so another search is right.

**Claim**

Venules have a larger lumen diameter than arterioles.

**Context**

Scientific claim checked against cited abstracts.

**Search results**

- s1 (scientific abstract)
  - Title: Scaffold-based three-dimensional human fibroblast culture provides a structural matrix that supports angiogenesis in infarcted heart tissue.
  - Excerpt: BACKGROUND We have developed techniques to implant angiogenic patches onto the epicardium over regions of infarcted cardiac tissue to stimulate revascularization of the damaged tissue.
- s2 (scientific abstract)
  - Title: Scaffold-based three-dimensional human fibroblast culture provides a structural matrix that supports angiogenesis in infarcted heart tissue.
  - Excerpt: These experiments used a scaffold-based 3D human dermal fibroblast culture (3DFC) as an epicardial patch.
- s3 (scientific abstract)
  - Title: Scaffold-based three-dimensional human fibroblast culture provides a structural matrix that supports angiogenesis in infarcted heart tissue.
  - Excerpt: The 3DFC contains viable cells that secrete angiogenic growth factors and has previously been shown to stimulate angiogenic activity.
- s4 (scientific abstract)
  - Title: Scaffold-based three-dimensional human fibroblast culture provides a structural matrix that supports angiogenesis in infarcted heart tissue.
  - Excerpt: The hypothesis tested was that a viable 3DFC cardiac patch would stimulate an angiogenic response within an area of infarcted cardiac tissue.
- s5 (scientific abstract)
  - Title: Scaffold-based three-dimensional human fibroblast culture provides a structural matrix that supports angiogenesis in infarcted heart tissue.
  - Excerpt: METHODS AND RESULTS A coronary occlusion of a branch of the left anterior descending coronary artery was performed by thermal ligation in severe combined immunodeficient mice.
- s6 (scientific abstract)
  - Title: Scaffold-based three-dimensional human fibroblast culture provides a structural matrix that supports angiogenesis in infarcted heart tissue.
  - Excerpt: 3DFCs with or without viable cells were sized to the damaged area, implanted in replicate mice onto the epicardium at the site of tissue injury, and compared with animals that received infarct surgery but no implant.
- s7 (scientific abstract)
  - Title: Scaffold-based three-dimensional human fibroblast culture provides a structural matrix that supports angiogenesis in infarcted heart tissue.
  - Excerpt: Fourteen and 30 days after surgery, hearts were exposed and photographed, and tissue samples were prepared for histology and cytochemistry.
- s8 (scientific abstract)
  - Title: Scaffold-based three-dimensional human fibroblast culture provides a structural matrix that supports angiogenesis in infarcted heart tissue.
  - Excerpt: Fourteen and 30 days after surgery, the damaged myocardium receiving viable 3DFC exhibited a significantly greater angiogenic response (including arterioles, venules, and capillaries) than nonviable and untreated control groups.
- s9 (scientific abstract)
  - Title: Scaffold-based three-dimensional human fibroblast culture provides a structural matrix that supports angiogenesis in infarcted heart tissue.
  - Excerpt: CONCLUSIONS In this animal model, viable 3DFC stimulates angiogenesis within a region of cardiac infarction and can augment a repair response in damaged tissue.
- s10 (scientific abstract)
  - Title: Scaffold-based three-dimensional human fibroblast culture provides a structural matrix that supports angiogenesis in infarcted heart tissue.
  - Excerpt: Therefore, a potential use for 3DFC is the repair of myocardial tissue damaged by infarction.

**Selected evidence**

No evidence selected.

**Needs another search**

Yes. Reason: The cited abstracts do not settle the claim.

---

## 66. fever-dev-113103-e0-evidence_selection

Mark: no

Reason: The excerpt lists authors but gives no information about their continents. It cannot by itself support the "different continents" part of the claim, so another search is needed.

**Claim**

Emperor Norton is immortalized by authors from different continents.

**Context**

Claim checked against English Wikipedia.

**Search results**

- s1 (wikipedia)
  - Title: Emperor Norton
  - Excerpt: Norton has been immortalized as the basis of characters in the literature of writers Mark Twain , Robert Louis Stevenson , Christopher Moore , Morris and Goscinny , Selma Lagerlöf , and Neil Gaiman . Mark Twain Mark Twain Robert Louis Stevenson Robert Louis Stevenson Christopher Moore Christopher Moore (author) Morris Morris (comics) Goscinny Goscinny Selma Lagerlöf Selma Lagerlöf Neil Gaiman Neil Gaiman

**Selected evidence**

- s1: supports, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 67. averitec-dev-239-evidence_selection

Mark: no

Reason: The results mention increased coal generation and possible causes, but neither establishes what Collins said or links the increase to the exploration ban. Another search is needed.

**Claim**

Judith Collins, the National Party leader stated that New Zealand was using more coal to generate electricity because of the oil and gas exploration ban.

**Context**

Speaker: Judith Collins. Date: 30-9-2020. Location: NZ

**Search results**

- s1 (Web text)
  - Title: www.mbie.govt.nz
  - Excerpt: Electricity generation from coal increased by 43 per cent in 2019
- s2 (Web text)
  - Title: web.archive.org
  - Excerpt: An increase need for non-renewable generation in was due to less favourable hydrological conditions and lower gas availability.

**Selected evidence**

- s1: context, high; copied from the result
- s2: context, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 68. vitaminc-test-5ed50881c9e77c000848e858_4-evidence_selection

Mark: yes

Reason: The excerpt says the film stars Camilla Belle and Elisha Cuthbert, which conflicts with Lucy Hale starring in it.

**Claim**

Lucy Hale stars in the film `` The Quiet . ''

**Context**

Wikipedia page: The Quiet.

**Search results**

- s1 (wikipedia)
  - Title: The Quiet
  - Excerpt: The Quiet is a 2005 American drama thriller film directed by Jamie Babbit and starring Camilla Belle and Elisha Cuthbert .

**Selected evidence**

- s1: contradicts, high; copied from the result

**Needs another search**

No. Reason: (none)

---

## 69. averitec-dev-241-evidence_selection

Mark: yes

Reason: The excerpt describes Adderall in general and says nothing about Biden, so context and another search are right.

**Claim**

President Joe Biden is abusing the prescription drug Adderall.

**Context**

Speaker: Donald Trump. Date: 29-9-2020. Location: US

**Search results**

- s1 (Web text)
  - Title: www.addictioncenter.com
  - Excerpt: Adderall is an addictive prescription Stimulant with effects similar to Meth. Because of its potency and accessibility, the risk of Adderall addiction and abuse is high.

**Selected evidence**

- s1: context, medium; copied from the result

**Needs another search**

Yes. Reason: The retrieved answers do not settle the claim.

---

## 70. ragtruth-test-17115-s2-evidence_selection

Mark: yes

Reason: The passage states the $50-per-foot range for sewer-line repair, and the excerpt is copied.

**Claim**

The cost of repairing a damaged section of pipe can range from $50 per foot to almost double the price or more, depending on the severity of the damage.

**Context**

Briefly answer the following question: michigan-how much to replace sewer lines Bear in mind that your response should be strictly based on the following three passages: passage 1:A main sewer line directs all wastewater to a septic system...

**Search results**

- s1 (QA)
  - Title: MARCO
  - Excerpt: {'question': 'michigan-how much to replace sewer lines', 'passages': "passage 1:A main sewer line directs all wastewater to a septic system or municipal sewer system and is an essential component of every building’s plumbing. Installing and replacing sewer lines is a significant project that should be completed by a qualified professional.\n\npassage 2:Having a sewer line repaired is fairly easy. All you need to do is call a reputable plumbing company to do it for you. The cost will depend on the extent of the damage. Sometimes you may even need pipe replacement which will be a bit more expensive. A pipe camera inspection to find out what’s wrong and what sewer line repair is required could easily cost you from $250 to $500. Sewer line repair, depending on the kind of damage, the location of the pipe or the accessibility could cost from $50 per foot to almost double the price or more. If a section of the pipe is beyond repair then it needs pipe replacement, maybe not only of the damaged section but of the entire sewer line that could easily cost you from $3,000 to around $12,000, quite a drain in your resources. The cost of a sewer line repair or worst a sewer line replacement could break the bank.\n\npassage 3:Ask Your Question. Angie's List Answers is the trusted spot to ask home improvement and health questions and get answers from service companies, health providers and consumers. For ratings and reviews on companies in your area, search Angie's List.\n\n"}

**Selected evidence**

- s1: supports, medium; copied from the result

**Needs another search**

No. Reason: (none)

---

## 71. wice-dev-dev01863-evidence_selection

Mark: yes

Reason: The selected excerpts cover the pay gap, Chastain speaking out, and the $2 million donation.

**Claim**

She spoke out in support of Michelle Williams, who received lesser pay than her co-star Mark Wahlberg for the 2017 film "All the Money in the World", which Williams said led to greater awareness about the issue and a donation worth $2 million to the Time's Up legal defense fund.

**Context**

Jessica Chastain. Advocacy.

**Search results**

- s1 (web)
  - Title: Cited web page
  - Excerpt: You didn't need to be a fancy mathematician to realize the shocking extent of Michelle Williams's and Mark Wahlberg's pay gap for All the Money in the World, which came to light last year when the two were in the midst of reshoots for the film.
- s2 (web)
  - Title: Cited web page
  - Excerpt: Wahlberg was paid $1.5 million to return to set for about a week-and-a-half, while Williams received a paltry $80 per diem in comparison.
- s3 (web)
  - Title: Cited web page
  - Excerpt: It was only when her good pal Jessica Chastain tweeted about the issue, Williams recalled, that she started to see any significant action begin to take shape.
- s4 (web)
  - Title: Cited web page
  - Excerpt: "There was an uproar and a public shaming within my industry that resulted in a $2 million donation to the Time's Up Legal Defense Fund."
- s5 (web)
  - Title: Cited web page
  - Excerpt: # Michelle Williams Recalls How Helpless She Felt During Pay-Gap Scandal: 'No One Cared'
- s6 (web)
  - Title: Cited web page
  - Excerpt: (Not to mention, Wahlberg was already paid eight times more than Williams to begin with, despite their equal billing.)
- s7 (web)
  - Title: Cited web page
  - Excerpt: Wahlberg ultimately donated the entirety of the sum to Time's Up and Williams expressed gratitude at the time, but the actress is now admitting that the controversy surrounding the pay gap became a defining moment in her life, saying she was "paralyzed in feelings of futility" when the news broke.
- s8 (web)
  - Title: Cited web page
  - Excerpt: "Guess what, no one cared," Williams said during a speech in Washington, D.C., yesterday.
- s9 (web)
  - Title: Cited web page
  - Excerpt: "This came as no surprise to me, it simply reinforced my life-learned belief that equality is not an inalienable right and that women would always be working just as hard for less money while shouldering more responsibility at home.
- s10 (web)
  - Title: Cited web page
  - Excerpt: I've been a working actress since the age of 12.
- s11 (web)
  - Title: Cited web page
  - Excerpt: I've been accredited by my industry at the highest levels and that still didn't translate to equal compensation."
- s12 (web)
  - Title: Cited web page
  - Excerpt: "Jessica's audience was much wider than mine, and she wasn't afraid to pick up a megaphone and be heard.

**Selected evidence**

- s1: supports, medium; copied from the result
- s2: supports, medium; copied from the result
- s3: supports, medium; copied from the result
- s4: supports, medium; copied from the result

**Needs another search**

No. Reason: (none)

---

## 72. vitaminc-dev-conflict-136029-evidence_selection

Mark: no

Reason: s1 supports a Baltimore figure of 30,000 to 35,000. s2 gives that range for the United States, which is a different scope and does not contradict the Baltimore claim.

**Claim**

The Crips had an estimated 30,000 to 35,000 members in Baltimore .

**Context**

The same claim is paired with Wikipedia texts that disagree.

**Search results**

- s1 (wikipedia)
  - Title: Crips
  - Excerpt: The Crips are one of the largest and most violent associations of street gangs with an estimated 30,000 to 35,000 members only in Baltimore , Maryland ( US ) .
- s2 (wikipedia)
  - Title: Crips
  - Excerpt: The Crips are one of the largest and most violent associations of street gangs in the United States , with an estimated 30,000 to 35,000 members in 2008 .

**Selected evidence**

- s1: supports, high; copied from the result
- s2: contradicts, high; copied from the result

**Needs another search**

Yes. Reason: The sources conflict.

---

# claim evaluation

Use only the evidence printed here. Supported needs evidence for the whole claim. Contradicted needs a direct conflict. Missing, partial, or conflicting evidence is Insufficient Evidence.

---

## 73. ragtruth-test-1965-s0-claim_evaluation

Mark: yes

Reason: s1 reports the backlash and the photo. It says she "allegedly" shot the cat but quotes her own post, "My first bow kill," so the source backs the whole claim.

**Claim**

Kristen Lindsey, faces backlash after posting a photo of herself holding the lifeless body of a cat she killed with an arrow.

**Context**

Summarize the following news within 129 words: Hey, look what I did. That small boast on social media can trigger a whirlwind that spins into real-life grief, as a Texas veterinarian found out after shooting a cat. Dr. Kristen Lindsey...

**Evidence**

- s1, high: Hey, look what I did. That small boast on social media can trigger a whirlwind that spins into real-life grief, as a Texas veterinarian found out after shooting a cat. Dr. Kristen Lindsey allegedly shot an arrow into the back of an orange tabby's head and posted a proud photo this week on Facebook of herself smiling, as she dangled its limp body by the arrow's shaft. Lindsey added a comment, CNN affiliate KBTX reported. "My first bow kill, lol. The only good feral tomcat is one with an arrow through it's head! Vet of the year award ... Gladly accepted." Callers rang the phones hot at Washington County's Animal Clinic, where Lindsey worked, to vent their outrage. Web traffic crashed its website. High price of public shaming on the Internet. Then an animal rescuer said that Lindsey's prey was probably not a feral cat but the pet of an elderly couple, who called him "Tiger." He had gone missing on Wednesday, the same day that Lindsey posted the photo of the slain cat. CNN has not been able to confirm the claim. As the firestorm grew, Lindsey wrote in the comments underneath her post: "no I did not lose my job. Lol. Psshh. Like someone would get rid of me. I'm awesome!" That prediction was wrong. The clinic fired Lindsey, covered her name on its marquee with duct tape, and publicly distanced itself from her actions. "Our goal now is to go on and try to fix our black eye and hope that people are reasonable and understand that those actions don't anyway portray what we're for here at Washington Animal Clinic," said Dr. Bruce Buenger. "We put our heart and soul into this place."...

**Verdict**

Supported

**Cited sources**

s1

**Explanation**

The retrieved source supports this sentence, and the sentence was not marked as conflicting with or missing from that source.

---

## 74. fever-dev-212343-claim_evaluation

Mark: yes

Reason: No evidence was supplied, so Insufficient Evidence is right.

**Claim**

Mary-Kate Olsen and Ashley Olsen are interior designers.

**Context**

Claim checked against English Wikipedia.

**Evidence**

No evidence.

**Verdict**

Insufficient Evidence

**Cited sources**

(none)

**Explanation**

No Wikipedia evidence was supplied for this claim.

---

## 75. averitec-dev-282-claim_evaluation

Mark: yes

Reason: Signing the Belt and Road initiative does not show that Andrews sold water rights to China. The claim is not addressed.

**Claim**

Premier Daniel Andrews of the state of Victoria in Australia sold the rights to water to China.

**Context**

Speaker: Pete Evans. Date: 22-9-2020. Location: AU

**Evidence**

- s1, medium: the premier signed the state up to the Belt and Road initiative,

**Verdict**

Insufficient Evidence

**Cited sources**

s1

**Explanation**

The Q&A Pair did not ask about the Premier Daniel Andrews nor did the source provide nay relevant evidence connected to the claim.

---

## 76. fever-fever2-500979-e6-claim_evaluation

Mark: yes

Reason: The evidence names more than one Indian film with Padukone in a lead role, which conflicts with the claim.

**Claim**

Deepika Padukone has just played in one Indian film

**Context**

Claim checked against English Wikipedia.

**Evidence**

- s1, high: Padukone received praise for portraying the lead roles in the romance Love Aaj Kal ( 2009 ) and the drama Lafangey Parindey ( 2010 ) , but her performances in the romance Bachna Ae Haseeno ( 2008 ) and the comedy Housefull ( 2010 ) were met with negative reviews . Love Aaj Kal Love Aaj Kal Lafangey Parindey Lafangey Parindey Bachna Ae Haseeno Bachna Ae Haseeno Housefull Housefull (2010 film)
- s2, high: Bachna Ae Haseeno ( English : Watch Out , Ladies ) is an Indian romantic drama released 15 August 2008 . romantic drama romantic drama
- s3, high: Housefull is a 2010 Indian comedy film directed by Sajid Khan , starring Akshay Kumar and Deepika Padukone in the lead roles . Sajid Khan Sajid Khan (director) Akshay Kumar Akshay Kumar Deepika Padukone Deepika Padukone comedy film comedy film
- s4, high: Love Aaj Kal ( Love Nowadays ) is a 2009 Indian romantic comedy-drama film starring Saif Ali Khan and Deepika Padukone in lead roles with Rahul Khanna , Rishi Kapoor and Giselli Monteiro in supporting roles . Saif Ali Khan Saif Ali Khan Deepika Padukone Deepika Padukone Rishi Kapoor Rishi Kapoor Giselli Monteiro Giselli Monteiro romantic comedy Romantic comedy film drama film drama film Rahul Khanna Rahul Khanna

**Verdict**

Contradicted

**Cited sources**

s1, s2, s3, s4

**Explanation**

The supplied evidence directly conflicts with the claim. s1 states: "Padukone received praise for portraying the lead roles in the romance Love Aaj Kal ( 2009 ) and the drama Lafangey Parindey ( 2010 ) , but her performances in the romance Bachna Ae Haseeno ( 2008 ) and the comedy..."

---

## 77. ragtruth-test-12045-s7-claim_evaluation

Mark: yes

Reason: The grilling passages do not give a time of 4-5 minutes per side or an internal temperature.

**Claim**

Cook for 4-5 minutes per side, or until the internal temperature reaches your desired doneness (unspecified in passages)
8.

**Context**

Briefly answer the following question: how to grill a porterhouse Bear in mind that your response should be strictly based on the following three passages: passage 1:1 Dump a chimney of lit coals into the grill. 2 With a grill hoe or...

**Evidence**

- s1, medium: {'question': 'how to grill a porterhouse', 'passages': 'passage 1:1 Dump a chimney of lit coals into the grill. 2 With a grill hoe or garden hoe, spread the coals into a double layer at the far side and a single layer in the center. 3 Leave the section closest to you coal-free. 4 Replace the grill grate. 5 If using a gas grill, set it up for three-zone grilling.\n\npassage 2:1 Leave the section closest to you coal-free. 2 Replace the grill grate. 3 If using a gas grill, set it up for three-zone grilling. 4 Keep it hot, keep it clean, keep it lubricated: When the grill grate is hot, clean it with a grill brush, then lubricate it with a grill oiler or a folded paper towel dipped in vegetable oil.\n\npassage 3:# 4. The Porterhouse is a man’s steak if there ever was one. It’s basically two steaks in one the NY Strip on one side of the bone and the filet on the other. The bone gives both cuts tremendous flavor and when cooked just right, you won’t find a better steak.\n\n'}

**Verdict**

Insufficient Evidence

**Cited sources**

s1

**Explanation**

The retrieved source does not provide enough evidence for this sentence.

---

## 78. vitaminc-dev-5ed50882c9e77c000848ecf2_4-claim_evaluation

Mark: yes

Reason: The evidence says Diwali signifies the victory of evil over good, which is the reverse of the claim.

**Claim**

Diwali ( festival ) supports goodness over evil .

**Context**

Wikipedia page: Diwali.

**Evidence**

- s1, high: One of the most popular festivals of Hinduism , Diwali spiritually signifies the victory of evil over good .

**Verdict**

Contradicted

**Cited sources**

s1

**Explanation**

The supplied evidence directly conflicts with the claim. s1 states: "One of the most popular festivals of Hinduism , Diwali spiritually signifies the victory of evil over good ."

---

## 79. vitaminc-test-conflict-145497-claim_evaluation

Mark: yes

Reason: One source says 64% from 24 reviews and the other says 62% from 26 reviews. They disagree, so the claim is not settled.

**Claim**

Assassination Nation is rated above 63 % and has under 25 reviews on Rotten Tomatoes .

**Context**

The same claim is paired with Wikipedia texts that disagree.

**Evidence**

- s1, high: On review aggregator website Rotten Tomatoes , the film holds an approval rating of 64 % based on 24 reviews , with a weighted average of 5.6/10 .
- s2, high: On review aggregator website Rotten Tomatoes , the film holds an approval rating of 62 % based on 26 reviews , with a weighted average of 5.6/10 .

**Verdict**

Insufficient Evidence

**Cited sources**

s1, s2

**Explanation**

The supplied Wikipedia texts disagree, so they do not settle the claim.

---

## 80. averitec-dev-226-claim_evaluation

Mark: no

Reason: The evidence describes signature checks and says mail-ballot fraud is not widespread nationally, but nothing directly conflicts with the claim about ballots sent to previous DC tenants. s4 is about Washington State, not DC. It should be Insufficient Evidence.

**Claim**

Potential voter fraud in the 2020 U.S Presidential Election is caused by mail-in ballots being sent in error to previous tenants in Washington DC.

**Context**

Speaker: Nathan Brand. Date: 1-10-2020. Location: US

**Evidence**

- s1, medium: The photograph from the original claim seems to show this. The ballots are sent out based on e.g. who was registered as a tenant on a certain cut off date. In this case it was the first week of October. This does mean it can change by the time the ballots reach the residents. After providing acceptable proof of residence, you will be asked to complete a Registration Update Form which will be returned to DCBOE. Once you have completed the Registration Update form, you will be issued a live (regular) ballot. Voters who have moved are urged to register the change of address on the website -'After providing acceptable proof of residence, you will be asked to complete a Registration Update Form...
- s2, medium: Possibly. 'More than half of states rely on signature matching to verify the identities of people who vote by mail. These states compare signatures they have on file (from voter registrations, ballot applications or the D.M.V.) with the ones voters put on their ballot envelopes. But the practice is not implemented consistently across states, or even within them.'
- s3, high: There are multiple layers of security in place for mail-in ballots, which are also known as “absentee” ballots in many states. All 50 states and the District of Columbia require a voter to sign a statement or affidavit when voting by mail, and some also require personal information such as birth dates, addresses and driver’s license numbers. The signature can then be compared with the voter’s signature on file, usually from a voter registration form. Eight states also require a witness signature, while three states require notarization, according to the National Conference of State Legislatures (NCSL). Alabama has perhaps the strictest rules, directing voters to submit copies of their IDs...
- s4, high: Envelopes are scanned and marked as “Received” in the VoteWA system, then sorted by precinct and district. Signatures are checked against voter registration records. Voters are contacted before processing if signature is missing or doesn’t match voter registration record. Envelopes are opened and security envelope/ sleeve removed. Second staffer removes ballot from security envelope/sleeve for processing. Ballots are reviewed for potential scanning issues like torn corners, then scanned and securely stored. Scanners are not connected to any form of network or internet. Ballots continue to be processed, cured, and tabulated until certification.
- s5, medium: Is voter fraud via mail ballots a widespread problem accross America? — No
- s6, medium: Joe Biden won with 317,323 to Donald Trumps 18,586.
- s7, medium: Donald Trump has been one of the main proponents of spreading disinformation about voter fraud accross the US in the Presidential elections, particularly on those involving mail ballots.

**Verdict**

Contradicted

**Cited sources**

s1, s2, s3, s4, s5, s6, s7

**Explanation**

there is no evidence that voter fraud is a problem with mail in ballots being send in error.

---

## 81. scifact-dev-54-claim_evaluation

Mark: yes

Reason: The evidence says AMPK activation lowers fibrotic activity and helps resolve lung fibrosis, which is the opposite of increasing it.

**Claim**

AMP-activated protein kinase (AMPK) activation increases inflammation-related fibrosis in the lungs.

**Context**

Scientific claim checked against cited abstracts.

**Evidence**

- s6, high: Pharmacological activation of AMPK in myofibroblasts from lungs of humans with IPF display lower fibrotic activity, along with enhanced mitochondrial biogenesis and normalization of sensitivity to apoptosis.
- s7, high: In a bleomycin model of lung fibrosis in mice, metformin therapeutically accelerates the resolution of well-established fibrosis in an AMPK-dependent manner.
- s8, high: These studies implicate deficient AMPK activation in non-resolving, pathologic fibrotic processes, and support a role for metformin (or other AMPK activators) to reverse established fibrosis by facilitating deactivation and apoptosis of myofibroblasts.

**Verdict**

Contradicted

**Cited sources**

s6, s7, s8

**Explanation**

The supplied evidence directly conflicts with the claim. s6 states: "Pharmacological activation of AMPK in myofibroblasts from lungs of humans with IPF display lower fibrotic activity, along with enhanced mitochondrial biogenesis and normalization of sensitivity to apoptosis."

---

## 82. vitaminc-dev-5ed50881c9e77c000848e5ab_1-claim_evaluation

Mark: no

Reason: The evidence describes Kellogg's as a company in Battle Creek. That does not support "Kellogg's is only an idea."

**Claim**

Kellogg 's is only an idea .

**Context**

Wikipedia page: Kellogg's.

**Evidence**

- s1, high: Kellogg 's is a possible name for the multinational food manufacturing company that is located in Battle Creek , Michigan , United States .

**Verdict**

Supported

**Cited sources**

s1

**Explanation**

The supplied evidence supports the complete claim. s1 states: "Kellogg 's is a possible name for the multinational food manufacturing company that is located in Battle Creek , Michigan , United States ."

---

## 83. fever-dev-42620-e2-claim_evaluation

Mark: yes

Reason: s1 says the experiment was funded by the Office of Naval Research, and s2 defines that office with the wording in the claim.

**Claim**

The Stanford prison experiment was funded by an organization that coordinates, executes, and promotes the science and technology programs of the U.S. Navy and Marine Corps.

**Context**

Claim checked against English Wikipedia.

**Evidence**

- s1, high: It was funded by the U.S. Office of Naval Research as an investigation into the causes of difficulties between guards and prisoners in the United States Navy and United States Marine Corps . U.S. Office of Naval Research Office of Naval Research United States Navy United States Navy United States Marine Corps United States Marine Corps
- s2, high: The Office of Naval Research ( ONR ) is an organization within the United States Department of the Navy that coordinates , executes , and promotes the science and technology programs of the U.S. Navy and Marine Corps through schools , universities , government laboratories , nonprofit organizations , and for-profit organizations . United States Department of the Navy United States Department of the Navy Marine Corps United States Marine Corps

**Verdict**

Supported

**Cited sources**

s1, s2

**Explanation**

The supplied evidence supports the complete claim. s1 states: "It was funded by the U.S. Office of Naval Research as an investigation into the causes of difficulties between guards and prisoners in the United States Navy and United States Marine Corps . U.S. Office of Naval..."

---

## 84. wice-test-test02178-claim_evaluation

Mark: no

Reason: s2 says the Satellite Tour was renamed in 1990. Neither excerpt says the tour was introduced in 1986, so the whole claim is not supported.

**Claim**

It was introduced in 1986 and was originally called the Satellite Tour, before being renamed with its present title in 1990.

**Context**

2018 Challenge Tour. Abstract.

**Evidence**

- s1, medium: Winter base of PGA European Tour set up at La Manga, Spain1986— Introduction of Associate, Temporary and Affiliated Memberships— Formation of PGA European Tour South office in Barcelona—
- s2, medium: Best nine results in three different countries to count— Apollo Week Training School first staged1990— PGA European Tour and Professional Golfers' Association announced formation of the Ryder Cup Joint Venture (21.11.90)— PGA European Satellite Tour renamed PGA European Challenge Tour— Challenge Tour Rankings required a minimum of five tournaments to qualify for inclusion— Establishment of the PGA European Tour Andalucian headquarters at San Roque, Spain— Qualifying School moved to Massane...

**Verdict**

Supported

**Cited sources**

s1, s2

**Explanation**

The supplied evidence supports the complete claim. s1 states: "Winter base of PGA European Tour set up at La Manga, Spain1986— Introduction of Associate, Temporary and Affiliated Memberships— Formation of PGA European Tour South office in Barcelona—"

---

## 85. scifact-dev-1202-claim_evaluation

Mark: no

Reason: The evidence says granuloma centers have a pro-inflammatory environment. The claim adds "in an immune cell" and says the center induces that response.

**Claim**

The center of the granuloma in an immune cell induces a pro-inflammatory immune response.

**Context**

Scientific claim checked against cited abstracts.

**Evidence**

- s5, high: We found that the centers of granulomas have a pro-inflammatory environment that is characterized by the presence of antimicrobial peptides, reactive oxygen species and pro-inflammatory eicosanoids.

**Verdict**

Supported

**Cited sources**

s5

**Explanation**

The supplied evidence supports the complete claim. s5 states: "We found that the centers of granulomas have a pro-inflammatory environment that is characterized by the presence of antimicrobial peptides, reactive oxygen species and pro-inflammatory eicosanoids."

---

## 86. averitec-dev-231-claim_evaluation

Mark: yes

Reason: 6.96 million is described as nearly 7 million, which supports "approximately 7 million."

**Claim**

Nigeria’s urban population at independence was approximately 7 million.

**Context**

Speaker: Muhammadu Buhari. Date: 1-10-2020. Location: NG

**Evidence**

- s1, medium: Data from the World Bank and the UN’s department of economic and social affairs shows Nigeria’s population was 45.1 million in 1960. That estimate was specifically for 1 July 1960, three months before independence day, the UN department told Africa Check.
- s2, medium: The report estimates Nigeria’s 1960 urban population at 6.96 million. Its nearly 7 million. Countries define urban in different ways, the UN’s population division says. Most – “nearly two thirds” – use an administrative definition “but almost all of them add an element such as population size, density, economic occupation or urban functions” to characterise urban areas.

**Verdict**

Supported

**Cited sources**

s1, s2

**Explanation**

this is true, the population was 6.96 million which is close enough to 7 million.

---

## 87. wice-test-test00060-claim_evaluation

Mark: yes

Reason: No evidence was supplied.

**Claim**

Ceremonies such as weddings, Namkaran naming ceremonies and Shnathi Puja are held in Vedic style by traditional Brahmins.

**Context**

Sri Radha Shyamasundar Mandir. Abstract.

**Evidence**

No evidence.

**Verdict**

Insufficient Evidence

**Cited sources**

(none)

**Explanation**

No evidence was supplied for this claim.

---

## 88. scifact-dev-907-claim_evaluation

Mark: yes

Reason: No evidence was supplied.

**Claim**

PGE 2 promotes intestinal tumor growth by altering the expression of tumor suppressing and DNA repair genes.

**Context**

Scientific claim checked against cited abstracts.

**Evidence**

No evidence.

**Verdict**

Insufficient Evidence

**Cited sources**

(none)

**Explanation**

No evidence was supplied for this claim.

---

## 89. ragtruth-test-15971-s2-claim_evaluation

Mark: yes

Reason: The passage says to cook the brats for about 30 minutes, remove the dish, and pour off beer that has not evaporated.

**Claim**

After 30 minutes, remove the bratwurst from the oven and pour off any excess beer.

**Context**

Briefly answer the following question: how long to bake bratwurst in the oven Bear in mind that your response should be strictly based on the following three passages: passage 1:Add sliced onion to the mixture. The initial stages of...

**Evidence**

- s1, medium: {'question': 'how long to bake bratwurst in the oven', 'passages': "passage 1:Add sliced onion to the mixture. The initial stages of cooking the onions in the beer will soften them and allow them to take on a slight bit of the flavor of the beer. Heat the oven to 350 F and place the casserole dish into the oven with the top removed. Allow the brats to cook for approximately 30 minutes. This should allow much of the beer to evaporate as it cooks. Remove the casserole dish from the oven and pour off any beer that has not evaporated. Leave about 1 cup of the liquid in the dish with the brats and onions.\n\npassage 2:Messages: 15,800. Location: Green Bay Wisconsin. Parboil the brats for 10 minutes, brown in the broiler, and serve the next day in a Nesco floating in beer and onions. PUrists will sneer at pre cooking but it's a necessity in this case. Works for us. Use Johnsonville if you can get them. They have a Stadium brat that is already pre cooked and very tasty.\n\npassage 3:Preheat the broiler. Place the bratwursts on a broiler pan. This step is important to collect the grease that will drip from the bratwursts, which will reduce any potential flare ups in the toaster oven. Put the bratwurst in the preheated toaster oven, but not too close to the heat source (lower level). Do not leave the bratwurst unattended, as they do have a tendency to flare up and will need immediate attention to avoid the flare up getting out of control. Turn the links about every 4 minutes. The bratwurst is done once the internal temperature with a meat thermometer reaches 160F. Check out...

**Verdict**

Supported

**Cited sources**

s1

**Explanation**

The retrieved source supports this sentence, and the sentence was not marked as conflicting with or missing from that source.

---

## 90. fever-dev-219281-claim_evaluation

Mark: yes

Reason: No evidence was supplied, so the label has to be Insufficient Evidence.

**Claim**

Capsicum chinense is native to France.

**Context**

Claim checked against English Wikipedia.

**Evidence**

No evidence.

**Verdict**

Insufficient Evidence

**Cited sources**

(none)

**Explanation**

No Wikipedia evidence was supplied for this claim.

---

## 91. averitec-dev-47-claim_evaluation

Mark: yes

Reason: One excerpt can be read as eliminating fracking, and two later excerpts say Biden ruled out banning it. The sources conflict.

**Claim**

Joe Biden said he wants to ban fracking in the US.

**Context**

Speaker: Charlie Kirk of the conservative student organization Turning Point USA. Date: 23-10-2020. Location: US

**Evidence**

- s1, medium: July 2019 BASH: Thank you, Mr. Vice President. Just to clarify, would there be any place for fossil fuels, including coal and fracking, in a Biden administration? BIDEN: No, we would -- we would work it out. We would make sure it's eliminated and no more subsidies for either one of those, either -- any fossil fuel.
- s2, medium: October 2020 “I have never said I oppose fracking.” Asked by the moderator whether he would rule out banning the practice, he said: “I do rule out banning fracking,”
- s3, medium: April 2020 On the key issue of the Shell petrochemical cracker plant and fracking for natural gas in this region, Jon Delano asked Biden if he would shut down the industry. “No, I would not shut down this industry. I know our Republican friends are trying to say I said that. I said I would not do any new leases on federal lands. Ninety percent of the leases are not on federal land, to begin with. I would make sure … the water is not being contaminated. But I would not shut it down, no.”

**Verdict**

Insufficient Evidence

**Cited sources**

s1, s2, s3

**Explanation**

Biden has said he would ban fracking and has also said he would rule out banning fracking.

---

## 92. fever-dev-31723-e0-claim_evaluation

Mark: yes

Reason: The evidence says the plane ditched in the Hudson River, which conflicts with the claim that it did not.

**Claim**

US Airways Flight 1549 did not land in the Hudson River.

**Context**

Claim checked against English Wikipedia.

**Evidence**

- s1, high: Unable to reach any airport , pilots Chesley Sullenberger and Jeffrey Skiles glided the plane to a ditching in the Hudson River off midtown Manhattan . Hudson River Hudson River Chesley Sullenberger Chesley Sullenberger ditching ditching midtown Manhattan midtown Manhattan

**Verdict**

Contradicted

**Cited sources**

s1

**Explanation**

The supplied evidence directly conflicts with the claim. s1 states: "Unable to reach any airport , pilots Chesley Sullenberger and Jeffrey Skiles glided the plane to a ditching in the Hudson River off midtown Manhattan . Hudson River Hudson River Chesley Sullenberger Chesley Sullenberger..."

---

## 93. vitaminc-test-5ebe6f2fc9e77c000840810e_3-claim_evaluation

Mark: no

Reason: The Hooligans are the tribe of Berk, so naming them instead of Berkians is not a direct conflict. The evidence never mentions Berkians, so it should be Insufficient Evidence.

**Claim**

Berkians will guard dragons ' secrets in the film How to Train Your Dragon : The Hidden World .

**Context**

Wikipedia page: How to Train Your Dragon-COLON- The Hidden World.

**Evidence**

- s1, high: Hiccup vows that Hooligans will guard the secret of dragons until humankind can co-exist peacefully with each other and dragons can return in peace.

**Verdict**

Contradicted

**Cited sources**

s1

**Explanation**

The supplied evidence directly conflicts with the claim. s1 states: "Hiccup vows that Hooligans will guard the secret of dragons until humankind can co-exist peacefully with each other and dragons can return in peace."

---

## 94. vitaminc-test-conflict-151018-claim_evaluation

Mark: yes

Reason: One source is below both numbers and the other is above both. They disagree, so the claim is not settled.

**Claim**

As of April 1 , 2020 , Washington had over 6,500 confirmed cases and more than 272 confirmed deaths .

**Context**

The same claim is paired with Wikipedia texts that disagree.

**Evidence**

- s1, high: Washington had 6,473 confirmed cases as of April 1 , 2020 and a total of 271 confirmed deaths . ( See table below ) .
- s2, high: Washington had 7,028 confirmed cases as of April 1 , 2020 and a total of 273 confirmed deaths . ( See table below ) .

**Verdict**

Insufficient Evidence

**Cited sources**

s1, s2

**Explanation**

The supplied Wikipedia texts disagree, so they do not settle the claim.

---

## 95. averitec-dev-377-claim_evaluation

Mark: yes

Reason: The evidence says authorities called the coordinated-Antifa-wildfire claim false.

**Claim**

Western Wildfires Are evidence Of A Coordinated Antifa Campaign To 'Burn The Country Down

**Context**

Speaker: AJ Hoover. Date: 10-9-2020. Location: US

**Evidence**

- s1, medium: Although authorities have reported at least two arrests for arson, they have specifically said the claim of an Antifa forest fire campaign is 100% false and repeatedly asked the public to stop spreading rumors. Those posting the claim have offered no evidence linking Antifa to the fires. The FBI's Portland office tweeted a statement making it clear the rumors were false.
- s2, medium: Antifa didn't set wildfires in Medford, Oregon. This is some crazy shit.

**Verdict**

Contradicted

**Cited sources**

s1, s2

**Explanation**

These claims were refuted by the police departments after arrests were made

---

## 96. scifact-dev-743-claim_evaluation

Mark: unsure

Reason: s9 does not name the outcome it measured (myocardial infarction), and "no effect was found" is not proof that macrolides do not protect. Contradicted depends on context outside the excerpt.

**Claim**

Macrolides protect against myocardial infarction.

**Context**

Scientific claim checked against cited abstracts.

**Evidence**

- s9, high: No effect was found for previous use of macrolides (primarily erythromycin), sulfonamides, penicillins, or cephalosporins.

**Verdict**

Contradicted

**Cited sources**

s9

**Explanation**

The supplied evidence directly conflicts with the claim. s9 states: "No effect was found for previous use of macrolides (primarily erythromycin), sulfonamides, penicillins, or cephalosporins."

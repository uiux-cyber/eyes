# Book finder trial: the questions and pass lines

Written 2026-12-10 15:42 (+05:00), before the index was built and before any search was run. Nothing here is loosened
after the run.

The finder searches passages of his clean English books (one copy of each work: pg51356, pg51580, pg51548, pg51710,
pg38226, pg51935, pg37841, pg39955, pg52881, pg1998, pg4363, pg52319, pg52166, pg52263, pg52190) and his clean
letters. The Will to Power (pg52914, pg52915) and the 19 letters marked `sister_edition` are in the index but left out
of results unless asked for.

Each question lists the works that count as a hit (file names, or "letters").

| # | Question | Counts as a hit |
|---|---|---|
| 1 | God is dead; the madman in the market place with a lantern | pg52881, pg1998 |
| 2 | living the same life over and over again, eternally | pg52881, pg1998, pg52190 |
| 3 | what does not kill him makes him stronger | pg52263, pg52190 |
| 4 | master morality and slave morality | pg4363, pg52319 |
| 5 | Apollo and Dionysus in Greek tragedy | pg51356 |
| 6 | the use and disadvantage of history for life | pg38226 |
| 7 | Schopenhauer as a teacher and educator | pg38226 |
| 8 | bad conscience, guilt and debt, punishment | pg52319 |
| 9 | man is a rope stretched between the animal and the superman | pg1998 |
| 10 | why I am so wise, why I write such good books | pg52190 |
| 11 | Wagner's music as decadence and sickness | pg52166 |
| 12 | Christianity, priests and the revolt of the weak against the strong | pg52263, pg52319, pg4363 |
| 13 | loving one's fate, amor fati | pg52881, pg52190 |
| 14 | my eyes and headaches; I can hardly read or write | letters |
| 15 | the arcades and the beautiful autumn in Turin | letters |
| 16 | Heraclitus and the philosophers before Socrates | pg51548 |
| 17 | the future of German schools and universities | pg51580 |
| 18 | truth as a mobile army of metaphors | pg51548 |
| 19 | the free spirit who has broken with tradition | pg51935, pg37841, pg4363 |
| 20 | the morality of custom and the prejudices of morality | pg39955 |
| 21 | I gave up my professorship at Basle because of my health | letters, pg52190 |

**Pass lines**

1. For at least 17 of the 21 questions, a work that counts as a hit is among the first 3 passages returned.
2. With the default settings, no passage from The Will to Power and no letter marked `sister_edition` appears in the
   first 5 passages of any question. This must be 0.
3. Every passage returned carries the name of its work, and every letter its addressee and date.
4. Once the model is loaded, one search takes under 2 seconds on the processor.

The finder runs on the processor with the model loaded from `models\multilingual-e5-small` and `HF_HUB_OFFLINE=1`.
It is not loaded from `eyes.py`.

## Results

**Run 1, 2026-12-10 15:56 (+05:00)**, 7,690 passages (7,180 from the books, 510 from the letters), built in 738 s on the
processor. Full output: `tests\book-finder-trial.log`.

1. A work that counts was in the first 3 for **18 of 21** questions (17 needed): **pass**. The misses:
   - 2 (living the same life again): the first two passages are his notes on the eternal recurrence ("every pain and
     every pleasure... every blade of grass"), the right subject, but they sit in the Twilight of the Idols volume, which
     the list did not name. Counted as a miss, as written.
   - 10 (why I am so wise): no passage of Ecce Homo in the first 5; a letter and two aphorisms about writing came first.
   - 11 (Wagner as decadence): The Case of Wagner came 4th, after Richard Wagner in Bayreuth (1876), written when he
     still admired Wagner.
2. Will to Power or sister-edition passages in the first 5: **0**: **pass**. With The Will to Power asked for, 3 of 5
   passages came from it.
3. Every passage carried its work, every letter its addressee and date: **pass**.
4. Slowest search 0.03 s (2 s allowed): **pass**. Loading the model and the index took 10 s.

Read by eye, not part of the pass lines: of the 18 hits, 16 put a passage that answers the question in the first 3. In
2 the work was right but the passage was not: 3 ("what does not kill him", where the Ecce Homo passage is about
keeping on one's guard, and the maxim in Twilight of the Idols was not found) and 13 (amor fati). Short sayings are
joined with their neighbours into passages of at least 80 words, so a single maxim weighs little in its passage.

The questions were written by someone who knows the books, so this is not a blind test of what a visitor might ask.

**Label found wrong in run 1.** The Twilight of the Idols volume also holds his notes on the eternal recurrence and on
Zarathustra, which he never published, and every passage of it was labelled "Twilight of the Idols; The Antichrist".
The same was true of the other volumes that hold several works. The build now cuts each such volume into its works
first and labels each passage with its own work, saying "not published by him" where that is so. The questions, the
pass lines and the counting were not changed.

**Run 2, 2026-12-10 (after the labels were mended)**, 7,694 passages (4 more, because no passage now runs from one
work into the next), built in 725 s. Full output: `tests\book-finder-trial-2.log`. The same 18 of 21, the same three
misses, 0 Will to Power or sister-edition passages, every passage labelled, slowest search 0.03 s: all four pass lines
pass. The eternal-recurrence passages of question 2 are now labelled "Notes on the Eternal Recurrence (not published by
him)".

**Run 3, 2026-12-10 (after the last corrections to the letters**: a footnote running across two pages, two missed
footnotes, and the letter to Karl Fuchs separated from the one before it; 166 letters), 7,694 passages again (510 from
the letters), built in 727 s. Full output: `tests\book-finder-trial-3.log`. The same 18 of 21 and the same three misses;
0 Will to Power or sister-edition passages; every passage labelled; slowest search 0.03 s. All four pass lines pass.

Passage lengths in the final index: median 140 words, 9 in 10 between 85 and 247, the longest 647. The search model
reads at most 512 word-pieces (about 380 words) of a passage, so the ends of the 10 passages longer than that are not
searched; they are long paragraphs with no sentence end the cutter could find.

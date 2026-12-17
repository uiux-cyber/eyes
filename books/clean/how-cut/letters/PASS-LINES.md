# Pass lines for the clean letters

Written 2026-12-10 15:30 (+05:00), before the cut was run. Source: `books\letters\selectedletterso00nietuoft_djvu.txt`
(sha256 0f0c99e2ee14793ac7840ec58ca5242ddf108045319913c4e20f348f011b79ce).

The clean copy passes only if all of these hold:

1. Every line that the program takes as the start of a letter has been read by eye, and so has every letter's last line.
2. The date lines and the opening greetings, counted separately from the headings, agree with the number of letters;
   every letter without a date line or a greeting is listed by name.
3. No running head ("SELECTED LETTERS OF", "FRIEDRICH NIETZSCHE 123") and no bare page number is left in the text.
4. No signature of Brandes, Burckhardt, Taine, Strindberg or von Bülow is left: letters written to him are not his words.
5. Every remaining "Translator", "E.F.N.", "Frau F", "my brother", "Note by", "Editor", "sister" (as a writer's
   remark), year after 1888 and square bracket has been read, and each one left is his own words.
6. Every remaining "Nietzsche" in the third person has been read, and each one left is his own words or a quotation
   inside his letter.
7. Nothing dated 3 January 1889 or later is in the clean copy. The letter of 31 December 1888 to Strindberg, signed
   "Nietzsche Caesar", stays in by the agreed date rule but is listed as one the user may want out.
8. Letters to his sister, and to his mother and sister together, are marked: his sister is known to have forged about
   30 letters, some by changing whom they were addressed to. They are left out of the book finder by default.
9. Words split at the end of a line are joined only where the joined word is in the vocabulary of his clean English
   books; every join is logged.

Measured, not a gate: how many words are not in that vocabulary, and how many words are plainly misread in 40 lines
picked at random with seed 20261210 before they are read. Without the page pictures this is a lower bound: a misreading
that makes another real word ("wanner" for "warmer") cannot be seen this way.

## Results (final copy, 2026-12-10 16:21 +05:00)

The final cut: 166 letters from him, 8,808 lines, 1,050 joins, 146 footnote numbers taken out.

1. **First and last lines read by eye:** done on the final copy, all 166. Two endings are as the book prints them: the
   letter to his sister of 25 January 1888 stops at "your" (no signature in the book), and in the letter to Peter Gast
   of 21 March 1888 a quotation breaks off in a scan error ("rude, but j>").
2. **Date lines and greetings:** every letter has a date. 6 have no date line of their own: in 5 the date shares the
   greeting's line and is set in the settings (to Seydlitz, Bale, 4 January 1878; to his mother, Sils-Maria, 24 August
   1881; to Peter Gast, Sils-Maria, 3 August 1883; to Peter Gast, 20 July 1886; to Peter Gast, Nice, 1 February 1888),
   and the note to Strindberg that the book prints undated between November and December 1888. 18 have no greeting
   line, because they open straight into the text ("Ah, dear friend, ...", "Hurrah! Friend!", "Forgive me, dear Sir,
   ..."), or because the scan misread the greeting ("MY VERY DEAR PROFESSOR r", "Dear Sir :" in small letters): to Rohde
   (3), Meysenbug, his mother and sister, Peter Gast (6), his sister (2), Burckhardt (2), Taine and Brandes (2). Each
   opening was read.
3. **Running heads and bare page numbers:** none left.
4. **Signatures of others:** none. Every run of five or more capital letters in the copy was listed (83 different ones)
   and read: greetings, his own signatures and titles of his.
5. **Editors' words:** none left. "Translator", "E.F.N.", "Frau F", "my brother", "Note by", "Editor", "sister", the years
   1889 to 1999 and square brackets were all read: what remains is his own words ("certainly not before 1901", "the
   Editor in Chief of the Journal des Debats", "my sister", "my brother-in-law"), and "[...]" or "[ ]" where the
   editors cut something out.
6. **Third-person "Nietzsche":** 12 left, all in his own sentences (quoting a reviewer, a newspaper, a hotel's visitors'
   list, his own title "Nietzsche contra Wagner").
7. **Nothing after 2 January 1889:** the latest letter kept is to Strindberg, 31 December 1888, signed "Nietzsche
   Caesar", listed in `books\LIST.md` as one you may want out.
8. **Sister letters:** 19 marked, left out of the book finder unless asked for.
9. **Joins:** all 1,050 logged; the hyphen joins, the joins of two real words and the joins of unknown words were read,
   and five wrong ones are blocked.

Measured: 973 of 68,080 lower-case words (1.4%) are not in his books' vocabulary; in the 40 lines picked with seed
20261210, 3 words plainly misread and 1 perhaps (about 1 in 100, a lower bound).

Found after the first round of these checks and mended: one footnote that runs on to the next page, two footnotes
whose numbers had been taken out of the text while the footnotes stayed, and one letter heading the scan printed in
mixed capitals (see `books\LIST.md`).

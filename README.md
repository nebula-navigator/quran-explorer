# Quran Explorer

A small static website: search and count words across the whole Quran, read any surah,
see a table of all 114 surahs, and read a set of findings about Surah Al-Kahf.
No build step and no server code. It is one `index.html` that loads `quran-simple.txt`, and
`quran-roots.txt` when Root or Dictionary word search is used.

## Put it on GitHub Pages

1. On github.com create a **new public repository** (for example `quran-explorer`).
   Name it exactly `YOUR-USERNAME.github.io` if you want the shorter address `https://YOUR-USERNAME.github.io/`.
2. Unzip this package, then in the repository choose **Add file → Upload files** and drag in
   `index.html`, `quran-simple.txt`, `quran-roots.txt`, `README.md`, `.nojekyll` and the `tools` folder. Commit to `main`.
   (GitHub does not unzip archives for you, and the files must sit at the top level, not in a folder.)
3. Open **Settings → Pages**. Under *Build and deployment* choose **Deploy from a branch**,
   branch `main`, folder `/ (root)`, then **Save**.
4. After a minute or two the site is at `https://YOUR-USERNAME.github.io/quran-explorer/`.
   Share that link. Searches can be shared too: use the "Copy link to this search" button.

Free GitHub accounts need the repository to be public for Pages.

## Preview on your own computer

Browsers block loading local files, so use a tiny web server from this folder:

    python3 -m http.server 8000

then open http://localhost:8000/

## The Quran text and its licence

The Arabic text is **Tanzil Quran Text (Simple)** from the Tanzil Project, <https://tanzil.net>,
licensed CC BY 3.0. The terms in the file's own notice are:

- the text may be used in any website or application provided the source (Tanzil Project) is clearly indicated and a link to tanzil.net is made;
- the text must not be changed;
- the copyright notice must be included with verbatim copies of the text.

`quran-simple.txt` is included here unchanged, with its notice at the end, and the page footer credits and
links Tanzil and shows the notice. Keep all three if you edit the site.

## Roots and lemmas and their licence

Root and Dictionary word (lemma) search use the **Quranic Arabic Corpus** morphology, version 0.4,
by Kais Dukes, <https://corpus.quran.com>, GNU General Public License, taken from the corrected
Arabic-script edition at <https://github.com/mustafa0x/quran-morphology>. Its terms allow use in any website
provided the Quranic Arabic Corpus is credited with a link to corpus.quran.com, and works derived from it must
reproduce its copyright notice. `quran-roots.txt` is such a derived work: it holds only the root and lemma of each word,
aligned to the Tanzil Simple text, with the corpus notice at the top. The page footer credits and links the corpus and
shows the notice. Keep these if you edit the site. Like the corpus, `quran-roots.txt` is distributed under the GNU GPL.

The corpus numbers words by the Uthmani text, which sometimes writes as one word what the Simple text writes as two
(يا أيها, ويا قوم, بعد ما, يا ابن أم). `tools/build_roots.py` aligns the two texts verse by verse, checks every aligned pair,
and writes `quran-roots.txt`. To rebuild it, download `quran-morphology.txt` from the repository above and run:

    python3 tools/build_roots.py quran-morphology.txt quran-simple.txt quran-roots.txt

## How counts are made

You can type in English. A built-in glossary of about 130 entries maps meanings and common spellings (heart, qalb, hereafter, Moses, al-kahf…) to the Arabic search, and other Latin spellings are transliterated and matched against words that actually occur in the Quran, with alternatives offered. The page always shows the Arabic it searched.

The default search counts a word family: the word with or without ال, attached و ف ب ك ل, and pronoun endings (ـه ـها ـهم ـكم ـنا ـي …). Plurals such as قلوب are different words, so add them with a comma (قلب، قلوب). Every written form found is listed and can be clicked out of the count, because some forms are homographs (for example جنة can mean garden or madness). Shared links keep those choices.

Two more modes use the corpus annotation. **Dictionary word** finds every form of the same lemma, plurals and verb
forms included (قلوب is counted under قَلْب). **Root** finds every word built on the same root (ق ل ب: قَلْب, انقَلَبَ, تَقَلُّب …).
A typed word is first looked up in the text to find its lemma or root, and a root can also be typed as letters (ق ل ب). In
these modes every word of a phrase is compared by its lemma or root, so the analysis happens before the phrase matching.
Words with no root, such as particles and pronouns, are compared by lemma. The words found are listed by lemma and can be
clicked out of the count. Checked against corpus.quran.com: root ق ل ب 168 (noun قَلْب 132), ك ت ب 319 (كِتاب 260), ص ب ر 103.

Counts are of written word forms with diacritics removed and alef/hamza variants merged. The basmala that Tanzil
prepends to verse 1 of each surah (except Al-Fatihah and At-Tawbah) is not counted. The Word family, Exact and Contains modes count written forms, not roots or lemmas,
so they give different numbers from the Root and Dictionary word modes. Verified in a headless browser against an
independent count: 6,236 verses, 77,800 words, 330,709 letters; Allah 2,698; dunya 115; akhira 115; insan 65; jinn 22; Isa 25; Adam 25.

The commentary on the Al-Kahf tab is independent work and may contain mistakes.

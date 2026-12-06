# Quran Explorer

A small static website: search and count words across the whole Quran, read any surah,
see a table of all 114 surahs, and read a set of findings about Surah Al-Kahf.
No build step and no server code. It is one `index.html` that loads `quran-simple.txt`.

## Put it on GitHub Pages

1. On github.com create a **new public repository** (for example `quran-explorer`).
   Name it exactly `YOUR-USERNAME.github.io` if you want the shorter address `https://YOUR-USERNAME.github.io/`.
2. Unzip this package, then in the repository choose **Add file → Upload files** and drag in
   `index.html`, `quran-simple.txt`, `README.md` and `.nojekyll`. Commit to `main`.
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

## How counts are made

You can type in English. A built-in glossary of about 130 entries maps meanings and common spellings (heart, qalb, hereafter, Moses, al-kahf…) to the Arabic search, and other Latin spellings are transliterated and matched against words that actually occur in the Quran, with alternatives offered. The page always shows the Arabic it searched.

The default search counts a word family: the word with or without ال, attached و ف ب ك ل, and pronoun endings (ـه ـها ـهم ـكم ـنا ـي …). Plurals such as قلوب are different words, so add them with a comma (قلب، قلوب). Every written form found is listed and can be clicked out of the count, because some forms are homographs (for example جنة can mean garden or madness). Shared links keep those choices.

Counts are of written word forms with diacritics removed and alef/hamza variants merged. The basmala that Tanzil
prepends to verse 1 of each surah (except Al-Fatihah and At-Tawbah) is not counted. This is not a morphological analysis,
so counting by root or dictionary lemma gives different numbers. Verified in a headless browser against an
independent count: 6,236 verses, 77,800 words, 330,709 letters; Allah 2,698; dunya 115; akhira 115; insan 65; jinn 22; Isa 25; Adam 25.

The commentary on the Al-Kahf tab is independent work and may contain mistakes.

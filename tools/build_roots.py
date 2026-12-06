#!/usr/bin/env python3
"""Build quran-roots.txt: the root and lemma of every word in quran-simple.txt.

Source of the annotation: the Quranic Arabic Corpus morphology (v0.4, Kais Dukes,
https://corpus.quran.com, GNU GPL), in the Arabic-script edition with corrections
published at https://github.com/mustafa0x/quran-morphology (file quran-morphology.txt).

The corpus numbers words by the Uthmani text, while this site uses Tanzil Simple,
which sometimes writes one Uthmani word as two (يا أيها, ويا قوم, بعد ما, إل ياسين ...).
So each verse is aligned word by word with a small dynamic program that compares
consonant skeletons, and every aligned pair is checked.

Usage:  python3 tools/build_roots.py quran-morphology.txt quran-simple.txt quran-roots.txt
"""
import re
import sys
from collections import defaultdict, Counter

# Same character classes as norm() in index.html
DIAC = re.compile('[ؐ-ًؚ-ٰٟۖ-ۭ࣓-ࣿـ]')


def norm(s):
    s = DIAC.sub('', s)
    s = re.sub('[أإآٱ]', 'ا', s).replace('ى', 'ي').replace('ة', 'ه')
    s = re.sub(r'[^ء-ي\s]', '', s)
    return re.sub(r'\s+', ' ', s).strip()


def skel(s):
    """Consonant skeleton: drop long vowels and hamza seats, which the two scripts spell differently."""
    return re.sub('[اويء ؤئ]', '', norm(s))


def edit(a, b):
    prev = list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i]
        for j in range(1, len(b) + 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (a[i - 1] != b[j - 1])))
        prev = cur
    return prev[-1]


BASMALA = ['بسم', 'الله', 'الرحمن', 'الرحيم']


def read_simple(path):
    verses = []  # (s, a, [token, ...] of tokens that count, basmala_count)
    for line in open(path, encoding='utf8'):
        line = line.rstrip('\n')
        if not line or line[0] == '#':
            continue
        s, a, t = line.split('|', 2)
        s, a = int(s), int(a)
        toks = [x for x in t.split(' ') if x and norm(x)]  # stand-alone pause marks have no letters
        nb = 0
        if a == 1 and s not in (1, 9):
            while nb < 4 and nb < len(toks) and norm(toks[nb]) == BASMALA[nb]:
                nb += 1
        verses.append((s, a, toks, nb))
    return verses


def read_morph(path):
    words = defaultdict(lambda: defaultdict(list))  # (s,a) -> w -> [segment]
    for line in open(path, encoding='utf8'):
        p = line.rstrip('\n').split('\t')
        if len(p) < 4 or p[0].startswith('#'):
            continue
        s, a, w, _ = map(int, p[0].split(':'))
        feats = p[3].split('|')
        seg = {'form': p[1], 'pos': p[2], 'root': '', 'lem': '',
               'affix': 'PREF' in feats or 'SUFF' in feats}
        for f in feats:
            if f.startswith('ROOT:'):
                seg['root'] = f[5:]
            elif f.startswith('LEM:'):
                seg['lem'] = f[4:]
        words[(s, a)][w].append(seg)
    return {k: [v[w] for w in sorted(v)] for k, v in words.items()}


def wform(segs):
    return ''.join(x['form'] for x in segs)


def align(toks, qwords):
    """Map Simple tokens to corpus words. Steps: 1:1, k:1 (k Simple tokens are one corpus word), 1:2."""
    n, m = len(toks), len(qwords)
    ts = [skel(t) for t in toks]
    qs = [skel(wform(w)) for w in qwords]
    INF = float('inf')
    best = [[INF] * (m + 1) for _ in range(n + 1)]
    back = [[None] * (m + 1) for _ in range(n + 1)]
    best[0][0] = 0
    for i in range(n + 1):
        for j in range(m + 1):
            c = best[i][j]
            if c == INF:
                continue
            steps = []
            if i < n and j < m:
                steps.append((1, 1, edit(ts[i], qs[j])))
            for k in (2, 3):
                if i + k <= n and j < m:
                    steps.append((k, 1, edit(''.join(ts[i:i + k]), qs[j]) + 0.5 * (k - 1)))
            if i < n and j + 2 <= m:
                steps.append((1, 2, edit(ts[i], qs[j] + qs[j + 1]) + 0.5))
            for di, dj, cost in steps:
                if c + cost < best[i + di][j + dj]:
                    best[i + di][j + dj] = c + cost
                    back[i + di][j + dj] = (di, dj, cost)
    groups = []
    i, j = n, m
    while i or j:
        di, dj, cost = back[i][j]
        groups.append((i - di, di, j - dj, dj, cost))
        i, j = i - di, j - dj
    return groups[::-1]


def split_segments(tok_list, segs):
    """Share the segments of one corpus word between the Simple tokens it was written as."""
    out, k = [], 0
    for t_i, tok in enumerate(tok_list):
        left = len(tok_list) - t_i - 1
        if left == 0:
            out.append(segs[k:])
            break
        target, got, take = len(norm(tok).replace(' ', '')), 0, []
        while k < len(segs) - left:
            ln = len(norm(segs[k]['form']).replace(' ', ''))
            if take and abs(got + ln - target) >= abs(got - target):
                break
            take.append(segs[k])
            got += ln
            k += 1
        out.append(take)
    while len(out) < len(tok_list):
        out.append([])
    return out


def pick(segs):
    """Root from the segment that carries ROOT; lemma from the stem, not from an affix."""
    root = next((x['root'] for x in segs if x['root']), '')
    stem = next((x for x in segs if x['root']), None) \
        or next((x for x in segs if x['lem'] and not x['affix']), None)
    if stem:
        return root, stem['lem']
    # pronouns such as هو and هم carry no LEM: the written form is their dictionary form
    bare = next((x for x in segs if not x['affix'] and norm(x['form'])), None)
    if bare:
        return root, bare['form']
    any_lem = next((x for x in segs if x['lem']), None)
    return root, (any_lem['lem'] if any_lem else '')


NOTICE = """# Roots and lemmas for each word of quran-simple.txt, derived from:
#
#  Quranic Arabic Corpus (Version 0.4)
#  Copyright (C) 2011 Kais Dukes
#  License: GNU General Public License
#
#  The Quranic Arabic Corpus includes syntactic and morphological
#  annotation of the Quran, and builds on the verified Arabic text
#  distributed by the Tanzil project.
#
#  TERMS OF USE:
#
#  - Permission is granted to copy and distribute verbatim copies
#    of this file, but CHANGING IT IS NOT ALLOWED.
#
#  - This annotation can be used in any website or application,
#    provided its source (the Quranic Arabic Corpus) is clearly
#    indicated, and a link is made to http://corpus.quran.com to enable
#    users to keep track of changes.
#
#  - This copyright notice shall be included in all verbatim copies
#    of the text, and shall be reproduced appropriately in all works
#    derived from or containing substantial portion of this file.
#
#  Please check updates at: http://corpus.quran.com/download
#
# Taken from the Arabic-script edition with corrections at
# https://github.com/mustafa0x/quran-morphology and aligned to the
# Tanzil Simple text by tools/build_roots.py.
#
# Format: line R lists roots, line L lists lemmas (tab separated, numbered from 1).
# Then one line per verse: surah|verse|root.lemma root.lemma ...  (base 36, 0 = none),
# one pair for each word of the verse that has letters, basmala words included (as 0.0).
"""


def main(morph_path, simple_path, out_path):
    verses = read_simple(simple_path)
    morph = read_morph(morph_path)
    roots, lems = {}, {}

    def rid(x, table):
        if not x:
            return 0
        if x not in table:
            table[x] = len(table) + 1
        return table[x]

    lines, kinds, review = [], Counter(), []
    for s, a, toks, nb in verses:
        body = toks[nb:]
        qw = morph[(s, a)]
        pairs = [(0, 0)] * nb
        for ti, tn, qi, qn, cost in align(body, qw):
            kinds[(tn, qn)] += 1
            group_toks = body[ti:ti + tn]
            if qn == 2:
                segs_by_tok = [qw[qi] + qw[qi + 1]]
            else:
                segs_by_tok = split_segments(group_toks, qw[qi])
            limit = 1 if tn == 1 and qn == 1 else 0.5 * (tn - 1) + 2
            if cost > limit:
                review.append((s, a, ' '.join(group_toks), ' + '.join(wform(qw[q]) for q in range(qi, qi + qn)), cost))
            for segs in segs_by_tok:
                r, l = pick(segs)
                pairs.append((rid(r, roots), rid(l, lems)))
        assert len(pairs) == len(toks), (s, a)
        lines.append('%d|%d|%s' % (s, a, ' '.join(
            '%s.%s' % (b36(r), b36(l)) for r, l in pairs)))

    with open(out_path, 'w', encoding='utf8') as f:
        f.write(NOTICE)
        f.write('R\t' + '\t'.join(sorted(roots, key=roots.get)) + '\n')
        f.write('L\t' + '\t'.join(sorted(lems, key=lems.get)) + '\n')
        f.write('\n'.join(lines) + '\n')

    print('alignment steps (simple:corpus):', dict(kinds), file=sys.stderr)
    print('roots', len(roots), 'lemmas', len(lems), file=sys.stderr)
    print('pairs to review:', len(review), file=sys.stderr)
    for x in review:
        print('  ', x, file=sys.stderr)


def b36(n):
    d = '0123456789abcdefghijklmnopqrstuvwxyz'
    out = ''
    while True:
        n, r = divmod(n, 36)
        out = d[r] + out
        if not n:
            return out


if __name__ == '__main__':
    main(*sys.argv[1:4])

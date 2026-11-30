#!/usr/bin/env python3
"""Generate the item lists for materials.tex (and items.csv) from the PCIbex script.

Usage:  python3 make-materials.py
Reads   ../pcibex/reading_main.js   (items)
        glosses.txt                            (word-by-word glosses and translations)
Writes  items.csv, items-1a.tex, items-1b.tex, items-fillers.tex
"""
import csv
import re
from collections import OrderedDict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "pcibex" / "reading_main.js"
GLOSSES = HERE / "glosses.txt"

# Grammatical gender of NI head nouns that differs from the pronoun's gender.
NOUN_GENDER = {"Date": "n"}

ADVERBS = {
    "Zum Glück": "luckily", "Vielleicht": "maybe", "Erfreulicherweise": "happily",
    "Eventuell": "possibly", "Wie erwartet": "as expected", "Möglicherweise": "possibly",
    "Tatsächlich": "indeed", "Womöglich": "possibly", "Lustigerweise": "funnily",
    "Unter Umständen": "possibly", "Überraschenderweise": "surprisingly",
    "Verständlicherweise": "understandably", "Komischerweise": "strangely",
}


# ---------------------------------------------------------------- input
def parse(path):
    items = []
    pat = re.compile(r"\s*\[\['((?:target1[ab]|filler)_[^']+)',(\d+)\]")
    for line in open(path, encoding="utf-8"):
        m = pat.match(line)
        if not m:
            continue
        d = dict(label=m.group(1), group=int(m.group(2)),
                 context=re.search(r'dialogeSentence">(.*?)</p>', line).group(1).strip(),
                 target=re.search(r's:"(.*?)"', line).group(1).strip(),
                 question="", answers="", correct="")
        q = re.search(r'\{q:"(.*?)", as:\[(.*?)\].*?hasCorrect:"(.*?)"', line)
        if q:
            d["question"] = q.group(1).strip()
            d["answers"] = " | ".join(re.findall(r"'(.*?)'", q.group(2)))
            d["correct"] = q.group(3).strip()
        items.append(d)
    return items


def read_glosses(path):
    lines = [l.rstrip("\n") for l in open(path, encoding="utf-8") if not l.startswith("#")]
    blocks, cur = {}, []
    for l in lines + [""]:
        if l.strip():
            cur.append(l.strip())
        elif cur:
            assert len(cur) == 3, cur
            de, gl, tr = cur
            assert len(de.split()) == len(gl.split()), f"token mismatch:\n{de}\n{gl}"
            blocks[de] = (gl.split(), tr)
            cur = []
    return blocks


# ---------------------------------------------------------------- formatting
def tex(s):
    for a, b in [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"),
                 ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}")]:
        s = s.replace(a, b)
    return s


def sub(word, g):
    """Gender subscript, keeping trailing punctuation outside."""
    m = re.match(r"^(.*?)([.,;:!?]*)$", word)
    return f"{m.group(1)}$_{g}${m.group(2)}"


def gfeat(tok):
    """Set all-caps feature labels (IND, IRR, REFL, SBJV) in small caps."""
    return ".".join(r"\textsc{%s}" % p.lower() if p.isalpha() and p.isupper() and len(p) >= 3 else tex(p)
                    for p in tok.split("."))


def lab(x, label=""):
    return f"{x} (\\textsc{{{label}}})" if label else x


def gwalt(de_a, de_b, gl_a, gl_b, punct=""):
    """Alternation box: braces and bar aligned in the German and gloss rows."""
    return f"\\gwalt{{{de_a}}}{{{de_b}}}{{{gl_a}}}{{{gl_b}}}{{{punct}}}"


def translation(tr):
    tr = tex(tr)
    tr = re.sub(r"\\\{(.*?) \| (.*?)\\\}", r"\\{\\,\1 $|$ \2\\,\\}", tr)
    return f"`{tr}'"


class Sentence:
    """German words + glosses with per-word markup."""

    def __init__(self, words, glosses):
        assert len(words) == len(glosses), (words, glosses)
        self.de = [tex(w) for w in words]
        self.gl = list(glosses)
        self.gl_tex = [None] * len(glosses)
        self.underline = set()
        self.subs = {}
        self.alts = {}

    def alternation(self, i, de_a, de_b, punct=""):
        ga, gb = self.gl[i].split("|")
        self.alts[i] = gwalt(de_a, de_b, gfeat(ga), gfeat(gb), punct)

    def subscript(self, i, g):
        self.subs[i] = g
        self.gl_tex[i] = sub(gfeat(self.gl[i]), g)

    def render(self, prefix=""):
        boxes = [prefix] if prefix else []
        for i, (d, g) in enumerate(zip(self.de, self.gl)):
            if i in self.alts:
                boxes.append(self.alts[i])
                continue
            gt = self.gl_tex[i] if self.gl_tex[i] is not None else gfeat(g)
            m = re.match(r"^(.*?)([.,;:!?]*)$", d)
            word, punct = m.group(1), m.group(2)
            de = f"\\emph{{{word}}}"
            if i in self.underline:
                de = f"\\underline{{{de}}}"
            if i in self.subs:
                de += f"$_{self.subs[i]}$"
            de += punct
            boxes.append(f"\\gw{{{de}}}{{{gt}}}")
        return "\\glossed{" + " ".join(boxes) + "}"


def glossed(blocks, sentence):
    gl, tr = blocks[sentence]
    return Sentence(sentence.split(), gl), tr


def question_block(versions, labels):
    versions = [v for v in versions if v[1]]
    if not versions:
        return []
    groups = OrderedDict()
    for lab, q, ans, cor in versions:
        groups.setdefault((q, ans, cor), []).append(lab)
    rows, first = [], True
    for (q, ans, cor), labs in groups.items():
        cond = "" if len(groups) == 1 else ", ".join(labels.get(l, l) for l in labs)
        answers = " \\enspace/\\enspace ".join(
            (f"\\emph{{{tex(a)}}}\\,\\checkmark" if a == cor else f"\\emph{{{tex(a)}}}")
            for a in ans.split(" | "))
        head = "\\textbf{Question:}" if first else ""
        rows.append(f"{head} & \\emph{{{tex(q)}}}\\newline{{\\footnotesize Answers: {answers}}} & {cond} \\\\")
        first = False
    return rows


def item_table(rows):
    return ("\\begin{tabularx}{\\linewidth}[t]{@{}l@{\\enspace}>{\\raggedright\\arraybackslash}X@{\\enspace}r@{}}\n"
            + "\n".join(rows) + "\n\\end{tabularx}")


def sentence_rows(label, rendered, tr, cond=""):
    return [f"{label} & {rendered} & {cond} \\\\",
            f" & {translation(tr)} & \\\\[\\sentskip]"]


def gender_of(pron):
    return {"er": "m", "sie": "f"}[pron]


def other(g):
    return {"m": "f", "f": "m"}[g]


def subject_index(toks):
    h = toks.index("hat")
    return h - 1 if h == 1 else h + 1


# ---------------------------------------------------------------- Exp. 1A
def make_1a(items, blocks):
    d = {i["label"]: i for i in items}
    nums = sorted({int(l.rsplit("_", 1)[1]) for l in d if l.startswith("target1a")})
    labels = {"NI_factual": "\\textsc{ni ver}", "NI_hypothetical": "\\textsc{ni nver}",
              "name_factual": "\\textsc{pn ver}", "name_hypothetical": "\\textsc{pn nver}"}
    out = []
    for n in nums:
        g = {c: d[f"target1a_{c}_{n}"] for c in labels}
        tf, th = g["NI_factual"]["target"].split(), g["NI_hypothetical"]["target"].split()
        k = next(i for i, (a, b) in enumerate(zip(tf, th)) if a != b)
        gen = gender_of(tf[k + 1])

        t, ttr = glossed(blocks, g["NI_factual"]["target"])
        t.alternation(k, lab(f"\\emph{{\\textbf{{{tex(tf[k])}}}}}", "ver"),
                      lab(f"\\emph{{\\textbf{{{tex(th[k])}}}}}", "nver"))
        t.subscript(k + 1, gen)
        t.underline.add(k + 1)

        ni, nitr = glossed(blocks, g["NI_factual"]["context"])
        w = g["NI_factual"]["context"].split()
        ni.subscript(subject_index(w), other(gen))
        i = next(j for j, x in enumerate(w) if x.lower().startswith("kein"))
        h = next(j for j in range(i + 1, len(w)) if w[j][:1].isupper())
        ni.subscript(h, NOUN_GENDER.get(w[h].rstrip(".,"), gen))
        ni.underline.update(range(i, h + 1))

        pn, pntr = glossed(blocks, g["name_factual"]["context"])
        w = g["name_factual"]["context"].split()
        s = subject_index(w)
        pn.subscript(s, other(gen))
        p = next(j for j in range(s + 1, len(w)) if w[j][:1].isupper())
        pn.subscript(p, gen)
        pn.underline.add(p)

        rows = (sentence_rows("\\textbf{Context:}", ni.render(), nitr, "\\textsc{ni}")
                + sentence_rows("", pn.render(), pntr, "\\textsc{pn}")
                + sentence_rows("\\textbf{Target:}", t.render(), ttr))
        rows += question_block([(c, g[c]["question"], g[c]["answers"], g[c]["correct"]) for c in labels], labels)
        out.append(f"\\ex. \\label{{e1a:{n}}}\n{item_table(rows)}\n\n")
    return "\n".join(out)


# ---------------------------------------------------------------- Exp. 1B
def make_1b(items, blocks):
    d = {i["label"]: i for i in items}
    nums = sorted({int(l.rsplit("_", 1)[1]) for l in d if l.startswith("target1b")})
    labels = {"F_has": "\\textsc{ver ver}", "F_would": "\\textsc{ver nver}",
              "NF_has": "\\textsc{nver ver}", "NF_would": "\\textsc{nver nver}"}
    out = []
    for idx, n in enumerate(nums, 1):
        g = {c: d[f"target1b_{c}_{n}"] for c in labels}
        adv_f, rest = g["F_has"]["context"].split(" hat ", 1)
        adv_nf = g["NF_has"]["context"].split(" hat ", 1)[0]
        th, tw = g["F_has"]["target"].split(), g["F_would"]["target"].split()
        diff = [i for i, (a, b) in enumerate(zip(th, tw)) if a != b]
        k = diff[0]
        gen = gender_of(th[k + 1])

        c, ctr = glossed(blocks, "hat " + rest)
        w = ("hat " + rest).split()
        c.subscript(1, other(gen))
        i = next(j for j, x in enumerate(w) if x.lower().startswith("ein"))
        h = next(j for j in range(i + 1, len(w)) if w[j][:1].isupper())
        c.subscript(h, gen)
        c.underline.update(range(i, h + 1))
        adv_box = gwalt(lab(f"\\emph{{{tex(adv_f)}}}", "ver"), lab(f"\\emph{{{tex(adv_nf)}}}", "nver"),
                        ADVERBS[adv_f], ADVERBS[adv_nf])

        t, ttr = glossed(blocks, g["F_has"]["target"])
        for j, pos in enumerate(diff):
            if j == 0:
                t.alternation(pos, lab(f"\\emph{{\\textbf{{{tex(th[pos])}}}}}", "ver"),
                              lab(f"\\emph{{\\textbf{{{tex(tw[pos])}}}}}", "nver"))
            else:
                trail = re.match(r"^.*?([.,]*)$", th[pos]).group(1)
                t.alternation(pos, f"\\emph{{{tex(th[pos].rstrip('.,'))}}}",
                              f"\\emph{{{tex(tw[pos].rstrip('.,'))}}}", trail)
        t.subscript(k + 1, gen)
        t.underline.add(k + 1)

        rows = (sentence_rows("\\textbf{Context:}", c.render(adv_box), ctr)
                + sentence_rows("\\textbf{Target:}", t.render(), ttr))
        rows += question_block([(c_, g[c_]["question"], g[c_]["answers"], g[c_]["correct"]) for c_ in labels], labels)
        out.append(f"\\ex. \\label{{e1b:{idx}}}\n{item_table(rows)}\n\n")
    return "\n".join(out)


# ---------------------------------------------------------------- Fillers
def make_fillers(items, blocks):
    out = {}
    for i in items:
        if not i["label"].startswith("filler"):
            continue
        _, cls, n = i["label"].split("_")
        c, ctr = glossed(blocks, i["context"])
        t, ttr = glossed(blocks, i["target"])
        rows = (sentence_rows("\\textbf{Context:}", c.render(), ctr)
                + sentence_rows("\\textbf{Target:}", t.render(), ttr))
        rows += question_block([("all", i["question"], i["answers"], i["correct"])], {})
        out.setdefault(cls, []).append(
            f"\\setcounter{{ExNo}}{{{int(n) - 1}}}\n\\ex. \\label{{filler:{n}}}\n{item_table(rows)}\n\n")
    names = {"good": "Good fillers", "medium": "Medium fillers", "bad": "Bad fillers"}
    return "\n".join(f"\\subsection{{{names[c]}}}\n\n" + "\n".join(out[c]) for c in ["good", "medium", "bad"])


# ---------------------------------------------------------------- items.csv
CSV_FIELDS = ["section", "factor1", "factor2", "item", "pcibex_label", "pcibex_item",
              "context", "target", "question", "answers", "correct"]
FACTORS = {"NI": "NI", "name": "name", "factual": "factual", "hypothetical": "hypothetical",
           "F": "veridical", "NF": "nonveridical", "has": "has", "would": "would"}


def csv_rows(items):
    """One row per item and condition; `item` matches the numbering in materials.pdf."""
    nums_1b = sorted({int(i["label"].rsplit("_", 1)[1]) for i in items if i["label"].startswith("target1b")})
    rows = []
    for i in items:
        parts = i["label"].split("_")
        n = int(parts[-1])
        if parts[0] == "filler":
            f1, f2, item = parts[1], "NA", n
        else:
            f1, f2 = FACTORS[parts[1]], FACTORS[parts[2]]
            item = nums_1b.index(n) + 1 if parts[0] == "target1b" else n
        rows.append(dict(section=parts[0], factor1=f1, factor2=f2, item=item,
                         pcibex_label=i["label"], pcibex_item=i["group"],
                         **{k: i[k] for k in ["context", "target", "question", "answers", "correct"]}))
    order = {"target1a": 0, "target1b": 1, "filler": 2}
    return sorted(rows, key=lambda r: (order[r["section"]], r["item"], r["factor1"], r["factor2"]))


if __name__ == "__main__":
    items = parse(SCRIPT)
    blocks = read_glosses(GLOSSES)
    with open(HERE / "items.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=CSV_FIELDS)
        w.writeheader()
        w.writerows(csv_rows(items))
    (HERE / "items-1a.tex").write_text(make_1a(items, blocks), encoding="utf-8")
    (HERE / "items-1b.tex").write_text(make_1b(items, blocks), encoding="utf-8")
    (HERE / "items-fillers.tex").write_text(make_fillers(items, blocks), encoding="utf-8")
    print(f"{len(items)} items written, {len(blocks)} glossed sentences")

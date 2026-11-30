"""Play test R11, package B: the console checks N-R before / after, three seeds, as one picture (reports/PLAYTEST_B.md).
    python3 tests/people/playtest_b_chart.py map_dc/coronado/city_kit/review/playtest_r11/fixed_B"""
import re, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = sys.argv[1]
PAT = [("N: people whose body turned\na full circle on the spot", r"N\. .*?(\d+) people, worst"),
       ("O: people standing in a\ndoorway over 3 s", r"O\. .*?\((\d+) people"),
       ("P: people appearing in\nview within 70 m", r"P\. nobody appears \((\d+)\)"),
       ("P: people vanishing in\nview within 70 m", r"or vanishes \((\d+)\)"),
       ("Q: people within 100 m NOT\nlooking at a low jet", None),
       ("R: people in a runner's way\nNOT clear a metre before him", None)]
def nums(path):
    s = open(path).read(); out = []
    for name, p in PAT:
        if p: out.append(int(re.search(p, s).group(1)))
        elif name.startswith("Q"):
            m = re.search(r"Q\. .*?: (\d+) of (\d+) people", s); out.append(int(m.group(2)) - int(m.group(1)))
        else:
            m = re.search(r"R\. .*?of (\d+) people .*?, (\d+) were clear", s); out.append(int(m.group(1)) - int(m.group(2)))
    return out
fig, axs = plt.subplots(1, len(PAT), figsize=(3.0 * len(PAT), 3.6))
for k, (name, _) in enumerate(PAT):
    b = [nums("%s/console_B_before_seed%d.txt" % (d, s))[k] for s in (1, 2, 3)]
    a = [nums("%s/console_B_after_seed%d.txt" % (d, s))[k] for s in (1, 2, 3)]
    ax = axs[k]
    ax.bar([0, 1, 2], b, 0.38, color="#c0504d", label="before")
    ax.bar([0.4, 1.4, 2.4], a, 0.38, color="#4f81bd", label="after")
    for x, v in list(zip([0, 1, 2], b)) + list(zip([0.4, 1.4, 2.4], a)): ax.text(x, v, str(v), ha="center", va="bottom", fontsize=7)
    ax.set_xticks([0.2, 1.2, 2.2]); ax.set_xticklabels(["seed 1", "seed 2", "seed 3"], fontsize=7)
    ax.set_title(name, fontsize=8)
axs[0].legend(fontsize=7)
fig.suptitle("Package B, console crowd test N-R (game setting: street life, rounds, 200 people at density 3, the player walking a busy pavement, 2 x 8 min)", fontsize=9)
fig.tight_layout(); fig.savefig(d + "/checks_before_after.png", dpi=110)

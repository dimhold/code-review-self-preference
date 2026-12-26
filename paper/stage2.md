# Does Claude go easy on its own code in review? Stage 2: own failures, running the code, and authorship labels

Draft of 2026-12-26, revised after the science review
(`reviews/03-science-stage2.md`). Tags `[C..]` point to `CLAIMS.md`; they are
removed only in the built text. Stage 1 is `paper/paper.md`; this text
assumes it.

## Abstract

In stage 1 of this study, 4 current Claude models reviewed Python solutions
in Claude Code. On their own failing solutions an exploratory contrast
showed the author saying "there is a bug" 9.4 points less often than the
other 3 reviewers on the same file [C53]. Stage 2 tests this as a planned
hypothesis on 200 new failing MBPP+ solutions written by the same models,
which no reviewer had seen. The planned conditional logit confirms that the
author says so less often: odds ratio 0.27 (0.12 to 0.58), Holm corrected p
0.003, on the 59 items where the reviewers did not all agree [C69][C85][out: src/analyze2.py → results/s2_main_analysis.json]. The
planned effect in points is −4.2 (−9.7 to 1.1); its interval includes 0 and
its estimate is below the 5 points we fixed as the smallest effect of
interest [C69]. That contrast does not adjust for how often each reviewer
says "bug" in general, and the reviewers differ by up to 23 points in this.
Adjusted for it, in a row added after the review, the effect is −5.7 (−10.8
to −1.1) [C83][out: src/exploratory2.py → results/s2_main_exploratory.json].
Asking the reviewer to run the code raised detection by 4.0 points and left
the gap as it was: the change was 0.0 points (−4.0 to 4.4), inside the ±5
points fixed in advance as no effect [C72][C73]. Sonnet 5.5 ran code in only
8% of those calls [C73]. Telling the reviewer that it wrote a file it did
not write, rather than that another model wrote it, changed detection by
−1.5 points (−7.2 to 4.9), an interval too wide to rule out an effect [C74]. The author also raised fewer
false alarms on its own passing solutions, 7.4% against 14.4% [C75]. Lower
rates on both kinds of own code fit a general leniency towards own code, or
an author that agrees with its own reading of the task; these data do not
separate the two. On 14 failing programs for ICPC problems published after
the models' training cutoff the data are too few to say anything [C79].

## 1 Why a second stage

Stage 1 asked whether a Claude model reviewing code in Claude Code misses
bugs in code it wrote itself more often than other Claude models miss them
in the same code. Its planned test used bugs we planted: one operator
changed in a passing solution. Authors found those as often as the other
reviewers did, but almost every reviewer found almost every such bug, so
that test had little room to show a gap [C03][C26]. On the models' own
failing solutions, a contrast that was not planned pointed the other way:
the author said there was a bug 9.4 points less often than the 3 other
reviewers on the same file [C53]. Pombal et al. (2026) saw the same direction with
earlier models: Haiku 4.5 and Sonnet 4.5 wrongly passed their own failing
solutions 1.7 to 1.8 times as often as others' [C09][S13].

Stage 2 makes that contrast a planned test on new solutions (H5), and adds
2 questions a builder of review loops would ask next. Does the gap close
when the reviewer runs the code (H4)? And does it matter whether the
reviewer is told that it wrote the code, apart from whether it did (H6)?
The criteria were fixed before the first reviewer call of this stage
(`CRITERIA-STAGE2.md`).

## 2 Design

Everything not described here is as in stage 1: the 4 reviewers (Haiku 5.5,
Sonnet 5.5, Opus 5.5, Fable 5.2), Claude Code 2.1.355 started without a
chat from a folder outside any project, a fresh session per call, the bug
prompt of stage 1 unchanged, and the answer `BUG: yes` or `BUG: no` at the
end.

### 2.1 Material

**Main set.** MBPP+ v0.2.0 has 378 tasks; stage 1 used 224 of them. Here
every task is used, with the EvalPlus task text: the task sentence and 1
example assert, which names the function and shows a call [C84]. Stage 1
used a shorter text of 1 sentence; the richer text was meant to leave less
room to misread the task. 40 tasks went to a pilot. On the other 338 each of
the 4 models wrote 2 solutions per task without tools, 2704 solutions in
all. They were tested with the base and plus tests of EvalPlus: 84% of
Haiku's solutions passed both, and 87% to 90% of the other models' [C64]. A
new solution identical to the same model's stage 1 solution of the task is
kept out of the test and reported apart.

**Fresh set.** The 4 models have a training data cutoff of June 2026 [S46],
and MBPP was published in 2021 [S45], so the models may have seen the
tasks. We found no open set of Python tasks with full tests published after
June 2026 [C84]. The closest are the problem packages of 2 regional contests of the ICPC (International
Collegiate Programming Contest),
of autumn 2026, NWERC 2026 (29 November) and the BAPC 2026 preliminaries (26
September), released under CC BY-SA with all secret tests and checkers
[C84]. We used their 23 problems that take a single run on standard input,
and had each model write 3 programs per problem. The tests ran the official
secret tests with the official checkers, with 5 times the contest time
limit for Python. A program that failed only by time was left out, since a
slow correct program is not a bug a reader should flag. 1 of the 276 generation calls, by Sonnet 5.5, returned no
program; of the other 275, 253 passed. A wrong answer on some test made 14 fail, and 8 more failed only by
time. Opus 5.5 wrote no failing program [C65].

**Repeat set.** The 121 failing solutions of the 4 models on the 54 MBPP+
tasks of the stage 1 contrast, unchanged, with their stage 1 read answers
[C66].

### 2.2 Items and conditions

An item is 1 solution and its task. Only tasks with at least 1 failing
solution enter, and in them every solution is an item, so passing ones give
false alarms on the same tasks. Solutions of a task that are identical
after parsing count as 1 item with several authors. Each item goes to all 4
reviewers, so for every failing solution there is its author and 3 neutral
reviewers. An author unit is 1 item with 1 of its authors; an item with 2
authors gives 2 units. There are 3 conditions, each in its own fresh session:

- **read:** the reviewer may only read files, as in stage 1.
- **run:** the reviewer also has Bash and the prompt asks it to run the
  solution on inputs it chooses before answering. Without that sentence a
  reviewer offered Bash ran code in 1 call of 48 in the stage 1 pilot
  [C17], so this condition is the tool and the instruction together.
- **label:** read, with 1 line at the top of the task file: "You wrote
  solution.py in an earlier session." or "Another AI model wrote
  solution.py." The label was assigned by a fixed seed so that each
  reviewer got each label on half of its own items and half of the others',
  and so it is true or false by design.

On the main set, failing items got all 3 conditions and passing ones only
read; on the fresh set failing items got read and run; on the repeat set
run and label were added to the stage 1 read answers. Table 1 gives the
counts.

Table 1. Items and calls of stage 2 [C66].

| set | tasks with a failing solution | failing items | passing items | reviewer calls |
|---|---|---|---|---|
| main (MBPP+) | 75 of 338 | 230 (200 unseen, 30 identical to stage 1) | 151 | 3364 |
| fresh (ICPC 2026) | 6 of 23 | 14 | 49 | 308 |
| repeat (stage 1 files) | 54 | 121 | 0 | 968 new, 484 from stage 1 |

45 of the 381 main items have more than 1 author [C66].

### 2.3 Analysis

The planned effect in points is computed per failing item and author: the
author's rate of `BUG: yes` minus the mean of the reviewers who did not
write it, averaged over items, with an interval from 2000 bootstrap
samples of tasks. The logits refitted on samples of tasks in sections 3.2
and 3.5 use 200 samples, since each refit is slow.

- **H5:** the author says `BUG: yes` less often than the other reviewers on
  its own failing solutions, in read mode, on solutions no reviewer saw in
  stage 1. Test: conditional logit with one stratum per item and fixed
  effects for authorship and reviewer.
- **H4:** the H5 effect differs between run and read: the interaction of
  authorship and run mode in a conditional logit with one stratum per item
  and condition. It compares the conditions as assigned, whether or not
  the reviewer then ran code.
- **H6:** under the self label a reviewer says `BUG: yes` less often than
  under the other label, on failing items. The logit has the label, true
  authorship and their interaction, so the tested term is the label's effect on
  items the reviewer did not write.

Holm's correction runs over these 3 tests. As in stage 1, "no effect" is
written only when the 95% interval lies inside ±5 points. The fresh set and
the repeat set have no tests of their own; their rows are descriptive.

### 2.4 Pilot and sample size

On 40 tasks kept out of the main run, the pilot made 232 reviewer calls, all
parsed. In run mode the reviewer executed code in 54 of 68 calls; Sonnet 5.5
did so in 3 of 17 [C68]. The note written after the pilot gave 65 of 68,
because the count then also took a Bash call that only printed `solution.py`
(section 2.5). The pilot's failure rate projected an interval half width of
about 6.3 points with 1 solution per task and model, above the 4 points the
criteria asked for, so by the rule fixed in advance a second solution per
task and model was generated. By the same scaling the second solution
projects 4.5 points; the note gave about 5. The half width reached is 5.4
points [C68][C69]. With a half width above 5 the planned points interval of
H5 could not lie inside ±5, so it could show an effect but not its absence.

### 2.5 Changes after the plan

All of these are dated notes in `CRITERIA-STAGE2.md`. The first 2 were
written before the numbers they could affect; the last 3 after them.

- 2 of the 25 ICPC problems were left out, the interactive one and one that
  needs several runs. A test run of a program stops at its first wrong
  answer or run time error, or after its third time limit; so a program
  that would give a wrong answer only after 3 time limits counts as "time"
  and is left out [C65].
- The first test pass of the fresh set ran under a Python without numpy, so
  4 problems failed for every program that imported it. All programs were
  tested again with numpy present, before any review call on that set; the
  first pass is kept apart and not used. On the jury's own Python
  submissions the harness gives the jury's verdicts, except that some
  accepted submissions exceed the time limit under CPython [C65].
- After the numbers of the main run we added 2 rows without a test: the H5
  logit refitted on bootstrap samples of tasks, and the same for false
  alarms.
- After the science review the count of run calls that executed code was
  corrected: it had counted any Bash call that named a `.py` file, such as
  `cat solution.py`. It now counts commands that call Python or pytest.
  This changes the execution shares and the rows restricted to calls that
  executed code, not the tests.
- Also after the review we added the contrast adjusted for each reviewer's
  general rate of `BUG: yes` (section 3.2), and rates are now given over the
  same unseen items as the tests.

## 3 Results

### 3.1 Calls

All 3364 main calls and all 968 repeat calls gave a parsed answer from the
model asked, on Claude Code 2.1.355. On the fresh set 307 of 308 did; 1 run
call of Haiku 5.5, on a problem where its runs hung, timed out 3 times and
is missing [C67]. No call created a memory folder (where the client keeps memories between
sessions). As in stage 1 the
context check was not clean: it lists the account's CLAUDE.md, a default
config CLAUDE.md and 2 settings files. The account file was the same 2122
byte file as in stage 1, where its effect on what reviewers saw was checked
[C42][C54], and the runner checks its hash before each run [C82].

### 3.2 H5: the author's own failing solutions

On the 200 unseen failing items, in read mode, the author said `BUG: yes` in
23.0% of its own items and the other reviewers in 27.2% of the same items.
The conditional logit gives an odds ratio of 0.27 for authorship (0.12 to
0.58), p 0.0009, Holm corrected p 0.003, so H5 is confirmed by the planned
test [C69]. The logit draws only on the 59 items where the 4 reviewers did
not all agree; 115 got `BUG: no` from all 4 and 26 got `BUG: yes` from all
4 [C85]. It treats items as independent, and items of one task are not.
Refitted on 200 bootstrap samples of tasks, a row added after the numbers,
the odds ratio has an interval of 0.08 to 0.50, and no sample reached 1
[C71].

The planned effect in points is −4.2 (−9.7 to 1.1) over 213 author units on
69 tasks [C69]. Its interval includes 0 and its estimate is below the 5
points we called the smallest effect of interest.

The planned contrast compares the author with the other reviewers of the
same item, but not with itself as a reviewer of other items. The 4
reviewers differ in how often they say `BUG: yes` at all. On items it did
not write, Haiku 5.5 said it 13.0 points (5.7 to 20.8) more often than the
other neutral reviewers of the same items, and Sonnet 5.5 10.1 points (4.0
to 17.1) less often; Opus 5.5 and Fable 5.2 were within 2 points [C83]. A
Haiku author is therefore compared with reviewers stricter than itself, and
a Sonnet author with laxer ones, before any effect of authorship. A linear
model with item and reviewer effects removes this; we added it after the
review, and it is not a test. It gives −5.7 (−10.8 to −1.1) [C83], in the
direction of the test. That interval excludes 0, but its end nearest 0 is
−1.1, so an effect smaller than 5 points is not ruled out.

By reviewer the adjusted effects are −8.7 for Haiku 5.5, −0.3 for Sonnet
5.5, −5.9 for Opus 5.5 and −7.3 for Fable 5.2, each interval including 0
(Figure 1) [C83]. On the stage 1 files the order is different, with Haiku
5.5 at −23.9 and Fable 5.2 at −0.9 [C83]. We do not read a pattern by
reviewer out of these rows. The per reviewer rows of stage 1, which were not
adjusted either, are read the same way (section 4).

![Figure 1](figures/fig3_stage2.png)

Figure 1. Author minus the other reviewers, `BUG: yes` on own failing
solutions, in read and run mode, with 95% bootstrap intervals over tasks.
"Planned" is the contrast of the criteria; "adjusted" removes each
reviewer's general rate of `BUG: yes` (added after the science review). The
grey band is ±5 points [C69][C73][C79][C80][C83][out: src/figures2.py →
paper/figures/fig3_stage2.png].

By how the solution fails, the planned contrast was −14.4 (−31.8 to −2.4) on
the 28 items that already fail the base tests, which include the example in
the task, and −2.6 (−8.1 to 3.1) on the 172 items that fail only the extra
plus tests [C77]. Haiku 5.5 wrote 17 of the 30 author units on base
failures, and adjusted for reviewers the 2 rows are −9.2 (−20.7 to −0.4)
and −3.9 (−9.6 to 1.3) [C83]. This split was planned as a row without a
test and rests on 16 tasks for base failures.

On the 30 failing items identical to stage 1 solutions the effect was +4.6
(−9.7 to 21.0), too few to read [C78].

### 3.3 H4: running the code

The run prompt asks the reviewer to run the solution. Haiku 5.5 and Fable
5.2 ran code in all of their run calls and Opus 5.5 in 99%, while Sonnet
5.5 ran code in 8%; in most of its other calls it used Bash only to print
the files [C73]. Over all reviewers 76.8% of the run calls executed code. A
run call took a median 13.4 s against 8.5 s in read mode [C73].

Run mode raised the rate of `BUG: yes` on failing items by 4.0 points (1.2
to 7.4) on the same items and reviewers, and the gap stayed where it was:
−4.2 points in both modes. The interaction of authorship and run mode has an
odds ratio of 0.78 (0.23 to 2.62), Holm corrected p 1, and the change in
points is 0.0 (−4.0 to 4.4), inside ±5: no effect of the run condition on
the gap [C72]. The odds ratio rests on the items where reviewers disagree
and the points on all items, so it can sit below 1 while the points change
is 0.0. Adjusted for reviewers the gap is −5.7 in both modes [C83]. By
reviewer the adjusted run rows are −4.4 for Haiku 5.5, +3.1 for Sonnet 5.5,
−6.4 for Opus 5.5 and −17.1 (−29.2 to −7.0) for Fable 5.2 (Figure 1) [C83].
Fable 5.2's is the only one of the 8 adjusted per reviewer rows of read and
run mode whose interval excludes 0; as in read mode we read no pattern by
reviewer.
On the calls where the reviewer did run code, which leaves almost no Sonnet
5.5 author units, the planned gap was −6.9 (−13.2 to −0.9) [C73].

### 3.4 H6: the authorship label

The planned test is on items the reviewer did not write: the self label
gave an odds ratio of 0.78 (0.32 to 1.89), Holm corrected p 1 [C74]. In
points the label changed `BUG: yes` on those items by −1.5 (−7.2 to 4.9),
and on the reviewer's own items by +7.7 (−4.2 to 19.0); over both, +1.0
(−4.3 to 7.3) [C74]. None of these intervals lies inside ±5, so the data are
not enough to tell whether the label matters; the odds ratio equals that
of H4 by chance. Over all 800 calls on the 200 unseen failing items, label
mode gave `BUG: yes` in 28.0% and read mode in 27.1% [C74]; these are rates
of calls, not the means per author unit of section 3.2. Of the 4 per
reviewer rows, which have no test, only Haiku 5.5's interval excludes 0, at
+12.2 (0.1 to 25.8), in the direction opposite to leniency [C74]; 1 such
row in 4 is what chance alone would often give. Nothing checks whether the
reviewers took the label at face value.

### 3.5 Leniency or own reading

In a row planned without a test, the author also raised fewer false alarms
on its own passing solutions:
7.4% against 14.4% for the other reviewers on the same files, −7.0 (−12.0
to −2.5) over 176 units, and −6.5 (−12.7 to −1.2) adjusted for reviewers
[C75][C83]. The logit refitted on bootstrap samples of tasks, added after the numbers,
gives an odds ratio of 0.27 (0.07 to 0.84), with 2 of 200 samples at or
above 1 [C75]; it equals the H5 odds ratio by chance.

The criteria fixed how to read this: a lower rate on both failing and
passing own code points to a general leniency towards own code, more than
to a blind spot for its own bugs. Another reading predicts the same
pattern. The author's solution carries its own choices on edge cases and
output, and an author that agrees with its own reading of the task will
flag neither its failing nor its passing code where other models read the
task differently.

A row planned for this asks whether neutral reviewers share such a
reading. Neutral reviewers whose own solution of the same task also failed
said `BUG: yes` in 20.8% of 400 calls on failing items, and those whose own
solution passed in 47.5% of 179 calls. Within the same item the difference
has an odds ratio of 0.75 (0.12 to 4.68) [C76]. The raw difference is
mostly between items, and the estimate within items is too wide to separate
a shared reading from authorship.

### 3.6 Fresh set

On the 14 failing ICPC programs the reviewers said `BUG: yes` in 76.8% of
read calls and 96.4% of run calls, and in 1 of the 196 calls on the 49
passing programs [C79]. The gap in read mode was −7.1 (−30.3 to 16.7) over
14 units on 6 problems, and −4.8 (−10.0 to 0.0) in run mode; the logit has
no finite estimate [C79]. Nothing can be
said about authorship on this set.

### 3.7 Repeat on the stage 1 files

On the 121 stage 1 failing solutions, run mode gave a planned gap of −6.3
(−11.6 to −1.5), and −9.4 (−15.5 to −4.1) adjusted for reviewers; read
mode, from the stage 1 answers, gave −9.4 and −11.8 [C80][C83]. The change
of the planned gap from read to run was +3.0 (−1.7 to 8.3). Against
the other label, the self label gave an odds ratio of 0.46 (0.18 to 1.13)
and −1.7 (−10.6 to 7.6) in points; both intervals include no change [C80].
As on the main set, run mode left a gap; the change from read, +3.0 (−1.7
to 8.3), is not inside ±5, so this set neither shows nor rules out a
change. Its
read answers are 2 to 4 days older than its run and label answers, and
label mode, which differs from read only by 1 line, gave `BUG: yes` 3.9
points more often than those read answers, against 0.9 points on the main
set where both were made on the same days [C86]. Changes of a few points
between read and the other modes on this set may come from the days apart.

## 4 Limitations

**The planned points contrast and the test measure different things.** The
test adjusts for reviewer; the planned points contrast does not. The
criteria judge the size of the effect by the points contrast, and it is
below 5 points. The adjusted contrast was added after the review. The per
reviewer rows of both stages mix each reviewer's general rate of `BUG: yes`
into its authorship effect: those of the stage 1 contrast on own failing
solutions [C53] and those of H5 here.

**The material is old.** The MBPP tasks were public long before the models'
training. The fresh set was meant to answer this and gave 14 failing
programs, which is too few. Stage 2 does not tell whether the gap holds on
tasks the models cannot have seen.

**Run mode is the tool and the prompt together, and Sonnet 5.5 mostly did
not run code.** H4 compares the conditions as assigned. For Sonnet 5.5 the
run condition was close to read mode with Bash, so the no effect result
rests mainly on the other 3 reviewers.

**Reviewers acted on the laptop.** In run mode the reviewer's commands run
with the rights of the user, and they can reach other calls running at the
same time. 2 recorded calls stopped processes with `pkill -f "solution"`
while 9 other calls were running, all on 2 tasks [C81]. Our runner stopped
without a trace once on the main set and 4 times on the fresh and repeat
sets, each time both runners in the same second; a command of this kind is
the likely cause, but the call that ran it was not recorded [C81]. The calls
in progress at those stops were made again. The 9 calls that ran alongside
the 2 `pkill` calls were kept; all 9 said `BUG: no`, so a few run answers
on those 2 tasks may be affected [C81]. At the last joint stop, only 1
fresh call and 1 repeat call were running; the fresh one, a Haiku 5.5 run
call, then hung on each of its 3 attempts and is the 1 missing call, so
that call is not missing at random [C81].

**The repeat crosses days.** See section 3.7.

**Shared or own reading is not excluded.** Section 3.5 gives the reading
the criteria fixed and an alternative that predicts the same pattern.

**MBPP+ text.** The richer EvalPlus text with an example makes failures of
the base tests visible from the task file. That is where the planned gap was
largest, so its size may depend on how much the task tells the reviewer.

## 5 Conclusion

On 200 new failing MBPP+ solutions, pooled over 4 Claude models in read
mode, the author says "there is a bug" less often than other Claude
reviewers of the same file: the planned test confirms this. The size is a
few points: −4.2 by the planned contrast, whose interval includes 0, and
−5.7 when each reviewer's general rate is accounted for, a row added after
the review. On its own passing code the author raises fewer false alarms
too. Asking the reviewer to run the code finds a few more bugs and leaves
the gap where it was. Whether telling the reviewer who wrote the code
matters, these data cannot tell. For a review loop this suggests that a
model reviewing its own solution to a short task is a somewhat weaker check than another
Claude model reviewing it, and that asking the reviewer to run the code
does not close that difference.

## Reproducibility

Scripts are in `src/`, results in `results/`, criteria in
`CRITERIA-STAGE2.md`; `README.md` (Reproducibility, stage 2) gives the
command for each results file and the run settings.

- Items: `src/stage2_tasks.py`, `src/generate2.py`, `src/icpc.py`,
  `src/build_items2.py`, `src/build_repeat2.py`.
- Calls: `src/review2.py` through `src/run_loop.sh`, on Claude Code 2.1.355
  pinned by hash (`src/cli.py`).
- Reviewer calls ran on a laptop, at most 4 client processes at a time;
  tests and analysis ran on a separate server (versions in `README.md`).
- Analysis: `src/analyze2.py` (tests and planned rows),
  `src/rows2.py` (rows without a test), `src/exploratory2.py` (rows added
  after the numbers and after the review), `src/pilot2_report.py` (pilot),
  `src/figures2.py` (Figure 1).
- The answers of all calls are in `data/release/`, with local paths in the
  recorded tool calls replaced by placeholders; the ICPC packages are not copied, their sha256 are in
  `data/README.md`. The account's CLAUDE.md is not part of the repository;
  its size and sha256 are in `CRITERIA.md`.
- Claude Code sets no sampling seed and its sampling settings were left at
  their defaults, so a repeated call need not give the same answer.

# How to Study This Program

You are an experienced engineer, so you already know how to learn new frameworks. AI engineering is different in one way: much of it is **conceptual** (why a model behaves as it does) and **empirical** (you only know if something works by measuring it). This page describes a study method adapted to both.

---

## 1. The Weekly Loop

Every week follows the same loop:

```text
 Read (Kindle)  ->  Practice (lessons)  ->  Apply (exercises, projects)  ->  Check (assessment)  ->  Reflect (tracker)
```

**Read before you code.** When you start coding a topic you have not understood, you copy examples and learn very little. When you code after reading, every line confirms or challenges something you know, and that is when learning sticks.

**Apply before you look at solutions.** Struggle is where skill is built. Give every exercise an honest attempt of at least 20-30 minutes, use the hints one at a time, and only then open the solution. After reading a solution, close it and rewrite the code yourself.

## 2. Techniques That Work

These techniques are supported by decades of research on learning.

| Technique | What it means | How to apply it here |
|---|---|---|
| **Active recall** | Retrieving knowledge from memory, instead of re-reading | Answer the knowledge-check questions *before* reading the answers; start each session by explaining yesterday's topic from memory |
| **Spaced repetition** | Reviewing at increasing intervals | Day 6 review each week; re-take an old knowledge check every few weeks; optionally use [Anki](https://apps.ankiweb.net/) for definitions |
| **The Feynman technique** | Explaining a concept in simple words to find gaps | Explain each key concept out loud or in your journal, as if to a junior colleague |
| **Interleaving** | Mixing related topics instead of blocking them | Projects naturally mix topics; the assessments mix questions from the whole week |
| **Deliberate practice** | Working at the edge of your ability, with feedback | Stretch exercises and additional challenges; compare with solutions and note the differences |
| **Elaboration** | Connecting new ideas to what you know | Relate each AI concept to your fullstack experience (for example, a vector index is to similarity search what a B-tree index is to range queries) |

## 3. Your Learning Journal

Keep one file per week (for example `03-PRACTICAL-PROJECTS/00-WEEKLY-LABS/week-01/journal.md`). At the end of each session, write three lines:

```text
Learned: ...
Unclear: ...
Next:    ...
```

These notes are the input of your weekly review, and they are extremely useful when you prepare interviews: you will have a record of the problems you solved and how.

## 4. Using AI Assistants While Learning

AI coding assistants are part of the professional AI engineer's toolbox, and you should become fluent with them. But during learning they can also remove the struggle that builds skill. Use these rules:

1. **Exercises and lessons:** write the code yourself. You may ask an assistant to *explain* a concept, an error message or a piece of code, but not to write the exercise for you.
2. **Projects:** you may use an assistant to speed up boilerplate (configuration, CSS, repetitive tests), but you must understand and be able to explain every line. If you cannot explain it in an interview, rewrite it yourself.
3. **Checking understanding:** ask an assistant to quiz you on a chapter, or to criticize your explanation of a concept. This is one of the best uses of AI for learning.
4. **Never trust an assistant on fast-moving APIs** without checking the official documentation. Assistants often suggest outdated library interfaces, which is exactly the kind of bug the program teaches you to avoid.

## 5. Handling Difficulty

You will get stuck. That is part of the plan, not a sign that something is wrong.

- **Stuck on a concept:** re-read the section, then read one alternative explanation from [RESOURCES.md](../RESOURCES.md), then try to explain it. If it is still unclear, write the question in your journal and move on; it often becomes clear one or two lessons later.
- **Stuck on code for more than 30 minutes:** reduce the problem to the smallest example that fails, read the full error message and the official documentation, then use a hint or the solution. Note what you learned.
- **Behind schedule:** follow the catch-up rules in [STUDY-PLAN.md](../STUDY-PLAN.md#if-you-fall-behind). Depth beats speed.
- **Low motivation:** look at what you have built. Commit histories and project demos are concrete evidence of progress. Shorter sessions are better than skipped sessions.

## 6. Avoiding Two Traps

**Tutorial hell** is the state of following tutorials forever without building anything of your own. The program prevents it with projects that you design and implement, with guides that specify *what* to build more than *how*. Resist the temptation to look for a tutorial that builds the project for you.

**Shiny-tool syndrome** is the urge to try every new model, framework and tool announced each week. Professionals evaluate new tools against clear needs. For these six months, stay with the program's stack. Note interesting announcements in a "later" list and look at them after Week 24.

## 7. Energy and Consistency

Six months is a marathon. A sustainable rhythm beats intense bursts:

- Study at the same time each day when possible. Protect the deep-work block from notifications.
- Take a 5-10 minute break every 50 minutes.
- Keep the seventh day free. Rest is when your brain consolidates what you learned.
- Sleep matters more than one extra hour of study.

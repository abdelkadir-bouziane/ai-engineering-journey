# Practical Projects (Your Code)

Everything you write during the program goes here. The learning documentation stays untouched.

```text
03-PRACTICAL-PROJECTS/
├── 00-WEEKLY-LABS/                         ← lesson code, exercises and mini-projects, one folder per week
│   ├── week-01/
│   │   ├── journal.md                      ← your 3-line session notes
│   │   ├── lessons/                        ← code typed while following the lessons
│   │   ├── exercises/
│   │   └── datakit/                        ← the week's mini-project (its own uv project)
│   └── week-02/ ...
├── 01-ENTERPRISE-AI-KNOWLEDGE-ASSISTANT/   ← Git repository of Major Project 1 (weeks 7-8, improved in 13-19)
├── 02-AUTONOMOUS-BUSINESS-AGENT/           ← Git repository of Major Project 2 (weeks 11-12, improved in 13-17)
└── 03-FINAL-INTEGRATED-AI-PROJECT/         ← Git repository of the final project (weeks 21-23)
```

## Rules

1. **One Git repository per major project,** created on the first day of the project. These become your public portfolio.
2. **One uv project per mini-project or lab** that needs dependencies, so that each one has its own reproducible environment.
3. **Secrets only in `.env` files,** which are ignored by Git. Commit `.env.example`.
4. **No large data or model files in Git.** Keep them in a `data/` folder that is ignored, with a README explaining how to download them.
5. **Each major project has a `docs/` folder** for architecture diagrams, ADRs, evaluation reports and postmortems (templates in `10-TEMPLATES`).

The project guides (requirements, architecture, milestones) are in the learning library:

- [Major Project 1: Enterprise AI Knowledge Assistant](../01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/02-PHASE-2-LLM-APPLICATIONS-RAG/MAJOR-PROJECT-01-ENTERPRISE-KNOWLEDGE-ASSISTANT/README.md)
- [Major Project 2: Autonomous Business Agent](../01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/03-PHASE-3-AI-AGENTS/MAJOR-PROJECT-02-AUTONOMOUS-BUSINESS-AGENT/README.md)
- [Final Integrated AI Project](../01-LEARNING-DOCUMENTATION/AI-ENGINEERING-MASTER-PROGRAM/06-PHASE-6-FINAL-PROJECT-CAREER/FINAL-PROJECT-INTEGRATED-AI-PLATFORM/README.md)

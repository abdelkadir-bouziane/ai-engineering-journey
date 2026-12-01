# Introduction: How to Use This Book {epub:type=introduction}

This book explains the theory you need to work as an applied AI engineer. It starts with the foundations of machine learning and deep learning, moves to large language models and retrieval-augmented generation, then to AI agents, production engineering, cloud infrastructure and MLOps, and ends with system design and professional practice.

It was written for one kind of reader: an experienced software engineer who already builds real applications, and who now wants to design, build, evaluate, deploy and maintain AI systems with the same professionalism. If that describes you, you will not find explanations of what a function, an API or a database is. You will find careful explanations of everything that is specific to AI, starting from first principles, because that is where experienced engineers most often have gaps.

## Why a Theory-Only Book

The program this book belongs to has two halves.

The first half is this book. It is meant for calm, focused reading, away from the keyboard. It explains *what* things are, *why* they work, *when* to use them and *what can go wrong*. It contains no exercises, no installation guides and no long code listings, because those are hard to read on an e-reader and they age quickly.

The second half is the Markdown learning library on your computer. It contains the hands-on lessons, runnable code, exercises with separate solutions, mini-projects, three large projects, weekly assessments and interview preparation. The library assumes that you have read the matching chapters of this book first.

The intended rhythm is simple. Read a chapter here. Make sure you understand it. Then move to your computer and practice the same ideas in the library. Come back to the book when you are ready for the next idea. Theory without practice fades quickly, and practice without theory produces engineers who can copy examples but cannot debug or design. The two halves are designed to be used together.

## How the Book Is Organized

The book has six parts. Each part matches one phase of the 24-week program.

| Part | Title | Program weeks | Chapters |
|---|---|---|---|
| I | AI and Machine Learning Foundations | 1 to 4 | 1 to 12 |
| II | LLM Applications and Retrieval-Augmented Generation | 5 to 8 | 13 to 20 |
| III | AI Agents and Autonomous Systems | 9 to 12 | 21 to 26 |
| IV | Production-Ready AI Engineering | 13 to 16 | 27 to 31 |
| V | AI Infrastructure and MLOps | 17 to 20 | 32 to 37 |
| VI | Advanced AI System Design and Professional Practice | 21 to 24 | 38 to 40 |

**Part I** builds the foundations. You will see how a machine learns from data, why models overfit, how neural networks are trained with gradient descent and backpropagation, and how the transformer architecture made large language models possible.

**Part II** is about building applications on top of language models. It covers LLM APIs, prompt engineering, structured outputs, tool calling, embeddings, vector databases and retrieval-augmented generation, which is the most common architecture for AI products that work with private documents.

**Part III** is about AI agents: systems in which a language model decides which actions to take, uses tools, keeps state and works with humans who approve sensitive actions. It also covers graph-based orchestration and the Model Context Protocol, which connects AI applications to external systems.

**Part IV** is about the work that turns a demo into a product: evaluation, testing, observability, security, performance and cost.

**Part V** covers the infrastructure that runs AI systems: containers, CI/CD, cloud computing on AWS, Kubernetes, MLOps and model serving, including self-hosted language models.

**Part VI** brings everything together with AI system design, production readiness and the professional practice of an AI engineer.

The parts build on each other. Later chapters assume the vocabulary of earlier ones, so read the book in order the first time. Later, you can use it as a reference.

## How Each Chapter Works

Every chapter follows the same structure, so you always know where you are.

A chapter opens with a short introduction that explains why the topic matters and what you will be able to understand by the end. The body is divided into numbered sections, such as 18.3, so that the learning library can point you to an exact section. Important terms appear in **bold** where they are defined, and every one of them is also listed in the glossary at the end of the book. Each chapter ends with a short list of key takeaways, which is a good place to check your understanding before you move on.

Some paragraphs are set apart as callouts:

> **Note:** extra detail that is useful but not essential on a first reading.

> **In practice:** how professional teams actually apply the idea, including common trade-offs.

> **Warning:** a frequent mistake, a security risk or a cost trap.

Short code fragments appear only when a few lines explain an idea better than words. They are not meant to be typed in. Complete, runnable code is in the learning library.

## Reading on a Kindle

This book is a reflowable EPUB, so it adapts to your screen and to the font size you choose. A few habits make technical reading on an e-reader more effective:

- **Use the table of contents.** Parts, chapters and sections are all linked, so you can jump directly to any section.
- **Highlight definitions and key ideas,** and add short notes in your own words. Explaining an idea in your own words is one of the most reliable ways to check that you understand it.
- **Read with a question in mind.** Before each chapter, read its introduction and key takeaways first. Then read the body looking for the answers.
- **Stop at the end of each section** and summarize it in one or two sentences. If you cannot, read it again before moving on.
- **Keep a small list of open questions.** Bring that list to your computer and answer each question during the practical lessons.

If you prefer a smaller font, wide tables may wrap across several lines. Every table in this book is kept narrow so that it remains readable on small screens.

## What You Should Already Know

You should be comfortable with programming in at least one language, preferably Python, with basic data structures and algorithms, with HTTP APIs and databases, and with general software engineering practice. Some familiarity with machine learning concepts helps, but it is not required, because Part I explains them from the beginning.

The book uses a small amount of mathematics: vectors, matrices, derivatives and basic probability. Chapter 4 explains exactly the parts you need, with intuition first and formulas second. You will not be asked to prove anything.

## A Word on Change

Few fields change as quickly as AI engineering. New models appear every few months, and popular libraries change their interfaces often. This book therefore separates two kinds of knowledge. **Durable concepts**, such as gradient descent, attention, embeddings, retrieval, evaluation, threat modeling and system design, will remain valid for years, and they receive most of the attention. **Specific tools and products** are explained as examples of those concepts, with the main ideas behind them rather than every detail of their current interface.

When you understand the concepts well, learning a new tool or a new model becomes a matter of reading its documentation. That is the real goal of this book: to make you an engineer who can learn any new AI tool quickly, judge it critically and use it responsibly.

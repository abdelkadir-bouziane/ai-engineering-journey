# Chapter 1: The AI Engineering Landscape

Few fields have changed as quickly as artificial intelligence in the last decade. In 2015, building a system that could summarize a contract, answer questions about a company's documents or write working code required a research team, months of work and a large labeled dataset. Today, a single software engineer can build a first version of any of these in an afternoon, by calling a model through an API. Making that first version reliable, secure, affordable and useful to real people, however, still takes serious engineering. That engineering is what this book is about.

This chapter draws the map of the territory. It defines the vocabulary you will use for the rest of the book: artificial intelligence, machine learning, deep learning, foundation models and large language models. It tells the short history that explains why the field looks the way it does today. It explains what makes AI software fundamentally different from the deterministic software you already know how to build, and it describes the layers of a modern AI system, the roles of the people who build them, and the lifecycle of an AI feature from idea to production.

By the end of the chapter, you should be able to place any AI product, tool or job description on this map, and understand which skills it requires.

## 1.1 What Artificial Intelligence Means Today

The term **artificial intelligence (AI)** describes computer systems that perform tasks we usually associate with human intelligence: understanding language, recognizing images, making decisions, planning, or learning from experience. The definition is broad on purpose. It covers a chess program written with explicit rules in the 1990s as well as a modern language model, which is why the term alone tells you very little about how a system works.

Inside this broad field, a few nested ideas matter much more for an engineer.

**Machine learning (ML)** is the part of AI in which a system learns its behavior from data instead of following rules written by a programmer. A spam filter written with rules contains lines such as "if the subject contains *free money*, mark as spam". A spam filter built with machine learning is shown thousands of emails labeled *spam* or *not spam*, and it finds by itself the patterns that separate the two groups.

**Deep learning** is the part of machine learning that uses **neural networks** with many layers. A neural network is a mathematical function made of many simple units, organized in layers, with millions or billions of adjustable numbers called **parameters** (or **weights**). Deep learning became dominant around 2012, because it learns useful representations directly from raw data such as pixels, sound or text, where older methods needed humans to design features by hand.

A **foundation model** is a large deep learning model trained on a very broad dataset, usually with a simple objective, so that it can then be adapted to many different tasks. The name, popularized by researchers at Stanford in 2021, expresses the idea that many applications are built on top of the same model, like buildings on a foundation.

A **large language model (LLM)** is a foundation model trained on enormous amounts of text to predict the next piece of text. This objective sounds modest, but predicting the next word well across billions of documents requires a model to capture grammar, facts, reasoning patterns and styles of writing. As a result, a single LLM can summarize, translate, classify, extract information, answer questions and write code. Many modern models also accept images, audio or other inputs; they are called **multimodal** models.

The relationship between these terms is easiest to see as a set of nested boxes:

```text
+------------------------------------------+
| Artificial intelligence                  |
|  +------------------------------------+  |
|  | Machine learning                   |  |
|  |  +------------------------------+  |  |
|  |  | Deep learning                |  |  |
|  |  |  +------------------------+  |  |  |
|  |  |  | Foundation models, LLMs|  |  |  |
|  |  |  +------------------------+  |  |  |
|  |  +------------------------------+  |  |
|  +------------------------------------+  |
+------------------------------------------+
```

### Rules versus learning

The most important shift in thinking for a software engineer is the difference between writing rules and learning them. In traditional programming, you provide rules and data, and the program produces answers. In machine learning, you provide data and the answers you want for that data, and the training process produces the rules, in the form of a model.

```text
Traditional programming:
  rules + data  ------>  answers

Machine learning:
  data + answers -----> model (learned rules)
  model + new data ---> predicted answers
```

This shift explains almost everything that is different about AI engineering. When the rules are learned, nobody can read them, nobody fully controls them, and the only way to know how the system behaves is to measure it on examples. We will return to this idea many times.

### Narrow AI and general capabilities

For most of its history, AI produced **narrow** systems: a model trained to detect fraud could only detect fraud. LLMs are different. They are still narrow in the sense that they only predict text, but the space of tasks that can be expressed as text is so large that they appear general. This is why a single model can power a customer support assistant, a coding tool and a legal research product at the same time.

It is important not to over-interpret this generality. LLMs do not have goals, memories or understanding in the human sense. They produce statistically likely continuations of their input. That is often extremely useful, and sometimes confidently wrong. Much of the engineering work in this book exists precisely to manage the gap between how capable these models appear and how reliable they actually are.

## 1.2 A Short History: From Rules to Foundation Models

Knowing a little history helps you recognize which ideas are new and which are old ideas at a new scale. The field has moved in waves, and each wave was driven by a combination of three ingredients: **algorithms**, **data** and **compute**.

**The symbolic era (1950s-1980s).** In 1950, Alan Turing asked whether machines could think and proposed a test based on conversation. The term "artificial intelligence" was coined for a workshop at Dartmouth College in 1956. Early AI was mostly symbolic: programs manipulated explicit rules and logic. Frank Rosenblatt's perceptron (1958) was an early learning machine and the ancestor of today's neural networks, but the computers and data of the time were far too limited. In the 1980s, **expert systems** encoded the knowledge of human experts as thousands of if-then rules. They worked in narrow domains but were expensive to build and brittle when facing situations their rules did not cover. Disappointment after inflated promises led to periods of reduced funding known as **AI winters**.

**The statistical era (1990s-2000s).** Researchers increasingly let systems learn from data. Methods such as support vector machines, decision trees and ensembles of trees became practical, and machine learning entered everyday products: spam filters, credit scoring, recommendation systems and search ranking. These methods still needed humans to design **features**, the measurable properties given to the model, such as "number of exclamation marks in the email".

**The deep learning era (2012 onward).** In 2012, a deep neural network called AlexNet won the ImageNet image recognition competition by a large margin. Three things came together: large labeled datasets (ImageNet had over a million labeled images), graphics processing units (**GPUs**) that could perform the necessary arithmetic quickly, and improved training techniques. Deep learning soon dominated image recognition, speech recognition and machine translation, because it learned features directly from raw data.

**The transformer era (2017 onward).** In 2017, a paper titled *Attention Is All You Need* introduced the **transformer** architecture. Transformers process all the words of a sequence in parallel and let each word directly use information from every other word through a mechanism called **attention**. They train efficiently on GPUs and keep improving as they are made larger and trained on more data. BERT (2018) showed how a transformer pretrained on unlabeled text could be adapted to many language tasks. The GPT series showed that simply training a transformer to predict the next word, at increasing scale, produced surprising abilities. GPT-3 (2020) could perform new tasks from a few examples written in the prompt, an ability called **in-context learning**.

**The assistant era (late 2022 onward).** ChatGPT, released in November 2022, made LLMs usable by everyone. Its key ingredients were not only scale, but also **instruction tuning** (training the model on examples of instructions and good responses) and learning from human preferences, which turned a text predictor into a helpful assistant. In the following years, the field moved quickly: models that accept images and audio, context windows large enough to hold entire books, open-weight models that anyone can run, **reasoning models** that are trained to work through a problem step by step before answering, and models that reliably call external tools. This made **agents**, systems in which a model decides which actions to take, practical for real work, and standards such as the Model Context Protocol (Chapter 25) appeared to connect models to external systems.

Two lessons from this history are useful for an engineer. First, progress has come mainly from scaling simple ideas with more data and compute, rather than from complex hand-designed systems. Second, each wave created a new engineering discipline. Machine learning created ML engineering. Foundation models created **AI engineering**.

## 1.3 How Machines Learn: The Main Paradigms

Chapter 5 explains machine learning in depth. Here is the overview you need now, because the vocabulary appears everywhere.

| Paradigm | Learns from | Typical examples |
|---|---|---|
| Supervised learning | Examples with correct answers (labels) | Spam detection, price prediction, image classification |
| Unsupervised learning | Examples without labels | Customer segmentation, anomaly detection |
| Self-supervised learning | Labels created automatically from the data itself | Pretraining LLMs to predict the next word |
| Reinforcement learning | Rewards received after actions | Game playing, robotics, tuning LLMs with preferences |

In **supervised learning**, each training example comes with the answer the model should produce. The model learns to map inputs to outputs. Most classical business applications of machine learning are supervised.

In **unsupervised learning**, there are no answers. The model looks for structure in the data, for example groups of similar customers.

**Self-supervised learning** is the key to foundation models. Labeled data is expensive, because humans must create the labels. Raw text, however, is abundant, and it contains its own labels: in the sentence "The cat sat on the mat", the word "mat" is the correct answer to the question "what comes after *The cat sat on the*?". By hiding parts of the data and asking the model to predict them, we can train on billions of documents without any human labeling.

In **reinforcement learning (RL)**, an **agent** takes actions in an environment and receives **rewards**. It learns which actions lead to high rewards over time. RL is used to train game-playing systems, and a form of it, reinforcement learning from human feedback, is used to align LLMs with human preferences (Chapter 12). The word "agent" also has a related but different meaning in LLM applications, which Chapter 21 defines carefully.

## 1.4 From Machine Learning Engineering to AI Engineering

Before foundation models, building an ML feature followed a predictable path: collect and label data, engineer features, train a model, evaluate it on held-out data, deploy it behind an API, and monitor it. The model was usually small, specific to one task and owned by the team. The main work was data preparation and training.

With foundation models, the starting point changed. Instead of training a model, a team usually starts with a powerful pretrained model, often accessed through an API, and adapts it to the task through **prompts**, **retrieval** of relevant information, **tools** the model can call and, sometimes, **fine-tuning** (further training on task-specific examples). **AI engineering** is the discipline of building reliable products on top of foundation models in this way.

| Aspect | Classical ML engineering | AI engineering with foundation models |
|---|---|---|
| Starting point | Your own data, your own model | A pretrained model from a provider or open source |
| Main work | Data preparation, features, training | Prompting, retrieval, tools, evaluation, integration |
| Outputs | Usually a number or a class | Often open-ended text, structured data or actions |
| Evaluation | Clear metrics on labeled test data | Harder: many valid answers, quality is subjective |
| Cost profile | Training is expensive, inference is cheap | Inference cost per request is significant |
| Typical skills | Statistics, ML algorithms, data pipelines | Software engineering, system design, evaluation |

The table simplifies a little: classical ML is still widely used, and AI engineers often train or fine-tune models too. But it explains why AI engineering suits experienced software engineers so well. The hard problems are now largely **system problems**: integrating models with data and tools, controlling quality, latency and cost, securing the system, and operating it in production.

It also explains why this book still starts with classical machine learning. The concepts behind evaluation, overfitting, data quality and drift did not disappear when foundation models arrived. They became more important, because the outputs are harder to judge.

## 1.5 What Makes AI Software Different

Software engineers are trained to build **deterministic** systems: the same input always produces the same output, and a function's behavior is defined by its code. AI components break several of these assumptions at once. Understanding these differences is the single most useful idea in this chapter, because each one leads to an engineering practice you will learn in this book.

**Outputs are probabilistic.** A language model computes a probability for every possible next piece of text, and then picks one, often with some randomness. Two identical requests may produce different answers. Even with randomness reduced, small changes in the input can change the output in unexpected ways. You cannot write a unit test that asserts an exact string for most AI features.

**Behavior is learned, not specified.** In a traditional system, if you want to know what a function does, you read its code. A model's behavior is encoded in billions of numbers that no one can read. The only reliable way to know what a model does is to observe it on many examples. This is why **evaluation**, the systematic measurement of quality on a representative dataset, replaces much of the role that testing plays in traditional software (Chapter 27).

**Errors look like successes.** When a traditional service fails, it usually throws an exception or returns an error code. When a model fails, it often returns a fluent, confident, well-formatted answer that is simply wrong. A model generating plausible but false information is said to **hallucinate**. These silent failures are dangerous because monitoring systems that only check for errors will report that everything is fine.

**Data is part of the program.** In machine learning, the training data determines the behavior as much as the code does. In retrieval-based systems, the documents that are retrieved determine the answer. A data quality problem is therefore a logic bug. Worse, the data the system sees in production can change over time, and the system's quality can degrade without any code change. This is called **drift** (Chapter 36).

**Every request has a real cost and a noticeable latency.** A database query costs a fraction of a cent and takes milliseconds. A call to a large model can cost cents and take seconds, and the cost grows with the length of the input and output. Cost and latency become design constraints that influence architecture, not afterthoughts.

**Dependencies change underneath you.** When you use a model through an API, the provider may update or retire it. A prompt that worked well with one model version may behave differently with the next. Your own code did not change, yet the behavior of your system did.

**There is a new attack surface.** Language models follow instructions written in natural language, and they cannot reliably distinguish the instructions of the developer from instructions hidden in the data they process. This enables attacks such as **prompt injection**, where malicious text in a document or a web page manipulates the model (Chapter 30).

| Aspect | Traditional software | AI system |
|---|---|---|
| Same input, same output? | Yes | Not necessarily |
| How behavior is defined | Code | Data and learned parameters |
| How quality is verified | Tests that pass or fail | Evaluation: metrics on datasets |
| Typical failure | Exception, error code | Plausible but wrong output |
| Cost per request | Negligible | Significant, grows with input size |
| Changes without deploys? | Rarely | Yes: data drift, model updates |

None of this means AI systems cannot be reliable. It means reliability must be engineered differently: with evaluation datasets, guardrails that check inputs and outputs, careful handling of failures, human review where errors are costly, observability that records what the model saw and produced, and continuous measurement in production. These practices are the core of Part IV.

> **In practice:** a useful mental model is to treat a language model like a very capable but unreliable external service, whose answers must be validated before they are trusted, rather than like a function whose output is guaranteed.

## 1.6 The Layers of an AI System

A production AI system is much more than a model. It is easier to reason about when you see it as a stack of layers, each with its own concerns.

```text
+-----------------------------------------------+
| Application: UI, APIs, business logic, auth   |
+-----------------------------------------------+
| Orchestration: prompts, retrieval, agents,    |
| tools, guardrails                             |
+-----------------------------------------------+
| Models: hosted APIs, open models, fine-tuned  |
| models, embedding models                      |
+-----------------------------------------------+
| Data: documents, vector indexes, databases,   |
| features, user feedback                       |
+-----------------------------------------------+
| Infrastructure: compute, GPUs, containers,    |
| cloud, CI/CD                                  |
+-----------------------------------------------+
  Across all layers: evaluation, observability,
  security, cost management
```

**The application layer** is the part you already know: the user interface, the backend API, authentication, permissions, business rules and storage. In a well-designed AI product, it remains ordinary, well-tested software. The AI parts are components it calls.

**The orchestration layer** decides how the model is used for a task. It builds the **prompt** (the input text given to the model, including instructions and context), retrieves relevant documents, decides which tools the model may call, runs multi-step workflows or agents, and validates the model's outputs. Most of the day-to-day work of an AI engineer happens here. Parts II and III cover it.

**The model layer** contains the models themselves. You may call hosted models from providers such as OpenAI or Anthropic, run **open-weight models** (models whose parameters are published, so anyone can download and run them), use specialized models such as **embedding models** that turn text into vectors (Chapter 16), or fine-tune a model for a specific task. Choosing models is a trade-off between quality, latency, cost, privacy and control.

**The data layer** holds what the models need to be useful in a specific organization: documents, databases, vector indexes for similarity search, and the feedback users give. For many enterprise products, the data layer is the main source of value, because the model is the same one that competitors can use, while the data is not.

**The infrastructure layer** runs everything: servers, GPUs, containers, cloud services, deployment pipelines. Part V covers it.

Four concerns cut across all layers. **Evaluation** measures quality. **Observability** records what happened inside the system so that problems can be understood and fixed. **Security** protects data and prevents abuse. **Cost management** keeps the system economically viable. A professional AI engineer is distinguished less by knowledge of a particular model than by attention to these four concerns.

## 1.7 Roles in the AI Field

Job titles in AI are not standardized. The same title can mean different work in different companies, so always read the responsibilities in a job description rather than relying on the title. Still, the main roles are reasonably distinct.

| Role | Main focus | Typical work |
|---|---|---|
| Applied AI engineer / AI engineer | Products built on foundation models | RAG systems, assistants, agents, evaluation, integration |
| LLM engineer | Deep work with language models | Prompting, fine-tuning, evaluation, inference optimization |
| AI agent engineer | Autonomous and multi-step systems | Agent workflows, tools, integrations, safety controls |
| Machine learning engineer | Training and deploying models | Data pipelines, training, serving, monitoring |
| MLOps / ML platform engineer | Infrastructure for ML | Pipelines, model registries, GPU clusters, serving platforms |
| Data scientist | Insight and modeling from data | Analysis, experiments, statistical models |
| Research scientist | New methods | Papers, new architectures and training methods |
| Data engineer | Reliable data movement and storage | Pipelines, warehouses, data quality |

The roles overlap heavily. An applied AI engineer at a small company may also deploy models, build the frontend and design the database. At a large company, the same title may focus narrowly on evaluation or on one product feature.

For an experienced software engineer, the applied AI and LLM engineering roles are the most natural destinations. Your strengths in system design, APIs, databases, testing, deployment and frontend development are exactly what turns a promising model demo into a product. What you need to add is the AI-specific knowledge in this book: how models work and fail, how to adapt them, how to evaluate and secure them, and how to run them efficiently.

## 1.8 The Lifecycle of an AI Feature

Building an AI feature follows a lifecycle that resembles any product development, with a few important differences. The most important difference is that evaluation appears early and repeatedly, not only at the end.

```text
 1. Frame the problem and define success
 2. Decide whether AI is needed at all
 3. Build the simplest baseline
 4. Collect evaluation examples
 5. Iterate: change one thing, measure again
 6. Harden: guardrails, errors, security, cost
 7. Deploy gradually
 8. Monitor quality, cost and failures
 9. Learn from production, back to step 4
```

**Frame the problem and define success.** A request such as "add AI to our support tool" is not a problem statement. "Draft replies to tier-one support tickets that agents can send with at most minor edits, for at least 60% of tickets" is. A measurable success criterion makes every later decision easier.

**Decide whether AI is needed at all.** Many problems are better solved with rules, search, a database query or a classical model. AI adds cost, latency and uncertainty. Use it when the task genuinely requires understanding or generating language or perception, or when the space of cases is too large for rules.

**Build the simplest baseline.** Start with the simplest approach that could work: often a single well-written prompt to a capable model. A baseline gives you something to measure and compare against. Complex architectures built before a baseline exists are a common and expensive mistake.

**Collect evaluation examples.** Gather real or realistic inputs together with what a good output looks like. Even 30 to 50 well-chosen examples are enough to start. This dataset becomes the most valuable asset of the project, because it lets you measure every change.

**Iterate with measurement.** Change one thing at a time, such as the prompt, the retrieval strategy or the model, and measure the effect on the evaluation set. This practice is called **evaluation-driven development**. Without it, teams change prompts based on a few impressive or disappointing examples and cannot tell whether the system improved overall.

**Harden the system.** Add input and output validation, error handling, retries and timeouts, security controls, cost limits and observability. This step is usually larger than the prototype.

**Deploy gradually.** Release to a small group, compare with the previous behavior, and keep a human in the loop where mistakes are costly.

**Monitor and learn.** In production, real users bring inputs you never imagined. Record failures and user feedback, add the interesting cases to the evaluation set, and start the loop again.

> **Warning:** the most common reason AI projects fail is not a weak model. It is the absence of a clear success criterion and an evaluation dataset, which makes it impossible to know whether the system is good enough or getting better.

## 1.9 Choosing an Approach: From Prompting to Training

When a task requires AI, there is a ladder of approaches, from simple and cheap to complex and expensive. A good engineer climbs only as high as necessary.

| Approach | What it means | Use it when |
|---|---|---|
| Prompting | Give a pretrained model clear instructions and examples | Always start here; it solves more than people expect |
| Retrieval-augmented generation | Retrieve relevant documents and add them to the prompt | The model needs private, recent or specific knowledge |
| Tools and agents | Let the model call functions and APIs | The task requires actions or live data |
| Fine-tuning | Further train a model on task examples | Prompting cannot reach the required style, format, cost or latency |
| Training from scratch | Train a new model on your own data | Rarely: unique data and very large budgets |

These approaches combine. A support assistant might use prompting for tone, retrieval for product knowledge and tools to check order status, all with the same model.

One more option deserves attention: **classical machine learning**. If you have structured, tabular data with labels, for example to predict customer churn or fraud from transaction features, a classical model such as gradient boosting (Chapter 6) is often more accurate, much cheaper and easier to explain than a language model. Knowing when *not* to use an LLM is a mark of seniority.

## 1.10 Responsible AI

AI systems affect people, sometimes in serious ways: who gets a loan, which job applications are read, what medical information a patient receives. Engineers who build these systems share responsibility for their effects. **Responsible AI** is the practice of developing and using AI in ways that are fair, safe, transparent, privacy-preserving and accountable.

**Fairness.** Models learn patterns from historical data, including unfair ones. A model trained on past hiring decisions may learn to reproduce past discrimination. Evaluating quality separately for different groups of users is a basic precaution.

**Privacy.** Prompts and documents often contain personal data. Sending them to an external provider, storing them in logs or using them for training may be restricted by law and by contracts. In Europe, the General Data Protection Regulation (GDPR) applies to personal data processed by AI systems like any other system.

**Transparency.** Users should know when they interact with an AI system and, where it matters, how a decision was reached. Systems that cite their sources, as you will build in Part II, support transparency.

**Safety and human oversight.** Where errors are costly, a human should review or approve the system's outputs and actions. Part III shows how to build approval steps into agents.

**Accountability and regulation.** Regulation of AI is increasing. The European Union's AI Act, which entered into force in 2024 and applies in stages, classifies AI systems by risk and imposes stronger obligations on high-risk uses, such as systems used in employment or credit decisions. Other jurisdictions have their own rules. As an engineer, you are not expected to be a lawyer, but you should know whether your system falls into a regulated category, and you should build in the documentation, logging and oversight that make compliance possible.

## 1.11 Where This Book Takes You

The layers of section 1.6 map directly to the parts of this book. Part I gives you the foundations needed to understand every layer. Part II covers the orchestration and data layers for the most common type of AI application: LLM applications with retrieval. Part III extends orchestration to agents and integrations. Part IV covers the cross-cutting concerns: evaluation, testing, observability, security, performance and cost. Part V covers the infrastructure layer and the lifecycle of models. Part VI brings everything together in system design and professional practice.

The next two chapters cover the daily environment of an AI engineer: professional Python and the numerical and data tools on which all machine learning code is built.

## Key Takeaways

- Artificial intelligence is a broad field; machine learning learns behavior from data; deep learning uses multi-layer neural networks; foundation models and LLMs are large deep learning models trained on broad data and adapted to many tasks.
- In machine learning, the rules are learned from data and answers, not written by programmers. As a result, behavior must be measured, not read from code.
- Progress in AI has come mainly from scaling simple ideas with more data and compute; the transformer (2017) and instruction-tuned assistants (2022) created today's AI engineering discipline.
- AI engineering is the discipline of building reliable products on top of foundation models, using prompting, retrieval, tools, fine-tuning and, above all, evaluation.
- AI software differs from traditional software: outputs are probabilistic, failures look like successes, data is part of the program, each request has a real cost, and models can change underneath you.
- A production AI system has application, orchestration, model, data and infrastructure layers, with evaluation, observability, security and cost management across all of them.
- Start every AI feature with a measurable success criterion, the simplest baseline and an evaluation dataset; climb the ladder from prompting to fine-tuning only as far as needed, and remember that classical ML or no AI at all is sometimes the better answer.
- Responsible AI (fairness, privacy, transparency, oversight and compliance) is part of the engineering work, not an afterthought.

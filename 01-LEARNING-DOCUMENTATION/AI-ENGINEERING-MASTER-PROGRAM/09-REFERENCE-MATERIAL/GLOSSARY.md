# Glossary

Definitions of the technical terms used in the program. This file is generated from
`KINDLE-EBOOK-SOURCE/references/glossary.toml`, the same source as the ebook glossary;
edit the source, not this file. The number in brackets is the ebook chapter that explains the term.

## A

**Agent**: In LLM applications, a system in which a model decides which actions to take, such as which tools to call, in a loop until a task is complete. In reinforcement learning, the learner that takes actions in an environment to obtain rewards. [21]

**Aggregation**: An operation that reduces many values to fewer values, such as a sum, a mean or a maximum, often along one axis or per group. [3]

**AI engineering**: The discipline of building reliable products on top of foundation models, using prompting, retrieval, tools, fine-tuning, evaluation and production engineering practices. [1]

**AI winter**: A period of reduced funding and interest in AI that followed promises the technology could not yet keep. [1]

**Apache Arrow**: A standard in-memory columnar data format used to exchange data efficiently between tools. [3]

**Application (Python project)**: A Python project that is run, such as a service, a command-line tool or a pipeline. Applications may pin exact dependency versions. [2]

**Artificial intelligence (AI)**: The broad field of computer systems that perform tasks usually associated with human intelligence, such as understanding language, recognizing images, making decisions or learning from experience. [1]

**Asyncio**: Python's framework for asynchronous programming, in which one thread runs many coroutines concurrently by switching between them while they wait for I/O. [2]

**Attention**: A mechanism that lets each element of a sequence build its representation from a weighted combination of other elements, where the weights reflect relevance. The core of the transformer. [11]

**Axis**: One dimension of an array. The number of axes is the array's rank; aggregations collapse the axis they are given. (In Matplotlib, axes also means an individual plot inside a figure.) [3]

## B

**Batch**: A group of examples processed together, which is much more efficient for models than processing examples one at a time. [9]

**Boolean mask**: An array of true and false values used to select the elements or rows that satisfy a condition. [3]

**Broadcasting**: NumPy's rules for combining arrays of different shapes by virtually stretching axes of size 1, without copying data. [3]

**Build backend**: The tool declared in pyproject.toml that turns a project into an installable package. [2]

## C

**Chained assignment**: Assigning through two successive selections, such as `df["a"][mask] = 0`. In pandas 3 it never modifies the original DataFrame; use a single `loc` assignment instead. [3]

**Classical machine learning**: Machine learning methods other than deep learning, such as linear models, decision trees and ensembles of trees, typically used on structured, tabular data. [6]

**Columnar**: Describes data stored column by column, which makes operations on whole columns fast. [3]

**conda**: An environment and package manager that can install Python and non-Python packages, such as compiled numerical libraries. [2]

**Context manager**: An object used with the `with` statement that sets up a resource or a state and guarantees that it is cleaned up afterwards. [2]

**Copy (array)**: An array or DataFrame that owns its own data, so that modifying it never affects the original. [3]

**Copy-on-write**: A strategy in which derived objects share data until one of them is modified, at which point a copy is made. Always enabled in pandas 3. [3]

**Coroutine**: A function defined with `async def`, whose execution can pause at each `await` and resume later, managed by an event loop. [2]

**CPU-bound**: Describes work whose speed is limited by computation, such as numerical processing. [2]

**CPython**: The standard implementation of Python, written in C, which compiles code to bytecode and executes it in an interpreter. [2]

## D

**Data cleaning**: Turning raw data into a trustworthy dataset: fixing types and formats, handling missing values, duplicates and outliers, and validating the result. Also called preprocessing. [3]

**Data leakage**: Information from the test data, or from the future, entering the training process, which makes a model look better than it really is. [7]

**Dataclass**: A Python class whose constructor, representation and comparison methods are generated from its declared fields. Dataclasses do not validate data. [2]

**DataFrame**: The main pandas data structure: a table with named columns, each with its own type, and an index of row labels. [3]

**Decorator**: A function that wraps another function to add behavior, applied with the `@` syntax. Used for retries, caching, timing, routing and tool registration. [2]

**Deep learning**: Machine learning with neural networks of many layers, which learn useful representations directly from raw data such as pixels, sound or text. [8]

**Dependency conflict**: A situation in which two packages require incompatible versions of the same dependency. [2]

**Deterministic**: Describes a system that always produces the same output for the same input. [1]

**Drift**: A change over time in the data a system receives, or in the relationship between inputs and correct outputs, that degrades quality without any code change. [36]

**dtype**: The data type of the elements of an array or column, such as float32, int64, str or category. [3]

**DuckDB**: An embedded analytical database that runs fast SQL queries directly on files such as CSV and Parquet, and on DataFrames. [3]

## E

**Embedding model**: A model that converts text, or other data, into a vector of numbers that represents its meaning, so that similar meanings get similar vectors. [16]

**Environment variable**: A named value provided to a process by its environment. The standard place for configuration and secrets that change between deployments. [2]

**Evaluation**: The systematic measurement of the quality of an AI system on a representative dataset, with defined metrics. It plays the role that tests play for deterministic code. [27]

**Evaluation-driven development**: The practice of improving an AI system by changing one thing at a time and measuring the effect of each change on an evaluation dataset. [1]

**Event loop**: The scheduler of asyncio, which runs coroutines and resumes each one when the operation it awaits is ready. [2]

**Expert system**: An AI program, common in the 1980s, that encodes the knowledge of human experts as a large set of if-then rules. [1]

**Exploratory data analysis (EDA)**: Getting to know a dataset before modeling it: its structure, distributions, relationships, missing values and anomalies. [3]

## F

**Fancy indexing**: Selecting array elements with an array or list of positions. Returns a copy. [3]

**Feature**: A measurable property of an example that is given to a model as input, such as the number of words in an email or the age of an account. [7]

**Figure (Matplotlib)**: The whole image in Matplotlib, which contains one or more axes (plots). [3]

**Fine-tuning**: Further training of a pretrained model on examples of a specific task, to adapt its behavior, style or format. [12]

**Fixture**: In pytest, a function that prepares data or resources for tests and is injected by name into the tests that need it. [2]

**Flat layout**: A project layout in which the package directory sits at the root of the project. [2]

**Foundation model**: A large model trained on very broad data, usually with a simple objective, that can be adapted to many different tasks. [1]

**Free-threaded Python**: A build of CPython without the global interpreter lock, experimental in Python 3.13 and officially supported but not default in 3.14. [2]

## G

**Generator**: A function that produces a sequence of values lazily with `yield`, pausing between values. (Also, in NumPy, the object that produces random numbers from a seed.) [2]

**Global interpreter lock (GIL)**: A lock in CPython that allows only one thread at a time to execute Python bytecode. [2]

**Glue language**: A language used to orchestrate components written in other, faster languages. Python's role in AI. [2]

**GPU (graphics processing unit)**: A processor with thousands of simple cores that perform arithmetic in parallel; essential for training and running deep learning models efficiently. [9]

**Gradual typing**: A type system in which type hints can be added progressively and untyped code keeps working. [2]

## H

**Hallucination**: An output of a language model that is fluent and plausible but false, or not supported by the sources the model was given. [12]

**Hidden state**: In a notebook, variables kept in the kernel's memory that no longer correspond to the visible cells, making results hard to reproduce. [2]

## I

**I/O-bound**: Describes work whose speed is limited by waiting for input and output, such as network requests or disk reads. [2]

**Imputation**: Replacing missing values with estimated values, such as the median of a column or the most frequent category. [3]

**In-context learning**: The ability of a language model to perform a task from instructions or examples given in the prompt, without any change to its parameters. [12]

**Index (pandas)**: The labels of the rows of a DataFrame or Series. [3]

**Indicator column**: A boolean column that records whether a value was originally missing, so that a model can learn from the missingness. [3]

**Instruction tuning**: Training a pretrained language model on examples of instructions paired with good responses, so that it follows instructions helpfully. [12]

**Interquartile range (IQR) rule**: An outlier detection rule that flags values more than 1.5 times the interquartile range below the first quartile or above the third quartile. [3]

## J

**Join**: Combining two tables on a key. An inner join keeps only matching keys, a left join keeps all rows of the left table, an outer join keeps all rows of both. [3]

**JSON Schema**: A standard format for describing the structure of JSON data. Used by LLM providers to define structured outputs and tool parameters. [15]

**Jupyter notebook**: A document that mixes code, outputs, charts and text, executed cell by cell by a kernel. [2]

## K

**Kernel (Jupyter)**: The running process that executes the cells of a notebook and keeps their variables in memory. [2]

## L

**Label**: The correct answer associated with a training example in supervised learning. In pandas, a label is also the name of a row or a column. [5]

**Large language model (LLM)**: A foundation model trained on very large amounts of text to predict the next token. A single LLM can summarize, translate, classify, extract, answer questions and write code. [12]

**Lax mode**: Pydantic's default validation mode, which converts compatible values (such as the string "42" to the integer 42). [2]

**Library (Python project)**: A Python project that other code imports. Libraries declare wide dependency ranges. [2]

**Lockfile**: A file that records the exact versions and hashes of every package in a project's dependency tree, so that the environment can be reproduced. [2]

**Long format**: A table layout with one row per observation, such as one row per customer and month. [3]

## M

**Machine learning (ML)**: The part of AI in which systems learn their behavior from data, instead of following rules written by a programmer. [5]

**Matplotlib**: The foundational plotting library of Python, built around figures and axes. [3]

**Matrix**: A two-dimensional array of numbers. [3]

**Mean**: The average of a set of values: their sum divided by their count. Sensitive to extreme values. [3]

**Median**: The middle value of a sorted set of values. A robust description of a typical value for skewed data. [3]

**Method chaining**: Writing a sequence of transformations as consecutive method calls, each returning a new object, forming one readable pipeline. [3]

**Missing at random (MAR)**: Missing values whose probability of being missing depends on other observed data, but not on the missing value itself. [3]

**Missing completely at random (MCAR)**: Missing values whose probability of being missing is unrelated to any data. [3]

**Missing not at random (MNAR)**: Missing values whose probability of being missing depends on the missing value itself. Ignoring them biases conclusions. [3]

**Missing value**: An absent value, represented in pandas as NaN, NaT or NA depending on the type. [3]

**Module**: A single Python file that can be imported. [2]

**Multimodal**: Describes a model that accepts or produces more than one kind of data, such as text, images and audio. [12]

## N

**Narrow AI**: An AI system that can only perform the specific task it was built for. [1]

**ndarray**: NumPy's n-dimensional array: numbers of a single dtype in a contiguous block of memory, described by a shape and strides. [3]

**Near-duplicate**: Records that describe the same entity with small differences, such as formatting or timestamps. [3]

**Neural network**: A mathematical function made of many simple units organized in layers, whose behavior is determined by parameters learned from data. [8]

**NumPy**: The fundamental Python library for fast arrays of numbers and the operations on them. [3]

## O

**Observability**: The ability to understand what happens inside a running system from the data it emits: logs, metrics and traces. [29]

**Open-weight model**: A model whose trained parameters are published, so that anyone can download it and run it on their own hardware. [37]

**Outlier**: A value far from the other values. It may be an error or a real and important observation. [3]

## P

**Package (Python)**: A directory of modules that can be imported as a unit; also a distributable project published on PyPI. [2]

**pandas**: The main Python library for tabular data, built around the DataFrame. [3]

**Parameter**: A number inside a model that is adjusted during training. Large models have billions of parameters. Also called a weight. [8]

**Parametrization**: In pytest, running the same test function with several sets of inputs. [2]

**Parquet**: A compressed, typed, columnar file format, much faster to read than CSV and able to load only selected columns. [3]

**Parse, don't validate**: The design principle of converting untrusted input into types that can only hold valid data, at the boundary of a system. [2]

**Polars**: A fast DataFrame library written in Rust, with an expression-based API and query optimization. [3]

**Prompt**: The input given to a language model: instructions, context, examples and the user's request. [14]

**Prompt injection**: An attack in which text written by an attacker, sent directly or hidden in content the model processes, manipulates a language model into ignoring or changing its instructions. [30]

**Protocol**: A type that describes the methods an object must have, regardless of its class (structural typing). Useful for swapping real and fake implementations. [2]

**Pseudo-random numbers**: Numbers that look random but are produced deterministically from a seed, so that a sequence can be reproduced. [3]

**Pure function**: A function whose output depends only on its inputs and that has no side effects. Easy to test and reuse. [2]

**Pydantic**: A Python library that validates, converts and serializes data based on type hints, and generates JSON Schema. [2]

**pydantic-settings**: A companion package of Pydantic that loads typed, validated configuration from environment variables and .env files. [2]

**pyproject.toml**: The standard configuration file of a Python project: metadata, dependencies, build backend and tool settings. [2]

**pytest**: The most widely used Python testing framework, based on plain assert statements, fixtures and parametrization. [2]

**Python Package Index (PyPI)**: The public repository from which Python packages are installed. [2]

## Q

**Quantile**: A value below which a given fraction of the data falls. The 95th percentile is the value below which 95% of the values fall. [3]

**Quartile**: The 25th, 50th (median) and 75th percentiles, which split sorted data into four equal parts. [3]

## R

**Reasoning model**: A language model trained to work through intermediate reasoning steps before giving its final answer, which improves results on complex problems at the cost of more tokens and time. [12]

**Reinforcement learning (RL)**: Learning which actions lead to high rewards through interaction with an environment, by trial and error. [12]

**Reproducibility**: The ability to obtain the same environment, data processing and results again, on another machine or at another time. [36]

**Reshaping**: Changing the shape of an array, or the layout of a table between long and wide formats, without changing its values. [3]

**Responsible AI**: The practice of developing and using AI in ways that are fair, safe, transparent, privacy-preserving and accountable. [1]

**Retrieval**: Finding the information, such as documents or passages, that is relevant to a request, so that it can be given to a model as context. [18]

**Reward**: In reinforcement learning, a numerical signal that tells the agent how good an action or an outcome was. [12]

**Ruff**: A fast Python linter and formatter. [2]

## S

**Scalar**: A single number; an array with zero axes. [3]

**seaborn**: A statistical plotting library built on Matplotlib that creates common charts from DataFrames in one call. [3]

**Seed**: The starting value of a pseudo-random number generator. The same seed always produces the same sequence. [3]

**Self-supervised learning**: Learning from labels created automatically from the data itself, for example predicting the next word of a text. It is how language models are pretrained. [12]

**Semantic versioning**: A versioning convention, MAJOR.MINOR.PATCH, in which the major number changes for incompatible changes, the minor for compatible features and the patch for fixes. [2]

**Serialization**: Converting an object to a format that can be stored or transmitted, such as a dictionary or JSON. [2]

**Series**: A one-dimensional labeled array in pandas; each column of a DataFrame is a Series. [3]

**Shape**: The size of an array along each of its axes, such as (32, 3, 224, 224) for a batch of 32 color images. [3]

**Skewed distribution**: A distribution with a long tail on one side, such as incomes or response times. Its mean is pulled toward the tail. [3]

**Split-apply-combine**: The pattern behind grouping: split rows into groups, apply a computation to each group, and combine the results into a table. [3]

**src layout**: A project layout in which the package lives in a `src/` directory, so that tests import the installed package rather than local files. [2]

**Standard deviation**: A measure of how spread out values are around their mean. [3]

**Static analysis**: Checking code for errors without running it, for example with type checkers such as mypy or Pyright. [2]

**Stream**: A sequence of data delivered piece by piece as it becomes available, such as tokens of a model's answer. [13]

**Strict mode**: A Pydantic validation mode that rejects values of the wrong type instead of converting them. [2]

**Strides**: The number of bytes to skip in memory to move one step along each axis of an array. They let NumPy create views without copying. [3]

**String dtype**: The dedicated pandas type for text, displayed as `str`, which is the default for text columns in pandas 3. [3]

**Supervised learning**: Learning from examples that are paired with the correct answers, called labels. [5]

## T

**Tensor**: An array with any number of dimensions. The main data structure of deep learning libraries. [3]

**Tidy data**: A table organization in which each variable is a column and each observation is a row. [3]

**Time series**: Data indexed by time, with operations such as resampling, rolling windows and shifting. [3]

**Tool**: A function or API that a language model can ask the application to call, to obtain information or to perform an action. [15]

**Transformer**: The neural network architecture, introduced in 2017, that processes all positions of a sequence in parallel and relates them with attention. The basis of modern language models. [11]

**Transposing**: Swapping the axes of an array, for example turning rows into columns. [3]

**Type hint**: An annotation that declares the expected type of a variable, parameter or return value. Not enforced by Python at runtime. [2]

## U

**Universal function (ufunc)**: A NumPy function that operates element by element on whole arrays in native code, such as `np.exp` or arithmetic operators. [3]

**Unsupervised learning**: Learning structure from data that has no labels, for example finding groups of similar customers. [5]

**uv**: A fast Python tool that installs Python versions, creates virtual environments, resolves and locks dependencies and runs commands in a project environment. [2]

## V

**Vector**: A one-dimensional array of numbers. [3]

**Vectorization**: Expressing a computation as operations on whole arrays instead of loops over elements, so that it runs in fast native code. [3]

**Version specifier**: A declaration of the versions of a package that a project accepts, such as `numpy>=2,<3`. [2]

**View**: An array that shares memory with another array. Modifying a view modifies the original. [3]

**Virtual environment**: An isolated directory of installed Python packages linked to an interpreter, so that each project has its own dependencies. [2]

## W

**Wheel**: A pre-built Python package archive for a specific Python version and platform, installed without compilation. [2]

**Wide format**: A table layout with one row per entity and one column per variable or time period. [3]

## Z

**z-score rule**: An outlier detection rule that flags values more than about three standard deviations from the mean. [3]

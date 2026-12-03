# Translation Guide: Arabic Edition of the Ebook

This guide defines how the ebook is translated into **Arabic** (`ar`). Every translator (human or AI) follows it, for every chapter, so that the edition stays consistent. The book exists in two editions only: English and Arabic. The English chapters in `../chapters/` are the source of truth; the translations live in `ar/chapters/`, with the same file names.

**Quality bar:** a professional technical translation, as published by a serious technical publisher. Accurate (nothing added, nothing removed, no change of meaning, every number and fact preserved), fluent (reads as if written in Arabic, not translated word by word), consistent (same term, same rendering, everywhere), and free of spelling, grammar and punctuation errors.

---

## 1. The Terminology Rule

**AI, machine learning and software jargon stays in English. Explanations are translated.** The reader will work in English-speaking teams and interviews; the English terms are the ones they must know. The prose around them is translated so that the ideas are easy to understand.

Concretely, for every term:

1. **Glossary terms stay in English** by default (the 357+ terms of `../references/glossary.toml`, for example *overfitting*, *training set*, *cross-validation*, *feature*, *embedding*, *prompt*, *fine-tuning*, *gradient descent*, *learning rate*, *pipeline*, *ROC AUC*, *precision*, *recall*, *accuracy*).
2. **Except the terms listed in `ar/terms.toml`.** These are school-level mathematics, probability and statistics words (*mean*, *vector*, *derivative*, *probability distribution*...), the name of the field (*artificial intelligence*), a few terms that Arabic technical writing always translates (*neural network*, *decision tree*), and some ordinary-language terms. Use exactly the rendering given there.
3. **Other technical words that are not in the glossary** follow the same logic: jargon stays in English (*fold*, *batch size*, *checkpoint*, *notebook*); ordinary words are translated (*model*, *data*, *prediction*, *error*, *example*, *column*, *row*, *file*).
4. **Verbs and the process nouns of ordinary language are translated:** *to train / training a model* → *درّب / تدريب النموذج*; *to predict / prediction* → *تنبّأ / التنبؤ*; *to learn* → *تعلّم*. Compound terms stay in English: *training set*, *training error*, *machine learning*, *deep learning*.
5. **Names never change:** products, libraries, functions, classes, parameters, file names, datasets, papers, companies (Python, scikit-learn, `train_test_split`, `n_jobs`, California housing, Kaggle).
6. **When unsure, keep the English term.** Consistency matters more than any single choice. If a new term will appear often, note it in your report so that it can be added to section 7 (or to `ar/terms.toml` if it is translated).

Write the English terms exactly as in the English edition (same spelling and capitalization in running text, lowercase unless it is a name or starts a sentence). In plurals, use the English plural (*الـ features*).

### When a glossary term is defined

The English edition puts a term in **bold** where it is defined. Keep the bold on the same term. For a term that stays in English, bold the English term inside the Arabic sentence. For a term listed in `ar/terms.toml`, bold the Arabic rendering and add the English term in parentheses the first time, because the reader must still learn the English word: **المتوسط** (*mean*).

---

## 2. What to Translate and What to Keep

| Element | Rule |
|---|---|
| Headings, paragraphs, lists, tables, block quotes, captions | Translate |
| Section numbers (`## 4.2 ...`) and chapter numbers | Keep the numbers; translate the words (`# الفصل 4: ...`) |
| Code blocks (` ```python `, ` ```bash `, any language other than `text`) | **Copy byte for byte.** Never translate code, comments, output or strings inside them |
| Inline code (`` `n_jobs=-1` ``) | Copy exactly; never translate or reformat |
| ` ```text ` blocks: formulas, shape notation and diagrams | **Copy byte for byte** (right-to-left text breaks monospace alignment). If a diagram or formula contains English phrases that the surrounding prose does not explain, add one Arabic sentence after the block that explains them |
| ` ```text ` blocks that are numbered steps written in sentences (Chapter 1 "Frame the problem...", Chapter 4 gradient descent algorithm, Chapter 5 workflow, Chapter 6 K-Means algorithm) | Replace the block by a normal Markdown numbered list (`1. ...`) in Arabic, one item per step, with the same steps and the same content |
| Links `[text](target)` | Translate the text; keep the target |
| Markdown attributes such as `{epub:type=copyright-page}` | Keep exactly |
| Bold, italics | Keep on the corresponding words |
| Product, book and paper titles | Keep the original title; you may add a translation in parentheses only if it helps |
| Tables | Same number of rows and columns; translate the cells; keep any code and numbers |

**Never add or remove content.** No translator's notes, no extra examples, no summaries, no omitted sentences. The only additions allowed are the English term in parentheses after a translated glossary term where it is defined (section 1), and the Arabic sentence after a diagram or formula block (above).

---

## 3. Numbers, Units and Formulas

- **Every number of the English text must appear in the translation**, with the same value. Do not round or recompute.
- Write numbers exactly as in English: Western digits (0-9), the same decimal point and thousands separators (`0.05`, `41,188`), and the percent sign after the number (`13.5%`). Do not use Eastern Arabic digits (٠-٩).
- Mathematical expressions in prose that the English writes in backticks stay in backticks and unchanged. Variable names (*x*, *w*, *p*) stay as they are.
- Negative numbers in prose are written as in English (`-1.3`); the build keeps their minus sign on the left in the right-to-left layout.

---

## 4. Arabic Conventions

- **Language:** Modern Standard Arabic (الفصحى), clear and contemporary, as in good technical publications. Address the reader in the second person singular (أنت). Avoid dialect, avoid heavy or archaic style, and do not translate word by word: restructure sentences naturally (Arabic often prefers the verb first).
- **English terms in Arabic sentences:** use `الـ` before an English term for the definite form (*الـ overfitting*, *الـ training set*), and attach prepositions to it (*بالـ*, *للـ*, *في الـ*). Do not use `الـ` before names (Python, scikit-learn) or code. Treat the English term according to the gender of its usual Arabic equivalent when an adjective or verb agrees with it.
- **Punctuation:** Arabic comma `،`, semicolon `؛`, question mark `؟`; colon `:` and full stop `.` as usual; quotation marks `« »`. Parentheses are written normally (the reader mirrors them).
- **Spelling:** correct hamzas (أ إ ء ؤ ئ), taa marbuta (ة) versus haa (ه), alif maqsura (ى) versus yaa (ي), and tanween where needed (مثلًا، عادةً). Add short vowels (tashkeel) only where a word would otherwise be ambiguous.
- **Mathematical vocabulary:** use the renderings of `ar/terms.toml` (for example *المتجه*، *المصفوفة*، *المشتقة*، *المتوسط*); they follow the most widely used Arabic technical terminology.
- **Headings:** `# الفصل 4: ...`, `## 4.2 ...`.
- **Avoid starting a paragraph, a list item or a table cell with an English word or with inline code** when a natural Arabic word order allows it; it reads more smoothly in a right-to-left layout.

---

## 5. Files, Workflow and Checks

| What | Where |
|---|---|
| English sources | `../chapters/...` |
| Translations | `ar/chapters/...`, same relative paths and file names |
| Translated titles, metadata | `ar/book.toml` |
| Terms written in Arabic | `ar/terms.toml` (keyed by the English glossary term) |
| Glossary definitions | `ar/glossary.toml` (keyed by the English term) |
| Generated glossary chapter | `ar/chapters/99-back-matter/glossary.md` (do not edit; run `make_glossary.py --lang ar`) |

**Workflow for a chapter:** read the whole English chapter first; translate; then re-read the translation against the English paragraph by paragraph (accuracy and omissions), then once more on its own (fluency, grammar, punctuation); finally run the checker (from `KINDLE-EBOOK-SOURCE/`):

```bash
python3 build/check_translations.py --lang ar --file chapters/part-1/ch04-the-mathematics-behind-machine-learning.md
python3 build/check_translations.py --lang ar            # every translated file
```

The checker compares each translation with its English source: headings and section numbers, code blocks (must be identical), text blocks, inline code, tables, links and numbers. It cannot judge the language; the two reading passes do.

**Updating the edition:** when an English chapter is added or changed, the Arabic chapter is updated in the same batch, the glossary definitions of new terms are translated, and both the English and the Arabic EPUB and AZW3 files are rebuilt. The Arabic AZW3 is converted with the extra right-to-left style (see the ebook source README). A translation is never left older than its English source.

---

## 6. Consistency Decisions (Updated After Each Batch)

Decisions taken while translating, to be reused by every translator. Add new ones here.

**Standard headings and phrases**

| English | Arabic |
|---|---|
| `## Key Takeaways` | `## الخلاصات الرئيسية` |
| "In practice:" (lead-in of a block quote) | «عمليًا:» |
| "Note:", "Warning:" (callout lead-ins) | «ملاحظة:»، «تحذير:» |
| "Chapter 7", "Section 16.2" (cross-references) | «الفصل 7»، «القسم 16.2» |
| "99% accurate" | «يصيب في 99% من الحالات» |
| Part numbers in tables and text (Part I to VI) | الجزء الأول إلى السادس (ordinal words) |
| Week ranges ("Weeks 1-4") | الأسابيع من 1 إلى 4 |
| Decades ("the 1980s") | «عقد 1980» (keeps the number) |

**Grammatical gender of English nouns.** Feminine: *loss*, *log loss*, *cross-entropy*, *feature*, *dataset*, *training set*, *test set*, *validation set*, *accuracy*, *precision*, *hallucination*, *array*, *seed*, *calibration*, *threshold*, *capacity*, *penalty*, *random forest*, *SVM*, *kernel trick*, *odds*, *odds ratio*, *entropy*, *silhouette score*, *elbow method*, *feature importance*, *permutation importance*, *k-NN* and *K-Means* (introduced with خوارزمية), *event loop*, *hidden state*, *package*, *copy*, Python, uv and conda (through لغة and أداة). Masculine: *gradient*, *gradient descent*, *learning rate*, *likelihood*, *cosine similarity*, *tensor*, *base rate*, *parameter*, *weight*, *shape*, *evaluation*, *baseline*, *prompt*, *agent*, *drift*, *view*, *classifier*, *regression*, *classification*, *ranking*, *ROC AUC*, *F1 score*, *ensemble*, *bagging*, *boosting*, *gradient boosting*, *impurity*, *inertia*, *centroid*, *cluster*, *decision boundary*, *early stopping*, *PCA*, *kernel*, *protocol*, *GIL*, *pipeline*, *data frame*; library names (NumPy, pandas, Pydantic, PyTorch...) are masculine, DuckDB feminine (قاعدة بيانات).

**Terms kept in English although they are not in the glossary:** *loss* and *loss function* (دالة الـ loss), *dataset*, *token*, *embeddings*, *vector search*, *semantic search*, *classifier*, *weights* (of a model, a form of *parameter*), *spam*, *array* (NumPy), *optimizer*, *evaluation set*, *mini-batch gradient descent*, *fold*, *batch size*, *checkpoint*, *notebook*, *scaling* (noun), *AI engineer*, *prompt engineering*, *structured outputs*, *tool calling*, *vector databases*, *model serving*, *threat modeling*, *foundation models*, *MLOps*, *CI/CD*, *APIs*, *debugging*, *containers*, *graphs*, *thread*, *process*, *framework*, *SDK*, *backend*, *frontend*, *linting*, *mock*, *iterator*, *slicing*, *quantization*, *latency* in lists of jargon. *Tool* in the agent sense stays English (*الـ tools*); software tools in the ordinary sense are translated (*الأدوات*).

**Terms translated although they are not in `ar/terms.toml`:** language model → النموذج اللغوي; churn, churners → المغادرة، العملاء المغادرون; e-reader → قارئ الكتب الإلكترونية; reflowable EPUB → EPUB ذو تخطيط مرن; callout → إطار; trade-offs → المفاضلات; system design → تصميم الأنظمة; data validation → التحقّق من صحة البيانات; production readiness → الجاهزية لبيئة الإنتاج; demo → العرض التجريبي; black box → الصندوق الأسود; learning library → مكتبة التعلّم; neuron → العصبون; layer (of a network) → الطبقة; class, positive class → الفئة، الفئة الموجبة; class (Python) → الصنف; score → الدرجة; *to scale features* → توحيد مقياس الـ features; loss landscape → تضاريس الـ loss; saddle point → نقطة السرج; plateau → الهضبة; local / global minimum → القيمة الصغرى المحلية / الشاملة; optimization → التحسين; noise → الضوضاء; Manhattan distance → مسافة مانهاتن; natural logarithm → اللوغاريتم الطبيعي; spam filter → مرشّح الـ spam; weighted sum → مجموع مرجّح; slope → الميل; length → الطول; Euclidean norm → النظيم الإقليدي; convex, non-convex → محدّب، غير محدّب; Gaussian → الغاوسي; percentage point → نقطة مئوية; orchestration → التنسيق; prototype → النموذج الأوّلي; interpreter → المفسِّر; function parameters → وسائط الدوال; unit tests → اختبارات الوحدة; true / false positive / negative → موجب صحيح، موجب خاطئ، سالب صحيح، سالب خاطئ; tenure → الأقدمية; segment → الشريحة; hyperplane → مستوى فائق; margin → الهامش; pruning → التقليم; split → التقسيم.

**Defined terms in bold:** for a term of `ar/terms.toml`, bold the Arabic rendering and add the English in parentheses the first time it is defined.

**Step lists that contain a formula:** when a converted step list has a formula line, keep the formula in a one-line ` ```text ` block inside the list item, copied exactly (as plain text it would be scrambled by the right-to-left layout).

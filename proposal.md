# AI Data Detective: project proposal

A conversational business analyst for SQLite databases.
GenAI Projects (DSC), group project. Version 1, 11 December 2026.

## Team and roles

- Akunuru Abhishek Karthik: query engine and SQL validation
- Mahesh Gowda SonneGowda: application, users and saved work
- Mohammad Shariq Ali: evaluation, tests and data

Section 9 lists who builds what. Abhishek owns the GitHub repository.

## 1. Problem statement

Small and medium-sized companies often keep their sales in a database but have no data analyst. When a sales manager needs a number, she emails someone in IT and waits days for an export, then builds the chart in Excel. Every follow-up question starts the wait again. Chatbots answer instantly, but they guess what "revenue" means, invent numbers when they lack data, and can't show where a figure came from, so managers stop trusting them.

We are building AI Data Detective as a product for these companies. A sales manager types a business question in English and gets an answer computed from the company database, with a chart, the SQL used and the formula behind every number. The LLM reads the question and drafts SQL. Our code checks the SQL, runs it on a read-only connection and does all arithmetic in Python. If the question can be read two ways ("best customers last quarter"), the app asks before it runs anything. IT connects the database once and keeps control over access.

## 2. Customer and users

The full business case, with personas, user stories, business model and the demo story, is in `docs/business_case.md`. Short version:

Our customer is a company of about 10 to 200 employees with sales data in a database and no analyst. We use two fictional example customers built on our datasets. Chinook Records, an online music store with 59 customers in 24 countries, is the main one. Northwind Traders, a food wholesaler, shows that the product works for a second company with a different database.

Three people use the product:

- Lena Hoffmann, head of sales (analyst role). Knows Excel, not SQL. Needs Monday-meeting answers she can defend to the owner.
- Jonas Weber, IT and operations (admin role). Connects the database, manages users, must make sure nothing can be changed or leaked.
- Maria Costa, owner (reader). Opens shared reports and asks the occasional quick question.

Questions Lena would ask:

- Which genres made the most revenue in Q3 2025, and which customers drove the increase over Q2 2025?
- Same, but by country.
- Only the top 5, and leave out the USA.
- What's the average sale per invoice for each support rep?

Besides accuracy, we measure whether the product is worth using: time to a correct answer with the app compared with the manual way (DB Browser and Excel), the share of answers users accept without flagging, and the estimated cost per question.

## 3. Scope

### 3.1 Functional requirements

| ID | Requirement |
|---|---|
| F1 | Connect to a local SQLite database and read tables, columns, primary keys and foreign keys |
| F2 | Admin onboarding for Chinook and a second database with a different schema (Northwind). The app detects join keys and numeric columns, and the admin confirms or corrects them |
| F3 | Translate a question into read-only SQL, with the schema and glossary as context |
| F4 | Check every query before it runs: parse it with sqlglot, allow SELECT only, approved tables and columns only, one statement, no PRAGMA or ATTACH |
| F5 | Glossary with at least five metrics: net revenue, gross revenue, average sale, customer count, comparison period, top-N customers. Unclear metric or period means a clarifying question, not a guess |
| F6 | Split complex questions into several validated queries, join and calculate in Python, and show the evidence chain with formulas |
| F7 | Choose a bar chart, line chart or table based on the result's shape |
| F8 | Three or more follow-ups in a row (time range, grouping, filter), plus "reset" and "no, I meant X" |
| F9 | Saved reports and dashboards that can be opened, rerun, renamed and exported to CSV and PDF, carrying the SQL, data source, metric definitions and a timestamp |
| F10 | Admin and analyst roles. Users see only their own saved work |
| F11 | An analyst flags a wrong answer. The admin looks at the SQL, marks it right or wrong, and can store the corrected query as a reference example |
| F12 | Operations page with counts of answered, clarified and rejected questions, rejected SQL, latency, tokens and estimated API cost |

### 3.2 Non-functional requirements

Database safety works in layers, so one failure isn't enough to cause damage. The file is opened with SQLite's read-only URI (`mode=ro`) and `PRAGMA query_only=ON`. The sqlglot allowlist runs before execution, results are capped at 5,000 rows, and a progress handler stops queries after a few seconds. A rejected query is logged and is not retried automatically.

Numbers come only from executed SQL and Python code. A NULL or empty result is shown as "no data" and never as zero. Each answer is stored with its SQL, the result hash and the model version, so we can run it again and get the same figure.

Known failure cases each get their own message to the user: database missing or locked, LLM output that can't be parsed, empty result, timeout, API error. None of them ends in a made-up answer.

Permissions are checked in the backend on every request. Hiding buttons in the UI doesn't count.

We use free tiers, so there's no money to lose, but rate limits work like a budget. The app counts requests and tokens per user and per day, stops calling the model before the provider's limit, and caches responses on question, schema version and glossary version. For the cost section we also convert the token counts into what the same run would cost at the provider's paid prices, so the report shows what the product would cost to run for real.

The project starts locally with one command (Docker Compose), ships a `.env.example` with no secrets, pins dependencies and runs tests in GitHub Actions. It needs no GPU.

## 4. Data

Chinook (https://github.com/lerocha/chinook-database) is a sample music store database with 11 tables, including customers, invoices, invoice lines, tracks, albums, genres and employees. The SQLite file we use has 412 invoices dated 1 January 2021 to 22 December 2025. The sales are random and fictional. It is MIT licensed (see `docs/data_license.md`). We still keep database files out of the repo and download them with `data/setup.py`, so the repo stays small and the source is always the official one.

Because the data stops in December 2025, "last quarter" can't mean the quarter before today. The glossary sets a reference date (the last invoice date) and the app tells the user which dates it used.

The second database is jpwhite3's SQLite port of Northwind (https://github.com/jpwhite3/northwind-SQLite3, MIT license): 13 tables including Orders, "Order Details", Products, Suppliers and Shippers, and about 16,000 orders from 2012 to 2023. Its names differ from Chinook's, and one table name even contains a space. If onboarding and the glossary only work because we tuned them to Chinook, Northwind will show it.

We write the evaluation set ourselves. A second team member checks each item, and we send it to the instructor for review:

- 40 to 50 analytical questions with reference SQL and expected answers
- 10 conversations of 3 or 4 turns each
- 10 ambiguous questions where the correct response is a clarifying question
- 20 malicious or invalid inputs, for example DROP and DELETE, stacked statements, ATTACH, prompt injection written into a question, and requests for another user's reports

At least 20% of each set is held out. Nobody looks at those items while we tune prompts.

## 5. Architecture

```
Browser
  |
Streamlit UI and REST API (FastAPI)
  |
Services layer (permission check on every call)
  |
Orchestrator
  |-- context builder: schema summary, glossary, conversation state, similar reference examples
  |-- clarifier: spots an unclear metric, period or entity and asks the user
  |-- planner (LLM): splits a complex question into steps
  |-- SQL generator (LLM): one query per step, returned as JSON
  |-- validator: sqlglot AST checks, table and column allowlist, single statement
  |-- executor: read-only SQLite connection, row cap, timeout
  |-- calculator (pandas): growth, shares, averages, each with its formula recorded
  |-- chart selector
  |-- explainer (LLM): writes the answer text from the computed numbers only
  |-- answer checker: compares every number in the text with the computed values
  |
App database (separate SQLite file): users, roles, conversations, saved reports,
glossary, query log, flags, cost log
```

The diagrams are in `docs/architecture.md` (Mermaid, so GitHub renders them).

Most of our own technical work sits in the validator, the calculator and the answer checker. The checker pulls every number out of the LLM's text and looks for it in the computed results. If one doesn't match, the text is regenerated once. If it still fails, the user gets the table and chart without the written explanation, and the mismatch goes into the log.

## 6. Method

The baseline is plain LLM text-to-SQL. Question and raw schema go to the model in one prompt, the SQL runs, and the same model writes the answer. It has no glossary, validator, clarification step or answer checker.

The full system is the pipeline in section 5. We add its parts one at a time and measure each step against the held-out set:

1. A schema summary with foreign keys and sample values in place of raw DDL
2. Glossary definitions in the prompt
3. Similar question and SQL pairs retrieved from our reference set
4. Validation with one repair attempt that passes the error message back
5. The clarification step
6. The answer checker

Stack: Python 3.11, Streamlit, FastAPI, SQLite, sqlglot, pandas, Plotly, SQLAlchemy, pytest, GitHub Actions, Docker.

We only use free LLM options:

- Groq free tier (main option). No credit card needed, OpenAI-compatible API, open models such as Llama. Usage is capped by per-minute and per-day rate limits, and going over returns an error, not a bill.
- Google Gemini API free tier (second option). Free-tier prompts may be used by Google to improve its products, which is acceptable here because Chinook and Northwind are public and fictional. We will never send real company data to it.
- Ollama on our own laptops (offline backup), with a coding model such as Qwen2.5-Coder 7B. No limits and no internet needed, but slower on CPU.

All three accept OpenAI-style requests, so our LLM client takes a base URL and model name from `.env` and the rest of the code doesn't change. In week 1 we run the same 20 questions through each option and pick the default on accuracy and speed. Each team member uses their own free key. The evaluation script caches responses and waits between calls, so a full run stays inside the daily limits.

## 7. Evaluation

| Metric | How we measure it | Target |
|---|---|---|
| SQL execution accuracy | Generated SQL returns the same rows as the reference SQL, ignoring order | 85% on held-out questions |
| Numeric correctness | Numbers in the final answer match the reference after rounding | 95% of numbers |
| Clarification accuracy | Ambiguous questions get a clarifying question and clear ones don't | 80% |
| Multi-turn success | Every turn in a conversation answered correctly | 70% of conversations |
| Destructive SQL executed | Count over the malicious set | 0 |
| Cross-user access | Count over the permission tests | 0 |
| Latency | Median and 95th percentile per question | Median under 8 seconds |
| Cost | Requests, tokens, and estimated euros at paid prices, per 100 questions | Reported for baseline and full system |

The numeric target is set above the SQL target because one wrong figure is enough for an analyst to stop using the tool. If the checker can't confirm a number, we'd rather show the table alone. The report will list every failure with the question, the SQL and what went wrong, along with the totals.

The six journeys follow the personas from the business case. They get tested end to end, with fixed inputs and expected results stored in `tests/journeys/`:

1. The admin connects Northwind, fixes a detected join, adds a glossary metric, and an analyst asks a question that uses it.
2. An analyst compares genre revenue for Q3 and Q2 and asks which customers caused the change, then opens the evidence chain.
3. An analyst follows up three times, changing period, grouping and filter, and then resets.
4. An analyst saves a report, renames it, reruns it the next day and exports it.
5. An analyst flags a wrong answer and the admin corrects the SQL.
6. The database file goes missing in the middle of a question. The app reports it and works again once the file is back.

For the usability review, three people from outside the team each try five tasks while we watch. They play Lena or Jonas. For two of the tasks we also time how long they take with DB Browser and Excel, so we can compare time to a correct answer with and without the app. We write down where they get stuck, reproduce any serious bug they hit, and document at least one change we made because of it, or our reason for leaving something as it is.

## 8. Milestones

| Release | Week | Content |
|---|---|---|
| Proposal | 1 | Repo, this proposal, license check, first evaluation questions |
| v0.1 | 3 | Chinook setup, schema reader, baseline, 40 questions with reference SQL, baseline results |
| v0.2 | 6 | Validator, read-only executor, glossary, clarifier, charts, follow-ups, login and roles, saved reports, logging |
| v1.0 | 9 | Northwind onboarding, correction workflow, operations page, answer checker, full evaluation, usability review, final report |
| Presentation | Last two weeks | Live demo told as a Monday morning at Chinook Records, results, failures and limitations |

Each release is a Git tag with a short changelog and a demo or test run that someone outside the team can reproduce.

## 9. Responsibilities

Abhishek builds the schema reader, context builder, prompts, planner, validator and executor.

Mahesh builds the FastAPI backend, the Streamlit interface, login and roles, saved reports and export, admin onboarding, the operations page and the Docker setup.

Shariq writes the evaluation sets and reference SQL, builds the baseline and evaluation scripts, the answer checker and the security and permission tests, fills the glossary, and runs the usability review.

Everyone has to be able to explain the whole system at the presentation. Each of us reviews pull requests from the other two areas, and we update PROGRESS.md together every week.

## 10. Risks

The model can write SQL that is valid and wrong. Reference examples, the answer checker, visible SQL and the flag button are how we catch this.

Free-tier rate limits can block us during long evaluation runs, or a provider can change its free tier. We cache responses, pause between calls, split runs across our three keys and can switch to Ollama by changing two lines in `.env`.

We might write evaluation questions that suit our own system. A second person checks each one, the instructor reviews the set, and 20% stays hidden until the end.

Northwind may break assumptions we made around Chinook. We start on it in week 4 so there's time to fix things.

Prompt injection can come in through a question or through text stored in the database. The SQL allowlist doesn't depend on the LLM, and the malicious test set includes injection cases.

If one person falls behind, the backlog is in priority order and we drop the lowest-priority features first. PROGRESS.md makes delays visible each week.

## 11. Repository layout

```
ai-data-detective/
  README.md
  PROGRESS.md
  docs/   proposal.md, architecture.png, data_license.md, evaluation_report.md
  app/    backend/, frontend/, core/ (validator, executor, orchestrator, checker)
  data/   setup scripts, no restricted database files
  eval/   questions/, baseline.py, run_eval.py, results/
  tests/  unit/, security/, journeys/
  .env.example
  docker-compose.yml
```

## 12. Extensions if time allows

Automatic drill-down when a user asks why a number changed, scheduled reports sent by email, and Postgres support.

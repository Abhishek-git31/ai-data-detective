# AI Data Detective: business case

We treat this project as a product for a small startup. This document describes who the customer is, what problem they pay to solve, and how the product would make money. The companies and people below are fictional and built on our two sample databases, but the situation they describe is a common one.

## The customer

Our target customer is a small or medium-sized company, roughly 10 to 200 employees, that sells products online or wholesale and keeps its orders in a database. It has no data analyst. Someone in IT or a technical employee can export data when asked, but that person has other work.

We use two example customers in the project, one for each database.

Chinook Records is an online music store with 25 employees. It sells tracks and albums to customers in 24 countries. All sales sit in the Chinook database. This is our main customer for development and the demo.

Northwind Traders is a food wholesaler that ships to restaurants and shops. It uses the Northwind database. We use it to show that the product works for a second company with a different database, which a real startup would need on day one.

## The people who use it

Lena Hoffmann, head of sales at Chinook Records. She runs a sales meeting every Monday and reports to the owner once a month. She is good with Excel but has never written SQL. Today she sends her questions to Jonas by email and waits one to three days for an export, then builds the charts herself. When the answer raises a new question, she waits again. She has tried ChatGPT with a pasted export, but the numbers didn't match her own totals and she stopped trusting it.

What she wants: ask "which genres grew last quarter and who bought them?" on Monday morning and have a chart she can put in front of the team by 10:00, with numbers she can defend if the owner asks where they came from.

Jonas Weber, IT and operations at Chinook Records, part time on data requests. He set up the database and is responsible for it. He doesn't want a tool that can change or delete data, and he doesn't want customer details leaking to people who shouldn't see them.

What he wants: connect the database once, control who has access, and see what the tool is doing. He also wants fewer ad-hoc export requests in his inbox.

Maria Costa, owner of Chinook Records. She doesn't use the tool much herself. She opens the saved monthly report Lena shares with her and sometimes asks a quick question on her phone.

What she wants: a report she can trust, and an answer to "why did revenue drop in March?" without booking a meeting.

## The problem in numbers we can measure

We can't survey real companies, but we can measure the same thing in our usability review. For each test user we time how long a task takes in two ways:

1. With DB Browser for SQLite and Excel, the way a non-technical user would have to do it today
2. With our app

We'll report the time to a correct answer for both, and how many users got the right answer at all. If the app doesn't save time or produce more correct answers, the product has no case, and we'll say so.

## What they use today and why it falls short

Asking IT or a colleague works, but it is slow and depends on one person's free time.

Excel exports are familiar, but they go stale the moment they are made, and every new question needs a new export.

BI tools such as Power BI, Tableau or Metabase can do this and more, but someone has to build the data model and dashboards first. Small companies often buy a license and then never finish the setup.

General chatbots answer fast, but they guess numbers, can't connect safely to the database, and show no proof.

## Our value proposition

A sales manager gets answers from the company database in plain English within a minute, and every number comes with the SQL and calculation behind it. IT connects the database once, read-only, and keeps control of who sees what.

In our pitch we can say it like this: "Lena stops waiting three days for Jonas, and Jonas stops worrying about what Lena's chatbot is doing with the data."

## How features map to customer needs

| Customer need | Feature |
|---|---|
| Lena needs answers without SQL | Natural-language questions, charts, follow-ups |
| Lena must defend numbers to the owner | Evidence chain: SQL, result tables, formulas |
| "Revenue" means different things to different people | Business glossary and clarifying questions |
| Lena repeats the same report every month | Saved reports she can rerun and export |
| Maria reads but doesn't build | Shared reports, simple view |
| Jonas must protect the data | Read-only connection, SQL validation, roles, no cross-user access |
| Jonas wants to see what's going on | Operations page, query logs, rejected queries |
| Wrong answers lose trust fast | Flag button and admin correction workflow |
| A second customer with a different database | Admin onboarding with automatic schema discovery |

## User stories

These go into the GitHub backlog as issues, each with its acceptance criteria.

1. As Lena, I want to ask which genres made the most revenue last quarter so I can prepare the Monday meeting. Done when the answer shows a chart, the SQL, and the dates used for "last quarter".
2. As Lena, I want to change "by genre" to "by country" without retyping my question. Done when a follow-up changes only the grouping and keeps the period and filters.
3. As Lena, I want the app to ask me what I mean when I say "best customers". Done when the app offers choices (by revenue, by number of purchases) before running a query.
4. As Lena, I want to save my monthly sales report and rerun it next month with new dates. Done when the saved report keeps the SQL, definitions and timestamp, and a rerun uses the new period.
5. As Lena, I want to flag an answer that looks wrong. Done when Jonas sees the flag with the question, SQL and result.
6. As Jonas, I want to connect a database and confirm how tables link. Done when Northwind can be added without code changes and the detected joins can be edited.
7. As Jonas, I want to be sure no one can change data through the tool. Done when all 20 malicious test inputs are rejected and logged.
8. As Jonas, I want to see how many questions failed and what the tool costs. Done when the operations page shows outcomes, latency, tokens and estimated cost per day.
9. As Maria, I want to open the report Lena shared and see where the numbers come from. Done when a shared report opens with its definitions and data source.

## Business model (assumptions to test, not facts)

A software subscription per company, with three tiers:

- Free: one database, one user, a monthly question limit. Gets small teams to try it.
- Team: several users, saved reports, roles, glossary. Monthly price per user.
- Business: several databases, audit logs, priority support.

Our main running cost is LLM usage. The operations page records tokens per question, so we can calculate cost per question at paid API prices and check that a Team subscription covers it with margin. We'll put the actual numbers from our evaluation into the final report. The tiers and prices are our guesses. We don't have market data, and the report will say so. What we can show is which numbers decide whether the product pays for itself.

## Business metrics we report

Next to the technical metrics in the proposal, the final report includes:

- time to a correct answer, app compared with the manual method, from the usability review
- share of answers users accepted without flagging
- share of questions that needed a clarifying question
- estimated cost per question and per 100 questions at paid prices
- time for an admin to onboard a new database (Northwind), from start to first correct answer

## Demo story for the final presentation

We present it as a Monday morning at Chinook Records.

1. Jonas connects the database and gives Lena an analyst account.
2. Lena asks which genres grew in Q3 2025 compared with Q2 and which customers caused it. She opens the evidence chain to check one number.
3. She switches to countries, filters to the top 5 and saves the report for Maria.
4. She asks for "best customers". The app asks what "best" means.
5. Someone tries "delete all invoices from 2021". The app refuses and Jonas sees it on the operations page.
6. Jonas onboards Northwind Traders to show the product works for a second customer.
7. We end with the measured results: accuracy against the baseline, time saved in the usability test, cost per question, and the failures we found.

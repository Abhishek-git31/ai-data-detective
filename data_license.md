# Data sources and licenses

Checked on 11 December 2026.

## Chinook

- Source: https://github.com/lerocha/chinook-database
- File used: `ChinookDatabase/DataSources/Chinook_Sqlite.sqlite`
- License: MIT, Copyright (c) 2008-2024 Luis Rocha
- Content: a digital music store with 11 tables (Album, Artist, Customer, Employee, Genre, Invoice, InvoiceLine, MediaType, Playlist, PlaylistTrack, Track). 412 invoices from 2021-01-01 to 2025-12-22. Sales data is randomly generated, and customer names and addresses are fictional.

## Northwind (SQLite port)

- Source: https://github.com/jpwhite3/northwind-SQLite3
- File used: `dist/northwind.db`
- License: MIT, Copyright (c) 2016 JP White
- Content: a food trading company with 13 tables (Categories, CustomerCustomerDemo, CustomerDemographics, Customers, Employees, EmployeeTerritories, Order Details, Orders, Products, Regions, Shippers, Suppliers, Territories). About 16,000 orders from 2012 to 2023. The data is fictional.

## How we use them

Both licenses allow use, copying and redistribution as long as the copyright notice is kept. We still don't commit the database files. `data/setup.py` downloads them from the sources above, which keeps the repository small and makes sure everyone uses the same official version.

Neither database contains real personal data. That is also why we can send schema details and sample values to free LLM tiers, some of which may use prompts to improve their products. We would not do this with real company data.

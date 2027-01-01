---
title: "For Recruiters & Collaborators"
description: "Raidan Sandra (Rei Reltroner), independent software developer with a product engineering focus. Evidence-based web application improvements, functional QA, bug fixes, and portfolio case studies including a live procurement and inventory demo."
date: "2026-11-18"
lastUpdated: "2027-01-01"
published: true
image: "/images/for-recruiters-banner.webp"
---

# For Recruiters & Collaborators

I'm **Raidan Sandra (Rei Reltroner)**, an **independent software developer with a product engineering focus**, based in Indonesia.

I help turn broken workflows, incorrect data, and unclear user requirements into practical, maintainable web solutions. My starting point is the problem people actually encounter, not a particular framework.

**My approach:** **Problem → Solution → Result.** I clarify the expected behavior, investigate the cause, agree on a manageable scope, implement or test the solution, and document what has been verified.

I am open to remote software engineering roles, freelance projects, and professional collaboration where I can contribute to useful products and learn from real user needs.

## Current Focus: Web Application Problem Solving

- **Functional QA:** check agreed browser workflows and produce clear, reproducible bug reports with expected and actual results, severity, and visual evidence.
- **Bug fixes and improvements:** investigate issues in existing applications, such as incorrect form validation, broken interactions, stale interface state, and operational workflow friction.
- **Web application development:** build or improve focused business tools, dashboards, and user-facing workflows around clearly defined requirements.

I prefer small, well-defined initial engagements with realistic milestones and a clear handover. Testing methods, permitted actions, and any AI-assisted tooling are agreed with the client before accessing their systems; scripted results are personally reviewed before delivery.

**[Explore my public inventory demo](https://demo-inventory.reltroner.com/)** · **[Functional QA service on Upwork](https://www.upwork.com/services/product/development-it-functional-web-app-testing-with-clear-reproducible-bug-reports-2137421518373578417)**

My freelance client portfolio is at an early stage. The projects on this page demonstrate independent engineering work or educational work, rather than paid client testimonials or unverified business impact.

## Experience

| Role / engagement | Organization / project | Period |
| --- | --- | --- |
| Independent Software Developer | Reltroner Studio and independent projects | Mar 2025 – Present |
| Full-Cycle Solutions Associate (project-based, remote) | Skill-Wanderer | Mar – Sep 2026 |
| ERP Architecture & Affiliate Enablement | Tradixa Retail Management System | Jun – Sep 2026 |

At **Reltroner Studio**, I have worked on frontend products, data tools, course publishing, hosting migration, and newsletter runtime fixes. At **Skill-Wanderer**, I contributed UI/SSR fixes, integration debugging, and cross-layer identity/API work with deployment checks. For **Tradixa**, I translated inventory, WMS, purchasing, and finance workflows into client-discovery narratives.

## Selected Engineering Work

### 01 | Reltroner Stock & Purchasing: Procurement and Inventory Reliability

**Problem:** In purchasing and warehouse workflows, selecting the wrong product, accepting fractional quantities for whole-piece items, receiving more than was ordered, or leaving stale error messages visible can lead to incorrect stock records and confused users.

**Solution:** Built an independent procurement and inventory application with stock visibility, purchasing requests, purchase orders, role-specific views, and quantity validation. Created a separate public demo with synthetic data so anyone can explore the workflows without accessing production systems or changing stored records. Reproduced functional issues, corrected their behavior, and retested the relevant scenarios.

**Result:** The public demo provides an inspectable example of product selection, unit-aware quantity validation, over-receipt prevention, inline error handling, and filter persistence. The 1 January 2027 release retest recorded **15/15 scripted smoke checks passing in Chrome and 15/15 in Edge**. These are scoped demo results; further visual refinements are ongoing.

**Try it yourself:** Click Explore the demo, select Warehouse under View as, and choose Receive PO-000011 on the Dashboard. Enter `DEMO-001` in Delivery reference and `15` in Receive quantity for ADP-USBC-HDMI, then click Post receipt. The form rejects the quantity because only 14 remain. Change it to `14` and click Post receipt again to see the confirmation preview; the final Confirm button is disabled.

**Evidence:** **[Live public demo](https://demo-inventory.reltroner.com/)** · [Functional QA service and sample reporting on Upwork](https://www.upwork.com/services/product/development-it-functional-web-app-testing-with-clear-reproducible-bug-reports-2137421518373578417)

![Reltroner Stock and Purchasing demo warehouse dashboard showing low-stock items, pending approvals, open and overdue purchase orders, and the receiving queue.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@9bb63ab81d8f87cc2ba66bfddb9d4f7ea853e891/landing-page-resource/images/demo-inventory.webp)

*Interface screenshot: a warehouse dashboard with synthetic inventory and purchasing data. The public demo is read-only; it demonstrates selected frontend workflows and validation, not live backend transactions, client adoption, or paid client work.*

### 02 | Reltroner Statistics: Source Drift & Evidence

**Problem:** Production-source information and proposed revisions needed comparison without losing provenance or confusing drafts with published facts.

**Solution:** Built SHA-pinned Git comparisons, typed evidence graphs, Python analytics, eight-format reporting, and read-only REST/MCP interfaces.

**Result:** A reproducible pinned baseline compared **448 paths** and generated **422 JSON-field findings**. Documented *local* verification: **180 Node**, **24 Python**, and **441 browser tests passed** (one browser test skipped by configuration).

**Evidence:** [Source repository](https://github.com/Reltroner/reltroner-statistics) · [Architecture and documentation](https://github.com/Reltroner/progress-documentation/tree/main/reltroner-statistics) · **[Live deployment](https://statistics.reltroner.com/)**

The figures above are pinned-baseline and documented local-test results, **not** proof that the latest commit is deployed on the public website.

![Reltroner Statistics analysis interface showing a bubble chart of fictional Asthorteran national data, with configurable axes and population-based bubble sizes.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/statistic-screenshot.webp)

*Interface screenshot: the analysis workspace for modeled fictional national data. This illustrates the product interface, not verification of the pinned test baseline or current deployment SHA.*

### 03 | Reltroner Studio: Reader-First Content Discovery

**Problem:** A large, multi-topic creative archive gave first-time visitors no obvious entry point.

**Solution:** Developed separate reader and creator journeys, spoiler-light reading previews, ranked public-content search, and reusable collection navigation.

**Result:** The codebase implements distinct entry pages, searchable collections, and connected article-reading paths, without requiring new readers to navigate the entire archive first.

**Evidence:** [Source repository](https://github.com/Reltroner/reltroner-studio) · **[Live deployment](https://reltroner.com/)** · [Reader journey](https://www.reltroner.com/readers) · [Creator journey](https://www.reltroner.com/creators)

![Reltroner Studio archive interface showing country-profile cards, reading times and navigation.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/screenshot-studio.webp)

*Interface screenshot: the archive's country-profile cards and discovery navigation.*

### 04 | Reltroner LMS-FE: Course Content & UX

**Problem:** Duplicated lesson information and inconsistent publishing rules risked stale navigation and the exposure of unpublished drafts.

**Solution:** Organized courses around validated MDX, explicit publication allowlists, course-aware lesson routes, and accessible available/planned curriculum labels.

**Result:** The current catalog presents **Worldbuilding Operating System** with **one authored public lesson**. Its broader **89-lesson curriculum is a plan, not a claim of 89 completed lessons**; unpublished material is excluded from public static output through validated publishing rules.

**Evidence:** [LMS-FE source](https://github.com/Reltroner/LMS-FE) · **[Live deployment](https://lms.reltroner.com/)** · [Course architecture](https://github.com/Reltroner/LMS-FE/blob/main/COURSE_ARCHITECTURE.md) · [Course implementation](https://github.com/Reltroner/LMS-FE/blob/main/src/catalog/courses/worldbuilding-operating-system/course.ts)

![Reltroner Learning Academy lesson page showing What Is Worldbuilding, media tabs, and planned curriculum entries.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/lms-screenshot.webp)

*Interface screenshot: the authored Worldbuilding Operating System lesson, its media options, and planned curriculum entries.*

### 05 | Reltroner HRM: Operational Workflow Delivery

**Problem:** Employee records, attendance, leave, payroll, and task tracking needed a coherent operational workflow.

**Solution:** Implemented Laravel HRM modules for staff, departments, tasks, attendance, leave, and payroll, alongside deployment troubleshooting documentation.

**Result:** Delivered connected HRM workflows and a reproducible deployment guide covering database, DNS, and SSH release issues. No unverified business-impact percentage is claimed.

**Evidence:** [Source repository and deployment guide](https://github.com/Reltroner/reltroner-hr-app) · **[Live deployment](https://hrm.reltroner.com/)**

![Historical Reltroner HRM roles management interface showing the role list, search and view, edit and delete actions.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@12e59ad1686d98289eccccd932732f2d83c7b990/landing-page-resource/images/screenshot-project-hrm-dulu.jpg)

*Historical interface screenshot: the Roles module with role management controls and navigation to other HR workflows. This illustrates an earlier version, not the current deployment state.*

### 06 | Expense & Budget Visualizer: RevoU Coding Camp (Educational Project)

**Problem:** Individual expense records can make it difficult to understand spending patterns and monthly limits.

**Solution:** Implemented a responsive client-side web application using HTML, CSS, Vanilla JavaScript, Chart.js and browser Local Storage. Kiro specifications document requirements, design, tasks and verification planning. Input validation, storage error handling and a chart fallback address common failure conditions.

**Result:** The source implementation covers the four core MVP components (transaction entry, transaction list, total spending and category chart) and all five optional features (custom categories, monthly summaries, sorting, spending limits and light/dark mode). The brief required three of the five optional challenges. This is an educational project, not paid client work; implementation coverage and planned QA are not proof of independently passed runtime tests.

**Evidence:** [Source repository](https://github.com/Reltroner/CodingCamp-23November26-ReiRaidan) · [Kiro specifications](https://github.com/Reltroner/CodingCamp-23November26-ReiRaidan/tree/main/.kiro/specs/expense-budget-visualizer) · [Project demo](https://reltroner.github.io/CodingCamp-23November26-ReiRaidan/)

![Expense & Budget Visualizer in dark mode showing the monthly expense summary, transaction entry form and category distribution pie chart.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@12e59ad1686d98289eccccd932732f2d83c7b990/landing-page-resource/images/screenshot-project-minicourse-revou.webp)

*Interface screenshot: monthly spending summary, transaction input and category distribution in dark mode. The displayed amounts illustrate the interface, not a financial outcome or independently verified QA result.*

## Additional Project Perspective: ERP & B2B Communication

For **Tradixa Retail Management System** (Jun–Sep 2026), I mapped retail ERP concepts, including inventory, warehousing, procurement, payments, and finance, into specific business problems for discovery and affiliate communication. This was a **business architecture and enablement engagement**, not a claim to have built the Tradixa product.

## Technical Toolkit

| Area | Technologies and practices |
| --- | --- |
| Frontend & content | Next.js, React, Astro, TypeScript, JavaScript, HTML, CSS, Tailwind CSS, MDX, Chart.js, browser Local Storage, accessible navigation |
| Data engineering | Python, SQL, PostgreSQL, deterministic source comparison, provenance, Zod / JSON Schema, ECharts |
| APIs & platform | REST, read-only MCP, Laravel, PHP, Cloudflare Pages/Workers, GitHub Actions, Docker |
| Quality & delivery | Scripted browser scenarios, functional QA, reproducible bug reports, Node tests, Python tests, Playwright, source validation, reproducible builds, release verification, Kiro-assisted specification and QA planning |
| Additional professional exposure | Keycloak, OIDC/SSO, identity boundaries, Kubernetes/Rancher integration debugging |

These skills are supported by different projects and roles; the **LMS-FE case study above is intentionally limited to course content and frontend UX**.

## How I Work With Clients and Teams

- **Understand the problem:** listen to the user's pain point, identify the affected workflow, and clarify the expected outcome before proposing a solution.
- **Agree on scope:** define what is included, what is excluded, and how acceptance will be verified before implementation.
- **Investigate and deliver:** select the appropriate tools, make focused changes, and communicate progress or blockers.
- **Verify the result:** distinguish what source code implements, what tests demonstrate, and what has actually been confirmed in a deployed environment.
- **Provide a clear handover:** document changes, reproduction steps, test results, remaining limitations, and practical next actions.

## Education & Certification

**Universitas Andalas**: Information Systems coursework (no degree claim).

**Harisenin.com**: Full-Stack Developer Bootcamp, Batch 22 (in progress).

**RevoU**: Intro to Software Engineering, one-week Coding Camp, Batch 23 November 2026. Certificate of Attendance issued November 27, 2026 (CCSE-231126-01-1-00043). [Educational project](https://github.com/Reltroner/CodingCamp-23November26-ReiRaidan).

![RevoU Intro to Software Engineering certificate of attendance awarded to Raidan Malik Sandra on November 27, 2026.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/screenshot-revou-minicourse.webp)

**Codepolitan**: Developing an HRIS System with Laravel 12, May 2025. [Certificate](https://www.codepolitan.com/c/T250HUZ/).

**Codepolitan**: Directory Listing App Development, course completion on March 10, 2025. [Certificate](https://www.codepolitan.com/c/YUJTFWX/).

![CODEPOLITAN Directory Listing App course completion certificate awarded to Rei Reltroner on March 10, 2025.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/direktori-listing.webp)

**Kelas DiGi**: YouTube Career Blueprint, national workshop participation.

![Kelas DiGi national workshop participation certificate for YouTube Career Blueprint awarded to Rei Reltroner.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/rei-kelas-digi.webp)

These certificates document learning milestones and participation; they are not evidence of paid client engagements or professional licensure.

## Roles & Collaboration

Open to **Product Engineer, Software Developer, Web Application Developer, and Full-Stack Developer** opportunities, as well as focused freelance QA and bug-fixing projects. I prefer remote collaboration with clear responsibilities, realistic scope, and opportunities to contribute to existing products.

If your team has a broken workflow, a reproducible application problem, or a well-defined product improvement, I would welcome a conversation about the problem and the outcome you need.

## Contact & Portfolio

- **Email:** [studio@reltroner.com](mailto:studio@reltroner.com)
- **Website:** [reltroner.com](https://www.reltroner.com)
- **GitHub:** [Reltroner](https://github.com/Reltroner) · [reltronersk](https://github.com/reltronersk)
- **LinkedIn:** [Rei Reltroner](https://www.linkedin.com/in/rei-reltroner-a3a7b8173/)
- **Public inventory demo:** [demo-inventory.reltroner.com](https://demo-inventory.reltroner.com/)
- **Freelance service:** [Functional web application testing on Upwork](https://www.upwork.com/services/product/development-it-functional-web-app-testing-with-clear-reproducible-bug-reports-2137421518373578417)
- **Project evidence:** [Statistics](https://github.com/Reltroner/reltroner-statistics) · [Studio](https://github.com/Reltroner/reltroner-studio) · [LMS-FE](https://github.com/Reltroner/LMS-FE) · [HRM](https://github.com/Reltroner/reltroner-hr-app) · [RevoU project](https://github.com/Reltroner/CodingCamp-23November26-ReiRaidan)

**CV version:** December 2026 one-page ATS CV, including the RevoU attendance certificate. Contact me for the current copy; the earlier Canva edit link is not presented as the updated CV.

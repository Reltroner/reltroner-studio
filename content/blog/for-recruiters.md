---
title: "For Recruiters & Collaborators"
description: "Raidan Sandra (Rei Reltroner): Full-Stack / Platform Engineer. Evidence-linked engineering case studies across data provenance, content discovery, LMS frontend, HR workflows, and a RevoU coding camp project, with visual project and learning evidence."
date: "2026-11-18"
lastUpdated: "2026-12-11"
published: true
image: "/images/for-recruiters-banner.webp"
---

# For Recruiters & Collaborators

I'm **Raidan Sandra (Rei Reltroner)**, a **Full-Stack / Platform Engineer** working across frontend experiences, content systems, data engineering, and production delivery.

I turn fragmented information, unclear ownership, and operational friction into **maintainable systems with verifiable results**. I'm open to remote engineering roles and project collaboration.

**My approach:** **Problem → Solution → Result.** Each project below addresses a different engineering problem rather than repeating a list of technologies.

## Experience

| Role | Organization / project | Period |
| --- | --- | --- |
| Independent Full-Stack / Platform Engineer | Reltroner Studio and independent projects | Mar 2025 – Present |
| Full-Cycle Solutions Associate (remote) | Skill-Wanderer | Mar – Sep 2026 |
| ERP Architecture & Affiliate Enablement | Tradixa Retail Management System | Jun – Sep 2026 |

At **Reltroner Studio**, I have worked on frontend products, data tools, course publishing, hosting migration, and newsletter runtime fixes. At **Skill-Wanderer**, I contributed UI/SSR fixes, integration debugging, and cross-layer identity/API work with deployment checks. For **Tradixa**, I translated inventory, WMS, purchasing, and finance workflows into client-discovery narratives.

## Selected Engineering Work

### 01 | Reltroner Statistics — Source Drift & Evidence

**Problem:** Production-source information and proposed revisions needed comparison without losing provenance or confusing drafts with published facts.

**Solution:** Built SHA-pinned Git comparisons, typed evidence graphs, Python analytics, eight-format reporting, and read-only REST/MCP interfaces.

**Result:** A reproducible pinned baseline compared **448 paths** and generated **422 JSON-field findings**. Documented *local* verification: **180 Node**, **24 Python**, and **441 browser tests passed** (one browser test skipped by configuration).

**Evidence:** [Source repository](https://github.com/Reltroner/reltroner-statistics) · [Architecture and documentation](https://github.com/Reltroner/progress-documentation/tree/main/reltroner-statistics) · **[Live deployment](https://statistics.reltroner.com/)**

The figures above are pinned-baseline and documented local-test results, **not** proof that the latest commit is deployed on the public website.

![Reltroner Statistics analysis interface showing a bubble chart of fictional Asthorteran national data, with configurable axes and population-based bubble sizes.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/statistic-screenshot.webp)

*Interface screenshot: the analysis workspace for modeled fictional national data. This illustrates the product interface, not verification of the pinned test baseline or current deployment SHA.*

### 02 | Reltroner Studio — Reader-First Content Discovery

**Problem:** A large, multi-topic creative archive gave first-time visitors no obvious entry point.

**Solution:** Developed separate reader and creator journeys, spoiler-light reading previews, ranked public-content search, and reusable collection navigation.

**Result:** The codebase implements distinct entry pages, searchable collections, and connected article-reading paths—without requiring new readers to navigate the entire archive first.

**Evidence:** [Source repository](https://github.com/Reltroner/reltroner-studio) · **[Live deployment](https://reltroner.com/)** · [Reader journey](https://www.reltroner.com/readers) · [Creator journey](https://www.reltroner.com/creators)

![Reltroner Studio archive interface showing country-profile cards, reading times and navigation.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/screenshot-studio.webp)

*Interface screenshot: the archive's country-profile cards and discovery navigation.*

### 03 | Reltroner LMS-FE — Course Content & UX

**Problem:** Duplicated lesson information and inconsistent publishing rules risked stale navigation and the exposure of unpublished drafts.

**Solution:** Organized courses around validated MDX, explicit publication allowlists, course-aware lesson routes, and accessible available/planned curriculum labels.

**Result:** The current catalog presents **Worldbuilding Operating System** with **one authored public lesson**. Its broader **89-lesson curriculum is a plan, not a claim of 89 completed lessons**; unpublished material is excluded from public static output through validated publishing rules.

**Evidence:** [LMS-FE source](https://github.com/Reltroner/LMS-FE) · **[Live deployment](https://lms.reltroner.com/)** · [Course architecture](https://github.com/Reltroner/LMS-FE/blob/main/COURSE_ARCHITECTURE.md) · [Course implementation](https://github.com/Reltroner/LMS-FE/blob/main/src/catalog/courses/worldbuilding-operating-system/course.ts)

![Reltroner Learning Academy lesson page showing What Is Worldbuilding, media tabs, and planned curriculum entries.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/lms-screenshot.webp)

*Interface screenshot: the authored Worldbuilding Operating System lesson, its media options, and planned curriculum entries.*

### 04 | Reltroner HRM — Operational Workflow Delivery

**Problem:** Employee records, attendance, leave, payroll, and task tracking needed a coherent operational workflow.

**Solution:** Implemented Laravel HRM modules for staff, departments, tasks, attendance, leave, and payroll, alongside deployment troubleshooting documentation.

**Result:** Delivered connected HRM workflows and a reproducible deployment guide covering database, DNS, and SSH release issues. No unverified business-impact percentage is claimed.

**Evidence:** [Source repository and deployment guide](https://github.com/Reltroner/reltroner-hr-app) · **[Live deployment](https://hrm.reltroner.com/)**

![Historical Reltroner HRM roles management interface showing the role list, search and view, edit and delete actions.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@12e59ad1686d98289eccccd932732f2d83c7b990/landing-page-resource/images/screenshot-project-hrm-dulu.jpg)

*Historical interface screenshot: the Roles module with role management controls and navigation to other HR workflows. This illustrates an earlier version, not the current deployment state.*

### 05 | Expense & Budget Visualizer — RevoU Coding Camp (Educational Project)

**Problem:** Individual expense records can make it difficult to understand spending patterns and monthly limits.

**Solution:** Implemented a responsive client-side web application using HTML, CSS, Vanilla JavaScript, Chart.js and browser Local Storage. Kiro specifications document requirements, design, tasks and verification planning. Input validation, storage error handling and a chart fallback address common failure conditions.

**Result:** The source implementation covers the four core MVP components (transaction entry, transaction list, total spending and category chart) and all five optional features (custom categories, monthly summaries, sorting, spending limits and light/dark mode). The brief required three of the five optional challenges. This is an educational project, not paid client work; implementation coverage and planned QA are not proof of independently passed runtime tests.

**Evidence:** [Source repository](https://github.com/Reltroner/CodingCamp-23November26-ReiRaidan) · [Kiro specifications](https://github.com/Reltroner/CodingCamp-23November26-ReiRaidan/tree/main/.kiro/specs/expense-budget-visualizer) · [Project demo](https://reltroner.github.io/CodingCamp-23November26-ReiRaidan/)

![Expense & Budget Visualizer in dark mode showing the monthly expense summary, transaction entry form and category distribution pie chart.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@12e59ad1686d98289eccccd932732f2d83c7b990/landing-page-resource/images/screenshot-project-minicourse-revou.webp)

*Interface screenshot: monthly spending summary, transaction input and category distribution in dark mode. The displayed amounts illustrate the interface, not a financial outcome or independently verified QA result.*

## Additional Project Perspective: ERP & B2B Communication

For **Tradixa Retail Management System** (Jun–Sep 2026), I mapped retail ERP concepts—inventory, warehousing, procurement, payments, and finance—into specific business problems for discovery and affiliate communication. This was a **business architecture and enablement engagement**, not a claim to have built the Tradixa product.

## Technical Toolkit

| Area | Technologies and practices |
| --- | --- |
| Frontend & content | Next.js, React, Astro, TypeScript, JavaScript, HTML, CSS, Tailwind CSS, MDX, Chart.js, browser Local Storage, accessible navigation |
| Data engineering | Python, SQL, deterministic source comparison, provenance, Zod / JSON Schema, ECharts |
| APIs & platform | REST, read-only MCP, Laravel, PHP, Cloudflare Pages/Workers, GitHub Actions, Docker |
| Quality & delivery | Node tests, Python tests, Playwright, source validation, reproducible builds, release verification, Kiro-assisted specification and QA planning |
| Additional professional exposure | Keycloak, OIDC/SSO, identity boundaries, Kubernetes/Rancher integration debugging |

These skills are supported by different projects and roles; the **LMS-FE case study above is intentionally limited to course content and frontend UX**.

## What I Bring to a Team

- **Problem framing:** identify a concrete failure mode before choosing a framework.
- **System ownership:** connect product experience, source-of-truth rules, and implementation boundaries.
- **Verification:** distinguish what source code implements, what tests demonstrate, and what has actually been confirmed in production.
- **Clear handoffs:** document the problem, solution, result, and supporting repository evidence.

## Education & Certification

**Universitas Andalas** — Information Systems coursework (no degree claim).

**Harisenin.com** — Full-Stack Developer Bootcamp, Batch 22 (in progress, as of December 2026).

**RevoU** — Intro to Software Engineering, one-week Coding Camp, Batch 23 November 2026. Certificate of Attendance issued November 27, 2026 (CCSE-231126-01-1-00043). [Educational project](https://github.com/Reltroner/CodingCamp-23November26-ReiRaidan).

![RevoU Intro to Software Engineering certificate of attendance awarded to Raidan Malik Sandra on November 27, 2026.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/screenshot-revou-minicourse.webp)

**Codepolitan** — Developing an HRIS System with Laravel 12, May 2025. [Certificate](https://www.codepolitan.com/c/T250HUZ/).

**Codepolitan** — Directory Listing App Development, course completion on March 10, 2025. [Certificate](https://www.codepolitan.com/c/YUJTFWX/).

![CODEPOLITAN Directory Listing App course completion certificate awarded to Rei Reltroner on March 10, 2025.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/direktori-listing.webp)

**Kelas DiGi** — YouTube Career Blueprint, national workshop participation.

![Kelas DiGi national workshop participation certificate for YouTube Career Blueprint awarded to Rei Reltroner.](https://cdn.jsdelivr.net/gh/Reltroner/reltroner-studio-resource@c07faa4e575eae14722eeea215c67f482b76a123/landing-page-resource/images/rei-kelas-digi.webp)

These certificates document learning milestones and participation; they are not evidence of paid client engagements or professional licensure.

## Roles & Collaboration

Open to **Full-Stack Engineer**, **Frontend / Platform Engineer**, **Data / Observability Engineer**, and related SaaS or product-engineering opportunities, with a preference for remote collaboration.

## Contact & Portfolio

- **Email:** [studio@reltroner.com](mailto:studio@reltroner.com)
- **Website:** [reltroner.com](https://www.reltroner.com)
- **GitHub:** [Reltroner](https://github.com/Reltroner) · [reltronersk](https://github.com/reltronersk)
- **LinkedIn:** [Rei Reltroner](https://www.linkedin.com/in/rei-reltroner-a3a7b8173/)
- **Project evidence:** [Statistics](https://github.com/Reltroner/reltroner-statistics) · [Studio](https://github.com/Reltroner/reltroner-studio) · [LMS-FE](https://github.com/Reltroner/LMS-FE) · [HRM](https://github.com/Reltroner/reltroner-hr-app) · [RevoU project](https://github.com/Reltroner/CodingCamp-23November26-ReiRaidan)

**CV version:** December 2026 one-page ATS CV, including the RevoU attendance certificate. Contact me for the current copy; the earlier Canva edit link is not presented as the updated CV.
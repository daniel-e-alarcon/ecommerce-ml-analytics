# Olist E-Commerce Data Science Project — Project Charter

> **Final scope update — 1 December 2026:** The retrospective analytical study, reproducible model pipeline and automated tests constitute the final project scope. Following held-out evaluation, operational deployment of the selected model is not recommended. Deployment, hosting, monitoring and Version 2 are no longer planned deliverables. The original charter below is preserved as a historical record; its deployment objectives and success criteria are superseded by this scope decision. See the [README](../README.md) for final results.

**Original charter:** 2026-10-29  
**Updated:** 2026-11-25  
**Status:** Original scope reaffirmed; analytical problem updated to reflect the approved modeling specification.

## 1. Primary goal

Improve the chances of securing salaried employment in a data-related technical role accessible from Sofia, Bulgaria.

The project must provide credible, demonstrable evidence of the ability to apply existing research, statistical and analytical skills to realistic commercial data problems using modern technical tools and professional workflows.

Success is measured primarily by usefulness for job applications and technical interviews, not by model complexity.

## 2. Project approach and execution budget

Develop an end-to-end applied data science and machine-learning project using real e-commerce data. Data science is the chosen project format, not a restriction on the types of employment pursued.

The project should demonstrate competencies relevant to data science, model evaluation and technically substantive analytical positions.

The original execution budget is approximately 60–90 focused hours. This is a planning estimate, not a verified estimate of remaining work. Review progress regularly to prevent unnecessary complexity. Prioritize a GitHub-ready project over optional enhancements, continue job applications during development, and avoid indefinitely delaying the subsequent AI/LLM evaluation project.

## 3. Dataset and business problem

**Dataset:** Olist Brazilian E-Commerce public dataset, containing approximately 100,000 marketplace orders across nine related CSV files covering 2016–2018. The data include orders, customers, sellers, products, order items, payments, reviews and geographic information.

**Business question:** Can orders at high risk of arriving after their estimated delivery date be identified at order placement?

Develop and rigorously evaluate a predictive model to support risk-based operational prioritization. The project evaluates predictive usefulness, not whether interventions causally prevent late deliveries.

## 4. Technical and learning objectives

| Area | Objectives |
|---|---|
| SQL and data engineering | Relational joins, CTEs, window functions, aggregations, data validation and reproducible feature construction. |
| Python and statistical analysis | Data exploration, cleaning, descriptive and inferential statistics, and clear analytical interpretation. |
| Machine learning | Baselines, feature engineering, model training, comparison, tuning, evaluation and interpretation. |
| Methodological rigor | Appropriate observation units, temporal validation, leakage prevention, uncertainty and honest treatment of dataset limitations. |
| Model evaluation | Predictive discrimination, probability reliability, calibration and operational usefulness at fixed review capacities. Metrics are justified by the selected problem and target distribution. |
| Software engineering | Git, modular Python scripts, dependency management, automated testing and reproducibility. |
| Deployment | FastAPI, Docker, a functioning hosted prediction service and basic monitoring. |
| Communication | Clear explanation of technical decisions, analytical findings, model limitations and practical business implications. |

## 5. Final deliverables

### A. Public GitHub repository

A clean, documented, reproducible project containing SQL queries, Python code, data-processing pipelines, statistical analysis, machine-learning models, evaluation and automated tests.

### B. Working deployed demonstration

A functioning API or small application that demonstrates the trained model's predictions, accompanied by appropriate documentation and basic operational monitoring.

### C. Professional project case study

A concise account of the business problem, data, methodology, findings, model performance, limitations and potential business applications, suitable for employers and technical interviews.

## 6. Analytical scope and boundaries

The analytical problem has been established following data feasibility assessment. Detailed methodological decisions are maintained in `modeling_specification.md`.

The observation unit is one order. The prediction time is order placement (completed checkout). The binary outcome is whether the actual delivery calendar date exceeds the estimated delivery calendar date. The retrospective labeled population is restricted to eventually delivered orders with the necessary delivery dates. Predictions therefore concern late-delivery risk conditional on eventual delivery, not all incoming orders.

Predictors must be eligible at prediction time. Historical availability of some checkout attributes cannot be independently verified and must be qualified. Orders containing multiple items or sellers are aggregated consistently at order level. Class imbalance, missing outcomes, selection effects and temporal limitations must be assessed empirically.

The project does not attempt to demonstrate enterprise-scale ML engineering, complex cloud infrastructure or advanced MLOps. Additional tools and techniques are included only when they serve the analytical problem or demonstrate a relevant professional skill.

## 7. Success criteria

The project is successful when it demonstrates technical competencies relevant to realistic salaried data-related positions; contains substantial, reproducible SQL and Python work; provides a defensible end-to-end machine-learning workflow; applies rigorous statistical and predictive evaluation; connects analytical results to a meaningful business decision; includes a functioning deployed demonstration and professionally documented GitHub repository; and can be independently explained and defended during technical interviews.

## 8. Related project documentation

`modeling_specification.md` defines the analytical and modeling methodology. `feature_selection.md` records feature definitions, provenance and selection rationale. `project_progress.md` records actual implementation progress, results and consequential decisions. `methodological_audit.md` records the retrospective audit findings and limitations.

The charter defines the project scope rather than an execution log. Detailed implementation choices are developed as needed within this scope.

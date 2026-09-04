# Data Model Skeleton

## Company capability records
- capability_id
- capability_name
- markets
- geographies
- delivery_methods
- evidence_documents
- project_examples
- people / resumes
- licenses / certifications
- strength / recency
- restrictions

## Opportunity records
- source_id / source_url
- buyer
- jurisdiction
- market
- procurement_type
- scope
- requirements
- mandatory qualifications
- deadlines
- estimated value / band
- delivery method
- location
- source text excerpts
- amendments

## Decision records
- model score and factor breakdown
- matched evidence
- missing evidence
- risk flags
- human decision
- human rationale
- pursuit owner
- outcome: win / loss / no-bid / cancelled
- realized value where approved

## Learning loop
Historical decision records recalibrate weights and ranking rules. No autonomous self-training should alter production behavior without review and validation.

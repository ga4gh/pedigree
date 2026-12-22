# GA4GH Pedigree Standard

The GA4GH Pedigree Standard allows for the computable exchange of family health history as well as representation of larger, more complex families. The collection of specific clinical or genetic data is outside the scope of this deliverable, and would instead be handled by other formats and references to individuals within the pedigree representation. Standardizing the way systems represent family structure will allow patients to share this information more easily between healthcare systems and help software tools use this information to improve genome analysis and diagnosis.

This has been developed as part of the [GA4GH Clinical Phenotype Data Capture Workstream](https://ga4gh-cp.github.io/).

## Documentation
The core documentation can be found at https://pedigree.readthedocs.io/.
Links of Interest:
- [Use case collection](https://docs.google.com/document/d/1i__95wmm3EpVytRD2gngFAXPhUajK2knWOtuHT9r8W8/edit#)
- [Conceptual model](https://pedigree.readthedocs.io/en/latest/pedigree-model.html)
- [Protobuf schema (v1)](src/main/proto/ga4gh/pedigree/v1/)
- [Common dataset](https://docs.google.com/document/d/1GQRd5jeZeB5qhHclLZxDe6kPD173bXWGYlTsmCbTeuI/edit?usp=sharing)
- [Draft FHIR IG](https://github.com/ga4gh/pedigree-fhir-ig)
- [KIN Ontology](https://github.com/ga4gh/pedigree_family_history_terminology)
- [Pedigree Tools](https://github.com/ga4gh/pedigree-tools)
- [Pedigree Validator](https://github.com/ga4gh/pedigree-validator)
- [Meeting Minutes](https://docs.google.com/document/d/12gw2BBIPVaWxUNQx2qiVVIt7W0zVOHON_2Ts9yc9fWY/edit?usp=sharing)

## Versioning
The model uses semantic versioning. See https://semver.org for details.

Current version: **v1 (draft)**

### Summary of changes from v0.1 → v1

**One fact, one representation.** Egg and sperm parentage are stated only with the two parent fields on `Individual`. Siblings, grandparents, cousins and other relatives by descent are derived from them and never stated on a `Relationship`. Each relationship field accepts only a declared subset of the KIN ontology. See the [validation rules](docs/source/validation.rst) and the [design decisions](docs/source/decisions.rst).

**Individual**
- `sex` → `sex_assigned_at_birth` (now optional; enum `SexAssignedAtBirth`)
- `gender` → `gender_identity` (enum `GenderIdentity`)
- `dateOfBirth` → `date_of_birth`: an ISO 8601 date string that can be partial (`YYYY`, `YYYY-MM`, `YYYY-MM-DD`)
- `populationDescriptors` → `population_descriptors`; each entry needs an `id` and a `label`
- `deceased` → `life_status` (enum `LifeStatus`: `ALIVE`, `DECEASED`)
- `LifeStatus` also has `IN_UTERO`, for a pregnancy in progress (proposed, under review)
- `karyotypicSex` removed (represented in linked genotypic data)
- `affected` removed (represented in linked phenotypic data)
- `egg_parent_individual_id` and `sperm_parent_individual_id` added: the only way to state egg and sperm parentage
- `external_identifiers` added
- `Individual.id` is defined as local to one pedigree
- Placeholder individuals: a relative who is known to exist, and about whom nothing else is known, is an `Individual` with only an `id` (proposed, under review)

**ExternalIdentifier** (new)
- Links an Individual to identifiers in external systems (EHR, Phenopackets, etc.)
- `external_system_endpoint` is optional: some systems, such as a controlled-access biobank, have no address to give

**Relationship**
- `relation` (single KIN term) replaced by:
  - `biological_relationship` (0..*) — KIN subset `pedigree_biological_relationship`: `isGestationalCarrierOf`, `isMitochondrialDonorOf`
  - `social_legal_relationship` (0..*) — KIN subset `pedigree_social_legal_relationship`: `isSocialLegalRelativeOf` and the terms under it
- Relationship terms are a `Coding` (`code`, `label`, `system`, `version`), so each term names the KIN version it came from
- Two individuals have at most one `Relationship` between them; every term reads from `individual` to `relative`
- `twin_group` added (one of `MONOZYGOTIC`, `DIZYGOTIC` per pair)
- `consanguinity` and `consanguinity_note` added
- Donor conception: the donor is the child's egg or sperm parent, and `isGameteDonorOf` in `social_legal_relationship` states the donor role (proposed, under review)

**Pedigree**
- `indexPatients` → `index_patients` (snake_case rename)
- `date` is an ISO 8601 date or date-time string that can be partial

**Shared types**
- `Coding` added
- `OntologyClass`, `TimeElement`, `Age`, `AgeRange`, `GestationalAge` and `TimeInterval` are identical to the Phenopackets v2 messages of the same name
- `RelationshipEvidence` added (`REPORTED`, `DOCUMENTED`, `GENETICALLY_CONFIRMED`, `INFERRED`), with `egg_parent_evidence` and `sperm_parent_evidence` on `Individual` and `biological_relationship_evidence` and `social_legal_relationship_evidence` on `Relationship`, to say how a parent link or a relationship is known (proposed, under review)
- `DataAbsentReason` added, with a companion `<field>_absent_reason` beside ten fields of `Individual` and `Relationship`, to say why a value is missing using HL7 data-absent-reason codes (proposed, under review)

**Documentation and tooling**
- New pages: validation rules, design decisions
- Examples are YAML files that a script (`scripts/check_examples.py`) parses against the compiled schema
- The class diagram is generated by `scripts/make_class_diagram.py`

### Breaking changes within the v1 draft

v1 has not been released. These changes break compatibility with the first v1 draft (the schema as first proposed in pull request #50). JSON names are the lowerCamelCase form of the field names below.

| # | Change | Before | After |
| --- | --- | --- | --- |
| 1 | Field renamed | `Relationship.social_relationship` | `Relationship.social_legal_relationship` (same field number) |
| 2 | Fields renamed | `Individual.egg_parent_id`, `Individual.sperm_parent_id` | `Individual.egg_parent_individual_id`, `Individual.sperm_parent_individual_id` (same field numbers) |
| 3 | Type of relationship terms | `OntologyClass {id, label}` | `Coding {code, label, system, version}`. `code` and `label` keep field numbers 1 and 2; in JSON the key `id` becomes `code`; `system` and `version` are required |
| 4 | Valid relationship terms | Any term of the KIN biological or social branch | Only the terms in the KIN subset declared for the field. Parent, sibling, grandparent, cousin and donor terms are no longer valid |
| 5 | Parentage on a `Relationship` | Allowed, and had to agree with the parent fields | Not allowed. The parent fields are the only representation |
| 6 | Life status | `optional bool deceased = 8` | `LifeStatus life_status = 12`; field 8 and the name `deceased` are reserved |
| 7 | Birth date | `TimeElement date_of_birth = 5` | `string date_of_birth = 13` (ISO 8601 date, may be partial); field 5 is reserved |
| 8 | Pedigree date | `google.protobuf.Timestamp date = 7` | `string date = 8` (ISO 8601 date or date-time, may be partial); field 7 is reserved |
| 9 | `TimeElement` | `timestamp` (string) 1, `age` 2, `age_range` 3, `gestational_age` 4, `ontology_class` 5 | Identical to Phenopackets v2: `age` 1, `age_range` 2, `ontology_class` 3, `timestamp` (`google.protobuf.Timestamp`) 4, `interval` 5, `gestational_age` 6 |
| 10 | Twin type | `repeated TwinType twin_group = 5` | `TwinType twin_group = 8` (one value per pair); field 5 is reserved |
| 11 | One record per pair | Not stated | At most one `Relationship` for an unordered pair of individuals |
| 12 | Population descriptors | Free text allowed through `label` alone | `id` and `label` both required |

v1 is also not compatible on the wire with the pre-release schema in `pedigree-tools`, which uses the same message name with different field numbers.

## Mailing List / Google Group
The GA4GH Pedigree Subgroup has a Google Group/mailing list for those interested in contributing to development of the standard or following along with progress. Please reach out to lindsay.smith@ga4gh.org for more information.

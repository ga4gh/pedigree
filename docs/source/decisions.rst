################
Design Decisions
################

.. toctree::
   :maxdepth: 1


This page records the positions the v1 draft takes on questions raised while it was written and reviewed, with the reason for each. They are the editors' decisions for the draft and are open to comment during review.


The principle
=============

**One fact, one representation.** If a fact can be written two ways, two systems will write it differently and a third will have to reconcile them. Every decision below follows from that, and from the round-trip test in :doc:`validation`.


Pedigree model
==============

Evidence for a relationship
---------------------------

.. note:: Proposed, under review

*Question:* should parentage and relationships say how they are known (reported, documented, confirmed by a test, worked out), and what happens when an asserted and a computed value disagree?

*Decision:* an optional evidence value on each parent link and on each of the two relationship fields: ``REPORTED``, ``DOCUMENTED``, ``GENETICALLY_CONFIRMED`` or ``INFERRED`` (see :ref:`relationship-evidence`). No value means "not stated", never "reported". A Pedigree still records relationships as the source asserts them, and "biological" still means what the source reports as biological. There is no rule for choosing between conflicting claims: when a computed relationship (for example, from genotypes) disagrees with the asserted one, the sender decides what it asserts, and the discrepancy is handled outside the Pedigree. ``consanguinity`` and ``twin_group`` have no evidence value.

*Why:* cohorts record relationships as declared at enrolment and confirm some of them later by genotyping, and need to say which is which. The question was raised at the December 2026 Connectathon and twice in review. An earlier draft left evidence out of v1 because a full treatment needs a shared vocabulary and conflict rules. Four values on the links themselves cover the cases reviewers described without either.

Pregnancies that did not end in a live birth
--------------------------------------------

*Question:* do miscarriage, stillbirth and termination belong in a Pedigree, and who is responsible for redacting them where the law requires it?

*Decision:* the Pedigree has no pregnancy-outcome values. A pregnancy that did not end in a live birth can be included as an ``Individual`` when it matters to the family structure, with ``life_status`` ``DECEASED``. Whether it was a miscarriage, a stillbirth or a termination is clinical data and is carried in a linked record. The sender is responsible for leaving out or redacting anything it may not disclose; a receiver is never expected to redact what it was sent.

*Why:* the Pedigree records status and never cause or mechanism. Keeping the outcome in the linked record also means a sender can withhold it without changing the family structure.

Age at death
------------

*Question:* is age at death recorded in the Pedigree or in a linked record?

*Decision:* in the Pedigree, with the existing ``age`` field. For an individual whose ``life_status`` is ``DECEASED``, ``age`` is the age at death; for anyone else it is the age at the pedigree ``date``. There is no separate field, and no cause of death.

*Why:* age at death is part of how a pedigree is drawn and read, and the field already exists.

Who carried the pregnancy
-------------------------

*Question:* with mother and father terms no longer valid in a Pedigree, how is gestation known when no carrier is recorded?

*Decision:* the egg parent is assumed to have carried the pregnancy. When someone else did, that person is linked to the child with ``isGestationalCarrierOf`` [KIN:005]. This holds whether the pregnancy was carried for another person or for the carrier themselves (for example, a birth parent who carried a donated egg); the KIN definition of the term was broadened to say so.

*Why:* it gives gestation one representation, and the common case needs no record at all.

Intended and legal parents
--------------------------

*Question:* does KIN need terms for intended parent and legal parent, or a relation between a donor and the recipient parent? Does the method of conception need recording?

*Decision:* no new terms in v1. An intended or legal parent who is also the egg or sperm parent needs nothing beyond the parent field. One who is not a genetic parent is linked to the child with an existing social/legal term: ``isAdoptiveParentOf`` [KIN:022] where adoption established the parentage, otherwise ``isParentFigureOf`` [KIN:020]. There is no relation between a donor and a recipient parent, and the method of conception is not recorded; it is clinical data.

*Why:* legal parentage differs by jurisdiction, and the existing terms cover the family structure a pedigree needs.

Twins and higher multiples
--------------------------

*Decision:* ``twin_group`` holds one zygosity for a pair of individuals. Triplets and higher multiples are recorded pair by pair, so a set can mix zygosities. The KIN multiple-birth terms are not valid in a Pedigree; :ref:`enum-mappings` shows how ``twin_group`` values correspond to them.

*Why:* a list let one pair be both monozygotic and dizygotic.

Pregnancy grouping and birth order
----------------------------------

*Question:* should a Pedigree group the children of one pregnancy, and record birth order?

*Decision:* not in v1. Neither has a field. The members of one multiple birth are found through their pairwise ``twin_group`` values: two individuals born at the same birth have a ``Relationship`` with a ``twin_group`` value, or with an absent reason when the zygosity is not known. Birth order can be read from ``date_of_birth`` where full dates are given; it is not recorded for siblings born on the same day.

*Why:* the pairwise values already identify the set, and a second representation of the same fact would have to be kept consistent with them.

Families over time
------------------

*Question:* should a ``Relationship`` say when it started and ended, for example for a partnership or a foster placement?

*Decision:* not in v1. A ``Relationship`` has no start or end date. A Pedigree describes the family as of its ``date``; a past partnership is stated with ``isSeparatedPartnerOf`` [KIN:050]. Dates on relationships are a candidate for a later version.

*Why:* dated relationships turn one family structure into a history of structures, which affects every rule about pairs and direction. It was asked for in review and needs a design of its own.

Several index patients
----------------------

*Decision:* ``index_patients`` may hold more than one individual, for example a proband and a consultand.

Naming of reference fields
--------------------------

*Decision:* the two parent fields are named ``egg_parent_individual_id`` and ``sperm_parent_individual_id``, which says what they hold. ``Relationship.individual``, ``Relationship.relative`` and ``Pedigree.index_patients`` keep their names.

Code system and version on each term
------------------------------------

*Question:* should the code system and its version be carried on each relationship term, or once per Pedigree in a Phenopackets-style metadata block of resources?

*Decision:* on each term, as a ``Coding``. v1 has no metadata block.

*Why:* a term then stays self-describing when a ``Relationship`` is copied or merged into another Pedigree, and it maps directly to a FHIR ``Coding``. A metadata block can be added later for the ``OntologyClass`` fields without changing ``Coding``; if both are ever present they must agree.

Dates and Phenopackets compatibility
------------------------------------

*Decision:* dates in a Pedigree (``Pedigree.date``, ``Individual.date_of_birth``) are ISO 8601 strings that can be partial. ``TimeElement`` and the other base types are identical to their Phenopackets v2 counterparts and are used for ``Individual.age``.

*Why:* year-only and year-month dates are common in family history, and the Phenopackets timestamp cannot hold them. Earlier drafts claimed compatibility with the Phenopackets ``TimeElement`` while using different field numbers and types; the claim is now true.

Compatibility with earlier schemas
----------------------------------

*Decision:* v1 is not compatible on the wire with the pre-release schema in ``pedigree-tools``, which uses the same message name with different field numbers, or with earlier v1 drafts. The package name stays ``org.ga4gh.pedigree.v1``.

*Why:* a protobuf payload does not say which schema wrote it, so renaming the package would not stop an old payload from being parsed with the new schema. Systems that exchange Pedigrees must agree on the schema version out of band. The breaking changes are listed in the README.

Protobuf and LinkML
-------------------

*Decision:* v1 is defined in Protobuf, alongside Phenopackets.

Genogram relationships
----------------------

*Decision:* out of scope for v1. A Pedigree records family structure, not the quality of relationships.

Mapping relationship direction to FHIR
--------------------------------------

*Decision:* this standard defines direction in its own terms: every term reads from ``individual`` to ``relative``. How that maps to and from FHIR ``FamilyMemberHistory`` is defined in the FHIR Implementation Guide.


KIN ontology
============

Identifiers
-----------

*Question:* drafts of v1 kept eight KIN identifiers and moved them from the biological to the social/legal branch (for example, ``KIN:017`` was a biological grandparent term and became a social/legal one). Reviewers pointed out that existing data would change meaning with no visible change. Should the old meanings be restored?

*Decision:* yes. No released identifier changes meaning in v1. ``KIN:013`` to ``KIN:018``, ``KIN:052`` and ``KIN:053`` are biological terms, as they were before v1, and the social/legal terms have new identifiers (``KIN:226`` to ``KIN:233``). ``KIN:003`` was restored the same way. The identifiers that drafts introduced for the biological meaning are withdrawn and will not be used again. An identifier is never reused, renumbered or moved.

*Why:* restoring the identifiers keeps existing data valid with no conversion. Deprecating them and minting new ones for both meanings would have been as safe, but would have forced every existing record to be converted. The KIN migration table lists the withdrawn draft identifiers for anyone who wrote data against a draft, and each term in a Pedigree carries the KIN version it was taken from.

Direction and symmetry
----------------------

*Decision:* every active KIN term is exactly one of: symmetric, one of a declared inverse pair, or directional with a stated reason for having no inverse. No inverse terms were added for the terms that lacked one. :doc:`kin` lists the kind of each term that is valid in a Pedigree.

Multiple-birth terms
--------------------

*Decision:* none of the sibling terms is transitive. ``isMultipleBirthSiblingOf`` says only that two people were born at the same birth: it sits under ``isBiologicalRelativeOf``, not under full or biological sibling, because two embryos from different genetic parents can be carried in one pregnancy.

Egg parent and sperm parent terms
---------------------------------

*Decision:* KIN has ``isEggParentOf`` and ``isSpermParentOf``, which state gamete parentage with no gestational or social meaning and mirror the two parent fields. They are not valid in a ``Relationship``, because the parent fields state the same fact.

Moving KIN to the OBO Foundry
-----------------------------

*Not decided.* A proposal to bring KIN to the OBO Foundry would change the identifier format and the ontology IRI, and so the ``code`` and ``system`` values in a Pedigree. It needs a decision of the group and is not acted on in this draft.

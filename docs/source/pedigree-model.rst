########################
Conceptual Model
########################

.. toctree::
   :maxdepth: 1

Overview
========

To support the interoperability of family health history data within and between existing standards (such as HL7 FHIR and Phenopackets), the GA4GH Clinical and Phenotypic Data Capture Workstream developed the Pedigree Conceptual Model.

The Pedigree Conceptual Model defines core concepts and their properties, and is based on `A Recommendation for The Common Data Set for Family Health History <https://docs.google.com/document/d/1GQRd5jeZeB5qhHclLZxDe6kPD173bXWGYlTsmCbTeuI/edit>`_.



Concepts
========

The diagram below shows an overview of the pedigree concepts. Lines between concepts indicate composition.

.. figure:: images/classes.png
   :alt: Overview of concepts


Individual
----------

The **Individual** concept represents an individual person or patient who is a member of the pedigree being investigated.

.. list-table::
   :header-rows: 1
   :widths: 24 18 10 48

   * - Field
     - Type
     - Multiplicity
     - Description
   * - id
     - string
     - 1..1
     - Identifier for the individual. It is unique within the pedigree and has no meaning outside it (see :ref:`identifier-scope`).
   * - sex_assigned_at_birth
     - ``SexAssignedAtBirth``
     - 0..1
     - Sex assigned at birth. Values: ``ASSIGNED_MALE``, ``ASSIGNED_FEMALE``, ``NOT_ASSIGNED_AT_BIRTH``.
   * - gender_identity
     - ``GenderIdentity``
     - 0..1
     - Presumed or reported gender identity, if known. Values: ``MAN``, ``WOMAN``, ``NONBINARY_GENDER_DIVERSE`` (includes gender diverse and gender expansive), ``OTHER_GENDER``.
   * - name
     - string
     - 0..1
     - Name of the individual
   * - date_of_birth
     - string
     - 0..1
     - Birth date of the individual, as an ISO 8601 date of whatever precision is known: ``YYYY``, ``YYYY-MM`` or ``YYYY-MM-DD``. The year alone is enough in most cases.
   * - age
     - ``TimeElement``
     - 0..1
     - Age of the individual as of the pedigree ``date`` or, for an individual whose ``life_status`` is ``DECEASED``, age at death: an age, an age range, a gestational age, or an ontology class for an estimated age. ``TimeElement`` is the same message as `Phenopackets' TimeElement <https://phenopacket-schema.readthedocs.io/en/latest/time-element.html#rsttimeelement>`_.
   * - population_descriptors
     - ``OntologyClass``
     - 0..*
     - Information about the individual's ancestry, ethnicity, race, tribe, etc. Terms from the `Human Ancestry Ontology (HANCESTRO) <https://www.ebi.ac.uk/ols/ontologies/hancestro>`_ are recommended. Each entry needs both an ``id`` and a ``label``, as in Phenopackets; free text without an identifier is not valid.
   * - life_status
     - ``LifeStatus``
     - 0..1
     - The presumed or accepted life status of the individual as of the pedigree collection date. Values: ``ALIVE``, ``DECEASED``. Records status only; cause, manner and mechanism of death belong in linked records.
   * - egg_parent_individual_id
     - string
     - 0..1
     - ``id`` of the individual who provided the egg from which this individual was conceived. **The only way to state egg parentage in a Pedigree.**
   * - sperm_parent_individual_id
     - string
     - 0..1
     - ``id`` of the individual who provided the sperm from which this individual was conceived. **The only way to state sperm parentage in a Pedigree.**
   * - external_identifiers
     - ``ExternalIdentifier``
     - 0..*
     - Identifiers of this individual in external systems (e.g., an EHR or a Phenopacket store)

Siblings, grandparents, cousins and every other biological relative by descent are derived from ``egg_parent_individual_id`` and ``sperm_parent_individual_id``. They are never stated a second time on a ``Relationship``. See :doc:`using-the-pedigree-model`.

.. note::

   **Changed from v0.1:**

   - ``karyotypicSex`` removed — chromosomal sex is expected to be represented in linked genotypic data.
   - ``affected`` removed — affected status is expected to be represented in linked phenotypic data (e.g., a Phenopacket). See :ref:`migrating-affected`.
   - ``deceased`` replaced by ``life_status``.


.. _identifier-scope:

Scope of identifiers
~~~~~~~~~~~~~~~~~~~~

``Individual.id`` is local to one pedigree. It is unique among the individuals of that pedigree, and every reference to an individual (``egg_parent_individual_id``, ``sperm_parent_individual_id``, ``Relationship.individual``, ``Relationship.relative``, ``Pedigree.index_patients``) points to an ``id`` in the same pedigree. Two pedigrees can use the same ``id`` for different people, and different ``id`` values for the same person.

To say that an individual is the same person as a record elsewhere, use ``external_identifiers``. A system that merges two pedigrees matches individuals on their external identifiers (or by its own record-linkage process), and then assigns identifiers that are unique in the merged pedigree and rewrites every reference to them.


ExternalIdentifier
------------------

The **ExternalIdentifier** concept links an ``Individual`` to their identifier in an external system (e.g., an EHR or a Phenopacket store). It is embedded in the individual it belongs to (``Individual.external_identifiers``); an individual may have zero or more.

.. list-table::
   :header-rows: 1
   :widths: 24 18 10 48

   * - Field
     - Type
     - Multiplicity
     - Description
   * - external_id
     - string
     - 1..1
     - The identifier for the individual within the external system (e.g., a patient MRN or Phenopacket ID)
   * - external_id_system
     - string (URI)
     - 1..1
     - The system or namespace that assigns the external identifier (e.g., ``https://hl7.org/fhir/R4/``, ``https://github.com/ga4gh/phenopacket-schema``)
   * - external_system_endpoint
     - string (URL)
     - 1..1
     - The base endpoint URL of the external system where the record can be retrieved (e.g., ``https://fhir.epic.com/interconnect-fhir-oauth/api/FHIR/R4/``)


Relationship
------------

The **Relationship** concept represents what the parent fields on ``Individual`` cannot: biological facts other than egg and sperm parentage, social and legal relationships, twin type and consanguinity.

**Two individuals have at most one Relationship between them.** The pair is unordered: a record with ``individual: A, relative: B`` and a record with ``individual: B, relative: A`` are the same pair, and a pedigree holds only one of them. That one record carries zero or more biological terms and zero or more social/legal terms, and every term on it reads from ``individual`` to ``relative``.

.. list-table::
   :header-rows: 1
   :widths: 24 18 10 48

   * - Field
     - Type
     - Multiplicity
     - Description
   * - individual
     - string
     - 1..1
     - ``id`` of the subject ``Individual``; equivalent to the Biolink "subject"
   * - relative
     - string
     - 1..1
     - ``id`` of the relative ``Individual``; equivalent to the Biolink "object"
   * - biological_relationship
     - ``Coding``
     - 0..*
     - Biological relationships other than egg and sperm parentage. Only the terms in the KIN subset ``pedigree_biological_relationship`` are valid: ``isGestationalCarrierOf`` [KIN:005] and ``isMitochondrialDonorOf`` [KIN:029]. See :doc:`kin`.
   * - social_legal_relationship
     - ``Coding``
     - 0..*
     - Social and legal relationships. Only the terms in the KIN subset ``pedigree_social_legal_relationship`` are valid: ``isSocialLegalRelativeOf`` [KIN:019] and the terms under it (e.g., ``isAdoptiveParentOf``, ``isFosterParentOf``, ``isStepParentOf``, ``isPartnerOf``). See :doc:`kin`.
   * - twin_group
     - ``TwinType``
     - 0..1
     - Zygosity of the two individuals, when they are from the same multiple birth. Values: ``MONOZYGOTIC``, ``DIZYGOTIC``. One value per pair; triplets and higher multiples are recorded pair by pair.
   * - consanguinity
     - boolean
     - 0..1
     - Whether a consanguineous relationship exists between the two individuals
   * - consanguinity_note
     - string
     - 0..1
     - Free-text note providing additional detail about the consanguineous relationship

.. note::

   **Changed from v0.1:**

   - ``relation`` — replaced by the combination of ``biological_relationship`` and ``social_legal_relationship`` to allow separate, multi-valued representation of biological and social/legal relationship types.


Coding
~~~~~~

A relationship term is a **Coding**: a code together with the code system and the version of the code system it came from.

.. list-table::
   :header-rows: 1
   :widths: 24 18 10 48

   * - Field
     - Type
     - Multiplicity
     - Description
   * - code
     - string (CURIE)
     - 1..1
     - The term, e.g. ``KIN:022``
   * - label
     - string
     - 0..1
     - Human-readable label of the term, e.g. ``isAdoptiveParentOf``
   * - system
     - string (URI)
     - 1..1
     - The code system. For KIN: ``http://purl.org/ga4gh/kin.owl``
   * - version
     - string
     - 1..1
     - The version of the code system the term was taken from. For KIN this is the ``owl:versionInfo`` of the ontology, a release date such as ``2026-12-14``.


Pedigree
--------

A **Pedigree** is a set of individuals and the relationships between them.

.. list-table::
   :header-rows: 1
   :widths: 24 18 10 48

   * - Field
     - Type
     - Multiplicity
     - Description
   * - id
     - string
     - 1..1
     - External identifier for the family being investigated
   * - index_patients
     - string
     - 0..*
     - ``id`` of each ``Individual`` who is the focus of the investigation: proband, consultand, or first person tested positive
   * - individuals
     - ``Individual``
     - 0..*
     - The individuals who are the members of this pedigree
   * - relationships
     - ``Relationship``
     - 0..*
     - The relationships between the individuals of this pedigree
   * - status
     - ``PedigreeStatus``
     - 0..1
     - Status of the pedigree resource collection. Values: ``ACTIVE``, ``COMPLETED``, ``RETIRED``.
   * - narrative
     - string
     - 0..1
     - Summary of the pedigree resource for human interpretation
   * - date
     - string
     - 0..1
     - The date the pedigree was collected or last updated, as an ISO 8601 date or date-time of whatever precision is known: ``YYYY``, ``YYYY-MM``, ``YYYY-MM-DD``, or a full date-time with a time zone offset


Shared types
------------

``OntologyClass``
    A term from an ontology: ``id`` (a CURIE, e.g. ``HANCESTRO:0005``) and ``label`` (e.g. ``European ancestry``). Both are required. Same as the Phenopackets ``OntologyClass``.

``TimeElement``
    Exactly one of ``age`` (an ISO 8601 duration, e.g. ``P30Y2M``), ``age_range``, ``gestational_age`` (weeks, and days from 0 to 6), ``ontology_class``, ``timestamp`` or ``interval``. Same as the Phenopackets ``TimeElement``. For ``Individual.age``, ``timestamp`` and ``interval`` are not used.


.. _enum-mappings:

Mapping of enumerated values to code systems
============================================

The enumerated values of the model are defined by this standard. So that implementers map them the same way, the table gives the corresponding code in commonly used code systems. "No equivalent" means the code system has no code with the same meaning; do not substitute the nearest one silently.

.. list-table::
   :header-rows: 1
   :widths: 22 26 26 26

   * - Enum value
     - HL7
     - Phenopackets v2
     - KIN
   * - ``ASSIGNED_MALE``
     - ``M`` (``http://terminology.hl7.org/CodeSystem/v3-AdministrativeGender``)
     - ``Sex.MALE``
     -
   * - ``ASSIGNED_FEMALE``
     - ``F`` (same system)
     - ``Sex.FEMALE``
     -
   * - ``NOT_ASSIGNED_AT_BIRTH``
     - No equivalent
     - No equivalent
     -
   * - ``MAN``
     - ``male`` (``http://hl7.org/fhir/gender-identity``)
     - ``Individual.gender`` is an ``OntologyClass``; no fixed value
     -
   * - ``WOMAN``
     - ``female`` (same system)
     - As above
     -
   * - ``NONBINARY_GENDER_DIVERSE``
     - ``non-binary`` (same system)
     - As above
     -
   * - ``OTHER_GENDER``
     - ``other`` (same system)
     - As above
     -
   * - ``MONOZYGOTIC``
     - ``ITWIN`` (``http://terminology.hl7.org/CodeSystem/v3-RoleCode``)
     -
     - ``KIN:010`` isMonozygoticMultipleBirthSiblingOf
   * - ``DIZYGOTIC``
     - ``FTWIN`` (same system)
     -
     - ``KIN:011`` isPolyzygoticMultipleBirthSiblingOf
   * - ``ALIVE``
     - ``Patient.deceasedBoolean`` = ``false``
     - ``VitalStatus.Status.ALIVE``
     -
   * - ``DECEASED``
     - ``Patient.deceasedBoolean`` = ``true``
     - ``VitalStatus.Status.DECEASED``
     -

The KIN multiple-birth terms in the last column are given for mapping only. They are not valid in ``biological_relationship``; in a Pedigree, zygosity is recorded with ``twin_group``.


.. _migrating-affected:

Migrating records that used ``affected``
========================================

v0.1 had an ``affected`` field on ``Individual``. v1 removes it: a pedigree records family structure, and whether a person has a condition is clinical data about that person.

To migrate, move the information to a linked record for each individual and point to it with ``external_identifiers``:

- **Affected by a named condition:** in a Phenopacket, a ``Disease`` (or ``PhenotypicFeature``) entry for the condition; in FHIR, a ``Condition``, or a ``FamilyMemberHistory.condition`` for a relative who is not a patient.
- **Assessed and unaffected:** in a Phenopacket, the same entry with ``excluded: true``; in FHIR, a ``Condition`` with a ``verificationStatus`` of ``refuted``.
- **Unknown or not assessed:** no entry. Absence of an entry never means unaffected.

A v0.1 ``affected`` value did not say which condition it referred to. When the condition cannot be recovered from the source, record it in ``Pedigree.narrative`` and do not create a coded entry for it.


Design motivations
==================

Design motivation:

- avoid overlap with other standards (fhir, phenopacket)
- focus on relationship
- graphical model, bringing relationships as top-level entities
- allow for the synthesizing of patient-reported family history data, such as comes out of family history questionnaires and EHR records (and can be represented with the FamilyMemberHistoryResource), and support this information through to risk models
- provide a standard interface for validation
- facilitate conversion among existing standards for pedigree data


Relationships between individuals are standardized using concepts from the newly developed Kinship Ontology.
To allow existing workflows and tools to gracefully add interoperability with this standard, we developed an open-source pedigree data interoperability library, pedigree-tools.

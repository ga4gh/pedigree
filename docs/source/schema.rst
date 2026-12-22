###########################
Protobuf Schema (v1)
###########################

.. toctree::
   :maxdepth: 1


Overview
========

The GA4GH Pedigree Standard v1 provides a formal `Protocol Buffers (proto3) <https://developers.google.com/protocol-buffers/docs/proto3>`_ schema. This schema:

- Serves as the canonical, language-agnostic definition of the Pedigree data model
- Enables code generation for multiple programming languages (Java, Python, Go, C++, etc.)
- Can be serialized to JSON or binary wire format for compact, efficient data exchange
- Mirrors the namespace conventions used by `Phenopackets v2 <https://github.com/ga4gh/phenopacket-schema>`_

The schema is located at ``src/main/proto/ga4gh/pedigree/v1/`` in this repository.

Package namespace: ``org.ga4gh.pedigree.v1``


Files
=====

``pedigree.proto``
------------------

Defines the top-level ``Pedigree`` message — the primary exchange unit.

- ``Pedigree`` — ``id``, ``index_patients``, ``individuals``, ``relationships``, ``status``, ``narrative``, ``date``
- ``PedigreeStatus`` enum — ``ACTIVE``, ``COMPLETED``, ``RETIRED``

``date`` is a string holding an ISO 8601 date or date-time of whatever precision is known (``YYYY``, ``YYYY-MM``, ``YYYY-MM-DD`` or a full date-time).


``individual.proto``
--------------------

Defines the ``Individual`` and ``ExternalIdentifier`` messages.

- ``Individual`` — the demographic fields, ``life_status``, the two parent fields ``egg_parent_individual_id`` and ``sperm_parent_individual_id``, and an embedded list of ``ExternalIdentifier``
- ``ExternalIdentifier`` — links an individual to a record in an external system (EHR, Phenopacket store, etc.)
- ``SexAssignedAtBirth`` enum — ``ASSIGNED_MALE``, ``ASSIGNED_FEMALE``, ``NOT_ASSIGNED_AT_BIRTH``
- ``GenderIdentity`` enum — ``MAN``, ``WOMAN``, ``NONBINARY_GENDER_DIVERSE``, ``OTHER_GENDER``
- ``LifeStatus`` enum — ``ALIVE``, ``DECEASED``
- ``LifeStatus`` also has ``IN_UTERO`` (proposed, under review)
- ``egg_parent_evidence`` and ``sperm_parent_evidence`` say how each parent link is known (proposed, under review)

The two parent fields are the only way to state egg and sperm parentage. ``date_of_birth`` is a string holding an ISO 8601 date (``YYYY``, ``YYYY-MM`` or ``YYYY-MM-DD``).


``relationship.proto``
----------------------

Defines the ``Relationship`` message.

- ``Relationship`` — links two individuals via ``biological_relationship`` and ``social_legal_relationship`` (each a list of ``Coding``, restricted to a declared subset of KIN), ``twin_group``, ``consanguinity`` and ``consanguinity_note``
- ``TwinType`` enum — ``MONOZYGOTIC``, ``DIZYGOTIC``
- ``biological_relationship_evidence`` and ``social_legal_relationship_evidence`` say how the terms in each field are known (proposed, under review)


``base.proto``
--------------

Defines shared types used across all messages.

- ``Coding`` — a coded term with its code system and version: ``code``, ``label``, ``system``, ``version``. Used for relationship terms.
- ``OntologyClass`` — an ``{id, label}`` pair for other coded terms (e.g., HANCESTRO terms)
- ``TimeElement`` — an age, age range, gestational age, ontology class, timestamp or interval
- ``Age``, ``AgeRange``, ``GestationalAge``, ``TimeInterval``
- ``DataAbsentReason`` enum (proposed, under review) — why a value is missing, using codes of the HL7 data-absent-reason code system. Fields that can carry a reason have a companion ``<field>_absent_reason``, in a ``oneof`` with the field.

``OntologyClass``, ``TimeElement``, ``Age``, ``AgeRange``, ``GestationalAge`` and ``TimeInterval`` have the same fields, field numbers and types as the `Phenopackets v2 messages <https://github.com/phenopackets/phenopacket-schema/blob/master/src/main/proto/phenopackets/schema/v2/core/base.proto>`_ of the same name.


Using the Schema
================

Compile the proto files with the `protoc <https://github.com/protocolbuffers/protobuf>`_ compiler or a build plugin for your language. For example, to generate Python classes::

    protoc \
      --proto_path=src/main/proto \
      --python_out=generated/ \
      ga4gh/pedigree/v1/pedigree.proto \
      ga4gh/pedigree/v1/individual.proto \
      ga4gh/pedigree/v1/relationship.proto \
      ga4gh/pedigree/v1/base.proto

JSON serialization follows the standard `proto3 JSON mapping <https://developers.google.com/protocol-buffers/docs/proto3#json>`_. Field names in JSON use lowerCamelCase by convention (e.g., ``indexPatients``, ``sexAssignedAtBirth``, ``eggParentIndividualId``); parsers also accept the proto field names. Enum values are written by name (e.g., ``"ASSIGNED_FEMALE"``).

``scripts/check_examples.py`` compiles the schema and parses every documented example against it; see :doc:`examples`.

The schema cannot express every rule a valid Pedigree follows (required fields, references that resolve, which KIN terms each field accepts). Those rules are listed in :doc:`validation`.


Reserved field numbers
======================

Some fields changed type while v1 was in draft. Where reusing the field number would let an old payload be decoded as the wrong value, the field took a new number and the old one is reserved:

.. list-table::
   :header-rows: 1
   :widths: 30 20 50

   * - Field
     - Reserved number
     - Reason
   * - ``Individual.deceased``
     - 8
     - Replaced by ``life_status`` (field 12). ``deceased = true`` and ``ALIVE = 1`` are the same bytes on the wire.
   * - ``Individual.date_of_birth``
     - 5
     - Was a ``TimeElement``; now a string (field 13).
   * - ``Relationship.twin_group``
     - 5
     - Was a repeated ``TwinType``; now a single value (field 8).
   * - ``Pedigree.date``
     - 7
     - Was a ``google.protobuf.Timestamp``; now a string (field 8).

A protobuf payload does not say which schema wrote it. v1 is not compatible on the wire with the pre-release schema in ``pedigree-tools`` or with earlier v1 drafts, so systems that exchange Pedigrees agree on the schema version out of band.


Relationship to Phenopackets
============================

The Pedigree v1 proto schema is designed to sit alongside Phenopackets v2. Individuals in a ``Pedigree`` can be linked to their corresponding ``Phenopacket`` or FHIR ``Patient`` records via ``ExternalIdentifier``. The base types listed above are identical to their Phenopackets equivalents, so a ``TimeElement`` or ``OntologyClass`` written by one can be read by the other. Dates in a Pedigree are strings, not ``TimeElement`` values, because the Phenopackets timestamp cannot hold a partial date.

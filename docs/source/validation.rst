################
Validation Rules
################

.. toctree::
   :maxdepth: 1


This page lists the rules a Pedigree must satisfy beyond what the :doc:`proto3 schema <schema>` can express. It is normative for implementers: a system that produces Pedigrees follows these rules, and a system that receives them can check them. It is a rule list, not code.

An **error** means the Pedigree is not valid. A **warning** marks something that is unusual and worth a look, but can be legitimate.


The round-trip requirement
==========================

The rules exist so that exchange is lossless:

    Organization A sends a Pedigree to organization B. B stores it and sends it back to A. The Pedigree A receives states the same individuals and the same facts as the one A sent.

This holds only when each fact has one representation. That is why egg and sperm parentage are stated only with the parent fields, why relatives by descent are derived and never asserted, why two individuals share at most one ``Relationship``, and why each relationship field accepts only a declared subset of KIN.

A receiver may change the order of individuals and relationships, and may write a ``Relationship`` from the other side using inverse terms (see :doc:`using-the-pedigree-model`). Those are the same Pedigree. Anything else that differs after a round trip is a defect in one of the two systems.


Errors
======

Required fields
---------------

proto3 has no way to mark a field as required. These fields must be present and not empty:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Message
     - Required fields
   * - ``Pedigree``
     - ``id``
   * - ``Individual``
     - ``id``
   * - ``Relationship``
     - ``individual``, ``relative``
   * - ``ExternalIdentifier``
     - ``external_id``, ``external_id_system``
   * - ``Coding``
     - ``code``, ``system``, ``version``
   * - ``OntologyClass``
     - ``id``, ``label``
   * - ``TimeElement``
     - Exactly one member is set (the schema allows none)

Identifiers and references
--------------------------

#. Every ``Individual.id`` is unique within the Pedigree.
#. Every reference resolves to the ``id`` of an individual in the same Pedigree: ``egg_parent_individual_id``, ``sperm_parent_individual_id``, each entry of ``index_patients``, ``Relationship.individual`` and ``Relationship.relative``.

The tree
--------

3. No individual is their own ancestor through the parent fields. Following ``egg_parent_individual_id`` and ``sperm_parent_individual_id`` upward from any individual never returns to that individual. This is a rule on the graph: an OWL reasoner over KIN does not detect such cycles.

Relationships
-------------

4. ``Relationship.individual`` and ``Relationship.relative`` are different individuals.
#. There is at most one ``Relationship`` for a pair of individuals. The pair is unordered: a record from A to B and a record from B to A are the same pair.
#. Every term in ``biological_relationship`` is in the KIN subset ``pedigree_biological_relationship``, and every term in ``social_legal_relationship`` is in the KIN subset ``pedigree_social_legal_relationship``, in the KIN version named by the term's ``version``. A deprecated term is never valid. See :doc:`kin`.
#. A term appears at most once on a ``Relationship``, and a ``Relationship`` does not carry both terms of an inverse pair. Every term reads from ``individual`` to ``relative``, so both terms of a pair on one record would contradict each other.

Formats
-------

8. ``Individual.date_of_birth`` is ``YYYY``, ``YYYY-MM`` or ``YYYY-MM-DD``. ``Pedigree.date`` is one of those or a full ISO 8601 date-time with a time zone offset.
#. ``Age.iso8601duration`` is an ISO 8601 duration (for example ``P30Y2M``).
#. ``GestationalAge.days`` is from 0 to 6; ``GestationalAge.weeks`` is not negative.
#. ``OntologyClass.id`` and ``Coding.code`` are CURIEs (``PREFIX:local``).
#. ``Coding.system`` and ``ExternalIdentifier.external_id_system`` are URIs; ``ExternalIdentifier.external_system_endpoint``, when present, is a URL.
#. ``Individual.age`` does not use the ``timestamp`` or ``interval`` member of ``TimeElement``.

Absent reasons
--------------

.. note:: Proposed, under review

14. A field does not have both a value and an absent reason. The schema enforces this for every field whose value and absent reason are members of one ``oneof``; a JSON document that sets both does not parse. ``population_descriptors_absent_reason`` is checked separately: it is not set when ``population_descriptors`` has entries.
#. An absent reason is one of the values of ``DataAbsentReason`` other than ``DATA_ABSENT_REASON_UNSPECIFIED``. See :doc:`pedigree-model`.

Evidence
--------

.. note:: Proposed, under review

16. An evidence value has the parent or the terms it describes. ``egg_parent_evidence`` is set only when ``egg_parent_individual_id`` is set, and ``sperm_parent_evidence`` only when ``sperm_parent_individual_id`` is set. ``biological_relationship_evidence`` is set only when ``biological_relationship`` has at least one term, and ``social_legal_relationship_evidence`` only when ``social_legal_relationship`` has at least one term.
#. ``social_legal_relationship_evidence`` is not ``RELATIONSHIP_EVIDENCE_GENETICALLY_CONFIRMED``. A genetic test cannot confirm a social or legal relationship.

A parent or a term with no evidence value is valid. It means that how the relationship is known was not stated; a receiver does not read it as "reported".


Warnings
========

#. Two individuals with a ``twin_group`` value have different egg parents or different sperm parents. This is legitimate when two embryos from different genetic parents were carried in the same pregnancy, so it is flagged and not rejected.
#. ``consanguinity`` is ``true`` for two individuals who have no biological link in the tree, that is, no common ancestor through the parent fields. The link may simply not be recorded.

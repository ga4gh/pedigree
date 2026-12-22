###########################
Using the Pedigree Standard
###########################

.. toctree::
   :maxdepth: 1


Compatible standards
====================

The GA4GH Pedigree Standard is a conceptual model and recommendations for transferring family history and pedigree data. It is not a standalone data format, but is intended to be implemented by compatible standards to facilitate the transfer and interoperability of this data.

Compatible standards provide an implementation guide for capturing and representing pedigree data in a manner that is compatible with this model.

The representation of each core concept within each standard is summarized in :doc:`pedigree-model`.

The current list of compatible standards are:

* Phenopackets
* HL7 FHIR


Phenopackets
------------

The GA4GH Pedigree Standard v1 defines its own canonical :doc:`proto3 schema <schema>` (``org.ga4gh.pedigree.v1``), which is designed to sit alongside Phenopackets v2. Individuals in a ``Pedigree`` can be linked to their corresponding Phenopacket records via ``ExternalIdentifier``. The ``OntologyClass``, ``TimeElement``, ``Age``, ``AgeRange``, ``GestationalAge`` and ``TimeInterval`` base types have the same fields, field numbers and types as the Phenopackets v2 messages of the same name.

For tools like Exomiser, it is possible to convert to PED format using pedigree-tools and ingest via a Phenopacket.

The Pedigree proto schema uses protobuf 3, the same exchange format used by Phenopackets. It is recommended to review the `Wikipedia page on Protobuf <https://en.wikipedia.org/wiki/Protocol_Buffers>`_ and `Google’s documentation <https://developers.google.com/protocol-buffers/>`_ for background. See :doc:`schema` for instructions on compiling the schema for your language.

Learn more about Phenopackets `here <https://phenopacket-schema.readthedocs.io/en/latest/index.html>`_.


HL7 FHIR
--------

**Note:** Our FHIR-based Implementation Guide of the GA4GH Pedigree conceptual model is under development. The website linked above states the Guide is a “Local Development Build (v0.1.0)”. As the development proceeds, all artifacts in the GA4GH Pedigree specification will be assigned a `"Maturity Level" <https://build.fhir.org/versions.html#maturity>`_. When completed, this IG will go through the HL7 balloting process to become part of the normative version of the FHIR standard.

`The Pedigree FHIR Implementation Guide <http://purl.org/ga4gh/pedigree-fhir-ig/index.html>`_

Fast Health Interoperability Resources (FHIR) is a loosely defined base model describing things in healthcare (e.g. Patient, Specimen) and how they relate to each other, developed by Health Level 7 (HL7). The FHIR specification is completely technology agnostic. Thus, it does not depend on programming languages or include things like relational database schemas. It is up to the implementers to decide how to implement the data model (i.e. relational database, nosql database, etc) and RESTful API.

To learn more about FHIR, we recommend you check out the following resources: `HL7.org <http://hl7.org/fhir/index.html>`_, `FHIR Basics <https://smilecdr.com/docs/tutorial_and_tour/fhir_basics.html#fhir-basics>`_, and this excellent `FHIR 101 Jupyter Notebook <https://github.com/NIH-NCPI/fhir-101>`_ developed by NIH Cloud-based Platform Interoperability (NCPI) Working Groups.



Stating how individuals are related
===================================

The model has two places that say how individuals are connected. **Each fact goes in exactly one of them.**

The test for this rule is a round trip: organization A sends a pedigree to organization B, B sends it back, and the two are equal. That only works when a fact cannot be written two ways.

Parent fields: the biological tree
----------------------------------

Two fields on ``Individual`` each hold the ``id`` of another individual in the pedigree:

- ``egg_parent_individual_id`` — the individual who provided the egg.
- ``sperm_parent_individual_id`` — the individual who provided the sperm.

**These two fields are the only way to state egg and sperm parentage.** Together they form the biological tree. Every biological relative by descent is *derived* from the tree and is never stated separately:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Relative
     - How it is derived from the parent fields
   * - Biological parent, child
     - The parent fields themselves
   * - Full sibling
     - Same egg parent and same sperm parent
   * - Half sibling
     - Exactly one parent in common (maternal: the egg parent; paternal: the sperm parent)
   * - Grandparent, great-grandparent
     - Parent of a parent, and so on up the tree
   * - Parental sibling (aunt, uncle), nibling (niece, nephew)
     - Sibling of a parent; child of a sibling
   * - Cousin
     - Child of a parent's sibling

A complete biological family tree needs no ``Relationship`` records at all.

.. note:: Proposed, under review

   There is no third parent field for the person who carried the pregnancy (no ``gestational_carrier_id``). Every person has exactly one egg parent and one sperm parent, so those two are fields. Anything that applies to only some people is a relationship term, and that includes having been carried by someone other than the egg parent: ``isGestationalCarrierOf`` in ``biological_relationship``.

Relationship records: what the tree cannot hold
-----------------------------------------------

A ``Relationship`` between two individuals holds the facts that the parent fields cannot express:

- ``biological_relationship`` — biological facts other than egg and sperm parentage: a gestational carrier (``isGestationalCarrierOf``) or a mitochondrial donor (``isMitochondrialDonorOf``).
- ``social_legal_relationship`` — social or legal relationships: adoptive parents, foster parents, step-parents, step-siblings, partners, and so on.
- ``twin_group`` — the zygosity of two individuals from the same multiple birth.
- ``consanguinity`` and ``consanguinity_note``.

The egg parent is assumed to have carried the pregnancy. When someone else did, that person is linked to the child with ``isGestationalCarrierOf``.

Each of the two term fields accepts only a subset of the :doc:`KIN Ontology <kin>`. KIN remains a complete vocabulary of family relations, but its parent, child, sibling, grandparent, cousin and donor terms are **not valid** in a ``Relationship``, because the tree already states those facts. :doc:`kin` lists the valid terms.

.. note::

   Earlier drafts allowed biological parentage to be stated both ways, with the parent fields and with KIN terms on a ``Relationship``, and asked implementers to keep the two consistent. That rule is gone, because there is no longer a second representation.

Donor conception
~~~~~~~~~~~~~~~~

.. note:: Proposed, under review

A gamete donor is recorded in two parts, each stating a different fact:

#. **Whose gamete it was** is a biological fact and goes in the tree: the donor is the child's ``egg_parent_individual_id`` or ``sperm_parent_individual_id``, like any other egg or sperm parent.
#. **That the person is a donor**, and not a parent who intended to raise the child, is a social/legal fact: a ``Relationship`` from the donor to the child with ``isGameteDonorOf`` [KIN:222] in ``social_legal_relationship``. The same fact can be written from the child's side with the inverse, ``isDonorConceivedChildOf`` [KIN:223]. It is stated once.

The term does not say which gamete was donated; the parent field does. A donor about whom nothing is known is still an individual in the pedigree, with only an ``id``, so that people conceived from the same donor share a parent in the tree.

A gestational carrier is recorded as before, with ``isGestationalCarrierOf`` [KIN:005] in ``biological_relationship``. A parent who is not the child's egg or sperm parent is linked to the child with a social/legal term (see :doc:`decisions`). See the example in :doc:`examples`.

Extended and unplaced relatives
-------------------------------

Family history is often collected as relationships to one person: "maternal cousin", "paternal great-grandmother", "half-brother on the father's side". A capture system translates each of these into tree form before it produces a Pedigree, creating the intermediate individuals that connect the relative to the rest of the family.

For example, a proband reports a maternal first cousin. The translated pedigree contains:

#. the proband's egg parent (the mother), if not already present;
#. a grandparent, the parent whom the mother and her sibling have in common (two grandparents for a full sibling);
#. the mother's sibling, with the same grandparent(s) as parents;
#. the cousin, with the mother's sibling as egg parent or sperm parent.

The intermediate individuals (here the grandparent and the mother's sibling) may be people about whom nothing else is known. They are still recorded as individuals, each with an ``id``, so that the tree connects.

The same approach covers the other cases:

.. list-table::
   :header-rows: 1
   :widths: 30 70

   * - Reported relative
     - Individuals to create
   * - Great-grandparent
     - The parent and the grandparent on the path between the proband and the great-grandparent
   * - Half sibling
     - The one parent the two have in common
   * - Parental sibling (aunt, uncle)
     - The grandparent(s) whom the parent and the parental sibling have in common
   * - Nibling (niece, nephew)
     - The proband's sibling who is the nibling's parent, and the parent(s) the proband and that sibling have in common

When a reported relationship does not say enough to place the relative in the tree (for example, a cousin on an unknown side of the family), the capture system does not guess. It records the relative as an individual and states what is known in ``Pedigree.narrative``.

Placeholder individuals
~~~~~~~~~~~~~~~~~~~~~~~

.. note:: Proposed, under review

A **placeholder** is an ``Individual`` with an ``id`` and nothing else, apart from whatever parent fields place it in the tree. It stands for a person who is known to exist and about whom nothing else is known:

- a child who was adopted out;
- the generations between a proband and a known great-grandparent;
- a relative on an unknown side of the family.

Placeholders exist because a ``Relationship`` always joins two individuals of the pedigree: ``relative`` is required, and there is no way to state a relationship to someone who is not recorded.

A placeholder who cannot be placed in the tree is joined to the family with a ``Relationship`` that has no terms. A ``Relationship`` with no ``biological_relationship`` and no ``social_legal_relationship`` is valid and means "related, type not known".

A child who was adopted out needs nothing more than the placeholder: the parent fields state the biological link, and no adoptive parents are recorded unless they are known. See the example in :doc:`examples`.

**Participants and placeholders.** Whether someone takes part in a study is study data, so the model has no flag for it. A participant has an ``external_identifiers`` entry that points to their study record. A placeholder has none.


Direction of Relationships
==========================

A ``Relationship`` has a subject, ``individual``, and an object, ``relative``. **Every term on the record reads from** ``individual`` **to** ``relative``. For example, ``individual: A, relative: B, social_legal_relationship: isAdoptiveParentOf`` means that A is the adoptive parent of B, not the reverse.

Three rules apply:

#. **Each relationship is stated once.** Two individuals have at most one ``Relationship`` between them, whichever of the two is written as ``individual``.

#. **Both terms of an inverse pair are valid.** ``individual: A, relative: B`` with ``isAdoptiveParentOf`` and ``individual: B, relative: A`` with ``isAdoptedChildOf`` state the same fact. Use whichever fits how the data was collected, and never both. A receiver treats the two as equal.

#. **Symmetric terms have no direction.** ``isPartnerOf`` means the same whichever individual is the subject. ``twin_group`` and ``consanguinity`` also describe the pair, not a direction.

When one record carries several terms, they all read in the record's direction. For each term, use the member of its inverse pair that fits that direction. A few terms have no inverse (for example ``isGestationalCarrierOf``, which always reads from the carrier to the child); when one of these is on the record it fixes the direction, and the other terms follow it.

:doc:`kin` lists which of the valid terms are symmetric, which are inverse pairs and which have no inverse.

Reduced form
------------

Because either term of an inverse pair may be used, and either individual of a pair may be the subject, one family can be written as more than one sequence of records. A pedigree is in **reduced form** when it states nothing that is implied elsewhere:

#. All egg and sperm parentage is stated with the parent fields, and no ``Relationship`` restates it or anything derived from it.
#. There is at most one ``Relationship`` for each pair of individuals.
#. A term appears at most once on a record, and a record never carries both a term and a more specific term under it (for example, both ``isParentFigureOf`` and ``isAdoptiveParentOf`` for the same pair).
#. For a multiple birth, ``twin_group`` is recorded for every pair in the set.

Two pedigrees in reduced form are equal when they hold the same individuals and, for each pair of individuals, the same facts. Two records for a pair state the same facts when they are identical, or when one becomes identical to the other after ``individual`` and ``relative`` are swapped and each directional term is replaced by its inverse. :doc:`validation` gives the rules a validator applies.

Biological vs. Social Relationships
-------------------------------------

The ``biological_relationship`` and ``social_legal_relationship`` fields can each hold multiple values, allowing the model to represent distinct relationship types for the same pair of individuals at the same time. For example, a gestational carrier (``biological_relationship: isGestationalCarrierOf``) who later formally adopts the child (``social_legal_relationship: isAdoptiveParentOf``) is expressed on a single ``Relationship`` record without conflating the two.

See :doc:`kin` for the KIN terms that are valid in each field.

Consanguinity
-------------

Consanguinity between any two individuals can be flagged directly on a ``Relationship`` using the ``consanguinity`` field (boolean) and the optional ``consanguinity_note`` for free-text detail. This avoids the need to infer consanguinity from the graph topology alone.




Privacy
=======

A pedigree can identify a family even when no single field identifies a person. What may be shared is set by the data-sharing agreement or profile under which a Pedigree is exchanged, not by this model.

- A data-sharing profile may prohibit ``name``, ``date_of_birth`` and ``population_descriptors``. The sender leaves them out.
- Where the receiver should see that a value exists and was withheld, the sender gives the ``masked`` absent reason in place of the value (see "Why a value is missing" in :doc:`pedigree-model`; proposed, under review). Where the gap itself should not be visible, the field is left out with no reason.
- The sender is responsible for leaving out or redacting what it may not disclose. A receiver is never expected to redact what it was sent.
- Evidence values (see :ref:`relationship-evidence`; proposed, under review) can reveal a difference between reported and genetic parentage, for example a reported father beside genetically confirmed relatives. An implementer needs a policy for who may see them and for what a system does when a test result contradicts a reported relationship.


Pedigree Regulatory & Ethics Disclaimer
=======================================

This model has been designed for use in clinical and research settings. The model may be implemented differently depending on the use cases and setting within which it will be used. While a stand alone regulatory and ethics review has been performed on the model itself, an independent regulatory and ethics review by the implementer may be required depending on the context of use to consider specific issues such as privacy, confidentiality and/or data security and ensure that the model’s implementation and usage is in compliance with applicable legislation and ethical requirements in their jurisdiction. Given that this model is designed to represent family health history data, information which carries potential for personal identification, it is the duty of the implementer to address these risks in the implementation and use of this model. When used in clinical research settings please refer to the Global Alliance for Genomics and Health Policy on `Clinically Actionable Genomic Research Results <https://www.ga4gh.org/wp-content/uploads/GA4GH-Policy-RoR.pdf>`_ for guidance in managing the return of results.

########
Examples
########

.. toctree::
   :maxdepth: 1


Examples
===========

The following examples show how pedigrees of various complexity are represented with the pedigree model.

Each example is a YAML file in ``docs/source/examples/``, written with the field names and enum values of the :doc:`proto3 schema <schema>`. A script, ``scripts/check_examples.py``, converts every example to JSON, parses it against the compiled schema and checks it against the :doc:`validation rules <validation>`; see :ref:`checking-examples`.

Two conventions apply to all of them:

- Biological parentage is stated only with ``egg_parent_individual_id`` and ``sperm_parent_individual_id``. No ``Relationship`` restates it.
- A relationship term is a ``Coding`` that names the KIN version it came from.


Basic Trio
------------

A basic family trio consists of two parents and a proband child. It is a Pedigree with three Individuals and no Relationships: the child's two parent fields state everything.

.. literalinclude:: examples/trio.yaml
   :language: yaml


Twins
----------

Twins have the same parents in the tree, and a ``Relationship`` between the two holds the zygosity in ``twin_group``:

.. literalinclude:: examples/twins.yaml
   :language: yaml

``twin_group`` describes the pair and has no direction: it would be equally valid to write TWIN2 as the ``individual`` and TWIN1 as the ``relative``, but only one of the two records may be present. Triplets are recorded pair by pair (three records), each pair with its own zygosity.


Adoption
----------

The child's biological parents are in the tree. The adoptive parent is linked with a social/legal relationship:

.. literalinclude:: examples/adoption.yaml
   :language: yaml

The same fact could be written from the child's side, as ``individual: CHILD, relative: ADOPTIVE_MOTHER`` with ``KIN:219`` ``isAdoptedChildOf``. A pedigree holds one of the two, never both.


Gestational carrier
-------------------

The child's egg and sperm parents are in the tree. The person who carried the pregnancy is linked with a biological relationship, ``isGestationalCarrierOf``, which always reads from the carrier to the child:

.. literalinclude:: examples/gestational-carrier.yaml
   :language: yaml

This example also shows partial dates: the pedigree date is known to the month and the child's birth date to the year.


Adopted out, and a relative who cannot be placed
------------------------------------------------

.. note:: Proposed, under review

The proband had a child who was adopted out, and nothing else is known about that child. The child is a placeholder: an individual with an ``id`` and the parent field that places them in the tree. No adoptive parents are recorded, because none are known.

The proband also reports a cousin without knowing on which side of the family. The cousin is a placeholder too, joined to the proband by a ``Relationship`` with no terms, which means "related, type not known":

.. literalinclude:: examples/adopted-out.yaml
   :language: yaml


Consanguinity
--------------

The parents of the child are first cousins. The tree shows how: one parent of each is a child of the same grandparents. The intermediate individuals carry no information beyond their ``id``, sex and parents. The consanguinity is also flagged on the ``Relationship`` between the two parents, so a reader does not have to work it out from the tree:

.. literalinclude:: examples/consanguinity.yaml
   :language: yaml


Donor conception
----------------

.. note:: Proposed, under review

A child conceived by IVF with a donated egg and the father's sperm, and carried by a gestational carrier. The egg donor is the child's egg parent in the tree, and a social/legal relationship says that she is a donor. The carrier is linked with a biological relationship:

.. literalinclude:: examples/donor-conception.yaml
   :language: yaml


Complete cancer family
---------------------------

.. figure:: images/classic-brca1-pedigree.jpeg
   :alt: BRCA1 pedigree example

   Example BRCA1 pedigree. Source: https://visualsonline.cancer.gov/details.cfm?imageid=10436

A three-generation family needs no ``Relationship`` records at all. Every sibling, grandparent, aunt, uncle and cousin relationship in the figure follows from the parent fields. Who is affected is clinical data and is carried in linked records, not in the pedigree.

.. literalinclude:: examples/brca1.yaml
   :language: yaml


Missing values and why
----------------------

.. note:: Proposed, under review

The proband was adopted in a closed adoption and does not know either biological parent. Her gender identity was not asked. Her partner's name and birth date are withheld. Their twins' zygosity test is pending, and the couple declined to say whether they are related by blood. Each of these is stated with an absent reason, so a receiver can tell them apart from fields that were simply not filled in:

.. literalinclude:: examples/absent-reasons.yaml
   :language: yaml


A cohort family with a reported father
--------------------------------------

.. note:: Proposed, under review

A family enrolled in a three-generation birth cohort. The grandmother and the mother are participants and have been genotyped, so the link between them is genetically confirmed. The child's mother is taken from the birth record. The father was named by the mother at enrolment and has not joined the study: his link to the child is reported, and he has no external identifier. A cohort has no proband, so ``index_patients`` is empty.

.. literalinclude:: examples/cohort-reported-father.yaml
   :language: yaml


.. _checking-examples:

Checking the examples
=====================

``scripts/check_examples.py`` compiles the four ``.proto`` files, then for each YAML file in ``docs/source/examples/`` converts it to JSON and parses it as a ``Pedigree`` with strict proto3 JSON rules, so an unknown field name or enum value fails. It then checks the structural :doc:`validation rules <validation>`. Given a copy of the KIN ontology, it also checks that every relationship term exists, is not deprecated, carries the right label and is in the subset declared for its field::

    pip install -r scripts/requirements.txt
    python scripts/check_examples.py --kin-owl /path/to/kin.owl

Add ``--write-json DIR`` to write each example as canonical proto3 JSON, which uses lowerCamelCase field names (``eggParentIndividualId``, ``socialLegalRelationship``).

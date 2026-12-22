################################################
Kinship Ontology (KIN)
################################################

.. toctree::
   :maxdepth: 1


The Kinship Ontology
========================

`The Kinship Ontology (KIN) <https://github.com/ga4gh/pedigree_family_history_terminology>`_ is a family relations ontology developed as part of the GA4GH Pedigree Standard project. It provides a structured, OWL-based vocabulary for the biological and social/legal relationships between people.

With an OWL reasoner, KIN can check a set of asserted relations against its axioms (for example, a person cannot be both the biological parent and the biological child of another) and infer new relations (for example, a grandparent from two parent assertions). A reasoner does **not** find every structural error: a cycle of three people who are each asserted to be the parent of the next passes the consistency check. Cycle detection is a rule on the pedigree graph; see :doc:`validation`.

The latest version of the ontology can be found at: http://purl.org/ga4gh/kin.owl.

The ontology is open-source and managed at: https://github.com/ga4gh/pedigree_family_history_terminology

.. note::

   We are working with colleagues to explore migrating KIN to the `Relations Ontology (RO) <https://github.com/oborel/obo-relations>`_.


When sources disagree about a parent
------------------------------------

A person has one egg parent and one sperm parent, and KIN says so in its axioms. OWL does not assume that two identifiers mean two people. If two sources name different people as the egg parent of the same child, a reasoner concludes that both identifiers are the same person, and joins everything known about them. It does not report a conflict.

A single Pedigree cannot hold this conflict, because each parent field takes one value. It appears when records from several sources are combined. Before running a reasoner on combined data:

#. Decide which individuals are the same person first, using ``external_identifiers`` or record linkage. ``Individual.id`` is only unique inside one Pedigree (see :ref:`identifier-scope`).
#. State that the remaining individuals are different people (``owl:AllDifferent``). A second egg parent is then reported as an inconsistency.
#. Resolve the conflicting claims, or keep each source in its own graph.

The KIN test suite shows both behaviours: the silent merge without step 2, and the inconsistency with it.


Citing a KIN term in a Pedigree
===============================

A relationship term in a Pedigree is a ``Coding`` with four fields:

.. code-block:: yaml

   code: "KIN:022"
   label: isAdoptiveParentOf
   system: "http://purl.org/ga4gh/kin.owl"
   version: "2026-12-22"

- ``code`` is the KIN identifier written as a CURIE: ``KIN_022`` in the ontology is ``KIN:022`` in a Pedigree.
- ``system`` is the ontology IRI, ``http://purl.org/ga4gh/kin.owl``.
- ``version`` is the KIN version the term was taken from. KIN has one version string, a release date in ``YYYY-MM-DD`` form, which is the ``owl:versionInfo`` of the ontology and the date in its version IRI.

No identifier released before KIN v1 changes meaning in v1: a term that was biological is still biological. Labels, positions and axioms did change, some terms are deprecated, and drafts of v1 used a few identifiers differently from the released ontology. The version tells a receiver which of these a term was written against. The `KIN v1 migration table <https://github.com/ga4gh/pedigree_family_history_terminology/blob/main/docs/migration-to-v1.md>`_ lists every change.


KIN terms that are valid in a Pedigree
======================================

KIN is a complete vocabulary of family relations. A Pedigree uses only part of it, because egg and sperm parentage, and every relationship derived from them, are stated with the parent fields on ``Individual`` (see :doc:`using-the-pedigree-model`).

The valid terms for each field are declared in the ontology itself: a term belongs to a subset when it carries an ``oboInOwl:inSubset`` annotation naming that subset. A validator reads the subsets from the ontology version cited in the ``Coding``.

``biological_relationship``: subset ``pedigree_biological_relationship``
------------------------------------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 14 40 46

   * - Code
     - Label
     - Direction
   * - ``KIN:005``
     - ``isGestationalCarrierOf``
     - Directional, no inverse: always from the carrier to the child
   * - ``KIN:029``
     - ``isMitochondrialDonorOf``
     - Directional, no inverse: always from the donor to the child

``social_legal_relationship``: subset ``pedigree_social_legal_relationship``
----------------------------------------------------------------------------

.. list-table::
   :header-rows: 1
   :widths: 14 40 46

   * - Code
     - Label
     - Direction
   * - ``KIN:019``
     - ``isSocialLegalRelativeOf``
     - Symmetric. The root term: use it when no more specific term applies (for example, relatives by marriage)
   * - ``KIN:020``
     - ``isParentFigureOf``
     - Directional, no inverse
   * - ``KIN:021``
     - ``isFosterParentOf``
     - Inverse: ``KIN:220`` ``isFosterChildOf``
   * - ``KIN:022``
     - ``isAdoptiveParentOf``
     - Inverse: ``KIN:219`` ``isAdoptedChildOf``
   * - ``KIN:023``
     - ``isStepParentOf``
     - Inverse: ``KIN:221`` ``isStepChildOf``
   * - ``KIN:219``
     - ``isAdoptedChildOf``
     - Inverse: ``KIN:022`` ``isAdoptiveParentOf``
   * - ``KIN:220``
     - ``isFosterChildOf``
     - Inverse: ``KIN:021`` ``isFosterParentOf``
   * - ``KIN:221``
     - ``isStepChildOf``
     - Inverse: ``KIN:023`` ``isStepParentOf``
   * - ``KIN:222``
     - ``isGameteDonorOf``
     - Inverse: ``KIN:223`` ``isDonorConceivedChildOf``. Proposed, under review
   * - ``KIN:223``
     - ``isDonorConceivedChildOf``
     - Inverse: ``KIN:222`` ``isGameteDonorOf``. Proposed, under review
   * - ``KIN:024``
     - ``isSiblingFigureOf``
     - Symmetric
   * - ``KIN:025``
     - ``isStepSiblingOf``
     - Symmetric
   * - ``KIN:056``
     - ``isMaternalStepSiblingOf``
     - Symmetric
   * - ``KIN:057``
     - ``isPaternalStepSiblingOf``
     - Symmetric
   * - ``KIN:026``
     - ``isPartnerOf``
     - Symmetric
   * - ``KIN:050``
     - ``isSeparatedPartnerOf``
     - Symmetric
   * - ``KIN:226``
     - ``isSocialLegalParentalSiblingOf``
     - Inverse: ``KIN:216`` ``isSocialLegalNiblingOf``
   * - ``KIN:213``
     - ``isSocialLegalMaternalParentalSiblingOf``
     - Directional, no inverse. State the reverse with ``KIN:216``
   * - ``KIN:214``
     - ``isSocialLegalPaternalParentalSiblingOf``
     - Directional, no inverse. State the reverse with ``KIN:216``
   * - ``KIN:216``
     - ``isSocialLegalNiblingOf``
     - Inverse: ``KIN:226`` ``isSocialLegalParentalSiblingOf``
   * - ``KIN:227``
     - ``isSocialLegalCousinOf``
     - Symmetric
   * - ``KIN:228``
     - ``isSocialLegalMaternalCousinOf``
     - Directional, no inverse, not symmetric: A's maternal cousin can be B's paternal cousin
   * - ``KIN:229``
     - ``isSocialLegalPaternalCousinOf``
     - Directional, no inverse, not symmetric
   * - ``KIN:230``
     - ``isSocialLegalGrandparentOf``
     - Inverse: ``KIN:217`` ``isSocialLegalGrandchildOf``
   * - ``KIN:232``
     - ``isSocialLegalMaternalGrandparentOf``
     - Directional, no inverse. State the reverse with ``KIN:217``
   * - ``KIN:233``
     - ``isSocialLegalPaternalGrandparentOf``
     - Directional, no inverse. State the reverse with ``KIN:217``
   * - ``KIN:217``
     - ``isSocialLegalGrandchildOf``
     - Inverse: ``KIN:230`` ``isSocialLegalGrandparentOf``
   * - ``KIN:231``
     - ``isSocialLegalGreatGrandparentOf``
     - Inverse: ``KIN:218`` ``isSocialLegalGreatGrandchildOf``
   * - ``KIN:218``
     - ``isSocialLegalGreatGrandchildOf``
     - Inverse: ``KIN:231`` ``isSocialLegalGreatGrandparentOf``

A ``Relationship`` may have values in both fields at once — for example, a gestational carrier (``biological_relationship: isGestationalCarrierOf``) who later formally adopts the child (``social_legal_relationship: isAdoptiveParentOf``).

KIN terms that are not valid in a Pedigree
------------------------------------------

Every other KIN term stays in the ontology and is **not** valid in either field. The fact it would state has another home in the Pedigree:

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - KIN terms
     - In a Pedigree, state the fact with
   * - Biological parent, mother, father, child; egg parent, sperm parent
     - ``egg_parent_individual_id`` and ``sperm_parent_individual_id``
   * - Biological sibling, full sibling, half sibling (maternal, paternal)
     - Derived from shared parents in the tree
   * - Biological grandparent, great-grandparent, grandchild, great-grandchild
     - Derived from the tree
   * - Biological parental sibling, nibling, cousin
     - Derived from the tree
   * - Multiple-birth sibling (monozygotic, polyzygotic)
     - ``twin_group``
   * - Sperm donor, ovum donor, surrogate ovum donor
     - The parent fields state whose gamete it was. That the person is a donor is stated with ``KIN:222`` ``isGameteDonorOf`` in ``social_legal_relationship`` (proposed, under review)
   * - Deprecated terms
     - Never valid


Term Direction
==============

A KIN term describes a relationship from a subject (``individual``) to an object (``relative``). Every active KIN term is exactly one of three kinds, shown in the Direction column above:

- **Symmetric.** The term means the same in both directions (``isPartnerOf``, ``isStepSiblingOf``). Record it once, with either individual as the subject.
- **One of an inverse pair.** KIN has a term for each direction (``isAdoptiveParentOf`` and ``isAdoptedChildOf``). Both are valid. Record the relationship once, with the term that matches the direction of the record. A reasoner infers the other direction, so recording both is redundant and is not allowed.
- **Directional with no inverse.** The term reads one way only (``isGestationalCarrierOf``, from the carrier to the child). The record's subject is fixed by the term.

Inverse terms exist so that data collected from either person's point of view can be recorded as it was reported: a proband who says "my foster mother" is naturally recorded with ``isFosterChildOf``. See :doc:`using-the-pedigree-model` for the rules that apply to a ``Relationship`` record.


Example Usage
==============

An adoptive parent, A, and the adopted child, B, recorded from the parent's side:

.. code-block:: yaml

   relationships:
     - individual: A
       relative: B
       social_legal_relationship:
         - code: "KIN:022"
           label: isAdoptiveParentOf
           system: "http://purl.org/ga4gh/kin.owl"
           version: "2026-12-22"

The same fact recorded from the child's side. A pedigree holds one of these two records, never both:

.. code-block:: yaml

   relationships:
     - individual: B
       relative: A
       social_legal_relationship:
         - code: "KIN:219"
           label: isAdoptedChildOf
           system: "http://purl.org/ga4gh/kin.owl"
           version: "2026-12-22"

A gestational carrier who later adopts the child: a biological term and a social/legal term on the same record, both reading from A to B:

.. code-block:: yaml

   relationships:
     - individual: A
       relative: B
       biological_relationship:
         - code: "KIN:005"
           label: isGestationalCarrierOf
           system: "http://purl.org/ga4gh/kin.owl"
           version: "2026-12-22"
       social_legal_relationship:
         - code: "KIN:022"
           label: isAdoptiveParentOf
           system: "http://purl.org/ga4gh/kin.owl"
           version: "2026-12-22"

A partner relationship (symmetric — direction does not matter):

.. code-block:: yaml

   relationships:
     - individual: B
       relative: C
       social_legal_relationship:
         - code: "KIN:026"
           label: isPartnerOf
           system: "http://purl.org/ga4gh/kin.owl"
           version: "2026-12-22"

Siblings need no ``Relationship`` at all. B and C are full siblings because they have the same egg parent and the same sperm parent:

.. code-block:: yaml

   individuals:
     - id: B
       egg_parent_individual_id: MOTHER
       sperm_parent_individual_id: FATHER
     - id: C
       egg_parent_individual_id: MOTHER
       sperm_parent_individual_id: FATHER

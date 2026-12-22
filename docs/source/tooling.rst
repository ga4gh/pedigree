################################################
Tooling
################################################

.. toctree::
   :maxdepth: 1



Pedigree Tools
========================

`Pedigree-tools <https://github.com/ga4gh/pedigree-tools>`_ is a library for supporting the conversion of pedigree data between various file formats.

It can currently support importing from the following formats:

- PED/Linkage
- GEDCOM (Cyrillic)
- BOADICEA

In can currently export into the following formats:

- PED/Linkage

This tool is available at the following GitHub repository: https://github.com/ga4gh/pedigree-tools


Pedigree Validator
========================

`Pedigree Validator <https://github.com/ga4gh/pedigree-validator>`_ is a simple command line application that shows how validation of a FHIR pedigree file can be implemented using the HAPI FHIR libraries and the artifacts produced by the FHIR implementation guide.

It also shows how an OWL reasoner can be used to implement additional validation based on the KIN ontology.

The application is available at the following GitHub repository: https://github.com/ga4gh/pedigree-validator


Planned tooling for v1
========================

Two tools are planned for v1 and are not yet available. A **translator** will turn relationship-style family history (for example "maternal cousin", or a list of relatives of one person) into the tree form this standard requires, creating the intermediate individuals that connect each relative to the family. An updated **validator** will check a Pedigree against the :doc:`validation rules <validation>`, including the KIN subsets that are valid in each relationship field. The tools above were written before v1 and may not support the v1 schema.

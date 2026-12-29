.. |test-badge| image:: https://github.com/scottprahl/pygrin/actions/workflows/test.yaml/badge.svg
   :target: https://github.com/scottprahl/pygrin/actions/workflows/test.yaml
   :alt: Testing

.. |coverage-badge| image:: https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/scottprahl/pygrin/main/.github/coverage.json
   :target: https://github.com/scottprahl/pygrin/blob/main/.github/coverage.json
   :alt: Coverage

.. |pypi-badge| image:: https://img.shields.io/pypi/v/pygrin?color=4c1
   :target: https://pypi.org/project/pygrin/
   :alt: PyPI

.. |pyversions-badge| image:: https://img.shields.io/pypi/pyversions/pygrin?color=4c1
   :target: https://pypi.org/project/pygrin/
   :alt: Python versions

.. |conda-badge| image:: https://img.shields.io/conda/vn/conda-forge/pygrin?label=conda&color=4c1
   :target: https://github.com/conda-forge/pygrin-feedstock
   :alt: Conda

.. |downloads-badge| image:: https://img.shields.io/pypi/dm/pygrin?color=4c1
   :target: https://pypi.org/project/pygrin/
   :alt: Downloads

.. |license-badge| image:: https://img.shields.io/github/license/scottprahl/pygrin?color=4c1
   :target: https://github.com/scottprahl/pygrin/blob/main/LICENSE.txt
   :alt: License

.. |readthedocs-badge| image:: https://readthedocs.org/projects/pygrin/badge
   :target: https://pygrin.readthedocs.io
   :alt: Docs

.. |doi-badge| image:: https://img.shields.io/badge/DOI-10.5281%2Fzenodo.8370821-4c1
   :target: https://doi.org/10.5281/zenodo.8370821
   :alt: DOI

.. |lite-badge| image:: https://img.shields.io/badge/try-JupyterLite-4c1.svg
   :target: https://scottprahl.github.io/pygrin/
   :alt: Try JupyterLite


pygrin
======

=================  =====================================================================
**Testing**        |test-badge| |coverage-badge|
**Package**        |pypi-badge| |conda-badge| |pyversions-badge| |downloads-badge|
**Documentation**  |readthedocs-badge| |doi-badge| |license-badge|
**Explore**        |lite-badge|
=================  =====================================================================

A basic collection of routines to ray trace through graded index (GRIN) lenses with a
parabolic radial profile.

.. image:: https://raw.githubusercontent.com/scottprahl/pygrin/main/docs/pitch.png
   :alt: full pitch lens

Example
-------

Properties of a 0.29 pitch GRIN lens from an ancient Melles Griot Catalog::

    import numpy as np
    import pygrin
    n = 1.608 
    gradient = 0.339 
    length = 5.37
    diameter = 1.8
    
    pitch = pygrin.period(gradient, length)
    ffl = pygrin.FFL(n,pitch,length)
    efl = pygrin.EFL(n,pitch,length)
    na = pygrin.NA(n,pitch,length,diameter)

    angle = pygrin.max_angle(n,pitch,length,diameter)
    print('expected pitch = 0.29,            calculated %.2f' % pitch)
    print('expected FFL = 0.46 mm,           calculated %.2f' % ffl)
    print('expected NA = 0.46,               calculated %.2f' % na)
    print('expected full accept angle = 55°, calculated %.0f°' % (2*angle*180/np.pi))
    print('working distance = %.2f mm'%(efl-ffl))

Produces::

    expected pitch = 0.29,            calculated 0.29
    expected FFL = 0.46 mm,           calculated 0.47
    expected NA = 0.46,               calculated 0.49
    expected full accept angle = 55°, calculated 59°
    working distance = 1.43 mm

But the real utility of this module is creating plots that show the path of rays through
a GRIN lens.   For examples, see <https://pygrin.readthedocs.io>

Installation
------------

Use ``pip``::

    pip install pygrin

or ``conda``::

    conda install -c conda-forge pygrin

or use immediately in your browser via the JupyterLite button below

    |lite-badge|

Citation
--------

If you use ``pygrin`` in academic or technical work, please cite:

Prahl, S. (2026). *pygrin: A Python module for ray tracing through gradient-index (GRIN) lenses* (Version 0.7.1) [Computer software]. Zenodo. https://doi.org/10.5281/zenodo.8370821

BibTeX
~~~~~~

.. code-block:: bibtex

   @software{pygrin_prahl_2026,
     author    = {Scott Prahl},
     title     = {pygrin: A Python module for ray tracing through gradient-index (GRIN) lenses},
     year      = {2026},
     version   = {0.7.1},
     doi       = {10.5281/zenodo.8370821},
     url       = {https://github.com/scottprahl/pygrin},
     publisher = {Zenodo}
   }

Citing an earlier version
~~~~~~~~~~~~~~~~~~~~~~~~~

The DOI above always resolves to the newest release.  Zenodo also assigns a separate DOI
to each release.  To cite the version that you used:

1. Find your version with ``print(pygrin.__version__)``.
2. Open the `Zenodo record <https://doi.org/10.5281/zenodo.8370821>`_ and select that
   version from the list of versions.
3. In the citation above, replace the version, the year, and the DOI with those shown on
   that page.

For example, version 0.6.0 was released in 2025 and its DOI is
`10.5281/zenodo.17634925 <https://doi.org/10.5281/zenodo.17634925>`_.

Releases before 0.5.1 are not archived on Zenodo.  For these, give the version number and
the URL https://github.com/scottprahl/pygrin instead of a DOI.

License
-------
``pygrin`` is licensed under the terms of the MIT license.
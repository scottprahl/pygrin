Changelog
=========

0.7.1 (unreleased)
------------------
* add ``make readme`` and ``docs/images/make_readme_images.py`` to create the README image
* redraw the README image with the ``max_angle()`` corrected in 0.7.0
* add ``make black`` and ``make lint``
* add ``make update-notebooks``, which re-executes the notebooks and saves their outputs
* add ``make release-check``, which checks that the version is newer than every release
* run physverify tests with ``make physverify``, only locally and not in ``make test``
* move the Makefile targets shared with other packages to ``common.mk``
* publish to PyPI only from a tag, after testing the built wheel
* ``make citation`` also dates the changelog
* test the notebooks in parallel
* test on Linux for each push, and on Linux, macOS, and Windows before a release, with the same workflow files as other packages

0.7.0 (2026-12-21)
------------------
Some results differ from 0.6.1:

* ``NA()`` and ``max_angle()`` are larger, by 5-10% for typical lenses
* ``image_mag()`` has the correct sign and magnitude for objects in front of the lens (``s < 0``)
* ``full_meridional_curve()`` ends at the image point
* ``hyperbolic_secant_profile_index()`` is now ``n_0 * sech(alpha * r)``, use ``n_s=1`` for the old values
* Python 3.10 is no longer supported

All changes:

* add ``gaussian_radius()``, ``gaussian_image()``, and ``gaussian_mode_radius()``
* add ``effective_aperture()`` for objects away from the lens
* add ``spot_radius()`` for the diffraction-limited spot
* run release checks in parallel and test the built wheel
* update citation before release with ``make citation`` instead of a github action
* explain how to cite earlier versions in README
* ``plot_principal_planes()`` draws on the current axes
* ``full_meridional_curve()`` raises ``ValueError`` when ``z_obj`` is zero
* document sign conventions and origins in docstrings
* replace notebook test with a simpler MIT-licensed one
* add coverage target, CI job, and README badge
* fix ``NA()`` and ``max_angle()`` to use ``NA = sin(angle) = n_0 * gradient * radius``
* change ``hyperbolic_secant_profile_index()`` to ``n_0 * sech(alpha * r)`` by default
* add ``n_s`` argument to ``hyperbolic_secant_profile_index()``, ``n_s=1`` gives the old values
* add physverify tests against exact ray traces
* fix sign error in ``image_mag()``
* fix order of image point in ``full_meridional_curve()``
* migrate Makefile from venv bootstrap prerequisites to uv
* add shared Makefile target lists for pylint, yaml, rst, and test target definitions
* support Python 3.11 through 3.15, and drop 3.10
* update docs and JupyterLite extras to current compatible range-based dependency specs

0.6.1 (2026-01-05)
------------------
* remove ``requirements*.txt``, all deps in ``pyproject.toml``
* version info only in ``__init__.py``
* update readthedocs configuration
* update github action to publish to pypi
* fix pylint warnings in ``update_citation.py``
* update zenodo url

0.6.0 (2025-11-17)
------------------
* support jupyterlite
* eliminate ``setup.cfg`` and ``setup.py``
* use black for formatting
* update README

0.5.1 (2023-09-22)
------------------
* fix inconsistent python requires

0.5.0 (2023-09-22)
------------------
* no new features, just updating packaging
* add conda-forge support
* add zenodo DOI citation support
* add github action workflows
* add trivial test file

v0.4.4 (2021-08-06)
-------------------
* create pure python packages
* include ``.whl`` file
* package as python3 only

v0.4.3 (2021-01-12)
-------------------
* improve ``help(pygrin)``
* improve html at https://pygrin.readthedocs.io
* use google docstrings again

v0.4.1 (2020-05-19)
-------------------
* update function parameters for sphinx automodapi

v0.4.0 (2020-05-19)
-------------------
* sphinx documentation
* ``plot_principal_plt`` -> ``plot_principal_planes``

v0.3.0 (2020-01-22)
-------------------
* renamed ``pitch()`` to ``period()`` to avoid stepping on the name.
* improve readme
* fix ``pylint`` warnings
* fix ``pep257`` warnings
* fix ``pyroma`` warnings

v0.2.0 (2018-03-04)
-------------------
* improve description
* add ``hyperbolic_secant_profile_index``
* fix importing, update for new names

v0.1.0 (2018-01-16)
-------------------
* fix typos
* change status to alpha

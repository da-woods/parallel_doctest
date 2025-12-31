Parallel Doctest
================

Parallel Doctest splits doctests up and allows them to be
executed in parallel to help investigate concurrency bugs.
It is based on Python's standard-library ``doctest`` module.

Usage
-----

### Preparing tests

Parallel Doctest will first do a (crude) scan of your
doctest code to work out which individual tests within
a ``Doctest`` block depend on each other. For example
given a block::

    >>> a = 1
    >>> print(a)
    1
    >>> print(2)

The second line ``print(a)`` depends on the first line an thus should be run as a sequential series.

This is an automatic process although at this stage is fairly incomplete.

Tests can be marked as unsuitable for parallel execution with:

* ``# doctest: +NO_PARALLEL_MODULE`` disables parallel
  execution for the whole module.
* ``# doctest: +NO_PARALLEL_BLOCK`` disables parallel
  execution for a given block (i.e. everything in a function docstring).
* ``# doctest: +NO_PARALLEL`` disables parallel execution
  for that example only (i.e. just a single line starting
  with ``>>>``).

All these ``NO_PARALLEL`` directives disable parallelization for
the tests so that they will be the only test executing when they
are run.

Some control of serialization can be achieved with:

* ``# doctest: +SEQUENTIAL_BLOCK`` marks the whole block
  to be run in series. In this case the block may be run
  in parallel with other blocks but the individual tests
  in the block will be run in order.
* ``# doctest: +AFTER_PREVIOUS`` manually adds a dependency
  for an individual doctest so that it is only run after the
  previous one (which must be in the same block).

### High level interface

Parallel Doctest can be used from the command-line in the same way
as the Python ``doctest`` module::

    python -m parallel_doctest -v example.py

Parallel Doctest also exposes the following high-level functions,
designed to match the Python ``doctest`` interface as much as possible::

``testmod(m=None, ...)`` - pass a module object and test all
the docstrings of functions and classes in the module.

``run_docstring_examples(f, ...)`` - pass a function, class, string, or module
and run all the doctests associated with that.

``testfile(filename, ...)`` - load examples from a filename.

### Unit test interface

Parallel Doctest doesn't expose the full ``unittest`` interface of ``doctest``
directly, but instead has one function:

``load_module_as_unittest_case(module)`` - loads all doctests from a module
into a single ``unittest.TestSuite``.

import doctest as _doctest

# If this applies to any of the doctests in the module, it isn't run in parallel
NO_PARALLEL_MODULE = _doctest.register_optionflag('NO_PARALLEL_MODULE')
# If this applies to any of the doctests in a block (e.g. function), they aren't run in parallel
NO_PARALLEL_BLOCK = _doctest.register_optionflag('NO_PARALLEL_BLOCK')
# Applies to a single doctest only
NO_PARALLEL = _doctest.register_optionflag('NO_PARALLEL')

# The block is run in series (but potentially in parallel with other blocks)
SEQUENTIAL_BLOCK = _doctest.register_optionflag('SEQUENTIAL_BLOCK')
# Manually add a dependency
AFTER_PREVIOUS = _doctest.register_optionflag('AFTER_PREVIOUS')

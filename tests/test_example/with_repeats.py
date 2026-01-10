def not_sequential_block(L):
    """
    >>> some_global  # doctest: +ELLIPSIS
    Traceback (most recent call last):
    NameError: ...
    >>> some_global = None  # doctest: +AFTER_PREVIOUS
    """
    pass

# Sequential blocks are duplicated on a second code path
# so can behave differently
def pop_from_list_sequential(L):
    """
    >>> count  # doctest: +SEQUENTIAL_BLOCK, +ELLIPSIS
    Traceback (most recent call last):
    NameError: ...
    >>> L = [None]*1000
    >>> count = 0
    >>> while L:
    ...    assert pop_from_list_sequential(L) is None
    ...    count += 1
    >>> del L
    >>> count
    1000
    """
    return L.pop()

def hidden_dep():
    """
    >>> a = 1
    >>> print(globals()['a'])  # doctest: +AFTER_PREVIOUS
    1
    >>> globals()['a'] = 2  # doctest: +AFTER_PREVIOUS
    >>> print(a)  # doctest: +AFTER_PREVIOUS
    2
    >>> print(5)
    5
    """
    pass

def sequential_block():
    """
    >>> a = 1
    >>> print(globals()['a'])  # doctest: +SEQUENTIAL_BLOCK
    1
    >>> globals()['a'] = 2
    >>> print(a)
    2
    """
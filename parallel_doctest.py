import doctest
import unittest
import ast
from concurrent.futures import ThreadPoolExecutor 

# If this applies to any of the doctests in the module, it isn't run in parallel
NO_PARALLEL_MODULE = doctest.register_optionflag('NO_PARALLEL_MODULE')
# If this applies to any of the doctests in a block (e.g. function), they aren't run in parallel
NO_PARALLEL_BLOCK = doctest.register_optionflag('NO_PARALLEL_BLOCK')
# Applies to a single doctest only
NO_PARALLEL = doctest.register_optionflag('NO_PARALLEL')

class _FindTargets(ast.NodeVisitor):
    def __init__(self):
        self.targets = []

    def visit_Name(self, node):
        if isinstance(node.ctx, (ast.Store, ast.Del)):
            self.targets.append(node.id)

class _FindDependentNames(ast.NodeVisitor):
    def __init__(self):
        self.dependent_names = []

    def visit_Name(self, node):
        if isinstance(node.ctx, ast.Load):
            self.dependent_names.append(node.id)

def _find_targets(tree):
    finder = _FindTargets()
    finder.visit(tree)
    return finder.targets

def _find_dependent_names(tree):
    finder = _FindDependentNames()
    finder.visit(tree)
    return finder.dependent_names

def _process_example_dependencies(example, dependencies, reversed_dependencies, seen):
    if example in seen:
        return None
    seen.add(example)
    linked_examples = [example]
    example_dependencies = dependencies.get(example, [])
    for dep in example_dependencies:
        dep_result = _process_example_dependencies(dep, dependencies, reversed_dependencies, seen)
        if dep_result is not None:
            linked_examples.extend(dep_result)
    example_reversed_dependencies = reversed_dependencies.get(example, [])
    for rdep in example_reversed_dependencies:
        rdep_result = _process_example_dependencies(rdep, dependencies, reversed_dependencies, seen)
        if rdep_result is not None:
            linked_examples.extend(rdep_result)
    return linked_examples

def calculate_doctest_independent_groups(doctest_):
    """
    Returns a length 2 tuple:
    [0] a doctest.DocTest object to be run in series (or None)
    [1] a list of doctest.DocTest objects that can be run in parallel
        (but the examples in each list element should be run sequentially)
    """
    existing_targets = {}
    dependencies = {}  # meaning "key" depends on this list of values
    for e in doctest_.examples:
        tree = ast.parse(e.source)
        dependent_names = _find_dependent_names(tree)
        for name in dependent_names:
            if name in existing_targets:
                dependencies.setdefault(e, []).extend(existing_targets[name])
        targets = _find_targets(tree)
        for name in targets:
            existing_targets.setdefault(name, []).append(e)

    # meaning "key" is depended on this list of values
    reversed_dependencies = {}
    for k, values in dependencies.items():
        for v in values:
            reversed_dependencies.setdefault(v, []).append(k)

    independent_blocks = []
    seen = set()
    for e in doctest_.examples:
        linked_examples = _process_example_dependencies(e, dependencies, reversed_dependencies, seen)
        if linked_examples is not None:
            independent_blocks.append(linked_examples)

    sequential_tests = []
    parallel_tests = []
    for block in independent_blocks:
        if (any(e.options.get(NO_PARALLEL, False) for e in block)):
            sequential_tests.extend(block)
        else:
            parallel_tests.append(block)
    sequential_tests.sort(key=lambda e: e.lineno)
    for parallel_block in parallel_tests:
        parallel_block.sort(key=lambda e: e.lineno)

    def convert_back_to_doctest(example_group):
        if not example_group:
            return None
        return doctest.DocTest(
            examples=example_group,
            globs=doctest_.globs,
            name=doctest_.name,
            filename=doctest_.filename,
            lineno=doctest_.lineno,
            docstring=doctest_.docstring
        )

    return (
        convert_back_to_doctest(sequential_tests),
        [convert_back_to_doctest(group) for group in parallel_tests]
    )


def _add_serial_tests(testSuite, tests, module_file):
    # largely copied from DocTestSuite
    for test in tests:
        if len(test.examples) == 0:
            continue
        if not test.filename:
            filename = module_file
            if filename[-4:] == ".pyc":
                filename = filename[:-1]
            test.filename = filename
        testSuite.addTest(doctest.DocTestCase(test))


class GiantParallelTestCase(unittest.TestCase):
    def __init__(self, parallel_cases, max_workers=None):
        self.parallel_cases = [
            doctest.DocTestCase(t) for t in parallel_cases
        ]
        self.max_workers = max_workers

    def run(self, result=None):
        if result is None:
            result = self.defaultTestResult()
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            results = executor.map(
                lambda tc: tc.run(),
                self.parallel_cases
            )
        for r in results:
            for e in r.errors:
                result.addError(*e)
            for f in r.failures:
                result.failures.append(f)
            # addSuccess does nothing by default
            for s in r.skipped:
                result.addSkip(*s)
            for ef in r.expectedFailures:
                result.addExpectedFailure(*ef)
            for us in r.unexpectedSuccesses:
                result.addUnexpectedSuccess(*us)
            # Durations only exist in Py3.12 and up
            result.testsRun += r.testsRun


def load_module_doctests(module):
    f = doctest.DocTestFinder()

    out = unittest.TestSuite()

    tests = f.find(module)
    if any(any(e.options.get(NO_PARALLEL_MODULE, False) for e in t.examples) for t in tests):
        _add_serial_tests(out, tests, module.__file__)
        return out
    
    parallel_blocks : list[doctest.DocTest] = []
    for t in tests:
        if any(e.options.get(NO_PARALLEL_BLOCK, False) for e in t.examples):
            _add_serial_tests(out, [t], module.__file__)
        else:
            parallel_blocks.append(t)

    parallel_tests = []
    for t in parallel_blocks:
        serial, parallel = calculate_doctest_independent_groups(t)
        if serial is not None:
            _add_serial_tests(out, [serial], module.__file__)
        parallel_tests.extend(parallel)
    out.addTest(
        GiantParallelTestCase(parallel_tests)
    )
    return out
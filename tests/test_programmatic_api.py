import os
import pytest
import warnings
import scalene

def test_profile_run_returns_value():
    """Verify profile_run transparently returns the original function value."""
    def test_func(a, b):
        return a + b

    outfile = "test_run.json"
    if os.path.exists(outfile):
        os.remove(outfile)

    res = scalene.profile_run(
        test_func, 12, 18,
        _scalene_options={"outfile": outfile, "cpu_only": True}
    )
    assert res == 30
    assert os.path.exists(outfile)
    
    # Retrieve via get_last_profile
    last = scalene.get_last_profile()
    assert last is not None
    os.remove(outfile)

def test_profile_context_manager():
    """Verify with profile_context profiles code blocks cleanly."""
    outfile = "test_context.json"
    if os.path.exists(outfile):
        os.remove(outfile)

    with scalene.profile_context(cpu_only=True, outfile=outfile):
        val = sum(i * i for i in range(10000))

    assert val == 333283335000
    assert os.path.exists(outfile)
    os.remove(outfile)

def test_profile_decorator_standard():
    """Verify @scalene.profile functions cleanly and transparently."""
    outfile = "test_decorator_standard.json"
    if os.path.exists(outfile):
        os.remove(outfile)

    # Use unified profile with custom options as a parameterized decorator
    @scalene.profile(cpu_only=True, outfile=outfile)
    def compute(n):
        return n * 2

    res = compute(15)
    assert res == 30
    assert os.path.exists(outfile)
    os.remove(outfile)

def test_graceful_memory_fallback():
    """Verify that when memory=True is passed but libscalene is not preloaded, it falls back to cpu_only gracefully."""
    # Temporarily force LD_PRELOAD/DYLD to empty to simulate non-preloaded state
    orig_ld = os.environ.get("LD_PRELOAD", "")
    orig_dyld = os.environ.get("DYLD_INSERT_LIBRARIES", "")
    os.environ["LD_PRELOAD"] = ""
    os.environ["DYLD_INSERT_LIBRARIES"] = ""

    try:
        outfile = "test_fallback.json"
        if os.path.exists(outfile):
            os.remove(outfile)

        with pytest.warns(RuntimeWarning, match="memory profiling is disabled"):
            with scalene.profile_context(memory=True, outfile=outfile):
                _ = sum(i for i in range(5000))

        assert os.path.exists(outfile)
        os.remove(outfile)
    finally:
        os.environ["LD_PRELOAD"] = orig_ld
        os.environ["DYLD_INSERT_LIBRARIES"] = orig_dyld

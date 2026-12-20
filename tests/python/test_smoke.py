import fifo_ghost_analysis


def test_package_imports() -> None:
    assert fifo_ghost_analysis.__version__ == "0.1.0"


def test_analysis_stack_imports() -> None:
    import matplotlib
    import numpy
    import pandas
    import polars
    import scipy

    assert all(m.__version__ for m in (matplotlib, numpy, pandas, polars, scipy))

# Core Optimization Functions

Main functions for running SDOM optimizations.

## Model Initialization

```{eval-rst}
.. autofunction:: sdom.optimization_main.initialize_model
```

## Solver Configuration

```{eval-rst}
.. autofunction:: sdom.optimization_main.get_default_solver_config_dict

.. autofunction:: sdom.optimization_main.configure_solver
```

## Running Optimization

```{eval-rst}
.. autofunction:: sdom.optimization_main.run_solver
```

## Configuration

```{eval-rst}
.. autofunction:: sdom.config_sdom.configure_logging

.. autoclass:: sdom.config_sdom.ColorFormatter
   :members:
   :special-members: __init__
```

## Example Usage

See the [tested Copperplate tutorial](../tutorials/copperplate.md) for the
System interface, or the [export and plot workflow](../user_guide/running_and_outputs.md#full-workflow-example)
for a dictionary-based solve.

## See Also

- {doc}`results` - Full documentation of the `OptimizationResults` class
- {doc}`io_manager` - Data loading and result export functions

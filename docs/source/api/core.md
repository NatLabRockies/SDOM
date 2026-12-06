# Core Optimization Functions

Main functions for running SDOM optimizations.

## Model Initialization

<span id="sdom.initialize_model"></span>

```{eval-rst}
.. autofunction:: sdom.optimization_main.initialize_model
```

## Solver Configuration

<span id="sdom.get_default_solver_config_dict"></span>
<span id="sdom.configure_solver"></span>

```{eval-rst}
.. autofunction:: sdom.optimization_main.get_default_solver_config_dict

.. autofunction:: sdom.optimization_main.configure_solver
```

## Running Optimization

<span id="sdom.run_solver"></span>

```{eval-rst}
.. autofunction:: sdom.optimization_main.run_solver
```

## Configuration

<span id="sdom.configure_logging"></span>

```{eval-rst}
.. autofunction:: sdom.config_sdom.configure_logging
```

<span id="sdom.ColorFormatter"></span>
<span id="sdom.ColorFormatter.format"></span>

```{eval-rst}
.. autoclass:: sdom.config_sdom.ColorFormatter
   :members:
   :special-members: __init__
```

## Example Usage

See the [tested Copperplate tutorial](../tutorials/copperplate.md) for the
System interface, or the [export and plot workflow](../how_to/running_and_outputs.md#full-workflow-example)
for a dictionary-based solve.

## See Also

- {doc}`results` - Full documentation of the `OptimizationResults` class
- {doc}`io_manager` - Data loading and result export functions

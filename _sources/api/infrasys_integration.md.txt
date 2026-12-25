# `sdom.infrasys_integration` - System Adapters

API reference for the optional infrasys System adapters. See the
[user guide](../how_to/infrasys_integration.md) for copperplate, zonal,
persistence, result, and parametric workflows.

## Public adapter namespace

```{eval-rst}
.. automodule:: sdom.infrasys_integration
   :members:
   :member-order: bysource
```

## System loading and source data

<span id="sdom.infrasys_integration.load_system"></span>
<span id="sdom.infrasys_integration.load_system_from_data"></span>
<span id="sdom.infrasys_integration.system_to_data_dict"></span>

```{eval-rst}
.. currentmodule:: sdom.infrasys_integration.make_system

.. autofunction:: load_system

.. autofunction:: load_system_from_data

.. autofunction:: system_to_data_dict

.. autofunction:: drop_system_source_data
```

## Pyomo builders

`SDOMTransmissionInterface.hurdle_rate_ft` and `.hurdle_rate_tf` are finite,
nonnegative USD/MWh fields with zero defaults for older serialized components.
Loading retains directional rates; `system_to_data_dict` projects authoritative
component rates into copied interface records without mutating retained inputs.
Model construction still requires retained compatibility source data.

`SDOMInterregionalExchangeResult.hurdle_cost_ft_usd` and
`.hurdle_cost_tf_usd` store run-specific hourly costs. Older results default
these vectors to zero. JSON round trips and result reconstruction use stored
costs, never subsequently edited interface rates. The reconstructed exchange
table appends only `hurdle_costFT_USD` and `hurdle_costTF_USD`.

```{eval-rst}
.. currentmodule:: sdom.infrasys_integration.pyomo_builder

.. autofunction:: initialize_copperplate_model_from_system

.. autofunction:: initialize_model_from_system
```

Each builder returns a Pyomo `AbstractModel`; call its `create_instance()` once
to obtain the concrete model for `sdom.run_solver`. Instantiation releases the
retained compatibility source data.

## Results and plotting

```{eval-rst}
.. currentmodule:: sdom.infrasys_integration.results

.. autofunction:: add_results_to_system

.. autofunction:: optimization_results_from_system

.. autofunction:: query_result_attributes
```

```{eval-rst}
.. currentmodule:: sdom.infrasys_integration.plotting

.. autofunction:: plot_system_results

.. autofunction:: plot_system_parametric_results
```

## Parametric adapters

```{eval-rst}
.. currentmodule:: sdom.infrasys_integration.parametric

.. autoclass:: SystemParametricStudy
   :members: add_scalar_sweep, add_genmix_sweep, add_storage_factor_sweep, add_ts_sweep, run
   :member-order: bysource

.. autofunction:: apply_scalar_sweep_to_system

.. autofunction:: apply_time_series_sweep_to_system

.. autofunction:: add_parametric_results_to_system
```

`SystemParametricStudy` is an adapter around the legacy `sdom.parametric.ParametricStudy`;
the dict/CSV parametric API remains supported.
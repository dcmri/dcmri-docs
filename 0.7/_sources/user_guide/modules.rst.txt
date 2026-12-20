.. _modules-guide:

#############
🧩 Modules
#############

A **module** is the basic building block of more complex models in ``dcmri``. 
It is a *configurable function with named inputs and outputs*: you choose a 
configuration once, and then call it with a dictionary of inputs to 
get a dictionary of outputs. The inputs and outputs depend on the configuration, 
and the module can be examined with built-in tools. 

The examples below use toy modules to illustrate how modules work, and 
how they can be used and built.

.. contents:: On this page
   :local:
   :depth: 1


A simple module
===============
 
In its simplest form a module is a function that converts 
inputs into outputs. :numref:`fig-gain-basic` shows a toy module 
``Gain`` that multiplies a signal ``x`` by a ``gain``. It returns the 
amplified signal ``y`` and its maximum ``peak``:

.. figure:: /_static/module_diagram_basic_gain.svg
   :name: fig-gain-basic
   :alt: The simplest type of module, with inputs and outputs.
   :align: center
   :width: 300px

   The simplest type of module, with inputs (bottom) and outputs (top).
 
Formally, a module is a subclass of :class:`dcmri.Module`. At minimum 
it implements three methods:

- ``_inputs()`` returns the set of input names,
- ``_outputs()`` returns the set of output names,
- ``_run()`` does the computation. It receives a dictionary ``p`` with a value
  for each input and returns a dictionary with a value for each output.

Addionally an optional ``_data()`` method can be defined to specify 
default values for some or all inputs. This is not required to run the module 
but it is convenient for large modules with large numbers of inputs:

The ``Gain`` module in :numref:`fig-gain-basic` therefore can be 
built like this:
 
.. jupyter-execute::
 
   import numpy as np
   import dcmri as dc
 
   class Gain(dc.Module):

      def _inputs(self):
         return {'x', 'gain'}

      def _outputs(self):
         return {'y', 'peak'}

      def _run(self, p):
         y = p['gain'] * p['x']
         return {'y': y, 'peak': np.max(y)}

      def _data(self):
         return {'x': 1.0, 'gain': 2.0, 'ymax':5.0}

   
Running the module is then a matter of passing a dictionary of input 
``data`` to a ``run()`` method:
 
.. jupyter-execute::
 
   x = np.array([1.0, 2.0, 3.0])
   data = {'x': x, 'gain': 2.0}

   Gain().run(data)

Modules follow the convention that methods and attributes that start with an 
underscore are only used to define the module and never accessed directly 
by a user. Conversely, methods and attributes which are visible 
to the module user never start with an underscore.

Since we have chosen to provide a default ``_data()`` method in the definition, 
we only need to provide values for the inputs that differ from the default. 
So this produces the same result:

.. jupyter-execute::
 
   data = {'x': x}
   Gain().run(data)
 
Of course, if this is all you need, it would be much simpler to write a function. 
This has exactly the same functionality and is much simpler to write 
and understand:

.. jupyter-execute::
 
   def amplify(x=1.0, gain=2.0):
      y = gain * x
      return {'y': y, 'peak': y.max()}

   amplify(**data)

A key feature of modules is that they can be *configured* to run many 
different functions with different in- and outputs, as the next section shows.


Configuring a module
====================

As an example of how a module can be configured, let us extend the 
toy module ``Gain`` with three optional *settings* (:numref:`fig-gain-config`):

- ``offset`` decides whether or not a constant offset ``c`` is added to 
  the signal output.
- ``kind`` chooses between a ``'linear'`` and a ``'saturating'`` gain. The
  saturating variant caps the output at a maximum value, which it needs as an
  extra input ``ymax``.
- ``mode`` chooses whether the module also returns the ``peak`` of the output
  (``'with_peak'``) or only the signal itself (``'plain'``).

.. figure:: /_static/module_diagram_gain_config.svg
   :name: fig-gain-config
   :alt: An extension of the Gain module with three optional settings
   :align: center
   :width: 400px

   An extension of the Gain module with three optional settings

A dictionary that associates each setting with a possible value is called 
the *state* of the module instance. The *state* determines which function 
is executed when the module is run.
 
The different options can be implemented by defining the class attribute 
``_options``, which maps each setting to its allowed values, and the 
default state in ``_default_state``. 
The state itself is stored in an internal value ``self._state`` dictionary when the module is 
instantiated. The methods ``_inputs()``, ``_outputs()`` 
and ``_run()`` can then depend on the state: 

.. jupyter-execute::
 
   class Gain(dc.Module):

      _options = {
         'offset': {True, False},
         'kind': {'linear', 'saturating'},
         'mode': {'plain', 'with_peak'},
      }
      _default_state = {
         'offset': False, 
         'kind': 'linear', 
         'mode': 'with_peak'
      }
      def _inputs(self):
         inputs = {'x', 'gain'}
         if self._state['offset']:
            inputs |= {'c'}
         if self._state['kind'] == 'saturating':
            inputs |= {'ymax'}
         return inputs

      def _outputs(self):
         outputs = {'y'}
         if self._state['mode'] == 'with_peak':
            outputs |= {'peak'}
         return outputs

      def _run(self, p):
         y = p['gain'] * p['x']
         if self._state['offset']:
            y += p['c']
         if self._state['kind'] == 'saturating':
            y = np.minimum(y, p['ymax'])
         return {'y': y, 'peak': np.max(y)}

      def _data(self):
         return {'x': 1.0, 'gain': 2.0, 'c': 3, 'ymax':5}

The settings provide a way of running different 
models with the same interface. The state determines which inputs are used, 
how they are processed, and which outputs are created. 

In this example, we have chosen the default configuration equal to the simple version 
of the ``Gain`` module defined earlier. Building a ``Gain`` model 
without setting a configuration therefore behaves as the simple version:

.. jupyter-execute::
 
   Gain().run(data)

As before, since we have provided defaults for all parameters, we only need 
to define the data that are different from the defaults.

The state can be modified with the ``set()`` function after 
the module is created. 

.. jupyter-execute::
 
   model = Gain().set({'kind':'saturating', 'mode':'plain'})

Since we changed the state, the module now produces a different result 
on the same data:

.. jupyter-execute::
 
   model.run(data)


For complex modules it is sometimes useful to know what the inputs and 
outputs are that are required by a module instance in a given state. 
The ``inputs`` and ``outputs`` properties do exactly that:

.. jupyter-execute::
 
   model.inputs

.. jupyter-execute::
 
   model.outputs

As before, if a state variable is all that is needed it would be simpler 
to extend the function with keyword arguments, and differentiate the 
different options inside the function.

.. jupyter-execute::
 
   def amplify(x=1.0, gain=2.0, c=3.0, ymax=5.0, offset=False, 
               kind='linear', mode='with_peak'):
      y = gain * x
      if offset:
         y += c
      if kind == 'saturating':
         y = np.minimum(y, ymax)
      if mode == 'with_peak':
         return {'y': y, 'peak': np.max(y)}
      else:
         return {'y': y}

   amplify(**data)

However, a function is not aware of the inputs and outputs that are required 
by every individual state, which becomes increasingly difficult to track
manually when we move beyond toy models. 

The following sections show how modules can naturally be combined to 
build increasingly complex functionality with the same interface.

Mapping connections
===================

When a module is defined, the settings, inputs and outputs are 
identified internally with keys. Sometimes, however, it is useful to be 
able to access these variables with different keys. 

This can be done 
by providing a *key mapping* after the module is created. This 
mapping links *internal* keys (used in the module definition, starting 
with an underscore) to *external* keys (used by a caller, never start with 
an underscore). 

Module diagrams show this mapping by listing the external keys at the 
*exterior* of the module. The diagram below shows a mapping of the 
``Gain`` module where some keys have been given an index '1':

.. figure:: /_static/module_diagram_mapped_gain.svg
   :name: fig-gain-mapped
   :alt: A Gain module with key mappings
   :align: center
   :width: 400px

   A Gain module with key mappings

For simplicity, only keys that are mapped are written outside; when 
no key is shown at the exterior, the internal and external keys are the same. 

The mappings are defined by dictionaries ``smap`` (to map the settings), 
``imap`` (to map the inputs) and ``omap`` (to map the outputs). The 
module in the diagram above is created by providing these maps to the 
``map()`` method:

.. jupyter-execute::

   model = Gain().map(
      smap = {'offset': 'offset_1', 'mode': 'mode_1'}, 
      imap = {'x': 'x_1', 'gain': 'gain_1'},
      omap = {'peak': 'peak_1'}
   )

The internal keys are hidden to the user: the module state needs to be defined 
with the external keys, the data dictionary needs to use the external keys, and 
it produces outputs in the external keys:

.. jupyter-execute::

   data = {'x_1': x, 'gain_1': 2.0, 'c': 3, 'ymax': 5.0}
   model.set({'offset_1':True, 'kind':'saturating'})
   model.run(data)

The ``inputs`` and ``outputs`` properties also list the external keys:

.. jupyter-execute::

   model.inputs

.. jupyter-execute::

   model.outputs

The mapping mechanism is essential for combining modules into new, 
larger modules, as shown in the next section.

Combining modules
=================

Modules can be combined to build more complex modules by linking their 
inputs, outputs, and settings. 

The figure below shows an example of a composite module ``Chain``, built 
by arranging two ``Gain`` modules in a series, where the second takes the 
output of the first as input. The ``Chain`` module outputs the ``y`` from 
the second, as well as the ``peak`` of the second. 

The ``Chain`` model has 4 different settings. Both modules 
are of the same ``kind`` but the ``offset`` setting 
is allowed to be different. Since the first ``Gain`` does not return 
its maximum, it is fixed to ``plain`` mode. 

The combined ``Chain`` module has 6 control inputs apart from the 
input signal ``x``: ``gain_1``, ``gain_2``, ``c_1``, ``c_2``, 
``ymax_1``, ``y_max_2``. The inputs of each ``Gain`` module can 
therefore be defined independently.

.. figure:: /_static/module_diagram_chain.svg
   :name: fig-chain
   :alt: A Chain module built from two Gain modules
   :align: center
   :width: 600px

   A Chain module built from two Gain modules

To define the combined ``Chain`` module we instantiate the 
submodules in an ``_init()`` method, which is run as a very step when the 
module is instantiated. We also need to explicitly implement a 
``_set()`` method which specificies how a change in state is propagated to the 
submodules:

.. jupyter-execute::
 
   class Chain(dc.Module):
 
      _options = {
         'kind': Gain._options['kind'],
         'mode': Gain._options['mode'],
         'offset_1': Gain._options['offset'],
         'offset_2': Gain._options['offset'],
      }
      _default_state = {
         'kind': Gain._default_state['kind'],
         'mode': Gain._default_state['mode'],
         'offset_1': Gain._default_state['offset'],
         'offset_2': Gain._default_state['offset'],
      }
      def _init(self):
         # Initialise the first Gain
         self._first = Gain().map(
               imap = {'gain':'gain_1', 'c':'c_1', 'ymax':'ymax_1'},
               omap = {'y':'y_1'},
               smap = {'offset':'offset_1', 'mode': 'fixed'},
         ).set({'fixed':'plain'})

         # Initialise the second Gain
         self._second = Gain().map(
               imap = {'x':'y_1', 'gain':'gain_2', 'c':'c_2', 'ymax':'ymax_2'},
               smap = {'offset': 'offset_2'},
         )
      def _set(self, state):
         self._first.set(state)
         self._second.set(state)

      def _inputs(self):
         # Add the inputs from both modules
         inputs = self._first.inputs | self._second.inputs
         # Remove the internal connections
         inputs -= self._first.outputs
         return inputs

      def _outputs(self):
         return self._second.outputs

      def _run(self, data):
         # Add the outputs from both modules
         data |= self._first.run(data)
         data |= self._second.run(data)
         # No need to filter outputs, Module handles that
         return data

      def _data(self):
         return self._first.data() | self._second.data()

This coonstruction illustrates the main power of modules: we have built a 
more complex new module, without writing any actual functionality. All we need 
to write is the *plumbing*, i.e. define the connections between modules, 
and with the external interface. Moreover the final product retains all the 
additional functionality: it is aware of its in- and outputs, and can run many 
different states with the same interface.

To show how this works, let's run it with the default state:
 
.. jupyter-execute::
 
   Chain().run(data)

Run it again with both submodules in offset mode:

.. jupyter-execute::
 
   model = Chain().set({'offset_1':True, 'offset_2':True})
   model.run(data)

All other functionality, such as ``inputs``, remains available to  
examine the combined module:

.. jupyter-execute::

   model.inputs


Module hierarchies
==================

Since the ``Chain`` module is again just a module with in- and outputs, 
it can be used in its turn to build new models. Let's do this one more 
time, running a ``Chain`` and a simple ``Gain`` model in parallel and 
adding their outputs. The model we will implement is summarised in the 
figure below:

.. figure:: /_static/module_diagram_chain_gain.svg
   :name: fig-chain-gain
   :alt: Running a Chain and a Gain module in parallel
   :align: center
   :width: 600px

   A new module ChainGain built by running a Chain and a Gain in parallel

Note since ``Chain`` is now a module we don't have to worry about its 
internal structure anymore and just map its in- and outputs, and its 
configuration options:

.. jupyter-execute::
 
   class ChainGain(dc.Module):
 
      _options = {
         'mode': Gain._options['mode'],
         'kind_1': Gain._options['kind'],
         'kind_2': Gain._options['kind'],
         'offset_1': Gain._options['offset'],
         'offset_2': Gain._options['offset'],
      }
      _default_state = {
         'mode': Gain._default_state['mode'],
         'kind_1': Gain._default_state['kind'],
         'kind_2': Gain._default_state['kind'],
         'offset_1': Gain._default_state['offset'],
         'offset_2': Gain._default_state['offset'],
      }
      def _init(self):
         self._gain = Gain().map(
            imap = {'gain':'gain_2', 'c':'c_2', 'ymax':'ymax_2'},
            omap = {'y':'y_2'},
            smap = {'offset':'offset_2', 'kind': 'kind_2', 'mode': 'fixed'},
         ).set({'fixed':'plain'})

         self._chain = Chain().map(
            imap = {'gain_2':'gain_1', 'c_2':'c_1', 'ymax_2':'ymax_1'},
            omap = {'y':'y_1'},
            smap = {'kind': 'kind_1', 'mode': 'fixed'},
         ).set({'fixed':'plain'})

      def _set(self, state):
         self._gain.set(state)
         self._chain.set(state)

      def _inputs(self):
         return self._gain.inputs | self._chain.inputs

      def _outputs(self):
         outputs = {'y'}
         if self._state['mode'] == 'with_peak':
            outputs |= {'peak'}
         return outputs

      def _run(self, data):
         # Add y_1 and y_2 to the data
         data |= self._gain.run(data)
         data |= self._chain.run(data)

         # Add the sum and the peak
         y = data['y_1'] + data['y_2']
         return {'y': y, 'peak': np.max(y)}

      def _data(self):
         return self._gain.data() | self._chain.data()

Lets set some configurations and run it on the data:

.. jupyter-execute::
 
   state = {'offset_1':True, 'offset_2':True, 'kind_1':'saturating'}
   ChainGain().set(state).run(data)

Note that while we have depicted the adding step in the diagram as a module, 
it is not actually implemented as one in the code. The functionality 
is explcitly written in at the end of the ``_run()`` method. There is no requirement 
that all the business logic of modules is done by other modules, and 
sometimes implementing each step as a module comes with more overhead than 
is needed. 

That being said, it is often preferable to implement atomic 
functionality as a module too. This means it can be reused in other
contexts, and it also means the construction of a composite module is reduced 
to a pure plumbing exercise, which helps with clarity and understanding. 

As an example, let's rewrite the ``ChainGain`` in this spirit. We first 
define the adding step as a small module on itself:

.. jupyter-execute::

   class Add(dc.Module):
      _options = {'mode': Gain._options['mode']}
      _default_state = {'mode': Gain._default_state['mode']}

      def _inputs(self):
         return {'x_1', 'x_2'}

      def _outputs(self):
         return {'y'} if self._state['mode']=='plain' else {'y', 'peak'}

      def _run(self, data):
         y = data['x_1'] + data['x_2']
         return {'y': y, 'peak': np.max(y)}

Now to define the ``ChainGain`` module we just need to map out the connections:

.. jupyter-execute::
 
   class ChainGain(dc.Module):
 
      _options = {
         'mode': Gain._options['mode'],
         'kind_1': Gain._options['kind'],
         'kind_2': Gain._options['kind'],
         'offset_1': Gain._options['offset'],
         'offset_2': Gain._options['offset'],
      }
      _default_state = {
         'mode': Gain._default_state['mode'],
         'kind_1': Gain._default_state['kind'],
         'kind_2': Gain._default_state['kind'],
         'offset_1': Gain._default_state['offset'],
         'offset_2': Gain._default_state['offset'],
      }
      def _init(self):
         self._gain = Gain().map(
            imap = {'gain':'gain_2', 'c':'c_2', 'ymax':'ymax_2'},
            omap = {'y':'y_2'},
            smap = {'offset':'offset_2', 'kind': 'kind_2', 'mode': 'fixed'},
         ).set({'fixed':'plain'})

         self._chain = Chain().map(
            imap = {'gain_2':'gain_1', 'c_2':'c_1', 'ymax_2':'ymax_1'},
            omap = {'y':'y_1'},
            smap = {'kind': 'kind_1', 'mode': 'fixed'},
         ).set({'fixed':'plain'})

         self._add = Add().map(
            imap = {'x_1': 'y_1', 'x_2': 'y_2'}
         )
      def _set(self, state):
         self._gain.set(state)
         self._chain.set(state)
         self._add.set(state)

      def _inputs(self):
         return self._gain.inputs | self._chain.inputs

      def _outputs(self):
         return self._add.outputs

      def _run(self, data):
         data |= self._gain.run(data)
         data |= self._chain.run(data)
         return self._add.run(data)

      def _data(self):
         return self._gain.data() | self._chain.data()

The result should be the same:

.. jupyter-execute::
 
   ChainGain().set(state).run(data)

The power of the modular approach is that complexity can be built 
up in layers. In our example, the ``ChainGain`` module looks like below, 
and can be used in a new module in exactly the same way as the 
simple modules it was built off. All a user 
really needs to know is what the module needs (inputs), what it produces 
(outputs) and what different models it can run (configurations):

.. figure:: /_static/module_diagram_chain_gain_box.svg
   :name: fig-chain-gain-box
   :alt: An atomic representation of the ChainGain model
   :align: center
   :width: 400px

   An atomic representation of the ChainGain model


Dynamic configurations
======================

The combined modules we have looked at so far are *static* in the sense 
that their configuration does not change. Different states can be set 
through the ``set()`` function but the basic wiring stays the same: the 
internal modules are always the same, and so are the connections between 
them. 

As an example of a module with a *dynamic* configuration, consider the 
*Toggle* module in the figure below. It consists of two ``ChainGain`` modules 
and has a ``state`` setting that toggles between a *parallel* and a *serial* 
arrangement of the two submodules. The other settings, inputs and outputs are 
the same for both so we will not draw them explicitly for clarity. 

.. figure:: /_static/module_diagram_toggle.svg
   :name: fig-toggle
   :alt: A module that toggles between two states
   :align: center
   :width: 600px

   A module that toggles between two states: parallel (top) and serial (bottom).

.. jupyter-execute::

   class Toggle(dc.Module):
      _options = ChainGain._options | {'parallel': {True, False}}
      _default_state = ChainGain._default_state | {'parallel': True}

      def _init(self):
         self._first = ChainGain().map(omap={'y': 'y_1'})
         self._second = ChainGain()
         self._add = Add().map(imap={'x_1':'y_1', 'x_2':'y_2'})

      def _set(self, state):
         if state['parallel']:
               self._second.map(imap={'x': 'x'}, omap={'y': 'y_2'})
         else:
               self._second.map(imap={'x': 'y_1'}, omap={'y': 'y'})
         self._first.set(state)
         self._second.set(state)
         self._add.set(state)

      def _inputs(self):
         return self._first.inputs

      def _outputs(self):
         if self._state['parallel']:
               return self._add.outputs
         else:
               return self._second.outputs

      def _run(self, data):
         data |= self._first.run(data)
         data |= self._second.run(data)
         if self._state['parallel']:
               return self._add.run(data)
         else:
               return data

      def _data(self):
         return self._first._data() | self._second._data()


Lets run the module in both states and see what the difference is. 
Parallel is default:

.. jupyter-execute::

   Toggle().run(data)

To run in series we need to set the state:

.. jupyter-execute::

   Toggle().set({'parallel': False}).run(data)
        

Examining a module
==================

For more complex models it becomes increasingly difficult, and practically 
impossible, to keep track of which in- and outputs are needed for each 
configuration, or indeed what configurations are possible. Fortunately 
there is no need, because the module can tell you exactly:

.. jupyter-execute::
 
   Toggle().set({'offset_1':True}).inputs

The ``Module`` class also comes with a number of class methods 
that describe everything that a class can do. For instance, to return 
all possible inputs and outputs:
 
.. jupyter-execute::
 
   inputs, outputs = ChainGain.all_io()
   print(inputs)

Or print the configuration options:

.. jupyter-execute::
 
   ChainGain.print_options()  
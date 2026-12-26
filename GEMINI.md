# SCALE CONVERTER

I want to to build a unit conversion tool for scale modeling.
I have several functional requirements:

- Need to convert length units

- List of Units:
  - millimeter
  - centimeter
  - meter
  - kilometer
  - mile
  - feet
  - yard
  - inch

- Preset scales:
  - No scale: 1:1
  - HO: 1:87
  - TT: 1:120
  - N: 1:160
  - O: 1:48
  - Custom

- Use python with textual

## UI

First line:
\[Scale\]: <edit line>

First line:
\[From Unit\]: <combo box> \[To Unit\] <combo box>

Second line:
\[Value to convert] <edit line>

Frame around following:

- <input> <input unit> \approx <output> <output unit>

Table like output

- <output unit> | <output>
- additional values (see below)

When converting from metric to imperial, additional values would be:

converting to inches:

- fractional inches (round to 1/64)
- feet + inches

converting to feet:

- feet + inches
- nearest 1/16 inch
- inches

converting to yards:

- feet
- feet + inches

The UI elements like \[from unit\], etc. should look like this:

```
Label
\[..........\]
```

dots are where user would type, etc.

Build this such that it could be an installable package in future. I don't want just one time script that is hacky, but something others could use easily and something that can be
developed further. So treat this as a real project.

Ask me for clarifications, do not assume things without asking.

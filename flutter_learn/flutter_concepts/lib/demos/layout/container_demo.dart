import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Container & BoxDecoration — your all-in-one styling box: padding, margin,
/// borders, rounded corners, gradients, shadows. Sliders make it tangible.
class ContainerDemo extends StatefulWidget {
  const ContainerDemo({super.key});

  @override
  State<ContainerDemo> createState() => _ContainerDemoState();
}

class _ContainerDemoState extends State<ContainerDemo> {
  double _padding = 16;
  double _radius = 16;
  double _border = 2;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    return DemoPage(
      title: 'Container & decoration',
      explanation:
          'Container combines sizing, padding, margin and a BoxDecoration in '
          'one widget. In CSS terms: padding, margin, border, border-radius, '
          'box-shadow and background-gradient all live here. Drag the sliders.',
      child: Column(
        children: [
          Center(
            child: Container(
              padding: EdgeInsets.all(_padding),
              margin: const EdgeInsets.symmetric(vertical: 16),
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  colors: [scheme.primary, scheme.tertiary],
                ),
                borderRadius: BorderRadius.circular(_radius),
                border: Border.all(color: scheme.outline, width: _border),
                boxShadow: const [
                  BoxShadow(blurRadius: 12, offset: Offset(0, 6)),
                ],
              ),
              child: Text(
                'BoxDecoration',
                style: TextStyle(
                  color: scheme.onPrimary,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ),
          _slider('padding', _padding, 0, 48, (v) => setState(() => _padding = v)),
          _slider('borderRadius', _radius, 0, 48, (v) => setState(() => _radius = v)),
          _slider('border width', _border, 0, 10, (v) => setState(() => _border = v)),
        ],
      ),
    );
  }

  Widget _slider(String label, double value, double min, double max,
      ValueChanged<double> onChanged) {
    return Row(
      children: [
        SizedBox(width: 110, child: Text(label)),
        Expanded(
          child: Slider(
            value: value,
            min: min,
            max: max,
            label: value.toStringAsFixed(0),
            divisions: (max - min).round(),
            onChanged: onChanged,
          ),
        ),
        SizedBox(width: 32, child: Text(value.toStringAsFixed(0))),
      ],
    );
  }
}

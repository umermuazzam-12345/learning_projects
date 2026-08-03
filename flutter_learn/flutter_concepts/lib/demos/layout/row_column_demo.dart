import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Row & Column — the flexbox of Flutter. Interactive controls let you change
/// the main-axis and cross-axis alignment and watch boxes move.
class RowColumnDemo extends StatefulWidget {
  const RowColumnDemo({super.key});

  @override
  State<RowColumnDemo> createState() => _RowColumnDemoState();
}

class _RowColumnDemoState extends State<RowColumnDemo> {
  MainAxisAlignment _main = MainAxisAlignment.start;
  CrossAxisAlignment _cross = CrossAxisAlignment.center;

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Row & Column',
      explanation:
          'Row lays children horizontally, Column vertically — this is '
          'flexbox. mainAxisAlignment positions along the layout direction; '
          'crossAxisAlignment positions perpendicular to it. Expanded makes a '
          'child grow to fill leftover space (flex: 1). Change the dropdowns '
          'and watch the row re-arrange.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          _dropdown<MainAxisAlignment>(
            label: 'mainAxisAlignment',
            value: _main,
            values: MainAxisAlignment.values,
            onChanged: (v) => setState(() => _main = v),
          ),
          _dropdown<CrossAxisAlignment>(
            label: 'crossAxisAlignment',
            value: _cross,
            // baseline needs a text baseline; skip it to avoid an assert.
            values: CrossAxisAlignment.values
                .where((v) => v != CrossAxisAlignment.baseline)
                .toList(),
            onChanged: (v) => setState(() => _cross = v),
          ),
          const SizedBox(height: 16),
          Container(
            height: 140,
            decoration: BoxDecoration(
              border: Border.all(color: Theme.of(context).dividerColor),
              borderRadius: BorderRadius.circular(8),
            ),
            child: Row(
              mainAxisAlignment: _main,
              crossAxisAlignment: _cross,
              children: const [
                _Box(40, Colors.red),
                _Box(70, Colors.green),
                _Box(50, Colors.blue),
              ],
            ),
          ),
          const SizedBox(height: 24),
          Text('Expanded & Spacer',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          Row(
            children: const [
              _Box(40, Colors.orange),
              // Expanded eats all remaining horizontal space.
              Expanded(child: _Box(40, Colors.purple, label: 'Expanded')),
              _Box(40, Colors.orange),
            ],
          ),
          const SizedBox(height: 8),
          Row(
            children: const [
              _Box(40, Colors.teal, label: 'A'),
              Spacer(), // pushes the next child to the far end
              _Box(40, Colors.teal, label: 'B'),
            ],
          ),
        ],
      ),
    );
  }

  Widget _dropdown<T>({
    required String label,
    required T value,
    required List<T> values,
    required ValueChanged<T> onChanged,
  }) {
    return Padding(
      padding: const EdgeInsets.symmetric(vertical: 4),
      child: Row(
        children: [
          SizedBox(width: 160, child: Text(label)),
          Expanded(
            child: DropdownButton<T>(
              isExpanded: true,
              value: value,
              items: [
                for (final v in values)
                  DropdownMenuItem(
                    value: v,
                    child: Text(v.toString().split('.').last),
                  ),
              ],
              onChanged: (v) => onChanged(v as T),
            ),
          ),
        ],
      ),
    );
  }
}

class _Box extends StatelessWidget {
  const _Box(this.size, this.color, {this.label});
  final double size;
  final Color color;
  final String? label;

  @override
  Widget build(BuildContext context) {
    return Container(
      width: label != null ? null : size,
      height: size,
      margin: const EdgeInsets.all(4),
      color: color,
      alignment: Alignment.center,
      padding: const EdgeInsets.symmetric(horizontal: 8),
      child: label == null
          ? null
          : Text(label!, style: const TextStyle(color: Colors.white)),
    );
  }
}

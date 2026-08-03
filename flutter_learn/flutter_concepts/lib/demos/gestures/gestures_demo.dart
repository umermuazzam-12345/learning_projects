import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Gestures — GestureDetector (raw taps/drags), InkWell (Material ripple), and
/// Draggable/DragTarget (drag-and-drop). Flutter routes pointer events through
/// these widgets so you rarely touch raw pointer listeners.
class GesturesDemo extends StatefulWidget {
  const GesturesDemo({super.key});

  @override
  State<GesturesDemo> createState() => _GesturesDemoState();
}

class _GesturesDemoState extends State<GesturesDemo> {
  String _lastGesture = '(none yet)';
  Offset _dragPos = const Offset(0, 0);
  Color _targetColor = Colors.grey;

  void _log(String g) => setState(() => _lastGesture = g);

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Gestures & drag-drop',
      explanation:
          'GestureDetector reports taps, double-taps, long-presses and drags. '
          'InkWell adds the Material ink ripple (use it for tappable Material '
          'surfaces). Draggable + DragTarget implement drag-and-drop. Try them '
          'all below.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Card(
            child: ListTile(
              leading: const Icon(Icons.gesture),
              title: const Text('Last gesture'),
              subtitle: Text(_lastGesture),
            ),
          ),
          const SizedBox(height: 8),
          // GestureDetector: low-level, no visual feedback of its own.
          GestureDetector(
            onTap: () => _log('tap'),
            onDoubleTap: () => _log('double tap'),
            onLongPress: () => _log('long press'),
            onPanUpdate: (d) => setState(() {
              _dragPos += d.delta;
              _lastGesture = 'dragging';
            }),
            child: Container(
              height: 90,
              alignment: Alignment.center,
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.primaryContainer,
                borderRadius: BorderRadius.circular(12),
              ),
              child: const Text('Tap · double-tap · long-press · drag me'),
            ),
          ),
          const SizedBox(height: 8),
          Text('Accumulated drag offset: '
              '(${_dragPos.dx.toStringAsFixed(0)}, '
              '${_dragPos.dy.toStringAsFixed(0)})'),
          const SizedBox(height: 16),
          // InkWell: same taps but with a Material ripple. Needs a Material
          // ancestor (Card/Scaffold provide one).
          Card(
            clipBehavior: Clip.antiAlias,
            child: InkWell(
              onTap: () => _log('InkWell tap (with ripple)'),
              child: const SizedBox(
                height: 60,
                child: Center(child: Text('InkWell — tap for a ripple')),
              ),
            ),
          ),
          const SizedBox(height: 16),
          Text('Drag & drop',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceAround,
            children: [
              // Draggable: the thing you pick up.
              Draggable<Color>(
                data: Colors.pink,
                feedback: _dot(Colors.pink, 70), // shown under the finger
                childWhenDragging: _dot(Colors.pink.withValues(alpha: 0.3), 60),
                child: _dot(Colors.pink, 60),
              ),
              // DragTarget: where you drop it.
              DragTarget<Color>(
                onAcceptWithDetails: (details) =>
                    setState(() => _targetColor = details.data),
                builder: (context, candidate, rejected) {
                  return Container(
                    width: 90,
                    height: 90,
                    decoration: BoxDecoration(
                      color: _targetColor,
                      border: Border.all(
                        width: 3,
                        color: candidate.isNotEmpty
                            ? Colors.black
                            : Colors.transparent,
                      ),
                      borderRadius: BorderRadius.circular(12),
                    ),
                    child: const Center(child: Text('Drop here')),
                  );
                },
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _dot(Color color, double size) => Container(
        width: size,
        height: size,
        decoration: BoxDecoration(color: color, shape: BoxShape.circle),
      );
}

import 'dart:async';

import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// StreamBuilder — render a value that updates over time from a Stream. Where
/// FutureBuilder is one-shot, StreamBuilder rebuilds on every emitted event.
/// Perfect for clocks, websockets, sensor feeds, Firebase snapshots.
class StreamBuilderDemo extends StatefulWidget {
  const StreamBuilderDemo({super.key});

  @override
  State<StreamBuilderDemo> createState() => _StreamBuilderDemoState();
}

class _StreamBuilderDemoState extends State<StreamBuilderDemo> {
  // A StreamController is a stream you push events into manually. We use it for
  // the "tap to emit" counter below.
  final _controller = StreamController<int>.broadcast();
  int _manual = 0;

  // A periodic stream that emits an incrementing int every second.
  final Stream<int> _ticker =
      Stream.periodic(const Duration(seconds: 1), (count) => count);

  @override
  void dispose() {
    _controller.close(); // always close controllers
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'StreamBuilder',
      explanation:
          'A Stream emits a sequence of values over time. StreamBuilder '
          'rebuilds on each event, exposing snapshot.data. The left card '
          'follows an automatic 1s ticker; the right one follows a '
          'StreamController you push into by tapping the button.',
      child: Column(
        children: [
          Row(
            children: [
              Expanded(
                child: _StreamCard(
                  title: 'Auto ticker',
                  stream: _ticker,
                ),
              ),
              const SizedBox(width: 12),
              Expanded(
                child: _StreamCard(
                  title: 'Manual events',
                  stream: _controller.stream,
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),
          FilledButton.icon(
            onPressed: () => _controller.add(++_manual),
            icon: const Icon(Icons.add),
            label: const Text('Emit a manual event'),
          ),
        ],
      ),
    );
  }
}

class _StreamCard extends StatelessWidget {
  const _StreamCard({required this.title, required this.stream});
  final String title;
  final Stream<int> stream;

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Text(title),
            const SizedBox(height: 8),
            StreamBuilder<int>(
              stream: stream,
              builder: (context, snapshot) {
                final value = snapshot.data?.toString() ?? '–';
                return Text(value,
                    style: Theme.of(context).textTheme.displaySmall);
              },
            ),
          ],
        ),
      ),
    );
  }
}

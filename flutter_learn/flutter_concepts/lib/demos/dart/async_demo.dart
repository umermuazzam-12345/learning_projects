import 'dart:async';

import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Futures, async/await, error handling, and Streams — the Dart concurrency
/// model. `Future<T>` is `Promise<T>`; the `async`/`await` keywords are
/// identical to JS. The new idea is `Stream<T>` = an async iterable / observable.
class AsyncDemo extends StatefulWidget {
  const AsyncDemo({super.key});

  @override
  State<AsyncDemo> createState() => _AsyncDemoState();
}

class _AsyncDemoState extends State<AsyncDemo> {
  final _log = <String>[];
  bool _busy = false;

  void _append(String line) => setState(() => _log.add(line));

  // A Future that resolves after a delay — stand-in for any async work.
  Future<int> _fetchNumber(int value, {bool fail = false}) async {
    await Future<void>.delayed(const Duration(milliseconds: 600));
    if (fail) throw StateError('simulated failure');
    return value;
  }

  Future<void> _runSequential() async {
    setState(() {
      _busy = true;
      _log.clear();
    });
    _append('awaiting first…');
    final a = await _fetchNumber(10);
    _append('got $a, awaiting second…');
    final b = await _fetchNumber(20);
    _append('got $b → sum = ${a + b}');
    setState(() => _busy = false);
  }

  Future<void> _runParallel() async {
    setState(() {
      _busy = true;
      _log.clear();
    });
    _append('firing two futures at once…');
    // Future.wait runs them concurrently (like Promise.all) and waits for both.
    final results = await Future.wait([_fetchNumber(1), _fetchNumber(2)]);
    _append('both done: $results');
    setState(() => _busy = false);
  }

  Future<void> _runWithError() async {
    setState(() {
      _busy = true;
      _log.clear();
    });
    try {
      _append('calling a future that throws…');
      await _fetchNumber(0, fail: true);
    } catch (e) {
      _append('caught: $e'); // try/catch works exactly like JS here
    } finally {
      _append('finally always runs');
      setState(() => _busy = false);
    }
  }

  Future<void> _runStream() async {
    setState(() {
      _busy = true;
      _log.clear();
    });
    // A Stream yields multiple values over time. `await for` consumes them.
    final ticker = Stream<int>.periodic(
      const Duration(milliseconds: 400),
      (count) => count,
    ).take(4);
    await for (final tick in ticker) {
      _append('stream tick: $tick');
    }
    setState(() => _busy = false);
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Async & Futures',
      explanation:
          'A Future is a Promise. async/await is identical to JS. Future.wait '
          'is Promise.all. Streams are the new piece: a sequence of async '
          'values you consume with "await for". Tap a button and watch the log.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              FilledButton(
                onPressed: _busy ? null : _runSequential,
                child: const Text('Sequential await'),
              ),
              FilledButton.tonal(
                onPressed: _busy ? null : _runParallel,
                child: const Text('Parallel (Future.wait)'),
              ),
              OutlinedButton(
                onPressed: _busy ? null : _runWithError,
                child: const Text('try/catch'),
              ),
              OutlinedButton(
                onPressed: _busy ? null : _runStream,
                child: const Text('Stream'),
              ),
            ],
          ),
          const SizedBox(height: 16),
          if (_busy) const LinearProgressIndicator(),
          const SizedBox(height: 8),
          Container(
            width: double.infinity,
            constraints: const BoxConstraints(minHeight: 160),
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: Theme.of(context).colorScheme.surfaceContainerHighest,
              borderRadius: BorderRadius.circular(8),
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                if (_log.isEmpty)
                  const Text('(log output appears here)')
                else
                  for (final line in _log)
                    Text('• $line', style: const TextStyle(fontFamily: 'monospace')),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

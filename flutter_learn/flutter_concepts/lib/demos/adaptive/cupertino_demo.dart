import 'package:flutter/cupertino.dart';
import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Adaptive / iOS-style widgets — the Cupertino library mirrors Material with
/// iOS look-and-feel. You can mix them, or branch on the platform to feel
/// native everywhere. Here we show the iOS flavors side by side with a note on
/// adaptive constructors.
class CupertinoDemo extends StatefulWidget {
  const CupertinoDemo({super.key});

  @override
  State<CupertinoDemo> createState() => _CupertinoDemoState();
}

class _CupertinoDemoState extends State<CupertinoDemo> {
  bool _switchOn = true;
  double _slider = 0.5;

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Cupertino (iOS) widgets',
      explanation:
          'The cupertino library provides iOS-styled widgets (CupertinoButton, '
          'CupertinoSwitch, CupertinoAlertDialog…). Some Material widgets also '
          'have .adaptive constructors (Switch.adaptive) that auto-pick the '
          'platform look. Use these to feel native on iOS.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text('Buttons', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          Row(
            children: [
              CupertinoButton.filled(
                onPressed: () {},
                child: const Text('Filled'),
              ),
              const SizedBox(width: 12),
              CupertinoButton(
                onPressed: () {},
                child: const Text('Plain'),
              ),
            ],
          ),
          const Divider(height: 32),
          Text('Switch & slider',
              style: Theme.of(context).textTheme.titleMedium),
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text('CupertinoSwitch'),
              CupertinoSwitch(
                value: _switchOn,
                onChanged: (v) => setState(() => _switchOn = v),
              ),
            ],
          ),
          CupertinoSlider(
            value: _slider,
            onChanged: (v) => setState(() => _slider = v),
          ),
          const Divider(height: 32),
          Text('Adaptive dialog',
              style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          CupertinoButton.filled(
            onPressed: () => showCupertinoDialog<void>(
              context: context,
              builder: (context) => CupertinoAlertDialog(
                title: const Text('iOS-style alert'),
                content: const Text('This is a CupertinoAlertDialog.'),
                actions: [
                  CupertinoDialogAction(
                    isDefaultAction: true,
                    onPressed: () => Navigator.pop(context),
                    child: const Text('OK'),
                  ),
                ],
              ),
            ),
            child: const Text('Show Cupertino dialog'),
          ),
          const SizedBox(height: 16),
          // Switch.adaptive renders Cupertino on iOS/macOS, Material elsewhere.
          Row(
            mainAxisAlignment: MainAxisAlignment.spaceBetween,
            children: [
              const Text('Switch.adaptive (auto per platform)'),
              Switch.adaptive(
                value: _switchOn,
                onChanged: (v) => setState(() => _switchOn = v),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

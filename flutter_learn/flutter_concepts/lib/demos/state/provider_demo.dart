import 'package:flutter/material.dart';
import 'package:provider/provider.dart';

import '../../shared/demo_page.dart';
import 'change_notifier_demo.dart' show CartModel;

/// The `provider` package — the idiomatic way to share a ChangeNotifier with a
/// subtree. It removes the manual AnimatedBuilder/subscribe/dispose code from
/// the previous demo. Reuses the SAME CartModel class.
///
/// Three ways to read the model:
///  • `context.watch<T>()`  → rebuild when it changes (like the whole hook)
///  • `context.read<T>()`   → read once, no rebuild (for calling methods)
///  • `Consumer<T>`         → rebuild only the wrapped subtree (perf scalpel)
class ProviderDemo extends StatelessWidget {
  const ProviderDemo({super.key});

  @override
  Widget build(BuildContext context) {
    // ChangeNotifierProvider creates & owns the model for this subtree and
    // disposes it automatically when this screen is popped.
    return ChangeNotifierProvider(
      create: (_) => CartModel(),
      child: const _ProviderBody(),
    );
  }
}

class _ProviderBody extends StatelessWidget {
  const _ProviderBody();

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'provider package',
      explanation:
          'ChangeNotifierProvider exposes a CartModel to everything below and '
          'auto-disposes it. Read it with context.watch (rebuilds on change), '
          'context.read (no rebuild — for actions), or a Consumer (rebuild just '
          'one subtree). Compare to the ChangeNotifier demo: same model, far '
          'less wiring.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // watch<T>(): this builder rebuilds whenever the cart notifies.
          Builder(builder: (context) {
            final cart = context.watch<CartModel>();
            return Card(
              child: ListTile(
                leading: const Icon(Icons.shopping_cart),
                title: Text('Items: ${cart.itemCount}'),
                subtitle: Text('Total: \$${cart.total.toStringAsFixed(2)}'),
              ),
            );
          }),
          const SizedBox(height: 12),
          // Consumer<T>: an alternative that rebuilds only its `builder`.
          Consumer<CartModel>(
            builder: (context, cart, child) => LinearProgressIndicator(
              value: (cart.itemCount / 10).clamp(0, 1),
            ),
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            children: [
              FilledButton(
                // read<T>(): get the model to CALL a method, no rebuild needed.
                onPressed: () => context.read<CartModel>().add(2.50),
                child: const Text('Add \$2.50'),
              ),
              FilledButton.tonal(
                onPressed: () => context.read<CartModel>().add(9.99),
                child: const Text('Add \$9.99'),
              ),
              OutlinedButton(
                onPressed: () => context.read<CartModel>().clear(),
                child: const Text('Clear'),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

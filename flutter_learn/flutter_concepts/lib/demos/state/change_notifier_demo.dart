import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// ChangeNotifier — a reusable model class that holds state + logic and calls
/// notifyListeners() when something changes. This is the model that `provider`
/// wraps, but here we wire it manually with AnimatedBuilder to show there's no
/// magic: it's just the Listenable protocol.
class ChangeNotifierDemo extends StatefulWidget {
  const ChangeNotifierDemo({super.key});

  @override
  State<ChangeNotifierDemo> createState() => _ChangeNotifierDemoState();
}

class _ChangeNotifierDemoState extends State<ChangeNotifierDemo> {
  final _cart = CartModel();

  @override
  void dispose() {
    _cart.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'ChangeNotifier',
      explanation:
          'A ChangeNotifier bundles related state + the methods that mutate it '
          '(here, a shopping cart). It calls notifyListeners() after each '
          'change. AnimatedBuilder (any Listenable works) subscribes and '
          'rebuilds. The `provider` demo wraps this exact class — provider just '
          'removes the manual subscription boilerplate.',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          // AnimatedBuilder listens to ANY Listenable, including ChangeNotifier.
          AnimatedBuilder(
            animation: _cart,
            builder: (context, _) => Card(
              child: ListTile(
                leading: const Icon(Icons.shopping_cart),
                title: Text('Items: ${_cart.itemCount}'),
                subtitle: Text('Total: \$${_cart.total.toStringAsFixed(2)}'),
              ),
            ),
          ),
          const SizedBox(height: 12),
          Wrap(
            spacing: 8,
            children: [
              FilledButton(
                onPressed: () => _cart.add(2.50),
                child: const Text('Add \$2.50'),
              ),
              FilledButton.tonal(
                onPressed: () => _cart.add(9.99),
                child: const Text('Add \$9.99'),
              ),
              OutlinedButton(
                onPressed: _cart.clear,
                child: const Text('Clear'),
              ),
            ],
          ),
        ],
      ),
    );
  }
}

/// The model: plain Dart, no Flutter UI. Reusable and unit-testable in
/// isolation — see test/cart_model_test.dart.
class CartModel extends ChangeNotifier {
  final _prices = <double>[];

  int get itemCount => _prices.length;
  double get total => _prices.fold(0, (sum, p) => sum + p);

  void add(double price) {
    _prices.add(price);
    notifyListeners();
  }

  void clear() {
    if (_prices.isEmpty) return;
    _prices.clear();
    notifyListeners();
  }
}

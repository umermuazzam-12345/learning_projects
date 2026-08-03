import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Named routes — register routes by string name and navigate with
/// pushNamed('/path', arguments: ...). Scales better than inline MaterialPageRoutes
/// for larger apps. This demo uses a NESTED Navigator so it is self-contained;
/// in a real app you'd register these on MaterialApp's `routes`/`onGenerateRoute`.
class NamedRoutesDemo extends StatelessWidget {
  const NamedRoutesDemo({super.key});

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Named routes',
      scrollable: false,
      explanation:
          'Instead of building a route inline, you register routes by name and '
          'call pushNamed("/details", arguments: ...). onGenerateRoute is the '
          'central place to decode arguments and build the screen — handy for '
          'deep links and decoupling. Below is a mini-app with its own '
          'Navigator and a route table.',
      child: Expanded(
        child: Card(
          clipBehavior: Clip.antiAlias,
          child: Navigator(
            initialRoute: '/',
            // onGenerateRoute is the router: map a name+args to a screen.
            onGenerateRoute: (settings) {
              switch (settings.name) {
                case '/':
                  return MaterialPageRoute(builder: (_) => const _MenuPage());
                case '/details':
                  // arguments arrive untyped; cast to what you expect.
                  final product = settings.arguments as String? ?? 'Unknown';
                  return MaterialPageRoute(
                    builder: (_) => _ProductPage(name: product),
                  );
                default:
                  return MaterialPageRoute(
                    builder: (_) => const Scaffold(
                      body: Center(child: Text('404 — unknown route')),
                    ),
                  );
              }
            },
          ),
        ),
      ),
    );
  }
}

class _MenuPage extends StatelessWidget {
  const _MenuPage();

  @override
  Widget build(BuildContext context) {
    const products = ['Keyboard', 'Mouse', 'Monitor'];
    return Scaffold(
      appBar: AppBar(title: const Text('Catalog'), automaticallyImplyLeading: false),
      body: ListView(
        children: [
          for (final p in products)
            ListTile(
              title: Text(p),
              trailing: const Icon(Icons.chevron_right),
              // Navigate by name, passing the product as arguments.
              onTap: () => Navigator.pushNamed(context, '/details', arguments: p),
            ),
        ],
      ),
    );
  }
}

class _ProductPage extends StatelessWidget {
  const _ProductPage({required this.name});
  final String name;

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: Text(name)),
      body: Center(
        child: Text('Details for "$name"',
            style: Theme.of(context).textTheme.titleLarge),
      ),
    );
  }
}

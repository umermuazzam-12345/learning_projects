import 'package:flutter/material.dart';
import 'package:shared_preferences/shared_preferences.dart';

import '../../shared/demo_page.dart';

/// Local persistence with shared_preferences — a simple key/value store backed
/// by the platform (NSUserDefaults / SharedPreferences / registry / web
/// localStorage). Perfect for small settings and flags. Values survive app
/// restarts: set them, fully close the app, reopen — they're still here.
class SharedPrefsDemo extends StatefulWidget {
  const SharedPrefsDemo({super.key});

  @override
  State<SharedPrefsDemo> createState() => _SharedPrefsDemoState();
}

class _SharedPrefsDemoState extends State<SharedPrefsDemo> {
  static const _counterKey = 'demo_counter';
  static const _nameKey = 'demo_name';

  int _counter = 0;
  final _nameController = TextEditingController();
  bool _loaded = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  @override
  void dispose() {
    _nameController.dispose();
    super.dispose();
  }

  // Read stored values on startup. getInt/getString return null if unset.
  Future<void> _load() async {
    final prefs = await SharedPreferences.getInstance();
    setState(() {
      _counter = prefs.getInt(_counterKey) ?? 0;
      _nameController.text = prefs.getString(_nameKey) ?? '';
      _loaded = true;
    });
  }

  Future<void> _saveCounter(int value) async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setInt(_counterKey, value); // writes to disk
    setState(() => _counter = value);
  }

  Future<void> _saveName() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.setString(_nameKey, _nameController.text);
    if (!mounted) return;
    ScaffoldMessenger.of(context).showSnackBar(
      const SnackBar(content: Text('Saved. Restart the app to verify.')),
    );
  }

  Future<void> _clear() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_counterKey);
    await prefs.remove(_nameKey);
    setState(() {
      _counter = 0;
      _nameController.clear();
    });
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Persistence (shared_preferences)',
      explanation:
          'shared_preferences is a tiny key/value store that survives restarts '
          '(like localStorage). Call getInstance(), then get/set typed values. '
          'The counter below is saved on every change — increment it, fully '
          'close the app, reopen this screen, and it remembers. (For complex '
          'data use a database like sqflite/drift or files via path_provider.)',
      child: !_loaded
          ? const Center(child: CircularProgressIndicator())
          : Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                Card(
                  child: Padding(
                    padding: const EdgeInsets.all(16),
                    child: Column(
                      children: [
                        const Text('Persisted counter'),
                        Text('$_counter',
                            style: Theme.of(context).textTheme.displayMedium),
                        Row(
                          mainAxisAlignment: MainAxisAlignment.center,
                          children: [
                            IconButton.filledTonal(
                              onPressed: () => _saveCounter(_counter - 1),
                              icon: const Icon(Icons.remove),
                            ),
                            const SizedBox(width: 16),
                            IconButton.filled(
                              onPressed: () => _saveCounter(_counter + 1),
                              icon: const Icon(Icons.add),
                            ),
                          ],
                        ),
                      ],
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                TextField(
                  controller: _nameController,
                  decoration: const InputDecoration(
                    labelText: 'Persisted name',
                    border: OutlineInputBorder(),
                  ),
                ),
                const SizedBox(height: 8),
                Row(
                  children: [
                    Expanded(
                      child: FilledButton.icon(
                        onPressed: _saveName,
                        icon: const Icon(Icons.save),
                        label: const Text('Save name'),
                      ),
                    ),
                    const SizedBox(width: 8),
                    OutlinedButton.icon(
                      onPressed: _clear,
                      icon: const Icon(Icons.delete),
                      label: const Text('Clear all'),
                    ),
                  ],
                ),
              ],
            ),
    );
  }
}

import 'package:flutter/material.dart';
import 'package:flutter/services.dart';

import '../../shared/demo_page.dart';

/// TextField fundamentals — controllers, focus, keyboard types, obscuring,
/// and input formatters. A TextEditingController is the controlled-input
/// pattern: it holds the current value and notifies you on every keystroke.
class TextFieldDemo extends StatefulWidget {
  const TextFieldDemo({super.key});

  @override
  State<TextFieldDemo> createState() => _TextFieldDemoState();
}

class _TextFieldDemoState extends State<TextFieldDemo> {
  final _nameController = TextEditingController();
  final _nameFocus = FocusNode();
  bool _obscure = true;

  @override
  void initState() {
    super.initState();
    // Listen for changes to mirror the value live (like onChange in React).
    _nameController.addListener(() => setState(() {}));
  }

  @override
  void dispose() {
    // Controllers and focus nodes hold resources — always dispose them.
    _nameController.dispose();
    _nameFocus.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'TextField & controllers',
      explanation:
          'A TextEditingController holds a field\'s value and fires on every '
          'keystroke — the controlled-input pattern. FocusNode controls focus '
          'programmatically. keyboardType, obscureText, and inputFormatters '
          'shape what the user can type. Dispose controllers in dispose().',
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          TextField(
            controller: _nameController,
            focusNode: _nameFocus,
            decoration: InputDecoration(
              labelText: 'Name',
              hintText: 'Type your name',
              border: const OutlineInputBorder(),
              prefixIcon: const Icon(Icons.person),
              // A clear button that appears only when there's text.
              suffixIcon: _nameController.text.isEmpty
                  ? null
                  : IconButton(
                      icon: const Icon(Icons.clear),
                      onPressed: _nameController.clear,
                    ),
            ),
            textInputAction: TextInputAction.next,
          ),
          const SizedBox(height: 8),
          Text('Live value: "${_nameController.text}" '
              '(${_nameController.text.length} chars)'),
          const SizedBox(height: 20),
          TextField(
            keyboardType: TextInputType.number,
            // Only allow digits to be entered.
            inputFormatters: [FilteringTextInputFormatter.digitsOnly],
            decoration: const InputDecoration(
              labelText: 'Phone (digits only)',
              border: OutlineInputBorder(),
              prefixIcon: Icon(Icons.phone),
            ),
          ),
          const SizedBox(height: 20),
          TextField(
            obscureText: _obscure, // hide the text, like a password input
            decoration: InputDecoration(
              labelText: 'Password',
              border: const OutlineInputBorder(),
              prefixIcon: const Icon(Icons.lock),
              suffixIcon: IconButton(
                icon: Icon(_obscure ? Icons.visibility : Icons.visibility_off),
                onPressed: () => setState(() => _obscure = !_obscure),
              ),
            ),
          ),
          const SizedBox(height: 20),
          OutlinedButton.icon(
            icon: const Icon(Icons.center_focus_strong),
            label: const Text('Focus the name field'),
            // Programmatically move focus.
            onPressed: () => _nameFocus.requestFocus(),
          ),
        ],
      ),
    );
  }
}

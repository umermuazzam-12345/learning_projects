import 'package:flutter/material.dart';

import '../../shared/demo_page.dart';

/// Form + validation — the structured way to validate many fields at once. A
/// Form groups fields; a `GlobalKey<FormState>` lets you validate/save them all
/// together. Each TextFormField has its own validator function.
class FormValidationDemo extends StatefulWidget {
  const FormValidationDemo({super.key});

  @override
  State<FormValidationDemo> createState() => _FormValidationDemoState();
}

class _FormValidationDemoState extends State<FormValidationDemo> {
  // The key gives us a handle on the Form's state to trigger validation.
  final _formKey = GlobalKey<FormState>();
  String _email = '';
  String _password = '';
  bool _agree = false;
  String? _submitted;

  void _submit() {
    // validate() runs every field's validator and returns true if all pass.
    final isValid = _formKey.currentState?.validate() ?? false;
    if (!isValid || !_agree) {
      if (!_agree) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Please accept the terms.')),
        );
      }
      return;
    }
    _formKey.currentState?.save(); // runs each field's onSaved
    setState(() => _submitted = 'Signed up as $_email');
  }

  @override
  Widget build(BuildContext context) {
    return DemoPage(
      title: 'Form validation',
      explanation:
          'Wrap TextFormFields in a Form with a GlobalKey<FormState>. Each '
          'field has a validator returning an error string (or null when '
          'valid). Calling _formKey.currentState.validate() checks them all at '
          'once. autovalidateMode shows errors as the user types.',
      child: Form(
        key: _formKey,
        autovalidateMode: AutovalidateMode.onUserInteraction,
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            TextFormField(
              decoration: const InputDecoration(
                labelText: 'Email',
                border: OutlineInputBorder(),
                prefixIcon: Icon(Icons.email),
              ),
              keyboardType: TextInputType.emailAddress,
              validator: (value) {
                final v = value?.trim() ?? '';
                if (v.isEmpty) return 'Email is required';
                if (!v.contains('@') || !v.contains('.')) {
                  return 'Enter a valid email';
                }
                return null; // null == valid
              },
              onSaved: (value) => _email = value!.trim(),
            ),
            const SizedBox(height: 16),
            TextFormField(
              obscureText: true,
              decoration: const InputDecoration(
                labelText: 'Password',
                border: OutlineInputBorder(),
                prefixIcon: Icon(Icons.lock),
              ),
              validator: (value) {
                if ((value ?? '').length < 6) {
                  return 'At least 6 characters';
                }
                return null;
              },
              onSaved: (value) => _password = value ?? '',
            ),
            const SizedBox(height: 8),
            CheckboxListTile(
              value: _agree,
              onChanged: (v) => setState(() => _agree = v ?? false),
              title: const Text('I accept the terms'),
              controlAffinity: ListTileControlAffinity.leading,
              contentPadding: EdgeInsets.zero,
            ),
            const SizedBox(height: 8),
            FilledButton(onPressed: _submit, child: const Text('Sign up')),
            if (_submitted != null) ...[
              const SizedBox(height: 16),
              Card(
                color: Theme.of(context).colorScheme.tertiaryContainer,
                child: ListTile(
                  leading: const Icon(Icons.check_circle),
                  title: Text(_submitted!),
                  subtitle: Text('(password length: ${_password.length})'),
                ),
              ),
            ],
          ],
        ),
      ),
    );
  }
}

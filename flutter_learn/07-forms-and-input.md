# Lesson 7 — Forms & Input

Two patterns:

1. **Quick & dirty** — a `TextField` with an `onChanged` callback.
2. **Real forms** — `Form` + `TextFormField` with controllers and validators.

## TextField + controller

`TextEditingController` is the source of truth for what's in the field. Like a ref to an input in React.

```dart
class LoginForm extends StatefulWidget {
  const LoginForm({super.key});
  @override
  State<LoginForm> createState() => _LoginFormState();
}

class _LoginFormState extends State<LoginForm> {
  final _emailCtrl = TextEditingController();
  final _passCtrl = TextEditingController();

  @override
  void dispose() {
    _emailCtrl.dispose();         // IMPORTANT — controllers leak otherwise
    _passCtrl.dispose();
    super.dispose();
  }

  void _submit() {
    debugPrint('Login: ${_emailCtrl.text} / ${_passCtrl.text}');
  }

  @override
  Widget build(BuildContext context) {
    return Padding(
      padding: const EdgeInsets.all(16),
      child: Column(
        children: [
          TextField(
            controller: _emailCtrl,
            keyboardType: TextInputType.emailAddress,
            decoration: const InputDecoration(labelText: 'Email'),
          ),
          const SizedBox(height: 12),
          TextField(
            controller: _passCtrl,
            obscureText: true,
            decoration: const InputDecoration(labelText: 'Password'),
          ),
          const SizedBox(height: 16),
          ElevatedButton(onPressed: _submit, child: const Text('Login')),
        ],
      ),
    );
  }
}
```

**Always dispose controllers in `dispose()`.** This is the #1 leak source for new Flutter devs.

## Form + validation

```dart
final _formKey = GlobalKey<FormState>();
final _emailCtrl = TextEditingController();

Form(
  key: _formKey,
  child: Column(
    children: [
      TextFormField(
        controller: _emailCtrl,
        decoration: const InputDecoration(labelText: 'Email'),
        validator: (v) {
          if (v == null || v.isEmpty) return 'Email required';
          if (!v.contains('@')) return 'Looks invalid';
          return null;     // null = valid
        },
      ),
      ElevatedButton(
        onPressed: () {
          if (_formKey.currentState!.validate()) {
            // proceed
          }
        },
        child: const Text('Submit'),
      ),
    ],
  ),
)
```

`autovalidateMode: AutovalidateMode.onUserInteraction` will validate as the user types instead of only on submit.

## InputDecoration — styling fields

```dart
TextFormField(
  decoration: InputDecoration(
    labelText: 'Email',
    hintText: 'you@example.com',
    prefixIcon: const Icon(Icons.email),
    border: OutlineInputBorder(borderRadius: BorderRadius.circular(8)),
    helperText: 'We never share your email',
    errorText: _serverError,    // for async/server-side errors
  ),
)
```

## Other common inputs

| Widget                      | Purpose                                |
|-----------------------------|----------------------------------------|
| `Switch`                    | on/off toggle                          |
| `Checkbox`                  | checkbox                               |
| `Radio<T>` / `RadioListTile`| radio buttons                          |
| `Slider`                    | range slider                           |
| `DropdownButton<T>`         | dropdown (use `DropdownMenu` for M3)   |
| `DatePicker` (`showDatePicker`) | modal date picker                  |

Pattern is the same: each takes a `value` and an `onChanged` callback. You hold the value in state.

## Showing feedback

### SnackBar (toast)

```dart
ScaffoldMessenger.of(context).showSnackBar(
  const SnackBar(content: Text('Saved!')),
);
```

### Dialog

```dart
final ok = await showDialog<bool>(
  context: context,
  builder: (_) => AlertDialog(
    title: const Text('Delete?'),
    content: const Text('This cannot be undone.'),
    actions: [
      TextButton(onPressed: () => Navigator.pop(context, false), child: const Text('Cancel')),
      TextButton(onPressed: () => Navigator.pop(context, true),  child: const Text('Delete')),
    ],
  ),
);
```

### Loading button pattern

```dart
bool _busy = false;

ElevatedButton(
  onPressed: _busy ? null : () async {
    setState(() => _busy = true);
    try {
      await api.save();
      if (!mounted) return;
      ScaffoldMessenger.of(context).showSnackBar(const SnackBar(content: Text('Saved')));
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  },
  child: _busy
    ? const SizedBox(width: 16, height: 16, child: CircularProgressIndicator(strokeWidth: 2))
    : const Text('Save'),
)
```

`onPressed: null` automatically disables the button — no separate `disabled` prop.

**Next:** [08 — Project structure](08-project-structure.md)

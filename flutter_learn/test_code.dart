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